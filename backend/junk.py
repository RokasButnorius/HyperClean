"""Junk file discovery and removal."""
from __future__ import annotations

import ctypes
import glob
import os
import shutil
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from ctypes import wintypes

from .util import localappdata, powershell, run

RECYCLE_BIN_INFO = None


class _SHQUERYRBINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("i64Size", ctypes.c_longlong),
        ("i64NumItems", ctypes.c_longlong),
    ]


def _norm(paths) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for p in paths:
        if not p:
            continue
        try:
            p = os.path.normpath(p)
        except Exception:
            continue
        key = p.lower()
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


def _browser_paths() -> list[str]:
    bases = []
    for brand in ("Google\\Chrome", "Microsoft\\Edge", "BraveSoftware\\Brave-Browser", "Vivaldi"):
        bases.append(localappdata(brand, "User Data"))
    bases.append(os.path.join(os.environ.get("APPDATA", ""), "Opera Software", "Opera Stable"))
    bases.append(os.path.join(os.environ.get("APPDATA", ""), "Opera Software", "Opera GX Stable"))
    bases.append(os.path.join(os.environ.get("APPDATA", ""), "Opera Software", "Opera Air Stable"))

    cache_names = [
        "Cache",
        "Code Cache",
        "GPUCache",
        "ShaderCache",
        "GrShaderCache",
        "DawnCache",
        "DawnGraphiteCache",
        "DawnWebGPUCache",
        os.path.join("Service Worker", "CacheStorage"),
        os.path.join("Service Worker", "ScriptCache"),
    ]
    paths: list[str] = []
    for base in bases:
        if not os.path.isdir(base):
            continue
        try:
            entries = os.scandir(base)
        except OSError:
            continue
        with entries as it:
            for entry in it:
                if not entry.is_dir(follow_symlinks=False):
                    continue
                # Both "Default" and "Profile 1" style folders, plus Opera roots.
                for name in cache_names:
                    paths.append(os.path.join(entry.path, name))
    site_storage = [
        os.path.join(base, "*", "Cache")
        for base in bases
    ]
    for pattern in site_storage:
        paths.extend(glob.glob(pattern))
    # Firefox
    for profile in glob.glob(localappdata("Mozilla", "Firefox", "Profiles", "*")):
        paths.append(os.path.join(profile, "cache2"))
        paths.append(os.path.join(profile, "startupCache"))
    for profile in glob.glob(os.path.join(os.environ.get("APPDATA", ""), "Mozilla", "Firefox", "Profiles", "*")):
        paths.append(os.path.join(profile, "startupCache"))
    return _norm(paths)


def _thumbnail_paths() -> list[str]:
    base = localappdata("Microsoft", "Windows", "Explorer")
    return _norm(glob.glob(os.path.join(base, "thumbcache_*.db")))


