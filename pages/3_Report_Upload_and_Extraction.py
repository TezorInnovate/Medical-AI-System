import os
from pathlib import Path
import json
import streamlit as st  # type: ignore
import pytesseract  # type: ignore
from PIL import Image  # type: ignore
import fitz  # type: ignore  # PyMuPDF
from utils.profile_manager import get_all_usernames, get_user_profile, save_user_profile
import re
import numpy as np

st.title("📄 Health Report: Upload or Manual Entry")

# Load thresholds from JSON
with open("models/lab_test_thresholds.json", "r") as f:
    thresholds = json.load(f)

# Select user
usernames = get_all_usernames()
selected_user = st.selectbox("Select a User", usernames)

# Choose method
method = st.radio("Choose input method:", ["📄 Upload PDF/Image", "✍️ Manual Entry"])

# ----------------- Extraction Helpers -----------------

def extract_text_from_pdf(uploaded_file):
    doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def extract_text_from_image(uploaded_file):
    image = Image.open(uploaded_file)
    return pytesseract.image_to_string(image)

def extract_health_data(raw_text):
    extracted = {}
    patterns = {
        "hemoglobin": r"haemoglobin.*?([\d.]+)\s*gm/dl",
        "tlc": r"tlc.*?([\d,]+)\s*/cumm",
        "rbc_count": r"rbc count.*?([\d.]+)\s*10\^6/uL",
        "pcv": r"packed cell volume.*?([\d.]+)\s*%",
        "mcv": r"mcv.*?([\d.]+)\s*fL",
        "mch": r"mch\s*\(.*?\).*?([\d.]+)\s*pg",
        "mchc": r"mchc.*?([\d.]+)\s*g/dl",
        "platelet_count": r"platelet count.*?([\d.]+)\s*lakh/cumm",
        "neutrophils": r"neutrophil.*?([\d.]+)\s*%",
        "lymphocytes": r"lymphocyte.*?([\d.]+)\s*%",
        "eosinophils": r"eosinophils.*?([\d.]+)\s*%",
        "monocytes": r"monocytes.*?([\d.]+)\s*%",
        "basophils": r"basophils.*?([\d.]+)\s*%",
        "glucose": r"glucose.*?([\d.]+)",
        "cholesterol": r"cholesterol.*?([\d.]+)",
        "triglycerides": r"triglycerides.*?([\d.]+)",
        "wbc_count": r"wbc.*?([\d.]+)",
        "blood_pressure": r"(?:bp|blood pressure).*?(\d{2,3})[ /-](\d{2,3})"
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, raw_text, re.IGNORECASE)
        if match:
            try:
                if key == "blood_pressure":
                    extracted["blood_pressure_systolic"] = int(match.group(1))
                    extracted["blood_pressure_diastolic"] = int(match.group(2))
                else:
                    value = match.group(1).replace(",", "")
                    extracted[key] = float(value)
            except:
                continue

    return extracted

def detect_anomalies(data):
    anomalies = []
    for key, value in data.items():
        if key in thresholds:
            t = thresholds[key]
            min_val, max_val = t["min"], t["max"]
            if value < min_val:
                anomalies.append(f"{key.replace('_', ' ').title()} is LOW: {value} (Expected: {min_val} - {max_val})")
            elif value > max_val:
                anomalies.append(f"{key.replace('_', ' ').title()} is HIGH: {value} (Expected: {min_val} - {max_val})")

    # Special handling for blood pressure
    sys = data.get("blood_pressure_systolic")
    dia = data.get("blood_pressure_diastolic")
    if sys and dia:
        if sys >= 180 or dia >= 120:
            anomalies.append("Hypertensive Crisis: Systolic > 180 or Diastolic > 120")
        elif sys >= 140 or dia >= 90:
            anomalies.append("Hypertension Stage 2: Systolic ≥ 140 or Diastolic ≥ 90")
        elif sys >= 130 or dia >= 80:
            anomalies.append("Hypertension Stage 1: Systolic 130–139 or Diastolic 80–89")
        elif sys >= 120 and dia < 80:
            anomalies.append("Elevated Blood Pressure: Systolic 120–129 and Diastolic < 80")

    return anomalies

