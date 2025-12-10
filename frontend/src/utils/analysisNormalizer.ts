/**
 * Analysis Data Normalizer
 * 
 * 标准化分析数据，处理中文键名到英文键名的映射
 * 确保前端组件能正确显示后端返回的数据
 */

import type {
  MarketAnalysisResult,
  CompetitorAnalysisResult,
  ConsumerInsightsResult,
  IngredientAnalysisResult
} from '../types/analysis'

/**
 * 标准化分析数据
 * @param analysis 原始分析数据
 * @param type 分析类型
 * @returns 标准化后的数据
 */
export const normalizeAnalysisData = (analysis: any, type?: string): any => {
  if (!analysis || typeof analysis !== 'object') {
    return {}
  }

  const normalized = { ...analysis }

  // 根据分析类型进行标准化
  switch (type) {
    case 'market_trends':
      normalizeMarketTrendsData(normalized)
      break
    case 'competitor':
      normalizeCompetitorAnalysisData(normalized)
      break
    case 'consumer_insights':
      normalizeConsumerInsightsData(normalized)
      break
    case 'ingredient':
      normalizeIngredientAnalysisData(normalized)
      break
    default:
      // 未知类型，尝试通用标准化
      normalizeGenericAnalysisData(normalized)
  }

  // 确保数组字段始终为数组
  ensureArrayFields(normalized, type)

  return normalized
}

/**
 * 标准化市场趋势分析数据
 */
const normalizeMarketTrendsData = (data: any) => {
  // 映射中文键名到英文键名
  if (data['市场概况'] && !data.summary) {
    data.summary = data['市场概况']
  }
  if (data['关键趋势'] && !data.key_trends) {
    data.key_trends = data['关键趋势']
  }
  if (data['市场机会'] && !data.opportunities) {
    data.opportunities = data['市场机会']
  }
  if (data['潜在风险'] && !data.risks) {
    data.risks = data['潜在风险']
  }
  if (data['消费者洞察'] && !data.consumer_insights) {
    data.consumer_insights = data['消费者洞察']
  }

  // 标准化趋势项目
  if (Array.isArray(data.key_trends)) {
    data.key_trends = data.key_trends.map((trend: any) => ({
      name: trend.name || trend['名称'] || trend['趋势名称'] || '未命名趋势',
      description: trend.description || trend['描述'] || trend['趋势描述'] || '',
      impact: trend.impact || trend['影响'] || trend['影响程度'] || '未知'
    }))
  }

  // 标准化机会项目
  if (Array.isArray(data.opportunities)) {
    data.opportunities = data.opportunities.map((opp: any) => ({
      description: opp.description || opp['描述'] || opp['机会描述'] || '',
      target_audience: opp.target_audience || opp['目标人群'] || opp['目标受众'] || '未知',
      recommendation: opp.recommendation || opp['建议'] || opp['推荐行动'] || ''
    }))
  }

  // 标准化风险项目
  if (Array.isArray(data.risks)) {
    data.risks = data.risks.map((risk: any) => ({
      description: risk.description || risk['描述'] || risk['风险描述'] || '',
      severity: risk.severity || risk['严重程度'] || risk['风险级别'] || '中',
      mitigation: risk.mitigation || risk['缓解措施'] || risk['应对策略'] || ''
    }))
  }
}

/**
 * 标准化竞品分析数据
 */
const normalizeCompetitorAnalysisData = (data: any) => {
  // 映射中文键名到英文键名
  if (data['竞争对手概况'] && !data.overview) {
    data.overview = data['竞争对手概况']
  }
  if (data['优势'] && !data.strengths) {
    data.strengths = data['优势']
  }
  if (data['劣势'] && !data.weaknesses) {
    data.weaknesses = data['劣势']
  }
  if (data['对比分析'] && !data.comparison) {
    data.comparison = data['对比分析']
  }
  if (data['战略建议'] && !data.strategy_recommendations) {
    data.strategy_recommendations = data['战略建议']
  }

  // 标准化优劣势项目
  if (Array.isArray(data.strengths)) {
    data.strengths = data.strengths.map((item: any) => ({
      name: item.name || item['名称'] || item['优势名称'] || '未命名优势',
      description: item.description || item['描述'] || item['优势描述'] || ''
    }))
  }

  if (Array.isArray(data.weaknesses)) {
    data.weaknesses = data.weaknesses.map((item: any) => ({
      name: item.name || item['名称'] || item['劣势名称'] || '未命名劣势',
      description: item.description || item['描述'] || item['劣势描述'] || ''
    }))
  }

  // 标准化战略建议
  if (Array.isArray(data.strategy_recommendations)) {
    data.strategy_recommendations = data.strategy_recommendations.map((rec: any) => ({
      strategy: rec.strategy || rec['战略'] || rec['建议战略'] || '',
      expected_impact: rec.expected_impact || rec['预期影响'] || rec['预期效果'] || ''
    }))
  }
}

