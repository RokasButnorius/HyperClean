"""Personal file discovery and safe removal (Recycle Bin aware)."""
from __future__ import annotations

import ctypes
import hashlib
import os
import threading
import time
import winreg
from ctypes import wintypes

MB = 1024 * 1024
GB = 1024 * MB

MIN_SIZE = 20 * MB
OLD_AGE = 365 * 86400
OLD_MIN_SIZE = 1 * MB
MAX_ITEMS = 2500
MAX_SECONDS = 90
MAX_DEPTH = 10

SKIP_DIRS = {
    "appdata",
    "node_modules",
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".cache",
    "cache",
    "temp",
    "tmp",
    ".next",
    ".nuxt",
    ".gradle",
    "target",
    "__macosx",
    "$recycle.bin",
    "system volume information",
    ".idea",
    ".vscode",
    "site-packages",
    "dist-packages",
    "packages",
    "pkg",
    "deps",
    "vendor",
    "lib",
    "libs",
    "include",
    "runtime",
    "system",
    "bin",
    "obj",
    "dist",
    "build",
    "publish",
    "plugins",
    "resources",
    "locales",
    "locale",
    "python",
    ".nuget",
    "x64",
    "x86",
    "win64",
    "win32",
}

SKIP_EXT = {
    "dll",
    "pyd",
    "so",
    "sys",
    "pak",
    "asar",
    "jar",
    "class",
    "pyc",
    "pyo",
    "ja",
    "mar",
    "woff",
    "woff2",
    "ttf",
    "otf",
    "eot",
}

IMAGE_EXT = {"jpg", "jpeg", "png", "gif", "bmp", "webp", "heic", "tif", "tiff", "svg", "raw", "cr2", "nef"}
VIDEO_EXT = {"mp4", "mkv", "mov", "avi", "wmv", "flv", "webm", "m4v", "mpg", "mpeg", "ts"}
AUDIO_EXT = {"mp3", "wav", "flac", "aac", "ogg", "wma", "m4a", "opus"}
DOC_EXT = {"pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx", "txt", "rtf", "csv", "md", "epub"}
ARCHIVE_EXT = {"zip", "rar", "7z", "tar", "gz", "bz2", "xz", "iso", "img"}
CODE_EXT = {"exe", "msi", "ps1", "bat", "cmd", "js", "ts", "py", "json", "html", "css", "lua", "c", "cpp", "cs", "java", "sh"}
APP_EXT = {"exe", "msi", "msix", "appx"}

_lock = threading.Lock()
_state = {
    "status": "idle",
    "started": 0.0,
    "finished": 0.0,
    "seen": 0,
    "found": 0,
    "total_size": 0,
    "current": "",
    "items": [],
    "error": "",
    "truncated": False,
}
_index: dict[str, dict] = {}


def _shell_folder(value_name: str, fallback: str) -> str:
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders",
        ) as key:
            raw = winreg.QueryValueEx(key, value_name)[0]
        path = os.path.expandvars(raw)
        if os.path.isdir(path):
            return os.path.normpath(path)
    except OSError:
        pass
    return os.path.normpath(os.path.expanduser(fallback))


def roots() -> list[str]:
    candidates = [
        _shell_folder("Desktop", "~/Desktop"),
        _shell_folder("Personal", "~/Documents"),
        _shell_folder("{374DE290-123F-4565-9164-39C4925E467B}", "~/Downloads"),
        _shell_folder("My Pictures", "~/Pictures"),
        _shell_folder("My Video", "~/Videos"),
        _shell_folder("My Music", "~/Music"),
    ]
    out: list[str] = []
    for path in candidates:
        if os.path.isdir(path) and path not in out:
            out.append(path)
    return out


