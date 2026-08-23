import os
import random
import json
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from models import db, User, Order, Product, AuditLog, CartItem
from supabase import create_client, Client

app = Flask(__name__)

# Security Control-Cryptographically secure key for session signing
app.secret_key = os.urandom(24)

# DB config 
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///greencart.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

#Session Hardening Policies
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SECURE'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Strict'


db.init_app(app)

# Supabsae cloud bucket
SUPABASE_URL = "https://oxntxuyswgzhgpmijjyw.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Im94bnR4dXlzd2d6aGdwbWlqanl3Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODE0OTI4OTQsImV4cCI6MjA5NzA2ODg5NH0.hPh6kc0GFNtZpIokH8BHZjvFhxJn3VvT_lvSBfGZDiY"


SIEM_LOG_FILE = os.path.join(os.path.dirname(__file__), 'siem_local_buffer.log')
supabase_storage: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def ship_security_log_to_cloud(event_type, user_context):
    try:
        from datetime import datetime, timezone
        client_ip = request.headers.get('X-Forwarded-For', request.remote_addr)
        user_agent_string = request.headers.get('User-Agent', 'Unknown Endpoint OS')
        now = datetime.now(timezone.utc)
        timestamp = now.strftime("%Y-%m-%d %H:%M:%S UTC")
        
        log_entry = {
            "timestamp": timestamp,
            "event_type": event_type,
            "user_context": user_context,
            "ip_address": client_ip,
            "device_profile": user_agent_string
        }
        
        with open(SIEM_LOG_FILE, "a") as log_file:
            log_file.write(json.dumps(log_entry) + "\n")
        cloud_filename = f"web_telemetry_{now.strftime('%Y-%m-%d')}.log"
        
        with open(SIEM_LOG_FILE, "rb") as f:
            supabase_storage.storage.from_("enterprise-vault").upload(
                file=f,
                path=cloud_filename,
                file_options={"cache-control": "0", "upsert": "false"}  # only create/insert operations for the cloud
            )
        print("[SIEM SYNC] Telemetry safely appended locally and uploaded to cloud tier.")
            
    except Exception as siem_err:
        print(f"⚠️ [SIEM AMENDMENT DELAY] Cloud upload buffered locally. Reason: {siem_err}")

GST_REGISTRY_FILE = os.path.join(os.path.dirname(__file__), 'gst_numbers.txt')

def check_gst_registry(gst_number):
    if not os.path.exists(GST_REGISTRY_FILE):
        return False
    with open(GST_REGISTRY_FILE, 'r') as file:
        verified_gsts = file.read().splitlines()
    verified_gsts = [gst.strip() for gst in verified_gsts if gst.strip()]
    return gst_number in verified_gsts

def get_current_user():
    """Helper function to fetch the active user from the session."""
    user_id = session.get('user_id')
    if user_id:
        return User.query.get(user_id)
    return None
#Programmatically creating admin and operator
with app.app_context():
    db.create_all()
    
    if not User.query.filter_by(email='admin@greencart.com').first():
        admin = User(name="System Administrator", email="admin@greencart.com", role="Admin")
        admin.set_password("adm123")
        db.session.add(admin)
        
    if not User.query.filter_by(email='op@greencart.com').first():
        operative = User(name="Primary Operator", email="op@greencart.com", role="Operative")
        operative.set_password("ops123")
        db.session.add(operative)
        
    db.session.commit()
    print("🗄️ [DATABASE] SQLite local engine initialized & corporate profiles seeded.")

# Email simulation 
def send_otp_email(target_email, otp_code):
    print("\n" + "="*40)
    print(f"📡 [EMAIL GATEWAY] Sending OTP to: {target_email}")
    print(f"🔑 [SECURITY TOKENS] Active MFA Passcode: {otp_code}")
    print("="*40 + "\n")

###For all the app routes and full functionality, check out my 'secure-ecommerce-webapp-rbac' repo 🫰🏻😘

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)