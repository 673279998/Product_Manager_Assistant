"""
Pydantic schemas for analysis API
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class AnalysisRequest(BaseModel):
    """Base request for analysis"""
    query: str = Field(..., description="Query or subject for analysis")
    llm_provider: str = Field(..., description="LLM provider to use")
    project_id: Optional[str] = Field(None, description="Optional project ID to associate with")
    search_provider: str = Field("auto", description="Search provider to use")
    num_results: int = Field(10, ge=1, le=50, description="Number of search results")
    mcp_servers: Optional[List[str]] = Field(None, description="List of MCP server names to use (only when search_provider is 'mcp')")


class MarketTrendsRequest(AnalysisRequest):
    """Request for market trends analysis"""
    pass


class CompetitorAnalysisRequest(BaseModel):
    """Request for competitor analysis"""
    competitor_name: str = Field(..., description="Name of competitor or product")
    llm_provider: str = Field(..., description="LLM provider to use")
    project_id: Optional[str] = Field(None, description="Optional project ID")
    search_provider: str = Field("auto", description="Search provider to use")
    num_results: int = Field(10, ge=1, le=50, description="Number of search results")
    mcp_servers: Optional[List[str]] = Field(None, description="List of MCP server names to use (only when search_provider is 'mcp')")


class ConsumerInsightsRequest(BaseModel):
    """Request for consumer insights analysis"""
    target_audience: str = Field(..., description="Description of target audience")
    llm_provider: str = Field(..., description="LLM provider to use")
    project_id: Optional[str] = Field(None, description="Optional project ID")
    search_provider: str = Field("auto", description="Search provider to use")
    num_results: int = Field(10, ge=1, le=50, description="Number of search results")
    mcp_servers: Optional[List[str]] = Field(None, description="List of MCP server names to use (only when search_provider is 'mcp')")


class IngredientAnalysisRequest(BaseModel):
    """Request for ingredient analysis"""
    ingredient_name: str = Field(..., description="Name of ingredient")
    llm_provider: str = Field(..., description="LLM provider to use")
    project_id: Optional[str] = Field(None, description="Optional project ID")
    search_provider: str = Field("auto", description="Search provider to use")
    num_results: int = Field(10, ge=1, le=50, description="Number of search results")
    mcp_servers: Optional[List[str]] = Field(None, description="List of MCP server names to use (only when search_provider is 'mcp')")


class SearchResultSchema(BaseModel):
    """Schema for search result"""
    title: Optional[str] = None
    url: Optional[str] = None
    snippet: Optional[str] = None
    source: Optional[str] = None


class MarketTrendItem(BaseModel):
    """Market trend item"""
    name: str
    description: str
    impact: str


class OpportunityItem(BaseModel):
    """Market opportunity item"""
    description: str
    target_audience: str
    recommendation: str


class RiskItem(BaseModel):
    """Market risk item"""
    description: str
    severity: str
    mitigation: str


class MarketAnalysisResult(BaseModel):
    """Structured market analysis result"""
    summary: str
    key_trends: List[MarketTrendItem]
    opportunities: List[OpportunityItem]
    risks: List[RiskItem]


class CompetitorOverview(BaseModel):
    """Competitor overview"""
    brand_intro: str
    product_lines: List[str]
    positioning: str


class StrengthWeaknessItem(BaseModel):
    """Strength or weakness item"""
    name: str
    description: str


class CompetitorComparison(BaseModel):
    """Competitor comparison"""
    product_features: str
    pricing: str
    target_audience: str
    marketing: str


class StrategyRecommendation(BaseModel):
    """Strategy recommendation"""
    strategy: str
    expected_impact: str


class CompetitorAnalysisResult(BaseModel):
    """Structured competitor analysis result"""
    overview: CompetitorOverview
    strengths: List[StrengthWeaknessItem]
    weaknesses: List[StrengthWeaknessItem]
    comparison: CompetitorComparison
    strategy_recommendations: List[StrategyRecommendation]


class Demographics(BaseModel):
    """Demographics information"""
    age_range: str
    gender: str
    income_level: str
    location: str
    education: str


class Psychographics(BaseModel):
    """Psychographics information"""
    values: str
    lifestyle: str
    interests: List[str]
    consumption_attitude: str


class PainPoint(BaseModel):
    """Consumer pain point"""
    description: str
    importance: str


class ConsumerPreferences(BaseModel):
    """Consumer preferences"""
    product_features: str
    flavors: str
    packaging: str
    price_sensitivity: str
    purchase_channels: str


class ProductRecommendation(BaseModel):
    """Product recommendation"""
    recommendation: str
    rationale: str
    acceptance_potential: str


class ConsumerInsightsResult(BaseModel):
    """Structured consumer insights result"""
    demographics: Demographics
    psychographics: Psychographics
    pain_points: List[PainPoint]
    preferences: ConsumerPreferences
    product_recommendations: List[ProductRecommendation]


class IngredientBasicInfo(BaseModel):
    """Ingredient basic information"""
    name_cn: str
    name_en: str
    category: str
    source: str
    description: str


class IngredientProperties(BaseModel):
    """Ingredient properties"""
    nutritional_value: str
    functional_properties: List[str]
    sensory_properties: str
    stability: str


class IngredientApplication(BaseModel):
    """Ingredient application"""
    product_type: str
    purpose: str
    typical_dosage: str


class FormulationRecommendations(BaseModel):
    """Formulation recommendations"""
    dosage_range: str
    compatibility: str
    precautions: str
    processing: str


class AllergenInfo(BaseModel):
    """Allergen information"""
    is_allergen: bool
    allergen_type: str
    labeling_requirements: str


class RegulatoryInfo(BaseModel):
    """Regulatory information"""
    usage_restrictions: str
    labeling_requirements: str
    standards: str
    certifications: str


class IngredientAnalysisResult(BaseModel):
    """Structured ingredient analysis result"""
    basic_info: IngredientBasicInfo
    properties: IngredientProperties
    applications: List[IngredientApplication]
    formulation_recommendations: FormulationRecommendations
    allergen_info: AllergenInfo
    regulatory_info: RegulatoryInfo


class AnalysisResponse(BaseModel):
    """Generic analysis response"""
    id: Optional[str]
    type: str
    query: str
    search_results: List[SearchResultSchema]
    analysis: Dict[str, Any]
    created_at: str
    
    class Config:
        from_attributes = True


class AnalysisListResponse(BaseModel):
    """Response for listing analyses"""
    analyses: List[AnalysisResponse]
    total: int
