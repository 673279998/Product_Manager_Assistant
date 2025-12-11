/**
 * Consumer Insights Analysis Form Component
 */
import React, { useState, useEffect } from 'react'
import { Input } from '../Input'
import { Button } from '../Button'
import { MCPServerSelector } from './MCPServerSelector'
import { getMCPServers } from '../../services/configService'
import { shouldLogError } from '../../utils/errorHandler'
import type { ConsumerInsightsRequest } from '../../types/analysis'
import type { MCPServer } from '../../types/config'

interface ConsumerInsightsFormProps {
  onSubmit: (request: ConsumerInsightsRequest) => void
  isLoading: boolean
  llmProviders: Array<{ name: string; model: string }>
  projectId?: string
}

export const ConsumerInsightsForm: React.FC<ConsumerInsightsFormProps> = ({
  onSubmit,
  isLoading,
  llmProviders,
  projectId
}) => {
  const [targetAudience, setTargetAudience] = useState('')
  const [selectedProvider, setSelectedProvider] = useState(llmProviders[0]?.name || '')
  const [searchProvider, setSearchProvider] = useState('auto')
  const [mcpServers, setMcpServers] = useState<MCPServer[]>([])
  const [selectedMcpServers, setSelectedMcpServers] = useState<string[]>([])

  useEffect(() => {
    // Only load MCP servers if not cancelled
    const controller = new AbortController()
    loadMCPServers()
    
    return () => {
      controller.abort()
    }
  }, [])

  const loadMCPServers = async () => {
    try {
      const response = await getMCPServers()
      setMcpServers(response.servers)
    } catch (err: any) {
      // Don't log cancelled requests
      if (shouldLogError(err)) {
        console.error('Failed to load MCP servers:', err)
      }
    }
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!targetAudience.trim() || !selectedProvider) return

    onSubmit({
      target_audience: targetAudience.trim(),
      llm_provider: selectedProvider,
      project_id: projectId,
      search_provider: searchProvider,
      num_results: 10,
      mcp_servers: selectedMcpServers.length > 0 ? selectedMcpServers : undefined
    })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="target-audience" className="block text-sm font-medium text-gray-700 mb-1">
          目标人群
        </label>
        <Input
          id="target-audience"
          type="text"
          value={targetAudience}
          onChange={(e) => setTargetAudience(e.target.value)}
          placeholder="例如：25-35岁健身爱好者"
          disabled={isLoading}
          required
        />
        <p className="mt-1 text-sm text-gray-500">
          描述您想要了解的目标消费者群体
        </p>
      </div>

      <div>
        <label htmlFor="llm-provider" className="block text-sm font-medium text-gray-700 mb-1">
          LLM 提供商
        </label>
        <select
          id="llm-provider"
          value={selectedProvider}
          onChange={(e) => setSelectedProvider(e.target.value)}
          disabled={isLoading}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          required
        >
          {llmProviders.map((provider) => (
            <option key={provider.name} value={provider.name}>
              {provider.name} ({provider.model})
            </option>
          ))}
        </select>
      </div>

      <div>
        <label htmlFor="search-provider" className="block text-sm font-medium text-gray-700 mb-1">
          搜索提供商
        </label>
        <select
          id="search-provider"
          value={searchProvider}
          onChange={(e) => setSearchProvider(e.target.value)}
          disabled={isLoading}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="auto">自动选择</option>
          <option value="mcp">MCP 搜索工具</option>
          <option value="tavily">Tavily API</option>
          <option value="serpapi">SerpAPI</option>
        </select>
        <p className="mt-1 text-sm text-gray-500">
          选择用于搜索的工具。自动选择会优先使用MCP工具
        </p>
      </div>

      <MCPServerSelector
        servers={mcpServers}
        selectedServers={selectedMcpServers}
        onChange={setSelectedMcpServers}
        disabled={isLoading}
        searchProvider={searchProvider}
      />

      <Button type="submit" disabled={isLoading || !targetAudience.trim() || !selectedProvider}>
        {isLoading ? '分析中...' : '开始分析'}
      </Button>
    </form>
  )
}
