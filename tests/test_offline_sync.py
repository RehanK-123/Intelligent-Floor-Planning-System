# tests/test_offline_sync.py
from floorplans.offline_sync import save_offline_changes, sync_with_server
from database.db_clients import server_db
import os
from config.settings import OFFLINE_FILE

def test_sync_basic(tmp_path):
    # create a local offline file path override if needed
    # For simplicity we use default file. Ensure starting clean.
    if os.path.exists(OFFLINE_FILE):
        os.remove(OFFLINE_FILE)
    save_offline_changes({"admin":"alice","admin_role":"admin","plan_data":{"id":"T1","layout":"L1"}})
    summary = sync_with_server(force_push=False)
    assert any(s.get("plan_id")=="T1" for s in summary["processed"])
    assert "T1" in server_db["floorplans"]
