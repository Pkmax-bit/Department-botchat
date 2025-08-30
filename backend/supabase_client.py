# supabase_client.py
import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv() # Tải các biến từ file .env

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_SERVICE_KEY")

# Khởi tạo client với service_role key
supabase: Client = create_client(url, key)