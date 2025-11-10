# core/authentication.py
from flask import request, jsonify
from core.utils import hash_password, generate_token, verify_token
from monitoring.audit_logger import log_event

# Simple in-memory user store for demo. Replace with DB in production.
_users = {
    # username: {password_hash, role}
    "admin": {"password_hash": hash_password("admin123"), "role": "super_admin"}
}

def login_route():
    payload = request.json or {}
    username = payload['username']
    password = payload['password']
    if not username or not password:
        return jsonify({"error": "username and password required"}), 400
    user = _users.get(username)
    if user and user["password_hash"] == hash_password(password):
        token = generate_token(username)
        log_event("auth", f"User {username} logged in", username)
        return jsonify({"token": token, "role": user["role"]})
    return jsonify({"error": "invalid credentials"}), 401

def create_user(username= None, password= None, role= "admin"):
    if request.is_json:
        payload = request.get_json()
    else:
        payload = request.form.to_dict()

    username = payload.get("username")
    password = payload.get("password")
    role = payload.get("role", "admin")
    if not username or not password:
        return jsonify({"error": "username & password required"}), 400
    if username in _users:
        return jsonify({"error": "user exists"}), 409
    _users[username] = {"password_hash": hash_password(password), "role": role}
    log_event("auth", f"User {username} created with role {role}", username)
    return jsonify({"status": "User Created"}), 201

def require_token(func):
    """Decorator for endpoints to require token auth."""
    from functools import wraps
    @wraps(func)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "missing bearer token"}), 401
        token = auth_header.split(" ", 1)[1]
        user = verify_token(token)
        if not user:
            return jsonify({"error": "invalid/expired token"}), 401
        # attach user to request context if needed
        return func(user, *args, **kwargs)
    return wrapper
