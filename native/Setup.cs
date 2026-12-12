using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;
using System.IO.Compression;
using System.Management;
using System.Reflection;
using System.Windows.Forms;
using Microsoft.Win32;

namespace HyperCleanSetup
{
    internal static class Installer
    {
        public static string InstallDir
        {
            get
            {
                return Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                    "Programs",
                    "HyperClean");
            }
        }

        public static string AppExe
        {
            get { return Path.Combine(InstallDir, "app", "HyperClean.exe"); }
        }

        public static string UninstallExe
        {
            get { return Path.Combine(InstallDir, "Uninstall.exe"); }
        }

        public static string StartMenuLink
        {
            get
            {
                return Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData),
                    "Microsoft",
                    "Windows",
                    "Start Menu",
                    "Programs",
                    "HyperClean.lnk");
            }
        }

        public static string DesktopLink
        {
            get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), "HyperClean.lnk"); }
        }

        public static bool IsInstalled()
        {
            using (RegistryKey key = Registry.CurrentUser.OpenSubKey(@"Software\Microsoft\Windows\CurrentVersion\Uninstall\HyperClean"))
            {
                return key != null;
            }
        }

        public static bool WebView2Available()
        {
            string[] keys = new string[]
            {
                @"SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}",
                @"SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
            };
            for (int i = 0; i < keys.Length; i++)
            {
                using (RegistryKey key = Registry.LocalMachine.OpenSubKey(keys[i]))
                {
                    if (key != null && key.GetValue("pv") != null) return true;
                }
                using (RegistryKey key = Registry.CurrentUser.OpenSubKey(keys[i]))
                {
                    if (key != null && key.GetValue("pv") != null) return true;
                }
            }
            return false;
        }

        public static void StopRunning()
        {
            foreach (Process proc in Process.GetProcessesByName("HyperClean"))
            {
                try
                {
                    proc.Kill();
                    proc.WaitForExit(2500);
                }
                catch { }
            }
            try
            {
                using (ManagementObjectSearcher searcher = new ManagementObjectSearcher(
                    "SELECT ProcessId, CommandLine FROM Win32_Process WHERE Name='pythonw.exe'"))
                {
                    foreach (ManagementObject item in searcher.Get())
                    {
                        try
                        {
                            string command = Convert.ToString(item["CommandLine"]);
                            if (command != null && command.IndexOf("HyperClean", StringComparison.OrdinalIgnoreCase) >= 0)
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

        public static void ExtractPayload(string target)
        {
            Directory.CreateDirectory(target);
            using (Stream stream = Assembly.GetExecutingAssembly().GetManifestResourceStream("payload.zip"))
            {
                if (stream == null) throw new Exception("The installer payload is missing.");
                using (ZipArchive archive = new ZipArchive(stream, ZipArchiveMode.Read))
                {
                    string root = Path.GetFullPath(target) + Path.DirectorySeparatorChar;
                    foreach (ZipArchiveEntry entry in archive.Entries)
                    {
                        string destination = Path.GetFullPath(Path.Combine(target, entry.FullName));
                        if (!destination.StartsWith(root, StringComparison.OrdinalIgnoreCase))
                        {
                            throw new Exception("Blocked an unsafe archive path.");
                        }
                        if (string.IsNullOrEmpty(entry.Name))
                        {
                            Directory.CreateDirectory(destination);
                            continue;
                        }
                        string folder = Path.GetDirectoryName(destination);
                        if (!Directory.Exists(folder)) Directory.CreateDirectory(folder);
                        entry.ExtractToFile(destination, true);
                    }
                }
            }
        }

        public static void CreateShortcuts(bool desktop)
        {
            string icon = Path.Combine(InstallDir, "app", "app.ico");
            string work = Path.Combine(InstallDir, "app");
            MakeShortcut(StartMenuLink, AppExe, icon, work);
            if (desktop) MakeShortcut(DesktopLink, AppExe, icon, work);
        }

        public static void MakeShortcut(string linkPath, string target, string icon, string workingDir)
        {
            object shell = Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
            object shortcut = shell.GetType().InvokeMember(
                "CreateShortcut", BindingFlags.InvokeMethod, null, shell, new object[] { linkPath });
            Type type = shortcut.GetType();
            type.InvokeMember("TargetPath", BindingFlags.SetProperty, null, shortcut, new object[] { target });
            type.InvokeMember("WorkingDirectory", BindingFlags.SetProperty, null, shortcut, new object[] { workingDir });
            type.InvokeMember("IconLocation", BindingFlags.SetProperty, null, shortcut, new object[] { icon });
            type.InvokeMember("Description", BindingFlags.SetProperty, null, shortcut, new object[] { "HyperClean - memory, app and file care" });
            type.InvokeMember("Save", BindingFlags.InvokeMethod, null, shortcut, null);
        }

        public static void Register()
        {
            string keyPath = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\HyperClean";
            using (RegistryKey key = Registry.CurrentUser.CreateSubKey(keyPath))
            {
                key.SetValue("DisplayName", "HyperClean");
                key.SetValue("DisplayVersion", "1.0.0");
                key.SetValue("Publisher", "rokasbutnorius");
                key.SetValue("DisplayIcon", Path.Combine(InstallDir, "app", "app.ico"));
                key.SetValue("InstallLocation", InstallDir);
                key.SetValue("UninstallString", "\"" + UninstallExe + "\"");
                key.SetValue("NoModify", 1, RegistryValueKind.DWord);
                key.SetValue("NoRepair", 1, RegistryValueKind.DWord);
                key.SetValue("InstallDate", DateTime.Now.ToString("yyyyMMdd"));
                key.SetValue("EstimatedSize", (int)(DirectorySize(InstallDir) / 1024), RegistryValueKind.DWord);
            }
        }

        public static long DirectorySize(string folder)
        {
            long total = 0;
            try
            {
                foreach (string file in Directory.GetFiles(folder, "*", SearchOption.AllDirectories))
                {
                    try { total += new FileInfo(file).Length; } catch { }
                }
            }
            catch { }
            return total;
        }

        public static void Log(string message)
        {
            try
            {
                string path = Path.Combine(Path.GetTempPath(), "HyperCleanSetup.log");
                File.AppendAllText(path, DateTime.Now.ToString("s") + "  " + message + Environment.NewLine);
            }
            catch { }
        }
    }

    internal sealed class SetupForm : Form
    {
        private readonly Label _status;
        private readonly ProgressBar _progress;
        private readonly Button _action;
        private readonly CheckBox _desktop;
        private readonly CheckBox _launch;
        private readonly Label _success;
        private readonly Label _pathLabel;
        private bool _installed;

        public SetupForm()
        {
            Text = "HyperClean Setup";
            FormBorderStyle = FormBorderStyle.FixedSingle;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            BackColor = Color.FromArgb(238, 242, 249);
            ClientSize = new Size(620, 468);
            Font = new Font("Segoe UI", 9.5f);
            try
            {
                using (Stream iconStream = Assembly.GetExecutingAssembly().GetManifestResourceStream("app.ico"))
                {
                    if (iconStream != null) Icon = new Icon(iconStream, 64, 64);
                }
            }
            catch { }
            if (Icon == null)
            {
                try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); }
                catch { }
            }

            Panel header = new Panel();
            header.Bounds = new Rectangle(0, 0, 620, 148);
            header.BackColor = Color.FromArgb(47, 107, 255);
            header.Paint += OnHeaderPaint;
            Controls.Add(header);

            Panel body = new Panel();
            body.Bounds = new Rectangle(24, 168, 572, 276);
            body.BackColor = Color.White;
            body.Paint += delegate (object s, PaintEventArgs e)
            {
                e.Graphics.SmoothingMode = SmoothingMode.AntiAlias;
                using (GraphicsPath path = Rounded(new Rectangle(0, 0, body.Width - 1, body.Height - 1), 18))
                using (Pen pen = new Pen(Color.FromArgb(226, 232, 244)))
                {
                    e.Graphics.DrawPath(pen, path);
                }
            };
            Controls.Add(body);
            body.Region = new Region(Rounded(new Rectangle(0, 0, body.Width, body.Height), 18));

            Label heading = new Label();
            heading.Text = Installer.IsInstalled() ? "Reinstall HyperClean" : "Install HyperClean";
            heading.Font = new Font("Segoe UI Semibold", 14f, FontStyle.Bold);
            heading.ForeColor = Color.FromArgb(16, 24, 40);
            heading.AutoSize = true;
            heading.Location = new Point(24, 22);
            body.Controls.Add(heading);

            Label intro = new Label();
            intro.Text = Installer.IsInstalled()
                ? "This replaces the existing copy with the latest version. Your settings stay."
                : "Everything is installed for your Windows account. No administrator rights needed.";
            intro.ForeColor = Color.FromArgb(107, 118, 137);
            intro.Location = new Point(26, 56);
            intro.Size = new Size(516, 36);
            body.Controls.Add(intro);

            Label where = new Label();
            where.Text = "Install location";
            where.ForeColor = Color.FromArgb(107, 118, 137);
            where.AutoSize = true;
            where.Location = new Point(26, 104);
            body.Controls.Add(where);

            _pathLabel = new Label();
            _pathLabel.Text = Installer.InstallDir;
            _pathLabel.ForeColor = Color.FromArgb(16, 24, 40);
            _pathLabel.BackColor = Color.FromArgb(244, 247, 252);
            _pathLabel.BorderStyle = BorderStyle.FixedSingle;
            _pathLabel.AutoEllipsis = true;
            _pathLabel.Location = new Point(26, 126);
            _pathLabel.Size = new Size(516, 26);
            _pathLabel.TextAlign = ContentAlignment.MiddleLeft;
            _pathLabel.Padding = new Padding(8, 0, 0, 0);
            body.Controls.Add(_pathLabel);

            _desktop = new CheckBox();
            _desktop.Text = "Create a desktop shortcut";
            _desktop.Checked = true;
            _desktop.AutoSize = true;
            _desktop.ForeColor = Color.FromArgb(16, 24, 40);
            _desktop.Location = new Point(26, 168);
            body.Controls.Add(_desktop);

            _status = new Label();
            _status.Text = Installer.WebView2Available()
                ? "Ready to install."
                : "WebView2 Runtime not detected - install it from Microsoft, then run this setup again.";
            _status.ForeColor = Color.FromArgb(107, 118, 137);
            _status.Location = new Point(26, 196);
            _status.Size = new Size(516, 20);
            body.Controls.Add(_status);

            _progress = new ProgressBar();
            _progress.Location = new Point(26, 222);
            _progress.Size = new Size(516, 12);
            _progress.Style = ProgressBarStyle.Continuous;
            _progress.Value = 0;
            _progress.Visible = false;
            body.Controls.Add(_progress);

            _success = new Label();
            _success.Text = "HyperClean is ready. Launch it from the Start menu or your desktop.";
            _success.ForeColor = Color.FromArgb(11, 148, 104);
            _success.Location = new Point(26, 196);
            _success.Size = new Size(516, 20);
            _success.Visible = false;
            body.Controls.Add(_success);

            _launch = new CheckBox();
            _launch.Text = "Launch HyperClean";
            _launch.Checked = true;
            _launch.AutoSize = true;
            _launch.ForeColor = Color.FromArgb(16, 24, 40);
            _launch.Location = new Point(26, 220);
            _launch.Visible = false;
            body.Controls.Add(_launch);

            Button cancel = new Button();
            cancel.Text = "Close";
            cancel.FlatStyle = FlatStyle.Flat;
            cancel.FlatAppearance.BorderColor = Color.FromArgb(210, 218, 232);
            cancel.BackColor = Color.White;
            cancel.ForeColor = Color.FromArgb(60, 72, 92);
            cancel.Size = new Size(104, 38);
            cancel.Location = new Point(330, 218);
            cancel.Click += delegate { Close(); };
            body.Controls.Add(cancel);

            _action = new Button();
            _action.Text = Installer.IsInstalled() ? "Reinstall" : "Install";
            _action.FlatStyle = FlatStyle.Flat;
            _action.FlatAppearance.BorderSize = 0;
            _action.BackColor = Color.FromArgb(47, 107, 255);
            _action.ForeColor = Color.White;
            _action.Font = new Font("Segoe UI Semibold", 10f, FontStyle.Bold);
            _action.Size = new Size(150, 38);
            _action.Location = new Point(392, 218);
            _action.Click += OnAction;
            body.Controls.Add(_action);

            AcceptButton = _action;

            Label note = new Label();
            note.Text = "HyperClean runs locally. No account, no telemetry.";
            note.ForeColor = Color.FromArgb(107, 118, 137);
            note.AutoSize = true;
            note.Location = new Point(30, 448);
            Controls.Add(note);

            Label legal = new Label();
            legal.Text = "© 2026 rokasbutnorius · MIT License";
            legal.ForeColor = Color.FromArgb(140, 151, 168);
            legal.Font = new Font("Segoe UI", 8.5f);
            legal.AutoSize = false;
            legal.Size = new Size(260, 18);
            legal.TextAlign = ContentAlignment.MiddleRight;
            legal.Location = new Point(330, 446);
            Controls.Add(legal);
        }

        private void OnHeaderPaint(object sender, PaintEventArgs e)
        {
            Panel panel = (Panel)sender;
            using (LinearGradientBrush brush = new LinearGradientBrush(
                new Rectangle(0, 0, panel.Width, panel.Height),
                Color.FromArgb(47, 107, 255),
                Color.FromArgb(155, 92, 246),
                22f))
            {
                e.Graphics.FillRectangle(brush, panel.ClientRectangle);
            }
            using (SolidBrush glow = new SolidBrush(Color.FromArgb(38, 255, 255, 255)))
            {
                e.Graphics.FillEllipse(glow, 420, -70, 280, 280);
            }
            e.Graphics.SmoothingMode = SmoothingMode.AntiAlias;
            e.Graphics.TextRenderingHint = System.Drawing.Text.TextRenderingHint.ClearTypeGridFit;
            float scale = 1f;
            using (Graphics g = CreateGraphics()) scale = g.DpiX / 96f;

            try
            {
                using (Stream iconStream = Assembly.GetExecutingAssembly().GetManifestResourceStream("app.ico"))
                {
                    if (iconStream != null)
                    {
                        using (Icon appIcon = new Icon(iconStream, 128, 128))
                        {
                            e.Graphics.DrawIcon(appIcon, new Rectangle(36, 44, (int)(60 * scale), (int)(60 * scale)));
                        }
                    }
                }
            }
            catch { }

            using (Font titleFont = new Font("Segoe UI Semibold", 24f * scale, FontStyle.Bold))
            using (Font subFont = new Font("Segoe UI", 10.5f * scale))
            using (Font smallFont = new Font("Segoe UI", 9f * scale))
            using (SolidBrush white = new SolidBrush(Color.White))
            using (SolidBrush soft = new SolidBrush(Color.FromArgb(225, 232, 255)))
            using (SolidBrush dim = new SolidBrush(Color.FromArgb(200, 212, 250)))
            {
                e.Graphics.DrawString("HyperClean", titleFont, white, (int)(112 * scale), (int)(32 * scale));
                e.Graphics.DrawString("Memory, app and file care for Windows", subFont, soft, (int)(114 * scale), (int)(84 * scale));
                e.Graphics.DrawString("Version 1.0.0  ·  by rokasbutnorius", smallFont, dim, (int)(114 * scale), (int)(108 * scale));
            }
        }

        private static GraphicsPath Rounded(Rectangle bounds, int radius)
        {
            int d = radius * 2;
            GraphicsPath path = new GraphicsPath();
            path.AddArc(bounds.Left, bounds.Top, d, d, 180, 90);
            path.AddArc(bounds.Right - d, bounds.Top, d, d, 270, 90);
            path.AddArc(bounds.Right - d, bounds.Bottom - d, d, d, 0, 90);
            path.AddArc(bounds.Left, bounds.Bottom - d, d, d, 90, 90);
            path.CloseFigure();
            return path;
        }

        private void OnAction(object sender, EventArgs e)
        {
            if (_installed)
            {
                Close();
                return;
            }
            if (!Installer.WebView2Available())
            {
                DialogResult result = MessageBox.Show(
                    "HyperClean needs the Microsoft Edge WebView2 Runtime. It is included with Windows 11, but missing on this PC.\n\nOpen the Microsoft download page now?",
                    "HyperClean Setup",
                    MessageBoxButtons.YesNo,
                    MessageBoxIcon.Warning);
                if (result == DialogResult.Yes)
                {
                    try { Process.Start("https://go.microsoft.com/fwlink/p/?LinkId=2124703"); } catch { }
                }
                return;
            }

            _action.Enabled = false;
            _desktop.Enabled = false;
            _status.Visible = true;
            _progress.Visible = true;
            _status.Text = "Preparing…";
            Step(10);
            try
            {
                Installer.StopRunning();
                Step(22, "Installing files…");
                Installer.ExtractPayload(Installer.InstallDir);
                Step(70, "Creating shortcuts…");
                Installer.CreateShortcuts(_desktop.Checked);
                Step(88, "Registering the app…");
                Installer.Register();
                Step(100, "Finishing…");

                _installed = true;
                _status.Visible = false;
                _success.Visible = true;
                _launch.Visible = true;
                _desktop.Visible = false;
                _progress.Visible = false;
                _action.Text = "Finish";
                _action.Enabled = true;
                _action.BackColor = Color.FromArgb(47, 107, 255);
            }
            catch (Exception ex)
            {
                Installer.Log("Install failed: " + ex);
                _status.Text = "Installation failed. See %TEMP%\\HyperCleanSetup.log";
                _status.ForeColor = Color.FromArgb(200, 60, 60);
                _action.Enabled = true;
                _desktop.Enabled = true;
            }
        }

        private void Step(int value, string text = null)
        {
            _progress.Value = Math.Max(0, Math.Min(100, value));
            if (!string.IsNullOrEmpty(text)) _status.Text = text;
            _status.Refresh();
            _progress.Refresh();
            Application.DoEvents();
        }

        protected override void OnFormClosed(FormClosedEventArgs e)
        {
            base.OnFormClosed(e);
            if (_installed && _launch.Visible && _launch.Checked)
            {
                try { Process.Start(Installer.AppExe); } catch { }
            }
        }
    }

    internal static class Program
    {
        [STAThread]
        private static void Main(string[] args)
        {
            bool silent = Array.IndexOf(args, "/S") >= 0;
            if (silent)
            {
                try
                {
                    Installer.StopRunning();
                    Installer.ExtractPayload(Installer.InstallDir);
                    Installer.CreateShortcuts(true);
                    Installer.Register();
                    Installer.Log("Silent install complete: " + Installer.InstallDir);
                    Environment.Exit(0);
                }
                catch (Exception ex)
                {
                    Installer.Log("Silent install failed: " + ex);
                    Environment.Exit(1);
                }
                return;
            }

            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new SetupForm());
        }
    }
}
