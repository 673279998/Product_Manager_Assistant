/**
 * Analysis types
 */

export type AnalysisType = 'market_trends' | 'competitor' | 'consumer_insights' | 'ingredient'

export interface SearchResult {
  title: string
  url: string
  snippet: string
  source: string
}

// Market Trends
export interface MarketTrendItem {
  name: string
  description: string
  impact: string
}

export interface OpportunityItem {
  description: string
  target_audience: string
  recommendation: string
}

export interface RiskItem {
  description: string
  severity: string
  mitigation: string
}

export interface MarketAnalysisResult {
  summary: string
  key_trends: MarketTrendItem[]
  opportunities: OpportunityItem[]
  risks: RiskItem[]
}

// Competitor Analysis
export interface CompetitorOverview {
  brand_intro: string
  product_lines: string[]
  positioning: string
}

export interface StrengthWeaknessItem {
  name: string
  description: string
}

export interface CompetitorComparison {
  product_features: string
  pricing: string
  target_audience: string
  marketing: string
}

export interface StrategyRecommendation {
  strategy: string
  expected_impact: string
}

export interface CompetitorAnalysisResult {
  overview: CompetitorOverview
  strengths: StrengthWeaknessItem[]
  weaknesses: StrengthWeaknessItem[]
  comparison: CompetitorComparison
  strategy_recommendations: StrategyRecommendation[]
}

// Consumer Insights
export interface Demographics {
  age_range: string
  gender: string
  income_level: string
  location: string
  education: string
}

export interface Psychographics {
  values: string
  lifestyle: string
  interests: string[]
  consumption_attitude: string
}

export interface PainPoint {
  description: string
  importance: string
}

export interface ConsumerPreferences {
  product_features: string
  flavors: string
  packaging: string
  price_sensitivity: string
  purchase_channels: string
}

export interface ProductRecommendation {
  recommendation: string
  rationale: string
  acceptance_potential: string
}

export interface ConsumerInsightsResult {
  demographics: Demographics
  psychographics: Psychographics
  pain_points: PainPoint[]
  preferences: ConsumerPreferences
  product_recommendations: ProductRecommendation[]
}

// Ingredient Analysis
export interface IngredientBasicInfo {
  name_cn: string
  name_en: string
  category: string
  source: string
  description: string
}

export interface IngredientProperties {
  nutritional_value: string
  functional_properties: string[]
  sensory_properties: string
  stability: string
}

export interface IngredientApplication {
  product_type: string
  purpose: string
  typical_dosage: string
}

export interface FormulationRecommendations {
  dosage_range: string
  compatibility: string
  precautions: string
  processing: string
}

export interface AllergenInfo {
  is_allergen: boolean
  allergen_type: string
  labeling_requirements: string
}

export interface RegulatoryInfo {
  usage_restrictions: string
  labeling_requirements: string
  standards: string
  certifications: string
}

export interface IngredientAnalysisResult {
  basic_info: IngredientBasicInfo
  properties: IngredientProperties
  applications: IngredientApplication[]
  formulation_recommendations: FormulationRecommendations
  allergen_info: AllergenInfo
  regulatory_info: RegulatoryInfo
}

// Generic Analysis Response
export interface AnalysisResponse {
  id?: string
  type: AnalysisType
  query: string
  search_results: SearchResult[]
  analysis: MarketAnalysisResult | CompetitorAnalysisResult | ConsumerInsightsResult | IngredientAnalysisResult
  created_at: string
}

// Request types
export interface MarketTrendsRequest {
  query: string
  llm_provider: string
  project_id?: string
  search_provider?: string
  num_results?: number
  mcp_servers?: string[]
}

export interface CompetitorAnalysisRequest {
  competitor_name: string
  llm_provider: string
  project_id?: string
  search_provider?: string
  num_results?: number
  mcp_servers?: string[]
}

export interface ConsumerInsightsRequest {
  target_audience: string
  llm_provider: string
  project_id?: string
  search_provider?: string
  num_results?: number
  mcp_servers?: string[]
}

export interface IngredientAnalysisRequest {
  ingredient_name: string
  llm_provider: string
  project_id?: string
  search_provider?: string
  num_results?: number
  mcp_servers?: string[]
}
