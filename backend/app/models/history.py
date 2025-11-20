"""
History model
"""
from sqlalchemy import Column, String, Text, DateTime
from datetime import datetime
import uuid
from .database import Base


class History(Base):
    __tablename__ = "history"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    action_type = Column(String, nullable=False)
    query = Column(String)
    result_id = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
