# Backend Services Documentation

This directory contains the service layer implementation for the application.

## Table of Contents
- [Analysis Service](#analysis-service)
- [Document Service](#document-service)
- [Export/Import Service](#exportimport-service)
- [History & Favorites](#history--favorites)
- [Innovation Service](#innovation-service)

---

## Analysis Service

### Overview

The `AnalysisService` provides comprehensive product analysis functionality by integrating LLM and search services. It supports four types of analysis:

1. **Market Trends Analysis** - Analyze market trends and opportunities
2. **Competitor Analysis** - Analyze competitor products and strategies
3. **Consumer Insights** - Understand target audience needs and preferences
4. **Ingredient Research** - Research food ingredients and formulation recommendations

### Architecture

```
AnalysisService
    ├── LLMService (for AI analysis)
    ├── SearchService (for data gathering)
    └── Database (for storing results)
```

### Features

#### 1. Market Trends Analysis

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

#### 2. Competitor Analysis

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

#### 3. Consumer Insights Analysis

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

#### 4. Ingredient Analysis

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

---

## Document Service

### Overview

文档生成服务提供基于LLM的智能文档生成功能，支持多种文档模板和导出格式。

### Features

#### 1. 文档模板

系统提供三种预定义文档模板：

**产品简报 (product_brief)**
- **用途**: 简洁的产品概述文档
- **必需字段**: product_name, category, target_market
- **包含内容**:
  - 产品概述
  - 市场定位
  - 目标消费者
  - 核心卖点
  - 产品特点
  - 竞争优势

**市场分析报告 (market_analysis)**
- **用途**: 详细的市场分析文档
- **必需字段**: market_segment, analysis_focus
- **包含内容**:
  - 执行摘要
  - 市场概况
  - 市场规模与增长趋势
  - 消费者洞察
  - 竞争格局分析
  - 市场机会与威胁
  - 战略建议

**产品规格书 (product_spec)**
- **用途**: 详细的产品技术规格文档
- **必需字段**: product_name, product_type
- **包含内容**:
  - 产品基本信息
  - 产品描述
  - 配方组成
  - 营养成分
  - 包装规格
  - 储存条件
  - 保质期
  - 质量标准
  - 生产工艺要点

#### 2. 文档生成

使用LLM根据模板和用户提供的数据生成专业文档内容。

#### 3. 文档导出

支持三种导出格式：

**Markdown导出**
- 纯文本格式，易于编辑和版本控制
- 包含文档标题和生成时间
- 保留原始Markdown格式

**PDF导出**
- 使用reportlab生成专业PDF文档
- 支持标题层级和段落格式
- 适合打印和正式分发

**Word导出**
- 使用python-docx生成.docx文件
- 支持标题、段落和格式化
- 便于进一步编辑

---

## Export/Import Service

### Overview

The Export/Import service provides functionality to backup and restore project data, including all related analyses, innovations, and documents.

### Features

#### 1. Single Project Export
- Export a complete project with all related data to JSON format
- Includes: project details, analyses, innovations, and documents
- Saves to `data/exports/` directory with timestamp

#### 2. All Projects Export
- Export all projects in the database to a single ZIP file
- Each project is saved as a separate JSON file within the ZIP
- Useful for complete database backup

#### 3. Import with Validation
- Validate import data before importing
- Preview what will be imported (project name, counts of related items)
- Option to overwrite existing projects

#### 4. Data Integrity
- Preserves all relationships between entities
- Maintains original IDs and timestamps
- Validates data structure before import

---

## History & Favorites

### Implemented Features

#### 1. History Recording

**Data Models**
- **History Model**
  - `id`: Unique identifier (UUID)
  - `action_type`: Type of action (market_trends, competitor, consumer_insights, ingredient, innovation)
  - `query`: Search query or input text
  - `result_id`: Optional reference to the analysis/innovation result
  - `created_at`: Timestamp

**Automatic History Recording**
History is automatically recorded in the following API endpoints:
- `/api/analysis/market-trends` → action_type: "market_trends"
- `/api/analysis/competitor` → action_type: "competitor"
- `/api/analysis/consumer-insights` → action_type: "consumer_insights"
- `/api/analysis/ingredient` → action_type: "ingredient"
- `/api/innovation/generate` → action_type: "innovation"

#### 2. Favorites Management

**Data Models**
- **FavoriteFolder Model**
  - `id`: Unique identifier (UUID)
  - `name`: Folder name
  - `created_at`: Timestamp
  - Relationship: One-to-many with Favorite

- **Favorite Model**
  - `id`: Unique identifier (UUID)
  - `folder_id`: Optional reference to folder (nullable)
  - `item_type`: Type of favorited item (analysis, innovation, document)
  - `item_id`: ID of the favorited item
  - `title`: Display title
  - `created_at`: Timestamp
  - Relationship: Many-to-one with FavoriteFolder

---

## Innovation Service

### Overview

The Innovation Service provides AI-powered product innovation suggestion generation for food product managers. It uses LLM services to generate creative product concepts based on category, target market, and constraints.

### Features

#### 1. Innovation Generation
- Generate 3-10 creative product concepts
- Based on product category, target market, and constraints
- Structured output with detailed descriptions
- Automatic database persistence

#### 2. Innovation Rating
- Rate innovations from 1-5 stars
- Add notes and comments
- Track innovation evaluation

#### 3. Innovation Management
- List all innovations
- Filter by project
- Retrieve individual innovations