def _own_dir() -> str:
    return os.path.normcase(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _is_allowed_root(path: str) -> bool:
    target = os.path.normcase(os.path.abspath(path))
    own = _own_dir()
    if target == own or target.startswith(own + os.sep):
        return False
    for root in roots():
        base = os.path.normcase(os.path.abspath(root))
        if target == base or target.startswith(base + os.sep):
            return True
    return False


def _is_allowed_file(path: str) -> bool:
    if not path or not _is_allowed_root(path):
        return False
    try:
        if os.path.islink(path) or not os.path.isfile(path):
            return False
        attrs = os.stat(path, follow_symlinks=False).st_file_attributes
        if attrs & 0x2 or attrs & 0x4:  # hidden / system
            return False
    except OSError:
        return False
    return True


def _kind(name: str) -> str:
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if ext in APP_EXT:
        return "app"
    if ext in IMAGE_EXT:
        return "image"
    if ext in VIDEO_EXT:
        return "video"
    if ext in AUDIO_EXT:
        return "audio"
    if ext in DOC_EXT:
        return "doc"
    if ext in ARCHIVE_EXT:
        return "archive"
    if ext in CODE_EXT:
        return "code"
    return "file"


def _item_id(path: str) -> str:
    return hashlib.sha1(os.path.normcase(path).encode("utf-8", "replace")).hexdigest()[:16]


def _scan_worker() -> None:
    started = time.time()
    deadline = started + MAX_SECONDS
    downloads = os.path.normcase(_shell_folder("{374DE290-123F-4565-9164-39C4925E467B}", "~/Downloads"))
    found: list[dict] = []
    seen = 0
    found_bytes = 0
    truncated = False
    errors = 0

    for root in roots():
        if time.time() > deadline:
            truncated = True
            break
        with _lock:
            _state["current"] = root
        root_norm = os.path.normcase(root)
        stack: list[tuple[str, int]] = [(root, 0)]
        while stack:
            current, depth = stack.pop()
            if time.time() > deadline:
                truncated = True
                break
            try:
                it = os.scandir(current)
            except OSError:
                errors += 1
                continue
            with it:
                for entry in it:
                    if time.time() > deadline:
                        truncated = True
                        break
                    try:
                        if entry.is_symlink():
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            if depth >= MAX_DEPTH:
                                continue
                            if entry.name.lower() in SKIP_DIRS:
                                continue
                            attrs = entry.stat(follow_symlinks=False).st_file_attributes
                            if attrs & 0x2 or attrs & 0x4 or attrs & 0x400:
                                continue
                            stack.append((entry.path, depth + 1))
                            continue
                        if not entry.is_file(follow_symlinks=False):
                            continue
                        if entry.name.startswith("~$"):
                            continue
                        ext = entry.name.rsplit(".", 1)[-1].lower() if "." in entry.name else ""
                        if ext in SKIP_EXT:
                            continue
                        stat = entry.stat(follow_symlinks=False)
                        attrs = stat.st_file_attributes
                        if attrs & 0x2 or attrs & 0x4:
                            continue
                        size = int(stat.st_size)
                        age = max(0, int((time.time() - stat.st_mtime) / 86400))
                        seen += 1
                        if seen % 250 == 0:
                            with _lock:
                                _state["seen"] = seen
                                _state["found"] = len(found)
                                _state["total_size"] = found_bytes
                        if not (size >= MIN_SIZE or (size >= OLD_MIN_SIZE and age >= 365)):
                            continue
                        if len(found) >= MAX_ITEMS:
                            truncated = True
                            break
                        name = entry.name
                        found.append(
                            {
                                "id": _item_id(entry.path),
                                "name": name,
                                "path": entry.path,
                                "dir": current,
                                "size": size,
                                "mtime": float(stat.st_mtime),
                                "age_days": age,
                                "kind": _kind(name),
                                "ext": name.rsplit(".", 1)[-1].lower() if "." in name else "",
                                "downloads": os.path.normcase(entry.path).startswith(downloads + os.sep),
                            }
                        )
                        found_bytes += size
                    except OSError:
                        errors += 1
            if truncated and len(found) >= MAX_ITEMS:
                break
        if truncated and len(found) >= MAX_ITEMS:
            break

    total = sum(i["size"] for i in found)
    with _lock:
        _state.update(
            status="ready",
            finished=time.time(),
            seen=seen,
            found=len(found),
            total_size=total,
            current="",
            items=found,
            error=f"{errors} folders could not be read" if errors else "",
            truncated=truncated,
        )
        _index.clear()
        _index.update({i["id"]: i for i in found})


def start_scan(force: bool = False) -> None:
    with _lock:
        if _state["status"] == "scanning":
            return
        if _state["status"] == "ready" and not force and time.time() - _state["finished"] < 120:
            return
        _state.update(
            status="scanning",
            started=time.time(),
            finished=0.0,
            seen=0,
            found=0,
            total_size=0,
            current="",
            items=[],
            error="",
            truncated=False,
        )
        _index.clear()
    threading.Thread(target=_scan_worker, daemon=True, name="file-scan").start()


def status() -> dict:
    with _lock:
        items = list(_state["items"])
        data = {k: _state[k] for k in ("status", "started", "finished", "seen", "found", "total_size", "current", "error", "truncated")}
    data["items"] = items
    data["roots"] = roots()
    return data


class SHFILEOPSTRUCTW(ctypes.Structure):
    _fields_ = [
        ("hwnd", wintypes.HWND),
        ("wFunc", wintypes.UINT),
        ("pFrom", wintypes.LPCWSTR),
        ("pTo", wintypes.LPCWSTR),
        ("fFlags", wintypes.WORD),
        ("fAnyOperationsAborted", wintypes.BOOL),
        ("hNameMappings", ctypes.c_void_p),
        ("lpszProgressTitle", wintypes.LPCWSTR),
    ]


FO_DELETE = 3
FOF_SILENT = 0x0004
FOF_NOCONFIRMATION = 0x0010
FOF_ALLOWUNDO = 0x0040
FOF_NOERRORUI = 0x0400
FOF_NOCONFIRMMKDIR = 0x0200


def _recycle(paths: list[str]) -> int:
    if not paths:
        return 1
    source = "\0".join(paths) + "\0\0"
    op = SHFILEOPSTRUCTW()
    op.hwnd = None
    op.wFunc = FO_DELETE
    op.pFrom = source
    op.pTo = None
    op.fFlags = FOF_ALLOWUNDO | FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI | FOF_NOCONFIRMMKDIR
    try:
        return int(ctypes.windll.shell32.SHFileOperationW(ctypes.byref(op)))
    except Exception:
        return 1


def delete(ids: list[str], permanent: bool = False) -> dict:
    with _lock:
        targets = []
        for item_id in ids:
            item = _index.get(item_id)
            if item and _is_allowed_file(item["path"]):
                targets.append(item)
    if not targets:
        return {"error": "Nothing removable was selected.", "freed": 0, "removed": 0}

    paths = [item["path"] for item in targets]
    if permanent:
        for path in paths:
            try:
                os.unlink(path)
            except OSError:
                pass
        code = 0
    else:
        code = _recycle(paths)

    removed = [item for item in targets if not os.path.exists(item["path"])]
    freed = sum(item["size"] for item in removed)
    removed_ids = {item["id"] for item in removed}
    with _lock:
        _state["items"] = [i for i in _state["items"] if i["id"] not in removed_ids]
        _state["found"] = len(_state["items"])
        _state["total_size"] = max(0, _state["total_size"] - freed)
        for item_id in removed_ids:
            _index.pop(item_id, None)
    return {
        "freed": freed,
        "removed": len(removed),
        "failed": len(targets) - len(removed),
        "code": code,
        "permanent": bool(permanent),
    }


def open_location(item_id: str) -> bool:
    with _lock:
        item = _index.get(item_id)
    if not item:
        return False
    path = item["path"]
    if not os.path.exists(path):
        return False
    try:
        import subprocess

        subprocess.Popen(["explorer.exe", "/select,", os.path.normpath(path)])
        return True
    except Exception:
        return False
