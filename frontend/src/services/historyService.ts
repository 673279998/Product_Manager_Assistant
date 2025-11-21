/**
 * History service - API calls for history management
 */
import axios from 'axios'
import type {
  History,
  HistoryCreate,
  HistoryListResponse,
} from '../types/history'

const API_BASE_URL = 'http://localhost:8000'

/**
 * Get all history records with optional filters
 */
export const getAllHistory = async (params?: {
  action_type?: string
  search?: string
  limit?: number
}): Promise<HistoryListResponse> => {
  const response = await axios.get<HistoryListResponse>(
    `${API_BASE_URL}/api/history`,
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
  const response = await axios.post<History>(
    `${API_BASE_URL}/api/history`,
    history
  )
  return response.data
}

/**
 * Delete a history record
 */
export const deleteHistoryRecord = async (historyId: string): Promise<void> => {
  await axios.delete(`${API_BASE_URL}/api/history/${historyId}`)
}
