using System;
using System.Collections.Generic;
using System.Drawing;
using System.Windows.Forms;
using SmartPark.VR.Services;

namespace SmartPark.VR.Views
{
    public class VRMainWindow : Form
    {
        private ComboBox comboBuilding;
        private Panel renderViewport;
        private Label statusLabel;

        public VRMainWindow()
        {
            InitializeComponent();
            LoadDigitalTwin3D("A");
        }

        private void InitializeComponent()
        {
            this.Text = "SmartPark AI - 3D VR Digital Twin Garage Simulator";
            this.Size = new Size(1000, 700);
            this.StartPosition = FormStartPosition.CenterScreen;
            this.BackColor = Color.FromArgb(15, 23, 42);

            // Header Panel
            var header = new Panel
            {
                Dock = DockStyle.Top,
                Height = 80,
                BackColor = Color.FromArgb(30, 41, 59)
            };

            var title = new Label
            {
                Text = "🥽 OpenXR 3D Digital Twin Garage Simulator",
                Font = new Font("Segoe UI", 16, FontStyle.Bold),
                ForeColor = Color.Cyan,
                Location = new Point(20, 20),
                AutoSize = true
            };
            header.Controls.Add(title);

            var selectLabel = new Label
            {
                Text = "Select 3D Building Hub:",
                Font = new Font("Segoe UI", 10, FontStyle.Regular),
                ForeColor = Color.White,
                Location = new Point(600, 26),
                AutoSize = true
            };
            header.Controls.Add(selectLabel);

            comboBuilding = new ComboBox
            {
                Location = new Point(760, 24),
                Width = 180,
                DropDownStyle = ComboBoxStyle.DropDownList,
                Font = new Font("Segoe UI", 10, FontStyle.Regular)
            };
            comboBuilding.Items.AddRange(new object[] { "Building A (Local Hub)", "Building B (Highway Hub)", "Building C (City Plaza)" });
            comboBuilding.SelectedIndex = 0;
            comboBuilding.SelectedIndexChanged += (s, e) =>
            {
                string bId = comboBuilding.SelectedIndex == 0 ? "A" : comboBuilding.SelectedIndex == 1 ? "B" : "C";
                LoadDigitalTwin3D(bId);
            };
            header.Controls.Add(comboBuilding);

            this.Controls.Add(header);

            // Status bar
            statusLabel = new Label
            {
                Dock = DockStyle.Bottom,
                Height = 30,
                ForeColor = Color.LightGreen,
                Font = new Font("Segoe UI", 9.5f, FontStyle.Regular),
                TextAlign = ContentAlignment.MiddleLeft,
                Padding = new Padding(15, 0, 0, 0)
            };
            this.Controls.Add(statusLabel);

            // 3D Spatial Render Viewport Panel
            renderViewport = new Panel
            {
                Dock = DockStyle.Fill,
                BackColor = Color.FromArgb(10, 15, 30),
                Padding = new Padding(20)
            };
            this.Controls.Add(renderViewport);
        }

        private void LoadDigitalTwin3D(string buildingId)
        {
            renderViewport.Controls.Clear();
            statusLabel.Text = string.Format("VR Headset Tracking: Active | Rendering 3D Mesh for Building {0}...", buildingId);

            var data = VRApiService.FetchBuildingSlots(buildingId);
            if (data == null || !data.ContainsKey("slots"))
            {
                statusLabel.Text = "VR Simulation Offline — Server Unreachable";
                return;
            }

            var slotsList = data["slots"] as System.Collections.ArrayList;
            if (slotsList == null) return;

            int x = 40, y = 40;
            foreach (Dictionary<string, object> slot in slotsList)
            {
                string slotId = Convert.ToString(slot["id"]);
                string status = Convert.ToString(slot["status"]);
                string size = Convert.ToString(slot["size"]);
                string plate = slot["plate"] != null ? Convert.ToString(slot["plate"]) : "";

                var slotBtn = new Button
                {
                    Text = string.Format("{0}\n[{1}]\n{2}", slotId, size, status == "occupied" ? plate : status.ToUpper()),
                    Font = new Font("Segoe UI", 9, FontStyle.Bold),
                    Size = new Size(130, 80),
                    Location = new Point(x, y),
                    FlatStyle = FlatStyle.Flat,
                    ForeColor = Color.White,
                    BackColor = status == "available" ? Color.FromArgb(5, 150, 105) : status == "reserved" ? Color.FromArgb(8, 145, 178) : Color.FromArgb(220, 38, 38)
                };
                slotBtn.FlatAppearance.BorderSize = 1;
                slotBtn.FlatAppearance.BorderColor = Color.Cyan;

                if (status == "available")
                {
                    slotBtn.Click += (s, e) =>
                    {
                        if (VRApiService.ReserveVRSlot(buildingId, slotId, size, "VR-DRIVE-999"))
                        {
                            MessageBox.Show(string.Format("VR Spatial Selection Confirmed!\nSlot {0} reserved in 3D Digital Twin.", slotId), "VR VIP Gate Pass", MessageBoxButtons.OK, MessageBoxIcon.Information);
                            LoadDigitalTwin3D(buildingId);
                        }
                    };
                }

                renderViewport.Controls.Add(slotBtn);

                x += 150;
                if (x > 800)
                {
                    x = 40;
                    y += 100;
                }
            }

            statusLabel.Text = string.Format("VR 3D Digital Twin Rendered! Building {0} | {1} Bays Rendered in Spatial Mesh.", buildingId, slotsList.Count);
        }
    }
}
