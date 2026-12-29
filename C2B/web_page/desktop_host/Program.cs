using System;
using System.Windows.Forms;

namespace SmartParkWebDriverHost
{
    public static class Program
    {
        [STAThread]
        public static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new WebBrowserWindow());
        }
    }
}
