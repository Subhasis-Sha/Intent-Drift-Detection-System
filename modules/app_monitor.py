import win32gui
import psutil

def get_active_window():
    try:
        window = win32gui.GetForegroundWindow()
        title = win32gui.GetWindowText(window)
        return title if title != "" else "Unknown Window"
    except Exception as e:
        print("Error detecting active window:", e)
        return "Unknown Window"

def get_running_apps():
    apps = []
    try:
        for proc in psutil.process_iter(['name']):
            try:
                apps.append(proc.info['name'])
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass
    except Exception as e:
        print("Error retrieving running apps:", e)
    return apps

def monitor_app():
    active_window = get_active_window()
    print("Active Window:", active_window)
    return active_window

if __name__ == "__main__":
    import time
    print("Application Monitor Started...\n")
    while True:
        monitor_app()
        time.sleep(3)