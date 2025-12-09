"""
Project management API endpoints
"""
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session
import logging

from ..schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectListResponse,
    ProjectDeleteResponse,
)
from ..services.project_service import ProjectService
from ..models import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("", response_model=ProjectListResponse)
async def get_all_projects(db: Session = Depends(get_db)):
    """
    获取所有项目
    
    Returns:
        项目列表，按更新时间倒序排列
    """
    try:
        service = ProjectService(db)
        projects = service.get_all_projects()
        
        return ProjectListResponse(
            projects=[ProjectResponse.model_validate(p) for p in projects],
            total=len(projects)
        )
    except Exception as e:
        import traceback
        logger.error(f"Error getting all projects: {e}")
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get projects: {str(e)}"
        )


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """
    创建新项目
    
    Args:
        project: 项目创建数据
        
    Returns:
        创建的项目信息
    """
    try:
        service = ProjectService(db)
        new_project = service.create_project(project)
        
        return ProjectResponse.model_validate(new_project)
    except Exception as e:
        logger.error(f"Error creating project: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create project: {str(e)}"
        )


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: str, db: Session = Depends(get_db)):
    """
    获取项目详情
    
    Args:
        project_id: 项目ID
        
    Returns:
        项目详细信息
    """
    try:
        service = ProjectService(db)
        project = service.get_project_by_id(project_id)
        
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with id '{project_id}' not found"
            )
        
        return ProjectResponse.model_validate(project)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting project {project_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get project: {str(e)}"
        )


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: str,
    project_update: ProjectUpdate,
    db: Session = Depends(get_db)
):
    """
    更新项目信息
    
    Args:
        project_id: 项目ID
        project_update: 项目更新数据（只更新提供的字段）
        
    Returns:
        更新后的项目信息
    """
    try:
        service = ProjectService(db)
        updated_project = service.update_project(project_id, project_update)
        
        if not updated_project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with id '{project_id}' not found"
            )
        
        return ProjectResponse.model_validate(updated_project)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating project {project_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update project: {str(e)}"
        )


@router.delete("/{project_id}", response_model=ProjectDeleteResponse)
async def delete_project(project_id: str, db: Session = Depends(get_db)):
    """
    删除项目
    
    删除项目会级联删除所有相关的分析、创新建议和文档。
    
    Args:
        project_id: 项目ID
        
    Returns:
        删除确认信息
    """
    try:
        service = ProjectService(db)
        deleted = service.delete_project(project_id)
        
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with id '{project_id}' not found"
            )
        
        return ProjectDeleteResponse(
            success=True,
            message=f"Project '{project_id}' deleted successfully",
            deleted_id=project_id
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting project {project_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete project: {str(e)}"
        )
