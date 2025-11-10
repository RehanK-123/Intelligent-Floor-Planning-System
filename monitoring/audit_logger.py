# monitoring/audit_logger.py
import json, os, time
from config.settings import LOG_FILE
from threading import Lock

_lock = Lock()

# keep in-memory list and persist to file for durability in demo
_logs = []

def _persist():
    with _lock:
        with open(LOG_FILE, "w") as f:
            json.dump(_logs, f, indent=2)

def log_event(event_type: str, message: str, admin: str):
    entry = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
        "type": event_type,
        "admin": admin,
        "message": message
    }
    with _lock:
        _logs.append(entry)
        # persist periodically or on each event (here we persist each time for demo)
        _persist()
    print(f"[AUDIT] {entry['timestamp']} - {event_type} - {admin} - {message}")

def get_logs():
    with _lock:
        return list(_logs)

# Flask route
def get_logs_route():
    return json.dumps(get_logs(), indent=2), 200, {"Content-Type": "application/json"}
