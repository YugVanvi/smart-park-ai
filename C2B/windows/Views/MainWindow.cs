using System;
using System.Collections.Generic;
using System.Drawing;
using System.Windows.Forms;
using SmartParkDesktop.Models;
using SmartParkDesktop.Services;

namespace SmartParkDesktop.Views
{
    public class MainWindow : Form
    {
        private ComboBox comboSize;
        private FlowLayoutPanel flowPanel;
        private Label statusLabel;
        private string selectedSize = "M";

        public MainWindow()
        {
            InitializeComponent();
            RefreshHubs();
        }

        private void InitializeComponent()
        {
            this.Text = "SmartPark AI - Windows Desktop Driver Hub";
            this.Size = new Size(900, 650);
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
                Text = "🚗 SmartPark Desktop Driver Hub",
                Font = new Font("Segoe UI", 16, FontStyle.Bold),
                ForeColor = Color.Cyan,
                Location = new Point(20, 20),
                AutoSize = true
            };
            header.Controls.Add(title);

            var sizeLabel = new Label
            {
                Text = "Vehicle Size:",
                Font = new Font("Segoe UI", 10, FontStyle.Regular),
                ForeColor = Color.White,
                Location = new Point(620, 26),
                AutoSize = true
            };
            header.Controls.Add(sizeLabel);

            comboSize = new ComboBox
            {
                Location = new Point(720, 24),
                Width = 120,
                DropDownStyle = ComboBoxStyle.DropDownList,
                Font = new Font("Segoe UI", 10, FontStyle.Regular)
            };
            comboSize.Items.AddRange(new object[] { "Small (S)", "Medium (M)", "Large (L)" });
            comboSize.SelectedIndex = 1; // Default Medium
            comboSize.SelectedIndexChanged += (s, e) =>
            {
                string text = comboSize.SelectedItem.ToString();
                selectedSize = text.Contains("S") ? "S" : text.Contains("L") ? "L" : "M";
                RefreshHubs();
            };
            header.Controls.Add(comboSize);

            this.Controls.Add(header);

            // Status Bar
            statusLabel = new Label
            {
                Dock = DockStyle.Bottom,
                Height = 30,
                ForeColor = Color.Gray,
                Font = new Font("Segoe UI", 9, FontStyle.Regular),
                TextAlign = ContentAlignment.MiddleLeft,
                Padding = new Padding(10, 0, 0, 0)
            };
            this.Controls.Add(statusLabel);

            // Cards Flow Layout Panel
            flowPanel = new FlowLayoutPanel
            {
                Dock = DockStyle.Fill,
                AutoScroll = true,
                Padding = new Padding(20)
            };
            this.Controls.Add(flowPanel);
        }

        private void RefreshHubs()
        {
            flowPanel.Controls.Clear();
            statusLabel.Text = "Fetching live parking facility updates...";

            var hubs = ApiService.FetchStatus(selectedSize);

            if (hubs == null || hubs.Count == 0)
            {
                statusLabel.Text = "Unable to connect to SmartPark Server (http://127.0.0.1:5000)";
                return;
            }

            statusLabel.Text = string.Format("Connected to SmartPark API | Loaded {0} Facilities for Size {1}", hubs.Count, selectedSize);

            foreach (var hub in hubs)
            {
                var card = CreateHubCard(hub);
                flowPanel.Controls.Add(card);
            }
        }

        private Panel CreateHubCard(ParkingHub hub)
        {
            var card = new Panel
            {
                Size = new Size(260, 220),
                Margin = new Padding(10),
                BackColor = Color.FromArgb(30, 41, 59)
            };

            var nameLabel = new Label
            {
                Text = hub.Name,
                Font = new Font("Segoe UI", 11, FontStyle.Bold),
                ForeColor = Color.White,
                Location = new Point(15, 15),
                Size = new Size(230, 45)
            };
            card.Controls.Add(nameLabel);

            var tagLabel = new Label
            {
                Text = hub.Tag,
                Font = new Font("Segoe UI", 8.5f, FontStyle.Italic),
                ForeColor = Color.Cyan,
                Location = new Point(15, 60),
                Size = new Size(230, 20)
            };
            card.Controls.Add(tagLabel);

            var infoLabel = new Label
            {
                Text = string.Format("📍 {0} km   ⏱️ {1} mins", hub.Distance, hub.Duration),
                Font = new Font("Segoe UI", 9.5f, FontStyle.Regular),
                ForeColor = Color.LightGray,
                Location = new Point(15, 90),
                Size = new Size(230, 20)
            };
            card.Controls.Add(infoLabel);

            var spotsLabel = new Label
            {
                Text = string.Format("{0} Spots Available", hub.CompatibleAvailable),
                Font = new Font("Segoe UI", 12, FontStyle.Bold),
                ForeColor = Color.LightGreen,
                Location = new Point(15, 120),
                Size = new Size(230, 25)
            };
            card.Controls.Add(spotsLabel);

            var btnBook = new Button
            {
                Text = "Reserve VIP Spot",
                Font = new Font("Segoe UI", 9.5f, FontStyle.Bold),
                ForeColor = Color.White,
                BackColor = Color.FromArgb(2, 132, 199),
                FlatStyle = FlatStyle.Flat,
                Location = new Point(15, 160),
                Size = new Size(230, 36)
            };
            btnBook.FlatAppearance.BorderSize = 0;
            btnBook.Click += (s, e) => OnBookClicked(hub);
            card.Controls.Add(btnBook);

            return card;
        }

        private void OnBookClicked(ParkingHub hub)
        {
            string plate = Microsoft.VisualBasic.Interaction.InputBox("Enter Vehicle License Plate Number (e.g. GJ01AB1234):", "SmartPark VIP Pass", "GJ01AB1234");
            if (string.IsNullOrEmpty(plate)) return;

            string slotId = hub.Id + "-" + selectedSize + "1";
            var reservation = ApiService.ReserveSlot(hub.Id, slotId, selectedSize, plate.ToUpper());

            if (reservation != null)
            {
                using (var dlg = new QrPassDialog(reservation))
                {
                    dlg.ShowDialog(this);
                }
                RefreshHubs();
            }
            else
            {
                MessageBox.Show("Booking failed! Check server availability.", "Error", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }
    }
}
