import React, { useState, useEffect } from 'react'
import { Button } from '../components/Button'
import { LLMProviderForm } from '../components/LLMProviderForm'
import { LLMProviderList } from '../components/LLMProviderList'
import { MCPServerForm } from '../components/MCPServerForm'
import { MCPServerList } from '../components/MCPServerList'
import { ConfirmModal } from '../components/Modal'
import { ImportPreviewModal } from '../components/ImportPreviewModal'
import { useToast } from '../components/Toast'
import { Loading } from '../components/Loading'
  import {
  getLLMProviders,
  addLLMProvider,
  updateLLMProvider,
  deleteLLMProvider,
  setDefaultLLMProvider,
  validateLLMProvider,
  getSearchProviders,
  updateSearchProvider,
  testSearchProvider,
  getMCPServers,
  updateMCPServers,
  getMCPTools,
  testMCPServer
} from '../services/configService'
import {
  downloadProjectExport,
  downloadAllProjectsExport,
  validateImportData,
  importProject,
  readJSONFile
} from '../services/exportImportService'
import { getAllProjects } from '../services/projectService'
import type {
  LLMProvider,
  LLMProviderConfig,
  MCPServer,
  MCPServerConfig,
  MCPToolInfo
} from '../types/config'
import type {
  ImportPreview,
  ImportValidationError,
  ProjectExport
} from '../services/exportImportService'
import type { Project } from '../types/project'

type TabType = 'llm' | 'mcp' | 'search' | 'data'

