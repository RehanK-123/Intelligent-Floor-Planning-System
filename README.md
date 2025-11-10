# Intelligent Floor Plan Management System (Demo)

This repository demonstrates a prototype Intelligent Floor Plan Management System with:
- Admin authentication
- Floor plan upload + versioning
- Offline change storage + sync with conflict detection
- Force-push safeguards (confirmation, role, backups)
- Meeting room recommendation minimizing total distance (Dijkstra)
- Audit logging & simple metrics

## Run (dev)
1. pip install -r requirements.txt
2. python app.py
3. Use the endpoints:
   - POST /create_user {username,password}
   - POST /login {username,password} -> token
   - POST /upload_floorplan {admin,admin_role,plan_data}
   - POST /offline/save {admin,admin_role,plan_data}
   - POST /offline/sync {force: true}
   - POST /recommend_room {graph,rooms,participants,last_preferred}
   - GET /logs
