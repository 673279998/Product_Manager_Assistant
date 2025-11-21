import React, { useState, useEffect } from 'react'
import { Button } from '../components/Button'
import { LLMProviderForm } from '../components/LLMProviderForm'
import { LLMProviderList } from '../components/LLMProviderList'
import { MCPServerForm } from '../components/MCPServerForm'
import { MCPServerList } from '../components/MCPServerList'
import { ConfirmModal } from '../components/Modal'
import { useToast } from '../components/Toast'
import { Loading } from '../components/Loading'
import {
  getLLMProviders,
  addLLMProvider,
  updateLLMProvider,
  deleteLLMProvider,
  setDefaultLLMProvider,
  validateLLMProvider,
  getMCPServers,
  updateMCPServers,
  getMCPTools,
  testMCPServer
} from '../services/configService'
import type {
  LLMProvider,
  LLMProviderConfig,
  MCPServer,
  MCPServerConfig,
  MCPToolInfo
} from '../types/config'

type TabType = 'llm' | 'mcp' | 'search'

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
      }
    } catch (error: any) {
      toast.error(error.message || '加载配置失败')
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
        // Only include api_key if it's provided
        if (config.api_key) {
          updateData.api_key = config.api_key
        }
        await updateLLMProvider(config.provider_name, updateData)
        toast.success('LLM提供商更新成功')
      } else {
        // Add new provider
        await addLLMProvider(config)
        toast.success('LLM提供商添加成功')
      }
      await loadData()
      setShowLLMForm(false)
      setEditingLLMProvider(null)
    } catch (error: any) {
      toast.error(error.response?.data?.detail || error.message || '操作失败')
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
      toast.error(error.response?.data?.detail || error.message || '删除失败')
    }
  }

  const handleSetDefaultProvider = async (providerName: string) => {
    try {
      await setDefaultLLMProvider(providerName)
      toast.success('默认提供商设置成功')
      await loadData()
    } catch (error: any) {
      toast.error(error.response?.data?.detail || error.message || '设置失败')
    }
  }

  const handleToggleLLMProviderEnabled = async (providerName: string, enabled: boolean) => {
    try {
      await updateLLMProvider(providerName, { enabled })
      toast.success(enabled ? '提供商已启用' : '提供商已禁用')
      await loadData()
    } catch (error: any) {
      toast.error(error.response?.data?.detail || error.message || '操作失败')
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
      setEditingMCPServer({
        name: serverName,
        config: {
          command: server.command as 'uvx' | 'npx',
          args: server.args,
          env: {},
          values: {}
        }
      })
      setShowMCPForm(true)
    }
  }

  const handleSubmitMCPServer = async (serverName: string, config: MCPServerConfig) => {
    try {
      // Get current servers
      const currentServers = mcpServers.reduce((acc, server) => {
        acc[server.server_name] = {
          command: server.command as 'uvx' | 'npx',
          args: server.args,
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
      toast.error(error.response?.data?.detail || error.message || '操作失败')
    }
  }

  const handleDeleteMCPServer = async () => {
    if (!deletingMCPServer) return

    try {
      // Get current servers and remove the one being deleted
      const currentServers = mcpServers
        .filter(s => s.server_name !== deletingMCPServer)
        .reduce((acc, server) => {
          acc[server.server_name] = {
            command: server.command as 'uvx' | 'npx',
            args: server.args,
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
      toast.error(error.response?.data?.detail || error.message || '删除失败')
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
      toast.error(error.response?.data?.detail || error.message || '测试失败')
    }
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
            <div>
              <p className="text-gray-600 mb-4">
                配置传统搜索API (SerpAPI、Tavily)
              </p>
              <div className="text-center py-8 text-gray-500">
                <p>搜索提供商配置功能即将推出</p>
                <p className="text-sm mt-2">目前可以使用MCP服务器进行搜索</p>
              </div>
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
    </div>
  )
}
