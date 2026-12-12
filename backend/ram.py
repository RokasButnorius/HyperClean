"""Physical memory reporting and working-set trimming for Windows."""
from __future__ import annotations

import ctypes
import os
import time
from ctypes import wintypes

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
psapi = ctypes.WinDLL("psapi", use_last_error=True)
advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)


class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", wintypes.DWORD),
        ("dwMemoryLoad", wintypes.DWORD),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("cb", wintypes.DWORD),
        ("PageFaultCount", wintypes.DWORD),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_SET_QUOTA = 0x0100
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
PROCESS_VM_READ = 0x0010

psapi.GetProcessMemoryInfo.argtypes = [
    wintypes.HANDLE,
    ctypes.POINTER(PROCESS_MEMORY_COUNTERS),
    wintypes.DWORD,
]
psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
kernel32.QueryFullProcessImageNameW.argtypes = [
    wintypes.HANDLE,
    wintypes.DWORD,
    wintypes.LPWSTR,
    ctypes.POINTER(wintypes.DWORD),
]
kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL

# Friendly names for common memory hogs (cosmetic only).
DISPLAY_NAMES = {
    "msedge": "Microsoft Edge",
    "chrome": "Google Chrome",
    "firefox": "Firefox",
    "brave": "Brave",
    "opera": "Opera",
    "powershell": "PowerShell",
    "opencode-cli": "OpenCode CLI",
    "opencode": "OpenCode",
    "code": "Visual Studio Code",
    "devenv": "Visual Studio",
    "explorer": "Windows Explorer",
    "svchost": "Windows Services",
    "dwm": "Desktop Window Manager",
    "discord": "Discord",
    "spotify": "Spotify",
    "steam": "Steam",
    "steamwebhelper": "Steam Web Helper",
    "epicgameslauncher": "Epic Games",
    "riotclientservices": "Riot Client",
    "vlc": "VLC",
    "obs64": "OBS Studio",
    "teams": "Microsoft Teams",
    "ms-teams": "Microsoft Teams",
    "slack": "Slack",
    "zoom": "Zoom",
    "node": "Node.js",
    "python": "Python",
    "pythonw": "Python",
    "robloxplayerbeta": "Roblox",
    "robloxstudiobeta": "Roblox Studio",
    "nvidia share": "NVIDIA Share",
    "nvcontainer": "NVIDIA",
    "memcompression": "Memory Compression",
    "registry": "Registry",
    "searchhost": "Windows Search",
    "startmenuexperiencehost": "Start Menu",
    "shellexperiencehost": "Shell Experience",
    "textinputhost": "Text Input",
    "lockapp": "Lock Screen",
    "systemsettings": "Settings",
}


def memory() -> dict:
    stat = MEMORYSTATUSEX()
    stat.dwLength = ctypes.sizeof(stat)
    if not kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
        raise OSError("GlobalMemoryStatusEx failed")
    total = int(stat.ullTotalPhys)
    avail = int(stat.ullAvailPhys)
    used = max(0, total - avail)
    return {
        "total": total,
        "avail": avail,
        "used": used,
        "percent": round(used / total * 100, 1) if total else 0.0,
    }


def _collect_pids() -> list[int]:
    arr = (wintypes.DWORD * 8192)()
    needed = wintypes.DWORD()
    if not psapi.EnumProcesses(arr, ctypes.sizeof(arr), ctypes.byref(needed)):
        return []
    count = needed.value // ctypes.sizeof(wintypes.DWORD)
    return [arr[i] for i in range(count)]


def _open(pid: int, extra: int = 0):
    access = PROCESS_QUERY_LIMITED_INFORMATION | extra
    handle = kernel32.OpenProcess(access, False, pid)
    if handle:
        return handle
    return kernel32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ | extra, False, pid)


def _exe_path(handle) -> str:
    buf = ctypes.create_unicode_buffer(1024)
    size = wintypes.DWORD(1024)
    if kernel32.QueryFullProcessImageNameW(handle, 0, buf, ctypes.byref(size)):
        return buf.value
    return ""


def _working_set(handle) -> int:
    counters = PROCESS_MEMORY_COUNTERS()
    counters.cb = ctypes.sizeof(counters)
    if psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
        return int(counters.WorkingSetSize)
    return 0


def _display(name: str) -> str:
    key = name.lower()
    if key in DISPLAY_NAMES:
        return DISPLAY_NAMES[key]
    pretty = name.replace("_", " ").replace("-", " ").strip()
    return pretty[:1].upper() + pretty[1:] if pretty else "Unknown"


def running_names() -> set[str]:
    """Basenames of every running executable (used as a 'used right now' signal)."""
    names: set[str] = set()
    for pid in _collect_pids():
        if pid in (0, 4):
            continue
        handle = _open(pid)
        if not handle:
            continue
        try:
            path = _exe_path(handle)
        finally:
            kernel32.CloseHandle(handle)
        if path:
            names.add(os.path.basename(path).lower())
    return names