CATEGORIES = [
    {
        "id": "temp_user",
        "title": "User temp files",
        "desc": "Leftovers from installers and everyday apps",
        "safety": "safe",
        "admin": False,
        "icon": "broom",
        "kind": "files",
        "resolve": lambda: _norm([os.environ.get("TEMP", ""), localappdata("Temp")]),
    },
    {
        "id": "temp_windows",
        "title": "Windows temp files",
        "desc": "System-level scratch files that are no longer needed",
        "safety": "safe",
        "admin": True,
        "icon": "windows",
        "kind": "files",
        "resolve": lambda: _norm([os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "Temp")]),
    },
    {
        "id": "browser_cache",
        "title": "Browser caches",
        "desc": "Cached pages and images. Bookmarks and passwords stay",
        "safety": "safe",
        "admin": False,
        "icon": "browser",
        "kind": "files",
        "resolve": _browser_paths,
    },
    {
        "id": "shader_cache",
        "title": "Shader caches",
        "desc": "GPU compile caches, rebuilt automatically when needed",
        "safety": "safe",
        "admin": False,
        "icon": "gpu",
        "kind": "files",
        "resolve": lambda: _norm(
            glob.glob(localappdata("D3DSCache"))
            + glob.glob(localappdata("NVIDIA", "DXCache"))
            + glob.glob(localappdata("NVIDIA", "GLCache"))
            + glob.glob(localappdata("AMD", "DxCache"))
            + glob.glob(localappdata("AMD", "DxcCache"))
        ),
    },
    {
        "id": "crash_reports",
        "title": "Crash reports",
        "desc": "Error reports and memory dumps collected by Windows",
        "safety": "safe",
        "admin": False,
        "icon": "bug",
        "kind": "files",
        "resolve": lambda: _norm(
            [
                localappdata("Microsoft", "Windows", "WER"),
                os.path.join(os.environ.get("PROGRAMDATA", r"C:\ProgramData"), "Microsoft", "Windows", "WER"),
                localappdata("CrashDumps"),
                os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "Minidump"),
                os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "MEMORY.DMP"),
                os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "LiveKernelReports"),
            ]
        ),
    },
    {
        "id": "thumbnails",
        "title": "Thumbnail & icon cache",
        "desc": "Preview images that Windows regenerates on demand",
        "safety": "safe",
        "admin": False,
        "icon": "image",
        "kind": "files",
        "resolve": _thumbnail_paths,
    },
    {
        "id": "recycle",
        "title": "Recycle Bin",
        "desc": "Files you already deleted that still take up space",
        "safety": "safe",
        "admin": False,
        "icon": "recycle",
        "kind": "recycle",
        "resolve": lambda: [],
    },
    {
        "id": "wu_cache",
        "title": "Windows Update leftovers",
        "desc": "Downloaded update packages kept after installation",
        "safety": "caution",
        "admin": True,
        "icon": "update",
        "kind": "files",
        "resolve": lambda: _norm(
            [
                os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "SoftwareDistribution", "Download"),
                os.path.join(
                    os.environ.get("PROGRAMDATA", r"C:\ProgramData"),
                    "Microsoft",
                    "Windows",
                    "DeliveryOptimization",
                    "Cache",
                ),
            ]
        ),
    },
    {
        "id": "prefetch",
        "title": "Prefetch data",
        "desc": "App launch traces. Frees a little space, apps may start slower once",
        "safety": "caution",
        "admin": True,
        "icon": "bolt",
        "kind": "files",
        "resolve": lambda: _norm(
            [
                p
                for p in glob.glob(os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "Prefetch", "*.pf"))
                if "layout.ini" not in p.lower()
            ]
        ),
    },
    {
        "id": "winold",
        "title": "Old Windows install",
        "desc": "Windows.old from a previous upgrade. Removes the ability to roll back",
        "safety": "caution",
        "admin": True,
        "icon": "windows",
        "kind": "legacy",
        "resolve": lambda: _norm(
            [
                r"C:\Windows.old",
                r"C:\$WINDOWS.~BT",
                r"C:\$WINDOWS.~WS",
                r"C:\$WinREAgent",
            ]
            if any(
                os.path.isdir(p)
                for p in (r"C:\Windows.old", r"C:\$WINDOWS.~BT", r"C:\$WINDOWS.~WS", r"C:\$WinREAgent")
            )
            else []
        ),
    },
]

CATEGORY_MAP = {c["id"]: c for c in CATEGORIES}
META = [
    {k: v for k, v in c.items() if k in ("id", "title", "desc", "safety", "admin", "icon", "kind")}
    for c in CATEGORIES
]

_scan_lock = threading.Lock()
_scan_state = {"running": False, "done": False, "started": 0.0, "finished": 0.0, "items": {}}
_clean_lock = threading.Lock()


def _walk_stats(root: str) -> tuple[int, int]:
    size = 0
    count = 0
    if os.path.isfile(root):
        try:
            return os.path.getsize(root), 1
        except OSError:
            return 0, 0
    stack = [root]
    while stack:
        current = stack.pop()
        try:
            it = os.scandir(current)
        except OSError:
            continue
        with it:
            for entry in it:
                try:
                    if entry.is_symlink():
                        continue
                    if entry.is_dir(follow_symlinks=False):
                        stack.append(entry.path)
                        continue
                    size += entry.stat(follow_symlinks=False).st_size
                    count += 1
                except OSError:
                    continue
                if count > 900_000:
                    return size, count
    return size, count


def _recycle_size() -> tuple[int, int]:
    try:
        info = _SHQUERYRBINFO()
        info.cbSize = ctypes.sizeof(info)
        ctypes.windll.shell32.SHQueryRecycleBinW(None, ctypes.byref(info))
        return int(info.i64Size), int(info.i64NumItems)
    except Exception:
        return 0, 0


