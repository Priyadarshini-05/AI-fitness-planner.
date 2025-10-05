import requests
import json


def test_progress_tracking():
    BASE_URL = "http://localhost:8000/api/v1"

    print("🧪 Testing Progress Tracking...")

    # Test data
    profile_data = {
        "age": 25,
        "gender": "male",
        "height": 175.0,
        "weight": 70.0,
        "fitness_goal": "weight_loss",
        "activity_level": "moderately_active",
        "dietary_preference": "omnivore",
        "health_conditions": [],
        "allergies": [],
        "available_equipment": ["bodyweight", "dumbbells"],
        "workout_days": 3,
        "workout_duration": 45
    }

    request_data = {
        "profile_data": profile_data,
        "current_weight": 68.5,
        "measurements": {
            "chest": 94.0,
            "waist": 78.0,
            "hips": 94.0
        },
        "user_id": "test_user_123",
        "notes": "Feeling great after 2 weeks of training!"
    }

    try:
        response = requests.post(
            f"{BASE_URL}/progress/track",
            json=request_data
        )

        if response.status_code == 200:
            result = response.json()
            print("✅ Progress tracking test successful!")
            print(f"Progress: {result['progress']}")
        else:
            print(f"❌ Progress tracking test failed: {response.status_code}")
            print(f"Error: {response.text}")

    except Exception as e:
        print(f"❌ Progress tracking test error: {e}")


if __name__ == "__main__":
    test_progress_tracking()