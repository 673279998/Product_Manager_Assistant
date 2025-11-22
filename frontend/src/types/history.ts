/**
 * History types
 */

export interface History {
  id: string
  action_type: string
  query: string | null
  result_id: string | null
  result_data: string | null
  created_at: string
}

export interface HistoryCreate {
  action_type: string
  query?: string | null
  result_id?: string | null
  result_data?: string | null
}

export interface HistoryListResponse {
  history: History[]
  total: number
}
