import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# ----------------------------
# Load data
# ----------------------------
df = pd.read_csv("gps_data.csv")
df = df.sort_values(by="Run Time").reset_index(drop=True)

# ----------------------------
# Utility: Haversine distance
# ----------------------------
def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat/2)**2 + np.cos(lat1)*np.cos(lat2)*np.sin(dlon/2)**2
    return 2 * R * np.arcsin(np.sqrt(a))

# ----------------------------
# Feature Engineering
# ----------------------------
df["gps_jump"] = haversine(
    df["GPS Latitude"].shift(1),
    df["GPS Longitude"].shift(1),
    df["GPS Latitude"],
    df["GPS Longitude"]
).fillna(0)

df["speed"] = df["Velocity (m/s)"]
df["acceleration"] = df["speed"].diff().fillna(0)

df["heading_diff"] = abs(df["Heading (deg)"] - df["GPS Course"])
df["heading_diff"] = np.where(df["heading_diff"] > 180,
                               360 - df["heading_diff"],
                               df["heading_diff"])

df["altitude_jump"] = df["Altitude AMSL (m)"].diff().abs().fillna(0)

# ----------------------------
# Rule-Based Ground Truth
# ----------------------------
# 0 = REAL, 1 = SUSPICIOUS, 2 = FAKE

def label_data(row):
    if row["gps_jump"] > 200:
        return 2
    if row["speed"] > 60:
        return 2
    if row["heading_diff"] > 45:
        return 1
    if row["GPS HDOP"] > 5:
        return 1
    if row["Satellite Count"] < 4:
        return 1
    return 0

df["label"] = df.apply(label_data, axis=1)

# ----------------------------
# ML Input
# ----------------------------
features = [
    "speed",
    "acceleration",
    "gps_jump",
    "heading_diff",
    "altitude_jump",
    "GPS HDOP",
    "Satellite Count",
    "Yaw Rate (deg/s)",
    "Steering Angle (deg)",
    "Vertical Velocity (m/s)"
]

X = df[features]
y = df["label"]

# ----------------------------
# Train / Test Split
# ----------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)

# ----------------------------
# Train GPS Spoofing Model
# ----------------------------
model = RandomForestClassifier(
    n_estimators=300,
    max_depth=15,
    class_weight="balanced",
    n_jobs=-1,
    random_state=42
)

model.fit(X_train, y_train)

# ----------------------------
# Run Analysis
# ----------------------------
y_pred = model.predict(X_test)

print("\nGPS SPOOFING ANALYSIS RESULT\n")
print(classification_report(
    y_test,
    y_pred,
    target_names=["REAL", "SUSPICIOUS", "FAKE"]
))

# ----------------------------
# Apply model to FULL dataset
# ----------------------------
df["prediction"] = model.predict(X)

df["prediction"] = df["prediction"].map({
    0: "REAL",
    1: "SUSPICIOUS",
    2: "FAKE"
})

df.to_csv("gps_spoofing_output.csv", index=False)

print("\nSaved output to gps_spoofing_output.csv")
