# generate_diet_dataset.py

import pandas as pd
import random
import json

# Define possible meals for each time slot
meal_options = {
    "breakfast": [
        ["Oatmeal", "Banana", "Boiled Egg"],
        ["Smoothie", "Toast", "Greek Yogurt"],
        ["Paratha", "Curd", "Apple"],
        ["Poha", "Boiled Egg", "Orange"]
    ],
    "lunch": [
        ["Grilled Chicken", "Brown Rice", "Salad"],
        ["Paneer Curry", "Chapati", "Vegetables"],
        ["Dal", "Rice", "Cabbage Sabzi"],
        ["Quinoa", "Chickpeas", "Spinach"]
    ],
    "dinner": [
        ["Vegetable Soup", "Grilled Fish", "Salad"],
        ["Chapati", "Mixed Veg Curry", "Lentils"],
        ["Khichdi", "Curd", "Salad"],
        ["Stir Fry Veggies", "Tofu", "Brown Rice"]
    ],
    "snacks": [
        ["Nuts", "Fruit Salad"],
        ["Protein Bar", "Green Tea"],
        ["Boiled Corn", "Buttermilk"],
        ["Roasted Chickpeas", "Coconut Water"]
    ]
}

goals = ["Lose Weight", "Maintain Weight", "Gain Weight"]
sample_count = 2000

def generate_macros(calories):
    protein = round((calories * 0.25) / 4, 1)
    fat = round((calories * 0.25) / 9, 1)
    carbs = round((calories * 0.50) / 4, 1)
    return protein, fat, carbs

data = []

for _ in range(sample_count):
    goal = random.choice(goals)
    
    # Generate recommended calories based on goal
    base_calories = random.randint(1500, 2500)
    if goal == "Lose Weight":
        rec_calories = base_calories - random.randint(200, 400)
    elif goal == "Gain Weight":
        rec_calories = base_calories + random.randint(200, 500)
    else:
        rec_calories = base_calories

    protein_g, fat_g, carbs_g = generate_macros(rec_calories)

    meals = {
        "breakfast": random.choice(meal_options["breakfast"]),
        "lunch": random.choice(meal_options["lunch"]),
        "dinner": random.choice(meal_options["dinner"]),
        "snacks": random.choice(meal_options["snacks"])
    }

    data.append({
        "goal": goal,
        "recommended_calories": rec_calories,
        "protein_g": protein_g,
        "fat_g": fat_g,
        "carbs_g": carbs_g,
        "meal_plan": json.dumps(meals)
    })

# Save to CSV
df = pd.DataFrame(data)
df.to_csv("synthetic_diet_dataset.csv", index=False)

print("✅ Synthetic diet dataset saved as 'synthetic_diet_dataset.csv'")
