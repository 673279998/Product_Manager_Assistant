"""
Export/Import service for project data
"""
import json
import zipfile
import os
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session, joinedload
from ..core.config import BACKEND_ROOT
from ..models import Project, Analysis, Innovation, Document
from ..schemas.export_import import (
    ProjectExport,
    AnalysisExport,
    InnovationExport,
    DocumentExport,
    ImportPreview,
    ImportValidationError,
)


class ExportImportException(Exception):
    """Export/Import service exception"""
    pass


class ExportImportService:
    """Service for exporting and importing project data"""
    
    def __init__(self, db: Session, data_dir: Optional[str] = None):
        self.db = db
        if data_dir:
            self.data_dir = Path(data_dir)
        else:
            self.data_dir = BACKEND_ROOT / "data" / "exports"
        
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def export_project(self, project_id: str) -> Optional[ProjectExport]:
        """
        Export a single project with all related data
        
        Args:
            project_id: Project ID to export
            
        Returns:
            ProjectExport object or None if project not found
        """
        # Query project with all relationships
        project = self.db.query(Project).options(
            joinedload(Project.analyses),
            joinedload(Project.innovations),
            joinedload(Project.documents)
        ).filter(Project.id == project_id).first()
        
        if not project:
            return None
        
        # Convert to export schema
        return self._project_to_export(project)
    
    def export_project_to_file(self, project_id: str) -> Optional[str]:
        """
        Export a single project to JSON file
        
        Args:
            project_id: Project ID to export
            
        Returns:
            File path or None if project not found
        """
        project_data = self.export_project(project_id)
        if not project_data:
            return None
        
        # Create filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"project_{project_data.name}_{timestamp}.json"
        file_path = self.data_dir / filename
        
        # Write to file
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(project_data.model_dump(mode="json"), f, ensure_ascii=False, indent=2)
        
        return str(file_path)
    
    def export_all_projects(self) -> str:
        """
        Export all projects to a ZIP file
        
        Returns:
            Path to the ZIP file
        """
        # Query all projects
        projects = self.db.query(Project).options(
            joinedload(Project.analyses),
            joinedload(Project.innovations),
            joinedload(Project.documents)
        ).all()
        
        # Create ZIP filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"all_projects_{timestamp}.zip"
        zip_path = self.data_dir / zip_filename
        
        # Create ZIP file
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            for project in projects:
                project_data = self._project_to_export(project)
                
                # Create JSON filename for this project
                json_filename = f"project_{project.name}_{project.id}.json"
                
                # Write project data to ZIP
                zipf.writestr(
                    json_filename,
                    json.dumps(
                        project_data.model_dump(mode="json"),
                        ensure_ascii=False,
                        indent=2
                    )
                )
        
        return str(zip_path)
    
    def validate_import_data(self, data: Dict[str, Any]) -> tuple[bool, List[ImportValidationError], Optional[ImportPreview]]:
        """
        Validate import data structure
        
        Args:
            data: Import data dictionary
            
        Returns:
            Tuple of (is_valid, errors, preview)
        """
        errors = []
        
        # Check required fields
        required_fields = ["id", "name", "status", "created_at", "updated_at"]
        for field in required_fields:
            if field not in data:
                errors.append(ImportValidationError(
                    field=field,
                    message=f"Required field '{field}' is missing"
                ))
        
        if errors:
            return False, errors, None
        
        # Validate data types
        if not isinstance(data.get("name"), str) or not data["name"].strip():
            errors.append(ImportValidationError(
                field="name",
                message="Project name must be a non-empty string"
            ))
        
        if not isinstance(data.get("status"), str):
            errors.append(ImportValidationError(
                field="status",
                message="Status must be a string"
            ))
        
        # Validate lists
        analyses = data.get("analyses", [])
        innovations = data.get("innovations", [])
        documents = data.get("documents", [])
        
        if not isinstance(analyses, list):
            errors.append(ImportValidationError(
                field="analyses",
                message="Analyses must be a list"
            ))
        
        if not isinstance(innovations, list):
            errors.append(ImportValidationError(
                field="innovations",
                message="Innovations must be a list"
            ))
        
        if not isinstance(documents, list):
            errors.append(ImportValidationError(
                field="documents",
                message="Documents must be a list"
            ))
        
        if errors:
            return False, errors, None
        
        # Create preview
        try:
            preview = ImportPreview(
                project_name=data["name"],
                project_id=data["id"],
                category=data.get("category"),
                analyses_count=len(analyses),
                innovations_count=len(innovations),
                documents_count=len(documents),
                created_at=data["created_at"]
            )
            return True, [], preview
        except Exception as e:
            errors.append(ImportValidationError(
                field="general",
                message=f"Failed to create preview: {str(e)}"
            ))
            return False, errors, None
    
    def import_project(self, data: ProjectExport, overwrite: bool = False) -> tuple[bool, str, Optional[str]]:
        """
        Import project data
        
        Args:
            data: ProjectExport data
            overwrite: Whether to overwrite existing project
            
        Returns:
            Tuple of (success, message, project_id)
        """
        try:
            # Check if project exists
            existing_project = self.db.query(Project).filter(
                Project.id == data.id
            ).first()
            
            if existing_project and not overwrite:
                return False, f"Project with ID {data.id} already exists. Set overwrite=True to replace it.", None
            
            if existing_project and overwrite:
                # Delete existing project (cascade will delete related data)
                self.db.delete(existing_project)
                self.db.commit()
            
            # Create new project
            project = Project(
                id=data.id,
                name=data.name,
                category=data.category,
                target_market=data.target_market,
                description=data.description,
                status=data.status,
                created_at=data.created_at,
                updated_at=data.updated_at
            )
            self.db.add(project)
            
            # Import analyses
            for analysis_data in data.analyses:
                analysis = Analysis(
                    id=analysis_data.id,
                    project_id=project.id,
                    type=analysis_data.type,
                    query=analysis_data.query,
                    llm_provider=analysis_data.llm_provider,
                    search_results=analysis_data.search_results,
                    analysis_result=analysis_data.analysis_result,
                    created_at=analysis_data.created_at
                )
                self.db.add(analysis)
            
            # Import innovations
            for innovation_data in data.innovations:
                innovation = Innovation(
                    id=innovation_data.id,
                    project_id=project.id,
                    title=innovation_data.title,
                    description=innovation_data.description,
                    features=innovation_data.features,
                    rating=innovation_data.rating,
                    notes=innovation_data.notes,
                    created_at=innovation_data.created_at
                )
                self.db.add(innovation)
            
            # Import documents
            for document_data in data.documents:
                document = Document(
                    id=document_data.id,
                    project_id=project.id,
                    template_type=document_data.template_type,
                    title=document_data.title,
                    content=document_data.content,
                    created_at=document_data.created_at,
                    updated_at=document_data.updated_at
                )
                self.db.add(document)
            
            # Commit all changes
            self.db.commit()
            
            action = "imported and replaced" if overwrite else "imported"
            return True, f"Project '{data.name}' successfully {action}", project.id
            
        except Exception as e:
            self.db.rollback()
            return False, f"Failed to import project: {str(e)}", None
    
    def _project_to_export(self, project: Project) -> ProjectExport:
        """Convert Project model to ProjectExport schema"""
        return ProjectExport(
            id=project.id,
            name=project.name,
            category=project.category,
            target_market=project.target_market,
            description=project.description,
            status=project.status,
            created_at=project.created_at,
            updated_at=project.updated_at,
            analyses=[
                AnalysisExport(
                    id=a.id,
                    type=a.type,
                    query=a.query,
                    llm_provider=a.llm_provider,
                    search_results=a.search_results,
                    analysis_result=a.analysis_result,
                    created_at=a.created_at
                )
                for a in project.analyses
            ],
            innovations=[
                InnovationExport(
                    id=i.id,
                    title=i.title,
                    description=i.description,
                    features=i.features,
                    rating=i.rating,
                    notes=i.notes,
                    created_at=i.created_at
                )
                for i in project.innovations
            ],
            documents=[
                DocumentExport(
                    id=d.id,
                    template_type=d.template_type,
                    title=d.title,
                    content=d.content,
                    created_at=d.created_at,
                    updated_at=d.updated_at
                )
                for d in project.documents
            ]
        )
