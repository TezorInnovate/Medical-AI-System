import joblib
import numpy as np

# Load model once
calorie_model = joblib.load("models/calorie_estimator_model.pkl")

def calculate_bmr_and_calories_ml(profile):
    """
    Predicts calorie needs using ML model and updates the profile dict.
    """
    try:
        age = int(profile.get("age", 0))
        gender = 1 if profile.get("gender", "").lower() == "male" else 0
        height_cm = float(profile.get("height", 0))
        weight_kg = float(profile.get("weight", 0))
        activity_level = float(profile.get("activity_level", 1.2))  # Default to sedentary

        # Input array for prediction
        features = np.array([[age, gender, height_cm, weight_kg, activity_level]])
        calorie_needs = float(calorie_model.predict(features)[0])

        # Add to profile
        profile["calorie_needs"] = round(calorie_needs, 2)

        return profile
    except Exception as e:
        print("⚠️ Error in calorie prediction:", e)
        return profile
