/**
 * Innovation Page - Generate and manage product innovation suggestions
 */
import React, { useState, useEffect } from 'react'
import { Loading } from '../components/Loading'
import { useToast } from '../components/Toast'
import { AddToFavoriteButton } from '../components/AddToFavoriteButton'
import { getAllProjects } from '../services/projectService'
import { getLLMProviders } from '../services/configService'
import { generateInnovations, rateInnovation } from '../services/innovationService'
import type { InnovationSuggestion } from '../types/innovation'
import type { Project } from '../types/project'

export const InnovationPage: React.FC = () => {
  const toast = useToast()
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [suggestions, setSuggestions] = useState<InnovationSuggestion[]>([])
  const [llmProviders, setLlmProviders] = useState<Array<{ name: string; model: string }>>([])
  const [projects, setProjects] = useState<Project[]>([])

  // Form state
  const [category, setCategory] = useState('')
  const [targetMarket, setTargetMarket] = useState('')
  const [innovationType, setInnovationType] = useState('incremental')
  const [inspirationSources, setInspirationSources] = useState('')
  const [constraints, setConstraints] = useState('')
  const [selectedProvider, setSelectedProvider] = useState('')
  const [selectedProjectId, setSelectedProjectId] = useState<string | undefined>(undefined)
  const [numSuggestions, setNumSuggestions] = useState(1) // Default to 1 as backend generates one at a time

  // Rating modal state
  const [ratingModalOpen, setRatingModalOpen] = useState(false)
  const [selectedSuggestion, setSelectedSuggestion] = useState<InnovationSuggestion | null>(null)
  const [rating, setRating] = useState(0)
  const [notes, setNotes] = useState('')
  const [isRating, setIsRating] = useState(false)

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
      
      if (providersList.length > 0) {
        setSelectedProvider(providersList[0].name)
      } else {
        setError('请先在设置页面配置至少一个 LLM 提供商')
      }
    } catch (err: any) {
      // Check if this is a request cancellation error
      if (err.code === 'ERR_CANCELED' || err.isCancelled) {
        console.log('LLM providers request was cancelled')
        return
      }
      
      console.error('Failed to load LLM providers:', err)
      setError('加载 LLM 提供商失败')
    }
  }

  const loadProjects = async () => {
    try {
      const response = await getAllProjects()
      setProjects(response.projects)
    } catch (err: any) {
      // Check if this is a request cancellation error
      if (err.code === 'ERR_CANCELED' || err.isCancelled) {
        console.log('Projects request was cancelled')
        return
      }
      
      console.error('Failed to load projects:', err)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!category.trim() || !targetMarket.trim()) {
      toast.error('请填写产品类别和目标市场')
      return
    }

    if (!selectedProvider) {
      toast.error('请选择 LLM 提供商')
      return
    }

    setIsLoading(true)
    setError(null)
    setSuggestions([])

    try {
      const constraintsList = constraints
        .split(',')
        .map(c => c.trim())
        .filter(c => c.length > 0)

      const inspirationList = inspirationSources
        .split(',')
        .map(s => s.trim())
        .filter(s => s.length > 0)

      const response = await generateInnovations({
        product_category: category.trim(),
        target_market: targetMarket.trim(),
        innovation_type: innovationType,
        constraints: constraintsList.length > 0 ? constraintsList : undefined,
        inspiration_sources: inspirationList.length > 0 ? inspirationList : undefined,
        llm_provider: selectedProvider,
      })

      // Adapter for new response format to old suggestions list
      // The backend returns a single innovation in the response root
      const newSuggestion: InnovationSuggestion = {
        id: response.innovation_id,
        title: response.title || '未命名创新',
        description: response.description || '',
        features: response.features || [],
        target_audience: response.target_audience,
        rating: response.innovation_score, // Use innovation_score as rating
        notes: response.market_potential, // Use market_potential as notes/context
        created_at: new Date().toISOString(),
        market_potential: response.market_potential,
        feasibility_score: response.feasibility_score,
        innovation_score: response.innovation_score,
        selling_points: response.competitive_advantages, // Map competitive_advantages to selling_points
        challenges: [], // New backend doesn't provide explicit challenges list yet
        supporting_data: response.supporting_data
      }

      setSuggestions([newSuggestion])
      toast.success(`成功生成创新建议`)
    } catch (err: any) {
      // Check if this is a request cancellation error
      if (err.code === 'ERR_CANCELED' || err.isCancelled) {
        console.log('Innovation generation request was cancelled')
        return
      }
      
      console.error('Innovation generation failed:', err)
      setError(err.response?.data?.detail || '生成创新建议失败，请重试')
      toast.error('生成失败')
    } finally {
      setIsLoading(false)
    }
  }

  const handleOpenRatingModal = (suggestion: InnovationSuggestion) => {
    setSelectedSuggestion(suggestion)
    setRating(suggestion.rating || 0)
    setNotes(suggestion.notes || '')
    setRatingModalOpen(true)
  }

  const handleCloseRatingModal = () => {
    setRatingModalOpen(false)
    setSelectedSuggestion(null)
    setRating(0)
    setNotes('')
  }

  const handleSubmitRating = async () => {
    if (!selectedSuggestion?.id) {
      toast.error('无法评分：缺少创新建议 ID')
      return
    }

    if (rating < 1 || rating > 5) {
      toast.error('请选择 1-5 星评分')
      return
    }

    setIsRating(true)

    try {
      /* 
      // API call disabled temporarily as backend rate endpoint is for AI evaluation now
      await rateInnovation(selectedSuggestion.id, {
        rating,
        notes: notes.trim() || undefined
      })
      */

      // Update local state directly for user feedback loop simulation
      setSuggestions(prev =>
        prev.map(s =>
          s.id === selectedSuggestion.id
            ? { ...s, rating, notes: notes.trim() }
            : s
        )
      )

      toast.success('评分已更新 (本地)')
      handleCloseRatingModal()
    } catch (err: any) {
      console.error('Rating failed:', err)
      toast.error(err) // Pass error object directly
    } finally {
      setIsRating(false)
    }
  }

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
        <h2 className="text-2xl font-bold text-gray-900 mb-2">产品创新建议</h2>
        <p className="text-gray-600">使用 AI 生成创新产品概念和开发方向</p>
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

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Form Section */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-lg shadow p-6 sticky top-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">生成创新建议</h3>

            <form onSubmit={handleSubmit} className="space-y-4">
              {/* Category */}
              <div>
                <label htmlFor="category" className="block text-sm font-medium text-gray-700 mb-1">
                  产品类别 *
                </label>
                <input
                  type="text"
                  id="category"
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  placeholder="例如：饮料、零食、调味品"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  disabled={isLoading}
                />
              </div>

              {/* Target Market */}
              <div>
                <label htmlFor="targetMarket" className="block text-sm font-medium text-gray-700 mb-1">
                  目标市场 *
                </label>
                <input
                  type="text"
                  id="targetMarket"
                  value={targetMarket}
                  onChange={(e) => setTargetMarket(e.target.value)}
                  placeholder="例如：健身人群、年轻白领"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  disabled={isLoading}
                />
              </div>

              {/* Innovation Type */}
              <div>
                <label htmlFor="innovationType" className="block text-sm font-medium text-gray-700 mb-1">
                  创新类型
                </label>
                <select
                  id="innovationType"
                  value={innovationType}
                  onChange={(e) => setInnovationType(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  disabled={isLoading}
                >
                  <option value="incremental">渐进式创新 (Incremental)</option>
                  <option value="disruptive">颠覆式创新 (Disruptive)</option>
                  <option value="architectural">架构创新 (Architectural)</option>
                  <option value="radical">激进创新 (Radical)</option>
                </select>
              </div>

              {/* Inspiration Sources */}
              <div>
                <label htmlFor="inspirationSources" className="block text-sm font-medium text-gray-700 mb-1">
                  灵感来源（可选）
                </label>
                <input
                  type="text"
                  id="inspirationSources"
                  value={inspirationSources}
                  onChange={(e) => setInspirationSources(e.target.value)}
                  placeholder="用逗号分隔，例如：自然界, 古代食谱"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  disabled={isLoading}
                />
              </div>

              {/* Constraints */}
              <div>
                <label htmlFor="constraints" className="block text-sm font-medium text-gray-700 mb-1">
                  约束条件（可选）
                </label>
                <input
                  type="text"
                  id="constraints"
                  value={constraints}
                  onChange={(e) => setConstraints(e.target.value)}
                  placeholder="用逗号分隔，例如：低糖, 高蛋白, 无添加"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  disabled={isLoading}
                />
                <p className="mt-1 text-xs text-gray-500">用逗号分隔多个条件</p>
              </div>

              {/* Number of Suggestions (Hidden) */}
              <div className="hidden">
                <label htmlFor="numSuggestions" className="block text-sm font-medium text-gray-700 mb-1">
                  生成数量
                </label>
                <select
                  id="numSuggestions"
                  value={numSuggestions}
                  onChange={(e) => setNumSuggestions(Number(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  disabled={isLoading}
                >
                  <option value={1}>1 个建议</option>
                  <option value={3}>3 个建议</option>
                  <option value={5}>5 个建议</option>
                </select>
              </div>

              {/* LLM Provider */}
              <div>
                <label htmlFor="llmProvider" className="block text-sm font-medium text-gray-700 mb-1">
                  LLM 提供商
                </label>
                <select
                  id="llmProvider"
                  value={selectedProvider}
                  onChange={(e) => setSelectedProvider(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  disabled={isLoading}
                >
                  {llmProviders.map((provider) => (
                    <option key={provider.name} value={provider.name}>
                      {provider.name} ({provider.model})
                    </option>
                  ))}
                </select>
              </div>

              {/* Project Association */}
              {projects.length > 0 && (
                <div>
                  <label htmlFor="project" className="block text-sm font-medium text-gray-700 mb-1">
                    关联项目（可选）
                  </label>
                  <select
                    id="project"
                    value={selectedProjectId || ''}
                    onChange={(e) => setSelectedProjectId(e.target.value || undefined)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    disabled={isLoading}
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

              {/* Submit Button */}
              <button
                type="submit"
                disabled={isLoading || !category.trim() || !targetMarket.trim()}
                className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
              >
                {isLoading ? '生成中...' : '生成创新建议'}
              </button>
            </form>
          </div>
        </div>

        {/* Results Section */}
        <div className="lg:col-span-2">
          {isLoading && (
            <div className="bg-white rounded-lg shadow p-12">
              <Loading />
              <p className="text-center text-gray-600 mt-4">
                正在生成创新建议，这可能需要一些时间...
              </p>
            </div>
          )}

          {!isLoading && suggestions.length === 0 && (
            <div className="bg-white rounded-lg shadow p-12 text-center">
              <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
              </svg>
              <p className="text-gray-500 mt-4">
                填写左侧表单开始生成创新建议
              </p>
            </div>
          )}

          {!isLoading && suggestions.length > 0 && (
            <div className="space-y-4">
              {suggestions.map((suggestion, index) => (
                <div key={suggestion.id || index} className="bg-white rounded-lg shadow p-6">
                  {/* Header with Title and Rating Button */}
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex-1">
                      <h3 className="text-xl font-semibold text-gray-900 mb-2">
                        {suggestion.title}
                      </h3>
                      {suggestion.rating && (
                        <div className="flex items-center space-x-1">
                          {[1, 2, 3, 4, 5].map((star) => (
                            <svg
                              key={star}
                              className={`h-5 w-5 ${
                                star <= suggestion.rating!
                                  ? 'text-yellow-400'
                                  : 'text-gray-300'
                              }`}
                              fill="currentColor"
                              viewBox="0 0 20 20"
                            >
                              <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                            </svg>
                          ))}
                        </div>
                      )}
                    </div>
                    <div className="flex gap-2">
                      <AddToFavoriteButton
                        itemType="innovation"
                        itemId={suggestion.id || `temp-${index}`}
                        title={suggestion.title}
                        itemData={suggestion}
                      />
                      <button
                        onClick={() => handleOpenRatingModal(suggestion)}
                        className="px-4 py-2 text-sm font-medium text-blue-600 hover:text-blue-700 border border-blue-600 rounded-md hover:bg-blue-50 transition-colors"
                        disabled={!suggestion.id}
                      >
                        {suggestion.rating ? '修改评分' : '评分'}
                      </button>
                    </div>
                  </div>

                  {/* Description */}
                  <p className="text-gray-700 mb-4">{suggestion.description}</p>

                  {/* Target Audience */}
                  <div className="mb-4">
                    <h4 className="text-sm font-semibold text-gray-900 mb-2">目标人群</h4>
                    <p className="text-gray-700">{suggestion.target_audience}</p>
                  </div>

                  {/* Features or Raw Response */}
                  {(suggestion.features && suggestion.features.length > 0) ? (
                    <div className="mb-4">
                      <h4 className="text-sm font-semibold text-gray-900 mb-2">产品特点</h4>
                      <ul className="list-disc list-inside space-y-1">
                        {suggestion.features.map((feature, idx) => (
                          <li key={idx} className="text-gray-700">{feature}</li>
                        ))}
                      </ul>
                    </div>
                  ) : suggestion.supporting_data?.raw_response ? (
                    <div className="mb-4">
                      <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4 mb-4">
                        <div className="flex">
                          <div className="flex-shrink-0">
                            <svg className="h-5 w-5 text-yellow-400" viewBox="0 0 20 20" fill="currentColor">
                              <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                            </svg>
                          </div>
                          <div className="ml-3">
                            <p className="text-sm text-yellow-700">
                              内容解析不完整，显示原始生成结果
                            </p>
                          </div>
                        </div>
                      </div>
                      <div className="bg-gray-50 p-4 rounded-md border border-gray-200 overflow-x-auto">
                        <pre className="text-sm text-gray-700 whitespace-pre-wrap font-mono leading-relaxed">
                          {suggestion.supporting_data.raw_response}
                        </pre>
                      </div>
                    </div>
                  ) : null}

                  {/* Selling Points */}
                  {suggestion.selling_points && suggestion.selling_points.length > 0 && (
                    <div className="mb-4">
                      <h4 className="text-sm font-semibold text-gray-900 mb-2">核心卖点</h4>
                      <ul className="list-disc list-inside space-y-1">
                        {suggestion.selling_points.map((point, idx) => (
                          <li key={idx} className="text-gray-700">{point}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Challenges */}
                  {suggestion.challenges && suggestion.challenges.length > 0 && (
                    <div className="mb-4">
                      <h4 className="text-sm font-semibold text-gray-900 mb-2">潜在挑战</h4>
                      <ul className="list-disc list-inside space-y-1">
                        {suggestion.challenges.map((challenge, idx) => (
                          <li key={idx} className="text-gray-700">{challenge}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Notes */}
                  {suggestion.notes && (
                    <div className="mt-4 pt-4 border-t border-gray-200">
                      <h4 className="text-sm font-semibold text-gray-900 mb-2">备注</h4>
                      <p className="text-gray-700 whitespace-pre-wrap">{suggestion.notes}</p>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Rating Modal */}
      {ratingModalOpen && selectedSuggestion && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg shadow-xl max-w-md w-full p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              评分创新建议
            </h3>

            <div className="mb-4">
              <p className="text-sm text-gray-600 mb-2">{selectedSuggestion.title}</p>
            </div>

            {/* Star Rating */}
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                评分 (1-5 星) *
              </label>
              <div className="flex items-center space-x-2">
                {[1, 2, 3, 4, 5].map((star) => (
                  <button
                    key={star}
                    type="button"
                    onClick={() => setRating(star)}
                    className="focus:outline-none"
                  >
                    <svg
                      className={`h-8 w-8 ${
                        star <= rating
                          ? 'text-yellow-400'
                          : 'text-gray-300'
                      } hover:text-yellow-400 transition-colors`}
                      fill="currentColor"
                      viewBox="0 0 20 20"
                    >
                      <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                    </svg>
                  </button>
                ))}
              </div>
            </div>

            {/* Notes */}
            <div className="mb-6">
              <label htmlFor="notes" className="block text-sm font-medium text-gray-700 mb-1">
                备注（可选）
              </label>
              <textarea
                id="notes"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                rows={4}
                placeholder="添加您的想法和备注..."
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            {/* Actions */}
            <div className="flex justify-end space-x-3">
              <button
                type="button"
                onClick={handleCloseRatingModal}
                disabled={isRating}
                className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50"
              >
                取消
              </button>
              <button
                type="button"
                onClick={handleSubmitRating}
                disabled={isRating || rating < 1}
                className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
              >
                {isRating ? '保存中...' : '保存评分'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default InnovationPage