def _scan_one(cat: dict) -> tuple[str, dict]:
    try:
        if cat["kind"] == "recycle":
            size, count = _recycle_size()
            return cat["id"], {"size": size, "files": count, "done": True}
        total_size = 0
        total_files = 0
        for path in cat["resolve"]():
            if not os.path.exists(path):
                continue
            size, count = _walk_stats(path)
            total_size += size
            total_files += count
        return cat["id"], {"size": total_size, "files": total_files, "done": True}
    except Exception as exc:  # pragma: no cover - defensive
        return cat["id"], {"size": 0, "files": 0, "done": True, "error": str(exc)}


def _run_scan() -> None:
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(_scan_one, cat) for cat in CATEGORIES]
        for fut in futures:
            cid, data = fut.result()
            with _scan_lock:
                _scan_state["items"].setdefault(cid, {}).update(data)
    with _scan_lock:
        _scan_state["running"] = False
        _scan_state["done"] = True
        _scan_state["finished"] = time.time()


def start_scan(force: bool = False) -> None:
    with _scan_lock:
        if _scan_state["running"]:
            return
        age = time.time() - _scan_state["finished"]
        if _scan_state["done"] and not force and age < 300:
            return
        _scan_state.update(
            running=True, done=False, started=time.time(), finished=0.0, items={cid: {"size": 0, "files": 0, "done": False} for cid in CATEGORY_MAP}
        )
    threading.Thread(target=_run_scan, daemon=True, name="junk-scan").start()


def status() -> dict:
    with _scan_lock:
        items = []
        total = 0
        for meta in META:
            data = _scan_state["items"].get(meta["id"], {"size": 0, "files": 0, "done": False})
            item = dict(meta)
            item.update(data)
            items.append(item)
            if data.get("done"):
                total += data.get("size", 0)
        return {
            "items": items,
            "total": total,
            "running": _scan_state["running"],
            "done": _scan_state["done"],
            "finished": _scan_state["finished"],
        }


def _delete_file(path: str, cutoff: float) -> tuple[int, int]:
    """Delete one file. Returns (bytes_freed, 1 if skipped)."""
    try:
        st = os.stat(path, follow_symlinks=False)
        if st.st_mtime > cutoff:
            return 0, 1
        os.unlink(path)
        return int(st.st_size), 0
    except OSError:
        return 0, 1


def _clear_dir(root: str, cutoff: float, stats: dict) -> None:
    stack = [root]
    dirs: list[str] = []
    while stack:
        current = stack.pop()
        try:
            it = os.scandir(current)
        except OSError:
            continue
        with it:
            for entry in it:
                try:
                    if entry.is_dir(follow_symlinks=False):
                        dirs.append(entry.path)
                        stack.append(entry.path)
                    elif entry.is_file(follow_symlinks=False):
                        freed, skipped = _delete_file(entry.path, cutoff)
                        stats["freed"] += freed
                        stats["skipped"] += skipped
                except OSError:
                    stats["skipped"] += 1
    for path in reversed(dirs):
        try:
            os.rmdir(path)
        except OSError:
            pass


def clean(ids: list[str], progress: dict | None = None) -> dict:
    stats = {"freed": 0, "skipped": 0, "errors": 0, "categories": {}}
    cutoff = time.time() - 120
    with _clean_lock:
        for cid in ids:
            cat = CATEGORY_MAP.get(cid)
            if not cat:
                continue
            if progress is not None:
                progress["current"] = cat["title"]
            freed_before = stats["freed"]
            if cat["kind"] == "recycle":
                size, _count = _recycle_size()
                powershell("Clear-RecycleBin -Force -ErrorAction SilentlyContinue", timeout=180)
                stats["freed"] += size
            elif cat["kind"] == "legacy":
                for path in cat["resolve"]():
                    if not os.path.isdir(path):
                        continue
                    size, _count = _walk_stats(path)
                    try:
                        run(["cmd", "/c", "rd", "/s", "/q", path], timeout=900)
                    except Exception:
                        stats["errors"] += 1
                    if not os.path.exists(path):
                        stats["freed"] += size
                    else:
                        stats["errors"] += 1
            else:
                for path in cat["resolve"]():
                    if os.path.isfile(path):
                        freed, skipped = _delete_file(path, cutoff)
                        stats["freed"] += freed
                        stats["skipped"] += skipped
                    elif os.path.isdir(path):
                        _clear_dir(path, cutoff, stats)
            stats["categories"][cid] = stats["freed"] - freed_before
            if progress is not None:
                progress["done"] = progress.get("done", 0) + 1
    # Refresh sizes for the cleaned categories in the background.
    start_scan(force=True)
    return stats
