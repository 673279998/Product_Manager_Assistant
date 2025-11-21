import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import * as configService from '../services/configService';
import { 
  LLMProviderConfig,
  SearchProviderConfig,
  MCPServersConfig,
  LLMProviderValidateRequest,
} from '../types/config';
import { useConfigStore } from '../stores';

// LLM Provider hooks
export const useLLMProviders = () => {
  const setLLMProviders = useConfigStore((state) => state.setLLMProviders);
  
  return useQuery({
    queryKey: ['config', 'llm'],
    queryFn: async () => {
      const response = await configService.getLLMProviders();
      setLLMProviders(response.providers);
      return response;
    },
  });
};

export const useAddLLMProvider = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: LLMProviderConfig) => configService.addLLMProvider(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['config', 'llm'] });
    },
  });
};

export const useUpdateLLMProvider = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ name, data }: { name: string; data: Partial<Omit<LLMProviderConfig, 'provider_name'>> }) =>
      configService.updateLLMProvider(name, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['config', 'llm'] });
    },
  });
};

export const useValidateLLMProvider = () => {
  return useMutation({
    mutationFn: (data: LLMProviderValidateRequest) => configService.validateLLMProvider(data),
  });
};

// Search Provider hooks
export const useSearchProviders = () => {
  const setSearchProviders = useConfigStore((state) => state.setSearchProviders);
  
  return useQuery({
    queryKey: ['config', 'search'],
    queryFn: async () => {
      const response = await configService.getSearchProviders();
      setSearchProviders(response.providers);
      return response;
    },
  });
};

export const useUpdateSearchProvider = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: SearchProviderConfig) => configService.updateSearchProvider(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['config', 'search'] });
    },
  });
};

// MCP Server hooks
export const useMCPServers = () => {
  const setMCPServers = useConfigStore((state) => state.setMCPServers);
  
  return useQuery({
    queryKey: ['config', 'mcp'],
    queryFn: async () => {
      const response = await configService.getMCPServers();
      // Convert array to record for store
      const serversRecord = response.servers.reduce((acc, server) => {
        acc[server.server_name] = server;
        return acc;
      }, {} as Record<string, any>);
      setMCPServers(serversRecord);
      return response;
    },
  });
};

export const useUpdateMCPServers = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (config: MCPServersConfig) => configService.updateMCPServers(config),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['config', 'mcp'] });
    },
  });
};

export const useMCPTools = () => {
  return useQuery({
    queryKey: ['config', 'mcp', 'tools'],
    queryFn: configService.getMCPTools,
  });
};
