# Builds release\HyperClean-Setup.exe
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$csc = Join-Path $env:WINDIR "Microsoft.NET\Framework64\v4.0.30319\csc.exe"
$pyVersion = "3.12.10"
$pythonCache = Join-Path $root "build\python-cache"
$payload = Join-Path $root "build\payload"
$release = Join-Path $root "release"
$zipPath = Join-Path $root "build\payload.zip"

if (!(Test-Path $csc)) { throw "C# compiler not found: $csc" }
New-Item -ItemType Directory -Force $release | Out-Null
New-Item -ItemType Directory -Force (Join-Path $root "build") | Out-Null

# close a running copy so the host exe can be rebuilt
Get-Process HyperClean -ErrorAction SilentlyContinue | ForEach-Object {
    try { $_.CloseMainWindow() | Out-Null; $_.WaitForExit(1500) | Out-Null } catch { }
    try { if (!$_.HasExited) { $_.Kill(); $_.WaitForExit(1000) | Out-Null } } catch { }
}

# ---- embeddable Python runtime (bundled so users don't need Python) ----
if (!(Test-Path (Join-Path $pythonCache "python.exe"))) {
    Write-Host "Downloading embedded Python $pyVersion..."
    $zip = Join-Path $env:TEMP "hyperclean-python-embed.zip"
    Invoke-WebRequest "https://www.python.org/ftp/python/$pyVersion/python-$pyVersion-embed-amd64.zip" -OutFile $zip
    Remove-Item $pythonCache -Recurse -Force -ErrorAction SilentlyContinue
    New-Item -ItemType Directory -Force $pythonCache | Out-Null
    Expand-Archive $zip -DestinationPath $pythonCache -Force
}

# ---- native window host ----
Write-Host "Building native host..."
& $csc /nologo /target:winexe /platform:x64 /optimize+ /win32icon:app.ico /win32manifest:native\app.manifest `
    /out:HyperClean.exe /r:System.dll /r:System.Core.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll `
    /r:Microsoft.Web.WebView2.Core.dll /r:Microsoft.Web.WebView2.WinForms.dll `
    native\HyperCleanHost.cs native\AssemblyInfo.cs
if ($LASTEXITCODE -ne 0) { throw "native host build failed" }

# ---- uninstaller ----
Write-Host "Building uninstaller..."
& $csc /nologo /target:winexe /platform:x64 /optimize+ /win32icon:app.ico /win32manifest:native\app.manifest `
    /out:build\Uninstall.exe /r:System.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll /r:System.Management.dll `
    native\Uninstaller.cs native\UninstallerInfo.cs
if ($LASTEXITCODE -ne 0) { throw "uninstaller build failed" }

# ---- payload ----
Write-Host "Staging payload..."
Remove-Item $payload -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force (Join-Path $payload "app") | Out-Null
New-Item -ItemType Directory -Force (Join-Path $payload "python") | Out-Null

Copy-Item $pythonCache\* (Join-Path $payload "python") -Recurse -Force
@"
python312.zip
.
..\app
import site
"@ | Set-Content (Join-Path $payload "python\python312._pth") -Encoding ASCII

Copy-Item app.py,app.ico,LICENSE,PRIVACY.md,(Join-Path $root "Microsoft.Web.WebView2.Core.dll"),(Join-Path $root "Microsoft.Web.WebView2.WinForms.dll"),(Join-Path $root "WebView2Loader.dll") (Join-Path $payload "app") -Force
Copy-Item HyperClean.exe (Join-Path $payload "app") -Force
Copy-Item backend (Join-Path $payload "app") -Recurse -Force
Copy-Item web (Join-Path $payload "app") -Recurse -Force
Get-ChildItem (Join-Path $payload "app\backend") -Directory -Filter "__pycache__" -Recurse -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force
Copy-Item build\Uninstall.exe $payload -Force
Copy-Item LICENSE,PRIVACY.md $payload -Force

Remove-Item $zipPath -Force -ErrorAction SilentlyContinue
Write-Host "Compressing payload..."
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory(
    $payload, $zipPath, [System.IO.Compression.CompressionLevel]::Optimal, $false)

# ---- setup.exe ----
Write-Host "Building setup..."
& $csc /nologo /target:winexe /platform:x64 /optimize+ /win32icon:app.ico /win32manifest:native\app.manifest `
    /out:release\HyperClean-Setup.exe "/resource:$zipPath,payload.zip" /resource:app.ico,app.ico `
    /r:System.dll /r:System.Core.dll /r:System.Drawing.dll /r:System.Windows.Forms.dll /r:System.Management.dll `
    /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll `
    native\Setup.cs native\SetupInfo.cs
if ($LASTEXITCODE -ne 0) { throw "setup build failed" }

$setup = Get-Item release\HyperClean-Setup.exe
Write-Host ("Done: {0} ({1:N1} MB)" -f $setup.FullName, ($setup.Length / 1MB))
