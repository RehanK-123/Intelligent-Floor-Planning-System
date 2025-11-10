# floorplans/force_push.py
from database.db_clients import server_db
from database.backup_manager import backup_plan
from monitoring.audit_logger import log_event

def can_force_push(admin_role: str) -> bool:
    return admin_role == "super_admin"

def force_push_plan(plan_id: str, local_plan_obj: dict, admin: str, admin_role: str):
    """Perform a force push with backup and audit log. Requires super_admin role."""
    if not can_force_push(admin_role):
        log_event("force_denied", f"Force push denied for {admin} on {plan_id}", admin)
        raise PermissionError("only super_admin can force push")
    # backup existing
    if plan_id in server_db["floorplans"]:
        backup_plan(plan_id, server_db["floorplans"][plan_id])
    server_db["floorplans"][plan_id] = {
        "admin": admin,
        "plan_data": local_plan_obj,
        "version": server_db.get("floorplans", {}).get(plan_id, {}).get("version", 0) + 1,
        "timestamp": __import__("time").time(),
        "admin_role": admin_role
    }
    log_event("force_push", f"Force pushed '{plan_id}' by {admin}", admin)
    return server_db["floorplans"][plan_id]
