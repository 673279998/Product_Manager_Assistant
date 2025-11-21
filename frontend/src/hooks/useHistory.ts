import { useQuery } from '@tanstack/react-query';
import * as historyService from '../services/historyService';

export const useHistory = (filters?: {
  action_type?: string;
  search?: string;
  limit?: number;
}) => {
  return useQuery({
    queryKey: ['history', filters],
    queryFn: () => historyService.getAllHistory(filters),
  });
};
