import os
import json
import streamlit as st  # type: ignore
from utils.profile_manager import get_all_usernames, get_user_profile
from fpdf import FPDF  # type: ignore
import pandas as pd  # type: ignore

st.set_page_config(page_title="📊 User Dashboard", layout="centered")
st.title("📊 User Dashboard")

# 1. Select user
usernames = get_all_usernames()
selected_user = st.selectbox("Select a User", usernames)

# 2. Load user profile
def load_profile(username):
    user_file = os.path.join("users", f"{username}.json")
    if os.path.exists(user_file):
        with open(user_file, "r") as f:
            return json.load(f)
    return None

profile = load_profile(selected_user)

if profile:
    st.subheader("👤 Basic Information")
    st.markdown(f"**Name:** {profile.get('name', '')}")
    st.markdown(f"**Age:** {profile.get('age', '')}")
    st.markdown(f"**Gender:** {profile.get('gender', '')}")
    st.markdown(f"**Height (cm):** {profile.get('height', '')}")
    st.markdown(f"**Weight (kg):** {profile.get('weight', '')}")
    st.markdown(f"**Activity Level:** {profile.get('activity_level', '')}")
    st.markdown(f"**Goal:** {profile.get('goal', '')}")

    # Calculated Metrics in colored box
    st.subheader("📈 Calculated Metrics")
    bmi = profile.get("bmi", "N/A")
    bmr = profile.get("bmr", "N/A")
    calories = profile.get("calorie_needs", "N/A")
    st.success(f"**BMI:** {bmi}  |  **BMR:** {bmr}  |  **Daily Calorie Needs:** {calories} kcal")

    # Lab Metrics Table
    st.subheader("🧪 Lab Metrics")
    excluded_keys = {
        'name', 'age', 'gender', 'height', 'weight', 'activity_level', 'goal',
        'bmi', 'bmr', 'calorie_needs', 'recommended_diet', 'health_advisory'
    }
    lab_metrics = {k: v for k, v in profile.items() if k not in excluded_keys}

    if lab_metrics:
        # Normalize values to avoid mixed types
        normalized_lab_metrics = []
        for k, v in lab_metrics.items():
            if isinstance(v, list):
                value_str = ", ".join(map(str, v))  # Convert list to comma-separated string
            else:
                value_str = str(v)
            normalized_lab_metrics.append((k.replace("_", " ").title(), value_str))

        lab_df = pd.DataFrame(normalized_lab_metrics, columns=["Metric", "Value"])
        st.table(lab_df)
    else:
        st.info("No lab metrics available.")

    # Recommended Diet
    st.subheader("🥗 Recommended Diet")
    recommended_diet = profile.get("recommended_diet", {})
    if recommended_diet:
        st.write(f"**Total Calories:** {recommended_diet.get('total_calories', 'N/A')} kcal")
        st.write(f"**Protein:** {recommended_diet.get('protein_g', 'N/A')} g")
        st.write(f"**Fats:** {recommended_diet.get('fat_g', 'N/A')} g")
        st.write(f"**Carbohydrates:** {recommended_diet.get('carbs_g', 'N/A')} g")

        meals = recommended_diet.get("meals", {})
        if meals:
            meal_data = [(meal.title(), ", ".join(items) if isinstance(items, list) else str(items)) for meal, items in meals.items()]
            df_meals = pd.DataFrame(meal_data, columns=["Meal Time", "Foods"])
            st.table(df_meals)
    else:
        st.warning("Recommended diet not found. Please run the Diet & Health Advisory page.")

    # Health Advisory in colored box
    st.subheader("🩺 Health Advisory")
    health_advice = profile.get("health_advisory", "No doctor advice available.")
    st.info(f"**Doctor's Note:**\n\n{health_advice}")

    def generate_pdf(user_profile):
        from fpdf import FPDF

        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.set_font("Arial", size=12)

        def safe_str(value):
            """Safely encode strings for Latin-1 compatibility."""
            return str(value).encode('latin-1', 'replace').decode('latin-1')

        def header(title):
            pdf.set_fill_color(230, 230, 250)
            pdf.set_text_color(40, 40, 40)
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 10, txt=safe_str(title), ln=True, align='L', fill=True)
            pdf.ln(2)

        def add_key_value(key, value):
            pdf.set_font("Arial", size=10)
            pdf.set_text_color(0, 0, 0)
            pdf.cell(50, 8, f"{safe_str(key)}:", border=0)
            pdf.cell(0, 8, safe_str(value), ln=True)

        def add_spacer(h=5):
            pdf.ln(h)

        # Title
        pdf.set_font("Arial", 'B', 16)
        pdf.set_text_color(30, 30, 30)
        pdf.cell(0, 10, txt=safe_str("User Health Report"), ln=True, align='C')
        pdf.ln(8)

        # Basic Info
        header("Basic Information")
        for field in ["name", "age", "gender", "height", "weight", "activity_level", "goal"]:
            val = user_profile.get(field, 'N/A')
            add_key_value(field.replace('_', ' ').title(), val)
        add_spacer()

        # Calculated Metrics
        header("Calculated Metrics")
        for field in ["bmi", "bmr", "calorie_needs"]:
            val = user_profile.get(field, 'N/A')
            add_key_value(field.upper(), val)
        add_spacer()

        # Lab Metrics
        header("Lab Metrics")
        excluded_keys = {
            "name", "age", "gender", "height", "weight", "activity_level", "goal",
            "bmi", "bmr", "calorie_needs", "recommended_diet", "health_advisory"
        }
        lab_metrics = {
            k.replace('_', ' ').title(): v
            for k, v in user_profile.items() if k not in excluded_keys
        }

        if lab_metrics:
            for k, v in lab_metrics.items():
                v_str = ", ".join(map(str, v)) if isinstance(v, list) else str(v)
                add_key_value(k, v_str)
        else:
            pdf.set_font("Arial", "I", 10)
            pdf.cell(0, 8, safe_str("No lab metrics available."), ln=True)
        add_spacer()

        # Recommended Diet
        header("Recommended Diet")
        recommended_diet = user_profile.get("recommended_diet", {})
        if recommended_diet:
            add_key_value("Total Calories", f"{recommended_diet.get('total_calories', 'N/A')} kcal")
            add_key_value("Protein", f"{recommended_diet.get('protein_g', 'N/A')} g")
            add_key_value("Fats", f"{recommended_diet.get('fat_g', 'N/A')} g")
            add_key_value("Carbohydrates", f"{recommended_diet.get('carbs_g', 'N/A')} g")

            meals = recommended_diet.get("meals", {})
            if meals:
                pdf.ln(4)
                pdf.set_font("Arial", 'B', 11)
                pdf.cell(0, 8, safe_str("Meals:"), ln=True)
                pdf.set_font("Arial", '', 10)
                for meal_time, items in meals.items():
                    items_str = ", ".join(items) if isinstance(items, list) else str(items)
                    pdf.cell(0, 8, safe_str(f"{meal_time.title()}: {items_str}"), ln=True)
        else:
            pdf.set_font("Arial", "I", 10)
            pdf.cell(0, 8, safe_str("Recommended diet not found."), ln=True)
        add_spacer()

        # Doctor's Note
        header("Doctor's Note")
        health_advice = user_profile.get("health_advisory", "No doctor's note available.")
        pdf.set_font("Arial", '', 10)
        pdf.multi_cell(0, 8, safe_str(health_advice))
        add_spacer()

        # Footer
        pdf.set_y(-20)
        pdf.set_font("Arial", 'I', 8)
        pdf.set_text_color(100)
        pdf.cell(0, 10, txt=safe_str("Generated by AI Health Assistant"), align='C')

        return bytes(pdf.output(dest="S"))
    
    st.download_button(
    label="📥 Download Full Health Report as PDF",
    data=generate_pdf(profile),
    file_name=f"{selected_user}_health_report.pdf",
    mime="application/pdf"
)

else:
    st.error("❌ User profile not found.")
