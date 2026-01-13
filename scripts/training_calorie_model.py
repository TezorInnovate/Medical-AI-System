import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import joblib

# Step 1: Load the dataset
df = pd.read_csv("calorie_dataset.csv")

# Step 2: Features and target
X = df[["age", "gender", "height_cm", "weight_kg", "activity_level"]]
y = df["calorie_needs"]

# Step 3: Split into train and test sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Step 4: Train the model
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Step 5: Evaluate the model
y_pred = model.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"✅ Model trained.")
print(f"📉 Mean Absolute Error: {mae:.2f}")
print(f"📊 R² Score: {r2:.4f}")

# Step 6: Save the model
joblib.dump(model, "calorie_estimator_model.pkl")
print("💾 Model saved as 'calorie_estimator_model.pkl'")
