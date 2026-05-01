from datetime import timedelta
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.schemas.user import Token, UserCreate, UserResponse
from app.core import security
from app.core.email import send_verification_email

router = APIRouter(prefix="/auth", tags=["Authentication"])

import random
import string
from loguru import logger

@router.post("/signup", response_model=UserResponse)
def signup(user: UserCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_password = security.get_password_hash(user.password)
    # Generate 6-digit verification code
    v_code = ''.join(random.choices(string.digits, k=6))
    
    new_user = User(
        email=user.email, 
        hashed_password=hashed_password,
        is_active=False,
        verification_code=v_code
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Send verification email in the background
    background_tasks.add_task(send_verification_email, new_user.email, v_code)
    
    return new_user

@router.post("/verify")
def verify_account(email: str, code: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.is_active:
        return {"message": "Account already active"}
    if user.verification_code != code:
        raise HTTPException(status_code=400, detail="Invalid verification code")
    
    user.is_active = True
    user.verification_code = None
    db.commit()
    return {"message": "Account successfully activated! You can now login."}

@router.post("/login", response_model=Token)
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is not active. Please verify your email first.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")

@router.get("/me", response_model=UserResponse)
async def read_users_me(current_user: Annotated[User, Depends(security.get_current_user)]):
    return current_user

from pydantic import BaseModel

class TelegramLinkRequest(BaseModel):
    initData: str

@router.post("/link-telegram")
def link_telegram(request: TelegramLinkRequest, current_user: Annotated[User, Depends(security.get_current_user)], db: Session = Depends(get_db)):
    telegram_user = security.verify_telegram_web_app_data(request.initData)
    if not telegram_user:
        raise HTTPException(status_code=400, detail="Invalid Telegram data")
    
    telegram_id = str(telegram_user.get('id'))
    
    # Check if this telegram ID is already linked to another account
    existing = db.query(User).filter(User.telegram_id == telegram_id).first()
    if existing and existing.id != current_user.id:
        raise HTTPException(status_code=400, detail="Telegram account already linked to another user")
    
    current_user.telegram_id = telegram_id
    db.commit()
    
    return {"message": "Successfully linked Telegram account"}

class OnboardingRequest(BaseModel):
    name: str
    interests: str
    goals: str
    communicationStyle: str

@router.post("/onboarding")
async def save_onboarding(request: OnboardingRequest, current_user: Annotated[User, Depends(security.get_current_user)], db: Session = Depends(get_db)):
    from app.services.mem0_service import mem0_service
    
    # Format the questionnaire into a comprehensive memory
    profile_memory = f"""
    User Profile Information:
    Name/Nickname: {request.name}
    Primary Interests: {request.interests}
    Personal Goals: {request.goals}
    Preferred Communication Style: {request.communicationStyle}
    """
    
    # Add to AI memory using user.id as key
    await mem0_service.add_memory(user_id=str(current_user.id), context=profile_memory)
    
    # Mark user as having completed onboarding
    current_user.has_completed_onboarding = True
    db.commit()
    
    return {"message": "Onboarding completed successfully"}
