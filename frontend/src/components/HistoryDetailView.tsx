/**
 * History Detail View Component
 * Renders analysis results in a user-friendly format
 */
import React, { useState } from 'react'
import type { History } from '../types/history'

interface HistoryDetailViewProps {
  history: History
}

// Normalize analysis data for consistent display
const normalizeAnalysisData = (analysis: any, type?: string) => {
  if (!analysis || typeof analysis !== 'object') {
    return {}
  }

  const normalized: any = { ...analysis }

  // Handle different analysis types
  switch (type) {
    case 'market_trends':
      // Map market trends fields
      if (analysis.key_trends && !analysis.key_findings) {
        normalized.key_findings = analysis.key_trends
      }
      if (analysis.opportunities && !normalized.opportunities) {
        normalized.opportunities = analysis.opportunities
      }
      if (analysis.risks && !normalized.risks) {
        normalized.risks = analysis.risks
      }
      break

    case 'competitor':
      // Map competitor analysis fields
      if (analysis.strategy_recommendations && !analysis.recommendations) {
        normalized.recommendations = analysis.strategy_recommendations.map(
          (rec: any) => rec.description || rec.recommendation || JSON.stringify(rec)
        )
      }
      break

    case 'consumer_insights':
      // Map consumer insights fields
      if (analysis.product_recommendations && !analysis.recommendations) {
        normalized.recommendations = analysis.product_recommendations.map(
          (rec: any) => rec.description || rec.recommendation || JSON.stringify(rec)
        )
      }
      break

    case 'ingredient':
      // Map ingredient analysis fields
      if (analysis.formulation_recommendations && !analysis.recommendations) {
        const recs = []
        if (analysis.formulation_recommendations.dosage_range) {
          recs.push(`推荐用量: ${analysis.formulation_recommendations.dosage_range}`)
        }
        if (analysis.formulation_recommendations.compatibility) {
          recs.push(`配伍建议: ${analysis.formulation_recommendations.compatibility}`)
        }
        if (analysis.formulation_recommendations.precautions) {
          recs.push(`注意事项: ${analysis.formulation_recommendations.precautions}`)
        }
        if (recs.length > 0) {
          normalized.recommendations = recs
        }
      }
      break
  }

  return normalized
}

// Field name translations
const FIELD_TRANSLATIONS: Record<string, string> = {
  // Common fields
  id: '编号',
  type: '分析类型',
  timestamp: '生成时间',
  created_at: '创建时间',
  updated_at: '更新时间',
  
  // Analysis fields
  analysis: '分析结果',
  summary: '摘要',
  key_findings: '关键发现',
  recommendations: '建议',
  recommendation: '建议',
  search_results: '参考资料',
  llm_provider: '人工智能模型',
  search_provider: '搜索引擎',
  
  // Market trends specific fields
  key_trends: '关键趋势',
  trends: '趋势',
  impact: '影响程度',
  opportunities: '机会',
  opportunity: '机会',
  risks: '风险',
  risk: '风险',
  severity: '严重程度',
  mitigation: '应对措施',
  challenges: '挑战',
  threat: '威胁',
  threats: '威胁',
  
  // Impact levels
  high: '高',
  medium: '中',
  low: '低',
  critical: '严重',
  moderate: '中等',
  minor: '轻微',
  
  // Competitor analysis fields
  strengths: '优势',
  weaknesses: '劣势',
  market_position: '市场地位',
  pricing_strategy: '定价策略',
  product_features: '产品特点',
  
  // Consumer insights fields
  demographics: '人口统计',
  preferences: '偏好',
  pain_points: '痛点',
  buying_behavior: '购买行为',
  motivations: '动机',
  
  // Ingredient analysis fields
  benefits: '益处',
  side_effects: '副作用',
  usage: '用法',
  dosage: '剂量',
  interactions: '相互作用',
  
  // Search result fields
  title: '标题',
  url: '网址',
  snippet: '内容摘要',
  content: '正文内容',
  source: '来源',
  
  // Innovation fields
  suggestions: '创新方案',
  category: '产品类别',
  target_market: '目标市场',
  constraints: '限制条件',
  name: '方案名称',
  description: '详细说明',
  key_features: '核心特点',
  target_audience: '目标用户',
  unique_selling_point: '独特优势',
  market_potential: '市场潜力',
  innovation_level: '创新程度',
  rating: '评分',
  
  // Other common fields
  query: '查询内容',
  result_id: '结果编号',
  project_id: '项目编号',
  num_results: '结果数量',
  mcp_servers: '搜索工具',
  status: '状态',
  priority: '优先级',
  notes: '备注',
  tags: '标签',
  
  // Analysis types
  market_trends: '市场趋势分析',
  competitor: '竞品分析',
  consumer_insights: '消费者洞察',
  ingredient: '成分研究',
  innovation: '创新建议',
}

