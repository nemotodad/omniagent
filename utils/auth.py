"""Auth Manager -- JWT authentication"""
import hashlib
import hmac
import json
import logging
import time
import base64
from typing import Dict, Optional

logger = logging.getLogger(__name__)


class AuthManager:
    def __init__(self, secret_key: str = "omniagent-secret"):
        self.secret_key = secret_key
        self._users: Dict[str, Dict] = {
            "admin": {"password_hash": self._hash("admin123"), "role": "admin"},
            "user": {"password_hash": self._hash("user123"), "role": "user"},
        }
        self._tokens: Dict[str, Dict] = {}

    def _hash(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    def _create_token(self, username: str, role: str) -> str:
        payload = json.dumps({"sub": username, "role": role, "exp": time.time() + 86400})
        sig = hmac.new(self.secret_key.encode(), payload.encode(), hashlib.sha256).hexdigest()[:16]
        token = base64.urlsafe_b64encode(payload.encode()).decode() + "." + sig
        self._tokens[token] = {"username": username, "role": role, "created": time.time()}
        return token

    def authenticate(self, username: str, password: str) -> Optional[str]:
        user = self._users.get(username)
        if user and user["password_hash"] == self._hash(password):
            return self._create_token(username, user["role"])
        return None

    def verify_token(self, token: str) -> Optional[Dict]:
        return self._tokens.get(token)

    def get_stats(self) -> Dict:
        return {"users": len(self._users), "active_tokens": len(self._tokens)}
