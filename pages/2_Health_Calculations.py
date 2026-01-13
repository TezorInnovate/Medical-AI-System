# pages/2_Health_Calculations.py

import streamlit as st  # type: ignore
import json
import os
import joblib
import numpy as np

# --- Load ML model ---
model_path = "models/calorie_estimator_model.pkl"
calorie_model = joblib.load(model_path)

# --- Functions ---
def load_user_profile(username):
    with open(f"users/{username}.json", "r") as f:
        return json.load(f)

def save_user_profile(username, data):
    with open(f"users/{username}.json", "w") as f:
        json.dump(data, f, indent=4)

def calculate_bmi(weight, height_cm):
    height_m = height_cm / 100
    return round(weight / (height_m ** 2), 2)

def calculate_bmr(weight, height_cm, age, gender):
    if gender.lower() == 'male':
        return round(10 * weight + 6.25 * height_cm - 5 * age + 5, 2)
    else:
        return round(10 * weight + 6.25 * height_cm - 5 * age - 161, 2)

def predict_calories_ml(profile):
    age = int(profile.get("age", 0))
    gender = 1 if profile.get("gender", "").lower() == "male" else 0
    height = float(profile.get("height", 0))
    weight = float(profile.get("weight", 0))

    # Handle activity level (can be numeric or label)
    activity_map = {
        "Sedentary": 1.2,
        "Lightly active": 1.375,
        "Moderately active": 1.55,
        "Very active": 1.725,
        "Extra active": 1.9
    }
    activity_level = profile.get("activity_level", 1.2)
    if isinstance(activity_level, str):
        activity_level = activity_map.get(activity_level, 1.2)

    features = np.array([[age, gender, height, weight, activity_level]])
    predicted = float(calorie_model.predict(features)[0])
    return round(predicted, 2)

# --- UI ---
st.title("🧮 Health Calculations & Calorie Recommendation (ML-Based)")

# Load user
usernames = [f.replace(".json", "") for f in os.listdir("users") if f.endswith(".json")]
selected_user = st.selectbox("Select a User", usernames)

if selected_user:
    profile = load_user_profile(selected_user)

    st.subheader("User Details")
    st.json(profile)

    bmi = calculate_bmi(profile["weight"], profile["height"])
    bmr = calculate_bmr(profile["weight"], profile["height"], profile["age"], profile["gender"])
    ml_calories = predict_calories_ml(profile)

    st.markdown(f"**BMI**: {bmi}")
    st.markdown(f"**BMR (Mifflin-St Jeor)**: {bmr} kcal/day")
    st.markdown(f"**Estimated Calorie Needs (ML Model)**: {ml_calories} kcal/day")

    # Update profile
    if st.button("Update User Profile with Calculations"):
        profile.update({
            "bmi": bmi,
            "bmr": bmr,
            "calorie_needs": ml_calories
        })
        save_user_profile(selected_user, profile)
        st.success("✅ Profile updated with ML-based calorie prediction and health metrics.")
