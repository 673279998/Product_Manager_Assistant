/**
 * Market Trends Analysis Result Display Component
 */
import React from 'react'
import { AddToFavoriteButton } from '../AddToFavoriteButton'
import type { MarketAnalysisResult, SearchResult, AnalysisResponse } from '../../types/analysis'

interface MarketTrendsResultProps {
  result: MarketAnalysisResult
  searchResults: SearchResult[]
  fullResult?: AnalysisResponse
}

export const MarketTrendsResult: React.FC<MarketTrendsResultProps> = ({
  result,
  searchResults,
  fullResult
}) => {
  // Enhanced guard clause with better error handling
  const hasValidData = () => {
    if (!result || typeof result !== 'object') return false
    if (Object.keys(result).length === 0) return false
    // Check for at least some meaningful data
    const hasSummary = !!result.summary
    const hasKeyTrends = Array.isArray(result.key_trends) && result.key_trends.length > 0
    const hasOpportunities = Array.isArray(result.opportunities) && result.opportunities.length > 0
    const hasRisks = Array.isArray(result.risks) && result.risks.length > 0
    
    return hasSummary || hasKeyTrends || hasOpportunities || hasRisks
  }

  if (!hasValidData()) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="text-center">
          <p className="text-gray-500 mb-2">暂无分析结果或数据格式不正确</p>
          <div className="text-xs text-gray-400 bg-gray-50 p-3 rounded-lg text-left">
            <p className="mb-1">调试信息:</p>
            <p>数据是否存在: {result ? '是' : '否'}</p>
            <p>数据键名: {result ? Object.keys(result).join(', ') : '无'}</p>
            <p>是否有summary: {result?.summary ? '是' : '否'}</p>
            <p>key_trends类型: {Array.isArray(result?.key_trends) ? '数组' : typeof result?.key_trends}</p>
            {result && (
              <pre className="mt-2 text-xs overflow-auto max-h-40">
                {JSON.stringify(result, null, 2)}
              </pre>
            )}
          </div>
        </div>
      </div>
    )
  }

  // Ensure arrays exist to prevent mapping errors
  const keyTrends = Array.isArray(result.key_trends) ? result.key_trends : []
  const opportunities = Array.isArray(result.opportunities) ? result.opportunities : []
  const risks = Array.isArray(result.risks) ? result.risks : []
  const safeSearchResults = Array.isArray(searchResults) ? searchResults : []

  return (
    <div className="space-y-6">
      {/* Summary Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-3">市场概况</h3>
        <p className="text-gray-700 whitespace-pre-wrap">{result.summary || '暂无概况'}</p>
      </div>

      {/* Key Trends Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">关键趋势</h3>
        {keyTrends.length > 0 ? (
          <div className="space-y-4">
            {keyTrends.map((trend, index) => (
              <div key={index} className="border-l-4 border-blue-500 pl-4">
                <h4 className="font-medium text-gray-900 mb-1">{trend.name}</h4>
                <p className="text-gray-700 text-sm mb-2">{trend.description}</p>
                <span className="inline-block px-2 py-1 text-xs font-medium bg-blue-100 text-blue-800 rounded">
                  影响: {trend.impact}
                </span>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-gray-500 text-sm">暂无趋势数据</p>
        )}
      </div>

      {/* Opportunities Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">市场机会</h3>
        {opportunities.length > 0 ? (
          <div className="space-y-4">
            {opportunities.map((opportunity, index) => (
              <div key={index} className="border-l-4 border-green-500 pl-4">
                <p className="text-gray-700 mb-2">{opportunity.description}</p>
                <div className="text-sm text-gray-600 space-y-1">
                  <p><span className="font-medium">目标人群:</span> {opportunity.target_audience}</p>
                  <p><span className="font-medium">建议:</span> {opportunity.recommendation}</p>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-gray-500 text-sm">暂无机会数据</p>
        )}
      </div>

      {/* Risks Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">潜在风险</h3>
        {risks.length > 0 ? (
          <div className="space-y-4">
            {risks.map((risk, index) => (
              <div key={index} className="border-l-4 border-red-500 pl-4">
                <p className="text-gray-700 mb-2">{risk.description}</p>
                <div className="text-sm text-gray-600 space-y-1">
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
                  <p><span className="font-medium">缓解措施:</span> {risk.mitigation}</p>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-gray-500 text-sm">暂无风险数据</p>
        )}
      </div>

      {/* Search Results Section */}
      {safeSearchResults.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">参考来源</h3>
          <div className="space-y-3">
            {safeSearchResults.slice(0, 5).map((result, index) => (
              <div key={index} className="border-b border-gray-200 pb-3 last:border-b-0">
                <a
                  href={result.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-600 hover:text-blue-800 font-medium"
                >
                  {result.title}
                </a>
                <p className="text-sm text-gray-600 mt-1">{result.snippet}</p>
                <p className="text-xs text-gray-500 mt-1">来源: {result.source}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Add to Favorite Button */}
      {fullResult && (
        <div className="flex justify-end">
          <AddToFavoriteButton
            itemType="market_trends"
            itemId={fullResult.id || 'unknown'}
            title={`市场趋势分析 - ${new Date().toLocaleDateString()}`}
            itemData={fullResult}
          />
        </div>
      )}
    </div>
  )
}
