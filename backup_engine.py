import os
import sqlite3
from datetime import datetime
from supabase import create_client, Client


SUPABASE_URL = "https://oxntxuyswgzhgpmijjyw.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im94bnR4dXlzd2d6aGdwbWlqanl3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODE0OTI4OTQsImV4cCI6MjA5NzA2ODg5NH0.hPh6kc0GFNtZpIokH8BHZjvFhxJn3VvT_lvSBfGZDiY"

DB_FILE = "/opt/greencart_app/instance/greencart.db"
SNAPSHOT_FILE = "/opt/greencart_app/instance/greencart_snapshot.db"
BUCKET_NAME = "enterprise-vault"


supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def execute_cloud_db_sync():
    
    if not os.path.exists(DB_FILE):
        print(f"❌ [BACKUP FAULT] Source database file '{DB_FILE}' not identified.")
        return

    print(f"🔄 [BACKUP ACTIVE] Initializing online backup replication sequence...")
    
    try:
        src_conn = sqlite3.connect(DB_FILE)
        dest_conn = sqlite3.connect(SNAPSHOT_FILE)
        
        with dest_conn:
            src_conn.backup(dest_conn)
            
        dest_conn.close()
        src_conn.close()
        print("💾 [SNAPSHOT SUCCESS] Consistent database snapshot written locally.")
        
        current_time = datetime.now(timezone.utc) if hasattr(datetime, 'UTC') else datetime.utcnow()
        timestamp_str = current_time.strftime("%Y%m%d_%H%M%S")
        cloud_destination_path = f"db_backups/greencart_backup_{timestamp_str}.db"
        
        print("☁️ [UPLOADING] Encrypted transit connection streaming to cloud tier...")
        with open(SNAPSHOT_FILE, "rb") as db_binary:
            response = supabase.storage.from_(BUCKET_NAME).upload(
                path=cloud_destination_path,
                file=db_binary,
                file_options={"content-type": "application/x-sqlite3", "upsert": "false"}
            )
            
        print(f"🚀 [CLOUD SYNC COMPLETE] State snapshot written successfully. Target Path: {cloud_destination_path}")
            
    except Exception as e:
        print(f"❌ [CRITICAL EXCEPTION] Cloud replication pipeline failure: {str(e)}")
        
    finally:
        if os.path.exists(SNAPSHOT_FILE):
            os.remove(SNAPSHOT_FILE)
            print("🧹 [CLEANUP] Transient snapshot securely purged from disk layer.")

if __name__ == "__main__":
    execute_cloud_db_sync()