"""
Analysis model
"""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from .database import Base


class Analysis(Base):
    __tablename__ = "analyses"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"), index=True)
    type = Column(String, nullable=False, index=True)  # market_trends, competitor, consumer_insights, ingredient
    query = Column(String, nullable=False)
    llm_provider = Column(String, nullable=False)
    search_results = Column(Text)  # JSON string
    analysis_result = Column(Text, nullable=False)  # JSON string
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    project = relationship("Project", back_populates="analyses")
    
    # Composite indexes for common query patterns
    __table_args__ = (
        Index('idx_analysis_project_type', 'project_id', 'type'),
        Index('idx_analysis_type_created', 'type', 'created_at'),
    )
