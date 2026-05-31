import requests
import json

API_URL = "http://localhost:5000/api"

def test_login(email, password):
    print(f"Testing login for {email}...")
    try:
        response = requests.post(
            f"{API_URL}/login",
            headers={"Content-Type": "application/json"},
            json={"email": email, "password": password}
        )
        print(f"Status Code: {response.status_code}")
        print("Response Content:")
        try:
            print(json.dumps(response.json(), indent=2))
        except:
            print(response.text)
    except Exception as e:
        print(f"Request failed: {e}")

# Try with a known user (I'll try one from the list)
test_login("krishnarajd24aid@vetias.ac.in", "wrongpassword")
# Try with a non-existent user
test_login("nonexistent@example.com", "any")
