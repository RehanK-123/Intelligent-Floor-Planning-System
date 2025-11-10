# floorplans/conflict_resolver.py
def resolve_conflict(local_change: dict, server_entry: dict) -> dict:
    """
    Resolve conflict between local change and server entry.
    Priority:
      1. If local admin_role is super_admin and server isn't -> take local.
      2. Else choose newest timestamp.
      3. Fallback to server.
    Returns the chosen plan data object (not the envelope).
    """
    local_role = local_change.get("admin_role", "admin")
    server_role = server_entry.get("admin_role", "admin")
    if local_role == "super_admin" and server_role != "super_admin":
        return local_change["plan_data"]
    if local_change.get("timestamp", 0) > server_entry.get("timestamp", 0):
        return local_change["plan_data"]
    return server_entry["plan_data"]
