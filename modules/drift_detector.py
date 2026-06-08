import csv
import os
import time
from modules.app_monitor import monitor_app
from modules.notifier import send_alert
from modules.goal_manager import get_goal

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_PATH = os.path.join(BASE_DIR, "dataset", "app_categories.csv")
LOG_FILE = os.path.join(BASE_DIR, "logs", "activity_log.txt")

last_alert_time = 0
is_muted = False

def set_mute_status(muted):
    global is_muted
    is_muted = muted

def get_mute_status():
    global is_muted
    return is_muted

def load_dataset():
    data = []
    try:
        with open(DATASET_PATH, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                data.append(row)
    except Exception as e:
        print("Dataset loading error:", e)
    return data

def extract_activity(window_title):
    title = window_title.lower()
    if ")" in title:
        title = title.split(")")[-1]
    if "-" in title:
        title = title.split("-")[0]
    return title.strip()

def classify_app(activity, window_title):
    dataset = load_dataset()
    for row in dataset:
        keyword = row["app_name"].lower()
        category = row["category"].lower()
        if keyword in activity or keyword in window_title.lower():
            return category
    return "unknown"

def log_activity(activity, category):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{time.ctime()} | {activity} | {category}\n")
    except Exception as e:
        print("Log error:", e)

def detect_drift():
    global last_alert_time
    window = monitor_app()
    activity = extract_activity(window)
    goal = get_goal().lower()
    category = classify_app(activity, window)

    log_activity(activity, category)
    print("Detected activity:", activity)

    # 1. Ignore focus dashboard views (Neutral)
    if "focus dashboard" in activity or "localhost" in activity or "127.0.0.1" in activity:
        return "dashboard"

    # 2. Goal match (Focused)
    if goal and (goal in activity or goal in window.lower()):
        return "focused"

    # 3. Whitelisted productive work (Unrelated / Not Goal Work)
    if category == "productive":
        return "unrelated"

    # 4. Everything else defaults to distracting (triggers alerts)
    now = time.time()
    if not is_muted and (now - last_alert_time >= 5):
        message = f"Intent Drift Detected!\n\nActivity: {activity}\nGoal: {goal}\n\nReturn to your goal."
        try:
            send_alert(message)
            last_alert_time = now
            print("SMS alert sent")
        except:
            print("SMS sending failed")
    elif is_muted:
        print("SMS alert skipped (Muted)")

    return "distracting"