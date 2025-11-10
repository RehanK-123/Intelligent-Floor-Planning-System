# floorplans/upload_manager.py
from flask import request, jsonify
import time
from database.db_clients import server_db
from monitoring.audit_logger import log_event

def upload_floor_plan(admin: str, plan_data: dict, admin_role: str = "admin"):
    """Server upload with version + timestamp tracking."""
    plan_id = plan_data.get("id")
    now = time.time()
    if not plan_id:
        raise ValueError("plan_data must include 'id' field")
    if plan_id not in server_db["floorplans"]:
        server_db["floorplans"][plan_id] = {
            "admin": admin,
            "plan_data": plan_data,
            "version": 1,
            "timestamp": now,
            "admin_role": admin_role
        }
        log_event("upload", f"New plan '{plan_id}' uploaded by {admin}", admin)
        return server_db["floorplans"][plan_id]
    else:
        entry = server_db["floorplans"][plan_id]
        entry.update({
            "admin": admin,
            "plan_data": plan_data,
            "version": entry["version"] + 1,
            "timestamp": now,
            "admin_role": admin_role
        })
        log_event("update", f"Plan '{plan_id}' updated by {admin}", admin)
        return entry

# Flask route wrapper
def upload_floor_plan_route():
    payload = request.json or {}
    auth_header = request.headers.get("Authorization", "")
    admin = payload.get("admin", "unknown")
    try:
        entry = upload_floor_plan(admin, payload.get("plan_data", {}), payload.get("admin_role", "admin"))
        return jsonify({"status": "ok", "entry": entry})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

def get_floor_plan_route(plan_id):
    entry = server_db["floorplans"].get(plan_id)
    if not entry:
        return jsonify({"error": "not found"}), 404
    return jsonify(entry)
