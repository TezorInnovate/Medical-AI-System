import streamlit as st
import requests
import subprocess
import time
from utils.profile_manager import get_all_usernames, get_user_profile

st.set_page_config(page_title="💬 Smart Chatbot Assistant", layout="centered")

# -------------- Check if Mistral is Running --------------
def is_mistral_running():
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "mistral", "prompt": "Hello", "stream": False},
            timeout=5
        )
        return response.status_code == 200
    except:
        return False

def start_mistral_model():
    try:
        OLLAMA_PATH = r"C:\Users\Faizan\AppData\Local\Programs\Ollama\ollama.exe"  # Ensure this path is correct
        subprocess.Popen(["start", "/B", OLLAMA_PATH, "run", "mistral"], shell=True)
        time.sleep(5)
    except Exception as e:
        st.error(f"⚠️ Failed to start Mistral: {e}")

# Start Mistral if not running
if not is_mistral_running():
    with st.spinner("🚀 Starting Mistral model..."):
        start_mistral_model()

# -------------- UI Title and Instructions --------------
st.title("💬 Smart Health Chatbot Assistant")
st.markdown("""
Welcome to your health assistant powered by **Mistral AI** running locally.  
Ask any health-related question — general advice, diet tips, or something about your personal health profile.
""")

# -------------- User Profile Selection --------------
usernames = get_all_usernames()
selected_user = st.selectbox("🧍 Select User Profile", usernames)
profile = get_user_profile(selected_user) if selected_user else {}

# -------------- Profile to Context Formatter --------------
def format_profile_context(profile):
    context_parts = []

    # Basic Info
    context_parts.append(f"Name: {profile.get('name', 'N/A')}")
    context_parts.append(f"Age: {profile.get('age', 'N/A')}, Gender: {profile.get('gender', 'N/A')}")
    context_parts.append(f"Height: {profile.get('height', 'N/A')} cm, Weight: {profile.get('weight', 'N/A')} kg")
    context_parts.append(f"Activity Level: {profile.get('activity_level', 'N/A')}, Goal: {profile.get('goal', 'N/A')}")

    # Doctor's Note
    if "health_advisory" in profile:
        context_parts.append(f"Doctor's Note: {profile['health_advisory']}")

    # Diet Plan
    diet = profile.get("recommended_diet", {})
    if diet:
        context_parts.append(f"Diet Plan: {diet.get('total_calories', 'N/A')} kcal/day with "
                             f"{diet.get('protein_g', 'N/A')}g protein, "
                             f"{diet.get('fat_g', 'N/A')}g fat, "
                             f"{diet.get('carbs_g', 'N/A')}g carbs.")
        meals = diet.get("meals", {})
        if meals:
            meal_str = "; ".join(f"{meal.title()}: {', '.join(items)}" for meal, items in meals.items())
            context_parts.append(f"Meal Suggestions: {meal_str}")

    # Lab Anomalies
    anomalies = profile.get("report_anomalies", [])
    if anomalies:
        context_parts.append("Lab Report Anomalies: " + "; ".join(anomalies))

    return "\n".join(context_parts)

# -------------- Chat With Mistral Function --------------
def chat_with_mistral(user_input, profile, model="mistral"):
    try:
        context = format_profile_context(profile)
        full_prompt = f"""You are a helpful AI health assistant. Use the following user's health profile to provide personalized answers.

--- USER PROFILE ---
{context}

--- QUESTION ---
{user_input}

Respond concisely and helpfully based on the data above.
"""
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": model, "prompt": full_prompt, "stream": False},
            timeout=60
        )
        if response.ok:
            return response.json().get("response", "🤖 Sorry, I couldn't understand that.")
        else:
            return "⚠️ Error: Mistral model did not respond properly."
    except Exception as e:
        return f"⚠️ Error: {str(e)}"

# -------------- Chat Interface --------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_input("Ask your question:", placeholder="e.g., What diet should I follow?")
    submitted = st.form_submit_button("Send")

if submitted and user_input and profile:
    st.session_state.chat_history.append(("🧑 You", user_input))
    bot_reply = chat_with_mistral(user_input, profile)
    st.session_state.chat_history.append(("🤖 Assistant", bot_reply))

# -------------- Display Chat History --------------
st.markdown("---")
st.subheader("🗨️ Chat History")
chat_container = st.container()

with chat_container:
    for sender, message in st.session_state.chat_history[::-1]:
        bg_color = "#BC13FE" if sender == "🤖 Assistant" else "#696969"
        align = "left" if sender == "🤖 Assistant" else "right"
        st.markdown(f"""
        <div style='background-color:{bg_color}; padding: 10px 15px; border-radius: 10px; margin-bottom: 10px; text-align: {align};'>
            <b>{sender}:</b><br>{message}
        </div>
        """, unsafe_allow_html=True)
