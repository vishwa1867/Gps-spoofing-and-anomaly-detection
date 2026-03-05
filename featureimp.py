import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt

# ----------------------------
# 1. Load dataset
# ----------------------------
df = pd.read_csv("AV-GPS-Dataset-1.csv")

# Sort by time (important for velocity & jump calc)
df = df.sort_values(by="Run Time").reset_index(drop=True)
# ----------------------------
# 2. Feature Engineering
# ----------------------------
# GPS jump (meters) using Haversine
def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat/2)**2 + np.cos(lat1)*np.cos(lat2)*np.sin(dlon/2)**2
    return 2 * R * np.arcsin(np.sqrt(a))

df["gps_jump"] = haversine(
    df["GPS Latitude"].shift(1),
    df["GPS Longitude"].shift(1),
    df["GPS Latitude"],
    df["GPS Longitude"]
)

df["gps_jump"].fillna(0, inplace=True)

# Heading mismatch
df["heading_diff"] = abs(df["Heading (deg)"] - df["GPS Course"])
df["heading_diff"] = df["heading_diff"] % 360
df["heading_diff"] = np.where(df["heading_diff"] > 180,
                               360 - df["heading_diff"],
                               df["heading_diff"])

# Speed & acceleration
df["acceleration"] = df["Velocity (m/s)"].diff().fillna(0)

# Altitude consistency
df["altitude_diff"] = abs(df["Altitude AMSL (m)"].diff().fillna(0))

# ----------------------------
# 3. Rule-Based Labeling
# ----------------------------
# 0 = REAL, 1 = SUSPICIOUS, 2 = FAKE

def label_row(row):
    if row["gps_jump"] > 200:
        return 2  # FAKE
    if row["Velocity (m/s)"] > 60:
        return 2
    if row["heading_diff"] > 45:
        return 1  # SUSPICIOUS
    if row["GPS HDOP"] > 5:
        return 1
    if row["Satellite Count"] < 4:
        return 1
    return 0  # REAL

df["label"] = df.apply(label_row, axis=1)

# ----------------------------
# 4. Select ML Features
# ----------------------------
features = [
    "Velocity (m/s)",
    "acceleration",
    "gps_jump",
    "heading_diff",
    "GPS HDOP",
    "Satellite Count",
    "Yaw Rate (deg/s)",
    "Steering Angle (deg)",
    "Vertical Velocity (m/s)",
    "altitude_diff"
]

X = df[features]
y = df["label"]

# ----------------------------
# 5. Train / Test Split
# ----------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y
)

# ----------------------------
# 6. Train Model
# ----------------------------
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=12,
    min_samples_split=10,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# ----------------------------
# 7. Evaluation
# ----------------------------
y_pred = model.predict(X_test)

print("\nClassification Report:\n")
print(classification_report(y_test, y_pred,
      target_names=["REAL", "SUSPICIOUS", "FAKE"]))

print("\nConfusion Matrix:\n")
print(confusion_matrix(y_test, y_pred))

# ----------------------------
# 8. Feature Importance
# ----------------------------
importances = model.feature_importances_
plt.barh(features, importances)
plt.title("Feature Importance")
plt.show()
