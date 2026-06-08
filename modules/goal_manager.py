import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOAL_FILE = os.path.join(BASE_DIR, "logs", "user_goal.txt")

def set_goal(goal):
    try:
        with open(GOAL_FILE, "w") as f:
            f.write(goal)
        print("Goal saved successfully")
    except Exception as e:
        print("Error saving goal:", e)

def get_goal():
    if not os.path.exists(GOAL_FILE):
        return "No goal set"
    try:
        with open(GOAL_FILE, "r") as f:
            return f.read().strip()
    except Exception as e:
        print("Error reading goal:", e)
        return "Unknown goal"

def clear_goal():
    if os.path.exists(GOAL_FILE):
        try:
            os.remove(GOAL_FILE)
            print("Goal cleared")
        except Exception as e:
            print("Error clearing goal:", e)

if __name__ == "__main__":
    test_goal = input("Enter test goal: ")
    set_goal(test_goal)
    print("Goal read back:", get_goal())