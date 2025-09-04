# supabase_client.py
import os
from dotenv import load_dotenv

# Load file .env từ thư mục hiện tại
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '.env'))

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_SERVICE_KEY")

# Try to initialize Supabase client
try:
    from supabase import create_client, Client
    supabase: Client = create_client(url, key)
    SUPABASE_AVAILABLE = True
except Exception as e:
    print(f"Warning: Supabase client not available: {e}")
    supabase = None
    SUPABASE_AVAILABLE = False

# Database connection details for direct connections
DB_HOST = os.environ.get("SUPABASE_DB_HOST")
DB_USER = os.environ.get("SUPABASE_DB_USER")
DB_PASSWORD = os.environ.get("SUPABASE_DB_PASSWORD")
DB_NAME = os.environ.get("SUPABASE_DB_NAME", "postgres")
DB_PORT = os.environ.get("SUPABASE_DB_PORT", "5432")