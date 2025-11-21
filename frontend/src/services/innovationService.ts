/**
 * Innovation Service - API calls for innovation features
 */
import apiClient from '../lib/apiClient'
import type {
  InnovationGenerateRequest,
  InnovationGenerateResponse,
  InnovationRateRequest,
  InnovationRateResponse,
  InnovationResponse,
  InnovationListResponse
} from '../types/innovation'

/**
 * Generate innovation suggestions
 */
export const generateInnovations = async (
  request: InnovationGenerateRequest
): Promise<InnovationGenerateResponse> => {
  const response = await apiClient.post<InnovationGenerateResponse>(
    '/api/innovation/generate',
    request
  )
  return response.data
}

/**
 * Rate an innovation suggestion
 */
export const rateInnovation = async (
  innovationId: string,
  request: InnovationRateRequest
): Promise<InnovationRateResponse> => {
  const response = await apiClient.post<InnovationRateResponse>(
    `/api/innovation/${innovationId}/rate`,
    request
  )
  return response.data
}

/**
 * Get a single innovation by ID
 */
export const getInnovation = async (
  innovationId: string
): Promise<InnovationResponse> => {
  const response = await apiClient.get<InnovationResponse>(
    `/api/innovation/${innovationId}`
  )
  return response.data
}

/**
 * List innovations, optionally filtered by project
 */
export const listInnovations = async (
  projectId?: string,
  limit: number = 100,
  offset: number = 0
): Promise<InnovationListResponse> => {
  const params = new URLSearchParams()
  if (projectId) params.append('project_id', projectId)
  params.append('limit', limit.toString())
  params.append('offset', offset.toString())

  const response = await apiClient.get<InnovationListResponse>(
    `/api/innovation?${params.toString()}`
  )
  return response.data
}
