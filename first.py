import random
import math
import time
from datetime import datetime

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

CENTER_LAT = 17.3850      # Reference center (Hyderabad)
CENTER_LON = 78.4867
PERIMETER_RADIUS_M = 50   # change to 500 for 500m

NORMAL_NOISE = 0.00001    # normal GPS jitter
DISTURB_NOISE = 0.0003    # disturbed / fluctuating signal

# --------------------------------------------------
# UTILITY FUNCTIONS
# --------------------------------------------------

def meters_distance(lat1, lon1, lat2, lon2):
    """
    Approximate distance in meters between two GPS points
    """
    dx = (lat2 - lat1) * 111000
    dy = (lon2 - lon1) * 111000
    return math.sqrt(dx*dx + dy*dy)


def within_perimeter(lat, lon):
    dist = meters_distance(CENTER_LAT, CENTER_LON, lat, lon)
    return dist <= PERIMETER_RADIUS_M, dist


# --------------------------------------------------
# DEVICE SIMULATION
# --------------------------------------------------

class VirtualDevice:
    def __init__(self, device_id, lat, lon):
        self.device_id = device_id
        self.base_lat = lat
        self.base_lon = lon

    def emit_signal(self, noise=0.0, signal_type="NORMAL"):
        lat = self.base_lat + random.uniform(-noise, noise)
        lon = self.base_lon + random.uniform(-noise, noise)

        inside, distance = within_perimeter(lat, lon)

        return {
            "device": self.device_id,
            "latitude": round(lat, 6),
            "longitude": round(lon, 6),
            "distance_m": round(distance, 2),
            "inside_perimeter": inside,
            "signal_type": signal_type,
            "timestamp": datetime.now().isoformat()
        }


# --------------------------------------------------
# CREATE DEVICES (PHONES)
# --------------------------------------------------

devices = [
    VirtualDevice("PHONE_1", 17.3851, 78.4868),
    VirtualDevice("PHONE_2", 17.3849, 78.4866),
    VirtualDevice("PHONE_3", 17.3850, 78.4869),
]

# --------------------------------------------------
# SIMULATION PHASES
# --------------------------------------------------

def generate_normal_signals():
    signals = []
    for d in devices:
        signals.append(d.emit_signal(noise=NORMAL_NOISE, signal_type="NORMAL"))
    return signals


def generate_disturbed_signals():
    signals = []
    for d in devices:
        signals.append(d.emit_signal(noise=DISTURB_NOISE, signal_type="DISTURBED"))
    return signals


def generate_fake_signals():
    return [
        {
            "device": "FAKE_1",
            "latitude": 17.3920,
            "longitude": 78.4950,
            "distance_m": round(
                meters_distance(CENTER_LAT, CENTER_LON, 17.3920, 78.4950), 2
            ),
            "inside_perimeter": False,
            "signal_type": "INJECTED_FAKE",
            "timestamp": datetime.now().isoformat()
        }
    ]


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

if __name__ == "__main__":

    print("\n📡 VIRTUAL GPS SIGNAL FIELD SIMULATION")
    print("=" * 50)
    print(f"Center        : {CENTER_LAT}, {CENTER_LON}")
    print(f"Perimeter     : {PERIMETER_RADIUS_M} meters")
    print("=" * 50)

    all_signals = []

    # Phase 1: Normal signals
    print("\n✅ NORMAL SIGNALS")
    normal = generate_normal_signals()
    all_signals.extend(normal)

    # Phase 2: Disturbance / fluctuation
    print("\n⚠️ DISTURBED SIGNALS")
    disturbed = generate_disturbed_signals()
    all_signals.extend(disturbed)

    # Phase 3: Fake / injected signals
    print("\n❌ FAKE SIGNALS")
    fake = generate_fake_signals()
    all_signals.extend(fake)

    # Display output
    print("\n📊 FINAL OBSERVED SIGNALS")
    print("-" * 90)
    print(
        f"{'DEVICE':<10} {'LAT':<10} {'LON':<10} "
        f"{'DIST(m)':<10} {'ZONE':<10} {'TYPE':<15}"
    )
    print("-" * 90)

    for s in all_signals:
        zone = "INSIDE" if s["inside_perimeter"] else "OUTSIDE"
        print(
            f"{s['device']:<10} {s['latitude']:<10} {s['longitude']:<10} "
            f"{s['distance_m']:<10} {zone:<10} {s['signal_type']:<15}"
        )

    print("\n✔ Simulation completed safely (software-only)")
