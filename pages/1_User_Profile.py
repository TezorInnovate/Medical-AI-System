import streamlit as st # type: ignore
from utils.profile_manager import save_user_profile, get_all_usernames

st.title("📝 Create User Profile")

st.subheader("Basic Information")
name = st.text_input("Name")
age = st.number_input("Age", min_value=0, max_value=120, step=1)
gender = st.selectbox("Gender", ["Male", "Female", "Other"])
weight = st.number_input("Weight (kg)", min_value=1.0)
height = st.number_input("Height (cm)", min_value=30.0)

st.subheader("Health & Lifestyle")
activity_level = st.selectbox("Activity Level", ["Sedentary", "Lightly Active", "Moderately Active", "Very Active"])
goal = st.selectbox("Goal", ["Lose Weight", "Maintain Weight", "Gain Weight"])
existing_conditions = st.multiselect("Existing Medical Conditions", ["Diabetes", "Hypertension", "Thyroid", "None"])
allergies = st.text_input("Allergies (optional)")

if st.button("💾 Save Profile"):
    profile = {
        "name": name,
        "age": age,
        "gender": gender,
        "weight": weight,
        "height": height,
        "activity_level": activity_level,
        "goal": goal,
        "existing_conditions": existing_conditions,
        "allergies": allergies,
    }
    save_user_profile(profile)
    st.success(f"Profile for {name} saved successfully!")

st.divider()
st.subheader("📋 Existing Profiles")
st.write(get_all_usernames())
