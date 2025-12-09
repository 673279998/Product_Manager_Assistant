import { QueryClient } from '@tanstack/react-query';
import { isRetryableError, isCancelledError } from '../utils/errorHandler';

/**
 * Optimized React Query client with performance-focused caching strategy
 * 
 * Cache Strategy:
 * - Projects: 10 minutes stale time (rarely change)
 * - Analysis results: 5 minutes stale time (moderate change)
 * - Config: 15 minutes stale time (rarely change)
 * - History: 2 minutes stale time (frequently updated)
 */
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      // Default stale time: 5 minutes
      staleTime: 5 * 60 * 1000,
      // Cache time: 10 minutes (data kept in cache after becoming stale)
      gcTime: 10 * 60 * 1000,
      // Retry failed requests based on error type
      retry: (failureCount, error) => {
        // Don't retry cancelled requests
        if (isCancelledError(error)) return false;
        // Don't retry more than 2 times
        if (failureCount >= 2) return false;
        // Only retry if error is retryable
        return isRetryableError(error);
      },
      // Refetch on window focus (disabled for better performance)
      refetchOnWindowFocus: false,
      // Refetch on reconnect
      refetchOnReconnect: true,
      // Refetch on mount only if data is stale
      refetchOnMount: true,
      // Network mode
      networkMode: 'online' as const,
    },
    mutations: {
      // Retry failed mutations based on error type
      retry: (failureCount, error) => {
        // Don't retry cancelled requests
        if (isCancelledError(error)) return false;
        // Don't retry more than 1 time for mutations
        if (failureCount >= 1) return false;
        // Only retry if error is retryable
        return isRetryableError(error);
      },
      // Network mode
      networkMode: 'online' as const,
    },
  },
});

/**
 * Query key factory for consistent cache keys
 * Helps with cache invalidation and prefetching
 */
export const queryKeys = {
  // Projects
  projects: ['projects'] as const,
  project: (id: string) => ['projects', id] as const,
  
  // Analysis
  analyses: ['analyses'] as const,
  analysis: (id: string) => ['analyses', id] as const,
  marketTrends: (query: string) => ['analyses', 'market-trends', query] as const,
  competitor: (name: string) => ['analyses', 'competitor', name] as const,
  consumerInsights: (audience: string) => ['analyses', 'consumer-insights', audience] as const,
  ingredient: (name: string) => ['analyses', 'ingredient', name] as const,
  
  // Innovation
  innovations: ['innovations'] as const,
  innovation: (id: string) => ['innovations', id] as const,
  
  // Documents
  documents: ['documents'] as const,
  document: (id: string) => ['documents', id] as const,
  templates: ['documents', 'templates'] as const,
  
  // History & Favorites
  history: ['history'] as const,
  favorites: ['favorites'] as const,
  favoriteFolders: ['favorites', 'folders'] as const,
  
  // Config
  config: ['config'] as const,
  llmProviders: ['config', 'llm'] as const,
  mcpServers: ['config', 'mcp'] as const,
  mcpTools: ['config', 'mcp', 'tools'] as const,
  searchProviders: ['config', 'search'] as const,
} as const;

/**
 * Cache time configurations for different data types
 */
export const cacheConfig = {
  // Rarely changing data
  static: {
    staleTime: 15 * 60 * 1000, // 15 minutes
    gcTime: 30 * 60 * 1000, // 30 minutes
  },
  // Moderately changing data
  moderate: {
    staleTime: 5 * 60 * 1000, // 5 minutes
    gcTime: 10 * 60 * 1000, // 10 minutes
  },
  // Frequently changing data
  dynamic: {
    staleTime: 2 * 60 * 1000, // 2 minutes
    gcTime: 5 * 60 * 1000, // 5 minutes
  },
  // Real-time data (minimal caching)
  realtime: {
    staleTime: 0, // Always stale
    gcTime: 1 * 60 * 1000, // 1 minute
  },
} as const;
