"""
Favorites API endpoints
"""
from fastapi import APIRouter, HTTPException, status, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
import logging

from ..schemas.favorite import (
    FavoriteCreate,
    FavoriteResponse,
    FavoriteListResponse,
    FavoriteDeleteResponse,
    FavoriteFolderCreate,
    FavoriteFolderResponse,
    FavoriteFolderListResponse,
)
from ..services.favorite_service import FavoriteService
from ..models import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/favorites", tags=["favorites"])


# Favorite Folder endpoints

@router.post("/folders", response_model=FavoriteFolderResponse, status_code=status.HTTP_201_CREATED)
async def create_favorite_folder(
    folder: FavoriteFolderCreate,
    db: Session = Depends(get_db)
):
    """
    创建收藏夹
    
    Args:
        folder: 收藏夹数据
        
    Returns:
        创建的收藏夹
    """
    try:
        service = FavoriteService(db)
        new_folder = service.create_folder(folder)
        
        return FavoriteFolderResponse.model_validate(new_folder)
        
    except Exception as e:
        logger.error(f"Error creating favorite folder: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create favorite folder: {str(e)}"
        )


@router.get("/folders", response_model=FavoriteFolderListResponse)
async def get_favorite_folders(db: Session = Depends(get_db)):
    """
    获取所有收藏夹
    
    Returns:
        收藏夹列表
    """
    try:
        service = FavoriteService(db)
        folders = service.get_all_folders()
        
        return FavoriteFolderListResponse(
            folders=[FavoriteFolderResponse.model_validate(f) for f in folders],
            total=len(folders)
        )
        
    except Exception as e:
        logger.error(f"Error getting favorite folders: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get favorite folders: {str(e)}"
        )


@router.delete("/folders/{folder_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_favorite_folder(
    folder_id: str,
    db: Session = Depends(get_db)
):
    """
    删除收藏夹
    
    删除收藏夹会将其中的收藏项的folder_id设置为NULL（不会删除收藏项）。
    
    Args:
        folder_id: 收藏夹ID
        
    Returns:
        无内容（204）
    """
    try:
        service = FavoriteService(db)
        deleted = service.delete_folder(folder_id)
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Favorite folder with id '{folder_id}' not found"
            )
        
        return None
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting favorite folder {folder_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete favorite folder: {str(e)}"
        )


# Favorite endpoints

@router.post("", response_model=FavoriteResponse, status_code=status.HTTP_201_CREATED)
async def create_favorite(
    favorite: FavoriteCreate,
    db: Session = Depends(get_db)
):
    """
    添加收藏
    
    Args:
        favorite: 收藏数据
        
    Returns:
        创建的收藏
    """
    try:
        service = FavoriteService(db)
        new_favorite = service.create_favorite(favorite)
        
        return FavoriteResponse.model_validate(new_favorite)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error creating favorite: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create favorite: {str(e)}"
        )


@router.get("", response_model=FavoriteListResponse)
async def get_favorites(
    folder_id: Optional[str] = Query(None, description="按收藏夹过滤"),
    item_type: Optional[str] = Query(None, description="按收藏项类型过滤"),
    db: Session = Depends(get_db)
):
    """
    获取收藏列表
    
    支持按收藏夹和收藏项类型过滤。
    结果按时间倒序排列。
    
    Args:
        folder_id: 可选的收藏夹ID过滤
        item_type: 可选的收藏项类型过滤
        
    Returns:
        收藏列表
    """
    try:
        service = FavoriteService(db)
        favorites = service.get_all_favorites(
            folder_id=folder_id,
            item_type=item_type
        )
        
        return FavoriteListResponse(
            favorites=[FavoriteResponse.model_validate(f) for f in favorites],
            total=len(favorites)
        )
        
    except Exception as e:
        logger.error(f"Error getting favorites: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get favorites: {str(e)}"
        )


@router.delete("/{favorite_id}", response_model=FavoriteDeleteResponse)
async def delete_favorite(
    favorite_id: str,
    db: Session = Depends(get_db)
):
    """
    删除收藏
    
    Args:
        favorite_id: 收藏ID
        
    Returns:
        删除确认信息
    """
    try:
        service = FavoriteService(db)
        deleted = service.delete_favorite(favorite_id)
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Favorite with id '{favorite_id}' not found"
            )
        
        return FavoriteDeleteResponse(
            success=True,
            message=f"Favorite '{favorite_id}' deleted successfully",
            deleted_id=favorite_id
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting favorite {favorite_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete favorite: {str(e)}"
        )
