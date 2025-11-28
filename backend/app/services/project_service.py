"""
Project service layer for business logic
"""
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import logging

from ..models.project import Project
from ..schemas.project import ProjectCreate, ProjectUpdate

logger = logging.getLogger(__name__)


class ProjectException(Exception):
    """Project service exception"""
    pass


class ProjectService:
    """Service class for project management operations"""
    
    def __init__(self, db: Session):
        """
        Initialize project service
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
    
    def get_all_projects(self) -> List[Project]:
        """
        Get all projects ordered by updated_at descending
        
        Returns:
            List of all projects
        """
        try:
            projects = self.db.query(Project).order_by(Project.updated_at.desc()).all()
            logger.info(f"Retrieved {len(projects)} projects")
            return projects
        except Exception as e:
            logger.error(f"Error getting all projects: {e}")
            raise
    
    def get_project_by_id(self, project_id: str) -> Optional[Project]:
        """
        Get a project by ID
        
        Args:
            project_id: Project UUID
            
        Returns:
            Project if found, None otherwise
        """
        try:
            project = self.db.query(Project).filter(Project.id == project_id).first()
            if project:
                logger.info(f"Retrieved project: {project_id}")
            else:
                logger.warning(f"Project not found: {project_id}")
            return project
        except Exception as e:
            logger.error(f"Error getting project {project_id}: {e}")
            raise
    
    def create_project(self, project_data: ProjectCreate) -> Project:
        """
        Create a new project
        
        Args:
            project_data: Project creation data
            
        Returns:
            Created project
        """
        try:
            # Create new project instance
            new_project = Project(
                name=project_data.name,
                category=project_data.category,
                target_market=project_data.target_market,
                description=project_data.description,
                status=project_data.status or "planning"
            )
            
            # Add to database
            self.db.add(new_project)
            self.db.commit()
            self.db.refresh(new_project)
            
            logger.info(f"Created project: {new_project.id} - {new_project.name}")
            return new_project
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating project: {e}")
            raise
    
    def update_project(self, project_id: str, project_data: ProjectUpdate) -> Optional[Project]:
        """
        Update an existing project
        
        Args:
            project_id: Project UUID
            project_data: Project update data (only provided fields will be updated)
            
        Returns:
            Updated project if found, None otherwise
        """
        try:
            # Get existing project
            project = self.get_project_by_id(project_id)
            if not project:
                return None
            
            # Update only provided fields
            update_data = project_data.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(project, field, value)
            
            # Update timestamp
            project.updated_at = datetime.utcnow()
            
            # Commit changes
            self.db.commit()
            self.db.refresh(project)
            
            logger.info(f"Updated project: {project_id}")
            return project
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating project {project_id}: {e}")
            raise
    
    def delete_project(self, project_id: str) -> bool:
        """
        Delete a project
        
        Args:
            project_id: Project UUID
            
        Returns:
            True if deleted, False if not found
        """
        try:
            # Get existing project
            project = self.get_project_by_id(project_id)
            if not project:
                return False
            
            # Delete project (cascade will delete related records)
            self.db.delete(project)
            self.db.commit()
            
            logger.info(f"Deleted project: {project_id}")
            return True
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting project {project_id}: {e}")
            raise
    
    def get_projects_by_status(self, status: str) -> List[Project]:
        """
        Get all projects with a specific status
        
        Args:
            status: Project status
            
        Returns:
            List of projects with the specified status
        """
        try:
            projects = self.db.query(Project).filter(
                Project.status == status
            ).order_by(Project.updated_at.desc()).all()
            logger.info(f"Retrieved {len(projects)} projects with status '{status}'")
            return projects
        except Exception as e:
            logger.error(f"Error getting projects by status {status}: {e}")
            raise
    
    def get_projects_by_category(self, category: str) -> List[Project]:
        """
        Get all projects in a specific category
        
        Args:
            category: Product category
            
        Returns:
            List of projects in the specified category
        """
        try:
            projects = self.db.query(Project).filter(
                Project.category == category
            ).order_by(Project.updated_at.desc()).all()
            logger.info(f"Retrieved {len(projects)} projects in category '{category}'")
            return projects
        except Exception as e:
            logger.error(f"Error getting projects by category {category}: {e}")
            raise
