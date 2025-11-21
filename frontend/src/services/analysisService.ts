/**
 * Analysis API service
 */
import axios from 'axios'
import type {
  AnalysisResponse,
  MarketTrendsRequest,
  CompetitorAnalysisRequest,
  ConsumerInsightsRequest,
  IngredientAnalysisRequest
} from '../types/analysis'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  },
  timeout: 95000 // 95 seconds (slightly more than backend timeout)
})

export const analyzeMarketTrends = async (
  request: MarketTrendsRequest
): Promise<AnalysisResponse> => {
  const response = await api.post<AnalysisResponse>('/api/analysis/market-trends', request)
  return response.data
}

export const analyzeCompetitor = async (
  request: CompetitorAnalysisRequest
): Promise<AnalysisResponse> => {
  const response = await api.post<AnalysisResponse>('/api/analysis/competitor', request)
  return response.data
}

export const analyzeConsumerInsights = async (
  request: ConsumerInsightsRequest
): Promise<AnalysisResponse> => {
  const response = await api.post<AnalysisResponse>('/api/analysis/consumer-insights', request)
  return response.data
}

export const analyzeIngredient = async (
  request: IngredientAnalysisRequest
): Promise<AnalysisResponse> => {
  const response = await api.post<AnalysisResponse>('/api/analysis/ingredient', request)
  return response.data
}
