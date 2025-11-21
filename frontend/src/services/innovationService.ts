/**
 * Innovation Service - API calls for innovation features
 */
import axios from 'axios'
import type {
  InnovationGenerateRequest,
  InnovationGenerateResponse,
  InnovationRateRequest,
  InnovationRateResponse,
  InnovationResponse,
  InnovationListResponse
} from '../types/innovation'

const API_BASE_URL = 'http://localhost:8000'

/**
 * Generate innovation suggestions
 */
export const generateInnovations = async (
  request: InnovationGenerateRequest
): Promise<InnovationGenerateResponse> => {
  const response = await axios.post<InnovationGenerateResponse>(
    `${API_BASE_URL}/api/innovation/generate`,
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
  const response = await axios.post<InnovationRateResponse>(
    `${API_BASE_URL}/api/innovation/${innovationId}/rate`,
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
  const response = await axios.get<InnovationResponse>(
    `${API_BASE_URL}/api/innovation/${innovationId}`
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

  const response = await axios.get<InnovationListResponse>(
    `${API_BASE_URL}/api/innovation?${params.toString()}`
  )
  return response.data
}
