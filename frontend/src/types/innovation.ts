/**
 * Innovation types
 */

export interface InnovationSuggestion {
  id?: string
  title: string
  description: string
  features: string[]
  target_audience: string
  selling_points: string[]
  challenges: string[]
  rating?: number
  notes?: string
  created_at?: string
}

export interface InnovationGenerateRequest {
  category: string
  target_market: string
  constraints?: string[]
  llm_provider: string
  project_id?: string
  num_suggestions?: number
}

export interface InnovationGenerateResponse {
  suggestions: InnovationSuggestion[]
  created_at: string
}

export interface InnovationRateRequest {
  rating: number
  notes?: string
}

export interface InnovationRateResponse {
  id: string
  rating: number
  notes?: string
  updated_at: string
}

export interface InnovationResponse {
  id: string
  project_id?: string
  title: string
  description: string
  features: string[]
  rating?: number
  notes?: string
  created_at: string
}

export interface InnovationListResponse {
  innovations: InnovationResponse[]
  total: number
}
