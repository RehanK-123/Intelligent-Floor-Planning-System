# database/backup_manager.py
import json, os, time
from config.settings import BACKUPS_DIR
from monitoring.audit_logger import log_event

def backup_plan(plan_id: str, plan_obj: dict) -> str:
    ts = int(time.time())
    fname = os.path.join(BACKUPS_DIR, f"backup_{plan_id}_{ts}.json")
    with open(fname, "w") as f:
        json.dump(plan_obj, f, indent=2)
    log_event("backup", f"Created backup for plan {plan_id} -> {fname}", "system")
    return fname
