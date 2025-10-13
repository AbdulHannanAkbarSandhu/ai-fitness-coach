# Copy the auth.py content we created earlier
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
import os
from datetime import datetime, timedelta
import time
from typing import Dict, Optional

security = HTTPBearer()

class AuthManager:
    def __init__(self):
        self.secret_key = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
        self.algorithm = "HS256"
        self.token_expire_hours = 72
        self.rate_limits = {}
    
    def create_access_token(self, user_id: str, additional_data: Dict = None) -> str:
        expire = datetime.utcnow() + timedelta(hours=self.token_expire_hours)
        payload = {
            "user_id": user_id,
            "exp": expire,
            "iat": datetime.utcnow(),
            "type": "access"
        }
        if additional_data:
            payload.update(additional_data)
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token
    
    def verify_token(self, token: str) -> Dict:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token has expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid token")
    
    def check_rate_limit(self, user_id: str, limit_per_minute: int = 60) -> bool:
        current_time = time.time()
        minute_window = int(current_time // 60)
        key = f"{user_id}:{minute_window}"
        
        if key not in self.rate_limits:
            self.rate_limits[key] = 0
        self.rate_limits[key] += 1
        
        self.cleanup_rate_limits(current_time)
        return self.rate_limits[key] <= limit_per_minute
    
    def cleanup_rate_limits(self, current_time: float):
        current_minute = int(current_time // 60)
        keys_to_remove = []
        for key in self.rate_limits:
            minute = int(key.split(':')[1])
            if current_minute - minute > 5:
                keys_to_remove.append(key)
        for key in keys_to_remove:
            del self.rate_limits[key]



# Initialize auth manager at module load time
_auth_manager = AuthManager()
print(f"AUTH MODULE LOADED: auth_manager secret starts with {_auth_manager.secret_key[:15]}")

def get_auth_manager():
    return _auth_manager


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    payload = get_auth_manager().verify_token(credentials.credentials)
    return payload["user_id"]

def verify_token_optional(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)) -> Optional[str]:
    if not credentials:
        return None
    try:
        payload = get_auth_manager().verify_token(credentials.credentials)
        return payload["user_id"]
    except (HTTPException, jwt.InvalidTokenError):
        return None

def check_rate_limit(user_id: str):
    if not get_auth_manager().check_rate_limit(user_id):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")

async def get_demo_token():
    token = get_auth_manager().create_access_token("demo_user")
    return {"access_token": token, "token_type": "bearer"}
