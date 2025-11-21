/**
 * Configuration API service
 */
import axios from 'axios'
import type {
  LLMProvidersListResponse,
  LLMProviderConfig,
  LLMProviderValidateRequest,
  LLMProviderValidateResponse,
  SearchProvidersListResponse,
  SearchProviderConfig,
  MCPServersListResponse,
  MCPServersConfig,
  MCPToolsListResponse,
  MCPServerTestResponse,
  SuccessResponse
} from '../types/config'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

// ============================================================================
// LLM Provider API
// ============================================================================

export const getLLMProviders = async (): Promise<LLMProvidersListResponse> => {
  const response = await api.get<LLMProvidersListResponse>('/api/config/llm')
  return response.data
}

export const addLLMProvider = async (config: LLMProviderConfig): Promise<SuccessResponse> => {
  const response = await api.post<SuccessResponse>('/api/config/llm', config)
  return response.data
}

export const updateLLMProvider = async (
  providerName: string,
  config: Partial<Omit<LLMProviderConfig, 'provider_name'>>
): Promise<SuccessResponse> => {
  const response = await api.put<SuccessResponse>(`/api/config/llm/${providerName}`, config)
  return response.data
}

export const deleteLLMProvider = async (providerName: string): Promise<SuccessResponse> => {
  const response = await api.delete<SuccessResponse>(`/api/config/llm/${providerName}`)
  return response.data
}

export const setDefaultLLMProvider = async (providerName: string): Promise<SuccessResponse> => {
  const response = await api.post<SuccessResponse>('/api/config/llm/default', {
    provider_name: providerName
  })
  return response.data
}

export const validateLLMProvider = async (
  request: LLMProviderValidateRequest
): Promise<LLMProviderValidateResponse> => {
  const response = await api.post<LLMProviderValidateResponse>('/api/config/llm/validate', request)
  return response.data
}

// ============================================================================
// Search Provider API
// ============================================================================

export const getSearchProviders = async (): Promise<SearchProvidersListResponse> => {
  const response = await api.get<SearchProvidersListResponse>('/api/config/search')
  return response.data
}

export const updateSearchProvider = async (config: SearchProviderConfig): Promise<SuccessResponse> => {
  const response = await api.post<SuccessResponse>('/api/config/search', config)
  return response.data
}

// ============================================================================
// MCP Server API
// ============================================================================

export const getMCPServers = async (): Promise<MCPServersListResponse> => {
  const response = await api.get<MCPServersListResponse>('/api/config/mcp')
  return response.data
}

export const updateMCPServers = async (config: MCPServersConfig): Promise<SuccessResponse> => {
  const response = await api.post<SuccessResponse>('/api/config/mcp', config)
  return response.data
}

export const getMCPTools = async (): Promise<MCPToolsListResponse> => {
  const response = await api.get<MCPToolsListResponse>('/api/config/mcp/tools')
  return response.data
}

export const testMCPServer = async (serverName: string): Promise<MCPServerTestResponse> => {
  const response = await api.post<MCPServerTestResponse>('/api/config/mcp/test', {
    server_name: serverName
  })
  return response.data
}
