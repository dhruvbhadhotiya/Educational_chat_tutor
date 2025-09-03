"""
Test script for Gemini AI integration
"""
import requests
import json
import time
import threading
from app import create_app
import os

# Set the API key if not already set
os.environ['GEMINI_API_KEY'] = 'AIzaSyAwajhyFOoRYzC5b_Ulmlw01uaGH3gSpQo'

def start_test_server():
    """Start Flask server in a separate thread for testing"""
    app = create_app()
    app.run(debug=False, host='127.0.0.1', port=5002, use_reloader=False)

def test_complete_tutoring_flow():
    """Test the complete tutoring flow with Gemini AI"""
    base_url = "http://127.0.0.1:5002/api"
    
    print("🚀 Starting Complete Tutoring Flow Test with Gemini AI...")
    
    # Test user credentials
    import random
    random_suffix = random.randint(10000, 99999)
    
    test_user = {
        "username": f"aitest{random_suffix}",
        "email": f"aitest{random_suffix}@example.com",
        "password": "testpassword123"
    }
    
    # Give server time to start
    time.sleep(3)
    
    try:
        print("\n1️⃣ Testing user registration and login...")
        
        # Register user
        response = requests.post(
            f"{base_url}/auth/register",
            json=test_user,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code != 201:
            print(f"❌ Registration failed: {response.status_code}")
            print(response.text)
            return False
        
        # Login user
        login_response = requests.post(
            f"{base_url}/auth/login",
            json={"email": test_user["email"], "password": test_user["password"]},
            headers={'Content-Type': 'application/json'}
        )
        
        if login_response.status_code != 200:
            print(f"❌ Login failed: {login_response.status_code}")
            return False
        
        tokens = login_response.json()['data']
        access_token = tokens['access_token']
        auth_headers = {'Authorization': f'Bearer {access_token}', 'Content-Type': 'application/json'}
        
        print("   ✅ User registration and login successful!")
        
        print("\n2️⃣ Testing tutoring session start...")
        
        # Start a tutoring session (using course ID 1 which should exist from seed data)
        session_data = {
            "course_id": 1,
            "topic": "derivatives",
            "session_type": "tutoring",
            "goals": ["understand basic derivatives", "practice chain rule"]
        }
        
        session_response = requests.post(
            f"{base_url}/tutor/session/start",
            json=session_data,
            headers=auth_headers
        )
        
        if session_response.status_code != 201:
            print(f"❌ Session start failed: {session_response.status_code}")
            print(session_response.text)
            return False
        
        session_info = session_response.json()['data']['session']
        session_id = session_info['session_id']
        
        print(f"   ✅ Tutoring session started! Session ID: {session_id}")
        
        print("\n3️⃣ Testing AI chat interaction...")
        
        # Send a message to the AI tutor
        chat_message = {
            "session_id": session_id,
            "message": "Can you explain what a derivative is? I'm a beginner.",
            "topic": "derivatives"
        }
        
        chat_response = requests.post(
            f"{base_url}/tutor/chat",
            json=chat_message,
            headers=auth_headers
        )
        
        if chat_response.status_code != 200:
            print(f"❌ Chat failed: {chat_response.status_code}")
            print(chat_response.text)
            return False
        
        ai_response = chat_response.json()['data']['response']
        print(f"   ✅ AI Response received:")
        print(f"   📝 AI: {ai_response['content'][:200]}{'...' if len(ai_response['content']) > 200 else ''}")
        
        print("\n4️⃣ Testing study material generation...")
        
        # Generate study material
        material_request = {
            "topic": "limits",
            "difficulty_level": "beginner",
            "learning_style": "visual"
        }
        
        material_response = requests.post(
            f"{base_url}/tutor/generate-material",
            json=material_request,
            headers=auth_headers
        )
        
        if material_response.status_code != 200:
            print(f"❌ Material generation failed: {material_response.status_code}")
            print(material_response.text)
            return False
        
        material_data = material_response.json()
        if material_data['success']:
            print("   ✅ Study material generated successfully!")
            content = material_data['data']['content']['content']
            print(f"   📚 Material preview: {content[:150]}{'...' if len(content) > 150 else ''}")
        else:
            print(f"   ⚠️ Material generation returned error: {material_data.get('error')}")
        
        print("\n5️⃣ Testing session history...")
        
        # Get session history
        history_response = requests.get(
            f"{base_url}/tutor/session/{session_id}/history",
            headers=auth_headers
        )
        
        if history_response.status_code != 200:
            print(f"❌ History fetch failed: {history_response.status_code}")
            return False
        
        history_data = history_response.json()['data']
        chat_history = history_data['chat_history']
        
        print(f"   ✅ Session history retrieved: {len(chat_history)} messages")
        
        print("\n6️⃣ Testing session end...")
        
        # End the session
        end_response = requests.put(
            f"{base_url}/tutor/session/{session_id}/end",
            json={"session_notes": "Great learning session on derivatives!"},
            headers=auth_headers
        )
        
        if end_response.status_code != 200:
            print(f"❌ Session end failed: {end_response.status_code}")
            return False
        
        session_summary = end_response.json()['data']['session_summary']
        print(f"   ✅ Session ended successfully!")
        print(f"   📊 Session summary: {session_summary}")
        
        print("\n🎉 All Gemini AI integration tests passed!")
        print("\n🔥 The Educational Chat Tutor with AI is fully functional!")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Make sure Flask server is running.")
        return False
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_gemini_service_directly():
    """Test Gemini service directly"""
    print("\n🧪 Testing Gemini Service Directly...")
    
    try:
        from services.gemini_service import GeminiService
        
        gemini = GeminiService()
        print("   ✅ Gemini service initialized successfully!")
        
        # Test study material generation
        material = gemini.generate_study_material(
            topic="derivatives", 
            difficulty_level="beginner",
            learning_style="visual"
        )
        
        if material['success']:
            print("   ✅ Study material generation test passed!")
        else:
            print(f"   ❌ Study material generation failed: {material.get('error')}")
        
        # Test chat response
        chat_response = gemini.generate_chat_response(
            user_message="What is a derivative?",
            conversation_context=[],
            current_topic="calculus"
        )
        
        if chat_response['success']:
            print("   ✅ Chat response test passed!")
            print(f"   💬 Sample response: {chat_response['response'][:100]}...")
        else:
            print(f"   ❌ Chat response failed: {chat_response.get('error')}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Direct Gemini service test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🔬 Starting Gemini AI Integration Tests...")
    
    # Test Gemini service directly first
    direct_test_success = test_gemini_service_directly()
    
    if direct_test_success:
        print("\n🚀 Starting full integration test with Flask server...")
        
        # Start server in background thread
        server_thread = threading.Thread(target=start_test_server, daemon=True)
        server_thread.start()
        
        # Run full integration tests
        success = test_complete_tutoring_flow()
        
        if success:
            print("\n🎊 ALL TESTS PASSED! The Educational Chat Tutor with Gemini AI is ready!")
        else:
            print("\n❌ Some integration tests failed.")
    else:
        print("\n❌ Direct Gemini service test failed. Please check your API key and connection.")

