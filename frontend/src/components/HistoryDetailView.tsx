/**
 * History Detail View Component
 * Renders analysis results in a user-friendly format
 */
import React from 'react'
import type { History } from '../types/history'

interface HistoryDetailViewProps {
  history: History
}

export const HistoryDetailView: React.FC<HistoryDetailViewProps> = ({ history }) => {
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
    
    // Render based on action type
    switch (history.action_type) {
      case 'market_trends':
      case 'competitor':
      case 'consumer_insights':
      case 'ingredient':
        return renderAnalysisResult(resultData)
      
      case 'innovation':
        return renderInnovationResult(resultData)
      
      default:
        return renderRawJSON(resultData)
    }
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

const renderAnalysisResult = (data: any) => {
  const analysis = data.analysis || {}
  
  return (
    <div className="space-y-4">
      {/* Summary */}
      {analysis.summary && (
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-2">📋 摘要</h4>
          <p className="text-gray-800 whitespace-pre-wrap">{analysis.summary}</p>
        </div>
      )}
      
      {/* Key Findings */}
      {analysis.key_findings && analysis.key_findings.length > 0 && (
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-2">🔍 关键发现</h4>
          <ul className="list-disc list-inside space-y-1">
            {analysis.key_findings.map((finding: string, index: number) => (
              <li key={index} className="text-gray-800">{finding}</li>
            ))}
          </ul>
        </div>
      )}
      
      {/* Recommendations */}
      {analysis.recommendations && analysis.recommendations.length > 0 && (
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-2">💡 建议</h4>
          <ul className="list-disc list-inside space-y-1">
            {analysis.recommendations.map((rec: string, index: number) => (
              <li key={index} className="text-gray-800">{rec}</li>
            ))}
          </ul>
        </div>
      )}
      
      {/* Search Results */}
      {data.search_results && data.search_results.length > 0 && (
        <div>
          <h4 className="text-sm font-semibold text-gray-700 mb-2">🔗 参考来源</h4>
          <div className="space-y-2">
            {data.search_results.slice(0, 5).map((result: any, index: number) => (
              <div key={index} className="bg-gray-50 rounded p-3">
                <a 
                  href={result.url} 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="text-blue-600 hover:underline font-medium text-sm"
                >
                  {result.title}
                </a>
                {result.snippet && (
                  <p className="text-xs text-gray-600 mt-1">{result.snippet}</p>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

const renderInnovationResult = (data: any) => {
  const suggestions = data.suggestions || []
  
  return (
    <div className="space-y-4">
      <h4 className="text-sm font-semibold text-gray-700 mb-2">
        💡 创新建议 ({suggestions.length} 个)
      </h4>
      
      <div className="space-y-4">
        {suggestions.map((suggestion: any, index: number) => (
          <div key={index} className="bg-gray-50 rounded-lg p-4 border border-gray-200">
            <h5 className="font-semibold text-gray-900 mb-2">
              {index + 1}. {suggestion.name}
            </h5>
            
            {suggestion.description && (
              <p className="text-gray-700 text-sm mb-3">{suggestion.description}</p>
            )}
            
            {suggestion.key_features && suggestion.key_features.length > 0 && (
              <div className="mb-3">
                <p className="text-xs font-medium text-gray-600 mb-1">核心特点：</p>
                <ul className="list-disc list-inside text-sm text-gray-700 space-y-1">
                  {suggestion.key_features.map((feature: string, idx: number) => (
                    <li key={idx}>{feature}</li>
                  ))}
                </ul>
              </div>
            )}
            
            {suggestion.target_audience && (
              <p className="text-xs text-gray-600">
                <span className="font-medium">目标人群：</span> {suggestion.target_audience}
              </p>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}

const renderRawJSON = (data: any) => {
  return (
    <div className="bg-gray-50 rounded-lg p-4">
      <pre className="text-xs text-gray-800 whitespace-pre-wrap overflow-x-auto">
        {JSON.stringify(data, null, 2)}
      </pre>
    </div>
  )
}
