# core/utils.py
import hashlib, hmac, base64, json, time, datetime
from config.settings import SECRET_KEY, TOKEN_EXPIRY_SECONDS
from typing import Optional

SECRET_KEY_BYTES = SECRET_KEY.encode()

def hash_password(password: str) -> str:
    """Return a SHA-256 hex digest of the given password (simple hash)."""
    return hashlib.sha256(password.encode()).hexdigest()

def generate_token(username: str, expiry_seconds: int = TOKEN_EXPIRY_SECONDS) -> str:
    """Minimal JWT-like token using HMAC-SHA256. Not a full JWT spec but adequate for demo."""
    header = base64.urlsafe_b64encode(json.dumps({"alg": "HS256", "typ": "JWT"}).encode()).rstrip(b"=")
    payload = {
        "user": username,
        "exp": int(time.time()) + expiry_seconds
    }
    payload_b64 = base64.urlsafe_b64encode(json.dumps(payload).encode()).rstrip(b"=")
    signing_input = header + b"." + payload_b64
    signature = hmac.new(SECRET_KEY_BYTES, signing_input, hashlib.sha256).digest()
    signature_b64 = base64.urlsafe_b64encode(signature).rstrip(b"=")
    return (header + b"." + payload_b64 + b"." + signature_b64).decode()

def verify_token(token: str) -> Optional[str]:
    """Verify token and return username if valid, else None."""
    try:
        header_b64, payload_b64, sig_b64 = token.split(".")
        signing_input = (header_b64 + "." + payload_b64).encode()
        expected_sig = base64.urlsafe_b64encode(hmac.new(SECRET_KEY_BYTES, signing_input, hashlib.sha256).digest()).rstrip(b"=")
        if expected_sig.decode() != sig_b64:
            return None
        payload_json = base64.urlsafe_b64decode(payload_b64 + "==").decode()
        payload = json.loads(payload_json)
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        return payload.get("user")
    except Exception:
        return None
