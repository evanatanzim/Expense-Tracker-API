from datetime import datetime, timedelta, timezone
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import get_db
from models import User

password_hasher = PasswordHasher()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='auth/login')


def hash_password(password):
    return password_hasher.hash(password)


def verify_password(password, hashed_password):
    try:
        return password_hasher.verify(hashed_password, password)
    except (VerificationError, InvalidHashError):
        return False


def create_access_token(user_id, secret_key):
    expires = datetime.now(timezone.utc) + timedelta(minutes=30)
    return jwt.encode({'sub': str(user_id), 'exp': expires}, secret_key, algorithm='HS256')


def get_current_user(request: Request, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    error = HTTPException(401, 'Invalid or expired access token', headers={'WWW-Authenticate': 'Bearer'})
    try:
        data = jwt.decode(token, request.app.state.secret_key, algorithms=['HS256'], options={'require': ['sub', 'exp']})
        user_id = int(data['sub'])
    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise error
    user = db.get(User, user_id)
    if user is None:
        raise error
    return user
