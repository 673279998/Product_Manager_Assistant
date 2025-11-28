"""
Favorite service for managing favorites and favorite folders
"""
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from ..models.favorite import Favorite, FavoriteFolder
from ..schemas.favorite import (
    FavoriteCreate,
    FavoriteFolderCreate,
)

logger = logging.getLogger(__name__)


class FavoriteException(Exception):
    """Favorite service exception"""
    pass


class FavoriteService:
    """Service for managing favorites and favorite folders"""
    
    def __init__(self, db: Session):
        self.db = db
    
    # Favorite Folder methods
    
    def create_folder(self, folder_data: FavoriteFolderCreate) -> FavoriteFolder:
        """
        创建收藏夹
        
        Args:
            folder_data: 收藏夹数据
            
        Returns:
            创建的收藏夹
        """
        try:
            folder = FavoriteFolder(name=folder_data.name)
            
            self.db.add(folder)
            self.db.commit()
            self.db.refresh(folder)
            
            logger.info(f"Created favorite folder: {folder.id}")
            return folder
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating favorite folder: {e}")
            raise
    
    def get_all_folders(self) -> List[FavoriteFolder]:
        """
        获取所有收藏夹
        
        Returns:
            收藏夹列表
        """
        try:
            return self.db.query(FavoriteFolder).order_by(
                FavoriteFolder.created_at.desc()
            ).all()
        except Exception as e:
            logger.error(f"Error getting folders: {e}")
            raise
    
    def get_folder_by_id(self, folder_id: str) -> Optional[FavoriteFolder]:
        """
        根据ID获取收藏夹
        
        Args:
            folder_id: 收藏夹ID
            
        Returns:
            收藏夹或None
        """
        try:
            return self.db.query(FavoriteFolder).filter(
                FavoriteFolder.id == folder_id
            ).first()
        except Exception as e:
            logger.error(f"Error getting folder by id: {e}")
            raise
    
    def delete_folder(self, folder_id: str) -> bool:
        """
        删除收藏夹
        
        Args:
            folder_id: 收藏夹ID
            
        Returns:
            是否删除成功
        """
        try:
            folder = self.get_folder_by_id(folder_id)
            if not folder:
                return False
            
            self.db.delete(folder)
            self.db.commit()
            
            logger.info(f"Deleted favorite folder: {folder_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting folder: {e}")
            raise
    
    # Favorite methods
    
    def create_favorite(self, favorite_data: FavoriteCreate) -> Favorite:
        """
        创建收藏
        
        Args:
            favorite_data: 收藏数据
            
        Returns:
            创建的收藏
        """
        try:
            # 验证收藏夹是否存在（如果提供了folder_id）
            if favorite_data.folder_id:
                folder = self.get_folder_by_id(favorite_data.folder_id)
                if not folder:
                    raise ValueError(f"Folder with id '{favorite_data.folder_id}' not found")
            
            favorite = Favorite(
                item_type=favorite_data.item_type,
                item_id=favorite_data.item_id,
                title=favorite_data.title,
                folder_id=favorite_data.folder_id,
                item_data=favorite_data.item_data
            )
            
            self.db.add(favorite)
            self.db.commit()
            self.db.refresh(favorite)
            
            logger.info(f"Created favorite: {favorite.id}")
            return favorite
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating favorite: {e}")
            raise
    
    def get_all_favorites(
        self,
        folder_id: Optional[str] = None,
        item_type: Optional[str] = None
    ) -> List[Favorite]:
        """
        获取所有收藏（按时间倒序）
        
        Args:
            folder_id: 可选的收藏夹ID过滤
            item_type: 可选的收藏项类型过滤
            
        Returns:
            收藏列表
        """
        try:
            query = self.db.query(Favorite)
            
            # 按收藏夹过滤
            if folder_id:
                query = query.filter(Favorite.folder_id == folder_id)
            
            # 按类型过滤
            if item_type:
                query = query.filter(Favorite.item_type == item_type)
            
            # 按时间倒序排列
            return query.order_by(Favorite.created_at.desc()).all()
            
        except Exception as e:
            logger.error(f"Error getting favorites: {e}")
            raise
    
    def get_favorite_by_id(self, favorite_id: str) -> Optional[Favorite]:
        """
        根据ID获取收藏
        
        Args:
            favorite_id: 收藏ID
            
        Returns:
            收藏或None
        """
        try:
            return self.db.query(Favorite).filter(
                Favorite.id == favorite_id
            ).first()
        except Exception as e:
            logger.error(f"Error getting favorite by id: {e}")
            raise
    
    def delete_favorite(self, favorite_id: str) -> bool:
        """
        删除收藏
        
        Args:
            favorite_id: 收藏ID
            
        Returns:
            是否删除成功
        """
        try:
            favorite = self.get_favorite_by_id(favorite_id)
            if not favorite:
                return False
            
            self.db.delete(favorite)
            self.db.commit()
            
            logger.info(f"Deleted favorite: {favorite_id}")
            return True
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting favorite: {e}")
            raise
    
    def check_if_favorited(self, item_type: str, item_id: str) -> bool:
        """
        检查某项是否已被收藏
        
        Args:
            item_type: 收藏项类型
            item_id: 收藏项ID
            
        Returns:
            是否已收藏
        """
        try:
            favorite = self.db.query(Favorite).filter(
                Favorite.item_type == item_type,
                Favorite.item_id == item_id
            ).first()
            
            return favorite is not None
            
        except Exception as e:
            logger.error(f"Error checking if favorited: {e}")
            raise
