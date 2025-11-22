"""
Favorite and FavoriteFolder models
"""
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from .database import Base


class FavoriteFolder(Base):
    __tablename__ = "favorite_folders"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False, index=True)  # Index for name searches
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    favorites = relationship("Favorite", back_populates="folder", cascade="all, delete-orphan")


class Favorite(Base):
    __tablename__ = "favorites"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    folder_id = Column(String, ForeignKey("favorite_folders.id", ondelete="SET NULL"), index=True)
    item_type = Column(String, nullable=False, index=True)  # Index for filtering by type
    item_id = Column(String, nullable=False, index=True)  # Index for looking up by item
    title = Column(String, nullable=False)
    item_data = Column(Text)  # JSON string of the complete item data
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    folder = relationship("FavoriteFolder", back_populates="favorites")
    
    # Composite indexes for common query patterns
    __table_args__ = (
        Index('idx_favorite_folder_created', 'folder_id', 'created_at'),
        Index('idx_favorite_type_item', 'item_type', 'item_id'),
    )
