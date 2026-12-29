using System;
using System.Windows.Forms;
using SmartPark.AR.Views;

namespace SmartPark.AR
{
    public static class Program
    {
        [STAThread]
        public static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new ARHUDMainWindow());
        }
    }
}
