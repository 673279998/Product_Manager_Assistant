/**
 * Consumer Insights Analysis Result Display Component
 */
import React from 'react'
import { AddToFavoriteButton } from '../AddToFavoriteButton'
import type { ConsumerInsightsResult as ConsumerInsightsResultType, SearchResult, AnalysisResponse } from '../../types/analysis'

interface ConsumerInsightsResultProps {
  result: ConsumerInsightsResultType
  searchResults: SearchResult[]
  fullResult?: AnalysisResponse
}

export const ConsumerInsightsResult: React.FC<ConsumerInsightsResultProps> = ({
  result,
  searchResults,
  fullResult
}) => {
  return (
    <div className="space-y-6">
      {/* Demographics Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">人口统计特征</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <span className="font-medium text-gray-700">年龄范围:</span>
            <span className="ml-2 text-gray-600">{result.demographics.age_range}</span>
          </div>
          <div>
            <span className="font-medium text-gray-700">性别:</span>
            <span className="ml-2 text-gray-600">{result.demographics.gender}</span>
          </div>
          <div>
            <span className="font-medium text-gray-700">收入水平:</span>
            <span className="ml-2 text-gray-600">{result.demographics.income_level}</span>
          </div>
          <div>
            <span className="font-medium text-gray-700">地域:</span>
            <span className="ml-2 text-gray-600">{result.demographics.location}</span>
          </div>
          <div className="md:col-span-2">
            <span className="font-medium text-gray-700">教育程度:</span>
            <span className="ml-2 text-gray-600">{result.demographics.education}</span>
          </div>
        </div>
      </div>

      {/* Psychographics Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">心理特征与生活方式</h3>
        <div className="space-y-3">
          <div>
            <h4 className="font-medium text-gray-700 mb-1">价值观</h4>
            <p className="text-gray-600">{result.psychographics.values}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">生活方式</h4>
            <p className="text-gray-600">{result.psychographics.lifestyle}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">兴趣爱好</h4>
            <ul className="list-disc list-inside text-gray-600 space-y-1">
              {result.psychographics.interests.map((interest, index) => (
                <li key={index}>{interest}</li>
              ))}
            </ul>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">消费态度</h4>
            <p className="text-gray-600">{result.psychographics.consumption_attitude}</p>
          </div>
        </div>
      </div>

      {/* Pain Points Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">痛点与需求</h3>
        <div className="space-y-3">
          {result.pain_points.map((painPoint, index) => (
            <div key={index} className="border-l-4 border-orange-500 pl-4">
              <p className="text-gray-700">{painPoint.description}</p>
              <span className={`inline-block mt-2 px-2 py-1 text-xs font-medium rounded ${
                painPoint.importance === '高' ? 'bg-red-100 text-red-800' :
                painPoint.importance === '中' ? 'bg-yellow-100 text-yellow-800' :
                'bg-gray-100 text-gray-800'
              }`}>
                重要性: {painPoint.importance}
              </span>
            </div>
          ))}
        </div>
      </div>

      {/* Preferences Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">产品偏好</h3>
        <div className="space-y-3">
          <div>
            <h4 className="font-medium text-gray-700 mb-1">产品特点偏好</h4>
            <p className="text-gray-600">{result.preferences.product_features}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">口味偏好</h4>
            <p className="text-gray-600">{result.preferences.flavors}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">包装偏好</h4>
            <p className="text-gray-600">{result.preferences.packaging}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">价格敏感度</h4>
            <p className="text-gray-600">{result.preferences.price_sensitivity}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">购买渠道</h4>
            <p className="text-gray-600">{result.preferences.purchase_channels}</p>
          </div>
        </div>
      </div>

      {/* Product Recommendations Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">产品开发建议</h3>
        <div className="space-y-4">
          {result.product_recommendations.map((recommendation, index) => (
            <div key={index} className="border-l-4 border-blue-500 pl-4">
              <h4 className="font-medium text-gray-900 mb-2">{recommendation.recommendation}</h4>
              <div className="text-sm text-gray-600 space-y-1">
                <p><span className="font-medium">理由:</span> {recommendation.rationale}</p>
                <p><span className="font-medium">接受度预期:</span> {recommendation.acceptance_potential}</p>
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
            itemType="consumer_insights"
            itemId={fullResult.id || 'unknown'}
            title={`消费者洞察 - ${new Date().toLocaleDateString()}`}
            itemData={fullResult}
          />
        </div>
      )}
    </div>
  )
}
