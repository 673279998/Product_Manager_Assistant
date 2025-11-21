/**
 * Project types
 */

export interface Project {
  id: string
  name: string
  category?: string
  target_market?: string
  description?: string
  status: string
  created_at: string
  updated_at: string
}

export interface ProjectCreate {
  name: string
  category?: string
  target_market?: string
  description?: string
  status?: string
}

export interface ProjectUpdate {
  name?: string
  category?: string
  target_market?: string
  description?: string
  status?: string
}

export interface ProjectListResponse {
  projects: Project[]
  total: number
}

export interface ProjectDeleteResponse {
  success: boolean
  message: string
  deleted_id: string
}
