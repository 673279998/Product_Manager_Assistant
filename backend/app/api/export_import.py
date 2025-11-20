"""
Export/Import API routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Dict, Any
from ..models import get_db
from ..services.export_import_service import ExportImportService
from ..schemas.export_import import (
    ExportResponse,
    ExportAllResponse,
    ImportRequest,
    ImportResponse,
    ImportValidationResponse,
    ProjectExport,
)

router = APIRouter(prefix="/api", tags=["export-import"])


@router.post("/export/project/{project_id}", response_model=ExportResponse)
async def export_project(
    project_id: str,
    db: Session = Depends(get_db)
):
    """
    Export a single project as JSON
    
    Returns the project data and saves it to a file
    """
    service = ExportImportService(db)
    
    # Export project data
    project_data = service.export_project(project_id)
    if not project_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with ID {project_id} not found"
        )
    
    # Save to file
    file_path = service.export_project_to_file(project_id)
    
    return ExportResponse(
        success=True,
        message=f"Project '{project_data.name}' exported successfully",
        data=project_data,
        file_path=file_path
    )


@router.get("/export/project/{project_id}/download")
async def download_project_export(
    project_id: str,
    db: Session = Depends(get_db)
):
    """
    Download exported project as JSON file
    """
    service = ExportImportService(db)
    
    # Export to file
    file_path = service.export_project_to_file(project_id)
    if not file_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with ID {project_id} not found"
        )
    
    # Get project name for filename
    project_data = service.export_project(project_id)
    filename = f"project_{project_data.name}.json"
    
    return FileResponse(
        path=file_path,
        media_type="application/json",
        filename=filename
    )


@router.post("/export/all", response_model=ExportAllResponse)
async def export_all_projects(
    db: Session = Depends(get_db)
):
    """
    Export all projects as a ZIP file
    
    Returns the path to the ZIP file containing all projects
    """
    service = ExportImportService(db)
    
    # Count projects
    from ..models import Project
    project_count = db.query(Project).count()
    
    if project_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No projects found to export"
        )
    
    # Export all projects
    zip_path = service.export_all_projects()
    
    return ExportAllResponse(
        success=True,
        message=f"Successfully exported {project_count} project(s)",
        file_path=zip_path,
        project_count=project_count
    )


@router.get("/export/all/download")
async def download_all_projects_export(
    db: Session = Depends(get_db)
):
    """
    Download all projects as ZIP file
    """
    service = ExportImportService(db)
    
    # Export to ZIP
    zip_path = service.export_all_projects()
    
    return FileResponse(
        path=zip_path,
        media_type="application/zip",
        filename="all_projects.zip"
    )


@router.post("/import/validate", response_model=ImportValidationResponse)
async def validate_import(
    data: Dict[str, Any],
    db: Session = Depends(get_db)
):
    """
    Validate import data and return preview
    
    This endpoint checks if the import data is valid and returns
    a preview of what will be imported
    """
    service = ExportImportService(db)
    
    # Validate data
    is_valid, errors, preview = service.validate_import_data(data)
    
    return ImportValidationResponse(
        valid=is_valid,
        errors=errors,
        preview=preview
    )


@router.post("/import", response_model=ImportResponse)
async def import_project(
    request: ImportRequest,
    db: Session = Depends(get_db)
):
    """
    Import project data
    
    Imports a project with all related data (analyses, innovations, documents)
    Set overwrite=True to replace an existing project with the same ID
    """
    service = ExportImportService(db)
    
    # Validate data first
    data_dict = request.data.model_dump()
    is_valid, errors, preview = service.validate_import_data(data_dict)
    
    if not is_valid:
        return ImportResponse(
            success=False,
            message="Import data validation failed",
            preview=None
        )
    
    # Import project
    success, message, project_id = service.import_project(
        request.data,
        overwrite=request.overwrite
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return ImportResponse(
        success=True,
        message=message,
        project_id=project_id,
        preview=preview
    )
