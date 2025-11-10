# # app.py
# from flask import Flask, request, jsonify
# from core.authentication import require_token, login_route, create_user
# from floorplans.upload_manager import upload_floor_plan_route, get_floor_plan_route
# from floorplans.offline_sync import save_offline_changes_route, sync_with_server_route
# from meeting_rooms.recommendation_engine import recommend_room_route
# from monitoring.audit_logger import get_logs_route

# app = Flask(__name__)

# # Authentication endpoints
# app.add_url_rule("/login", "login", login_route, methods=["POST"])
# app.add_url_rule("/create_user", "create_user", create_user, methods=["POST"])

# # Floorplan endpoints
# app.add_url_rule("/upload_floorplan", "upload_floorplan", upload_floor_plan_route, methods=["POST"])
# app.add_url_rule("/get_floorplan/<plan_id>", "get_floorplan", get_floor_plan_route, methods=["GET"])

# # Offline sync endpoints
# app.add_url_rule("/offline/save", "offline_save", save_offline_changes_route, methods=["POST"])
# app.add_url_rule("/offline/sync", "offline_sync", sync_with_server_route, methods=["POST"])

# # Meeting room recommendation
# app.add_url_rule("/recommend_room", "recommend_room", recommend_room_route, methods=["POST"])

# # Audit logs (admin)
# app.add_url_rule("/logs", "logs", get_logs_route, methods=["GET"])

# @app.route("/")
# def home():
#     return jsonify({"status": "IFPMS running"})

# if __name__ == "__main__":
#     app.run(debug=True, port=5000)


# app.py
from flask import Flask, request, jsonify, render_template, redirect, url_for, session, flash
from floorplans import upload_manager, offline_sync
from meeting_rooms import recommendation_engine
from flask import Flask, request, jsonify
from core.authentication import require_token, login_route, create_user
from floorplans.upload_manager import upload_floor_plan_route, get_floor_plan_route
from floorplans.offline_sync import save_offline_changes_route, sync_with_server_route
from meeting_rooms.recommendation_engine import recommend_room_route
from monitoring.audit_logger import get_logs_route
from database.db_clients import server_db
app = Flask(__name__)
app.secret_key = "supersecretkey"

# -------------------------------
# FRONTEND ROUTES
# -------------------------------

@app.route('/')
def home():
    if 'username' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('create_user_page'))

@app.route('/login', methods=['GET', 'POST'])
def login_page():
    if request.method == 'POST':
        username = request.form.get("username")
        password = request.form.get("password")

        if username is None or password is None:
            flash("Username and password are required.", "error")
            return render_template("login.html")
        
        if username not in server_db["users"] or not server_db["users"]:
            flash("Create User before login.", "error")
            return redirect(url_for('create_user_page'))
        # Call the existing login logic
        with app.test_request_context(json={"username": username, "password": password}):
            print(login_route())
            data = login_route()
            if isinstance(data, tuple):
                response, status_code = data
            else:
                response, status_code = data, 200

            data = response.get_json()

        if 'token' in data:
            session['username'] = username
            session['token'] = data['token']
            flash("Login successful!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials. Try again.", "error")
            return render_template("login.html")
    return render_template("login.html")

@app.route('/create_user', methods=['GET', 'POST'])
def create_user_page():
    # Only allow access if admin or no users exist yet
    if request.method == 'POST':
        username = request.form.get("username")
        password = request.form.get("password")
        role = request.form.get("role")

        if not username or not password or not role:
            flash("All fields are required.", "error")
            return render_template("create_user.html")

        # Call backend logic
        try:
            print(request.json)
            result = create_user()
            app.logger.info(result.json)
            if "status" in result:
                flash(result["status"], "success")
            else:
                flash("User created successfully.", "success")
            return redirect(url_for('login_page'))
        except Exception as e:
            flash(f"Error creating user: {str(e)}", "error")
            return render_template("create_user.html")

    return render_template("create_user.html")

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login_page'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login_page'))
    return render_template('dashboard.html', user=session['username'])

@app.route('/upload', methods=['GET', 'POST'])
def upload_page():
    if 'username' not in session:
        return redirect(url_for('login_page'))
    
    if request.method == 'POST':
        plan_id = request.form.get('plan_id')
        layout = request.form.get('layout')
        admin = session['username']

        upload_floor_plan_route(admin, {"id": plan_id, "layout": layout})
        flash(f"Floor plan '{plan_id}' uploaded successfully!", 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('upload.html')

@app.route('/logs')
def logs_page():
    logs = get_logs_route()
    return render_template('logs.html', logs=logs)

# -------------------------------
# BACKEND API ROUTES
# -------------------------------

@app.route("/api/login", methods=["POST"])
def login_api():
    data = request.get_json()
    return jsonify(login_route())

# @app.route("/api/create_user", methods=["GET", "POST"])
# def create_user_api():
#     data = request.get_json()
#     return jsonify(create_user())

@app.route("/api/upload_floorplan", methods=["POST"])
def upload_floorplan_api():
    data = request.get_json()
    upload_floor_plan_route(data["admin"], data["plan_data"])
    return jsonify({"status": "uploaded"})

@app.route("/api/get_floorplan/<plan_id>", methods=["GET"])
def get_floorplan_api(plan_id):
    return jsonify(get_floor_plan_route(plan_id))

@app.route("/api/offline/save", methods=["POST"])
def offline_save_api():
    data = request.get_json()
    return jsonify(offline_sync(data))

@app.route("/api/offline/sync", methods=["POST"])
def offline_sync_api():
    data = request.get_json()
    return jsonify(sync_with_server_route(force=data.get("force", False)))

@app.route("/api/recommend_room", methods=["POST"])
def recommend_room_api():
    data = request.get_json()
    return jsonify(recommend_room_route(data["rooms"], data["participants"], data.get("last_preferred")))

@app.route("/api/logs", methods=["GET"])
def logs_api():
    return jsonify(get_logs_route())

# -------------------------------
# RUN APP
# -------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5000)
