/**
 * Document types for document generation and management
 */

export interface DocumentTemplate {
  template_type: string
  name: string
  description: string
  required_fields: string[]
  optional_fields?: string[]
  langchain_features?: string[]
}

export interface DocumentGenerateRequest {
  project_id?: string
  template_type: 
    | 'product_brief' 
    | 'market_analysis' 
    | 'product_specification'
    | 'innovation_proposal'
    | 'consumer_insights'
    | 'competitive_analysis'
  title: string
  data: Record<string, string>
  llm_provider: string
}

export interface DocumentUpdateRequest {
  title?: string
  content?: string
}

export interface DocumentExportRequest {
  format: 'markdown' | 'pdf' | 'docx'
}

export interface Document {
  id: string
  project_id?: string
  template_type: string
  title: string
  content: string
  created_at: string
  updated_at: string
}

export interface DocumentExportResponse {
  file_path: string
  file_name: string
  format: string
}
