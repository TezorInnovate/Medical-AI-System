import pandas as pd # type: ignore
import numpy as np # type: ignore

# Activity level multipliers
activity_factors = {
    1: 1.2,    # Sedentary
    2: 1.375,  # Lightly active
    3: 1.55,   # Moderately active
    4: 1.725,  # Very active
    5: 1.9     # Extra active
}

def generate_calorie_data(num_samples=2000, seed=42):
    np.random.seed(seed)

    data = []

    for _ in range(num_samples):
        age = np.random.randint(18, 65)
        gender = np.random.choice([0, 1])  # 0: Female, 1: Male
        height = np.random.randint(150, 200)  # cm
        weight = np.random.randint(45, 120)   # kg
        activity_level = np.random.randint(1, 6)

        # Mifflin-St Jeor BMR formula
        if gender == 1:
            bmr = 10 * weight + 6.25 * height - 5 * age + 5
        else:
            bmr = 10 * weight + 6.25 * height - 5 * age - 161

        calorie_needs = round(bmr * activity_factors[activity_level], 2)

        data.append([age, gender, height, weight, activity_level, calorie_needs])

    df = pd.DataFrame(data, columns=["age", "gender", "height_cm", "weight_kg", "activity_level", "calorie_needs"])
    df.to_csv("calorie_dataset.csv", index=False)
    print("✅ Dataset saved to 'calorie_dataset.csv'.")

generate_calorie_data()
