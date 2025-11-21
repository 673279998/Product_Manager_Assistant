"""
Project model
"""
from sqlalchemy import Column, String, Text, DateTime, Index
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from .database import Base


class Project(Base):
    __tablename__ = "projects"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False, index=True)  # Index for name searches
    category = Column(String, index=True)  # Index for category filtering
    target_market = Column(String)
    description = Column(Text)
    status = Column(String, default="planning", index=True)  # Index for status filtering
    created_at = Column(DateTime, default=datetime.utcnow, index=True)  # Index for date sorting
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, index=True)
    
    # Relationships
    analyses = relationship("Analysis", back_populates="project", cascade="all, delete-orphan")
    innovations = relationship("Innovation", back_populates="project", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="project", cascade="all, delete-orphan")
    
    # Composite indexes for common query patterns
    __table_args__ = (
        Index('idx_project_status_created', 'status', 'created_at'),
        Index('idx_project_category_status', 'category', 'status'),
    )
