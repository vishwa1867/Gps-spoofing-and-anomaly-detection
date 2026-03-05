import math
from datetime import datetime, timedelta

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

MAX_SPEED_KMPH = 150        # upper realistic limit
MAX_JUMP_METERS = 500       # sudden jump threshold
EARTH_RADIUS = 6371000     # meters

# --------------------------------------------------
# UTILITY FUNCTIONS
# --------------------------------------------------

def haversine(lat1, lon1, lat2, lon2):
    """Distance between two GPS points in meters"""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi/2)**2 + \
        math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return 2 * EARTH_RADIUS * math.atan2(math.sqrt(a), math.sqrt(1-a))


def speed_kmph(distance_m, time_s):
    if time_s == 0:
        return float('inf')
    return (distance_m / time_s) * 3.6

# --------------------------------------------------
# CORE EVALUATION LOGIC
# --------------------------------------------------

def evaluate_claim(prev, curr):
    """
    prev, curr = {
        lat, lon, timestamp
    }
    """

    dist = haversine(
        prev["lat"], prev["lon"],
        curr["lat"], curr["lon"]
    )

    time_diff = (curr["timestamp"] - prev["timestamp"]).total_seconds()
    speed = speed_kmph(dist, time_diff)

    # --- RULES ---
    if dist > MAX_JUMP_METERS:
        verdict = "FAKE"
        reason = "Sudden jump"

    elif speed > MAX_SPEED_KMPH:
        verdict = "FAKE"
        reason = "Impossible speed"

    elif dist > 100:
        verdict = "SUSPICIOUS"
        reason = "Large movement"

    else:
        verdict = "REAL"
        reason = "Normal movement"

    return {
        "distance_m": round(dist, 2),
        "speed_kmph": round(speed, 2),
        "verdict": verdict,
        "reason": reason
    }

# --------------------------------------------------
# SAMPLE DEVICE LOCATION CLAIMS
# --------------------------------------------------

device_track = [
    {"lat": 17.3850, "lon": 78.4867, "timestamp": datetime.now()},
    {"lat": 17.3851, "lon": 78.4868, "timestamp": datetime.now() + timedelta(seconds=10)},
    {"lat": 17.3852, "lon": 78.4869, "timestamp": datetime.now() + timedelta(seconds=20)},
    # suspicious jump
    {"lat": 17.4100, "lon": 78.5200, "timestamp": datetime.now() + timedelta(seconds=30)},
]

# --------------------------------------------------
# RUN EVALUATION
# --------------------------------------------------

print("\n📍 LOCATION CLAIM EVALUATION")
print("=" * 85)
print(f"{'STEP':<6} {'DIST(m)':<10} {'SPEED(km/h)':<14} {'VERDICT':<12} REASON")
print("-" * 85)

for i in range(1, len(device_track)):
    result = evaluate_claim(device_track[i-1], device_track[i])

    print(
        f"{i:<6} {result['distance_m']:<10} "
        f"{result['speed_kmph']:<14} {result['verdict']:<12} {result['reason']}"
    )

print("\n✔ Location claims classified safely")
