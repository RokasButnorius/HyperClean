"""Shared Windows helpers for HyperClean."""
from __future__ import annotations

import ctypes
import os
import subprocess
import winreg
from ctypes import wintypes

CREATE_NO_WINDOW = 0x08000000
CREATE_NEW_PROCESS_GROUP = 0x00000200


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def run(cmd: list[str], timeout: int = 90) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        errors="replace",
        timeout=timeout,
        creationflags=CREATE_NO_WINDOW,
    )


def powershell(script: str, timeout: int = 90) -> subprocess.CompletedProcess:
    return run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            script,
        ],
        timeout=timeout,
    )


def localappdata(*parts: str) -> str:
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(base, *parts)


def appdata(*parts: str) -> str:
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return os.path.join(base, *parts)


def reg_values(root: int, path: str, view: int = 0) -> dict:
    """Read all values of a registry key, tolerating missing keys."""
    out: dict = {}
    try:
        with winreg.OpenKey(root, path, 0, winreg.KEY_READ | view) as key:
            count = winreg.QueryInfoKey(key)[1]
            for i in range(count):
                try:
                    name, data, _typ = winreg.EnumValue(key, i)
                except OSError:
                    continue
                out[name] = data
    except OSError:
        pass
    return out


def split_command(line: str) -> list[str]:
    """Split a Windows command line the way the shell would."""
    if not line:
        return []
    try:
        shell32 = ctypes.windll.shell32
        shell32.CommandLineToArgvW.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_int)]
        shell32.CommandLineToArgvW.restype = ctypes.POINTER(wintypes.LPWSTR)
        argc = ctypes.c_int(0)
        argv = shell32.CommandLineToArgvW(line, ctypes.byref(argc))
        if not argv:
            return line.split()
        try:
            return [argv[i] for i in range(argc.value)]
        finally:
            ctypes.windll.kernel32.LocalFree(argv)
    except Exception:
        return line.split()


def human_size(num: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(num) < 1024.0:
            return f"{num:.0f} {unit}" if unit == "B" else f"{num:.1f} {unit}"
        num /= 1024.0
    return f"{num:.1f} PB"