# ----------------- File Upload -----------------

if method == "📄 Upload PDF/Image":
    uploaded_file = st.file_uploader("Upload Health Report", type=["pdf", "png", "jpg", "jpeg"])

    if uploaded_file and selected_user:
        st.info("⏳ Extracting text from report...")
        raw_text = extract_text_from_pdf(uploaded_file) if uploaded_file.type == "application/pdf" else extract_text_from_image(uploaded_file)

        st.subheader("📋 Extracted Raw Text Preview")
        st.text(raw_text[:1000])

        extracted_data = extract_health_data(raw_text)
        st.subheader("🧪 Extracted Health Metrics")
        st.json(extracted_data)

        if extracted_data:
            if st.button("✅ Update Profile with Extracted Data"):
                profile = get_user_profile(selected_user)
                profile.update(extracted_data)
                save_user_profile(profile)

                upload_ext = os.path.splitext(uploaded_file.name)[1]
                report_path = f"users/{selected_user}_report{upload_ext}"
                with open(report_path, "wb") as f:
                    f.write(uploaded_file.getvalue())

                st.success("✅ Profile updated and report saved.")

            if st.button("🚨 Run Anomaly Detection"):
                flagged = detect_anomalies(extracted_data)
                if flagged:
                    profile = get_user_profile(selected_user)
                    profile["report_anomalies"] = flagged
                    save_user_profile(profile)
                    st.error("⚠️ Anomalies detected in report:")
                    for issue in flagged:
                        st.markdown(f"- {issue}")
                else:
                    st.success("✅ No anomalies detected.")
        else:
            st.warning("⚠️ No health metrics found in report.")

# ----------------- Manual Entry -----------------

if method == "✍️ Manual Entry":
    st.markdown("Fill in the values you have. Fill others as 0.")

    fields = {
        "hemoglobin": "Hemoglobin (g/dL)",
        "tlc": "Total Leukocyte Count (cells/cumm)",
        "rbc_count": "RBC Count (million/uL)",
        "pcv": "Packed Cell Volume (%)",
        "mcv": "MCV (fL)",
        "mch": "MCH (pg)",
        "mchc": "MCHC (g/dL)",
        "platelet_count": "Platelet Count (lakh/cumm)",
        "neutrophils": "Neutrophils (%)",
        "lymphocytes": "Lymphocytes (%)",
        "eosinophils": "Eosinophils (%)",
        "monocytes": "Monocytes (%)",
        "basophils": "Basophils (%)",
        "glucose": "Glucose (mg/dL)",
        "cholesterol": "Cholesterol (mg/dL)",
        "triglycerides": "Triglycerides (mg/dL)",
        "wbc_count": "WBC Count (cells/uL)",
        "blood_pressure_systolic": "Blood Pressure - Systolic (mmHg)",
        "blood_pressure_diastolic": "Blood Pressure - Diastolic (mmHg)"
    }

    manual_data = {}
    for key, label in fields.items():
        val = st.text_input(label)
        if val.strip():
            try:
                manual_data[key] = float(val)
            except:
                st.warning(f"Invalid number for {label}")

    if manual_data:
        if st.button("✅ Save Entered Data"):
            profile = get_user_profile(selected_user)
            profile.update(manual_data)
            save_user_profile(profile)
            st.success("✅ Profile updated with manually entered values.")

        if st.button("🚨 Run Anomaly Detection"):
            flagged = detect_anomalies(manual_data)
            if flagged:
                profile = get_user_profile(selected_user)
                profile["report_anomalies"] = flagged
                save_user_profile(profile)
                st.error("⚠️ Anomalies detected in report:")
                for issue in flagged:
                    st.markdown(f"- {issue}")
            else:
                st.success("✅ No anomalies detected.")
    else:
        st.info("You haven’t entered any values yet.")
