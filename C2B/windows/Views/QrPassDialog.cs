using System;
using System.Drawing;
using System.Windows.Forms;
using SmartParkDesktop.Models;

namespace SmartParkDesktop.Views
{
    public class QrPassDialog : Form
    {
        public QrPassDialog(Reservation reservation)
        {
            this.Text = "SmartPark VIP Pass";
            this.Size = new Size(420, 480);
            this.StartPosition = FormStartPosition.CenterParent;
            this.FormBorderStyle = FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.MinimizeBox = false;
            this.BackColor = Color.FromArgb(15, 23, 42);

            var titleLabel = new Label
            {
                Text = "🎉 VIP GATE PASS CONFIRMED",
                Font = new Font("Segoe UI", 14, FontStyle.Bold),
                ForeColor = Color.FromArgb(16, 185, 129),
                Location = new Point(20, 20),
                AutoSize = true
            };
            this.Controls.Add(titleLabel);

            var panel = new Panel
            {
                Location = new Point(20, 60),
                Size = new Size(360, 310),
                BackColor = Color.FromArgb(30, 41, 59)
            };

            var qrText = new Label
            {
                Text = "QR Code Payload:\n" + reservation.QrCodePayload,
                Font = new Font("Consolas", 9, FontStyle.Regular),
                ForeColor = Color.Cyan,
                Location = new Point(15, 15),
                Size = new Size(330, 60)
            };
            panel.Controls.Add(qrText);

            var detailsLabel = new Label
            {
                Text = string.Format("Building: {0}\nSlot Bay: {1}\nPlate: {2}\nPass ID: {3}",
                    reservation.BuildingName, reservation.SlotId, reservation.Plate, reservation.Id),
                Font = new Font("Segoe UI", 11, FontStyle.Regular),
                ForeColor = Color.White,
                Location = new Point(15, 90),
                Size = new Size(330, 180)
            };
            panel.Controls.Add(detailsLabel);

            this.Controls.Add(panel);

            var btnDone = new Button
            {
                Text = "Done",
                Font = new Font("Segoe UI", 10, FontStyle.Bold),
                ForeColor = Color.White,
                BackColor = Color.FromArgb(56, 189, 248),
                FlatStyle = FlatStyle.Flat,
                Location = new Point(140, 385),
                Size = new Size(120, 36)
            };
            btnDone.FlatAppearance.BorderSize = 0;
            btnDone.Click += (s, e) => this.Close();
            this.Controls.Add(btnDone);
        }
    }
}
