"""HyperClean — local desktop cleaner app (Windows).

Runs a tiny HTTP server bound to 127.0.0.1 and opens a chrome-less app window
using Edge/Chrome in --app mode. No third-party dependencies.
"""
from __future__ import annotations

import argparse
import ctypes
import json
import logging
import mimetypes
import os
import platform
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import count

from backend import apps, files, junk, ram
from backend.util import is_admin

APP_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(APP_DIR, "web")
VERSION = "1.0.0"

STATE = {"started": time.time(), "last_seen": 0.0, "port": 0, "shutdown_deadline": 0.0}
PORT = 8731
NO_BROWSER = False
DEV = False

JOBS: dict[str, dict] = {}
JOB_LOCK = threading.Lock()
JOB_SEQ = count(1)

log = logging.getLogger("hyperclean")


# ---------------------------------------------------------------- system info
def about_info() -> dict:
    def read(name: str) -> str:
        try:
            with open(os.path.join(APP_DIR, name), "r", encoding="utf-8") as fh:
                return fh.read(200_000)
        except OSError:
            return ""

    return {
        "version": VERSION,
        "copyright": "Copyright (c) 2026 rokasbutnorius",
        "license": read("LICENSE"),
        "privacy": read("PRIVACY.md"),
    }


def system_info() -> dict:
    try:
        import winreg

        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion",
        ) as key:
            build = str(winreg.QueryValueEx(key, "CurrentBuild")[0])
            display = str(winreg.QueryValueEx(key, "DisplayVersion")[0])
    except Exception:
        build, display = "0", ""

    mem = ram.memory()
    disk = shutil.disk_usage(os.environ.get("SystemDrive", "C:") + "\\")
    try:
        ed = platform.win32_edition() or ""
    except Exception:
        ed = ""
    edition = {"Core": "Home", "CoreSingleLanguage": "Home", "Professional": "Pro"}.get(ed, ed)
    try:
        uptime = ctypes.windll.kernel32.GetTickCount64() / 1000.0
    except Exception:
        uptime = 0.0
    try:
        build_num = int(build or 0)
    except ValueError:
        build_num = 0

    return {
        "app": "HyperClean",
        "version": VERSION,
        "user": os.environ.get("USERNAME", "there"),
        "host": socket.gethostname(),
        "os": f"Windows {'11' if build_num >= 22000 else '10'}",
        "edition": edition,
        "build": build,
        "release": display,
        "arch": "64-bit" if sys.maxsize > 2**32 else "32-bit",
        "admin": is_admin(),
        "ram": mem,
        "disk": {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": round(disk.used / disk.total * 100, 1) if disk.total else 0,
        },
        "uptime": int(uptime),
        "port": PORT,
    }


def start_junk_clean(ids: list[str]) -> dict:
    valid = [i for i in ids if i in junk.CATEGORY_MAP]
    if not valid:
        return {"error": "Pick at least one category to clean."}
    job_id = f"c{next(JOB_SEQ)}"
    job = {
        "id": job_id,
        "type": "clean",
        "state": "running",
        "total": len(valid),
        "done": 0,
        "current": "",
        "result": None,
        "started": time.time(),
        "finished": 0.0,
    }
    with JOB_LOCK:
        JOBS[job_id] = job

    def worker() -> None:
        try:
            result = junk.clean(valid, job)
            with JOB_LOCK:
                job["result"] = result
                job["state"] = "done"
                job["finished"] = time.time()
        except Exception as exc:  # pragma: no cover - defensive
            log.exception("clean failed")
            with JOB_LOCK:
                job["state"] = "error"
                job["error"] = str(exc)
                job["finished"] = time.time()

    threading.Thread(target=worker, daemon=True, name="junk-clean").start()
    return {"job": job_id, "total": len(valid)}


def get_job(job_id: str) -> dict | None:
    with JOB_LOCK:
        job = JOBS.get(job_id)
    if job:
        return job
    return apps.job(job_id)


# ---------------------------------------------------------------- elevation
def relaunch_as_admin() -> bool:
    python = sys.executable
    pythonw = os.path.join(os.path.dirname(python), "pythonw.exe")
    if os.path.exists(pythonw):
        python = pythonw
    params = f'"{os.path.join(APP_DIR, "app.py")}" --port {PORT} --wait-port --no-browser'
    try:
        rc = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", python, params, APP_DIR, 1
        )
    except Exception:
        return False
    if rc > 32:
        threading.Timer(1.2, lambda: os._exit(0)).start()
        return True
    return False


