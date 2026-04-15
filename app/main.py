from fastapi import FastAPI, Request, HTTPException, Body, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from google.oauth2 import id_token
from google.auth.transport import requests
from sqlalchemy.orm import Session
from datetime import timedelta
from app.routers.note_routers import router as notes_router
from app.routers.ml_router import router as ml_router


# Local imports
from app.database import get_db, Base, engine
from app.models.notes import User
from auth_utils import (
    verify_password, 
    create_access_token, 
    get_password_hash, 
    decode_token_to_get_email
)
from fastapi.security import OAuth2PasswordRequestForm

# Initialize Database
Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(notes_router)
app.include_router(ml_router)



# 1. Setup Folders
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# 2. Enable Connection (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

GOOGLE_CLIENT_ID = "1095512144517-9b8929d613ia5osj94h8in5122j4phpt.apps.googleusercontent.com"

# --- AUTH ROUTES ---

@app.post("/auth/google")
async def google_auth(payload: dict = Body(...), db: Session = Depends(get_db)):
    token = payload.get("token")
    try:
        idinfo = id_token.verify_oauth2_token(token, requests.Request(), GOOGLE_CLIENT_ID)
        email = idinfo['email']

        user = db.query(User).filter(User.email == email).first()
        if not user:
            user = User(username=email, email=email, hashed_password=None)
            db.add(user)
            db.commit()
            db.refresh(user)

        access_token = create_access_token(data={"sub": user.email})
        return {"access_token": access_token, "token_type": "bearer"}
    except Exception as e:
        print(f"Google Auth Error: {e}")
        raise HTTPException(status_code=401, detail="Google Auth Failed")
    


@app.post("/signup")
async def signup(payload: dict = Body(...), db: Session = Depends(get_db)):
    # Match the JSON keys sent by your JavaScript
    username = payload.get("username")
    password = payload.get("password")
    email = payload.get("email")

    if db.query(User).filter(User.username == username).first():
        raise HTTPException(status_code=400, detail="Username already exists")

    hashed_pw = get_password_hash(password)
    new_user = User(username=username, email=email, hashed_password=hashed_pw)
    db.add(new_user)
    db.commit()
    return {"message": "User created"}

@app.post("/token")
async def login_manual(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not user.hashed_password or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    token = create_access_token(data={"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}

# --- PASSWORD RESET LOGIC ---

@app.post("/forgot-password")
async def forgot_password(payload: dict = Body(...), db: Session = Depends(get_db)):
    email = payload.get("email")
    
    # Force the terminal to show this immediately
    print(f"\nRECEIVED REQUEST FOR: {email}", flush=True)

    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        print(f"USER NOT FOUND: {email}", flush=True)
        return {"message": "If email exists, a token has been generated."}
    
    reset_token = create_access_token(
        data={"sub": user.email}, 
        expires_delta=timedelta(minutes=15)
    )
    
    print("\n" + "="*50, flush=True)
    print(f"RESET TOKEN: {reset_token}", flush=True)
    print("="*50 + "\n", flush=True)
    
    return {"message": "Token generated! Check your server terminal."}

@app.post("/reset-password")
async def reset_password(payload: dict = Body(...), db: Session = Depends(get_db)):
    token = payload.get("token")
    new_password = payload.get("new_password")
    
    email = decode_token_to_get_email(token) 
    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    user.hashed_password = get_password_hash(new_password)
    db.commit()
    return {"message": "Password updated successfully!"}

# --- PAGE ROUTES ---

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/")
def home():
    return {"message": "Server is running"}

@app.get("/check-users")
def check_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [{"username": u.username, "email": u.email} for u in users]