import requests
import string
import random
import time

BASE_URL = 'http://localhost:5000/api'

def rand_string(length=8):
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def run_tests():
    print("starting test...")
    # 1. Register a new user
    username = rand_string()
    email = f"{username}@example.com"
    password = "password123"
    
    print(f"Registering user: {email}")
    res = requests.post(f"{BASE_URL}/register", json={
        "username": username,
        "email": email,
        "password": password
    })
    if res.status_code != 201:
        print("Registration failed:", res.json())
        return

    # 2. Login
    print("Logging in...")
    res = requests.post(f"{BASE_URL}/login", json={
        "email": email,
        "password": password
    })
    if res.status_code != 200:
        print("Login failed:", res.json())
        return
        
    token = res.json().get('token')
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Check initial mood tracker count
    print("Fetching initial mood count...")
    res = requests.get(f"{BASE_URL}/mood", headers=headers)
    initial_mood_count = res.json()['statistics']['total_entries']
    print(f"Initial mood count: {initial_mood_count}")
    
    # 4. Send chat messages to test accuracy (context retention) and mood tracking duplication
    print("Sending message 1 to chat: 'My name is John Doe, I love eating apples.'")
    try:
        res = requests.post(f"{BASE_URL}/chat", headers=headers, json={"message": "My name is John Doe, I love eating apples."}, timeout=10)
        print("AI Reply 1:", res.text)
    except requests.exceptions.Timeout:
        print("AI Reply 1: TIMEOUT")

    print("Sending message 2 to chat: 'Do you remember my name and what I love eating?'")
    try:
        res = requests.post(f"{BASE_URL}/chat", headers=headers, json={"message": "Do you remember my name and what I love eating?"}, timeout=10)
        print("AI Reply 2:", res.text)
    except requests.exceptions.Timeout:
        print("AI Reply 2: TIMEOUT")
    
    # 5. Check mood tracker count after chatting
    print("Fetching mood count after chatting...")
    res = requests.get(f"{BASE_URL}/mood", headers=headers)
    post_chat_mood_count = res.json()['statistics']['total_entries']
    print(f"Mood count after chatting: {post_chat_mood_count} (Expected: {initial_mood_count})")
    
    if post_chat_mood_count != initial_mood_count:
        print("❌ FAILED: Chat added to mood tracker entries.")
    else:
        print("✅ SUCCESS: Chat did not add to mood tracker entries.")

    # 6. Create a Diary entry
    print("Creating diary entry...")
    res = requests.post(f"{BASE_URL}/diary", headers=headers, json={"mood": "happy", "entry": "Today was a good day!"})
    if res.status_code == 201:
        print("Diary entry created.")

    # 7. Check mood tracker count after diary
    print("Fetching mood count after diary...")
    res = requests.get(f"{BASE_URL}/mood", headers=headers)
    post_diary_mood_count = res.json()['statistics']['total_entries']
    print(f"Mood count after diary: {post_diary_mood_count} (Expected: {initial_mood_count + 1})")
    
    if post_diary_mood_count == initial_mood_count + 1:
        print("✅ SUCCESS: Diary correctly added exactly 1 mood entry.")
    else:
        print("❌ FAILED: Diary added incorrect number of mood entries.")

if __name__ == "__main__":
    try:
        run_tests()
    except requests.exceptions.ConnectionError:
        print("Could not connect to the backend server. Is app.py running?")
