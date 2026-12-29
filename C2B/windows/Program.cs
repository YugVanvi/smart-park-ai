using System;
using System.Windows.Forms;
using SmartParkDesktop.Views;

namespace SmartParkDesktop
{
    public static class Program
    {
        [STAThread]
        public static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MainWindow());
        }
    }
}
