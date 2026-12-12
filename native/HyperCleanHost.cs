using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net.Sockets;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

namespace HyperClean
{
    internal static class Program
    {
        [STAThread]
        private static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);

            string baseDir = AppDomain.CurrentDomain.BaseDirectory;
            string portFile = Path.Combine(Path.GetTempPath(), "hyperclean-" + Guid.NewGuid().ToString("N") + ".port");
            Process server = null;

            try
            {
                server = StartServer(baseDir, portFile);
                int port = WaitForPort(portFile, 20000);
                if (port <= 0)
                {
                    throw new Exception(
                        "The local HyperClean service did not start.\n\n" +
                        "The bundled Python runtime or app files may be missing. Reinstall HyperClean and try again.\n\n" +
                        "Log: " + Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "HyperClean", "hyperclean.log"));
                }
                Application.Run(new MainForm("http://127.0.0.1:" + port + "/", server, portFile));
            }
            catch (Exception ex)
            {
                MessageBox.Show(ex.Message, "HyperClean", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
            finally
            {
                SafeKill(server);
                try { File.Delete(portFile); } catch { }
            }
        }

        private static Process StartServer(string baseDir, string portFile)
        {
            string appPy = Path.Combine(baseDir, "app.py");
            if (!File.Exists(appPy))
            {
                string nested = Path.Combine(baseDir, "app", "app.py");
                if (File.Exists(nested)) appPy = nested;
            }
            if (!File.Exists(appPy))
            {
                throw new Exception("app.py was not found next to HyperClean.exe or in the app folder.");
            }

            ProcessStartInfo info = new ProcessStartInfo();
            info.FileName = FindPython(baseDir);
            info.Arguments = "\"" + appPy + "\" --no-browser --port 0 --port-file \"" + portFile + "\"";
            info.WorkingDirectory = Path.GetDirectoryName(appPy);
            info.UseShellExecute = false;
            info.CreateNoWindow = true;
            return Process.Start(info);
        }

        private static string FindPython(string baseDir)
        {
            string[] localDirs = new string[]
            {
                Path.Combine(baseDir, "python"),
                Path.GetFullPath(Path.Combine(baseDir, "..", "python"))
            };
            string[] localNames = new string[] { "pythonw.exe", "python.exe" };
            for (int d = 0; d < localDirs.Length; d++)
            {
                for (int n = 0; n < localNames.Length; n++)
                {
                    try
                    {
                        string candidate = Path.Combine(localDirs[d], localNames[n]);
                        if (File.Exists(candidate)) return candidate;
                    }
                    catch { }
                }
            }

            string path = Environment.GetEnvironmentVariable("PATH");
            if (path != null)
            {
                string[] dirs = path.Split(';');
                string[] names = new string[] { "pythonw.exe", "python.exe" };
                for (int n = 0; n < names.Length; n++)
                {
                    for (int d = 0; d < dirs.Length; d++)
                    {
                        try
                        {
                            string dir = dirs[d].Trim().Trim('"');
                            if (dir.Length == 0) continue;
                            string candidate = Path.Combine(dir, names[n]);
                            if (File.Exists(candidate)) return candidate;
                        }
                        catch { }
                    }
                }
            }
            return "pythonw.exe";
        }

        private static int WaitForPort(string portFile, int timeoutMs)
        {
            Stopwatch watch = Stopwatch.StartNew();
            while (watch.ElapsedMilliseconds < timeoutMs)
            {
                try
                {
                    if (File.Exists(portFile))
                    {
                        string text = File.ReadAllText(portFile).Trim();
                        int port;
                        if (int.TryParse(text, out port) && port > 0 && IsListening(port))
                        {
                            return port;
                        }
                    }
                }
                catch { }
                Thread.Sleep(120);
            }
            return 0;
        }

        private static bool IsListening(int port)
        {
            try
            {
                using (TcpClient client = new TcpClient())
                {
                    IAsyncResult result = client.BeginConnect("127.0.0.1", port, null, null);
                    if (!result.AsyncWaitHandle.WaitOne(400)) return false;
                    client.EndConnect(result);
                    return true;
                }
            }
            catch
            {
                return false;
            }
        }

        internal static void SafeKill(Process proc)
        {
            if (proc == null) return;
            try { if (!proc.HasExited) proc.Kill(); } catch { }
            try { proc.Dispose(); } catch { }
        }
    }

    internal sealed class MainForm : Form
    {
        private readonly WebView2 _web;
        private readonly Process _server;
        private readonly string _portFile;
        private readonly string _url;

        public MainForm(string url, Process server, string portFile)
        {
            _url = url;
            _server = server;
            _portFile = portFile;

            Text = "HyperClean";
            AutoScaleMode = AutoScaleMode.None;
            float scale = 1f;
            using (Graphics g = CreateGraphics())
            {
                scale = g.DpiX / 96f;
            }
            Rectangle area = Screen.PrimaryScreen.WorkingArea;
            int width = Math.Min((int)(1240 * scale), (int)(area.Width * 0.92));
            int height = Math.Min((int)(880 * scale), (int)(area.Height * 0.92));
            ClientSize = new Size(Math.Max(960, width), Math.Max(700, height));
            MinimumSize = new Size((int)(960 * scale), (int)(700 * scale));
            StartPosition = FormStartPosition.CenterScreen;
            BackColor = Color.FromArgb(238, 242, 249);
            try
            {
                string iconPath = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "app.ico");
                if (File.Exists(iconPath)) Icon = Icon.ExtractAssociatedIcon(iconPath);
            }
            catch { }

            _web = new WebView2();
            _web.Dock = DockStyle.Fill;
            _web.DefaultBackgroundColor = Color.FromArgb(238, 242, 249);
            Controls.Add(_web);
            Load += OnLoad;
            FormClosing += OnClosing;
        }

        private async void OnLoad(object sender, EventArgs e)
        {
            try
            {
                string dataDir = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                    "HyperClean",
                    "WebView2");
                CoreWebView2Environment env = await CoreWebView2Environment.CreateAsync(null, dataDir, null);
                await _web.EnsureCoreWebView2Async(env);

                CoreWebView2Settings settings = _web.CoreWebView2.Settings;
                settings.AreDevToolsEnabled = false;
                settings.AreDefaultContextMenusEnabled = false;
                settings.IsStatusBarEnabled = false;
                settings.IsZoomControlEnabled = false;
                settings.AreBrowserAcceleratorKeysEnabled = false;

                _web.CoreWebView2.NewWindowRequested += delegate (object snd, CoreWebView2NewWindowRequestedEventArgs args)
                {
                    args.Handled = true;
                };

                _web.Source = new Uri(_url);
            }
            catch (Exception ex)
            {
                MessageBox.Show(
                    "Could not start the embedded browser.\n\n" + ex.Message +
                    "\n\nInstall the Microsoft Edge WebView2 Runtime and try again.",
                    "HyperClean",
                    MessageBoxButtons.OK,
                    MessageBoxIcon.Error);
                Close();
            }
        }

        private void OnClosing(object sender, FormClosingEventArgs e)
        {
            Program.SafeKill(_server);
            try { File.Delete(_portFile); } catch { }
        }
    }
}
