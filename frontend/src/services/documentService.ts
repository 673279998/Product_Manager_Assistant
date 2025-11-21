/**
 * Document service for API calls
 */
import apiClient from '../lib/apiClient'
import type {
  DocumentTemplate,
  DocumentGenerateRequest,
  DocumentUpdateRequest,
  DocumentExportRequest,
  Document,
  DocumentExportResponse
} from '../types/document'

/**
 * Get all available document templates
 */
export const getDocumentTemplates = async (): Promise<DocumentTemplate[]> => {
  const response = await apiClient.get('/api/documents/templates')
  return response.data
}

/**
 * Generate a new document
 */
export const generateDocument = async (
  request: DocumentGenerateRequest
): Promise<Document> => {
  const response = await apiClient.post('/api/documents/generate', request)
  return response.data
}

/**
 * Get a document by ID
 */
export const getDocument = async (documentId: string): Promise<Document> => {
  const response = await apiClient.get(`/api/documents/${documentId}`)
  return response.data
}

/**
 * Get all documents for a project
 */
export const getProjectDocuments = async (projectId: string): Promise<Document[]> => {
  const response = await apiClient.get(`/api/documents/project/${projectId}`)
  return response.data
}

/**
 * Update a document
 */
export const updateDocument = async (
  documentId: string,
  request: DocumentUpdateRequest
): Promise<Document> => {
  const response = await apiClient.put(`/api/documents/${documentId}`, request)
  return response.data
}

/**
 * Delete a document
 */
export const deleteDocument = async (documentId: string): Promise<void> => {
  await apiClient.delete(`/api/documents/${documentId}`)
}

/**
 * Export a document
 */
export const exportDocument = async (
  documentId: string,
  request: DocumentExportRequest
): Promise<DocumentExportResponse> => {
  const response = await apiClient.post(
    `/api/documents/${documentId}/export`,
    request
  )
  return response.data
}
