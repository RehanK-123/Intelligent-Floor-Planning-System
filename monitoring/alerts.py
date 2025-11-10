# monitoring/alerts.py
# Simple placeholder for alerts. In production, hook into email/Slack/pager duty.
from monitoring.audit_logger import log_event

def alert_on_force_push(plan_id: str, admin: str):
    msg = f"Force-push performed on plan {plan_id} by {admin}. Check backups."
    log_event("alert", msg, admin)
    # Integrations (send email / slack) go here.
