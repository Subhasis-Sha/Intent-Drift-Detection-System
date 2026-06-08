import time
from modules.goal_manager import set_goal, get_goal
from modules.drift_detector import detect_drift

print("\n===== FocusDrift AI (CLI Monitor) =====\n")

# Prompt user for goal selection
goal = input("Enter your study/work goal: ")
set_goal(goal)

print("\n[Saved] Active Goal:", get_goal())
print("Monitoring active application status...\n")

focused_time = 0
distracting_time = 0

while True:
    try:
        status_type = detect_drift()

        if status_type == "dashboard":
            print("• [Neutral] Viewing Dashboard...")
        elif status_type == "focused":
            focused_time += 5
            print("✔ [Focused] Working on Goal")
        elif status_type == "distracting":
            distracting_time += 5
            print("⚠ [Distracted] Off-Task Drift Detected")
        else:
            print("• [Neutral] Unrelated Productive Application")

        print(f"Stats: Focused={focused_time}s | Distracted={distracting_time}s")
        time.sleep(5)

    except KeyboardInterrupt:
        print("\nSession stopped by user.")
        break