const translateFieldName = (fieldName: string): string => {
  return FIELD_TRANSLATIONS[fieldName] || fieldName.replace(/_/g, ' ')
}

const translateValue = (value: string): string => {
  // Check if it's a translatable value
  const lowerValue = value.toLowerCase().trim()
  return FIELD_TRANSLATIONS[lowerValue] || value
}

const translateAnalysisType = (type: string): string => {
  const types: Record<string, string> = {
    market_trends: '市场趋势分析',
    competitor: '竞品分析',
    consumer_insights: '消费者洞察',
    ingredient: '成分研究',
    innovation: '创新建议',
  }
  return types[type] || type
}

const formatTimestamp = (timestamp: string): string => {
  try {
    const date = new Date(timestamp)
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  } catch {
    return timestamp
  }
}

const formatProviderName = (provider: string): string => {
  const providers: Record<string, string> = {
    openai: 'OpenAI',
    anthropic: 'Anthropic Claude',
    tavily: 'Tavily 搜索',
    serpapi: 'SerpAPI 搜索',
    mcp: 'MCP 搜索工具',
    auto: '自动选择',
  }
  return providers[provider] || provider
}

// Render field value in a human-friendly way
const renderFieldValue = (value: any): JSX.Element => {
  if (value === null || value === undefined) {
    return <span className="text-gray-400 italic text-sm">无</span>
  }

  if (typeof value === 'boolean') {
    return (
      <span className={`inline-block px-3 py-1 rounded-full text-sm font-medium ${
        value ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-600'
      }`}>
        {value ? '是' : '否'}
      </span>
    )
  }

  if (typeof value === 'number') {
    return <span className="text-gray-800 font-medium">{value}</span>
  }

  if (typeof value === 'string') {
    const translatedValue = translateValue(value)
    return <span className="text-gray-800">{translatedValue}</span>
  }

  if (Array.isArray(value)) {
    if (value.length === 0) {
      return <span className="text-gray-400 italic text-sm">无</span>
    }

    // Check if array contains objects
    const hasObjects = value.some(item => typeof item === 'object' && item !== null)

    if (hasObjects) {
      return (
        <div className="space-y-3">
          {value.map((item, index) => (
            <div key={index} className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-4 border border-blue-100">
              <div className="flex items-center gap-2 mb-3">
                <span className="bg-blue-600 text-white rounded-full w-6 h-6 flex items-center justify-center text-xs font-bold">
                  {index + 1}
                </span>
                <span className="text-sm font-medium text-blue-900">项目 {index + 1}</span>
              </div>
              {typeof item === 'object' ? renderObjectFields(item) : renderFieldValue(item)}
            </div>
          ))}
        </div>
      )
    }

    // Simple array
    return (
      <ul className="space-y-2">
        {value.map((item, index) => (
          <li key={index} className="flex items-start gap-2">
            <span className="text-blue-600 font-bold min-w-[24px]">{index + 1}.</span>
            <span className="text-gray-800">{typeof item === 'string' ? translateValue(item) : String(item)}</span>
          </li>
        ))}
      </ul>
    )
  }

  if (typeof value === 'object') {
    return renderObjectFields(value)
  }

  return <span className="text-gray-800">{String(value)}</span>
}

// Render object fields
const renderObjectFields = (obj: any): JSX.Element => {
  const entries = Object.entries(obj)
  
  if (entries.length === 0) {
    return <span className="text-gray-400 italic text-sm">无数据</span>
  }

  return (
    <div className="space-y-3">
      {entries.map(([key, value]) => (
        <div key={key} className="flex items-start gap-3">
          <div className="min-w-[120px]">
            <span className="text-sm font-medium text-gray-700 bg-gray-100 px-2 py-1 rounded inline-block">
              {translateFieldName(key)}
            </span>
          </div>
          <div className="flex-1">
            {renderFieldValue(value)}
          </div>
        </div>
      ))}
    </div>
  )
}

