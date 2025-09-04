# Dify API Service
import requests
import os
from typing import List, Dict, Optional
from datetime import datetime

class DifyAPIService:
    def __init__(self):
        self.api_base_url = os.getenv('DIFY_API_BASE_URL', 'https://api.dify.ai/v1')
        self.api_key = os.getenv('DIFY_API_KEY', '')

    def get_conversation_messages(self, conversation_id: str, user: str, first_id: Optional[str] = None, limit: int = 20) -> Dict:
        """
        Get conversation messages from Dify API
        """
        url = f"{self.api_base_url}/messages"

        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }

        params = {
            'conversation_id': conversation_id,
            'user': user,
            'limit': limit
        }

        if first_id:
            params['first_id'] = first_id

        try:
            response = requests.get(url, headers=headers, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching Dify messages: {e}")
            return None

    def get_conversation_id_from_url(self, iframe_url: str) -> Optional[str]:
        """
        Extract conversation_id from Dify iframe URL
        """
        try:
            from urllib.parse import urlparse, parse_qs
            parsed_url = urlparse(iframe_url)
            query_params = parse_qs(parsed_url.query)

            # Check for conversationId parameter
            if 'conversationId' in query_params:
                return query_params['conversationId'][0]

            # Alternative parameter names
            for param in ['conversation_id', 'cid', 'c']:
                if param in query_params:
                    return query_params[param][0]

        except Exception as e:
            print(f"Error extracting conversation_id from URL: {e}")

        return None

    def sync_messages_to_database(self, conversation_id: str, user_id: int, chatflow_name: str):
        """
        Sync messages from Dify to our database
        """
        try:
            # Get user info for API call
            from .supabase_client import supabase
            user_result = supabase.table('users').select('username').eq('id', user_id).execute()

            if not user_result.data:
                print(f"User {user_id} not found")
                return False

            username = user_result.data[0]['username']

            # Fetch messages from Dify
            messages_data = self.get_conversation_messages(conversation_id, username)

            if not messages_data or 'data' not in messages_data:
                print("No messages data from Dify")
                return False

            # Sync each message to our database
            for message in messages_data['data']:
                # Check if message already exists
                existing = supabase.table('chat_history').select('id').eq('conversation_id', conversation_id).eq('created_at', message['created_at']).execute()

                if not existing.data:
                    # Create new chat history record
                    chat_data = {
                        'name_app': chatflow_name,
                        'conversation_id': conversation_id,
                        'user_id': user_id,
                        'user_message': message.get('query', ''),
                        'bot_response': message.get('answer', ''),
                        'created_at': datetime.fromtimestamp(message['created_at']).isoformat()
                    }

                    supabase.table('chat_history').insert(chat_data).execute()
                    print(f"Synced message: {message['id']}")

            return True

        except Exception as e:
            print(f"Error syncing messages to database: {e}")
            return False

# Global instance
dify_service = DifyAPIService()
