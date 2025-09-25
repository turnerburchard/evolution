import datetime

LOG_FILE = "logs.txt"

def init_log():
    """Clears the log file at the beginning of a session."""
    with open(LOG_FILE, "w") as f:
        f.write(f"--- Log started at {datetime.datetime.now()} ---\n")

def log(message):
    """Appends a message to the log file."""
    with open(LOG_FILE, "a") as f:
        f.write(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {message}\n")