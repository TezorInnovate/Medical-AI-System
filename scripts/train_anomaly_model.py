import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# Load dataset
df = pd.read_csv("synthetic_lab_reports.csv")

# Separate features and labels
X = df.drop(columns=["is_anomaly"])
y = df["is_anomaly"]

# Split for evaluation (optional)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Create pipeline: Imputer + Isolation Forest
pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="mean")),
    ("model", IsolationForest(contamination=0.1, random_state=42))
])

# Train model
pipeline.fit(X_train)

# Predict on test set (convert to binary: 1 for anomaly, 0 for normal)
y_pred = pipeline.predict(X_test)
y_pred = np.where(y_pred == -1, 1, 0)

# Evaluate
print("📊 Classification Report:")
print(classification_report(y_test, y_pred))

# Save the trained model
joblib.dump(pipeline, "models/anomaly_detector_model.pkl")
print("✅ Model saved as 'models/anomaly_detector_model.pkl'")
