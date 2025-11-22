/**
 * Ingredient Analysis Result Display Component
 */
import React from 'react'
import { AddToFavoriteButton } from '../AddToFavoriteButton'
import type { IngredientAnalysisResult, SearchResult, AnalysisResponse } from '../../types/analysis'

interface IngredientResultProps {
  result: IngredientAnalysisResult
  searchResults: SearchResult[]
  fullResult?: AnalysisResponse
}

export const IngredientResult: React.FC<IngredientResultProps> = ({
  result,
  searchResults,
  fullResult
}) => {
  return (
    <div className="space-y-6">
      {/* Basic Info Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">基本信息</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <span className="font-medium text-gray-700">中文名:</span>
            <span className="ml-2 text-gray-600">{result.basic_info.name_cn}</span>
          </div>
          <div>
            <span className="font-medium text-gray-700">英文名:</span>
            <span className="ml-2 text-gray-600">{result.basic_info.name_en}</span>
          </div>
          <div>
            <span className="font-medium text-gray-700">类别:</span>
            <span className="ml-2 text-gray-600">{result.basic_info.category}</span>
          </div>
          <div>
            <span className="font-medium text-gray-700">来源:</span>
            <span className="ml-2 text-gray-600">{result.basic_info.source}</span>
          </div>
          <div className="md:col-span-2">
            <span className="font-medium text-gray-700">描述:</span>
            <p className="mt-1 text-gray-600">{result.basic_info.description}</p>
          </div>
        </div>
      </div>

      {/* Properties Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">营养与功能特性</h3>
        <div className="space-y-3">
          <div>
            <h4 className="font-medium text-gray-700 mb-1">营养价值</h4>
            <p className="text-gray-600">{result.properties.nutritional_value}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">功能特性</h4>
            <ul className="list-disc list-inside text-gray-600 space-y-1">
              {result.properties.functional_properties.map((property, index) => (
                <li key={index}>{property}</li>
              ))}
            </ul>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">感官特性</h4>
            <p className="text-gray-600">{result.properties.sensory_properties}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">稳定性</h4>
            <p className="text-gray-600">{result.properties.stability}</p>
          </div>
        </div>
      </div>

      {/* Applications Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">应用场景</h3>
        <div className="space-y-4">
          {result.applications.map((application, index) => (
            <div key={index} className="border-l-4 border-green-500 pl-4">
              <h4 className="font-medium text-gray-900">{application.product_type}</h4>
              <div className="text-sm text-gray-600 space-y-1 mt-2">
                <p><span className="font-medium">用途:</span> {application.purpose}</p>
                <p><span className="font-medium">典型用量:</span> {application.typical_dosage}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Formulation Recommendations Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">配方建议</h3>
        <div className="space-y-3">
          <div>
            <h4 className="font-medium text-gray-700 mb-1">推荐用量范围</h4>
            <p className="text-gray-600">{result.formulation_recommendations.dosage_range}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">配伍性</h4>
            <p className="text-gray-600">{result.formulation_recommendations.compatibility}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">注意事项</h4>
            <p className="text-gray-600">{result.formulation_recommendations.precautions}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">加工工艺</h4>
            <p className="text-gray-600">{result.formulation_recommendations.processing}</p>
          </div>
        </div>
      </div>

      {/* Allergen Info Section */}
      <div className={`rounded-lg shadow p-6 ${
        result.allergen_info.is_allergen ? 'bg-red-50 border-2 border-red-200' : 'bg-white'
      }`}>
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          {result.allergen_info.is_allergen && (
            <span className="mr-2 text-red-600">⚠️</span>
          )}
          过敏原信息
        </h3>
        <div className="space-y-2">
          <div>
            <span className="font-medium text-gray-700">是否为过敏原:</span>
            <span className={`ml-2 px-2 py-1 rounded text-sm font-medium ${
              result.allergen_info.is_allergen
                ? 'bg-red-100 text-red-800'
                : 'bg-green-100 text-green-800'
            }`}>
              {result.allergen_info.is_allergen ? '是' : '否'}
            </span>
          </div>
          {result.allergen_info.is_allergen && (
            <>
              <div>
                <span className="font-medium text-gray-700">过敏原类型:</span>
                <span className="ml-2 text-gray-600">{result.allergen_info.allergen_type}</span>
              </div>
              <div>
                <span className="font-medium text-gray-700">标签要求:</span>
                <p className="mt-1 text-gray-600">{result.allergen_info.labeling_requirements}</p>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Regulatory Info Section */}
      <div className="bg-white rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">法规限制</h3>
        <div className="space-y-3">
          <div>
            <h4 className="font-medium text-gray-700 mb-1">使用限制</h4>
            <p className="text-gray-600">{result.regulatory_info.usage_restrictions}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">标签要求</h4>
            <p className="text-gray-600">{result.regulatory_info.labeling_requirements}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">相关标准</h4>
            <p className="text-gray-600">{result.regulatory_info.standards}</p>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 mb-1">认证要求</h4>
            <p className="text-gray-600">{result.regulatory_info.certifications}</p>
          </div>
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
            itemType="ingredient"
            itemId={fullResult.id || 'unknown'}
            title={`成分研究 - ${new Date().toLocaleDateString()}`}
            itemData={fullResult}
          />
        </div>
      )}
    </div>
  )
}
