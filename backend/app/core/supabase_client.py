import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://gsswrpvquisxrikehskj.supabase.co")
SUPABASE_KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Imdzc3dycHZxdWlzeHJpa2Voc2tqIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc4MTAxMTExMCwiZXhwIjoyMDk2NTg3MTEwfQ.LobOfyhsiryMLLzXiRTexl-DdaXBb2bZyLGSvqpNbYs")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
