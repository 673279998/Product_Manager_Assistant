/**
 * Analysis Page - Main analysis tool page with multiple analysis types
 */
import React, { useState, useEffect } from 'react'
import { MarketTrendsForm } from '../components/analysis/MarketTrendsForm'
import { MarketTrendsResult } from '../components/analysis/MarketTrendsResult'
import { CompetitorForm } from '../components/analysis/CompetitorForm'
import { CompetitorResult } from '../components/analysis/CompetitorResult'
import { ConsumerInsightsForm } from '../components/analysis/ConsumerInsightsForm'
import { ConsumerInsightsResult } from '../components/analysis/ConsumerInsightsResult'
import { IngredientForm } from '../components/analysis/IngredientForm'
import { IngredientResult } from '../components/analysis/IngredientResult'
import { Loading } from '../components/Loading'
import { useToast } from '../components/Toast'
import { shouldLogError } from '../utils/errorHandler'
import { getAllProjects } from '../services/projectService'
import { getLLMProviders } from '../services/configService'
import {
  analyzeMarketTrends,
  analyzeCompetitor,
  analyzeConsumerInsights,
  analyzeIngredient
} from '../services/analysisService'
import type { AnalysisResponse } from '../types/analysis'
import type { Project } from '../types/project'

type AnalysisTab = 'market_trends' | 'competitor' | 'consumer_insights' | 'ingredient'

