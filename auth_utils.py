from datetime import datetime, timedelta, timezone
from typing import Annotated
import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash
from pydantic import BaseModel
from passlib.context import CryptContext
import app
from app.models.notes import User

SECRET_KEY = "08453DFGRH"
ALGORITHM = "HS256" # Changed to standard HS256 for better compatibility
ACCESS_TOKEN_EXPIRE_MINUTES = 30

fake_users_db = {
    "madeeha": {
        "username": "madeeha",
        "full_name": "Madeeha Fatima",
        "email": "madiha12@gmail.com",
        "hashed_password": "ekfkmfkmf", # Note: This must be a real hash for verify() to work
        "disabled": False,
    }
}

# --- Pydantic Models ---
class Token(BaseModel):
    access_token: str
    token_type: str

class UserInDB(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    hashed_password: str
    disabled: bool | None = None

password_hash = PasswordHash.recommended()

# --- Functions ---

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

def get_password_hash(password):
    return password_hash.hash(password)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        # Fixed 'minute' to 'minutes' (plural)
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)


def verify_password(plain_password, hashed_password):
    try:
        if not hashed_password:
            return False
        return pwd_context.verify(plain_password, hashed_password)
    except ValueError:
        # This catches the "72 bytes" error if the DB has bad data
        print("Error: The database contains an invalid password hash.")
        return False
    


def decode_token_to_get_email(token: str):
    
        # Decode the token
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    email: str = payload.get("sub")
        
    if email is None:
         raise HTTPException(status_code=401, detail="Invalid reset token")
            
    return email
    



# @app.post("/signup")
# async def signup()


