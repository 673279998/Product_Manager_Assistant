import { useQuery } from '@tanstack/react-query';
import * as historyService from '../services/historyService';

export const useHistory = (filters?: {
  action_type?: string;
  start_date?: string;
  end_date?: string;
  limit?: number;
}) => {
  return useQuery({
    queryKey: ['history', filters],
    queryFn: () => historyService.getHistory(filters),
  });
};
