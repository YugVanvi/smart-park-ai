using System;
using System.Windows.Forms;
using SmartPark.VR.Views;

namespace SmartPark.VR
{
    public static class Program
    {
        [STAThread]
        public static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new VRMainWindow());
        }
    }
}
