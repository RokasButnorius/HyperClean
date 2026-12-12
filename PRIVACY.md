# HyperClean Privacy Policy

**Effective date: 12 December 2026**
**Applies to: HyperClean 1.0 by rokasbutnorius**

## Short version

HyperClean works entirely on your PC. It has no accounts, no analytics, no ads and no
telemetry. It never uploads your files, app list, memory data or any other information.

## What HyperClean reads on your device

To do its job, HyperClean reads the following locally:

- **Memory:** total, used and available physical memory, and the working-set size of running
  processes (process names only, never their content).
- **Installed apps:** the Windows uninstall registry entries (name, publisher, version, size,
  install date, uninstall command) and Windows activity records that indicate when an app was
  last launched (UserAssist, Prefetch, Search RecentApps, MUI cache, running processes).
- **Junk cleanup:** the size and contents of known temporary/cache locations (user and Windows
  temp folders, browser caches, shader caches, crash dumps, thumbnail cache, Recycle Bin,
  Windows Update downloads, prefetch, Windows.old).
- **Files:** the name, size and modification date of files in your personal folders (Desktop,
  Documents, Downloads, Pictures, Videos, Music) so large and old files can be listed. File
  contents are never read, indexed or uploaded.
- **Device details:** computer name, Windows version/build, edition, architecture and uptime,
  used only for display in the app.

## Network access

HyperClean starts a small web server bound to `127.0.0.1` (localhost) so the app window can
display its interface. This server is not reachable from the internet and requires a local
request header for every action. The app makes no outbound connections, contains no analytics
SDK, and does not contact any update server or third party.

The Microsoft Edge WebView2 runtime used to render the window is a Microsoft component and is
governed by Microsoft's own terms. HyperClean does not send data through it.

## Local storage

- `%LOCALAPPDATA%\HyperClean\hyperclean.log` — a small diagnostic log (startup, errors).
- `%LOCALAPPDATA%\HyperClean\WebView2` (installed build) — the embedded browser profile, which
  stores only interface preferences such as light/dark mode.
- No personal files, history, passwords, cookies or identifiers are collected.

## Deleting data

- Junk cleaning deletes only the temporary/cache categories you explicitly select.
- File cleaning moves selected files to the Windows **Recycle Bin** by default, so you can
  restore them. A permanent-delete option is only used when you explicitly choose it.
- Uninstalling HyperClean removes the app folder, shortcuts and its registry entry. You can also
  delete `%LOCALAPPDATA%\HyperClean` manually to remove the log and WebView2 profile.

## Children and sensitive data

HyperClean is a system utility. It does not knowingly collect any personal data from anyone,
including children, because it does not collect or transmit data at all.

## Changes

This policy may be updated with new releases. The effective date above will change and the
current version will always be included with the app.

## Contact

Questions about this policy or the app: open an issue in the project repository or contact
**rokasbutnorius** through the repository profile.

## License

HyperClean is released under the MIT License. Copyright (c) 2026 rokasbutnorius.
