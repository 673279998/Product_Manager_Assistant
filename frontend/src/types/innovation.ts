/**
 * Innovation types
 */

export interface InnovationGenerateRequest {
  product_category: string
  target_market: string
  innovation_type: string
  constraints?: string[]
  inspiration_sources?: string[]
  innovation_depth?: string
  llm_provider: string
  user_id?: string
}

export interface InnovationGenerateResponse {
  success: boolean
  innovation_id?: string
  title?: string
  description?: string
  features: string[]
  market_potential?: string
  feasibility_score?: number
  innovation_score?: number
  target_audience?: string
  estimated_timeline?: string
  required_resources: string[]
  competitive_advantages: string[]
  next_steps: string[]
  supporting_data: Record<string, any>
}

export interface InnovationRateRequest {
  innovation_id: string
  innovation_content: Record<string, any>
  evaluation_criteria?: string[]
  market_context?: string
}

export interface InnovationRateResponse {
  innovation_id: string
  rating_score: number
  detailed_ratings: Record<string, number>
  analysis: string
  suggestions: string[]
}

export interface InnovationResponse {
  id: string
  title: string
  description: string
  features: string[]
  created_at: string
}

export interface InnovationListResponse {
  innovations: InnovationResponse[]
  total: number
}

// Deprecated/Legacy types (kept for temporary compatibility if needed)
export interface InnovationSuggestion {
  id?: string
  title: string
  description: string
  features: string[]
  target_audience?: string
  rating?: number
  notes?: string
  created_at?: string
  // Mapping new fields to old structure where possible
  market_potential?: string
  feasibility_score?: number
  innovation_score?: number
  // Legacy fields for UI compatibility
  selling_points?: string[]
  challenges?: string[]
  supporting_data?: Record<string, any>
}
