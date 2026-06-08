# Intent Drift Detection System

A smart productivity tracker that monitors your active window, classifies it as productive or distracting based on your selected focus goal, and dynamically triggers alert mechanisms (like Twilio SMS alerts) when your attention drifts away.

## 🚀 Features

- **Real-Time Active Window Tracking**: Tracks the active window title and process name on Windows machines.
- **Goal-Based Focus Sessions**: Set your learning or work goal (e.g., LeetCode, VS Code, Coursera) and define a target duration.
- **Glassmorphic Web Dashboard**: A gorgeous, modern dark-mode user interface featuring:
  - **Live Countdown Timer & Progress Bar**: Tracks how much focused time remains.
  - **Dynamic Analytics Chart**: Donut chart visualizing focused vs. distracting time in real time (via Chart.js).
  - **Live Log Streaming**: A real-time timeline displaying window activity history.
  - **Classification Settings Editor**: Add, search, and delete categorized keywords directly from the browser to customize app evaluation.
  - **SMS Alert Cooldown & Controls**: Includes a "Mute SMS Alerts" control to disable phone notifications temporarily during active tracking.
- **SMS Alerts**: Sends automatic notification alerts to your mobile phone via Twilio when intent drift is detected.
- **Command Line Interface (CLI)**: A lightweight console version (`main.py`) for headless or low-resource monitoring.

## 🛠️ Architecture

```mermaid
graph TD
    A[Flask Web Interface / CLI] -->|Sets Goal| B(Goal Manager)
    A -->|Tracks Progress| C(Drift Detector)
    C -->|Gets Active Window| D(App Monitor)
    C -->|Saves Log| E[(Activity Log)]
    C -->|Verifies Categories| F[(App Categories Dataset)]
    C -->|Triggers Drift Alert| G(Notifier)
    G -->|Sends SMS via API| H[Twilio Services]
```

## 📋 Prerequisites

- **Operating System**: Windows (required for window tracking via `pywin32`)
- **Python**: Version 3.8 or higher
- **Twilio Account**: For SMS notifications (optional but recommended)

## 🔧 Installation & Setup

1. **Clone the Repository**
   ```bash
   git clone https://github.com/yourusername/intent-drift-detection.git
   cd intent-drift-detection
   ```

2. **Set Up Python Virtual Environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Twilio Settings (Sensitive Data)**
   Create a `config.py` in the root directory and add your Twilio credentials:
   ```python
   # config.py - Keep this file private and never commit to Git!
   TWILIO_ACCOUNT_SID = "your_account_sid_here"
   TWILIO_AUTH_TOKEN = "your_auth_token_here"
   TWILIO_PHONE_NUMBER = "+1234567890"  # Your Twilio purchased number
   USER_PHONE_NUMBER = "+1234567890"    # Your mobile number to receive alerts
   ```

## 🎮 How to Run

### Web Application Dashboard (Recommended)

1. Start the Flask server:
   ```bash
   python webapp.py
   ```
2. Open your web browser and navigate to:
   ```
   http://127.0.0.1:5000
   ```
3. Choose your goal, duration, and click **Start Focus Session**. Monitor your stats, view live charts, and manage categories interactively.

### Command Line Interface

If you prefer to monitor from the console:
```bash
python main.py
```

## 📂 Project Structure

- `webapp.py`: Flask application definition and API routes.
- `main.py`: CLI-based execution entry point.
- `config.py`: Local credentials file (ignored by Git).
- `modules/`:
  - `app_monitor.py`: Accesses Windows APIs to fetch foreground active windows and processes.
  - `drift_detector.py`: Core logic comparing active window names to goal parameters and categories.
  - `goal_manager.py`: Manages reading/writing active focus goals to local disk.
  - `notifier.py`: Twilio client connector to dispatch SMS.
- `dataset/`:
  - `app_categories.csv`: Data storage for keyword-to-category associations.
- `templates/`: HTML templates for landing and dashboard views.
- `static/`: Frontend style sheets, images, and scripting files.
- `logs/`: Holds activity records and session history logs.

## 📄 License

This project is licensed under the MIT License.
