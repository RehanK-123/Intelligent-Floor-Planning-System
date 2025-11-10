# database/db_client.py
"""A simple mock database layer. Replace with real DB client (pymongo/psycopg2) in production."""
import time
from typing import Dict

# In-memory server DB
server_db = {
    "floorplans": {},  # plan_id -> {admin, plan_data, version, timestamp, admin_role}
    "users": {}       # username -> {password_hash, role}
}
