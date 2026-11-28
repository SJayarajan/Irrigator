import os
from tinydb import TinyDB, Query

DB_PATH = os.path.join(os.path.dirname(__file__), 'irrigator_db.json')
db = TinyDB(DB_PATH)
users = db.table('users')
watering_log = db.table('report')
profiles = db.table('profiles')


User = Query()

MAX_PROFILES = 1

# field name: default value (profile_no is the record key, set separately)
PROFILE_FIELDS = {
    "profile_name": "Profile",
    "water_qty_ml": 100,                  # 0-1000 ml
    "pump_cap_ml_hr": 1000,                # 1-1000 ml/hr
    "weather_based": False,
    "man_pump_on_time": 10,               # 0-99 s
    "low_tank_alarm": False,
    "email_alert": False,
    "monthly_report": False,
    "percentage_excess_when_hot": 20,     # 0-99 %
    "temperature_adjust": False,
    "wifi_username": "",
    "wifi_password": "",
    "email_id": "",
    "telegram_alert": False,
    "telegram_bot_token": "",
    "telegram_chat_id": "",
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 465,
    "sender_email": "",
    "sender_app_password": "",
}
SECRET_FIELDS = ("wifi_password", "sender_app_password", "telegram_bot_token")
def get_profile(n):
    return profiles.get(User.profile_no == n)

def save_profile(n, data):
    profiles.upsert({"profile_no": n, **data}, User.profile_no == n)

def all_profiles():
    return sorted(profiles.all(), key=lambda p: p["profile_no"])

def next_profile_no():
    return max((p["profile_no"] for p in profiles.all()), default=0) + 1

def delete_profile(n):
    profiles.remove(User.profile_no == n)

if not profiles.all():
    save_profile(1, PROFILE_FIELDS)       # first run: create profile 1