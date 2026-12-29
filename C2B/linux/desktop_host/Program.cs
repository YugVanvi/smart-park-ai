using System;
using System.Drawing;
using System.Windows.Forms;

namespace SmartParkLinuxApp
{
    public class MainWindow : Form
    {
        public MainWindow()
        {
            this.Text = "SmartPark AI - Native Linux/Windows Desktop Driver Hub";
            this.Size = new Size(920, 650);
            this.StartPosition = FormStartPosition.CenterScreen;
            this.BackColor = Color.FromArgb(15, 23, 42);

            var title = new Label
            {
                Text = "🐧 SmartPark Linux Desktop Driver Hub",
                Font = new Font("Segoe UI", 16, FontStyle.Bold),
                ForeColor = Color.Cyan,
                Location = new Point(20, 20),
                AutoSize = true
            };
            this.Controls.Add(title);

            var status = new Label
            {
                Text = "Connected to SmartPark API Engine | Multi-Platform Compatible",
                Font = new Font("Segoe UI", 10, FontStyle.Regular),
                ForeColor = Color.LightGreen,
                Location = new Point(20, 70),
                AutoSize = true
            };
            this.Controls.Add(status);
        }

        [STAThread]
        public static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MainWindow());
        }
    }
}
