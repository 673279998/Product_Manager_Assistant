# Innovation Service Documentation

## Overview

The Innovation Service provides AI-powered product innovation suggestion generation for food product managers. It uses LLM services to generate creative product concepts based on category, target market, and constraints.

## Features

### 1. Innovation Generation
- Generate 3-10 creative product concepts
- Based on product category, target market, and constraints
- Structured output with detailed descriptions
- Automatic database persistence

### 2. Innovation Rating
- Rate innovations from 1-5 stars
- Add notes and comments
- Track innovation evaluation

### 3. Innovation Management
- List all innovations
- Filter by project
- Retrieve individual innovations

## Service Architecture

```
InnovationService
├── generate_innovations()    # Generate new innovation suggestions
├── rate_innovation()         # Rate an innovation
├── get_innovation()          # Get single innovation
└── list_innovations()        # List innovations with filters
```

## API Endpoints

### POST /api/innovation/generate

Generate product innovation suggestions.

**Request Body:**
```json
{
  "category": "饮料",
  "target_market": "健身人群",
  "constraints": ["低糖", "高蛋白"],
  "llm_provider": "openai",
  "project_id": "uuid-optional",
  "num_suggestions": 3
}
```

**Response:**
```json
{
  "suggestions": [
    {
      "id": "uuid",
      "project_id": "uuid",
      "title": "植物基蛋白能量饮",
      "description": "结合豌豆蛋白和天然果汁的运动饮料...",
      "features": ["20g植物蛋白", "零添加糖", "天然果味"],
      "rating": null,
      "notes": null,
      "created_at": "2025-11-20T10:00:00Z"
    }
  ],
  "created_at": "2025-11-20T10:00:00Z"
}
```

### POST /api/innovation/{innovation_id}/rate

Rate an innovation suggestion.

**Request Body:**
```json
{
  "rating": 5,
  "notes": "非常有潜力的产品概念"
}
```

**Response:**
```json
{
  "id": "uuid",
  "rating": 5,
  "notes": "非常有潜力的产品概念",
  "updated_at": "2025-11-20T10:00:00Z"
}
```

### GET /api/innovation/{innovation_id}

Get a single innovation by ID.

**Response:**
```json
{
  "id": "uuid",
  "project_id": "uuid",
  "title": "植物基蛋白能量饮",
  "description": "...",
  "features": ["..."],
  "rating": 5,
  "notes": "...",
  "created_at": "2025-11-20T10:00:00Z"
}
```

### GET /api/innovation

List innovations with optional filtering.

**Query Parameters:**
- `project_id` (optional): Filter by project
- `limit` (default: 100): Maximum results
- `offset` (default: 0): Pagination offset

**Response:**
```json
{
  "innovations": [...],
  "total": 10
}
```

## Innovation Generation Process

### 1. Prompt Construction

The service builds a detailed prompt that includes:
- Product category and target market
- Constraints and requirements
- Structured output format specification
- Request for multiple innovation directions

### 2. LLM Generation

- Uses high temperature (0.9) for creativity
- Requests structured JSON output
- Generates 3-10 suggestions (configurable)
- Each suggestion includes:
  - Title
  - Detailed description
  - Product features
  - Target audience
  - Selling points
  - Potential challenges

### 3. Response Parsing

- Extracts JSON from LLM response
- Validates required fields
- Handles parsing errors gracefully
- Provides fallback structure if needed

### 4. Database Persistence

- Saves each innovation to database
- Associates with project (if provided)
- Stores features as JSON
- Generates unique IDs

## Data Model

### Innovation Table

```sql
CREATE TABLE innovations (
    id TEXT PRIMARY KEY,
    project_id TEXT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    features TEXT,  -- JSON array
    rating INTEGER,
    notes TEXT,
    created_at TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id)
);
```

### Innovation Structure

Each innovation contains:

- **title**: Short, catchy product name
- **description**: Detailed product concept including:
  - Core innovation
  - Target audience details
  - Selling points
  - Potential challenges
- **features**: JSON array of key product features
- **rating**: User rating (1-5)
- **notes**: User notes and comments

## Usage Examples

### Example 1: Generate Beverage Innovations

```python
from app.services.innovation_service import InnovationService
from app.services.llm_service import LLMService

# Initialize services
llm_service = LLMService(llm_config)
innovation_service = InnovationService(llm_service)

# Generate innovations
result = await innovation_service.generate_innovations(
    category="饮料",
    target_market="健身人群",
    constraints=["低糖", "高蛋白", "便携"],
    llm_provider="openai",
    num_suggestions=5,
    project_id="project-uuid",
    db=db_session
)

print(f"Generated {len(result['suggestions'])} innovations")
```