export const SettingsPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState<TabType>('llm')
  const [loading, setLoading] = useState(true)
  const toast = useToast()

  // LLM Provider state
  const [llmProviders, setLlmProviders] = useState<LLMProvider[]>([])
  const [defaultProvider, setDefaultProvider] = useState<string | null>(null)
  const [showLLMForm, setShowLLMForm] = useState(false)
  const [editingLLMProvider, setEditingLLMProvider] = useState<LLMProvider | null>(null)
  const [deletingLLMProvider, setDeletingLLMProvider] = useState<string | null>(null)

  // MCP Server state
  const [mcpServers, setMcpServers] = useState<MCPServer[]>([])
  const [mcpTools, setMcpTools] = useState<MCPToolInfo[]>([])
  const [showMCPForm, setShowMCPForm] = useState(false)
  const [editingMCPServer, setEditingMCPServer] = useState<{ name: string; config: MCPServerConfig } | null>(null)
  const [deletingMCPServer, setDeletingMCPServer] = useState<string | null>(null)

  // Search Provider state
  const [searchProviders, setSearchProviders] = useState<{
    serpapi: { api_key: string; enabled: boolean; has_api_key: boolean }
    tavily: { api_key: string; enabled: boolean; has_api_key: boolean }
  }>({
    serpapi: { api_key: '', enabled: false, has_api_key: false },
    tavily: { api_key: '', enabled: false, has_api_key: false }
  })
  const [loadingSearchTest, setLoadingSearchTest] = useState(false)
  const [updatingSearchProviders, setUpdatingSearchProviders] = useState(false)
  const [showSearchApiKeys, setShowSearchApiKeys] = useState<{
    serpapi: boolean
    tavily: boolean
  }>({
    serpapi: false,
    tavily: false
  })
  const [selectedProjectId, setSelectedProjectId] = useState<string>('')
  const [projects, setProjects] = useState<Project[]>([])
  const [exportingProject, setExportingProject] = useState(false)
  const [exportingAll, setExportingAll] = useState(false)
  const [importFile, setImportFile] = useState<File | null>(null)
  const [importPreview, setImportPreview] = useState<ImportPreview | undefined>()
  const [importErrors, setImportErrors] = useState<ImportValidationError[]>([])
  const [showImportPreview, setShowImportPreview] = useState(false)
  const [importing, setImporting] = useState(false)
  const [importData, setImportData] = useState<ProjectExport | null>(null)
  const [projectExists, setProjectExists] = useState(false)

  // Load data
  useEffect(() => {
    loadData()
  }, [activeTab])

  const loadData = async () => {
    setLoading(true)
    try {
      if (activeTab === 'llm') {
        const data = await getLLMProviders()
        setLlmProviders(data.providers)
        setDefaultProvider(data.default_provider)
      } else if (activeTab === 'mcp') {
        const [serversData, toolsData] = await Promise.all([
          getMCPServers(),
          getMCPTools().catch(() => ({ tools: [] })) // Gracefully handle if MCP not available
        ])
        setMcpServers(serversData.servers)
        setMcpTools(toolsData.tools)
      } else if (activeTab === 'search') {
        const searchData = await getSearchProviders()
        
        // Initialize search providers with current values
        const providers = {
          serpapi: { 
            api_key: '', 
            enabled: false,
            has_api_key: false
          },
          tavily: { 
            api_key: '', 
            enabled: false,
            has_api_key: false
          }
        }
        
        // Update with server data
        for (const provider of searchData.providers) {
          const providerName = provider.provider_name as 'serpapi' | 'tavily'
          if (providers[providerName]) {
            providers[providerName].enabled = provider.enabled
            providers[providerName].has_api_key = provider.has_api_key
            // Show masked API key if configured
            providers[providerName].api_key = provider.api_key_masked || ''
          }
        }
        
        setSearchProviders(providers)
      } else if (activeTab === 'data') {
        const response = await getAllProjects()
        setProjects(response.projects)
        if (response.projects.length > 0 && !selectedProjectId) {
          setSelectedProjectId(response.projects[0].id)
        }
      }
    } catch (error: any) {
      toast.error(error) // Pass error object directly
    } finally {
      setLoading(false)
    }
  }

  // ============================================================================
  // LLM Provider handlers
  // ============================================================================

  const handleAddLLMProvider = () => {
    setEditingLLMProvider(null)
    setShowLLMForm(true)
  }

  const handleEditLLMProvider = (provider: LLMProvider) => {
    setEditingLLMProvider(provider)
    setShowLLMForm(true)
  }

  const handleSubmitLLMProvider = async (config: LLMProviderConfig) => {
    try {
      if (editingLLMProvider) {
        // Update existing provider
        const updateData: any = {
          base_url: config.base_url,
          model: config.model,
          api_type: config.api_type,
          enabled: config.enabled
        }
        // Only include api_key if it's provided and not empty
        if (config.api_key && config.api_key.trim()) {
          updateData.api_key = config.api_key
        }
        await updateLLMProvider(config.provider_name, updateData)
        toast.success('LLM提供商更新成功')
      } else {
        // Add new provider
        await addLLMProvider(config)
        toast.success('LLM提供商添加成功')
      }
      // Reload data after successful save
      await loadData()
      setShowLLMForm(false)
      setEditingLLMProvider(null)
    } catch (error: any) {
      toast.error(error) // Pass error object directly
      throw error
    }
  }

  const handleValidateLLMProvider = async (config: LLMProviderConfig) => {
    try {
      const result = await validateLLMProvider({
        provider_name: config.provider_name,
        api_key: config.api_key,
        base_url: config.base_url,
        model: config.model,
        api_type: config.api_type
      })
      return result
    } catch (error: any) {
      return {
        valid: false,
        message: '验证失败',
        error: error.response?.data?.detail || error.message || '未知错误'
      }
    }
  }

  const handleDeleteLLMProvider = async () => {
    if (!deletingLLMProvider) return

    try {
      await deleteLLMProvider(deletingLLMProvider)
      toast.success('LLM提供商删除成功')
      await loadData()
      setDeletingLLMProvider(null)
    } catch (error: any) {
      toast.error(error) // Pass error object directly
    }
  }

  const handleSetDefaultProvider = async (providerName: string) => {
    try {
      await setDefaultLLMProvider(providerName)
      toast.success('默认提供商设置成功')
      await loadData()
    } catch (error: any) {
      toast.error(error) // Pass error object directly
    }
  }

  const handleToggleLLMProviderEnabled = async (providerName: string, enabled: boolean) => {
    try {
      await updateLLMProvider(providerName, { enabled })
      toast.success(enabled ? '提供商已启用' : '提供商已禁用')
      await loadData()
    } catch (error: any) {
      toast.error(error) // Pass error object directly
    }
  }

  // ============================================================================
  // MCP Server handlers
  // ============================================================================

  const handleAddMCPServer = () => {
    setEditingMCPServer(null)
    setShowMCPForm(true)
  }

  const handleEditMCPServer = (serverName: string) => {
    const server = mcpServers.find(s => s.server_name === serverName)
    if (server) {
      // Filter out null values in args
      const filteredArgs = server.args ? server.args.filter(arg => arg != null) : []
      setEditingMCPServer({
        name: serverName,
        config: {
          command: server.command || 'python',
          args: filteredArgs,
          env: {},
          values: {}
        }
      })
      setShowMCPForm(true)
    }
  }

  const handleSubmitMCPServer = async (serverName: string, config: MCPServerConfig) => {
    try {
      // Get current servers (filter out servers with null/empty command)
      const currentServers = mcpServers
        .filter(server => server.command != null && server.command.trim() !== '')
        .reduce((acc, server) => {
          // Filter out null values in args
          const filteredArgs = server.args ? server.args.filter(arg => arg != null) : []
          acc[server.server_name] = {
            command: server.command!,
            args: filteredArgs,
            env: {},
            values: {}
          }
          return acc
        }, {} as Record<string, MCPServerConfig>)

      // Add or update the server
      currentServers[serverName] = config

      // Update all servers
      await updateMCPServers({ mcpServers: currentServers })
      toast.success(editingMCPServer ? 'MCP服务器更新成功' : 'MCP服务器添加成功')
      await loadData()
      setShowMCPForm(false)
      setEditingMCPServer(null)
    } catch (error: any) {
      toast.error(error) // Pass error object directly
    }
  }

  const handleDeleteMCPServer = async () => {
    if (!deletingMCPServer) return

    try {
      // Get current servers and remove the one being deleted
      const currentServers = mcpServers
        .filter(s => s.server_name !== deletingMCPServer)
        .filter(server => server.command != null && server.command.trim() !== '')
        .reduce((acc, server) => {
          // Filter out null values in args
          const filteredArgs = server.args ? server.args.filter(arg => arg != null) : []
          acc[server.server_name] = {
            command: server.command!,
            args: filteredArgs,
            env: {},
            values: {}
          }
          return acc
        }, {} as Record<string, MCPServerConfig>)

      await updateMCPServers({ mcpServers: currentServers })
      toast.success('MCP服务器删除成功')
      await loadData()
      setDeletingMCPServer(null)
    } catch (error: any) {
      toast.error(error) // Pass error object directly
    }
  }

  const handleTestMCPServer = async (serverName: string) => {
    try {
      const result = await testMCPServer(serverName)
      if (result.success) {
        toast.success(`连接成功！发现 ${result.tools_count} 个工具`)
      } else {
        toast.error(result.error || result.message)
      }
    } catch (error: any) {
      toast.error(error) // Pass error object directly
    }
  }

  // ============================================================================
  // Search Provider handlers
  // ============================================================================
  
  const handleUpdateSearchProvider = async (providerName: string, data: { api_key: string, enabled: boolean }) => {
    try {
      setUpdatingSearchProviders(true)
      
      // Check if API key is masked (contains bullet points)
      const isMasked = data.api_key.includes('•')
      
      await updateSearchProvider({
        provider_name: providerName as 'serpapi' | 'tavily',
        // If masked, send empty string to keep existing key
        api_key: isMasked ? '' : data.api_key,
        enabled: data.enabled
      })
      
      toast.success(`${providerName} 搜索提供商配置已更新`)
      await loadData()
    } catch (error: any) {
      toast.error(error)
    } finally {
      setUpdatingSearchProviders(false)
    }
  }
  
  const handleTestSearchProvider = async (providerName: 'serpapi' | 'tavily') => {
    try {
      setLoadingSearchTest(true)
      
      const data = searchProviders[providerName]
      
      // Check if API key is masked
      const isMasked = data.api_key.includes('•')
      
      // If API key is masked, we can't test without the actual key
      if (isMasked) {
        toast.error('无法测试：请清除并输入新的API密钥以测试连接')
        setLoadingSearchTest(false)
        return
      }
      
      // If API key is empty, show error
      if (!data.api_key) {
        toast.error('请先输入API密钥')
        setLoadingSearchTest(false)
        return
      }
      
      const result = await testSearchProvider({
        provider_name: providerName as 'serpapi' | 'tavily',
        api_key: data.api_key,
        enabled: data.enabled
      })
      
      if (result.success) {
        toast.success(result.message)
      } else {
        // If there's an error in the response, show that message
        if (result.error) {
          toast.error(`${result.message}: ${result.error}`)
        } else {
          toast.error(result.message || '连接测试失败')
        }
      }
    } catch (error: any) {
      toast.error(error)
    } finally {
      setLoadingSearchTest(false)
    }
  }

  const handleSearchProviderChange = (
    providerName: 'serpapi' | 'tavily',
    field: 'api_key' | 'enabled',
    value: string | boolean
  ) => {
    setSearchProviders(prev => ({
      ...prev,
      [providerName]: {
        ...prev[providerName],
        [field]: value
      }
    }))
  }

  // ============================================================================
  // Data Management handlers
  // ============================================================================

  const handleExportProject = async () => {
    if (!selectedProjectId) {
      toast.error('请选择要导出的项目')
      return
    }

    setExportingProject(true)
    try {
      await downloadProjectExport(selectedProjectId)
      toast.success('项目导出成功')
    } catch (error: any) {
      toast.error(error) // Pass error object directly
    } finally {
      setExportingProject(false)
    }
  }

  const handleExportAll = async () => {
    setExportingAll(true)
    try {
      await downloadAllProjectsExport()
      toast.success('所有项目导出成功')
    } catch (error: any) {
      toast.error(error) // Pass error object directly
    } finally {
      setExportingAll(false)
    }
  }

  const handleFileSelect = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file) return

    // Check file type
    if (!file.name.endsWith('.json')) {
      toast.error('请选择JSON格式的文件')
      return
    }

    setImportFile(file)

    try {
      // Read and parse file
      const data = await readJSONFile(file)
      setImportData(data)

      // Validate data
      const validation = await validateImportData(data)
      
      if (validation.valid && validation.preview) {
        setImportPreview(validation.preview)
        setImportErrors([])
        
        // Check if project exists
        const exists = projects.some(p => p.id === validation.preview?.project_id)
        setProjectExists(exists)
        
        setShowImportPreview(true)
      } else {
        setImportErrors(validation.errors)
        setImportPreview(undefined)
        setShowImportPreview(true)
      }
    } catch (error: any) {
      toast.error(error) // Pass error object directly
    }

    // Reset file input
    event.target.value = ''
  }

  const handleImportConfirm = async (overwrite: boolean) => {
    if (!importData) return

    setImporting(true)
    try {
      const result = await importProject(importData, overwrite)
      
      if (result.success) {
        toast.success(result.message)
        setShowImportPreview(false)
        setImportFile(null)
        setImportData(null)
        setImportPreview(undefined)
        setImportErrors([])
        
        // Reload projects
        await loadData()
      } else {
        toast.error(result.message)
      }
    } catch (error: any) {
      toast.error(error) // Pass error object directly
    } finally {
      setImporting(false)
    }
  }

  const handleImportCancel = () => {
    setShowImportPreview(false)
    setImportFile(null)
    setImportData(null)
    setImportPreview(undefined)
    setImportErrors([])
    setProjectExists(false)
  }

  // ============================================================================
  // Render
  // ============================================================================

  return (
    <div>
      <h2 className="text-2xl font-bold text-gray-900 mb-6">设置</h2>

      {/* Tabs */}
      <div className="border-b border-gray-200 mb-6">
        <nav className="-mb-px flex space-x-8">
          <button
            onClick={() => setActiveTab('llm')}
            className={`
              py-2 px-1 border-b-2 font-medium text-sm
              ${activeTab === 'llm'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }
            `}
          >
            LLM提供商
          </button>
          <button
            onClick={() => setActiveTab('mcp')}
            className={`
              py-2 px-1 border-b-2 font-medium text-sm
              ${activeTab === 'mcp'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }
            `}
          >
            MCP服务器
          </button>
          <button
            onClick={() => setActiveTab('search')}
            className={`
              py-2 px-1 border-b-2 font-medium text-sm
              ${activeTab === 'search'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }
            `}
          >
            搜索提供商
          </button>
          <button
            onClick={() => setActiveTab('data')}
            className={`
              py-2 px-1 border-b-2 font-medium text-sm
              ${activeTab === 'data'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }
            `}
          >
            数据管理
          </button>
        </nav>
      </div>

      {loading ? (
        <Loading />
      ) : (
        <>
          {/* LLM Provider Tab */}
          {activeTab === 'llm' && (
            <div>
              <div className="flex justify-between items-center mb-4">
                <p className="text-gray-600">
                  配置OpenAI、Anthropic或兼容的LLM提供商
                </p>
                <Button onClick={handleAddLLMProvider}>
                  添加提供商
                </Button>
              </div>

              <LLMProviderList
                providers={llmProviders}
                defaultProvider={defaultProvider}
                onEdit={handleEditLLMProvider}
                onDelete={(name) => setDeletingLLMProvider(name)}
                onSetDefault={handleSetDefaultProvider}
                onToggleEnabled={handleToggleLLMProviderEnabled}
              />
            </div>
          )}

          {/* MCP Server Tab */}
          {activeTab === 'mcp' && (
            <div>
              <div className="flex justify-between items-center mb-4">
                <div>
                  <p className="text-gray-600">
                    配置MCP (Model Context Protocol) 服务器以扩展搜索能力
                  </p>
                  <p className="text-sm text-gray-500 mt-1">
                    需要安装 uvx (Python) 或 npx (Node.js) 来运行MCP服务器
                  </p>
                </div>
                <Button onClick={handleAddMCPServer}>
                  添加服务器
                </Button>
              </div>

              <MCPServerList
                servers={mcpServers}
                tools={mcpTools}
                onEdit={handleEditMCPServer}
                onDelete={(name) => setDeletingMCPServer(name)}
                onTest={handleTestMCPServer}
              />
            </div>
          )}

          {/* Search Provider Tab */}
          {activeTab === 'search' && (
            <div className="space-y-6">
              {/* SerpAPI Configuration */}
              <div className="border rounded-lg p-4">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-lg font-medium text-gray-900">SerpAPI</h3>
                  <span className="text-sm text-gray-500">传统搜索API</span>
                </div>
                
                <div className="space-y-3">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      API密钥
                      {searchProviders.serpapi.has_api_key && (
                        <span className="ml-2 text-xs text-green-600">✓ 已配置</span>
                      )}
                    </label>
                    <div className="relative">
                      <input
                        type={showSearchApiKeys.serpapi ? 'text' : 'password'}
                        placeholder={!searchProviders.serpapi.has_api_key ? "输入SerpAPI密钥" : ""}
                        className="w-full px-3 py-2 pr-10 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        value={searchProviders.serpapi.api_key}
                        onChange={(e) => handleSearchProviderChange('serpapi', 'api_key', e.target.value)}
                        autoComplete="new-password"
                      />
                      <button
                        type="button"
                        onClick={() => setShowSearchApiKeys(prev => ({ ...prev, serpapi: !prev.serpapi }))}
                        className="absolute right-2 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700"
                        title={showSearchApiKeys.serpapi ? "隐藏密钥" : "显示密钥"}
                      >
                        {showSearchApiKeys.serpapi ? (
                          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21" />
                          </svg>
                        ) : (
                          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                          </svg>
                        )}
                      </button>
                    </div>
                    {searchProviders.serpapi.has_api_key && searchProviders.serpapi.api_key.includes('•') && (
                      <p className="text-xs text-gray-500 mt-1">
                        已保存密钥（已掩码显示）。清除并输入新密钥可更新。
                      </p>
                    )}
                  </div>
                  
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      id="serpapi-enabled"
                      className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                      checked={searchProviders.serpapi.enabled}
                      onChange={(e) => handleSearchProviderChange('serpapi', 'enabled', e.target.checked)}
                    />
                    <label htmlFor="serpapi-enabled" className="ml-2 block text-sm text-gray-900">
                      启用SerpAPI
                    </label>
                  </div>
                  
                  <div className="flex space-x-2">
                    <Button 
                      variant="primary" 
                      onClick={() => handleUpdateSearchProvider('serpapi', {
                        api_key: searchProviders.serpapi.api_key,
                        enabled: searchProviders.serpapi.enabled
                      })}
                      disabled={updatingSearchProviders}
                    >
                      {updatingSearchProviders ? '保存中...' : '保存'}
                    </Button>
                    <Button 
                      variant="secondary" 
                      onClick={() => handleTestSearchProvider('serpapi')}
                      disabled={loadingSearchTest || !searchProviders.serpapi.api_key}
                    >
                      {loadingSearchTest ? '测试中...' : '测试连接'}
                    </Button>
                  </div>
                </div>
              </div>
              
              {/* Tavily Configuration */}
              <div className="border rounded-lg p-4">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-lg font-medium text-gray-900">Tavily</h3>
                  <span className="text-sm text-gray-500">AI优化搜索</span>
                </div>
                
                <div className="space-y-3">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">
                      API密钥
                      {searchProviders.tavily.has_api_key && (
                        <span className="ml-2 text-xs text-green-600">✓ 已配置</span>
                      )}
                    </label>
                    <div className="relative">
                      <input
                        type={showSearchApiKeys.tavily ? 'text' : 'password'}
                        placeholder={!searchProviders.tavily.has_api_key ? "输入Tavily API密钥" : ""}
                        className="w-full px-3 py-2 pr-10 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                        value={searchProviders.tavily.api_key}
                        onChange={(e) => handleSearchProviderChange('tavily', 'api_key', e.target.value)}
                        autoComplete="new-password"
                      />
                      <button
                        type="button"
                        onClick={() => setShowSearchApiKeys(prev => ({ ...prev, tavily: !prev.tavily }))}
                        className="absolute right-2 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700"
                        title={showSearchApiKeys.tavily ? "隐藏密钥" : "显示密钥"}
                      >
                        {showSearchApiKeys.tavily ? (
                          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21" />
                          </svg>
                        ) : (
                          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                          </svg>
                        )}
                      </button>
                    </div>
                    {searchProviders.tavily.has_api_key && searchProviders.tavily.api_key.includes('•') && (
                      <p className="text-xs text-gray-500 mt-1">
                        已保存密钥（已掩码显示）。清除并输入新密钥可更新。
                      </p>
                    )}
                  </div>
                  
                  <div className="flex items-center">
                    <input
                      type="checkbox"
                      id="tavily-enabled"
                      className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                      checked={searchProviders.tavily.enabled}
                      onChange={(e) => handleSearchProviderChange('tavily', 'enabled', e.target.checked)}
                    />
                    <label htmlFor="tavily-enabled" className="ml-2 block text-sm text-gray-900">
                      启用Tavily
                    </label>
                  </div>
                  
                  <div className="flex space-x-2">
                    <Button 
                      variant="primary" 
                      onClick={() => handleUpdateSearchProvider('tavily', {
                        api_key: searchProviders.tavily.api_key,
                        enabled: searchProviders.tavily.enabled
                      })}
                      disabled={updatingSearchProviders}
                    >
                      {updatingSearchProviders ? '保存中...' : '保存'}
                    </Button>
                    <Button 
                      variant="secondary" 
                      onClick={() => handleTestSearchProvider('tavily')}
                      disabled={loadingSearchTest || !searchProviders.tavily.api_key}
                    >
                      {loadingSearchTest ? '测试中...' : '测试连接'}
                    </Button>
                  </div>
                </div>
              </div>
              
              {/* Info Box */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <div className="flex">
                  <div className="flex-shrink-0">
                    <svg className="h-5 w-5 text-blue-400" viewBox="0 0 20 20" fill="currentColor">
                      <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
                    </svg>
                  </div>
                  <div className="ml-3">
                    <h3 className="text-sm font-medium text-blue-800">
                      关于传统搜索API
                    </h3>
                    <div className="mt-2 text-sm text-blue-700">
                      <p>传统搜索API需要付费订阅。推荐使用免费的MCP搜索工具（如SearXNG）。</p>
                      <ul className="list-disc list-inside mt-2 space-y-1">
                        <li>SerpAPI: <a href="https://serpapi.com/" target="_blank" rel="noopener noreferrer" className="underline">获取API密钥</a></li>
                        <li>Tavily: <a href="https://tavily.com/" target="_blank" rel="noopener noreferrer" className="underline">获取API密钥</a></li>
                      </ul>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Data Management Tab */}
          {activeTab === 'data' && (
            <div className="space-y-6">
              <div>
                <p className="text-gray-600 mb-4">
                  导出和导入项目数据，用于备份或在不同设备间迁移
                </p>
              </div>

              {/* Export Section */}
              <div className="bg-white border border-gray-200 rounded-lg p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">
                  导出项目
                </h3>

                {/* Export Single Project */}
                <div className="mb-6">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    导出单个项目
                  </label>
                  <div className="flex space-x-3">
                    <select
                      value={selectedProjectId}
                      onChange={(e) => setSelectedProjectId(e.target.value)}
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                      disabled={projects.length === 0}
                    >
                      {projects.length === 0 ? (
                        <option value="">暂无项目</option>
                      ) : (
                        projects.map((project) => (
                          <option key={project.id} value={project.id}>
                            {project.name}
                          </option>
                        ))
                      )}
                    </select>
                    <Button
                      onClick={handleExportProject}
                      disabled={!selectedProjectId || exportingProject || projects.length === 0}
                    >
                      {exportingProject ? (
                        <>
                          <svg className="animate-spin -ml-1 mr-2 h-4 w-4" fill="none" viewBox="0 0 24 24">
                            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                          </svg>
                          导出中...
                        </>
                      ) : (
                        '导出为JSON'
                      )}
                    </Button>
                  </div>
                  <p className="text-xs text-gray-500 mt-2">
                    导出项目的所有数据，包括分析报告、创新建议和文档
                  </p>
                </div>

                {/* Export All Projects */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    导出所有项目
                  </label>
                  <Button
                    onClick={handleExportAll}
                    disabled={exportingAll || projects.length === 0}
                    variant="secondary"
                  >
                    {exportingAll ? (
                      <>
                        <svg className="animate-spin -ml-1 mr-2 h-4 w-4" fill="none" viewBox="0 0 24 24">
                          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                        </svg>
                        导出中...
                      </>
                    ) : (
                      <>
                        <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                        </svg>
                        导出所有项目为ZIP
                      </>
                    )}
                  </Button>
                  <p className="text-xs text-gray-500 mt-2">
                    将所有项目打包为ZIP文件，方便批量备份
                  </p>
                </div>
              </div>

              {/* Import Section */}
              <div className="bg-white border border-gray-200 rounded-lg p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">
                  导入项目
                </h3>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    选择JSON文件
                  </label>
                  <div className="flex items-center space-x-3">
                    <label className="flex-1 cursor-pointer">
                      <div className="flex items-center justify-center px-4 py-3 border-2 border-dashed border-gray-300 rounded-lg hover:border-blue-400 transition-colors">
                        <svg className="w-5 h-5 text-gray-400 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                        </svg>
                        <span className="text-sm text-gray-600">
                          {importFile ? importFile.name : '点击选择文件或拖拽到此处'}
                        </span>
                      </div>
                      <input
                        type="file"
                        accept=".json"
                        onChange={handleFileSelect}
                        className="hidden"
                      />
                    </label>
                  </div>
                  <p className="text-xs text-gray-500 mt-2">
                    仅支持JSON格式的项目导出文件
                  </p>
                </div>

                {/* Import Info */}
                <div className="mt-4 bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <div className="flex items-start">
                    <svg className="w-5 h-5 text-blue-600 mt-0.5 mr-3 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
                    </svg>
                    <div className="text-sm text-blue-800">
                      <p className="font-medium mb-1">导入说明</p>
                      <ul className="list-disc list-inside space-y-1 text-blue-700">
                        <li>选择文件后会自动验证数据格式</li>
                        <li>如果项目ID已存在，可以选择覆盖或跳过</li>
                        <li>导入前会显示预览信息供确认</li>
                      </ul>
                    </div>
                  </div>
                </div>
              </div>

              {/* Statistics */}
              {projects.length > 0 && (
                <div className="bg-gray-50 border border-gray-200 rounded-lg p-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-4">
                    数据统计
                  </h3>
                  <div className="flex justify-center">
                    <div className="text-center">
                      <div className="text-4xl font-bold text-blue-600">
                        {projects.length}
                      </div>
                      <div className="text-sm text-gray-600 mt-2">项目总数</div>
                      <p className="text-xs text-gray-500 mt-2">
                        可导出的项目数量
                      </p>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </>
      )}

      {/* LLM Provider Form Modal */}
      <LLMProviderForm
        isOpen={showLLMForm}
        onClose={() => {
          setShowLLMForm(false)
          setEditingLLMProvider(null)
        }}
        onSubmit={handleSubmitLLMProvider}
        onValidate={handleValidateLLMProvider}
        provider={editingLLMProvider}
        mode={editingLLMProvider ? 'edit' : 'add'}
      />

      {/* MCP Server Form Modal */}
      <MCPServerForm
        isOpen={showMCPForm}
        onClose={() => {
          setShowMCPForm(false)
          setEditingMCPServer(null)
        }}
        onSubmit={handleSubmitMCPServer}
        serverName={editingMCPServer?.name}
        config={editingMCPServer?.config}
        mode={editingMCPServer ? 'edit' : 'add'}
      />

      {/* Delete LLM Provider Confirmation */}
      <ConfirmModal
        isOpen={!!deletingLLMProvider}
        onClose={() => setDeletingLLMProvider(null)}
        onConfirm={handleDeleteLLMProvider}
        title="删除LLM提供商"
        message={`确定要删除提供商 "${deletingLLMProvider}" 吗？此操作无法撤销。`}
        confirmText="删除"
        variant="danger"
      />

      {/* Delete MCP Server Confirmation */}
      <ConfirmModal
        isOpen={!!deletingMCPServer}
        onClose={() => setDeletingMCPServer(null)}
        onConfirm={handleDeleteMCPServer}
        title="删除MCP服务器"
        message={`确定要删除服务器 "${deletingMCPServer}" 吗？此操作无法撤销。`}
        confirmText="删除"
        variant="danger"
      />

      {/* Import Preview Modal */}
      <ImportPreviewModal
        isOpen={showImportPreview}
        onClose={handleImportCancel}
        onConfirm={handleImportConfirm}
        preview={importPreview}
        errors={importErrors}
        loading={importing}
        projectExists={projectExists}
      />
    </div>
  )
}

export default SettingsPage
