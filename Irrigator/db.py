import os
from tinydb import TinyDB, Query
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'irrigator_db.json')
db = TinyDB(DB_PATH)
users = db.table('users')
watering_log = db.table('report')
profiles = db.table('profiles')
history=db.table('history')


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
    save_profile(1, PROFILE_FIELDS)


def add_history(action):
    now = datetime.now()
    history.insert({"date": now.strftime("%d-%m-%Y"),
                    "time": now.strftime("%H:%M:%S"),
                    "action": action})
    if len(history) > 1000:
        history.remove(doc_ids=[history.all()[0].doc_id])

def clear_all_history():
    history.truncate()

def recent_history(n=50):
    return list(reversed(history.all()))[:n]

def history_page(page=1, per_page=50):
    rows = list(reversed(history.all()))                      # newest first
    pages = max(1, (len(rows) + per_page - 1) // per_page)    # number of pages
    page = min(max(page, 1), pages)                           # keep the page number in range
    start = (page - 1) * per_page
    return rows[start:start + per_page], page, pages