/**
 * 标准化消费者洞察数据
 */
const normalizeConsumerInsightsData = (data: any) => {
  // 映射中文键名到英文键名
  if (data['人口统计'] && !data.demographics) {
    data.demographics = data['人口统计']
  }
  if (data['心理特征'] && !data.psychographics) {
    data.psychographics = data['心理特征']
  }
  if (data['痛点'] && !data.pain_points) {
    data.pain_points = data['痛点']
  }
  if (data['偏好'] && !data.preferences) {
    data.preferences = data['偏好']
  }
  if (data['产品建议'] && !data.product_recommendations) {
    data.product_recommendations = data['产品建议']
  }
}

/**
 * 标准化成分分析数据
 */
const normalizeIngredientAnalysisData = (data: any) => {
  // 映射中文键名到英文键名
  if (data['基本信息'] && !data.basic_info) {
    data.basic_info = data['基本信息']
  }
  if (data['特性'] && !data.properties) {
    data.properties = data['特性']
  }
  if (data['应用场景'] && !data.applications) {
    data.applications = data['应用场景']
  }
  if (data['配方建议'] && !data.formulation_recommendations) {
    data.formulation_recommendations = data['配方建议']
  }
  if (data['过敏原信息'] && !data.allergen_info) {
    data.allergen_info = data['过敏原信息']
  }
  if (data['法规信息'] && !data.regulatory_info) {
    data.regulatory_info = data['法规信息']
  }
}

/**
 * 通用分析数据标准化
 */
const normalizeGenericAnalysisData = (data: any) => {
  // 尝试识别常见的中文键名并映射
  const mappings = {
    '摘要': 'summary',
    '总结': 'summary',
    '概述': 'overview',
    '建议': 'recommendations',
    '结论': 'conclusions',
    '发现': 'findings',
    '数据': 'data',
    '分析': 'analysis',
    '结果': 'results'
  }

  Object.entries(mappings).forEach(([chineseKey, englishKey]) => {
    if (data[chineseKey] && !data[englishKey]) {
      data[englishKey] = data[chineseKey]
    }
  })
}

/**
 * 确保数组字段始终为数组
 */
const ensureArrayFields = (data: any, type?: string) => {
  const arrayFields = getArrayFieldsByType(type)
  
  arrayFields.forEach((field: string) => {
    if (data[field] && !Array.isArray(data[field])) {
      // 如果是字符串，尝试按换行符分割
      if (typeof data[field] === 'string') {
        data[field] = data[field].split('\n').filter((item: string) => item.trim())
      } else {
        // 其他类型转换为数组
        data[field] = [data[field]]
      }
    } else if (!data[field]) {
      // 如果字段不存在，设置为空数组
      data[field] = []
    }
  })
}

/**
 * 根据分析类型获取数组字段列表
 */
const getArrayFieldsByType = (type?: string): string[] => {
  switch (type) {
    case 'market_trends':
      return ['key_trends', 'opportunities', 'risks']
    case 'competitor':
      return ['strengths', 'weaknesses', 'strategy_recommendations']
    case 'consumer_insights':
      return ['pain_points', 'product_recommendations']
    case 'ingredient':
      return ['applications']
    default:
      return []
  }
}

/**
 * 验证分析数据是否符合基本格式要求
 * @param data 分析数据
 * @param type 分析类型
 * @returns 验证结果和错误信息
 */
export const validateAnalysisData = (data: any, type?: string): { isValid: boolean; errors: string[] } => {
  const errors: string[] = []

  if (!data || typeof data !== 'object') {
    errors.push('数据为空或格式不正确')
    return { isValid: false, errors }
  }

  // 根据类型进行验证
  switch (type) {
    case 'market_trends':
      if (!data.summary && !data['市场概况']) {
        errors.push('缺少市场概况(summary)字段')
      }
      break
    case 'competitor':
      if (!data.overview && !data['竞争对手概况']) {
        errors.push('缺少竞争对手概况(overview)字段')
      }
      break
    case 'consumer_insights':
      if (!data.demographics && !data['人口统计']) {
        errors.push('缺少人口统计(demographics)字段')
      }
      break
    case 'ingredient':
      if (!data.basic_info && !data['基本信息']) {
        errors.push('缺少基本信息(basic_info)字段')
      }
      break
  }

  return {
    isValid: errors.length === 0,
    errors
  }
}

/**
 * 获取调试信息，用于诊断数据问题
 */
export const getAnalysisDebugInfo = (data: any, type?: string): any => {
  return {
    type,
    keys: Object.keys(data || {}),
    hasSummary: !!(data?.summary || data?.['市场概况']),
    hasKeyTrends: !!(data?.key_trends || data?.['关键趋势']),
    normalized: normalizeAnalysisData(data, type),
    validation: validateAnalysisData(data, type)
  }
}
