# Test script for session initialization
import requests
import json

BASE_URL = "http://localhost:8001/api/v1"

def test_session_initialization():
    """Test the session initialization flow"""

    # Test data
    user_id = 8
    chatflow_id = 1
    conversation_id = f"test_conv_{user_id}_{chatflow_id}"

    print("Testing session initialization...")

    # 1. Initialize session (first time)
    print("\n1. Initializing session for first time...")
    response = requests.post(
        f"{BASE_URL}/user-chat-sessions/initialize-session",
        json={
            "user_id": user_id,
            "chatflow_id": chatflow_id,
            "conversation_id": conversation_id
        }
    )

    if response.status_code == 200:
        result = response.json()
        print("✅ Session initialized successfully!")
        print(f"   Created: {result['created']}")
        print(f"   Session ID: {result['session']['id']}")
        print(f"   Conversation ID: {result['session']['conversation_id']}")
    else:
        print(f"❌ Failed to initialize session: {response.status_code}")
        print(response.text)
        return

    # 2. Initialize session again (should update, not create)
    print("\n2. Initializing session again (should update)...")
    response = requests.post(
        f"{BASE_URL}/user-chat-sessions/initialize-session",
        json={
            "user_id": user_id,
            "chatflow_id": chatflow_id,
            "conversation_id": f"updated_{conversation_id}"
        }
    )

    if response.status_code == 200:
        result = response.json()
        print("✅ Session updated successfully!")
        print(f"   Created: {result['created']}")
        print(f"   Session ID: {result['session']['id']}")
        print(f"   Conversation ID: {result['session']['conversation_id']}")
    else:
        print(f"❌ Failed to update session: {response.status_code}")
        print(response.text)

    # 3. Get user sessions
    print("\n3. Getting all user sessions...")
    response = requests.get(f"{BASE_URL}/user-chat-sessions/user/{user_id}")

    if response.status_code == 200:
        sessions = response.json()
        print(f"✅ Found {len(sessions)} sessions for user {user_id}")
        for session in sessions:
            print(f"   - Chatflow {session['chatflow_id']}: {session['conversation_id']}")
    else:
        print(f"❌ Failed to get sessions: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    test_session_initialization()
