import json
import os

USERS_DIR = "users"

# Ensure users/ directory exists
os.makedirs(USERS_DIR, exist_ok=True)

def get_user_filepath(name):
    return os.path.join(USERS_DIR, f"{name.lower()}.json")

def save_user_profile(profile):
    filepath = get_user_filepath(profile["name"])
    with open(filepath, "w") as f:
        json.dump(profile, f, indent=2)

def get_user_profile(name):
    filepath = get_user_filepath(name)
    if not os.path.exists(filepath):
        return None
    with open(filepath, "r") as f:
        return json.load(f)

def get_all_usernames():
    return [
        filename.replace(".json", "")
        for filename in os.listdir(USERS_DIR)
        if filename.endswith(".json")
    ]

def load_profiles():
    profiles = []
    for filename in os.listdir(USERS_DIR):
        if filename.endswith(".json"):
            with open(os.path.join(USERS_DIR, filename), "r") as f:
                profiles.append(json.load(f))
    return profiles
