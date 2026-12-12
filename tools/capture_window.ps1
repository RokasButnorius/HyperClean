param(
  [string]$ProcessName = "HyperClean",
  [string]$Out = "$env:TEMP\hc-window.png"
)
Add-Type @"
using System;
using System.Runtime.InteropServices;
using System.Drawing;
public class HyperCleanCapture {
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hWnd, IntPtr hdcBlt, uint nFlags);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT rect);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  public static void Capture(IntPtr hwnd, string path) {
    RECT r; GetWindowRect(hwnd, out r);
    int w = r.Right - r.Left, h = r.Bottom - r.Top;
    using (Bitmap bmp = new Bitmap(w, h)) {
      using (Graphics g = Graphics.FromImage(bmp)) {
        IntPtr hdc = g.GetHdc();
        PrintWindow(hwnd, hdc, 2);
        g.ReleaseHdc(hdc);
      }
      bmp.Save(path, System.Drawing.Imaging.ImageFormat.Png);
    }
  }
}
"@ -ReferencedAssemblies System.Drawing
$p = Get-Process -Name $ProcessName -ErrorAction Stop | Select-Object -First 1
[HyperCleanCapture]::Capture($p.MainWindowHandle, $Out)
Write-Output "captured $Out ($($p.MainWindowTitle))"
