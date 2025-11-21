/**
 * History service - API calls for history management
 */
import apiClient from '../lib/apiClient'
import type {
  History,
  HistoryCreate,
  HistoryListResponse,
} from '../types/history'

/**
 * Get all history records with optional filters
 */
export const getAllHistory = async (params?: {
  action_type?: string
  search?: string
  limit?: number
}): Promise<HistoryListResponse> => {
  const response = await apiClient.get<HistoryListResponse>(
    '/api/history',
    { params }
  )
  return response.data
}

/**
 * Create a new history record
 */
export const createHistoryRecord = async (
  history: HistoryCreate
): Promise<History> => {
  const response = await apiClient.post<History>(
    '/api/history',
    history
  )
  return response.data
}

/**
 * Delete a history record
 */
export const deleteHistoryRecord = async (historyId: string): Promise<void> => {
  await apiClient.delete(`/api/history/${historyId}`)
}
