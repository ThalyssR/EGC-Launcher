using System;
using System.Diagnostics;
using System.IO;
using System.Windows.Forms;

internal static class StoreEntry {
    [STAThread]
    static void Main() {
        try {
            string root = AppDomain.CurrentDomain.BaseDirectory;
            string data = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "EGCLauncher-Store");
            Directory.CreateDirectory(data);
            var info = new ProcessStartInfo(Path.Combine(root, "python", "pythonw.exe"));
            info.Arguments = "-I -B \"" + Path.Combine(root, "launcher.pyw") + "\"";
            info.WorkingDirectory = data;
            info.UseShellExecute = false;
            info.EnvironmentVariables["EGC_DATA"] = data;
            info.EnvironmentVariables["EGC_BASE"] = root;
            info.EnvironmentVariables["PYTHONNOUSERSITE"] = "1";
            info.EnvironmentVariables["PYTHONDONTWRITEBYTECODE"] = "1";
            info.EnvironmentVariables.Remove("PYTHONPATH");
            info.EnvironmentVariables.Remove("PYTHONHOME");
            using (var process = Process.Start(info)) { if (process != null) process.WaitForExit(); }
        } catch (Exception e) {
            MessageBox.Show(e.Message, "EGC Launcher", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }
}
