/**
 * Competitor Analysis Result Display Component
 */
import React from 'react'
import { AddToFavoriteButton } from '../AddToFavoriteButton'
import type { CompetitorAnalysisResult, SearchResult, AnalysisResponse } from '../../types/analysis'

interface CompetitorResultProps {
  result: CompetitorAnalysisResult
  searchResults: SearchResult[]
  fullResult?: AnalysisResponse
}

export const CompetitorResult: React.FC<CompetitorResultProps> = ({
  result,
  searchResults,
  fullResult
}) => {
  return (
    <div className="space-y-6">
      {/* Overview Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">竞品概况</h3>
        <div className="space-y-3">
          <div>
            <h4 className="font-medium text-gray-700 mb-1">品牌介绍</h4>
            <p className="text-gray-600">{result.overview.brand_intro}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">产品线</h4>
            <ul className="list-disc list-inside text-gray-600 space-y-1">
              {result.overview.product_lines.map((line, index) => (
                <li key={index}>{line}</li>
              ))}
            </ul>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">市场定位</h4>
            <p className="text-gray-600">{result.overview.positioning}</p>
          </div>
        </div>
      </div>

      {/* Strengths and Weaknesses */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Strengths */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">竞争优势</h3>
          <div className="space-y-3">
            {result.strengths.map((strength, index) => (
              <div key={index} className="border-l-4 border-green-500 pl-3">
                <h4 className="font-medium text-gray-900">{strength.name}</h4>
                <p className="text-sm text-gray-600 mt-1">{strength.description}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Weaknesses */}
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">竞争劣势</h3>
          <div className="space-y-3">
            {result.weaknesses.map((weakness, index) => (
              <div key={index} className="border-l-4 border-red-500 pl-3">
                <h4 className="font-medium text-gray-900">{weakness.name}</h4>
                <p className="text-sm text-gray-600 mt-1">{weakness.description}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Comparison Table */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">对比分析</h3>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  维度
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  分析
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              <tr>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  产品特点
                </td>
                <td className="px-6 py-4 text-sm text-gray-600">
                  {result.comparison.product_features}
                </td>
              </tr>
              <tr>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  定价策略
                </td>
                <td className="px-6 py-4 text-sm text-gray-600">
                  {result.comparison.pricing}
                </td>
              </tr>
              <tr>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  目标人群
                </td>
                <td className="px-6 py-4 text-sm text-gray-600">
                  {result.comparison.target_audience}
                </td>
              </tr>
              <tr>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  营销策略
                </td>
                <td className="px-6 py-4 text-sm text-gray-600">
                  {result.comparison.marketing}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      {/* Strategy Recommendations */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">竞争策略建议</h3>
        <div className="space-y-4">
          {result.strategy_recommendations.map((recommendation, index) => (
            <div key={index} className="border-l-4 border-blue-500 pl-4">
              <h4 className="font-medium text-gray-900 mb-2">{recommendation.strategy}</h4>
              <p className="text-sm text-gray-600">
                <span className="font-medium">预期影响:</span> {recommendation.expected_impact}
              </p>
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
            itemType="competitor"
            itemId={fullResult.id || 'unknown'}
            title={`竞品分析 - ${new Date().toLocaleDateString()}`}
            itemData={fullResult}
          />
        </div>
      )}
    </div>
  )
}
