import requests
import time
import os

BASE_URL = "http://localhost:8000/api/v1"

def test_flow():
    print("Starting integration test...")
    
    # 1. Signup
    email = f"test_{int(time.time())}@example.com"
    password = "password123"
    full_name = "Test User"
    
    print(f"Signing up user {email}...")
    r = requests.post(f"{BASE_URL}/auth/signup", json={
        "email": email,
        "password": password,
        "full_name": full_name
    })
    if r.status_code != 200:
        print(f"Signup failed: {r.status_code} {r.text}")
        return
    print("Signup successful.")
    
    # 2. Login
    print("Logging in...")
    r = requests.post(f"{BASE_URL}/auth/login", data={
        "username": email,
        "password": password
    })
    if r.status_code != 200:
        print(f"Login failed: {r.status_code} {r.text}")
        return
    token = r.json()["access_token"]
    print("Login successful, got token.")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 3. Get /me
    print("Getting user profile...")
    r = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    if r.status_code != 200:
        print(f"Get profile failed: {r.status_code} {r.text}")
        return
    print("Profile fetched:", r.json()["full_name"])
    
    # 4. Create a Goal
    print("Creating a goal...")
    r = requests.post(f"{BASE_URL}/goals/", headers=headers, json={
        "name": "Emergency Fund",
        "target_amount": 10000.0
    })
    if r.status_code != 200:
        print(f"Goal creation failed: {r.status_code} {r.text}")
        return
    print("Goal created:", r.json()["id"])
    
    # 5. AI Chat
    print("Sending chat message...")
    r = requests.post(f"{BASE_URL}/ai/chat", headers=headers, json={
        "message": "I need to plan my budget."
    })
    if r.status_code != 200:
        print(f"Chat failed: {r.status_code} {r.text}")
        return
    print("Chat successful, response keys:", r.json().keys())
    print("ALL TESTS PASSED!")

if __name__ == "__main__":
    test_flow()
