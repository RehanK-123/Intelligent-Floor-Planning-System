# config/settings.py
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
BACKUPS_DIR = os.path.join(DATA_DIR, "backups")
OFFLINE_FILE = os.path.join(DATA_DIR, "offline_changes.json")
LOG_FILE = os.path.join(DATA_DIR, "logs.json")
DEMO_GRAPH = os.path.join(DATA_DIR, "demo_graph.json")

SECRET_KEY = os.environ.get("IFPMS_SECRET", "supersecretkey")
TOKEN_EXPIRY_SECONDS = 3600

# Ensure dirs exist
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(BACKUPS_DIR, exist_ok=True)
