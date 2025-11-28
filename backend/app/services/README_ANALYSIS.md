# Analysis Service Documentation

## Overview

The `AnalysisService` provides comprehensive product analysis functionality by integrating LLM and search services. It supports four types of analysis:

1. **Market Trends Analysis** - Analyze market trends and opportunities
2. **Competitor Analysis** - Analyze competitor products and strategies
3. **Consumer Insights** - Understand target audience needs and preferences
4. **Ingredient Research** - Research food ingredients and formulation recommendations

## Architecture

```
AnalysisService
    ├── LLMService (for AI analysis)
    ├── SearchService (for data gathering)
    └── Database (for storing results)
```

## Features

### 1. Market Trends Analysis

Analyzes market trends based on search results and provides structured insights.

**Input:**
- Query: Market trend query (e.g., "2025年健康零食趋势")
- LLM Provider: Which LLM to use for analysis
- Project ID: Optional project association
- Search Provider: Which search engine to use
- Number of Results: How many search results to retrieve

**Output:**
```json
{
  "id": "analysis-uuid",
  "type": "market_trends",
  "query": "2025年健康零食趋势",
  "search_results": [...],
  "analysis": {
    "summary": "市场概况总结...",
    "key_trends": [
      {
        "name": "趋势名称",
        "description": "详细描述",
        "impact": "high/medium/low"
      }
    ],
    "opportunities": [
      {
        "description": "机会描述",
        "target_audience": "目标人群",
        "recommendation": "实施建议"
      }
    ],
    "risks": [
      {
        "description": "风险描述",
        "severity": "high/medium/low",
        "mitigation": "应对建议"
      }
    ]
  },
  "created_at": "2025-11-20T10:00:00Z"
}
```

### 2. Competitor Analysis

Analyzes competitor products, strengths, weaknesses, and provides competitive strategies.

**Input:**
- Competitor Name: Name of competitor or product
- LLM Provider, Project ID, Search Provider, Number of Results

**Output:**
```json
{
  "id": "analysis-uuid",
  "type": "competitor",
  "query": "某品牌",
  "search_results": [...],
  "analysis": {
    "overview": {
      "brand_intro": "品牌简介",
      "product_lines": ["产品线1", "产品线2"],
      "positioning": "市场定位"
    },
    "strengths": [
      {
        "name": "优势名称",
        "description": "详细说明"
      }
    ],
    "weaknesses": [
      {
        "name": "劣势名称",
        "description": "详细说明"
      }
    ],
    "comparison": {
      "product_features": "产品特点对比",
      "pricing": "定价策略对比",
      "target_audience": "目标人群对比",
      "marketing": "营销策略对比"
    },
    "strategy_recommendations": [
      {
        "strategy": "策略描述",
        "expected_impact": "预期效果"
      }
    ]
  },
  "created_at": "2025-11-20T10:00:00Z"
}
```

### 3. Consumer Insights Analysis

Analyzes target audience demographics, psychographics, pain points, and preferences.

**Input:**
- Target Audience: Description of target audience (e.g., "年轻白领")
- LLM Provider, Project ID, Search Provider, Number of Results

**Output:**
```json
{
  "id": "analysis-uuid",
  "type": "consumer_insights",
  "query": "年轻白领",
  "search_results": [...],
  "analysis": {
    "demographics": {
      "age_range": "25-35岁",
      "gender": "男女均衡",
      "income_level": "中高收入",
      "location": "一二线城市",
      "education": "本科及以上"
    },
    "psychographics": {
      "values": "追求健康、品质生活",
      "lifestyle": "快节奏、注重效率",
      "interests": ["健身", "旅游", "美食"],
      "consumption_attitude": "理性消费，注重性价比"
    },
    "pain_points": [
      {
        "description": "工作繁忙，缺乏时间准备健康餐食",
        "importance": "high"
      }
    ],
    "preferences": {
      "product_features": "便捷、健康、营养均衡",
      "flavors": "清淡、原味、少糖",
      "packaging": "便携、环保、精致",
      "price_sensitivity": "中等，愿意为品质付费",
      "purchase_channels": "线上电商、便利店"
    },
    "product_recommendations": [
      {
        "recommendation": "开发即食健康餐盒",
        "rationale": "满足快节奏生活需求",
        "acceptance_potential": "high"
      }
    ]
  },
  "created_at": "2025-11-20T10:00:00Z"
}
```

### 4. Ingredient Analysis

Analyzes food ingredients including nutritional properties, applications, allergens, and regulations.

**Input:**
- Ingredient Name: Name of ingredient (e.g., "燕麦")
- LLM Provider, Project ID, Search Provider, Number of Results

**Output:**
```json
{
  "id": "analysis-uuid",
  "type": "ingredient",
  "query": "燕麦",
  "search_results": [...],
  "analysis": {
    "basic_info": {
      "name_cn": "燕麦",
      "name_en": "Oat",
      "category": "谷物",
      "source": "植物",
      "description": "营养丰富的谷物..."
    },
    "properties": {
      "nutritional_value": "富含膳食纤维、蛋白质...",
      "functional_properties": ["增稠", "提供饱腹感"],
      "sensory_properties": "口感柔滑，略带甜味",
      "stability": "常温稳定"
    },
    "applications": [
      {
        "product_type": "早餐谷物",
        "purpose": "主要成分",
        "typical_dosage": "50-80%"
      }
    ],
    "formulation_recommendations": {
      "dosage_range": "10-80%",
      "compatibility": "与坚果、水果搭配良好",
      "precautions": "注意水分控制",
      "processing": "可烘烤、蒸煮"
    },
    "allergen_info": {
      "is_allergen": true,
      "allergen_type": "麸质（部分品种）",
      "labeling_requirements": "需标注可能含麸质"
    },
    "regulatory_info": {
      "usage_restrictions": "无特殊限制",
      "labeling_requirements": "需标注成分含量",
      "standards": "GB/T 标准",
      "certifications": "可申请有机认证"
    }
  },
  "created_at": "2025-11-20T10:00:00Z"
}
```

