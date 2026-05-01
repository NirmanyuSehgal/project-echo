from sqlalchemy import Boolean, Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.db.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    telegram_id = Column(String, unique=True, index=True, nullable=True) # Linked to telegram, can be null initially
    is_active = Column(Boolean, default=False)
    verification_code = Column(String, nullable=True)
    has_completed_onboarding = Column(Boolean, default=False)
    last_interaction = Column(DateTime(timezone=True), nullable=True)
    last_proactive_check = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
