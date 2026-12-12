"""Installed application inventory, usage heuristics and uninstall runner."""
from __future__ import annotations

import codecs
import hashlib
import os
import re
import struct
import subprocess
import threading
import time
import winreg
from itertools import count

from . import ram
from .util import CREATE_NO_WINDOW, appdata, reg_values, split_command

UNINSTALL_ROOTS = [
    ("HKLM64", winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", winreg.KEY_WOW64_64KEY),
    ("HKLM32", winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", winreg.KEY_WOW64_32KEY),
    ("HKCU64", winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", winreg.KEY_WOW64_64KEY),
    ("HKCU32", winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", winreg.KEY_WOW64_32KEY),
]

SKIP_NAME = re.compile(
    r"^(update for|security update for|hotfix for|windows .*update|microsoft \.net framework .*(update|hotfix)|"
    r"microsoft edge update|google update helper|uninstall |uninst )",
    re.I,
)
DEPENDENCY = re.compile(
    r"(redistributable|\.net (framework|runtime|host|native host)|desktop runtime|webview2|"
    r"windows sdk|vcredist|directx|physx|simconnect|msxml|npcap|bonjour|application compatibility|"
    r"update health|python launcher|gameinput|add-in|xbox service|"
    r"driver|bluetooth|wireless|usbipd|usb device|virtual audio|virtual gamepad|spacedesk|pawnio)",
    re.I,
)
PROTECTED = re.compile(
    r"(microsoft edge|webview2|visual c\+\+|windows sdk|directx|antivirus|bitdefender|kaspersky|"
    r"norton|mcafee|malwarebytes|realvnc|anydesk|tailscale)",
    re.I,
)

UA_GUIDS = (
    "{CEBFF5CD-ACE2-4F4F-9178-9926F41749EA}",
    "{F4E57C4B-2036-45F0-A9AB-443BCFE33D9F}",
    "{75048700-EF1F-11D0-9888-006097DEACF9}",
)

_cache_lock = threading.Lock()
_cache = {
    "status": "idle",
    "items": [],
    "stats": {},
    "started": 0.0,
    "finished": 0.0,
    "error": "",
}
_records: dict[str, dict] = {}

_job_lock = threading.Lock()
_jobs: dict[str, dict] = {}
_job_seq = count(1)


def _filetime_to_ts(value: int) -> float:
    if value <= 0:
        return 0.0
    return max(0.0, (value - 116444736000000000) / 10_000_000)


def _userassist() -> dict:
    """Apps launched through Explorer, with run counts and last-run times."""
    out: dict = {}
    base = r"Software\Microsoft\Windows\CurrentVersion\Explorer\UserAssist"
    for guid in UA_GUIDS:
        path = f"{base}\\{guid}\\Count"
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as key:
                total = winreg.QueryInfoKey(key)[1]
                for i in range(total):
                    try:
                        name, data, _ = winreg.EnumValue(key, i)
                    except OSError:
                        continue
                    try:
                        decoded = codecs.encode(name, "rot13").lower()
                    except Exception:
                        continue
                    if not isinstance(data, (bytes, bytearray)) or len(data) < 20:
                        continue
                    runs = 0
                    ts = 0.0
                    if len(data) >= 68:
                        runs = struct.unpack_from("<I", data, 4)[0]
                        ts = _filetime_to_ts(struct.unpack_from("<Q", data, 60)[0])
                    if ts <= 0:
                        continue
                    key_name = os.path.basename(decoded)
                    prev = out.get(key_name)
                    if prev is None or ts > prev["ts"]:
                        out[key_name] = {"ts": ts, "runs": runs, "path": decoded}
        except OSError:
            continue
    return out


def _prefetch() -> dict:
    """Last launch time per executable, from Windows prefetch traces."""
    out: dict = {}
    root = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "Prefetch")
    try:
        it = os.scandir(root)
    except OSError:
        return out
    with it:
        for entry in it:
            if not entry.name.lower().endswith(".pf"):
                continue
            exe = entry.name[:-3].split("-")[0].lower()
            if not exe:
                continue
            try:
                ts = entry.stat(follow_symlinks=False).st_mtime
            except OSError:
                continue
            if ts > out.get(exe, 0.0):
                out[exe] = ts
    return out


def _recent_apps() -> dict:
    """Apps launched from Windows Search / Start, with last access times."""
    out: dict = {}
    base = r"Software\Microsoft\Windows\CurrentVersion\Search\RecentApps"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, base) as root:
            total = winreg.QueryInfoKey(root)[0]
            for i in range(total):
                try:
                    sub = winreg.EnumKey(root, i)
                except OSError:
                    continue
                try:
                    with winreg.OpenKey(root, sub) as key:
                        app_id = winreg.QueryValueEx(key, "AppId")[0]
                        raw = winreg.QueryValueEx(key, "LastAccessTime")[0]
                except OSError:
                    continue
                if isinstance(raw, (bytes, bytearray)) and len(raw) >= 8:
                    ts = _filetime_to_ts(struct.unpack_from("<Q", raw, 0)[0])
                elif isinstance(raw, int):
                    ts = _filetime_to_ts(raw)
                else:
                    continue
                if ts <= 0 or not app_id:
                    continue
                exe = os.path.basename(str(app_id).replace("/", "\\")).lower()
                if exe and ts > out.get(exe, 0.0):
                    out[exe] = ts
    except OSError:
        pass
    return out


def _muicache() -> set[str]:
    """Paths Windows has shown in the shell (weak 'was seen' evidence)."""
    values = reg_values(
        winreg.HKEY_CURRENT_USER,
        r"Software\Classes\Local Settings\Software\Microsoft\Windows\Shell\MuiCache",
    )
    out: set[str] = set()
    for name in values:
        lowered = name.lower()
        if lowered.endswith(".friendlyappname"):
            lowered = lowered[: -len(".friendlyappname")]
        out.add(lowered)
    return out


def _startup_names() -> set[str]:
    """Executables configured to start with Windows (auto-start apps are not 'unused')."""
    names: set[str] = set()
    run_paths = (
        r"Software\Microsoft\Windows\CurrentVersion\Run",
        r"Software\Microsoft\Windows\CurrentVersion\RunOnce",
    )
    for root, view in (
        (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_64KEY),
        (winreg.HKEY_LOCAL_MACHINE, winreg.KEY_WOW64_32KEY),
        (winreg.HKEY_CURRENT_USER, 0),
    ):
        for path in run_paths:
            for value in reg_values(root, path, view).values():
                if not isinstance(value, str):
                    continue
                parts = split_command(value)
                if not parts:
                    continue
                exe = parts[0].strip('"').lower()
                if exe.endswith(".exe"):
                    names.add(os.path.basename(exe))
    folders = (
        appdata("Microsoft", "Windows", "Start Menu", "Programs", "Startup"),
        os.path.join(
            os.environ.get("PROGRAMDATA", r"C:\ProgramData"),
            "Microsoft",
            "Windows",
            "Start Menu",
            "Programs",
            "Startup",
        ),
    )
    for folder in folders:
        try:
            it = os.scandir(folder)
        except OSError:
            continue
        with it:
            for entry in it:
                if entry.name.lower().endswith(".lnk"):
                    names.add(entry.name[:-4].lower())
    return names


def _exe_paths(rec: dict) -> list[str]:
    paths: list[str] = []

    def add(value: str) -> None:
        if not value:
            return
        value = value.strip().strip('"')
        if value.lower().endswith(".exe") and os.path.isfile(value):
            paths.append(value)

    icon = str(rec.get("DisplayIcon") or "")
    if icon:
        add(icon.split(",")[0].strip())

    uninstall = str(rec.get("UninstallString") or "")
    if uninstall:
        parts = split_command(uninstall)
        if parts:
            add(parts[0])

    def scan_dir(folder: str) -> None:
        if not folder or not os.path.isdir(folder) or folder.startswith("\\\\"):
            return
        if folder.lower().rstrip("\\") in (
            os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32").lower(),
            os.environ.get("SystemRoot", r"C:\Windows").lower(),
        ):
            return
        try:
            it = os.scandir(folder)
        except OSError:
            return
        seen = 0
        with it:
            for entry in it:
                seen += 1
                if seen > 120:
                    break
                try:
                    if entry.is_file(follow_symlinks=False) and entry.name.lower().endswith(".exe"):
                        paths.append(entry.path)
                except OSError:
                    continue

    location = str(rec.get("InstallLocation") or "").strip().strip('"')
    if location:
        scan_dir(location)
        for sub in ("bin", "cmd", "cli"):
            scan_dir(os.path.join(location, sub))
    for hint in list(paths):
        scan_dir(os.path.dirname(hint))
    return list(dict.fromkeys(paths))


NOISE_EXE = ("setup", "unins", "install", "update", "updater", "helper", "maintenance", "redist")


def _is_noise_exe(path: str) -> bool:
    base = os.path.basename(path).lower()
    return any(word in base for word in NOISE_EXE)


def _is_console_exe(path: str) -> bool:
    """Console programs are rarely launched via Explorer, so usage data is unreliable."""
    try:
        with open(path, "rb") as fh:
            data = fh.read(8192)
        if len(data) < 64 or data[:2] != b"MZ":
            return False
        pe = struct.unpack_from("<I", data, 0x3C)[0]
        if pe + 0x60 > len(data):
            with open(path, "rb") as fh:
                fh.seek(pe)
                data = fh.read(0x100)
            if data[:4] != b"PE\0\0":
                return False
            subsystem = struct.unpack_from("<H", data, 24 + 68)[0]
            return subsystem == 3
        if data[pe:pe + 4] != b"PE\0\0":
            return False
        return struct.unpack_from("<H", data, pe + 24 + 68)[0] == 3
    except (OSError, struct.error):
        return False


_NAME_STOP = {
    "microsoft",
    "windows",
    "corporation",
    "corp",
    "inc",
    "llc",
    "ltd",
    "limited",
    "gmbh",
    "the",
    "for",
    "and",
    "with",
    "version",
    "bit",
    "x64",
    "x86",
    "64",
    "32",
    "edition",
    "preview",
    "app",
    "application",
    "client",
    "desktop",
    "launcher",
    "service",
    "agent",
    "driver",
    "free",
    "portable",
    "software",
}

_SUFFIX_OK = {"app", "apps", "client", "desktop", "service", "sync", "win", "cli", "gui", "player", "pro"}


def _name_tokens(name: str) -> list[str]:
    raw = re.split(r"[^a-z0-9]+", str(name).lower())
    tokens = [t for t in raw if len(t) >= 4 and t not in _NAME_STOP]
    # compacted form helps "MstyStudio" / "TurboWarp" style names
    compact = "".join(t for t in raw if t)
    if compact and compact not in tokens:
        tokens.append(compact)
    return tokens


def _parse_install_date(value: str) -> float:
    try:
        text = str(value or "").strip()
        if len(text) >= 8 and text[:8].isdigit():
            return time.mktime(time.strptime(text[:8], "%Y%m%d"))
    except Exception:
        pass
    return 0.0


def _iter_uninstall_records():
    for hive_name, root, path, view in UNINSTALL_ROOTS:
        try:
            key = winreg.OpenKey(root, path, 0, winreg.KEY_READ | view)
        except OSError:
            continue
        with key:
            try:
                sub_count = winreg.QueryInfoKey(key)[0]
            except OSError:
                continue
            for i in range(sub_count):
                try:
                    sub_name = winreg.EnumKey(key, i)
                except OSError:
                    continue
                try:
                    with winreg.OpenKey(key, sub_name, 0, winreg.KEY_READ | view) as sub:
                        values = {}
                        count = winreg.QueryInfoKey(sub)[1]
                        for vi in range(count):
                            try:
                                name, data, _ = winreg.EnumValue(sub, vi)
                            except OSError:
                                continue
                            values[name] = data
                except OSError:
                    continue
                yield hive_name, view, f"{path}\\{sub_name}", values


def _record_for(hive_name: str, view: int, key_path: str, raw: dict) -> dict | None:
    name = str(raw.get("DisplayName") or "").strip()
    if not name or len(name) > 120:
        return None
    if SKIP_NAME.search(name) or DEPENDENCY.search(name):
        return None
    if str(raw.get("SystemComponent") or "") == "1":
        return None
    if raw.get("ParentKeyName"):
        return None
    if str(raw.get("ReleaseType") or "").lower() in ("security update", "update rollup", "hotfix"):
        return None
    uninstall = str(raw.get("UninstallString") or "").strip()
    quiet = str(raw.get("QuietUninstallString") or "").strip()
    if not uninstall and not quiet:
        return None

    app_id = hashlib.sha1(f"{hive_name}|{view}|{key_path}".encode("utf-8", "replace")).hexdigest()[:16]
    size_kb = raw.get("EstimatedSize")
    try:
        size = int(size_kb) * 1024 if size_kb not in (None, "") else 0
    except (TypeError, ValueError):
        size = 0
    version = str(raw.get("DisplayVersion") or "").strip()
    publisher = str(raw.get("Publisher") or "").strip()
    location = str(raw.get("InstallLocation") or "").strip().strip('"')
    exes = _exe_paths(raw)
    return {
        "id": app_id,
        "name": name,
        "publisher": publisher,
        "version": version,
        "size": max(0, size),
        "install_date": _parse_install_date(raw.get("InstallDate", "")),
        "location": location,
        "exes": exes,
        "uninstall": uninstall,
        "quiet_uninstall": quiet,
        "protected": bool(PROTECTED.search(name))
        or (publisher.lower() == "microsoft corporation" and "runtime" in name.lower()),
        "quiet": quiet_capable(uninstall or quiet),
        "key": key_path,
    }


def quiet_capable(raw: str) -> bool:
    parts = split_command(raw or "")
    if not parts:
        return False
    exe = os.path.basename(parts[0].strip('"')).lower()
    if exe in ("msiexec.exe", "msiexec"):
        return bool(re.search(r"\{[0-9a-fA-F\-]{36}\}", raw))
    if exe.startswith("unins") or exe.startswith("uninstall") or exe.startswith("uninst"):
        return True
    return False


def build_command(rec: dict, silent: bool) -> list[str] | None:
    raw = rec.get("quiet_uninstall") if silent and rec.get("quiet_uninstall") else rec.get("uninstall")
    if not raw:
        raw = rec.get("quiet_uninstall") or rec.get("uninstall")
    parts = split_command(raw or "")
    if not parts:
        return None
    exe = parts[0].strip('"')
    base = os.path.basename(exe).lower()
    if base in ("msiexec.exe", "msiexec"):
        match = re.search(r"\{[0-9a-fA-F\-]{36}\}", raw or "")
        if not match:
            return None
        cmd = [exe, "/X" + match.group(0)]
        if silent:
            cmd += ["/passive", "/norestart"]
        return cmd
    if not silent:
        return parts
    if re.match(r"^unins\d+\.exe$", base):
        return parts + ["/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"]
    if base.startswith("uninstall") or base == "uninst.exe":
        return parts + ["/S"]
    return parts


def _usage_maps() -> tuple[dict, dict, set[str]]:
    ua = _userassist()
    pf = _prefetch()
    recent = _recent_apps()
    mui = _muicache()
    merged: dict = {}
    for key, data in ua.items():
        merged[key] = {"ts": data["ts"], "runs": data["runs"]}
    for source in (pf, recent):
        for key, ts in source.items():
            entry = merged.get(key)
            if entry is None:
                merged[key] = {"ts": ts, "runs": 0}
            else:
                entry["ts"] = max(entry["ts"], ts)
    return merged, ua, mui


def _labels(ts: float) -> tuple[int | None, str]:
    if not ts:
        return None, "unknown"
    days = max(0, int((time.time() - ts) / 86400))
    if days <= 180:
        return days, "recent"
    return days, "stale"


def _match_stems(tokens: list[str], stems) -> list[str]:
    hits: list[str] = []
    for token in tokens:
        if token in stems:
            hits.append(token)
            continue
        if len(token) >= 5:
            for stem in stems:
                if stem.startswith(token) and stem[len(token):] in _SUFFIX_OK:
                    hits.append(stem)
    return list(dict.fromkeys(hits))


def _scan() -> None:
    try:
        usage, _ua, mui = _usage_maps()
        running = ram.running_names()
        startup = _startup_names()
        mui_basenames = {os.path.basename(p) for p in mui}
        stems: dict[str, dict] = {}
        for key, data in usage.items():
            stem = key[:-4] if key.endswith(".exe") else key
            entry = stems.get(stem)
            if entry is None or data["ts"] > entry["ts"]:
                stems[stem] = {"ts": data["ts"], "runs": data.get("runs", 0)}
            elif entry is not None:
                entry["runs"] = max(entry.get("runs", 0), data.get("runs", 0))
        running_stems = {n[:-4] if n.endswith(".exe") else n for n in running}
        records: dict[str, dict] = {}
        for hive_name, view, key_path, raw in _iter_uninstall_records():
            rec = _record_for(hive_name, view, key_path, raw)
            if not rec:
                continue
            dedupe = (rec["name"].lower(), rec["publisher"].lower(), rec["version"].lower())
            existing = records.get(f"{dedupe[0]}|{dedupe[1]}|{dedupe[2]}")
            if existing:
                # Prefer the entry that carries a real size / uninstaller.
                if rec["size"] > existing["size"]:
                    existing["size"] = rec["size"]
                if not existing["exes"] and rec["exes"]:
                    existing["exes"] = rec["exes"]
                continue
            records[f"{dedupe[0]}|{dedupe[1]}|{dedupe[2]}"] = rec

        items = []
        for rec in records.values():
            names = {os.path.basename(p).lower() for p in rec["exes"] if p}
            tokens = _name_tokens(rec["name"])
            best_ts = 0.0
            runs = 0
            for name in names:
                data = usage.get(name)
                if data:
                    best_ts = max(best_ts, data["ts"])
                    runs += data.get("runs", 0)
            for stem in _match_stems(tokens, stems):
                data = stems[stem]
                best_ts = max(best_ts, data["ts"])
                runs += int(data.get("runs") or 0)
            full_paths = {p.lower() for p in rec["exes"]}
            seen = (
                bool(names & mui_basenames)
                or bool(full_paths & mui)
                or any(f"{t}.exe" in mui_basenames for t in tokens)
            )
            is_running = (
                bool(names & running)
                or bool(_match_stems(tokens, running_stems))
            )
            is_startup = (
                bool(names & startup)
                or any(f"{t}.exe" in startup for t in tokens)
            )
            days, state = _labels(best_ts)
            clean_exes = [p for p in rec["exes"] if not _is_noise_exe(p)]
            chosen_exe = clean_exes[0] if clean_exes else (rec["exes"][0] if rec["exes"] else "")
            related = [p for p in clean_exes if any(t in os.path.basename(p).lower() for t in tokens)]
            console_like = bool(related) and any(_is_console_exe(p) for p in related)
            if rec["protected"]:
                group = "protected"
            elif is_running:
                best_ts = time.time()
                days, state = 0, "recent"
                group = "recent"
            elif best_ts:
                group = state
            elif seen or is_startup:
                group = "unknown"
            elif names:
                group = "unknown" if console_like else "never"
            else:
                group = "unknown"
            item = dict(rec)
            item.pop("quiet_uninstall", None)
            item.pop("uninstall", None)
            item.pop("exes", None)
            item.update(
                {
                    "last_used": best_ts or None,
                    "days_unused": days,
                    "runs": runs,
                    "group": group,
                    "location": rec["location"],
                    "exe": chosen_exe,
                    "running": is_running,
                }
            )
            items.append(item)

        items.sort(key=lambda i: (-i["size"], i["name"].lower()))
        stats = {
            "all": len(items),
            "never": sum(1 for i in items if i["group"] == "never"),
            "unknown": sum(1 for i in items if i["group"] == "unknown"),
            "stale": sum(1 for i in items if i["group"] == "stale"),
            "recent": sum(1 for i in items if i["group"] == "recent"),
            "protected": sum(1 for i in items if i["group"] == "protected"),
            "size_never": sum(i["size"] for i in items if i["group"] == "never"),
            "size_unused": sum(
                i["size"] for i in items if i["group"] in ("never", "unknown", "stale")
            ),
        }
        with _cache_lock:
            _cache.update(items=items, stats=stats, status="ready", finished=time.time(), error="")
            _records.clear()
            _records.update({i["id"]: {**i, "uninstall": i.get("uninstall") or "", "quiet_uninstall": i.get("quiet_uninstall") or ""} for i in items})
            # keep raw uninstall strings from the records
            for rec in records.values():
                _records[rec["id"]]["uninstall"] = rec["uninstall"]
                _records[rec["id"]]["quiet_uninstall"] = rec.get("quiet_uninstall", "")
    except Exception as exc:  # pragma: no cover - defensive
        with _cache_lock:
            _cache.update(status="error", error=str(exc), finished=time.time())


def start_scan(force: bool = False) -> None:
    with _cache_lock:
        if _cache["status"] == "scanning":
            return
        age = time.time() - _cache["finished"]
        if _cache["status"] == "ready" and not force and age < 600:
            return
        _cache["status"] = "scanning"
        _cache["started"] = time.time()
    threading.Thread(target=_scan, daemon=True, name="app-scan").start()


def status() -> dict:
    with _cache_lock:
        return {
            "status": _cache["status"],
            "items": list(_cache["items"]),
            "stats": dict(_cache["stats"]),
            "error": _cache["error"],
            "scanned_at": _cache["finished"],
        }


def open_location(app_id: str) -> bool:
    rec = _records.get(app_id)
    if not rec:
        return False
    target = rec.get("location") or (os.path.dirname(rec.get("exe") or ""))
    if target and os.path.isdir(target):
        try:
            subprocess.Popen(["explorer.exe", os.path.normpath(target)])
            return True
        except Exception:
            return False
    return False


def start_uninstall(ids: list[str], mode: str = "auto") -> dict:
    targets = []
    for app_id in ids:
        rec = _records.get(app_id)
        if rec and not rec.get("protected"):
            targets.append(rec)
    if not targets:
        return {"error": "No removable apps were selected."}

    job_id = f"u{next(_job_seq)}"
    job = {
        "id": job_id,
        "type": "uninstall",
        "state": "running",
        "mode": mode,
        "total": len(targets),
        "done": 0,
        "current": "",
        "log": [],
        "removed": [],
        "failed": [],
        "manual": [],
        "started": time.time(),
        "finished": 0.0,
    }
    with _job_lock:
        _jobs[job_id] = job

    def worker() -> None:
        for rec in targets:
            with _job_lock:
                job["current"] = rec["name"]
            cmd = build_command(rec, silent=(mode != "interactive"))
            if not cmd:
                with _job_lock:
                    job["failed"].append({"name": rec["name"], "reason": "No uninstall command found"})
                    job["done"] += 1
                continue
            silent = mode != "interactive" and rec.get("quiet", True)
            try:
                proc = subprocess.Popen(
                    cmd,
                    creationflags=0 if mode == "interactive" else CREATE_NO_WINDOW,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                if mode == "interactive" or not silent:
                    with _job_lock:
                        job["log"].append(f"Opened uninstaller for {rec['name']} — finish it in its window.")
                        job["manual"].append(rec["name"])
                else:
                    try:
                        code = proc.wait(timeout=900)
                        with _job_lock:
                            if code in (0, 3010, 1641):
                                job["removed"].append(rec["name"])
                            else:
                                job["failed"].append(
                                    {"name": rec["name"], "reason": f"Uninstaller exit code {code}"}
                                )
                    except subprocess.TimeoutExpired:
                        with _job_lock:
                            job["failed"].append({"name": rec["name"], "reason": "Timed out"})
            except Exception as exc:
                with _job_lock:
                    job["failed"].append({"name": rec["name"], "reason": str(exc)})
            with _job_lock:
                job["done"] += 1
        with _job_lock:
            job["state"] = "done"
            job["finished"] = time.time()
        start_scan(force=True)

    threading.Thread(target=worker, daemon=True, name="uninstall-job").start()
    return {"job": job_id, "total": len(targets), "mode": mode}


def job(job_id: str) -> dict | None:
    with _job_lock:
        data = _jobs.get(job_id)
        return dict(data) if data else None
