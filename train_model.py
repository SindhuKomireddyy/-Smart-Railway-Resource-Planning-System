import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
import joblib

# Load dataset
df = pd.read_csv("railway.csv")

# Convert date/time
df["Date"] = pd.to_datetime(df["Date"])
df["Month"] = df["Date"].dt.month
df["Day"] = df["Date"].dt.day

df["Hour"] = df["Time"].str.split(":").str[0].astype(int)

# Encode categorical columns
le_source = LabelEncoder()
le_dest = LabelEncoder()

df["Source"] = le_source.fit_transform(df["Source"])
df["Destination"] = le_dest.fit_transform(df["Destination"])

# Features
X = df[
    [
        "Source",
        "Destination",
        "Month",
        "Day",
        "Hour",
        "Holiday_Indicator",
        "Weekend_Indicator",
        "Number_of_Coaches",
    ]
]

# Target
y = df["Passenger_Count"]

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Model
model = RandomForestRegressor()

model.fit(X_train, y_train)

# Save model
joblib.dump(model, "model/demand_model.pkl")

print("Model trained and saved successfully!")