### Example 2: Rate an Innovation

```python
# Rate an innovation
result = innovation_service.rate_innovation(
    innovation_id="innovation-uuid",
    rating=5,
    notes="Excellent concept with high market potential",
    db=db_session
)

print(f"Rated innovation: {result['rating']}/5")
```

### Example 3: List Project Innovations

```python
# List all innovations for a project
result = innovation_service.list_innovations(
    project_id="project-uuid",
    db=db_session,
    limit=50
)

print(f"Found {result['total']} innovations")
for innovation in result['innovations']:
    print(f"- {innovation['title']} (Rating: {innovation['rating']})")
```

## Prompt Template

The service uses a structured prompt template that:

1. Sets context as a creative food product expert
2. Specifies product requirements clearly
3. Requests structured JSON output
4. Defines all required fields
5. Emphasizes creativity and market viability

Example prompt structure:
```
你是一位富有创意的食品产品开发专家。请为以下需求生成N个创新的产品概念。

**产品需求：**
- 产品类别：{category}
- 目标市场：{target_market}
- 约束条件：{constraints}

**要求：**
1. 每个创新概念都应该是独特的、有市场潜力的
2. 充分考虑目标市场的需求和偏好
3. 遵守所有约束条件
4. 提供具体、可执行的产品描述

[详细的输出格式说明...]
```

## Error Handling

The service handles various error scenarios:

### LLM API Errors
- Retries with exponential backoff (via LLMService)
- Returns user-friendly error messages
- Logs detailed error information

### Parsing Errors
- Attempts JSON extraction from response
- Provides fallback structure
- Logs parsing failures
- Returns partial results when possible

### Database Errors
- Rolls back transactions on failure
- Returns clear error messages
- Maintains data consistency

## Configuration Requirements

### Required Services
- LLM Service (OpenAI or Anthropic compatible)
- Database connection (SQLite)

### LLM Provider Configuration
```json
{
  "provider_name": {
    "api_key": "sk-...",
    "base_url": "https://api.openai.com/v1",
    "model": "gpt-4",
    "api_type": "openai",
    "enabled": true
  }
}
```

## Best Practices

### 1. Number of Suggestions
- Minimum: 3 suggestions for variety
- Recommended: 3-5 for focused results
- Maximum: 10 to avoid overwhelming users

### 2. Constraints
- Be specific but not overly restrictive
- Use clear, actionable constraints
- Consider market feasibility

### 3. Rating System
- 1-2: Not viable
- 3: Needs work
- 4: Good potential
- 5: Excellent concept

### 4. Project Association
- Always associate innovations with projects when possible
- Helps organize and track innovation pipeline
- Enables project-level analysis

## Performance Considerations

### Generation Time
- Typical: 5-15 seconds for 3 suggestions
- Depends on LLM provider and model
- Higher num_suggestions = longer generation time

### Database Operations
- Batch inserts for multiple innovations
- Indexed queries for fast retrieval
- Efficient JSON storage for features

### Caching
- Consider caching similar requests
- Cache duration: 1 hour recommended
- Clear cache on configuration changes

## Future Enhancements

Potential improvements:
1. Innovation comparison and ranking
2. Market viability scoring
3. Cost estimation integration
4. Competitive analysis integration
5. Innovation trend tracking
6. Collaborative rating system
7. Export to presentation formats
8. Integration with document generation

## Testing

### Unit Tests
```python
# Test prompt generation
prompt = service._build_innovation_prompt(...)
assert "产品类别" in prompt

# Test parsing
innovations = service._parse_innovations(sample_json, 3)
assert len(innovations) == 3
assert "title" in innovations[0]
```

### Integration Tests
```python
# Test full generation flow
result = await service.generate_innovations(...)
assert len(result['suggestions']) >= 3
assert all('title' in s for s in result['suggestions'])
```

## Troubleshooting

### No Innovations Generated
- Check LLM provider configuration
- Verify API key is valid
- Check network connectivity
- Review LLM service logs

### Parsing Failures
- Check LLM response format
- Verify JSON structure
- Review prompt template
- Consider adjusting temperature

### Database Errors
- Verify database connection
- Check table schema
- Review foreign key constraints
- Check disk space

## Related Documentation

- [LLM Service](./README_LLM.md)
- [Analysis Service](./README_ANALYSIS.md)
- [API Documentation](../../docs/api.md)
