import tkinter as tk
from tkinter import messagebox, simpledialog
from Services.api_service import fetch_hubs, reserve_slot

class LinuxMainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SmartPark AI - Linux Desktop Driver Hub")
        self.geometry("900x650")
        self.configure(bg="#0f172a")

        self.selected_size = "M"

        # Header Frame
        header = tk.Frame(self, bg="#1e293b", height=70)
        header.pack(fill="x", side="top")

        title = tk.Label(header, text="🐧 SmartPark Linux Driver Hub", font=("Helvetica", 16, "bold"), fg="#38bdf8", bg="#1e293b")
        title.pack(side="left", padx=20, pady=15)

        # Vehicle Size Option
        size_label = tk.Label(header, text="Class Size:", font=("Helvetica", 10), fg="#ffffff", bg="#1e293b")
        size_label.pack(side="right", padx=(0, 10))

        self.size_var = tk.StringVar(value="M")
        size_menu = tk.OptionMenu(header, self.size_var, "S", "M", "L", command=self.on_size_change)
        size_menu.config(bg="#334155", fg="#ffffff", highlightthickness=0)
        size_menu.pack(side="right", padx=10)

        # Content Area
        self.cards_frame = tk.Frame(self, bg="#0f172a")
        self.cards_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Status Bar
        self.status_bar = tk.Label(self, text="Ready", font=("Helvetica", 9), fg="#94a3b8", bg="#1e293b", anchor="w", padx=10)
        self.status_bar.pack(fill="x", side="bottom")

        self.refresh_hubs()

    def on_size_change(self, value):
        self.selected_size = value
        self.refresh_hubs()

    def refresh_hubs(self):
        for widget in self.cards_frame.winfo_children():
            widget.destroy()

        self.status_bar.config(text="Fetching live parking availability from http://127.0.0.1:5000...")
        hubs = fetch_hubs(self.selected_size)

        if not hubs:
            self.status_bar.config(text="Error: Could not connect to SmartPark Server.")
            return

        self.status_bar.config(text=f"Connected to SmartPark API | Loaded {len(hubs)} Facilities for Size '{self.selected_size}'")

        for hub in hubs:
            card = tk.Frame(self.cards_frame, bg="#1e293b", bd=1, relief="solid", highlightbackground="#38bdf8", highlightthickness=1)
            card.pack(fill="x", pady=10, ipady=10, ipadx=10)

            title = tk.Label(card, text=f"{hub.name} ({hub.tag})", font=("Helvetica", 12, "bold"), fg="#ffffff", bg="#1e293b")
            title.pack(anchor="w", padx=10, pady=2)

            info = tk.Label(card, text=f"📍 {hub.distance} km   ⏱️ {hub.duration} mins drive", font=("Helvetica", 10), fg="#94a3b8", bg="#1e293b")
            info.pack(anchor="w", padx=10)

            spots = tk.Label(card, text=f"{hub.compatible_available} Spots Available", font=("Helvetica", 12, "bold"), fg="#10b981", bg="#1e293b")
            spots.pack(anchor="w", padx=10, pady=5)

            btn = tk.Button(
                card, 
                text="Reserve VIP Spot", 
                font=("Helvetica", 10, "bold"), 
                bg="#0284c7", 
                fg="#ffffff", 
                activebackground="#0369a1",
                command=lambda h=hub: self.on_reserve(h)
            )
            btn.pack(anchor="e", padx=10)

    def on_reserve(self, hub):
        plate = simpledialog.askstring("SmartPark VIP Pass", "Enter Vehicle License Plate Number (e.g. GJ01AB1234):", initialvalue="GJ01AB1234")
        if not plate:
            return

        slot_id = f"{hub.id}-{self.selected_size}1"
        res = reserve_slot(hub.id, slot_id, self.selected_size, plate.upper())

        if res:
            messagebox.showinfo("VIP Pass Confirmed", f"🎉 VIP Gate Pass Generated!\n\nBuilding: {res.building_name}\nSlot Bay: {res.slot_id}\nPlate: {res.plate}\nPass ID: {res.id}")
            self.refresh_hubs()
        else:
            messagebox.showerror("Error", "Reservation failed!")