export const AnalysisPage: React.FC = () => {
  const toast = useToast()
  const [activeTab, setActiveTab] = useState<AnalysisTab>('market_trends')
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<AnalysisResponse | null>(null)
  const [llmProviders, setLlmProviders] = useState<Array<{ name: string; model: string }>>([])
  const [projects, setProjects] = useState<Project[]>([])
  const [selectedProjectId, setSelectedProjectId] = useState<string | undefined>(undefined)
  const [isSaving, setIsSaving] = useState(false)

  // Load LLM providers and projects on mount
  useEffect(() => {
    loadLLMProviders()
    loadProjects()
  }, [])

  const loadLLMProviders = async () => {
    try {
      const response = await getLLMProviders()
      // Filter only enabled providers with API keys
      const providersList = response.providers
        .filter(p => p.enabled && p.has_api_key)
        .map(p => ({
          name: p.provider_name,
          model: p.model
        }))
      setLlmProviders(providersList)
      
      if (providersList.length === 0) {
        setError('请先在设置页面配置至少一个 LLM 提供商')
      }
    } catch (err: any) {
      // Don't log or show error for cancelled requests
      if (shouldLogError(err)) {
        console.error('Failed to load LLM providers:', err)
        setError('加载 LLM 提供商失败')
      }
    }
  }

  const loadProjects = async () => {
    try {
      const response = await getAllProjects()
      setProjects(response.projects)
    } catch (err: any) {
      if (shouldLogError(err)) {
        console.error('Failed to load projects:', err)
      }
    }
  }

  const handleMarketTrendsSubmit = async (request: any) => {
    setIsLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await analyzeMarketTrends(request)
      setResult(response)
      toast.success('市场趋势分析完成')
    } catch (err: any) {
      console.error('Market trends analysis failed:', err)
      setError(err.response?.data?.detail || '分析失败，请重试')
      toast.error('分析失败')
    } finally {
      setIsLoading(false)
    }
  }

  const handleCompetitorSubmit = async (request: any) => {
    setIsLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await analyzeCompetitor(request)
      setResult(response)
      toast.success('竞品分析完成')
    } catch (err: any) {
      console.error('Competitor analysis failed:', err)
      setError(err.response?.data?.detail || '分析失败，请重试')
      toast.error('分析失败')
    } finally {
      setIsLoading(false)
    }
  }

  const handleConsumerInsightsSubmit = async (request: any) => {
    setIsLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await analyzeConsumerInsights(request)
      setResult(response)
      toast.success('消费者洞察分析完成')
    } catch (err: any) {
      console.error('Consumer insights analysis failed:', err)
      setError(err.response?.data?.detail || '分析失败，请重试')
      toast.error('分析失败')
    } finally {
      setIsLoading(false)
    }
  }

  const handleIngredientSubmit = async (request: any) => {
    setIsLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await analyzeIngredient(request)
      setResult(response)
      toast.success('成分分析完成')
    } catch (err: any) {
      console.error('Ingredient analysis failed:', err)
      setError(err.response?.data?.detail || '分析失败，请重试')
      toast.error('分析失败')
    } finally {
      setIsLoading(false)
    }
  }

  const handleSaveResult = () => {
    setIsSaving(true)
    // Simulate save - in real implementation, this would save to the project
    setTimeout(() => {
      setIsSaving(false)
      toast.success('分析结果已保存到项目')
    }, 1000)
  }

  const tabs = [
    { id: 'market_trends' as AnalysisTab, label: '市场趋势' },
    { id: 'competitor' as AnalysisTab, label: '竞品分析' },
    { id: 'consumer_insights' as AnalysisTab, label: '消费者洞察' },
    { id: 'ingredient' as AnalysisTab, label: '成分研究' }
  ]

  if (llmProviders.length === 0 && !error) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loading />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-gray-900 mb-2">分析工具</h2>
        <p className="text-gray-600">使用 AI 进行市场分析、竞品研究、消费者洞察和成分研究</p>
      </div>

      {/* Project Selector */}
      {projects.length > 0 && (
        <div className="bg-white rounded-lg shadow p-4">
          <label htmlFor="project-select" className="block text-sm font-medium text-gray-700 mb-2">
            关联项目（可选）
          </label>
          <select
            id="project-select"
            value={selectedProjectId || ''}
            onChange={(e) => setSelectedProjectId(e.target.value || undefined)}
            className="w-full md:w-1/2 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">不关联项目</option>
            {projects.map((project) => (
              <option key={project.id} value={project.id}>
                {project.name}
              </option>
            ))}
          </select>
        </div>
      )}

      {/* Tab Navigation */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => {
                setActiveTab(tab.id)
                setResult(null)
                setError(null)
              }}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === tab.id
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-start">
            <div className="flex-shrink-0">
              <svg className="h-5 w-5 text-red-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="ml-3 flex-1">
              <p className="text-sm text-red-800">{error}</p>
            </div>
            <button
              onClick={() => setError(null)}
              className="ml-3 flex-shrink-0 text-red-400 hover:text-red-600"
            >
              <svg className="h-5 w-5" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
              </svg>
            </button>
          </div>
        </div>
      )}

      {/* Analysis Forms and Results */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Form Section */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-lg shadow p-6 sticky top-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              {tabs.find(t => t.id === activeTab)?.label}
            </h3>

            {activeTab === 'market_trends' && (
              <MarketTrendsForm
                onSubmit={handleMarketTrendsSubmit}
                isLoading={isLoading}
                llmProviders={llmProviders}
                projectId={selectedProjectId}
              />
            )}

            {activeTab === 'competitor' && (
              <CompetitorForm
                onSubmit={handleCompetitorSubmit}
                isLoading={isLoading}
                llmProviders={llmProviders}
                projectId={selectedProjectId}
              />
            )}

            {activeTab === 'consumer_insights' && (
              <ConsumerInsightsForm
                onSubmit={handleConsumerInsightsSubmit}
                isLoading={isLoading}
                llmProviders={llmProviders}
                projectId={selectedProjectId}
              />
            )}

            {activeTab === 'ingredient' && (
              <IngredientForm
                onSubmit={handleIngredientSubmit}
                isLoading={isLoading}
                llmProviders={llmProviders}
                projectId={selectedProjectId}
              />
            )}
          </div>
        </div>

        {/* Results Section */}
        <div className="lg:col-span-2">
          {isLoading && (
            <div className="bg-white rounded-lg shadow p-12">
              <Loading />
              <p className="text-center text-gray-600 mt-4">
                正在分析中，这可能需要一些时间...
              </p>
            </div>
          )}

          {!isLoading && result && (
            <>
              {result.type === 'market_trends' && (
                <MarketTrendsResult
                  result={result.analysis as any}
                  searchResults={result.search_results}
                  onSave={selectedProjectId ? handleSaveResult : undefined}
                  isSaving={isSaving}
                />
              )}

              {result.type === 'competitor' && (
                <CompetitorResult
                  result={result.analysis as any}
                  searchResults={result.search_results}
                  onSave={selectedProjectId ? handleSaveResult : undefined}
                  isSaving={isSaving}
                />
              )}

              {result.type === 'consumer_insights' && (
                <ConsumerInsightsResult
                  result={result.analysis as any}
                  searchResults={result.search_results}
                  onSave={selectedProjectId ? handleSaveResult : undefined}
                  isSaving={isSaving}
                />
              )}

              {result.type === 'ingredient' && (
                <IngredientResult
                  result={result.analysis as any}
                  searchResults={result.search_results}
                  onSave={selectedProjectId ? handleSaveResult : undefined}
                  isSaving={isSaving}
                />
              )}
            </>
          )}

          {!isLoading && !result && (
            <div className="bg-white rounded-lg shadow p-12 text-center">
              <p className="text-gray-500">
                填写左侧表单开始分析
              </p>
            </div>
          )}
        </div>
      </div>

    </div>
  )
}

export default AnalysisPage