# ---------------------------------------------------------------- http server
class Handler(BaseHTTPRequestHandler):
    server_version = "HyperClean/" + VERSION
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):  # silence access log
        return

    def handle_one_request(self) -> None:
        try:
            super().handle_one_request()
        except (ConnectionResetError, ConnectionAbortedError, TimeoutError, OSError):
            self.close_connection = True

    def finish(self) -> None:
        try:
            super().finish()
        except OSError:
            pass

    # -- helpers ---------------------------------------------------------
    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            pass

    def _json(self, data, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False, default=str).encode("utf-8")
        self._send(status, body, "application/json; charset=utf-8")

    def _touch(self) -> None:
        STATE["last_seen"] = time.time()
        STATE["shutdown_deadline"] = 0.0

    def _read_json(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > 1_200_000:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except Exception:
            return {}

    def _guard(self) -> bool:
        if self.headers.get("X-HyperClean") != "1":
            self._json({"error": "forbidden"}, 403)
            return False
        return True

    # -- routing ---------------------------------------------------------
    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        if path.startswith("/api/"):
            self._touch()
        try:
            if path == "/api/system":
                self._json(system_info())
            elif path == "/api/overview":
                js = junk.status()
                aps = apps.status()
                fs = files.status()
                self._json(
                    {
                        "system": system_info(),
                        "junk": {"total": js["total"], "running": js["running"]},
                        "apps": aps["stats"],
                        "apps_status": aps["status"],
                        "files": {
                            "status": fs["status"],
                            "found": fs["found"],
                            "total_size": fs["total_size"],
                        },
                    }
                )
            elif path == "/api/ram/processes":
                self._json({"items": ram.processes(18), "mem": ram.memory()})
            elif path == "/api/junk":
                query = urllib.parse.parse_qs(parsed.query)
                if query.get("refresh"):
                    junk.start_scan(force=True)
                else:
                    junk.start_scan()
                self._json(junk.status())
            elif path == "/api/apps":
                query = urllib.parse.parse_qs(parsed.query)
                apps.start_scan(force=bool(query.get("refresh")))
                self._json(apps.status())
            elif path == "/api/files":
                query = urllib.parse.parse_qs(parsed.query)
                files.start_scan(force=bool(query.get("refresh")))
                self._json(files.status())
            elif path == "/api/about":
                self._json(about_info())
            elif path.startswith("/api/job/"):
                job = get_job(path[len("/api/job/"):])
                if not job:
                    self._json({"error": "unknown job"}, 404)
                else:
                    self._json(job)
            elif path.startswith("/api/"):
                self._json({"error": "not found"}, 404)
            else:
                self._static(path)
        except (BrokenPipeError, ConnectionResetError):
            return
        except Exception as exc:  # pragma: no cover - defensive
            log.exception("GET %s failed", path)
            self._json({"error": str(exc)}, 500)

    def do_POST(self) -> None:
        if not self._guard():
            return
        self._touch()
        path = urllib.parse.urlparse(self.path).path
        body = self._read_json()
        try:
            if path == "/api/ram/clean":
                self._json(ram.clean(deep=bool(body.get("deep"))))
            elif path == "/api/junk/scan":
                junk.start_scan(force=True)
                self._json(junk.status())
            elif path == "/api/junk/clean":
                self._json(start_junk_clean(list(body.get("ids") or [])))
            elif path == "/api/apps/uninstall":
                ids = [str(i) for i in (body.get("ids") or [])][:80]
                mode = "interactive" if body.get("mode") == "interactive" else "auto"
                self._json(apps.start_uninstall(ids, mode))
            elif path == "/api/apps/open":
                self._json({"ok": apps.open_location(str(body.get("id") or ""))})
            elif path == "/api/files/scan":
                files.start_scan(force=True)
                self._json(files.status())
            elif path == "/api/files/delete":
                ids = [str(i) for i in (body.get("ids") or [])][:500]
                self._json(files.delete(ids, permanent=bool(body.get("permanent"))))
            elif path == "/api/files/open":
                self._json({"ok": files.open_location(str(body.get("id") or ""))})
            elif path == "/api/elevate":
                self._json({"ok": relaunch_as_admin()})
            elif path == "/api/heartbeat":
                self._json({"ok": True})
            elif path == "/api/bye":
                # The window is closing. Give the page a few seconds so a reload
                # can cancel the shutdown with its first request.
                STATE["shutdown_deadline"] = time.time() + 6.0
                self._json({"ok": True})
            elif path == "/api/quit":
                self._json({"ok": True})
                threading.Timer(0.2, lambda: os._exit(0)).start()
            else:
                self._json({"error": "not found"}, 404)
        except (BrokenPipeError, ConnectionResetError):
            return
        except Exception as exc:  # pragma: no cover - defensive
            log.exception("POST %s failed", path)
            self._json({"error": str(exc)}, 500)

    def _static(self, path: str) -> None:
        rel = urllib.parse.unquote(path.lstrip("/")) or "index.html"
        full = os.path.normpath(os.path.join(WEB_DIR, rel))
        if not full.startswith(WEB_DIR + os.sep) or not os.path.isfile(full):
            self._send(404, b"Not found", "text/plain; charset=utf-8")
            return
        ctype = mimetypes.guess_type(full)[0] or "application/octet-stream"
        if full.endswith(".js"):
            ctype = "text/javascript; charset=utf-8"
        elif full.endswith(".svg"):
            ctype = "image/svg+xml"
        elif full.endswith(".html"):
            ctype = "text/html; charset=utf-8"
        elif full.endswith(".css"):
            ctype = "text/css; charset=utf-8"
        try:
            with open(full, "rb") as fh:
                data = fh.read()
        except OSError:
            self._send(404, b"Not found", "text/plain; charset=utf-8")
            return
        self._send(200, data, ctype)


# ---------------------------------------------------------------- launcher
def find_browser() -> str | None:
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    local = os.environ.get("LOCALAPPDATA", "")
    candidates = [
        os.path.join(pf86, r"Microsoft\Edge\Application\msedge.exe"),
        os.path.join(pf, r"Microsoft\Edge\Application\msedge.exe"),
        os.path.join(pf, r"Google\Chrome\Application\chrome.exe"),
        os.path.join(pf86, r"Google\Chrome\Application\chrome.exe"),
        os.path.join(local, r"Google\Chrome\Application\chrome.exe"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return None


def work_area() -> tuple[int, int]:
    try:
        return (
            ctypes.windll.user32.GetSystemMetrics(0),
            ctypes.windll.user32.GetSystemMetrics(1),
        )
    except Exception:
        return (1920, 1080)


def open_window(port: int) -> None:
    if NO_BROWSER:
        return
    browser = find_browser()
    url = f"http://127.0.0.1:{port}/"
    if not browser:
        webbrowser.open(url)
        return
    screen_w, screen_h = work_area()
    width = min(1240, max(960, int(screen_w * 0.82)))
    height = min(880, max(700, int(screen_h * 0.86)))
    x = max(0, (screen_w - width) // 2)
    y = max(0, (screen_h - height) // 2 - 16)
    profile = os.path.join(
        os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "HyperClean", "Profile"
    )
    os.makedirs(profile, exist_ok=True)
    args = [
        browser,
        f"--app={url}",
        f"--user-data-dir={profile}",
        f"--window-size={width},{height}",
        f"--window-position={x},{y}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-sync",
        "--disable-background-networking",
        "--disable-component-update",
        "--disable-features=Translate,TranslateUI,OutOfBlinkCors",
        "--disable-breakpad",
        "--hide-crash-restore-bubble",
        "--lang=en-US",
    ]
    try:
        subprocess.Popen(args, cwd=APP_DIR)
    except Exception:
        log.exception("could not launch browser window")
        webbrowser.open(url)


def watchdog(server: ThreadingHTTPServer) -> None:
    while True:
        time.sleep(1.0)
        now = time.time()
        deadline = STATE.get("shutdown_deadline") or 0.0
        if deadline and now >= deadline:
            server.shutdown()
            return
        last = STATE["last_seen"]
        if DEV:
            continue
        if last and now - last > 300:
            server.shutdown()
            return
        if not last and now - STATE["started"] > 180:
            server.shutdown()
            return


def bind_server(preferred: int) -> tuple[ThreadingHTTPServer, int]:
    last_error: Exception | None = None
    for offset in range(0, 26):
        port = preferred + offset
        try:
            httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            httpd.daemon_threads = True
            return httpd, int(httpd.server_address[1])
        except OSError as exc:
            last_error = exc
            continue
    raise RuntimeError(f"Could not bind a local port: {last_error}")


def bind_exact(port: int) -> ThreadingHTTPServer:
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    httpd.daemon_threads = True
    return httpd


def setup_logging() -> None:
    base = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "HyperClean")
    try:
        os.makedirs(base, exist_ok=True)
        logging.basicConfig(
            filename=os.path.join(base, "hyperclean.log"),
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(message)s",
        )
    except Exception:
        logging.basicConfig(level=logging.INFO)


def main() -> int:
    global PORT, NO_BROWSER, DEV
    parser = argparse.ArgumentParser(description="HyperClean")
    parser.add_argument("--port", type=int, default=8731)
    parser.add_argument("--port-file", default="")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--dev", action="store_true")
    parser.add_argument("--wait-port", action="store_true")
    parser.add_argument("--print-url", action="store_true")
    args = parser.parse_args()

    PORT = args.port
    NO_BROWSER = args.no_browser
    DEV = args.dev
    setup_logging()

    deadline = time.time() + (30 if args.wait_port else 0)
    httpd = None
    if args.wait_port:
        while True:
            try:
                httpd = bind_exact(PORT)
                break
            except OSError:
                if time.time() >= deadline:
                    log.error("port %s still busy, giving up", PORT)
                    return 1
                time.sleep(0.4)
    else:
        httpd, PORT = bind_server(PORT)

    STATE["port"] = PORT
    log.info("HyperClean %s listening on %s (admin=%s)", VERSION, PORT, is_admin())
    if args.port_file:
        try:
            with open(args.port_file, "w", encoding="utf-8") as fh:
                fh.write(str(PORT))
                fh.flush()
                os.fsync(fh.fileno())
        except OSError:
            log.exception("could not write port file")
    if args.print_url:
        print(f"http://127.0.0.1:{PORT}/", flush=True)

    threading.Thread(target=watchdog, args=(httpd,), daemon=True, name="watchdog").start()
    if not args.no_browser:
        threading.Timer(0.35, open_window, args=(PORT,)).start()
    try:
        httpd.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
