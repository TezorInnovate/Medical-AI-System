# utils/diet_advisory.py

def calculate_diet_plan(profile):
    calorie_target = profile.get("calorie_needs", 2000)
    goal = profile.get("goal", "maintain").lower()

    macro_ratios = {
        "gain": (0.3, 0.25, 0.45),
        "lose": (0.4, 0.25, 0.35),
        "maintain": (0.3, 0.3, 0.4),
    }

    protein_pct, fat_pct, carb_pct = macro_ratios.get(goal, (0.3, 0.3, 0.4))

    diet_plan = {
        "total_calories": calorie_target,
        "protein_g": round((calorie_target * protein_pct) / 4),
        "fat_g": round((calorie_target * fat_pct) / 9),
        "carbs_g": round((calorie_target * carb_pct) / 4),
        "meals": {
            "breakfast": ["Oats with milk", "Boiled eggs", "Fruit"],
            "lunch": ["Grilled chicken/fish", "Brown rice", "Salad"],
            "dinner": ["Vegetable soup", "Quinoa", "Tofu or paneer"]
        }
    }
    return diet_plan


def get_precautionary_foods(profile):
    precautions = []

    glucose = profile.get("glucose")
    cholesterol = profile.get("cholesterol")
    hemoglobin = profile.get("hemoglobin")

    if glucose and glucose > 110:
        precautions.append("Reduce sugar and high GI foods (e.g., white bread, soda)")

    if cholesterol and cholesterol > 200:
        precautions.append("Avoid fried/processed foods, increase fiber (e.g., oats, legumes)")

    if hemoglobin and hemoglobin < 12:
        precautions.append("Eat iron-rich foods (e.g., spinach, lentils, red meat)")

    return precautions


def recommend_doctor_visit(profile):
    if profile.get("glucose", 100) > 125:
        return "Consult a doctor for potential diabetes evaluation."
    if profile.get("hemoglobin", 13) < 11:
        return "Consider seeing a doctor for anemia evaluation."
    return "No immediate doctor visit necessary, but regular check-ups are recommended."


def generate_health_advisory(profile):
    return {
        "diet_plan": calculate_diet_plan(profile),
        "precautionary_foods": get_precautionary_foods(profile),
        "doctor_advice": recommend_doctor_visit(profile)
    }
