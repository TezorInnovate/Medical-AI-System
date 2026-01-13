import streamlit as st  # type: ignore
from utils.profile_manager import get_all_usernames, get_user_profile, save_user_profile
import joblib  # type: ignore
import json
import numpy as np

# Load models and lookup
macros_model = joblib.load("models/diet_macros_model.pkl")
goal_encoder = joblib.load("models/goal_encoder.pkl")
with open("models/meal_plan_lookup.json", "r") as f:
    meal_plan_lookup = json.load(f)
 
st.set_page_config(page_title="🧠 Diet & Health Advisory", layout="centered")
st.title("🍽️ Diet & Health Advisory")

# Session state initialization
if "advisory_requested" not in st.session_state:
    st.session_state.advisory_requested = False
if "advisory_data" not in st.session_state:
    st.session_state.advisory_data = None

# Step 1: Select a user
usernames = get_all_usernames()
selected_user = st.selectbox("Select a User", usernames)

if selected_user:
    profile = get_user_profile(selected_user)

    if not profile:
        st.warning("User profile not found.")
        st.stop()

    st.subheader("👤 User Info")
    st.write(f"**Name:** {profile.get('name')}")
    st.write(f"**Goal:** {profile.get('goal', 'Not specified')}")
    st.write(f"**Calorie Needs:** {profile.get('calorie_needs', 'Not calculated')} kcal/day")

    if st.button("📊 Generate Diet and Health Advisory"):
        st.session_state.advisory_requested = True

        goal = profile.get("goal")
        calories = profile.get("calorie_needs")

        if not goal or not calories:
            st.session_state.advisory_data = None
        else:
            encoded_goal = goal_encoder.transform([[goal]])[0]
            X_input = np.array([np.append(encoded_goal, calories)])
            y_pred = macros_model.predict(X_input)[0]

            protein_g, fat_g, carbs_g = map(lambda x: round(x, 2), y_pred)
            # Construct the exact key
            key = f"{goal}_{int(calories)}"
            meals = meal_plan_lookup.get(key)

            # If key not found, search for closest matching key
            if not meals:
                possible_keys = [k for k in meal_plan_lookup if goal in k]
                closest_key = min(possible_keys, key=lambda k: abs(int(k.split('_')[-1]) - int(calories))) if possible_keys else None
                if closest_key:
                    meals = meal_plan_lookup[closest_key]
                    st.warning(f"Exact meal plan not found. Using closest match: {closest_key}")
                else:
                    meals = {}
                    st.error("No suitable meal plan found in the lookup.")

            diet_plan = {
                "total_calories": calories,
                "protein_g": protein_g,
                "fat_g": fat_g,
                "carbs_g": carbs_g,
                "meals": meals
            }

            # Dynamically generate precautionary foods from anomaly report
            anomaly_report = profile.get("anomaly_report", {})
            precautionary_foods = []

            if anomaly_report:
                for test, result in anomaly_report.items():
                    if "high" in result.lower():
                        precautionary_foods.append(f"Reduce foods that increase {test}")
                    elif "low" in result.lower():
                        precautionary_foods.append(f"Include foods rich in {test}")
            else:
                precautionary_foods = [
                    "Avoid sugary drinks",
                    "Limit processed foods",
                    "Watch sodium intake"
                ]

            # --- Logical Doctor's Note Generation ---
            doctor_advice_parts = []
            
            # Macronutrient recommendation
            doctor_advice_parts.append(
                f"Maintain a balanced intake of macronutrients: {protein_g}g protein, {fat_g}g fat, and {carbs_g}g carbohydrates per day."
            )
            
            # Include anomalies if any
            anomalies = profile.get("report_anomalies", [])
            
            if anomalies:
                doctor_advice_parts.append("Based on your recent lab report, the following anomalies were detected:")
            
                for item in anomalies:
                    if "LOW" in item.upper():
                        doctor_advice_parts.append(f"- {item}. Please ensure this parameter is improved through appropriate nutrition or medical advice.")
                    elif "HIGH" in item.upper():
                        doctor_advice_parts.append(f"- {item}. Consider lifestyle changes or medications to bring it back to the normal range.")
                    else:
                        doctor_advice_parts.append(f"- {item}")
            
            # Generic wellness advice
            doctor_advice_parts.append("Stay hydrated, engage in regular physical activity, and consult a healthcare provider for further evaluation and guidance.")
            
            # Final doctor note string
            doctor_advice = "\n".join(doctor_advice_parts)

            # Save to session state
            st.session_state.advisory_data = {
                "diet_plan": diet_plan,
                "precautionary_foods": precautionary_foods,
                "doctor_advice": doctor_advice
            }

            # Save to profile
            profile["recommended_diet"] = diet_plan
            profile["health_advisory"] = doctor_advice
            profile["precautionary_foods"] = precautionary_foods
            save_user_profile(profile)

    # Display advisory only if generated
    if st.session_state.advisory_requested:
        advisory = st.session_state.advisory_data

        if advisory:
            diet = advisory["diet_plan"]
            st.subheader("✅ Personalized Diet Plan")
            st.write(f"**Total Calories:** {diet['total_calories']} kcal")
            st.write(f"**Protein:** {diet['protein_g']} g")
            st.write(f"**Fats:** {diet['fat_g']} g")
            st.write(f"**Carbohydrates:** {diet['carbs_g']} g")

            st.markdown("**🍳 Meal Suggestions:**")
            for meal, items in diet["meals"].items():
                st.markdown(f"- **{meal.capitalize()}**: {', '.join(items)}")

            st.subheader("⚠️ Precautionary Advice")
            for item in advisory["precautionary_foods"]:
                st.markdown(f"- {item}")

            st.subheader("🩺 Doctor's Note")
            st.info(advisory["doctor_advice"])

            st.success("✅ Recommendations saved to user profile.")
        else:
            st.warning("Could not generate advisory. Please ensure the profile has valid data.")
