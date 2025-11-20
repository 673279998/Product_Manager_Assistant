# Export/Import Service Documentation

## Overview

The Export/Import service provides functionality to backup and restore project data, including all related analyses, innovations, and documents.

## Features

### 1. Single Project Export
- Export a complete project with all related data to JSON format
- Includes: project details, analyses, innovations, and documents
- Saves to `data/exports/` directory with timestamp

### 2. All Projects Export
- Export all projects in the database to a single ZIP file
- Each project is saved as a separate JSON file within the ZIP
- Useful for complete database backup

### 3. Import with Validation
- Validate import data before importing
- Preview what will be imported (project name, counts of related items)
- Option to overwrite existing projects

### 4. Data Integrity
- Preserves all relationships between entities
- Maintains original IDs and timestamps
- Validates data structure before import

## API Endpoints

### Export Single Project
```
POST /api/export/project/{project_id}
```
Returns project data and saves to file.

**Response:**
```json
{
  "success": true,
  "message": "Project 'XXX' exported successfully",
  "data": { /* ProjectExport object */ },
  "file_path": "data/exports/project_XXX_20251120_123456.json"
}
```

### Download Single Project
```
GET /api/export/project/{project_id}/download
```
Downloads the exported JSON file directly.

### Export All Projects
```
POST /api/export/all
```
Exports all projects to a ZIP file.

**Response:**
```json
{
  "success": true,
  "message": "Successfully exported 5 project(s)",
  "file_path": "data/exports/all_projects_20251120_123456.zip",
  "project_count": 5
}
```

### Download All Projects
```
GET /api/export/all/download
```
Downloads the ZIP file containing all projects.

### Validate Import Data
```
POST /api/import/validate
```
Validates import data and returns preview.

**Request:**
```json
{
  "id": "project-id",
  "name": "Project Name",
  "status": "planning",
  "created_at": "2025-11-20T10:00:00",
  "updated_at": "2025-11-20T10:00:00",
  "analyses": [],
  "innovations": [],
  "documents": []
}
```

**Response:**
```json
{
  "valid": true,
  "errors": [],
  "preview": {
    "project_name": "Project Name",
    "project_id": "project-id",
    "category": "零食",
    "analyses_count": 2,
    "innovations_count": 3,
    "documents_count": 1,
    "created_at": "2025-11-20T10:00:00"
  }
}
```

### Import Project
```
POST /api/import
```
Imports project data.

**Request:**
```json
{
  "data": { /* ProjectExport object */ },
  "overwrite": false
}
```

**Response:**
```json
{
  "success": true,
  "message": "Project 'XXX' successfully imported",
  "project_id": "project-id",
  "preview": { /* ImportPreview object */ }
}
```

## Data Structure

### ProjectExport Schema
```python
{
  "id": str,
  "name": str,
  "category": Optional[str],
  "target_market": Optional[str],
  "description": Optional[str],
  "status": str,
  "created_at": datetime,
  "updated_at": datetime,
  "analyses": List[AnalysisExport],
  "innovations": List[InnovationExport],
  "documents": List[DocumentExport]
}
```

### AnalysisExport Schema
```python
{
  "id": str,
  "type": str,
  "query": str,
  "llm_provider": str,
  "search_results": Optional[str],
  "analysis_result": str,
  "created_at": datetime
}
```

### InnovationExport Schema
```python
{
  "id": str,
  "title": str,
  "description": str,
  "features": Optional[str],
  "rating": Optional[int],
  "notes": Optional[str],
  "created_at": datetime
}
```

### DocumentExport Schema
```python
{
  "id": str,
  "template_type": str,
  "title": str,
  "content": str,
  "created_at": datetime,
  "updated_at": datetime
}
```

## Usage Examples

### Python Service Usage

```python
from app.services.export_import_service import ExportImportService
from app.models import get_db

# Get database session
db = next(get_db())
service = ExportImportService(db)

# Export a project
project_data = service.export_project("project-id")
file_path = service.export_project_to_file("project-id")

# Export all projects
zip_path = service.export_all_projects()

# Validate import data
is_valid, errors, preview = service.validate_import_data(data_dict)

# Import project
success, message, project_id = service.import_project(
    project_data, 
    overwrite=False
)
```

### Frontend Usage Example

```typescript
// Export single project
const exportProject = async (projectId: string) => {
  const response = await fetch(`/api/export/project/${projectId}`, {
    method: 'POST'
  });
  const data = await response.json();
  console.log('Exported to:', data.file_path);
};

// Download project
const downloadProject = async (projectId: string) => {
  window.location.href = `/api/export/project/${projectId}/download`;
};

// Export all projects
const exportAll = async () => {
  const response = await fetch('/api/export/all', {
    method: 'POST'
  });
  const data = await response.json();
  console.log(`Exported ${data.project_count} projects`);
};

// Download all projects
const downloadAll = () => {
  window.location.href = '/api/export/all/download';
};

// Validate import
const validateImport = async (importData: any) => {
  const response = await fetch('/api/import/validate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(importData)
  });
  const result = await response.json();
  if (result.valid) {
    console.log('Preview:', result.preview);
  } else {
    console.error('Validation errors:', result.errors);
  }
};

// Import project
const importProject = async (projectData: any, overwrite = false) => {
  const response = await fetch('/api/import', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      data: projectData,
      overwrite: overwrite
    })
  });
  const result = await response.json();
  if (result.success) {
    console.log('Imported:', result.message);
  }
};
```

## Error Handling

### Common Errors

1. **Project Not Found (404)**
   - Occurs when trying to export a non-existent project
   - Check project ID is correct

2. **No Projects to Export (404)**
   - Occurs when trying to export all projects but database is empty
   - Create at least one project first

3. **Validation Failed (400)**
   - Import data structure is invalid
   - Check the validation errors in response
   - Ensure all required fields are present

4. **Project Already Exists (400)**
   - Trying to import a project with existing ID
   - Set `overwrite: true` to replace existing project

5. **Import Failed (400)**
   - Database error during import
   - Check error message for details
   - Verify data integrity

## File Storage

- Export files are stored in `data/exports/` directory
- JSON files: `project_{name}_{timestamp}.json`
- ZIP files: `all_projects_{timestamp}.zip`
- Files are automatically created if directory doesn't exist

## Security Considerations

1. **File Access**: Export files are stored locally and accessible via API
2. **Data Validation**: All import data is validated before processing
3. **Overwrite Protection**: Requires explicit `overwrite=true` to replace existing projects
4. **Transaction Safety**: Import operations use database transactions with rollback on error

## Testing

Run the test script to verify functionality:

```bash
python backend/test_export_import.py
```

The test script will:
1. Create a test project with sample data
2. Export the project to JSON
3. Validate the export data
4. Delete the original project
5. Import the project back
6. Verify the imported data
7. Export all projects to ZIP
8. Clean up test data

## Future Enhancements

Potential improvements:
- Batch import multiple projects from ZIP
- Export/import with file attachments
- Incremental backup (only changed data)
- Cloud storage integration
- Scheduled automatic backups
- Export to other formats (CSV, Excel)
