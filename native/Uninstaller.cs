using System;
using System.Diagnostics;
using System.IO;
using System.Management;
using System.Reflection;
using System.Windows.Forms;
using Microsoft.Win32;

namespace HyperCleanUninstall
{
    internal static class Program
    {
        [STAThread]
        private static void Main(string[] args)
        {
            bool silent = Array.IndexOf(args, "/S") >= 0;
            string installDir = Path.GetDirectoryName(Application.ExecutablePath);

            if (!silent)
            {
                DialogResult result = MessageBox.Show(
                    "Remove HyperClean and all of its files?\n\nYour personal files and Recycle Bin are not touched.",
                    "Uninstall HyperClean",
                    MessageBoxButtons.YesNo,
                    MessageBoxIcon.Question);
                if (result != DialogResult.Yes) return;
            }

            StopRunning(installDir);
            string appData = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "HyperClean");

            string startMenu = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData),
                "Microsoft", "Windows", "Start Menu", "Programs", "HyperClean.lnk");
            string desktop = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory),
                "HyperClean.lnk");
            TryDelete(startMenu);
            TryDelete(desktop);

            try
            {
                Registry.CurrentUser.DeleteSubKeyTree(
                    @"Software\Microsoft\Windows\CurrentVersion\Uninstall\HyperClean", false);
            }
            catch { }

            try
            {
                string batch = Path.Combine(
                    Path.GetTempPath(), "hc-uninstall-" + Guid.NewGuid().ToString("N") + ".bat");
                string script =
                    "@echo off\r\n" +
                    "ping 127.0.0.1 -n 3 >nul\r\n" +
                    "rd /s /q \"" + installDir + "\" 2>nul\r\n" +
                    "rd /s /q \"" + appData + "\" 2>nul\r\n" +
                    "ping 127.0.0.1 -n 2 >nul\r\n" +
                    "rd /s /q \"" + installDir + "\" 2>nul\r\n" +
                    "del /f /q \"" + Path.Combine(appData, "hyperclean.log") + "\" >nul 2>&1\r\n" +
                    "rd /s /q \"" + appData + "\" 2>nul\r\n" +
                    "ping 127.0.0.1 -n 2 >nul\r\n" +
                    "rd /s /q \"" + appData + "\" 2>nul\r\n" +
                    "del /f /q \"%~f0\"\r\n";
                File.WriteAllText(batch, script);
                ProcessStartInfo info = new ProcessStartInfo("cmd.exe", "/c \"" + batch + "\"");
                info.CreateNoWindow = true;
                info.UseShellExecute = false;
                info.WindowStyle = ProcessWindowStyle.Hidden;
                Process.Start(info);
            }
            catch { }

            if (!silent)
            {
                MessageBox.Show(
                    "HyperClean has been removed.",
                    "Uninstall HyperClean",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Information);
            }
        }

        private static void TryDelete(string path)
        {
            try { if (File.Exists(path)) File.Delete(path); }
            catch { }
        }

        private static void StopRunning(string installDir)
        {
            foreach (Process proc in Process.GetProcessesByName("HyperClean"))
            {
                try { proc.Kill(); proc.WaitForExit(2000); }
                catch { }
            }
            string[] names = new string[] { "pythonw.exe", "msedgewebview2.exe" };
            for (int i = 0; i < names.Length; i++)
            {
                try
                {
                    using (ManagementObjectSearcher searcher = new ManagementObjectSearcher(
                        "SELECT ProcessId, CommandLine FROM Win32_Process WHERE Name='" + names[i] + "'"))
                    {
                        foreach (ManagementObject item in searcher.Get())
                        {
                            try
                            {
                                string command = Convert.ToString(item["CommandLine"]);
                                if (command != null &&
                                    command.IndexOf("HyperClean", StringComparison.OrdinalIgnoreCase) >= 0)
                                {
                                    int pid = Convert.ToInt32(item["ProcessId"]);
                                    Process.GetProcessById(pid).Kill();
                                }
                            }
                            catch { }
                        }
                    }
                }
                catch { }
            }
        }
    }
}
