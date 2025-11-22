"""
History model
"""
from sqlalchemy import Column, String, Text, DateTime, Index
from datetime import datetime
import uuid
from .database import Base


class History(Base):
    __tablename__ = "history"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    action_type = Column(String, nullable=False, index=True)  # Index for filtering by action type
    query = Column(String)
    result_id = Column(String, index=True)  # Index for looking up by result
    result_data = Column(Text)  # JSON string of the complete analysis result
    created_at = Column(DateTime, default=datetime.utcnow, index=True)  # Index for date sorting
    
    # Composite index for common query patterns
    __table_args__ = (
        Index('idx_history_action_created', 'action_type', 'created_at'),
    )
