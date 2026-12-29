using System;
using System.Drawing;
using System.IO;
using System.Windows.Forms;

namespace SmartParkWebDriverHost
{
    public class WebBrowserWindow : Form
    {
        private WebBrowser browser;

        public WebBrowserWindow()
        {
            InitializeComponent();
            LoadWebPortal();
        }

        private void InitializeComponent()
        {
            this.Text = "SmartPark AI - C2B Web Driver Portal";
            this.Size = new Size(1300, 850);
            this.StartPosition = FormStartPosition.CenterScreen;
            this.BackColor = Color.FromArgb(15, 23, 42);

            browser = new WebBrowser
            {
                Dock = DockStyle.Fill,
                ScriptErrorsSuppressed = true
            };
            this.Controls.Add(browser);
        }

        private void LoadWebPortal()
        {
            try
            {
                // Target live Flask server
                browser.Navigate("http://127.0.0.1:5000/consumer");
            }
            catch (Exception ex)
            {
                string localHtml = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "src", "index.html");
                if (File.Exists(localHtml))
                {
                    browser.Navigate(localHtml);
                }
                else
                {
                    MessageBox.Show("Error loading Web Driver Portal: " + ex.Message, "SmartPark Error", MessageBoxButtons.OK, MessageBoxIcon.Error);
                }
            }
        }
    }
}
