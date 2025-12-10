"""
Pydantic schemas for configuration management
"""
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field, field_validator


class LLMProviderConfig(BaseModel):
    """Schema for LLM provider configuration"""
    provider_name: str = Field(..., description="Name of the LLM provider")
    api_key: str = Field(..., description="API key for the provider")
    base_url: str = Field(..., description="Base URL for the API")
    model: str = Field(..., description="Model name to use")
    api_type: str = Field(..., description="API type: 'openai' or 'anthropic'")
    enabled: bool = Field(default=True, description="Whether the provider is enabled")
    
    @field_validator('api_type')
    @classmethod
    def validate_api_type(cls, v):
        if v not in ['openai', 'anthropic']:
            raise ValueError("api_type must be 'openai' or 'anthropic'")
        return v
    
    @field_validator('provider_name')
    @classmethod
    def validate_provider_name(cls, v):
        if not v or not v.strip():
            raise ValueError("provider_name cannot be empty")
        return v.strip()
    
    @field_validator('api_key')
    @classmethod
    def validate_api_key(cls, v):
        if not v or not v.strip():
            raise ValueError("api_key cannot be empty")
        return v.strip()
    
    @field_validator('model')
    @classmethod
    def validate_model(cls, v):
        if not v or not v.strip():
            raise ValueError("model cannot be empty")
        return v.strip()


class LLMProviderUpdate(BaseModel):
    """Schema for updating LLM provider configuration"""
    api_key: Optional[str] = Field(None, description="API key for the provider")
    base_url: Optional[str] = Field(None, description="Base URL for the API")
    model: Optional[str] = Field(None, description="Model name to use")
    api_type: Optional[str] = Field(None, description="API type: 'openai' or 'anthropic'")
    enabled: Optional[bool] = Field(None, description="Whether the provider is enabled")
    
    @field_validator('api_type')
    @classmethod
    def validate_api_type(cls, v):
        if v is not None and v not in ['openai', 'anthropic']:
            raise ValueError("api_type must be 'openai' or 'anthropic'")
        return v


class LLMProviderResponse(BaseModel):
    """Schema for LLM provider response"""
    provider_name: str
    base_url: str
    model: str
    api_type: str
    enabled: bool
    has_api_key: bool = Field(..., description="Whether API key is configured (not the actual key)")
    api_key_masked: str = Field(default="", description="Masked API key for display")


class LLMProvidersListResponse(BaseModel):
    """Schema for listing all LLM providers"""
    providers: List[LLMProviderResponse]
    default_provider: Optional[str] = None


class LLMProviderValidateRequest(BaseModel):
    """Schema for validating LLM provider API key"""
    provider_name: str = Field(..., description="Name of the provider to validate")
    api_key: str = Field(..., description="API key to validate")
    base_url: str = Field(..., description="Base URL for the API")
    model: str = Field(..., description="Model name to use")
    api_type: str = Field(..., description="API type: 'openai' or 'anthropic'")
    
    @field_validator('api_type')
    @classmethod
    def validate_api_type(cls, v):
        if v not in ['openai', 'anthropic']:
            raise ValueError("api_type must be 'openai' or 'anthropic'")
        return v


class LLMProviderValidateResponse(BaseModel):
    """Schema for validation response"""
    valid: bool
    message: str
    error: Optional[str] = None


class SetDefaultProviderRequest(BaseModel):
    """Schema for setting default provider"""
    provider_name: str = Field(..., description="Name of the provider to set as default")


class SearchProviderConfig(BaseModel):
    """Schema for search provider configuration"""
    provider_name: str = Field(..., description="Name of the search provider (serpapi or tavily)")
    api_key: str = Field(..., description="API key for the search provider")
    enabled: bool = Field(default=True, description="Whether the provider is enabled")
    
    @field_validator('provider_name')
    @classmethod
    def validate_provider_name(cls, v):
        if v not in ['serpapi', 'tavily']:
            raise ValueError("provider_name must be 'serpapi' or 'tavily'")
        return v


class SearchProviderResponse(BaseModel):
    """Schema for search provider response"""
    provider_name: str
    enabled: bool
    has_api_key: bool
    api_key_masked: str = Field(default="", description="Masked API key for display")


class SearchProvidersListResponse(BaseModel):
    """Schema for listing search providers"""
    providers: List[SearchProviderResponse]
    default_search_provider: str


class MCPServerConfig(BaseModel):
    """Schema for MCP server configuration"""
    command: str = Field(..., description="Command to run (e.g., python, node, npx, uvx, bash, etc.)")
    args: List[str] = Field(..., description="Command arguments")
    env: Optional[Dict[str, str]] = Field(default_factory=dict, description="Environment variables")
    values: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional values")
    
    @field_validator('command')
    @classmethod
    def validate_command(cls, v):
        # Common valid commands for MCP servers
        valid_commands = ['python', 'node', 'npx', 'uvx', 'bash', 'sh', 'cmd', 'powershell']
        if v not in valid_commands:
            raise ValueError(f"command must be one of: {', '.join(valid_commands)}")
        return v


class MCPServersConfig(BaseModel):
    """Schema for MCP servers configuration"""
    mcpServers: Dict[str, MCPServerConfig] = Field(..., description="Dictionary of MCP server configurations")


class MCPServerResponse(BaseModel):
    """Schema for MCP server response"""
    server_name: str
    command: Optional[str] = None
    args: Optional[List[str]] = None
    status: str = Field(..., description="Connection status: connected, disconnected, failed, timeout, unknown")
    tools: Optional[List[Dict[str, Any]]] = None
    tool_count: Optional[int] = None
    error: Optional[str] = None


class MCPServersListResponse(BaseModel):
    """Schema for listing MCP servers"""
    servers: List[MCPServerResponse]
    total_count: Optional[int] = None
    langchain_features: Optional[List[str]] = None


class MCPToolInfo(BaseModel):
    """Schema for MCP tool information"""
    server: str
    name: str
    description: str
    inputSchema: Dict[str, Any]


class MCPToolsListResponse(BaseModel):
    """Schema for listing MCP tools"""
    tools: List[MCPToolInfo]


class MCPServerTestRequest(BaseModel):
    """Schema for testing MCP server connection"""
    server_name: str = Field(..., description="Name of the MCP server to test")


class MCPServerTestResponse(BaseModel):
    """Schema for MCP server test response"""
    success: bool
    message: str
    tools_count: Optional[int] = None
    error: Optional[str] = None


class SuccessResponse(BaseModel):
    """Generic success response"""
    success: bool
    message: str


class ErrorResponse(BaseModel):
    """Generic error response"""
    success: bool = False
    error: str
    detail: Optional[str] = None
