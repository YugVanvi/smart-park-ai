using System;
using System.Collections.Generic;
using System.Drawing;
using System.Windows.Forms;
using SmartPark.AR.Services;

namespace SmartPark.AR.Views
{
    public class ARHUDMainWindow : Form
    {
        private Label hudText;
        private Panel compassHUD;
        private Label statusLabel;

        public ARHUDMainWindow()
        {
            InitializeComponent();
            RefreshARHUD();
        }

        private void InitializeComponent()
        {
            this.Text = "SmartPark AI - AR Windshield Heads-Up Display (HUD)";
            this.Size = new Size(1000, 650);
            this.StartPosition = FormStartPosition.CenterScreen;
            this.BackColor = Color.FromArgb(10, 15, 30);

            // Header HUD Banner
            var banner = new Panel
            {
                Dock = DockStyle.Top,
                Height = 90,
                BackColor = Color.FromArgb(20, 30, 50)
            };

            var title = new Label
            {
                Text = "👓 AR Windshield HUD Navigation",
                Font = new Font("Segoe UI", 16, FontStyle.Bold),
                ForeColor = Color.Cyan,
                Location = new Point(20, 18),
                AutoSize = true
            };
            banner.Controls.Add(title);

            hudText = new Label
            {
                Text = "AR Tracking Active | Scanning 3D Spatial Waypoints...",
                Font = new Font("Segoe UI", 10, FontStyle.Regular),
                ForeColor = Color.LightGreen,
                Location = new Point(20, 55),
                AutoSize = true
            };
            banner.Controls.Add(hudText);

            this.Controls.Add(banner);

            // Status Bar
            statusLabel = new Label
            {
                Dock = DockStyle.Bottom,
                Height = 30,
                ForeColor = Color.Cyan,
                Font = new Font("Segoe UI", 9.5f, FontStyle.Regular),
                TextAlign = ContentAlignment.MiddleLeft,
                Padding = new Padding(15, 0, 0, 0)
            };
            this.Controls.Add(statusLabel);

            // Center Compass Viewport Panel
            compassHUD = new Panel
            {
                Dock = DockStyle.Fill,
                BackColor = Color.FromArgb(15, 23, 42),
                Padding = new Padding(20)
            };
            this.Controls.Add(compassHUD);
        }

        private void RefreshARHUD()
        {
            compassHUD.Controls.Clear();
            var data = ARApiService.FetchARStatus("M");

            if (data == null || !data.ContainsKey("buildings"))
            {
                statusLabel.Text = "AR GPS Receiver Offline — Cannot sync with SmartPark API";
                return;
            }

            statusLabel.Text = "AR Camera & Windshield Projection Connected to SmartPark API Engine";

            var buildings = data["buildings"] as Dictionary<string, object>;
            if (buildings == null) return;

            int y = 30;
            foreach (var kvp in buildings)
            {
                var b = kvp.Value as Dictionary<string, object>;
                if (b == null) continue;

                string name = Convert.ToString(b["name"]);
                string tag = Convert.ToString(b["tag"]);
                double dist = Convert.ToDouble(b["distance"]);
                int spots = Convert.ToInt32(b["compatible_available"]);

                var hudCard = new Panel
                {
                    Size = new Size(920, 80),
                    Location = new Point(20, y),
                    BackColor = Color.FromArgb(30, 41, 59)
                };

                var lblInfo = new Label
                {
                    Text = string.Format("🎯 WAYPOINT: {0} ({1})  |  📍 {2} km  |  ✅ {3} Spots Available", name, tag, dist, spots),
                    Font = new Font("Segoe UI", 12, FontStyle.Bold),
                    ForeColor = Color.White,
                    Location = new Point(15, 15),
                    AutoSize = true
                };
                hudCard.Controls.Add(lblInfo);

                var btnGuide = new Button
                {
                    Text = "Project 3D Waypoint Arrow",
                    Font = new Font("Segoe UI", 9.5f, FontStyle.Bold),
                    ForeColor = Color.White,
                    BackColor = Color.FromArgb(2, 132, 199),
                    FlatStyle = FlatStyle.Flat,
                    Location = new Point(700, 20),
                    Size = new Size(200, 36)
                };
                btnGuide.FlatAppearance.BorderSize = 0;
                string bId = kvp.Key;
                btnGuide.Click += (s, e) =>
                {
                    if (ARApiService.ReserveARSpot(bId, bId + "-M1", "M", "AR-HUD-888"))
                    {
                        MessageBox.Show(string.Format("AR HUD Guidance Active!\nProjected 3D spatial waypoint arrow to Building {0}.", name), "AR Navigation", MessageBoxButtons.OK, MessageBoxIcon.Information);
                        RefreshARHUD();
                    }
                };
                hudCard.Controls.Add(btnGuide);

                compassHUD.Controls.Add(hudCard);
                y += 100;
            }
        }
    }
}
