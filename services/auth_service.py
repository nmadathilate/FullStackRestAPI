import bcrypt
from datetime import datetime, timedelta, timezone
import jwt
from os import getenv
from services.user_service import UserService   

class AuthService:
    def __init__(self, user_service: UserService):
        self.user_service = user_service

    def authenticate_user(self, username: str, password: str):
        user = self.user_service.get_user_by_username(username)
        if user is None or user.get('password') is None or not bcrypt.checkpw(
                password.encode('utf-8'), user['password']):
            return None
        return user
    
    def create_access_token(self, data: dict):
        to_encode = data.copy()
        minutes = int(getenv("JWT_EXPIRE_MINUTES", 60))
        expire = datetime.now(timezone.utc) + timedelta(minutes=minutes)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, getenv("JWT_SECRET_KEY"), algorithm=getenv("JWT_ALGORITHM"))
        return encoded_jwt
    
    def decode_token(self,token: str):
        try:
            payload = jwt.decode(token, getenv("JWT_SECRET_KEY"), algorithms=[getenv("JWT_ALGORITHM")])
            return payload
        except jwt.InvalidTokenError:
            return None 