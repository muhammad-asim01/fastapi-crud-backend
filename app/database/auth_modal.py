from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime

from sqlalchemy.orm import relationship
from app.config.database import Base


class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, index=True)
    email = Column(String, index=True)
    password = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now)
    # optional columns
    access_token = Column(String, index=True, nullable=True)
    refresh_token = Column(String, index=True, nullable=True)

    # Relationships
    notes = relationship("NoteModel", back_populates="owner",cascade="all, delete-orphan")