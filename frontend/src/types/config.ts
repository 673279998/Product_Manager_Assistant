/**
 * Configuration types for LLM providers, search providers, and MCP servers
 */

export interface LLMProvider {
  provider_name: string
  base_url: string
  model: string
  api_type: 'openai' | 'anthropic'
  enabled: boolean
  has_api_key: boolean
  api_key_masked: string
}

export interface LLMProviderConfig {
  provider_name: string
  api_key: string
  base_url: string
  model: string
  api_type: 'openai' | 'anthropic'
  enabled: boolean
}

export interface LLMProvidersListResponse {
  providers: LLMProvider[]
  default_provider: string | null
}

export interface LLMProviderValidateRequest {
  provider_name: string
  api_key: string
  base_url: string
  model: string
  api_type: 'openai' | 'anthropic'
}

export interface LLMProviderValidateResponse {
  valid: boolean
  message: string
  error?: string
}

export interface SearchProvider {
  provider_name: string
  enabled: boolean
  has_api_key: boolean
  api_key_masked: string
}

export interface SearchProvidersListResponse {
  providers: SearchProvider[]
  default_search_provider: string
}

export interface SearchProviderConfig {
  provider_name: 'serpapi' | 'tavily'
  api_key: string
  enabled: boolean
}

export interface MCPServerConfig {
  command: 'uvx' | 'npx'
  args: string[]
  env?: Record<string, string>
  values?: Record<string, any>
}

export interface MCPServer {
  server_name: string
  command: string
  args: string[]
  status: 'connected' | 'disconnected' | 'failed' | 'timeout' | 'unknown'
}

export interface MCPServersListResponse {
  servers: MCPServer[]
}

export interface MCPServersConfig {
  mcpServers: Record<string, MCPServerConfig>
}

export interface MCPToolInfo {
  server: string
  name: string
  description: string
  inputSchema: Record<string, any>
}

export interface MCPToolsListResponse {
  tools: MCPToolInfo[]
}

export interface MCPServerTestResponse {
  success: boolean
  message: string
  tools_count?: number
  error?: string
}

export interface SuccessResponse {
  success: boolean
  message: string
  error?: string
}
