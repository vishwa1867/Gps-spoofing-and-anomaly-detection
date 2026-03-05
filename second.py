import random
import math
from datetime import datetime

# -----------------------------------
# CONFIG
# -----------------------------------

MY_LAT = 17.3850     # YOUR real GPS
MY_LON = 78.4867

PERIMETER_M = 50     # try 50 or 500
NUM_SIGNALS = 10     # nearby "signals"
FAKE_PROB = 0.3      # 30% fake signals

# -----------------------------------
# UTILS
# -----------------------------------

def meters_distance(lat1, lon1, lat2, lon2):
    dx = (lat2 - lat1) * 111000
    dy = (lon2 - lon1) * 111000
    return math.sqrt(dx*dx + dy*dy)

def random_offset(max_meters):
    return random.uniform(-max_meters, max_meters) / 111000

# -----------------------------------
# SIGNAL GENERATION
# -----------------------------------

signals = []

for i in range(NUM_SIGNALS):
    # create signals around YOU
    lat = MY_LAT + random_offset(PERIMETER_M)
    lon = MY_LON + random_offset(PERIMETER_M)

    distance = meters_distance(MY_LAT, MY_LON, lat, lon)

    # randomly mark fake or real
    is_fake = random.random() < FAKE_PROB

    signal = {
        "signal_id": f"SIGNAL_{i+1}",
        "latitude": round(lat, 6),
        "longitude": round(lon, 6),
        "distance_m": round(distance, 2),
        "inside_perimeter": distance <= PERIMETER_M,
        "label": "FAKE" if is_fake else "REAL",
        "timestamp": datetime.now().isoformat()
    }

    signals.append(signal)

# -----------------------------------
# OUTPUT
# -----------------------------------

print("\n📍 LOCAL GPS SIGNAL FIELD (ANCHOR = YOU)")
print("=" * 85)
print(f"{'ID':<10} {'LAT':<10} {'LON':<10} {'DIST(m)':<10} {'ZONE':<8} {'LABEL':<6}")
print("-" * 85)

for s in signals:
    zone = "IN" if s["inside_perimeter"] else "OUT"
    print(
        f"{s['signal_id']:<10} {s['latitude']:<10} {s['longitude']:<10} "
        f"{s['distance_m']:<10} {zone:<8} {s['label']:<6}"
    )

print("\n✔ Signals generated relative to your own GPS only")
