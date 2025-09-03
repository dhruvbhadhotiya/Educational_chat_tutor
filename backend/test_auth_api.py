"""
Simple test script for the authentication API
"""
import requests
import json
from app import create_app
from database import db
import threading
import time


def start_test_server():
    """Start Flask server in a separate thread for testing"""
    app = create_app()
    app.run(debug=False, host='127.0.0.1', port=5001, use_reloader=False)


def test_auth_endpoints():
    """Test authentication endpoints"""
    base_url = "http://127.0.0.1:5001/api"
    
    print("🧪 Starting Authentication API Tests...")
    
    # Generate random test data to avoid conflicts
    import random
    random_suffix = random.randint(1000, 9999)
    
    # Test data
    test_user = {
        "username": f"testuser{random_suffix}",
        "email": f"test{random_suffix}@example.com", 
        "password": "testpassword123"
    }
    
    # Give server time to start
    time.sleep(2)
    
    try:
        # Test 1: Health check
        print("\n1️⃣ Testing health endpoint...")
        response = requests.get(f"{base_url}/health")
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        assert response.status_code == 200
        print("   ✅ Health check passed!")
        
        # Test 2: User registration
        print("\n2️⃣ Testing user registration...")
        response = requests.post(
            f"{base_url}/auth/register",
            json=test_user,
            headers={'Content-Type': 'application/json'}
        )
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        assert response.status_code == 201
        print("   ✅ User registration passed!")
        
        # Test 3: User login
        print("\n3️⃣ Testing user login...")
        login_data = {
            "email": test_user["email"],
            "password": test_user["password"]
        }
        response = requests.post(
            f"{base_url}/auth/login",
            json=login_data,
            headers={'Content-Type': 'application/json'}
        )
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        assert response.status_code == 200
        
        # Extract tokens
        tokens = response.json()['data']
        access_token = tokens['access_token']
        refresh_token = tokens['refresh_token']
        print("   ✅ User login passed!")
        
        # Test 4: Token verification
        print("\n4️⃣ Testing token verification...")
        response = requests.get(
            f"{base_url}/auth/verify-token",
            headers={'Authorization': f'Bearer {access_token}'}
        )
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        assert response.status_code == 200
        print("   ✅ Token verification passed!")
        
        # Test 5: Token refresh
        print("\n5️⃣ Testing token refresh...")
        response = requests.post(
            f"{base_url}/auth/refresh-token",
            headers={'Authorization': f'Bearer {refresh_token}'}
        )
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        assert response.status_code == 200
        print("   ✅ Token refresh passed!")
        
        # Test 6: Logout
        print("\n6️⃣ Testing user logout...")
        response = requests.post(
            f"{base_url}/auth/logout",
            headers={'Authorization': f'Bearer {access_token}'}
        )
        print(f"   Status: {response.status_code}")
        print(f"   Response: {response.json()}")
        assert response.status_code == 200
        print("   ✅ User logout passed!")
        
        print("\n🎉 All authentication tests passed!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Make sure Flask server is running.")
        return False
    except AssertionError:
        print("❌ Test assertion failed!")
        return False
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        return False
    
    return True


if __name__ == "__main__":
    print("Starting Flask server in background...")
    
    # Start server in background thread
    server_thread = threading.Thread(target=start_test_server, daemon=True)
    server_thread.start()
    
    # Run tests
    success = test_auth_endpoints()
    
    if success:
        print("\n✅ Authentication API is working correctly!")
    else:
        print("\n❌ Authentication API tests failed!")
