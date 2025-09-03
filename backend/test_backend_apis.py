#!/usr/bin/env python3
"""
Test script for the backend API endpoints
"""

import requests
import json
import random
import time

BASE_URL = "http://localhost:5000/api"

def test_health_endpoint():
    """Test the health check endpoint"""
    print("🏥 Testing Health Endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_courses_endpoint():
    """Test the courses endpoint"""
    print("\n📚 Testing Courses Endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/courses")
        print(f"   Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            courses = data.get('courses', [])
            print(f"   📋 Found {len(courses)} courses:")
            for course in courses[:3]:  # Show first 3
                print(f"      • {course['name']} ({course['subject']}) - {course['difficulty_level']}")
            return True
        else:
            print(f"   ❌ Failed: {response.text}")
            return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def test_user_registration_and_profile():
    """Test user registration and profile management"""
    print("\n👤 Testing User Registration and Profile...")
    
    # Generate unique user data
    suffix = random.randint(1000, 9999)
    test_user = {
        "username": f"testuser{suffix}",
        "email": f"test{suffix}@example.com", 
        "password": "testpassword123"
    }
    
    try:
        # Register user
        print("   📝 Registering new user...")
        register_response = requests.post(f"{BASE_URL}/auth/register", json=test_user)
        print(f"   Registration Status: {register_response.status_code}")
        
        if register_response.status_code != 201:
            print(f"   ❌ Registration failed: {register_response.text}")
            return False, None
        
        # Login user
        print("   🔐 Logging in user...")
        login_data = {"email": test_user["email"], "password": test_user["password"]}
        login_response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        print(f"   Login Status: {login_response.status_code}")
        
        if login_response.status_code != 200:
            print(f"   ❌ Login failed: {login_response.text}")
            return False, None
        
        token = login_response.json().get('access_token')
        headers = {"Authorization": f"Bearer {token}"}
        
        # Test profile endpoint
        print("   👤 Testing profile endpoint...")
        profile_response = requests.get(f"{BASE_URL}/profile", headers=headers)
        print(f"   Profile Status: {profile_response.status_code}")
        
        if profile_response.status_code == 200:
            profile = profile_response.json().get('profile', {})
            print(f"   📊 Profile: {profile.get('username')} ({profile.get('learning_style')})")
            print("   ✅ Profile management working!")
            return True, headers
        else:
            print(f"   ❌ Profile failed: {profile_response.text}")
            return False, headers
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False, None

def test_tutoring_session(headers):
    """Test tutoring session creation and chat"""
    if not headers:
        print("   ⚠️  Skipping tutoring test - no authentication headers")
        return False
        
    print("\n🎓 Testing Tutoring Session...")
    
    try:
        # Start a tutoring session
        print("   🚀 Starting tutoring session...")
        session_data = {"course_id": 1}
        session_response = requests.post(f"{BASE_URL}/tutor/session/start", json=session_data, headers=headers)
        print(f"   Session Start Status: {session_response.status_code}")
        
        if session_response.status_code != 200:
            print(f"   ❌ Session start failed: {session_response.text}")
            return False
        
        session_id = session_response.json().get('session_id')
        print(f"   📋 Session ID: {session_id}")
        
        # Test chat message
        print("   💬 Testing chat message...")
        chat_data = {
            "session_id": session_id,
            "message": "Can you explain what a derivative is?",
            "topic": "derivatives"
        }
        chat_response = requests.post(f"{BASE_URL}/tutor/chat", json=chat_data, headers=headers)
        print(f"   Chat Status: {chat_response.status_code}")
        
        if chat_response.status_code == 200:
            ai_response = chat_response.json().get('ai_response', {})
            if ai_response.get('success'):
                print(f"   🤖 AI Response Preview: {ai_response.get('response', '')[:100]}...")
                print("   ✅ Tutoring session working!")
                return True
            else:
                print(f"   ❌ AI response failed: {ai_response.get('error')}")
                return False
        else:
            print(f"   ❌ Chat failed: {chat_response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False

def main():
    """Run all backend API tests"""
    print("🧪 BACKEND API TESTING SUITE")
    print("=" * 50)
    
    results = []
    
    # Test individual endpoints
    results.append(("Health Check", test_health_endpoint()))
    results.append(("Courses API", test_courses_endpoint()))
    
    # Test user features
    profile_success, headers = test_user_registration_and_profile()
    results.append(("User & Profile", profile_success))
    
    # Test tutoring features
    results.append(("Tutoring Session", test_tutoring_session(headers)))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 50)
    
    passed = 0
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{test_name:20} {status}")
        if success:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 ALL TESTS PASSED - Backend is fully functional!")
    else:
        print("⚠️  Some tests failed - check the details above")
    
    return passed == len(results)

if __name__ == "__main__":
    main()