## Usage Example

```python
from app.services import AnalysisService, LLMService, LangChainSearchService, get_langchain_search_service
from app.models.database import get_db

# Initialize services
llm_service = LLMService(llm_config)
search_service = get_langchain_search_service()  # or LangChainSearchService(mcp_service=mcp_service)
analysis_service = AnalysisService(llm_service, search_service)

# Perform market trends analysis
result = await analysis_service.analyze_market_trends(
    query="2025年健康零食趋势",
    llm_provider="openai",
    project_id="project-uuid",
    db=next(get_db()),
    search_provider="auto",
    num_results=10
)

# Perform competitor analysis
result = await analysis_service.analyze_competitor(
    competitor_name="某品牌",
    llm_provider="anthropic",
    project_id="project-uuid",
    db=next(get_db())
)

# Perform consumer insights analysis
result = await analysis_service.analyze_consumer_insights(
    target_audience="年轻白领",
    llm_provider="openai",
    project_id="project-uuid",
    db=next(get_db())
)

# Perform ingredient analysis
result = await analysis_service.analyze_ingredient(
    ingredient_name="燕麦",
    llm_provider="openai",
    project_id="project-uuid",
    db=next(get_db())
)
```

## Error Handling

The service raises `AnalysisException` for various error conditions:

- **Search Failures**: When search service cannot retrieve results
- **LLM Failures**: When LLM service fails to generate analysis
- **Database Failures**: When saving results to database fails
- **Parsing Failures**: When LLM output cannot be parsed (fallback structure provided)

Example:
```python
from app.services import AnalysisException

try:
    result = await analysis_service.analyze_market_trends(...)
except AnalysisException as e:
    print(f"Analysis failed: {e}")
```

## Database Storage

All analysis results are automatically saved to the `analyses` table when a database session is provided:

```sql
CREATE TABLE analyses (
    id TEXT PRIMARY KEY,
    project_id TEXT,
    type TEXT NOT NULL,  -- market_trends, competitor, consumer_insights, ingredient
    query TEXT NOT NULL,
    llm_provider TEXT NOT NULL,
    search_results TEXT,  -- JSON string
    analysis_result TEXT NOT NULL,  -- JSON string
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);
```

## Prompt Engineering

Each analysis type uses carefully crafted prompts that:

1. **Provide Context**: Explain the role and task to the LLM
2. **Include Data**: Embed search results for analysis
3. **Request Structure**: Ask for JSON-formatted output with specific fields
4. **Ensure Quality**: Request actionable insights based on actual data

The prompts are designed to work well with both OpenAI and Anthropic models.

## Result Parsing

The service includes robust parsing logic that:

1. **Extracts JSON**: Finds JSON content even if wrapped in markdown
2. **Validates Structure**: Checks for required fields
3. **Provides Fallback**: Returns a basic structure if parsing fails
4. **Preserves Raw Text**: Includes original LLM output for debugging

## Performance Considerations

- **Timeout**: Analysis typically completes within 30-60 seconds
- **Token Usage**: Each analysis uses approximately 1000-2000 tokens
- **Caching**: Consider caching search results for similar queries
- **Retry Logic**: LLM service includes automatic retry for transient failures

## Integration with API

The analysis service is designed to be called from FastAPI endpoints:

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.models.database import get_db
from app.schemas import MarketTrendsRequest, AnalysisResponse

router = APIRouter()

@router.post("/api/analysis/market-trends", response_model=AnalysisResponse)
async def analyze_market_trends(
    request: MarketTrendsRequest,
    db: Session = Depends(get_db)
):
    # Get services from dependency injection
    analysis_service = get_analysis_service()
    
    result = await analysis_service.analyze_market_trends(
        query=request.query,
        llm_provider=request.llm_provider,
        project_id=request.project_id,
        db=db,
        search_provider=request.search_provider,
        num_results=request.num_results
    )
    
    return result
```

## Testing

Run the test script to verify functionality:

```bash
cd backend
python test_analysis_service.py
```

The test script validates:
- Service initialization
- Prompt builders
- Result parsers
- Error handling

## Future Enhancements

Potential improvements:

1. **Streaming Support**: Stream analysis results as they're generated
2. **Multi-language**: Support analysis in multiple languages
3. **Custom Templates**: Allow users to customize analysis prompts
4. **Comparison Mode**: Compare multiple competitors side-by-side
5. **Historical Tracking**: Track how trends evolve over time
6. **Export Formats**: Export analysis to PDF, Word, etc.

## Dependencies

- `sqlalchemy`: Database ORM
- `openai`: OpenAI API client (via LLMService)
- `anthropic`: Anthropic API client (via LLMService)
- `mcp`: MCP client (via SearchService)

## Related Documentation

- [LLM Service](./README_LLM.md)
- [Search Service](./README_SEARCH.md)
- [MCP Client](./README_MCP.md)
