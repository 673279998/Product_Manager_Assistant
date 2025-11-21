/**
 * Export/Import service for project data
 */
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000/api'

export interface ProjectExport {
  id: string
  name: string
  category?: string
  target_market?: string
  description?: string
  status: string
  created_at: string
  updated_at: string
  analyses: any[]
  innovations: any[]
  documents: any[]
}

export interface ExportResponse {
  success: boolean
  message: string
  data?: ProjectExport
  file_path?: string
}

export interface ExportAllResponse {
  success: boolean
  message: string
  file_path: string
  project_count: number
}

export interface ImportPreview {
  project_name: string
  project_id: string
  category?: string
  analyses_count: number
  innovations_count: number
  documents_count: number
  created_at: string
}

export interface ImportValidationError {
  field: string
  message: string
}

export interface ImportValidationResponse {
  valid: boolean
  errors: ImportValidationError[]
  preview?: ImportPreview
}

export interface ImportResponse {
  success: boolean
  message: string
  project_id?: string
  preview?: ImportPreview
}

/**
 * Export a single project
 */
export const exportProject = async (projectId: string): Promise<ExportResponse> => {
  const response = await axios.post(`${API_BASE_URL}/export/project/${projectId}`)
  return response.data
}

/**
 * Download a single project as JSON file
 */
export const downloadProjectExport = async (projectId: string): Promise<void> => {
  const response = await axios.get(`${API_BASE_URL}/export/project/${projectId}/download`, {
    responseType: 'blob'
  })
  
  // Create download link
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  
  // Get filename from Content-Disposition header or use default
  const contentDisposition = response.headers['content-disposition']
  let filename = 'project_export.json'
  if (contentDisposition) {
    const filenameMatch = contentDisposition.match(/filename="?(.+)"?/)
    if (filenameMatch) {
      filename = filenameMatch[1]
    }
  }
  
  link.setAttribute('download', filename)
  document.body.appendChild(link)
  link.click()
  link.remove()
  window.URL.revokeObjectURL(url)
}

/**
 * Export all projects
 */
export const exportAllProjects = async (): Promise<ExportAllResponse> => {
  const response = await axios.post(`${API_BASE_URL}/export/all`)
  return response.data
}

/**
 * Download all projects as ZIP file
 */
export const downloadAllProjectsExport = async (): Promise<void> => {
  const response = await axios.get(`${API_BASE_URL}/export/all/download`, {
    responseType: 'blob'
  })
  
  // Create download link
  const url = window.URL.createObjectURL(new Blob([response.data]))
  const link = document.createElement('a')
  link.href = url
  link.setAttribute('download', 'all_projects.zip')
  document.body.appendChild(link)
  link.click()
  link.remove()
  window.URL.revokeObjectURL(url)
}

/**
 * Validate import data
 */
export const validateImportData = async (data: any): Promise<ImportValidationResponse> => {
  const response = await axios.post(`${API_BASE_URL}/import/validate`, data)
  return response.data
}

/**
 * Import project data
 */
export const importProject = async (
  data: ProjectExport,
  overwrite: boolean = false
): Promise<ImportResponse> => {
  const response = await axios.post(`${API_BASE_URL}/import`, {
    data,
    overwrite
  })
  return response.data
}

/**
 * Read and parse JSON file
 */
export const readJSONFile = (file: File): Promise<any> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    
    reader.onload = (e) => {
      try {
        const json = JSON.parse(e.target?.result as string)
        resolve(json)
      } catch (error) {
        reject(new Error('无效的JSON文件'))
      }
    }
    
    reader.onerror = () => {
      reject(new Error('文件读取失败'))
    }
    
    reader.readAsText(file)
  })
}