def processes(limit: int = 40) -> list[dict]:
    """Aggregate working-set usage by executable name."""
    grouped: dict[str, dict] = {}
    me = os.getpid()
    for pid in _collect_pids():
        if pid in (0, 4, me):
            continue
        handle = _open(pid)
        if not handle:
            continue
        try:
            path = _exe_path(handle)
            if not path:
                continue
            ws = _working_set(handle)
        finally:
            kernel32.CloseHandle(handle)
        if ws <= 0:
            continue
        name = os.path.basename(path)
        if not name:
            continue
        key = name.lower()
        entry = grouped.get(key)
        if entry is None:
            grouped[key] = entry = {
                "key": key,
                "name": name[:-4] if key.endswith(".exe") else name,
                "display": _display(name[:-4] if key.endswith(".exe") else name),
                "mem": 0,
                "procs": 0,
            }
        entry["mem"] += ws
        entry["procs"] += 1
    items = sorted(grouped.values(), key=lambda x: x["mem"], reverse=True)[:limit]
    return items


def _enable_privilege(name: str) -> bool:
    try:
        advapi32.OpenProcessToken.argtypes = [
            wintypes.HANDLE,
            wintypes.DWORD,
            ctypes.POINTER(wintypes.HANDLE),
        ]
        token = wintypes.HANDLE()
        if not advapi32.OpenProcessToken(
            kernel32.GetCurrentProcess(), 0x20 | 0x08, ctypes.byref(token)
        ):
            return False

        class LUID(ctypes.Structure):
            _fields_ = [("LowPart", wintypes.DWORD), ("HighPart", wintypes.LONG)]

        class LUID_AND_ATTRIBUTES(ctypes.Structure):
            _fields_ = [("Luid", LUID), ("Attributes", wintypes.DWORD)]

        class TOKEN_PRIVILEGES(ctypes.Structure):
            _fields_ = [
                ("PrivilegeCount", wintypes.DWORD),
                ("Privileges", LUID_AND_ATTRIBUTES * 1),
            ]

        luid = LUID()
        if not advapi32.LookupPrivilegeValueW(None, name, ctypes.byref(luid)):
            return False
        tp = TOKEN_PRIVILEGES()
        tp.PrivilegeCount = 1
        tp.Privileges[0].Luid = luid
        tp.Privileges[0].Attributes = 0x2  # SE_PRIVILEGE_ENABLED
        res = advapi32.AdjustTokenPrivileges(
            token, False, ctypes.byref(tp), ctypes.sizeof(tp), None, None
        )
        kernel32.CloseHandle(token)
        return bool(res)
    except Exception:
        return False


def purge_standby() -> bool:
    """Ask the kernel to purge the standby page list (needs admin)."""
    if not _enable_privilege("SeProfileSingleProcessPrivilege"):
        return False
    try:
        ntdll = ctypes.WinDLL("ntdll")
        command = ctypes.c_int(5)  # MemoryPurgeStandbyList
        status = ntdll.NtSetSystemInformation(0x50, ctypes.byref(command), ctypes.sizeof(command))
        return status == 0
    except Exception:
        return False


def clean(deep: bool = False) -> dict:
    """Trim every accessible process working set and optionally purge standby memory."""
    before = memory()
    trimmed = skipped = 0
    freed_by_name: dict[str, int] = {}
    me = os.getpid()

    for pid in _collect_pids():
        if pid in (0, 4, me):
            continue
        handle = _open(pid, PROCESS_SET_QUOTA)
        if not handle:
            skipped += 1
            continue
        try:
            path = _exe_path(handle)
            name = os.path.basename(path) if path else f"pid {pid}"
            name = name[:-4] if name.lower().endswith(".exe") else name
            before_ws = _working_set(handle)
            ok = bool(psapi.EmptyWorkingSet(handle))
            after_ws = _working_set(handle)
            if ok:
                trimmed += 1
                delta = max(0, before_ws - after_ws)
                freed_by_name[name] = freed_by_name.get(name, 0) + delta
            else:
                skipped += 1
        except Exception:
            skipped += 1
        finally:
            kernel32.CloseHandle(handle)

    deep_done = purge_standby() if deep else False
    time.sleep(0.35)
    after = memory()

    top = sorted(freed_by_name.items(), key=lambda kv: kv[1], reverse=True)[:6]
    freed = max(0, int(before["used"]) - int(after["used"]))
    return {
        "freed": freed,
        "used_before": before["used"],
        "used_after": after["used"],
        "avail_after": after["avail"],
        "trimmed": trimmed,
        "skipped": skipped,
        "deep": bool(deep_done),
        "top": [{"name": n, "freed": v} for n, v in top if v > 0],
    }
