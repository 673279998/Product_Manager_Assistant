"""
Analysis model
"""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from .database import Base


class Analysis(Base):
    __tablename__ = "analyses"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id", ondelete="CASCADE"))
    type = Column(String, nullable=False)  # market_trends, competitor, consumer_insights, ingredient
    query = Column(String, nullable=False)
    llm_provider = Column(String, nullable=False)
    search_results = Column(Text)  # JSON string
    analysis_result = Column(Text, nullable=False)  # JSON string
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="analyses")
