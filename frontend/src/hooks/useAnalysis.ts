import { useMutation, useQueryClient } from '@tanstack/react-query';
import * as analysisService from '../services/analysisService';
import {
  MarketTrendsRequest,
  CompetitorAnalysisRequest,
  ConsumerInsightsRequest,
  IngredientAnalysisRequest,
} from '../types/analysis';

export const useMarketTrendsAnalysis = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: MarketTrendsRequest) => analysisService.analyzeMarketTrends(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['history'] });
    },
  });
};

export const useCompetitorAnalysis = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: CompetitorAnalysisRequest) => analysisService.analyzeCompetitor(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['history'] });
    },
  });
};

export const useConsumerInsightsAnalysis = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: ConsumerInsightsRequest) => analysisService.analyzeConsumerInsights(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['history'] });
    },
  });
};

export const useIngredientAnalysis = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: IngredientAnalysisRequest) => analysisService.analyzeIngredient(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['history'] });
    },
  });
};
