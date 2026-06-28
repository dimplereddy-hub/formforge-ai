"""SQLAlchemy model for Form database table"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional, Dict, Any

from app.database import Base


class Form(Base):
    """Database model for extracted form records"""
    
    __tablename__ = "forms"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    raw_text = Column(Text, nullable=False, default="")
    json_data = Column(JSON, nullable=True, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    def __repr__(self) -> str:
        return f"<Form(id={self.id}, filename='{self.filename}', created_at='{self.created_at}')>"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert model to dictionary"""
        return {
            "id": self.id,
            "filename": self.filename,
            "raw_text": self.raw_text,
            "json_data": self.json_data or {},
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
