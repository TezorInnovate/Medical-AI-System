# test_diet_advisory.py

from utils.diet_advisory import generate_health_advisory

# Dummy profile for testing
profile = {
    "name": "Test User",
    "calorie_needs": 2200,
    "goal": "lose",
    "glucose": 130,
    "cholesterol": 210,
    "hemoglobin": 10.5
}

advisory = generate_health_advisory(profile)

# Pretty print the results
import json
print(json.dumps(advisory, indent=2))
