#!/usr/bin/env python3
"""
Test script for Educational Chat Tutor Authentication
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000/api"

def test_health():
    """Test if the backend is running"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health check: {response.status_code}")
        print(f"Response: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_registration():
    """Test user registration"""
    print("\n🔐 Testing Registration...")
    
    # Test data with unique timestamp
    timestamp = int(time.time())
    test_user = {
        "username": f"testuser{timestamp}",
        "email": f"test{timestamp}@example.com",
        "password": "testpassword123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=test_user)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 201:
            print("✅ Registration successful!")
            print(f"Response: {response.json()}")
            return test_user
        else:
            print(f"❌ Registration failed: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Registration error: {e}")
        return None

def test_login(user_data):
    """Test user login"""
    print("\n🔑 Testing Login...")
    
    login_data = {
        "email": user_data["email"],
        "password": user_data["password"]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Login successful!")
            result = response.json()
            print(f"Access Token: {result.get('access_token', 'N/A')[:20]}...")
            return result.get('access_token')
        else:
            print(f"❌ Login failed: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Login error: {e}")
        return None

def test_duplicate_registration(user_data):
    """Test duplicate registration (should fail)"""
    print("\n🔄 Testing Duplicate Registration...")
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 400:
            print("✅ Duplicate registration correctly rejected!")
            print(f"Error: {response.json()}")
        else:
            print(f"❌ Unexpected response: {response.text}")
            
    except Exception as e:
        print(f"❌ Duplicate registration error: {e}")

def test_wrong_password(user_data):
    """Test login with wrong password"""
    print("\n🚫 Testing Wrong Password...")
    
    wrong_login = {
        "email": user_data["email"],
        "password": "wrongpassword"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=wrong_login)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 401:
            print("✅ Wrong password correctly rejected!")
        else:
            print(f"❌ Unexpected response: {response.text}")
            
    except Exception as e:
        print(f"❌ Wrong password test error: {e}")

def main():
    """Run all authentication tests"""
    print("🧪 Educational Chat Tutor - Authentication Test Suite")
    print("=" * 60)
    
    # Test 1: Health check
    if not test_health():
        print("❌ Backend is not running. Please start the backend server first.")
        return
    
    # Test 2: Registration
    user_data = test_registration()
    if not user_data:
        print("❌ Registration failed. Cannot continue with other tests.")
        return
    
    # Test 3: Login
    token = test_login(user_data)
    if not token:
        print("❌ Login failed. Cannot continue with other tests.")
        return
    
    # Test 4: Duplicate registration
    test_duplicate_registration(user_data)
    
    # Test 5: Wrong password
    test_wrong_password(user_data)
    
    print("\n" + "=" * 60)
    print("✅ All tests completed!")
    print(f"📧 Test email: {user_data['email']}")
    print(f"🔑 Test password: {user_data['password']}")
    print("💡 You can use these credentials to test the frontend!")

if __name__ == "__main__":
    main()
