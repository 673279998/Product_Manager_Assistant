/**
 * Competitor Analysis Form Component
 */
import React, { useState } from 'react'
import { Input } from '../Input'
import { Button } from '../Button'
import type { CompetitorAnalysisRequest } from '../../types/analysis'

interface CompetitorFormProps {
  onSubmit: (request: CompetitorAnalysisRequest) => void
  isLoading: boolean
  llmProviders: Array<{ name: string; model: string }>
  projectId?: string
}

export const CompetitorForm: React.FC<CompetitorFormProps> = ({
  onSubmit,
  isLoading,
  llmProviders,
  projectId
}) => {
  const [competitorName, setCompetitorName] = useState('')
  const [selectedProvider, setSelectedProvider] = useState(llmProviders[0]?.name || '')
  const [searchProvider, setSearchProvider] = useState('auto')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!competitorName.trim() || !selectedProvider) return

    onSubmit({
      competitor_name: competitorName.trim(),
      llm_provider: selectedProvider,
      project_id: projectId,
      search_provider: searchProvider,
      num_results: 10
    })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label htmlFor="competitor-name" className="block text-sm font-medium text-gray-700 mb-1">
          竞品名称
        </label>
        <Input
          id="competitor-name"
          type="text"
          value={competitorName}
          onChange={(e) => setCompetitorName(e.target.value)}
          placeholder="例如：三只松鼠坚果系列"
          disabled={isLoading}
          required
        />
        <p className="mt-1 text-sm text-gray-500">
          输入您想要分析的竞品品牌或产品名称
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

      <Button type="submit" disabled={isLoading || !competitorName.trim() || !selectedProvider}>
        {isLoading ? '分析中...' : '开始分析'}
      </Button>
    </form>
  )
}
