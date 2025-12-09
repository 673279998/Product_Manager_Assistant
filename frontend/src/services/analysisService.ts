/**
 * Analysis API service
 */
import apiClient from '../lib/apiClient'
import type {
  AnalysisResponse,
  MarketTrendsRequest,
  CompetitorAnalysisRequest,
  ConsumerInsightsRequest,
  IngredientAnalysisRequest
} from '../types/analysis'

export const analyzeMarketTrends = async (
  request: MarketTrendsRequest
): Promise<AnalysisResponse> => {
  const response = await apiClient.post<AnalysisResponse>('/api/analysis/market-trends', request)
  return response.data
}

export const analyzeCompetitor = async (
  request: CompetitorAnalysisRequest
): Promise<AnalysisResponse> => {
  const response = await apiClient.post<AnalysisResponse>('/api/analysis/competitor-analysis', request)
  return response.data
}

export const analyzeConsumerInsights = async (
  request: ConsumerInsightsRequest
): Promise<AnalysisResponse> => {
  const response = await apiClient.post<AnalysisResponse>('/api/analysis/consumer-insights', request)
  return response.data
}

export const analyzeIngredient = async (
  request: IngredientAnalysisRequest
): Promise<AnalysisResponse> => {
  const response = await apiClient.post<AnalysisResponse>('/api/analysis/ingredient-analysis', request)
  return response.data
}