export const HistoryDetailView: React.FC<HistoryDetailViewProps> = ({ history }) => {
  const [viewMode, setViewMode] = useState<'formatted' | 'raw'>('formatted')

  if (!history.result_data) {
    return (
      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
        <p className="text-sm text-yellow-800">
          该历史记录没有保存完整的分析结果。这可能是旧版本创建的记录。
        </p>
      </div>
    )
  }

  try {
    const resultData = JSON.parse(history.result_data)
    
    return (
      <div className="space-y-4">
        {/* View Mode Toggle */}
        <div className="flex gap-2 border-b border-gray-200 pb-2">
          <button
            onClick={() => setViewMode('formatted')}
            className={`px-4 py-2 text-sm font-medium rounded-t-lg transition-colors ${
              viewMode === 'formatted'
                ? 'bg-blue-100 text-blue-700 border-b-2 border-blue-500'
                : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
            }`}
          >
            📋 精简视图
          </button>
          <button
            onClick={() => setViewMode('raw')}
            className={`px-4 py-2 text-sm font-medium rounded-t-lg transition-colors ${
              viewMode === 'raw'
                ? 'bg-blue-100 text-blue-700 border-b-2 border-blue-500'
                : 'text-gray-600 hover:text-gray-800 hover:bg-gray-50'
            }`}
          >
            🔍 详细数据
          </button>
        </div>

        {/* Content */}
        {viewMode === 'formatted' ? (
          renderFormattedView(history.action_type, resultData)
        ) : (
          renderRawJSON(resultData)
        )}
      </div>
    )
  } catch (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-sm text-red-800">
          无法解析结果数据
        </p>
      </div>
    )
  }
}

const renderFormattedView = (actionType: string, data: any) => {
  switch (actionType) {
    case 'market_trends':
    case 'competitor':
    case 'consumer_insights':
    case 'ingredient':
      return renderAnalysisResult(data)
    
    case 'innovation':
      return renderInnovationResult(data)
    
    default:
      return renderRawJSON(data)
  }
}

