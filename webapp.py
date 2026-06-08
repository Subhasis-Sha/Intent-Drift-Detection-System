import csv
import os
from flask import Flask, render_template, request, jsonify, redirect, url_for
from modules.goal_manager import set_goal, get_goal
from modules.drift_detector import detect_drift, set_mute_status, get_mute_status

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "dataset", "app_categories.csv")

focused_time = 0
distracting_time = 0
session_duration = 0
session_active = False

def load_goals():
    goals = []
    icons = {
        "youtube": "🎥", "vscode": "💻", "pycharm": "🐍", "github": "🐙",
        "leetcode": "📘", "jupyter": "📊", "coursera": "🎓", "udemy": "📚",
        "kaggle": "📈", "stackoverflow": "🧠", "wikipedia": "📖",
        "excel": "📊", "word": "📝", "powerpoint": "📽"
    }
    try:
        with open(DATASET_PATH, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row["category"].strip().lower() == "productive":
                    name = row["app_name"].strip()
                    icon = icons.get(name.lower(), "⭐")
                    goals.append({"name": name, "icon": icon})
    except Exception as e:
        print("Error loading goal options:", e)
    return goals

@app.route("/")
def home():
    return render_template("index.html", goals=load_goals(), goal=get_goal())

@app.route("/set_goal", methods=["POST"])
def save_goal():
    global focused_time, distracting_time, session_duration, session_active
    goal = request.form["goal"]
    duration = int(request.form["duration"])
    
    set_goal(goal)
    focused_time = 0
    distracting_time = 0
    session_duration = duration
    session_active = True
    return redirect(url_for("show_dashboard"))

@app.route("/dashboard")
def show_dashboard():
    global session_active
    if not session_active:
        return redirect(url_for("home"))
    return render_template("dashboard.html", goal=get_goal())

@app.route("/monitor")
def monitor():
    global focused_time, distracting_time, session_duration, session_active

    if not session_active:
        return jsonify({
            "status": "Session Completed",
            "focused": focused_time,
            "distracting": distracting_time,
            "duration": session_duration,
            "goal": get_goal(),
            "muted": get_mute_status()
        })

    status_type = detect_drift()
    if status_type == "dashboard":
        status = "Viewing Dashboard"
    elif status_type == "focused":
        focused_time += 1
        status = "Focused"
    elif status_type == "distracting":
        distracting_time += 1
        status = "Distracting"
    else:
        status = "Unrelated Activity"

    if focused_time >= session_duration:
        session_active = False
        status = "Session Completed"

    return jsonify({
        "status": status,
        "focused": focused_time,
        "distracting": distracting_time,
        "duration": session_duration,
        "goal": get_goal(),
        "muted": get_mute_status()
    })

@app.route("/api/stop_session", methods=["POST"])
def stop_session():
    global session_active, focused_time, distracting_time
    session_active = False
    focused_time = 0
    distracting_time = 0
    return jsonify({"success": True})

@app.route("/api/history")
def get_history():
    log_file = os.path.join(BASE_DIR, "logs", "activity_log.txt")
    if not os.path.exists(log_file):
        return jsonify([])

    history = []
    try:
        with open(log_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
            for line in reversed(lines[-15:]):
                parts = line.strip().split(" | ")
                if len(parts) == 3:
                    history.append({
                        "timestamp": parts[0],
                        "activity": parts[1],
                        "category": parts[2]
                    })
    except Exception as e:
        print("Error reading timeline logs:", e)
    return jsonify(history)

@app.route("/api/categories", methods=["GET", "POST", "DELETE"])
def manage_categories():
    if request.method == "GET":
        categories = []
        try:
            with open(DATASET_PATH, "r", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    categories.append({
                        "app_name": row["app_name"].strip(),
                        "category": row["category"].strip()
                    })
        except Exception as e:
            print("Error loading categories list:", e)
        return jsonify(categories)

    elif request.method == "POST":
        data = request.json or request.form
        app_name = data.get("app_name", "").strip().lower()
        category = data.get("category", "").strip().lower()

        if not app_name or category not in ["productive", "distracting"]:
            return jsonify({"success": False, "message": "Invalid input"}), 400

        rows = []
        exists = False
        try:
            with open(DATASET_PATH, "r", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row["app_name"].strip().lower() == app_name:
                        row["category"] = category
                        exists = True
                    rows.append(row)

            if not exists:
                rows.append({"app_name": app_name, "category": category})

            with open(DATASET_PATH, "w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=["app_name", "category"])
                writer.writeheader()
                writer.writerows(rows)
            return jsonify({"success": True, "message": "Category saved"})
        except Exception as e:
            print("Error saving category entry:", e)
            return jsonify({"success": False, "message": str(e)}), 500

    elif request.method == "DELETE":
        data = request.json
        app_name = data.get("app_name", "").strip().lower()

        if not app_name:
            return jsonify({"success": False, "message": "Invalid name"}), 400

        rows = []
        deleted = False
        try:
            with open(DATASET_PATH, "r", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row["app_name"].strip().lower() == app_name:
                        deleted = True
                        continue
                    rows.append(row)

            if deleted:
                with open(DATASET_PATH, "w", encoding="utf-8", newline="") as file:
                    writer = csv.DictWriter(file, fieldnames=["app_name", "category"])
                    writer.writeheader()
                    writer.writerows(rows)
                return jsonify({"success": True, "message": "Category deleted"})
            return jsonify({"success": False, "message": "Not found"}), 404
        except Exception as e:
            print("Error deleting category entry:", e)
            return jsonify({"success": False, "message": str(e)}), 500

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/analytics")
def analytics():
    log_file = os.path.join(BASE_DIR, "logs", "activity_log.txt")
    logs = []
    if os.path.exists(log_file):
        try:
            with open(log_file, "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.strip().split(" | ")
                    if len(parts) == 3:
                        logs.append({
                            "timestamp": parts[0],
                            "activity": parts[1],
                            "category": parts[2]
                        })
        except Exception as e:
            print("Error parsing analytics file:", e)
    logs.reverse()
    return render_template("analytics.html", logs=logs)

@app.route("/api/clear_logs", methods=["POST"])
def clear_logs():
    log_file = os.path.join(BASE_DIR, "logs", "activity_log.txt")
    try:
        if os.path.exists(log_file):
            with open(log_file, "w", encoding="utf-8") as f:
                f.write("")
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/api/toggle_mute", methods=["POST"])
def toggle_mute():
    data = request.json or {}
    set_mute_status(data.get("mute", False))
    return jsonify({"success": True, "muted": get_mute_status()})

@app.route("/api/get_mute", methods=["GET"])
def get_mute():
    return jsonify({"muted": get_mute_status()})

if __name__ == "__main__":
    app.run(debug=True)