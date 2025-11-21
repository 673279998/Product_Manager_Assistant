"""
Document model
"""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from .database import Base


class Document(Base):
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), index=True)
    template_type = Column(String, nullable=False, index=True)  # Index for filtering by template
    title = Column(String, nullable=False, index=True)  # Index for title searches
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, index=True)
    
    # Relationships
    project = relationship("Project", back_populates="documents")
    
    # Composite indexes for common query patterns
    __table_args__ = (
        Index('idx_document_project_type', 'project_id', 'template_type'),
        Index('idx_document_type_updated', 'template_type', 'updated_at'),
    )
