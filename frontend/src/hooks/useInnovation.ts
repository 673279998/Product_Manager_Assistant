import { useMutation, useQueryClient } from '@tanstack/react-query';
import * as innovationService from '../services/innovationService';
import { InnovationGenerateRequest, InnovationRateRequest } from '../types/innovation';

export const useGenerateInnovation = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: InnovationGenerateRequest) => innovationService.generateInnovations(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['history'] });
    },
  });
};

export const useRateInnovation = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: InnovationRateRequest }) =>
      innovationService.rateInnovation(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['history'] });
    },
  });
};
