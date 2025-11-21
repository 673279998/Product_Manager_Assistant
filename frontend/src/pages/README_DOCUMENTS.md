# Documents Page Implementation

## Overview
The Documents Page provides a comprehensive interface for generating, editing, and exporting professional product documents using AI.

## Features Implemented

### 1. Document Template Selection
- Three pre-defined templates:
  - **Product Brief (产品简报)**: Concise product overview with positioning, target market, and key selling points
  - **Market Analysis Report (市场分析报告)**: Detailed market analysis with trends, competition, and opportunities
  - **Product Specification (产品规格书)**: Technical specifications including formulation, process, and quality standards

### 2. Document Generation Form
- Dynamic form fields based on selected template
- Required fields validation
- LLM provider selection
- Optional project association
- Real-time generation with loading indicator

### 3. Markdown Editor Component
- Dual-mode editor with Edit and Preview tabs
- Basic Markdown rendering support:
  - Headers (# ## ###)
  - Bold (**text**)
  - Italic (*text*)
  - Lists (- or *)
  - Paragraphs and line breaks
- Syntax hints in footer

### 4. Document Management
- List view showing all generated documents
- Edit functionality with live preview
- Save changes to document title and content
- Delete documents with confirmation modal

### 5. Export Functionality
- Export to multiple formats:
  - Markdown (.md)
  - PDF (.pdf)
  - Word (.docx)
- Export modal with format selection
- Files saved to `data/exports/` directory

## Components

### DocumentsPage
Main page component with three view modes:
- **List View**: Display all documents with actions
- **Generate View**: Template selection and generation form
- **Edit View**: Document editor with Markdown support

### MarkdownEditor
Reusable Markdown editor component with:
- Edit mode: Textarea with monospace font
- Preview mode: Rendered HTML with styling
- Tab switching between modes
- Syntax help footer

## API Integration

### Endpoints Used
- `GET /api/documents/templates` - Get available templates
- `POST /api/documents/generate` - Generate new document
- `GET /api/documents/{id}` - Get document by ID
- `GET /api/documents/project/{id}` - Get project documents
- `PUT /api/documents/{id}` - Update document
- `DELETE /api/documents/{id}` - Delete document
- `POST /api/documents/{id}/export` - Export document

## User Flow

1. **Generate New Document**
   - Click "生成新文档" button
   - Select a template from the grid
   - Fill in required fields
   - Choose LLM provider
   - Optionally associate with a project
   - Click "生成文档" to generate
   - Automatically switches to edit mode after generation

2. **Edit Document**
   - Click "编辑" on any document in list view
   - Modify title and content using Markdown editor
   - Switch between Edit and Preview tabs
   - Click "保存文档" to save changes

3. **Export Document**
   - Click "导出" on any document
   - Select export format (Markdown, PDF, or Word)
   - Click "导出" to download
   - File saved to `data/exports/` directory

4. **Delete Document**
   - Click "删除" on any document
   - Confirm deletion in modal
   - Document removed from list

## State Management

### View Modes
- `list`: Show all documents
- `generate`: Template selection and generation
- `edit`: Document editing interface

### Form State
- Template selection
- Document title and data fields
- LLM provider selection
- Project association

### Modal State
- Export modal (format selection)
- Delete confirmation modal
- Rating/notes (if needed)

## Styling
- Consistent with existing pages (InnovationPage, AnalysisPage)
- TailwindCSS utility classes
- Responsive grid layouts
- Modal overlays with backdrop
- Loading states and error displays

## Error Handling
- API error display with dismissible alerts
- Form validation before submission
- Loading indicators during async operations
- User-friendly error messages

## Future Enhancements
- Rich text editor (WYSIWYG)
- Document versioning
- Collaborative editing
- More export formats (HTML, LaTeX)
- Document templates customization
- Batch operations
- Search and filter documents
