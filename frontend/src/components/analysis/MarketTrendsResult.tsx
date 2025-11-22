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
  return (
    <div className="space-y-6">
      {/* Summary Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-3">市场概况</h3>
        <p className="text-gray-700 whitespace-pre-wrap">{result.summary}</p>
      </div>

      {/* Key Trends Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">关键趋势</h3>
        <div className="space-y-4">
          {result.key_trends.map((trend, index) => (
            <div key={index} className="border-l-4 border-blue-500 pl-4">
              <h4 className="font-medium text-gray-900 mb-1">{trend.name}</h4>
              <p className="text-gray-700 text-sm mb-2">{trend.description}</p>
              <span className="inline-block px-2 py-1 text-xs font-medium bg-blue-100 text-blue-800 rounded">
                影响: {trend.impact}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Opportunities Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">市场机会</h3>
        <div className="space-y-4">
          {result.opportunities.map((opportunity, index) => (
            <div key={index} className="border-l-4 border-green-500 pl-4">
              <p className="text-gray-700 mb-2">{opportunity.description}</p>
              <div className="text-sm text-gray-600 space-y-1">
                <p><span className="font-medium">目标人群:</span> {opportunity.target_audience}</p>
                <p><span className="font-medium">建议:</span> {opportunity.recommendation}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Risks Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">潜在风险</h3>
        <div className="space-y-4">
          {result.risks.map((risk, index) => (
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
      </div>

      {/* Search Results Section */}
      {searchResults.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">参考来源</h3>
          <div className="space-y-3">
            {searchResults.slice(0, 5).map((result, index) => (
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
