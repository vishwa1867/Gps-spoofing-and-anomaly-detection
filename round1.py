import tkinter as tk
from tkinter import ttk
import random
import time

class GNSSSimulator:
    def __init__(self):
        self.real_lat = 17.642806
        self.real_lon = 77.798944
        self.alt = 12.4
        self.heading = 184.2
        self.imu_vel = 0.03
        self.gnss_vel = 0.03
        self.drift = 0.0
        self.spoof = False
        self.defense = False
    def update(self):
        if self.spoof and not self.defense:
            self.drift += 0.2
            self.gnss_vel = 0.8
            self.imu_vel = 0.03
        elif self.defense:
            self.drift = max(0.05, self.drift - 0.25)
            self.gnss_vel = 0.05
            self.imu_vel = 0.04
        else:
            self.drift = 0.0
            self.gnss_vel = 0.03
            self.imu_vel = 0.03

        spoof_lat = self.real_lat + (self.drift / 111111)
        spoof_lon = self.real_lon + (self.drift / 111111)

        diff = abs(self.gnss_vel - self.imu_vel)
        compromised = diff > 0.2

        return {
            "lat": spoof_lat,
            "lon": spoof_lon,
            "alt": self.alt,
            "heading": self.heading,
            "imu_vel": self.imu_vel,
            "gnss_vel": self.gnss_vel,
            "diff": diff,
            "drift": self.drift,
            "compromised": compromised
        }

class GNSSUI:
    def __init__(self, root):
        self.sim = GNSSSimulator()
        self.root = root
        self.root.title("UAV GNSS Integrity Monitor & Spoof Console")
        self.root.geometry("900x520")
        self.root.configure(bg="#0b0f14")

        self.create_styles()
        self.create_layout()
        self.update_ui()

    def create_styles(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("TLabel", background="#0b0f14", foreground="#e6edf3", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 12, "bold"))
        style.configure("Value.TLabel", font=("Consolas", 11))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)

    def panel(self, parent, title):
        frame = tk.Frame(parent, bg="#111821", bd=1, relief="solid")
        header = ttk.Label(frame, text=title, style="Header.TLabel")
        header.pack(anchor="w", padx=8, pady=6)
        return frame

    def create_layout(self):
        top = tk.Frame(self.root, bg="#0b0f14")
        top.pack(fill="both", expand=True, padx=10, pady=10)

        left = self.panel(top, "UAV Position")
        left.pack(side="left", fill="both", expand=True, padx=6)

        center = self.panel(top, "GNSS Status")
        center.pack(side="left", fill="both", expand=True, padx=6)

        right = self.panel(top, "Spoof Module")
        right.pack(side="left", fill="both", expand=True, padx=6)

        bottom = self.panel(self.root, "Navigation Integrity")
        bottom.pack(fill="x", padx=10, pady=6)

        # Position labels
        self.lat = ttk.Label(left, style="Value.TLabel")
        self.lon = ttk.Label(left, style="Value.TLabel")
        self.alt = ttk.Label(left, style="Value.TLabel")
        self.heading = ttk.Label(left, style="Value.TLabel")
        self.gvel = ttk.Label(left, style="Value.TLabel")

        for w in [self.lat, self.lon, self.alt, self.heading, self.gvel]:
            w.pack(anchor="w", padx=10, pady=2)

        # GNSS status
        self.sat = ttk.Label(center, text="Satellites: 14", style="Value.TLabel")
        self.fix = ttk.Label(center, text="Fix: 3D", style="Value.TLabel")
        self.hdop = ttk.Label(center, text="HDOP: 0.8", style="Value.TLabel")
        self.signal = ttk.Label(center, text="Signal: STRONG", style="Value.TLabel")
        self.sat.pack(anchor="w", padx=10, pady=2)
        self.fix.pack(anchor="w", padx=10, pady=2)
        self.hdop.pack(anchor="w", padx=10, pady=2)
        self.signal.pack(anchor="w", padx=10, pady=2)

        # Spoof panel
        self.offset = ttk.Label(right, style="Value.TLabel")
        self.drift = ttk.Label(right, style="Value.TLabel")
        self.status = ttk.Label(right, style="Value.TLabel")
        self.offset.pack(anchor="w", padx=10, pady=2)
        self.drift.pack(anchor="w", padx=10, pady=2)
        self.status.pack(anchor="w", padx=10, pady=6)

        # Integrity
        self.imu = ttk.Label(bottom, style="Value.TLabel")
        self.gnss = ttk.Label(bottom, style="Value.TLabel")
        self.diff = ttk.Label(bottom, style="Value.TLabel")
        self.integrity = ttk.Label(bottom, style="Value.TLabel")
        self.imu.pack(anchor="w", padx=10, pady=2)
        self.gnss.pack(anchor="w", padx=10, pady=2)
        self.diff.pack(anchor="w", padx=10, pady=2)
        self.integrity.pack(anchor="w", padx=10, pady=2)

        # Buttons
        btn_frame = tk.Frame(self.root, bg="#0b0f14")
        btn_frame.pack(pady=6)

        ttk.Button(btn_frame, text="NORMAL", command=self.normal).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="ACTIVATE SPOOF", command=self.spoof).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="ENABLE DEFENSE", command=self.defense).pack(side="left", padx=6)
        ttk.Button(btn_frame, text="RESET", command=self.reset).pack(side="left", padx=6)

    def normal(self):
        self.sim.spoof = False
        self.sim.defense = False

    def spoof(self):
        self.sim.spoof = True
        self.sim.defense = False

    def defense(self):
        self.sim.defense = True

    def reset(self):
        self.sim.spoof = False
        self.sim.defense = False
        self.sim.drift = 0

    def update_ui(self):
        data = self.sim.update()

        self.lat.config(text=f"Latitude : {data['lat']:.6f}")
        self.lon.config(text=f"Longitude: {data['lon']:.6f}")
        self.alt.config(text=f"Altitude : {data['alt']} m")
        self.heading.config(text=f"Heading  : {data['heading']}°")
        self.gvel.config(text=f"GroundVel: {data['gnss_vel']:.2f} m/s")

        self.offset.config(text=f"Offset ≈ {data['drift']:.2f} m")
        self.drift.config(text=f"Drift Magnitude: {data['drift']:.2f} m")

        if self.sim.spoof and not self.sim.defense:
            self.status.config(text="Status: SPOOF ACTIVE", foreground="#ff4d4d")
        elif self.sim.defense:
            self.status.config(text="Status: GNSS REJECTED", foreground="#ffb84d")
        else:
            self.status.config(text="Status: NORMAL", foreground="#4dff88")

        self.imu.config(text=f"IMU Velocity : {data['imu_vel']:.2f} m/s")
        self.gnss.config(text=f"GNSS Velocity: {data['gnss_vel']:.2f} m/s")
        self.diff.config(text=f"Difference   : {data['diff']:.2f} m/s")

        if data['compromised']:
            self.integrity.config(text="Integrity: COMPROMISED", foreground="#ff4d4d")
        else:
            self.integrity.config(text="Integrity: STABLE", foreground="#4dff88")

        self.root.after(1000, self.update_ui)


if __name__ == "__main__":
    root = tk.Tk()
    app = GNSSUI(root)
    root.mainloop()