/**
 * Document service for API calls
 */
import axios from 'axios'
import type {
  DocumentTemplate,
  DocumentGenerateRequest,
  DocumentUpdateRequest,
  DocumentExportRequest,
  Document,
  DocumentExportResponse
} from '../types/document'

const API_BASE_URL = 'http://localhost:8000'

/**
 * Get all available document templates
 */
export const getDocumentTemplates = async (): Promise<DocumentTemplate[]> => {
  const response = await axios.get(`${API_BASE_URL}/api/documents/templates`)
  return response.data
}

/**
 * Generate a new document
 */
export const generateDocument = async (
  request: DocumentGenerateRequest
): Promise<Document> => {
  const response = await axios.post(`${API_BASE_URL}/api/documents/generate`, request)
  return response.data
}

/**
 * Get a document by ID
 */
export const getDocument = async (documentId: string): Promise<Document> => {
  const response = await axios.get(`${API_BASE_URL}/api/documents/${documentId}`)
  return response.data
}

/**
 * Get all documents for a project
 */
export const getProjectDocuments = async (projectId: string): Promise<Document[]> => {
  const response = await axios.get(`${API_BASE_URL}/api/documents/project/${projectId}`)
  return response.data
}

/**
 * Update a document
 */
export const updateDocument = async (
  documentId: string,
  request: DocumentUpdateRequest
): Promise<Document> => {
  const response = await axios.put(`${API_BASE_URL}/api/documents/${documentId}`, request)
  return response.data
}

/**
 * Delete a document
 */
export const deleteDocument = async (documentId: string): Promise<void> => {
  await axios.delete(`${API_BASE_URL}/api/documents/${documentId}`)
}

/**
 * Export a document
 */
export const exportDocument = async (
  documentId: string,
  request: DocumentExportRequest
): Promise<DocumentExportResponse> => {
  const response = await axios.post(
    `${API_BASE_URL}/api/documents/${documentId}/export`,
    request
  )
  return response.data
}
