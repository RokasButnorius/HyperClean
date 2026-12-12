# HyperClean 1.0

A native Windows care app with a HyperOS-style interface: memory boost, unused-app removal,
big/old file clean-up and system junk cleaning. Local only — no accounts, no telemetry.

![HyperClean](web/icon.png)

## Install

1. Run **`release\HyperClean-Setup.exe`**.
2. It installs for your Windows account (no administrator rights needed), adds a Start-menu
   shortcut and a desktop shortcut.
3. Open **HyperClean** and use the tabs.

The installer bundles its own Python runtime, so Python does not need to be installed. It uses
Microsoft WebView2 for the window; Windows 11 already includes it.

**Uninstall:** Settings → Apps → HyperClean, or run
`%LOCALAPPDATA%\Programs\HyperClean\Uninstall.exe`. Removing it does not touch your personal
files or the Recycle Bin.

The installer is not code-signed, so Windows SmartScreen may warn on a fresh download.
Choose **More info → Run anyway**.

## What it does

**Memory**
- Live memory gauge and the top memory users.
- *Boost* asks Windows to trim each process working set (`EmptyWorkingSet`). Apps stay open.
- *Deep clean* additionally purges the standby page list. Requires administrator rights.

**Apps**
- Lists desktop apps with publisher, version, size and install date. Drivers, runtimes and
  redistributables are filtered out.
- Infers last use from Windows activity: UserAssist, Prefetch, Search RecentApps, running
  processes and the shell MUI cache.
- Filters: never used, no activity, 6+ months, 1+ year, recently used.
- Remove one app from its row or select many and uninstall in a batch. *Select unused* picks
  only never-used and 6+ month-old apps. System and security components are protected.

**Files**
- Scans Desktop, Documents, Downloads, Pictures, Videos and Music for large files (20 MB+) and
  files untouched for a year or more (1 MB+).
- Search, filters (all, large, old, Downloads, recent), sorting, per-row delete and bulk
  selection with *Select large files*.
- Skips hidden/system files, program and runtime folders, and the app's own files.
- Deleted files go to the **Recycle Bin**, so they can be restored.

**Cleanup**
- Ten junk categories with live sizes: user/Windows temp, browser caches, shader caches, crash
  reports, thumbnail cache, Recycle Bin, Windows Update leftovers, prefetch and `Windows.old`.
- Safe categories are pre-selected; advanced ones are labelled and confirmed.
- Files in use, and files written in the last two minutes, are skipped.

## Notes and limits

- **Administrator rights** unlock Windows Temp, the Windows Update cache, prefetch,
  `Windows.old` and silent batch uninstalls. Use *Restart as admin* in the banner. Without it,
  Windows asks for permission per uninstaller, and Prefetch history is unavailable, so
  command-line tools may show as *No activity* instead of a date.
- Uninstalling is delegated to each app's own uninstaller. HyperClean never deletes program
  folders directly. Uninstallers that need input open their own window and are reported as
  "needing a click".
- Usage is inferred from Windows records, not telemetry. Review the list before batch-removing.
- Microsoft Store / UWP apps are not listed in this version.
- Everything runs on `127.0.0.1`. Nothing is uploaded anywhere.

## Privacy and license

- **MIT License**, Copyright (c) 2026 **rokasbutnorius** — see `LICENSE`.
- **Privacy policy** — see `PRIVACY.md`. Both are also available from the app's footer.

## Build from source

```powershell
python app.py                 # development window (Edge/Chrome app mode)
python app.py --dev           # no auto-shutdown
python app.py --no-browser --print-url
```

Rebuild the native window host and the installer:

```powershell
csc /target:winexe /platform:x64 /win32icon:app.ico /win32manifest:native\app.manifest `
    /out:HyperClean.exe /r:System.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll `
    /r:Microsoft.Web.WebView2.Core.dll /r:Microsoft.Web.WebView2.WinForms.dll `
    native\HyperCleanHost.cs native\AssemblyInfo.cs

powershell -ExecutionPolicy Bypass -File build\build_setup.ps1
```

`build_setup.ps1` downloads the embeddable Python runtime, rebuilds the uninstaller and native
host, zips the payload and produces `release\HyperClean-Setup.exe`.

## Files

```
release/HyperClean-Setup.exe   one-file installer (bundled Python + app)
app.py                         local server, API and browser fallback launcher
backend/ram.py                 memory reporting, working-set trim, standby purge
backend/apps.py                registry inventory, usage heuristics, uninstall runner
backend/files.py               personal-file scan and Recycle Bin deletion
backend/junk.py                junk categories, scanning, safe deletion
backend/util.py                small Windows helpers
web/                           interface (HTML/CSS/JS)
native/                        C# WebView2 host, installer, uninstaller
tools/                         icon generator, self-test, window capture helper
build/build_setup.ps1          installer build script
LICENSE, PRIVACY.md            legal
```
