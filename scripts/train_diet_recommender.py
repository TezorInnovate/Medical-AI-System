# train_diet_recommender.py

import pandas as pd
import json
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import numpy as np

# Load dataset
df = pd.read_csv("synthetic_diet_dataset.csv")

# Convert JSON meal_plan to a dict
df["meal_plan"] = df["meal_plan"].apply(json.loads)

# Prepare input features and targets
X = df[["goal", "recommended_calories"]]
y_macros = df[["protein_g", "fat_g", "carbs_g"]]
y_meals = df["meal_plan"]

# ✅ FIXED: Use sparse_output=False for sklearn >= 1.2
encoder = OneHotEncoder(sparse_output=False)
X_encoded = encoder.fit_transform(X[["goal"]])
X_final = pd.concat([
    pd.DataFrame(X_encoded, columns=encoder.get_feature_names_out(["goal"])),
    X[["recommended_calories"]].reset_index(drop=True)
], axis=1)

# Train-test split
X_train, X_test, y_train_macros, y_test_macros = train_test_split(X_final, y_macros, test_size=0.2, random_state=42)

# Train model for macronutrient prediction
model_macros = RandomForestRegressor(n_estimators=100, random_state=42)
model_macros.fit(X_train, y_train_macros)

# Evaluate
y_pred_macros = model_macros.predict(X_test)
mae = mean_absolute_error(y_test_macros, y_pred_macros)
r2 = r2_score(y_test_macros, y_pred_macros)

print("✅ Macronutrient Model Trained")
print(f"📉 Mean Absolute Error: {mae:.2f}")
print(f"📊 R² Score: {r2:.4f}")

# Save the model and encoder
joblib.dump(model_macros, "diet_macros_model.pkl")
joblib.dump(encoder, "goal_encoder.pkl")

# Prepare and save meal plans mapping
meal_plan_map = {}

for _, row in df.iterrows():
    key = f"{row['goal']}_{int(row['recommended_calories'])}"
    if key not in meal_plan_map:
        meal_plan_map[key] = row["meal_plan"]

with open("meal_plan_lookup.json", "w") as f:
    json.dump(meal_plan_map, f, indent=4)

print("💾 Saved: 'diet_macros_model.pkl', 'goal_encoder.pkl', 'meal_plan_lookup.json'")
