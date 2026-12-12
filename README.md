# HyperClean 1.0

[![Build](https://github.com/RokasButnorius/HyperClean/actions/workflows/build.yml/badge.svg)](https://github.com/RokasButnorius/HyperClean/actions/workflows/build.yml)

A native Windows care app with a HyperOS-style interface: memory boost, unused-app removal,
big/old file clean-up and system junk cleaning. Local only — no accounts, no telemetry.

![HyperClean](web/icon.png)

## Download

**[Latest release](https://github.com/RokasButnorius/HyperClean/releases/latest)** — every file
in the release is compiled from this repository by the public GitHub Actions workflow.

- **`HyperClean-Setup.exe`** — installs for the current Windows account, adds Start-menu and
  desktop shortcuts, and registers an uninstaller. No administrator rights needed.
- **`HyperClean-Portable.zip`** — unzip anywhere, run `HyperClean.exe`. Nothing is installed.
- **`CHECKSUMS.txt`** — SHA-256 hashes for both files.

Both builds bundle their own Python runtime, so Python does not need to be installed. They use
Microsoft WebView2 for the window; Windows 11 already includes it.

The binaries are not code-signed, so Windows SmartScreen may warn on first run.
Choose **More info → Run anyway**, or build it yourself from source (below).
The GitHub Actions run also publishes a signed build provenance attestation that can be
checked with `gh attestation verify HyperClean-Setup.exe --repo RokasButnorius/HyperClean`.

**Uninstall (installed build):** Settings → Apps → HyperClean, or run
`%LOCALAPPDATA%\Programs\HyperClean\Uninstall.exe`. Personal files and the Recycle Bin are
never touched.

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

## Verify a download

```powershell
Get-FileHash .\HyperClean-Setup.exe -Algorithm SHA256
Get-Content .\CHECKSUMS.txt
```

CI-built releases also carry a GitHub build provenance attestation:

```powershell
gh attestation verify .\HyperClean-Setup.exe --repo RokasButnorius/HyperClean
```

## Build from source

```powershell
python app.py                 # development window (Edge/Chrome app mode)
python app.py --dev           # no auto-shutdown
python app.py --no-browser --print-url
```

Rebuild everything locally (installer + portable zip + checksums):

```powershell
powershell -ExecutionPolicy Bypass -File build\build_setup.ps1
```

The same command runs in GitHub Actions on every push. `build_setup.ps1` downloads the
embeddable Python runtime, rebuilds the native host and uninstaller, stages the payload, and
writes `release\HyperClean-Setup.exe`, `release\HyperClean-Portable.zip` and
`release\CHECKSUMS.txt`.

## Files

```
.github/workflows/build.yml    CI build + release workflow
release/HyperClean-Setup.exe   one-file installer (bundled Python + app)
release/HyperClean-Portable.zip  portable build
release/CHECKSUMS.txt          SHA-256 hashes
app.py                         local server, API and browser fallback launcher
backend/ram.py                 memory reporting, working-set trim, standby purge
backend/apps.py                registry inventory, usage heuristics, uninstall runner
backend/files.py               personal-file scan and Recycle Bin deletion
backend/junk.py                junk categories, scanning, safe deletion
backend/util.py                small Windows helpers
web/                           interface (HTML/CSS/JS)
native/                        C# WebView2 host, installer, uninstaller
tools/                         icon generator, self-test, window capture helper
build/build_setup.ps1          installer + portable build script
LICENSE, PRIVACY.md            legal
```
