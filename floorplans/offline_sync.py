# floorplans/offline_sync.py
import json, os, time
from flask import request, jsonify
from config.settings import OFFLINE_FILE
from database.db_clients import server_db
from floorplans.upload_manager import upload_floor_plan
from floorplans.conflict_resolver import resolve_conflict
from floorplans.force_push import force_push_plan
from monitoring.audit_logger import log_event

def save_offline_changes(change: dict):
    change.setdefault("timestamp", time.time())
    # Append to offline changes file (one JSON object per line)
    with open(OFFLINE_FILE, "a") as f:
        json.dump(change, f)
        f.write("\n")
    log_event("offline_save", f"Saved offline change for {change['plan_data'].get('id')}", change.get("admin", "unknown"))

def save_offline_changes_route():
    payload = request.json or {}
    save_offline_changes(payload)
    return jsonify({"status": "saved"})

def sync_with_server(force_push: bool = False, interactive_confirm: bool = False) -> dict:
    """
    Process offline changes, detect conflicts, apply merge logic or force push.
    interactive_confirm: if True, ask for text confirmation via stdin (for CLI usage).
    Returns a summary dict.
    """
    if not os.path.exists(OFFLINE_FILE):
        return {"status": "no_changes"}

    summary = {"processed": [], "skipped": [], "errors": []}
    with open(OFFLINE_FILE, "r") as f:
        for line in f:
            if not line.strip(): continue
            change = json.loads(line)
            plan_id = change["plan_data"].get("id")
            try:
                if plan_id in server_db["floorplans"]:
                    server_entry = server_db["floorplans"][plan_id]
                    # conflict detection
                    if change.get("timestamp", 0) < server_entry.get("timestamp", 0):
                        # conflict exists
                        log_event("conflict_detected", f"Conflict detected for {plan_id}", change.get("admin"))
                        if force_push:
                            # require super_admin
                            admin_role = change.get("admin_role", "admin")
                            if admin_role != "super_admin":
                                log_event("force_denied", f"Force push denied for {plan_id} by non-super-admin", change.get("admin"))
                                summary["skipped"].append({"plan_id": plan_id, "reason": "force_denied"})
                                continue
                            # optional interactive confirmation for destructive ops
                            if interactive_confirm:
                                confirm = input(f"⚠ Force push will overwrite server plan '{plan_id}'. Type YES to confirm: ")
                                if confirm.strip().upper() != "YES":
                                    log_event("force_cancelled", f"Force push cancelled for {plan_id}", change.get("admin"))
                                    summary["skipped"].append({"plan_id": plan_id, "reason": "cancelled_by_user"})
                                    continue
                            # perform backup + force push
                            force_push_plan(plan_id, change["plan_data"], change.get("admin", "unknown"), admin_role)
                            summary["processed"].append({"plan_id": plan_id, "action": "force_push"})
                        else:
                            # automatic intelligent merge
                            chosen = resolve_conflict(change, server_entry)
                            upload_floor_plan(change.get("admin", "unknown"), chosen, change.get("admin_role", "admin"))
                            summary["processed"].append({"plan_id": plan_id, "action": "merged"})
                    else:
                        upload_floor_plan(change.get("admin", "unknown"), change["plan_data"], change.get("admin_role", "admin"))
                        summary["processed"].append({"plan_id": plan_id, "action": "uploaded"})
                else:
                    upload_floor_plan(change.get("admin", "unknown"), change["plan_data"], change.get("admin_role", "admin"))
                    summary["processed"].append({"plan_id": plan_id, "action": "uploaded_new"})
            except Exception as e:
                log_event("sync_error", f"Error syncing {plan_id}: {e}", change.get("admin", "unknown"))
                summary["errors"].append({"plan_id": plan_id, "error": str(e)})
    # clear offline file after sync
    os.remove(OFFLINE_FILE)
    log_event("sync_complete", f"Offline sync completed with summary: {summary}", "system")
    return summary

# Flask route wrapper
def sync_with_server_route():
    payload = request.json or {}
    force = bool(payload.get("force", False))
    interactive = bool(payload.get("interactive", False))
    result = sync_with_server(force_push=force, interactive_confirm=interactive)
    return jsonify(result)
