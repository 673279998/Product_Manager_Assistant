"""
Innovation model
"""
from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from .database import Base


class Innovation(Base):
    __tablename__ = "innovations"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), index=True)
    title = Column(String, nullable=False, index=True)  # Index for title searches
    description = Column(Text, nullable=False)
    features = Column(Text)  # JSON string
    rating = Column(Integer, index=True)  # Index for rating filtering/sorting
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    project = relationship("Project", back_populates="innovations")
    
    # Composite indexes for common query patterns
    __table_args__ = (
        Index('idx_innovation_project_rating', 'project_id', 'rating'),
        Index('idx_innovation_rating_created', 'rating', 'created_at'),
    )