const renderAnalysisResult = (data: any) => {
  const analysis = data.analysis || {}
  
  // Normalize analysis data for different analysis types
  const normalizedAnalysis = normalizeAnalysisData(analysis, data.type)
  
  return (
    <div className="space-y-6">
      {/* Analysis Type */}
      {data.type && (
        <div className="bg-gradient-to-r from-blue-50 to-indigo-50 border border-blue-200 rounded-lg p-4">
          <div className="flex items-center gap-2">
            <span className="text-2xl">📊</span>
            <span className="text-base font-semibold text-blue-900">
              {translateAnalysisType(data.type)}
            </span>
          </div>
        </div>
      )}

      {/* Summary */}
      {normalizedAnalysis.summary && (
        <div className="bg-white border border-gray-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
            📋 摘要
          </h4>
          <p className="text-gray-800 whitespace-pre-wrap leading-relaxed">{normalizedAnalysis.summary}</p>
        </div>
      )}
      
      {/* Key Findings / Trends */}
      {normalizedAnalysis.key_findings && normalizedAnalysis.key_findings.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
            🔍 关键发现 ({normalizedAnalysis.key_findings.length})
          </h4>
          <div className="space-y-3">
            {normalizedAnalysis.key_findings.map((finding: any, index: number) => (
              <div key={index} className="flex items-start gap-3">
                <span className="text-blue-500 mt-1">•</span>
                <div>
                  {typeof finding === 'string' ? (
                    <p className="text-gray-800 leading-relaxed">{finding}</p>
                  ) : (
                    <>
                      {finding.name && <p className="font-medium text-gray-900">{finding.name}</p>}
                      {finding.description && <p className="text-gray-800 leading-relaxed">{finding.description}</p>}
                      {finding.impact && (
                        <span className="inline-block mt-1 px-2 py-0.5 text-xs font-medium bg-blue-100 text-blue-800 rounded">
                          影响: {finding.impact}
                        </span>
                      )}
                    </>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Opportunities */}
      {normalizedAnalysis.opportunities && normalizedAnalysis.opportunities.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
            🎯 市场机会 ({normalizedAnalysis.opportunities.length})
          </h4>
          <div className="space-y-3">
            {normalizedAnalysis.opportunities.map((opportunity: any, index: number) => (
              <div key={index} className="flex items-start gap-3">
                <span className="text-green-500 mt-1">•</span>
                <div>
                  {typeof opportunity === 'string' ? (
                    <p className="text-gray-800 leading-relaxed">{opportunity}</p>
                  ) : (
                    <>
                      {opportunity.description && <p className="text-gray-800 leading-relaxed">{opportunity.description}</p>}
                      <div className="text-sm text-gray-600 space-y-1 mt-1">
                        {opportunity.target_audience && (
                          <p><span className="font-medium">目标人群:</span> {opportunity.target_audience}</p>
                        )}
                        {opportunity.recommendation && (
                          <p><span className="font-medium">建议:</span> {opportunity.recommendation}</p>
                        )}
                      </div>
                    </>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Risks */}
      {normalizedAnalysis.risks && normalizedAnalysis.risks.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
            ⚠️ 潜在风险 ({normalizedAnalysis.risks.length})
          </h4>
          <div className="space-y-3">
            {normalizedAnalysis.risks.map((risk: any, index: number) => (
              <div key={index} className="flex items-start gap-3">
                <span className="text-red-500 mt-1">•</span>
                <div>
                  {typeof risk === 'string' ? (
                    <p className="text-gray-800 leading-relaxed">{risk}</p>
                  ) : (
                    <>
                      {risk.description && <p className="text-gray-800 leading-relaxed">{risk.description}</p>}
                      <div className="text-sm text-gray-600 space-y-1 mt-1">
                        {risk.severity && (
                          <p>
                            <span className="font-medium">严重程度:</span>{' '}
                            <span className={`px-2 py-0.5 rounded text-xs font-medium ${
                              risk.severity === '高' ? 'bg-red-100 text-red-800' :
                              risk.severity === '中' ? 'bg-yellow-100 text-yellow-800' :
                              'bg-gray-100 text-gray-800'
                            }`}>
                              {risk.severity}
                            </span>
                          </p>
                        )}
                        {risk.mitigation && (
                          <p><span className="font-medium">缓解措施:</span> {risk.mitigation}</p>
                        )}
                      </div>
                    </>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Recommendations */}
      {normalizedAnalysis.recommendations && normalizedAnalysis.recommendations.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
            💡 建议 ({normalizedAnalysis.recommendations.length})
          </h4>
          <div className="space-y-3">
            {normalizedAnalysis.recommendations.map((rec: string, index: number) => (
              <div key={index} className="flex items-start gap-3">
                <span className="text-green-500 mt-1">•</span>
                <p className="text-gray-800 leading-relaxed">{rec}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Additional Analysis Fields */}
      {Object.keys(analysis).filter(key => 
        !['summary', 'key_findings', 'recommendations'].includes(key)
      ).map((key) => (
        <div key={key} className="bg-white border border-gray-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
            <span>📌</span>
            <span>{translateFieldName(key)}</span>
          </h4>
          <div className="text-gray-800">
            {renderFieldValue(analysis[key])}
          </div>
        </div>
      ))}
      
      {/* Search Results */}
      {data.search_results && data.search_results.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
            🔗 参考来源 ({data.search_results.length})
          </h4>
          <div className="space-y-3">
            {data.search_results.map((result: any, index: number) => (
              <div key={index} className="bg-gray-50 rounded-lg p-3 border border-gray-200 hover:border-blue-300 transition-colors">
                <div className="flex items-start gap-2">
                  <span className="text-blue-600 font-bold min-w-[24px] mt-0.5">{index + 1}.</span>
                  <div className="flex-1">
                    <a 
                      href={result.url} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="text-blue-600 hover:underline font-medium text-sm block mb-1"
                    >
                      {result.title}
                    </a>
                    {result.snippet && (
                      <p className="text-xs text-gray-600 leading-relaxed">{result.snippet}</p>
                    )}
                    {result.url && (
                      <p className="text-xs text-gray-400 mt-1 truncate">{result.url}</p>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Metadata */}
      {(data.timestamp || data.llm_provider || data.search_provider) && (
        <div className="bg-gradient-to-br from-gray-50 to-slate-50 border border-gray-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
            <span>ℹ️</span>
            <span>分析信息</span>
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {data.timestamp && (
              <div className="flex items-center gap-2">
                <span className="text-gray-600">⏰ 生成时间：</span>
                <span className="text-gray-800 font-medium">{formatTimestamp(data.timestamp)}</span>
              </div>
            )}
            {data.llm_provider && (
              <div className="flex items-center gap-2">
                <span className="text-gray-600">🤖 AI 模型：</span>
                <span className="text-gray-800 font-medium">{formatProviderName(data.llm_provider)}</span>
              </div>
            )}
            {data.search_provider && (
              <div className="flex items-center gap-2">
                <span className="text-gray-600">🔍 搜索引擎：</span>
                <span className="text-gray-800 font-medium">{formatProviderName(data.search_provider)}</span>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

const renderInnovationResult = (data: any) => {
  // Normalize data structure: handle both legacy (suggestions array) and new flat structure
  let suggestions: any[] = []
  
  if (data.suggestions && Array.isArray(data.suggestions)) {
    suggestions = data.suggestions
  } else if (data.title || data.innovation_id || data.description) {
    // Treat data itself as a single suggestion and normalize fields
    suggestions = [{
      ...data,
      name: data.title || data.name, // Normalize title/name
      key_features: data.features || data.key_features || [], // Normalize features
      unique_selling_point: Array.isArray(data.competitive_advantages) 
        ? data.competitive_advantages.join('; ') 
        : (data.competitive_advantages || data.unique_selling_point),
      innovation_level: data.innovation_score ? `${data.innovation_score}/10` : (data.innovation_level || data.innovation_type),
      rating: data.innovation_score || data.rating,
      supporting_data: data.supporting_data
    }]
  }
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-purple-50 border border-purple-200 rounded-lg p-3">
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-purple-900">
            💡 创新建议生成结果
          </span>
          <span className="text-sm text-purple-700">
            共 {suggestions.length} 个建议
          </span>
        </div>
      </div>

      {/* Metadata */}
      {(data.category || data.target_market) && (
        <div className="bg-white border border-gray-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-700 mb-3">📊 生成参数</h4>
          <div className="grid grid-cols-2 gap-3 text-sm">
            {data.category && (
              <div>
                <span className="text-gray-600">产品类别:</span>
                <span className="ml-2 text-gray-800 font-medium">{data.category}</span>
              </div>
            )}
            {data.target_market && (
              <div>
                <span className="text-gray-600">目标市场:</span>
                <span className="ml-2 text-gray-800 font-medium">{data.target_market}</span>
              </div>
            )}
            {data.constraints && data.constraints.length > 0 && (
              <div className="col-span-2">
                <span className="text-gray-600">约束条件:</span>
                <span className="ml-2 text-gray-800">{data.constraints.join(', ')}</span>
              </div>
            )}
          </div>
        </div>
      )}
      
      {/* Suggestions */}
      <div className="space-y-4">
        {suggestions.map((suggestion: any, index: number) => (
          <div key={index} className="bg-white border-2 border-gray-200 rounded-lg p-5 hover:border-purple-300 transition-colors">
            <div className="flex items-start gap-3 mb-3">
              <div className="flex-shrink-0 w-8 h-8 bg-purple-600 text-white rounded-full flex items-center justify-center font-bold">
                {index + 1}
              </div>
              <div className="flex-1">
                <h5 className="font-bold text-lg text-gray-900 mb-1">
                  {suggestion.name}
                </h5>
                {suggestion.id && (
                  <span className="text-xs text-gray-500 font-mono">ID: {suggestion.id}</span>
                )}
              </div>
              {suggestion.rating !== undefined && (
                <div className="flex items-center gap-1 bg-yellow-50 px-3 py-1 rounded-full">
                  <span className="text-yellow-600">⭐</span>
                  <span className="text-sm font-medium text-yellow-700">{suggestion.rating}</span>
                </div>
              )}
            </div>
            
            {suggestion.description && (
              <div className="mb-4">
                <p className="text-gray-700 leading-relaxed">{suggestion.description}</p>
              </div>
            )}
            
            {(suggestion.key_features && suggestion.key_features.length > 0) ? (
              <div className="mb-4 bg-blue-50 rounded-lg p-3">
                <p className="text-sm font-semibold text-blue-900 mb-2">🎯 核心特点</p>
                <ul className="space-y-1.5">
                  {suggestion.key_features.map((feature: string, idx: number) => (
                    <li key={idx} className="flex gap-2 text-sm text-gray-700">
                      <span className="text-blue-600">•</span>
                      <span>{feature}</span>
                    </li>
                  ))}
                </ul>
              </div>
            ) : suggestion.supporting_data?.raw_response ? (
              <div className="mb-4 bg-yellow-50 rounded-lg p-3 border border-yellow-200">
                <p className="text-sm font-semibold text-yellow-900 mb-2 flex items-center gap-2">
                  <span>⚠️</span> 原始生成结果 (解析不完整)
                </p>
                <pre className="text-xs text-gray-700 whitespace-pre-wrap font-mono leading-relaxed overflow-x-auto">
                  {suggestion.supporting_data.raw_response}
                </pre>
              </div>
            ) : null}
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
              {suggestion.target_audience && (
                <div className="bg-green-50 rounded-lg p-3">
                  <p className="font-medium text-green-900 mb-1">👥 目标人群</p>
                  <p className="text-green-800">{suggestion.target_audience}</p>
                </div>
              )}
              
              {suggestion.unique_selling_point && (
                <div className="bg-orange-50 rounded-lg p-3">
                  <p className="font-medium text-orange-900 mb-1">✨ 独特卖点</p>
                  <p className="text-orange-800">{suggestion.unique_selling_point}</p>
                </div>
              )}
              
              {suggestion.market_potential && (
                <div className="bg-purple-50 rounded-lg p-3">
                  <p className="font-medium text-purple-900 mb-1">📈 市场潜力</p>
                  <p className="text-purple-800">{suggestion.market_potential}</p>
                </div>
              )}
              
              {suggestion.innovation_level && (
                <div className="bg-pink-50 rounded-lg p-3">
                  <p className="font-medium text-pink-900 mb-1">🚀 创新程度</p>
                  <p className="text-pink-800">{suggestion.innovation_level}</p>
                </div>
              )}
            </div>

            {/* Additional fields */}
            {Object.keys(suggestion).filter(key => 
              !['id', 'name', 'description', 'key_features', 'target_audience', 
                'unique_selling_point', 'market_potential', 'innovation_level', 'rating'].includes(key)
            ).length > 0 && (
              <div className="mt-4 pt-4 border-t border-gray-200">
                <p className="text-xs font-medium text-gray-600 mb-2">其他信息:</p>
                <div className="text-xs text-gray-700 space-y-1">
                  {Object.keys(suggestion).filter(key => 
                    !['id', 'name', 'description', 'key_features', 'target_audience', 
                      'unique_selling_point', 'market_potential', 'innovation_level', 'rating'].includes(key)
                  ).map(key => (
                    <div key={key}>
                      <span className="font-medium">{key.replace(/_/g, ' ')}:</span>{' '}
                      {typeof suggestion[key] === 'object' 
                        ? JSON.stringify(suggestion[key])
                        : String(suggestion[key])
                      }
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Additional metadata */}
      {(data.timestamp || data.llm_provider) && (
        <div className="bg-gradient-to-br from-gray-50 to-slate-50 border border-gray-200 rounded-lg p-4">
          <h4 className="text-sm font-semibold text-gray-700 mb-3 flex items-center gap-2">
            <span>ℹ️</span>
            <span>生成信息</span>
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {data.timestamp && (
              <div className="flex items-center gap-2">
                <span className="text-gray-600">⏰ 生成时间：</span>
                <span className="text-gray-800 font-medium">{formatTimestamp(data.timestamp)}</span>
              </div>
            )}
            {data.llm_provider && (
              <div className="flex items-center gap-2">
                <span className="text-gray-600">🤖 AI 模型：</span>
                <span className="text-gray-800 font-medium">{formatProviderName(data.llm_provider)}</span>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

const renderRawJSON = (data: any) => {
  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between bg-gradient-to-r from-blue-100 to-indigo-100 px-4 py-3 rounded-t-lg border-b-2 border-blue-300">
        <div className="flex items-center gap-2">
          <span className="text-xl">📊</span>
          <span className="text-sm font-semibold text-blue-900">完整分析数据</span>
        </div>
        <button
          onClick={() => {
            navigator.clipboard.writeText(JSON.stringify(data, null, 2))
            alert('✅ 数据已复制到剪贴板')
          }}
          className="text-xs px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors shadow-sm flex items-center gap-2"
        >
          <span>📋</span>
          <span>复制数据</span>
        </button>
      </div>
      <div className="bg-white rounded-b-lg border border-gray-200 shadow-sm">
        {renderStructuredData(data)}
      </div>
    </div>
  )
}

const renderStructuredData = (data: any, level: number = 0): JSX.Element => {
  if (data === null || data === undefined) {
    return <span className="text-gray-400 italic">null</span>
  }

  if (typeof data !== 'object') {
    return <span className="text-gray-800">{String(data)}</span>
  }

  if (Array.isArray(data)) {
    if (data.length === 0) {
      return <span className="text-gray-400 italic">[]</span>
    }

    return (
      <div className="space-y-2">
        {data.map((item, index) => (
          <div key={index} className={`${level > 0 ? 'ml-4' : ''} border-l-2 border-blue-200 pl-3`}>
            <div className="flex items-start gap-2">
              <span className="text-blue-600 font-semibold min-w-[30px]">[{index}]</span>
              <div className="flex-1">
                {typeof item === 'object' ? (
                  <div className="bg-blue-50 rounded-lg p-3 border border-blue-100">
                    {renderStructuredData(item, level + 1)}
                  </div>
                ) : (
                  <span className="text-gray-800">{String(item)}</span>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>
    )
  }

  // Object
  const entries = Object.entries(data)
  if (entries.length === 0) {
    return <span className="text-gray-400 italic">{'{}'}</span>
  }

  return (
    <div className="space-y-3">
      {entries.map(([key, value]) => (
        <div key={key} className={`${level > 0 ? 'ml-4' : 'p-4'} ${level === 0 ? 'border-b border-gray-100 last:border-b-0' : ''}`}>
          <div className="flex items-start gap-3">
            <div className="min-w-[200px]">
              <span className="text-sm font-semibold text-gray-700 bg-gray-100 px-3 py-1 rounded inline-block">
                {translateFieldName(key)}
              </span>
            </div>
            <div className="flex-1">
              {renderValueByType(value, level)}
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}

const renderValueByType = (value: any, level: number): JSX.Element => {
  if (value === null || value === undefined) {
    return <span className="text-gray-400 italic text-sm">null</span>
  }

  if (typeof value === 'boolean') {
    return (
      <span className={`text-sm font-medium px-2 py-1 rounded ${value ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
        {String(value)}
      </span>
    )
  }

  if (typeof value === 'number') {
    return <span className="text-purple-700 font-medium text-sm">{value}</span>
  }

  if (typeof value === 'string') {
    // Check if it's a URL
    if (value.startsWith('http://') || value.startsWith('https://')) {
      return (
        <a 
          href={value} 
          target="_blank" 
          rel="noopener noreferrer"
          className="text-blue-600 hover:underline text-sm break-all"
        >
          🔗 {value}
        </a>
      )
    }
    
    // Check if it's a long text
    if (value.length > 200) {
      return (
        <div className="bg-gray-50 rounded-lg p-3 border border-gray-200">
          <p className="text-sm text-gray-800 whitespace-pre-wrap leading-relaxed">{value}</p>
        </div>
      )
    }
    
    // Translate the value if possible
    const translatedValue = translateValue(value)
    return <span className="text-gray-800 text-sm">{translatedValue}</span>
  }

  if (Array.isArray(value)) {
    if (value.length === 0) {
      return <span className="text-gray-400 italic text-sm">空数组 []</span>
    }

    // Check if it's an array of simple values
    const isSimpleArray = value.every(item => typeof item !== 'object')
    
    if (isSimpleArray && value.length <= 5) {
      return (
        <div className="flex flex-wrap gap-2">
          {value.map((item, idx) => {
            const displayValue = typeof item === 'string' ? translateValue(item) : String(item)
            return (
              <span key={idx} className="bg-blue-100 text-blue-800 px-2 py-1 rounded text-sm">
                {displayValue}
              </span>
            )
          })}
        </div>
      )
    }

    return (
      <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg p-3 border border-blue-200">
        <div className="text-xs text-blue-700 font-medium mb-2">数组 ({value.length} 项)</div>
        {renderStructuredData(value, level + 1)}
      </div>
    )
  }

  if (typeof value === 'object') {
    return (
      <div className="bg-gradient-to-br from-gray-50 to-slate-50 rounded-lg p-3 border border-gray-200">
        {renderStructuredData(value, level + 1)}
      </div>
    )
  }

  return <span className="text-gray-800 text-sm">{String(value)}</span>
}
