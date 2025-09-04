#!/usr/bin/env python3
# test_conversation_sync.py
"""
Test script cho các chức năng đồng bộ conversation ID với Dify
"""

import os
import sys
import requests
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add backend directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_dify_api_connection():
    """Test kết nối với Dify API"""
    print("=== Testing Dify API Connection ===")

    try:
        from backend.dify_api_service import dify_service

        # Test get conversations (có thể fail nếu chưa có user)
        print("Testing get_user_conversations...")
        result = dify_service.get_user_conversations("test_user")

        if result:
            print(f"✅ Dify API connected successfully. Response: {result}")
        else:
            print("⚠️  Dify API returned None (may be normal if no conversations exist)")

    except Exception as e:
        print(f"❌ Error connecting to Dify API: {e}")

def test_database_connection():
    """Test kết nối database"""
    print("\n=== Testing Database Connection ===")

    try:
        # Test direct database connection
        from backend.routers.user_chat_sessions_direct import get_db_connection
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        conn.close()

        if result:
            print("✅ Direct database connection successful")
        else:
            print("⚠️  Direct database connection returned no result")

    except Exception as e:
        print(f"❌ Error connecting to direct database: {e}")

        # Try Supabase client
        try:
            from backend.supabase_client import supabase
            result = supabase.table('users').select('id').limit(1).execute()

            if result.data:
                print("✅ Supabase client connection successful")
            else:
                print("⚠️  Supabase client connected but no data")

        except Exception as e2:
            print(f"❌ Error connecting to Supabase: {e2}")

def test_session_sync():
    """Test đồng bộ session"""
    print("\n=== Testing Session Sync ===")

    try:
        from backend.routers.user_chat_sessions_direct import get_user_sessions_direct

        # Giả sử có user_id = 1
        user_id = 1
        sessions = get_user_sessions_direct(user_id)

        print(f"✅ Found {len(sessions)} sessions for user {user_id}")

        for session in sessions:
            print(f"  - Chatflow {session['chatflow_id']}: Conversation ID = {session.get('conversation_id', 'None')}")

    except Exception as e:
        print(f"❌ Error getting user sessions: {e}")

def test_conversation_sync_endpoint():
    """Test endpoint đồng bộ conversation"""
    print("\n=== Testing Conversation Sync Endpoint ===")

    try:
        # Giả sử server đang chạy trên localhost:8001
        base_url = "http://localhost:8001/api/v1"

        # Test sync conversation
        user_id = 1
        chatflow_id = 1

        url = f"{base_url}/user-chat-sessions-direct/sync-conversation/{user_id}/{chatflow_id}"

        response = requests.post(url)

        if response.status_code == 200:
            data = response.json()
            print(f"✅ Sync successful: {data}")
        else:
            print(f"❌ Sync failed: {response.status_code} - {response.text}")

    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure backend is running on localhost:8001")
    except Exception as e:
        print(f"❌ Error testing sync endpoint: {e}")

def test_sync_all_conversations():
    """Test đồng bộ tất cả conversations"""
    print("\n=== Testing Sync All Conversations ===")

    try:
        base_url = "http://localhost:8001/api/v1"
        user_id = 1

        url = f"{base_url}/user-chat-sessions-direct/sync-all/{user_id}"

        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()
            print(f"✅ Sync all successful: {data}")
        else:
            print(f"❌ Sync all failed: {response.status_code} - {response.text}")

    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure backend is running on localhost:8001")
    except Exception as e:
        print(f"❌ Error testing sync all endpoint: {e}")

def main():
    """Chạy tất cả các test"""
    print("🚀 Starting Conversation Sync Tests")
    print(f"Time: {datetime.now()}")

    # Test cơ bản
    test_dify_api_connection()
    test_database_connection()

    # Test session management
    test_session_sync()

    # Test API endpoints (cần server đang chạy)
    test_conversation_sync_endpoint()
    test_sync_all_conversations()

    print("\n🎉 Tests completed!")

if __name__ == "__main__":
    main()
