"""
Analysis Service for product analysis functionality
Integrates LLM and Search services to provide market insights
"""
from typing import Dict, Any, Optional, List
import json
import logging
from datetime import datetime
from sqlalchemy.orm import Session

from .llm_service import LLMService, LLMAPIException
from .search_service import SearchService, SearchAPIException, SearchResult
from ..models.analysis import Analysis


logger = logging.getLogger(__name__)


class AnalysisException(Exception):
    """Exception raised for analysis errors"""
    pass


class AnalysisService:
    """
    Service for performing various types of product analysis
    
    Integrates LLM and search services to provide:
    - Market trends analysis
    - Competitor analysis
    - Consumer insights
    - Ingredient research
    """
    
    def __init__(
        self,
        llm_service: LLMService,
        search_service: SearchService
    ):
        """
        Initialize analysis service
        
        Args:
            llm_service: LLM service instance
            search_service: Search service instance
        """
        self.llm = llm_service
        self.search = search_service
        
        logger.info("Initialized AnalysisService")
    
    async def analyze_market_trends(
        self,
        query: str,
        llm_provider: str,
        project_id: Optional[str] = None,
        db: Optional[Session] = None,
        search_provider: str = "auto",
        num_results: int = 10,
        mcp_servers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Analyze market trends based on search results and LLM analysis
        
        Args:
            query: Market trend query (e.g., "2025年健康零食趋势")
            llm_provider: LLM provider to use for analysis
            project_id: Optional project ID to associate analysis with
            db: Optional database session for saving results
            search_provider: Search provider to use
            num_results: Number of search results to retrieve
            mcp_servers: Optional list of MCP server names to use (only when search_provider is 'mcp')
            
        Returns:
            Dictionary containing:
                - id: Analysis ID
                - type: "market_trends"
                - query: Original query
                - search_results: List of search results
                - analysis: Structured analysis with summary, key_trends, opportunities, risks
                - created_at: Timestamp
                
        Raises:
            AnalysisException: If analysis fails
        """
        logger.info(f"Starting market trends analysis for query: {query}")
        
        try:
            # Step 1: Search for relevant information
            logger.info(f"Searching with provider: {search_provider}")
            search_kwargs = {}
            if mcp_servers and search_provider == "mcp":
                search_kwargs["mcp_servers"] = mcp_servers
                logger.info(f"Using specified MCP servers: {', '.join(mcp_servers)}")
            
            search_results = await self.search.search(
                query=query,
                provider=search_provider,
                num_results=num_results,
                **search_kwargs
            )
            
            if not search_results:
                logger.warning("No search results found")
                raise AnalysisException("未找到相关搜索结果，请尝试修改查询词")
            
            logger.info(f"Found {len(search_results)} search results")
            
            # Step 2: Format search results for LLM
            formatted_results = self.search.format_results_for_llm(search_results)
            
            # Step 3: Build analysis prompt
            prompt = self._build_market_analysis_prompt(query, formatted_results)
            
            # Step 4: Call LLM for analysis
            logger.info(f"Calling LLM provider: {llm_provider}")
            analysis_text = await self.llm.generate(
                prompt=prompt,
                provider_name=llm_provider,
                temperature=0.7,
                max_tokens=2000
            )
            
            # Step 5: Parse and structure the analysis
            structured_analysis = self._parse_market_analysis(analysis_text)
            
            # Step 6: Prepare result
            result = {
                "id": None,  # Will be set when saved to DB
                "type": "market_trends",
                "query": query,
                "search_results": [r.to_dict() for r in search_results],
                "analysis": structured_analysis,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Step 7: Save to database if session provided
            if db:
                analysis_record = self._save_analysis(
                    db=db,
                    project_id=project_id,
                    analysis_type="market_trends",
                    query=query,
                    llm_provider=llm_provider,
                    search_results=search_results,
                    analysis_result=structured_analysis
                )
                result["id"] = analysis_record.id
            
            logger.info(f"Market trends analysis completed successfully")
            
            return result
            
        except SearchAPIException as e:
            logger.error(f"Search failed: {e}")
            raise AnalysisException(f"搜索失败: {str(e)}")
        except LLMAPIException as e:
            logger.error(f"LLM analysis failed: {e}")
            raise AnalysisException(f"AI分析失败: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in market trends analysis: {e}")
            raise AnalysisException(f"分析过程出错: {str(e)}")
    
    def _build_market_analysis_prompt(
        self,
        query: str,
        search_results: str
    ) -> str:
        """
        Build prompt for market trends analysis
        
        Args:
            query: User's market query
            search_results: Formatted search results
            
        Returns:
            Complete prompt for LLM
        """
        prompt = f"""你是一位资深的食品行业市场分析师。请基于以下搜索结果，对"{query}"进行深入的市场趋势分析。

{search_results}

请提供结构化的分析报告，包含以下部分：

1. **市场概况总结** (summary)
   - 用2-3段话概述当前市场状况和主要发现

2. **关键趋势** (key_trends)
   - 列出3-5个最重要的市场趋势
   - 每个趋势包含：趋势名称、详细描述、影响程度

3. **市场机会** (opportunities)
   - 列出2-4个具体的市场机会
   - 每个机会包含：机会描述、目标人群、实施建议

4. **潜在风险** (risks)
   - 列出2-3个需要注意的风险点
   - 每个风险包含：风险描述、影响程度、应对建议

请以JSON格式输出，结构如下：
```json
{{
  "summary": "市场概况总结文本...",
  "key_trends": [
    {{
      "name": "趋势名称",
      "description": "详细描述",
      "impact": "high/medium/low"
    }}
  ],
  "opportunities": [
    {{
      "description": "机会描述",
      "target_audience": "目标人群",
      "recommendation": "实施建议"
    }}
  ],
  "risks": [
    {{
      "description": "风险描述",
      "severity": "high/medium/low",
      "mitigation": "应对建议"
    }}
  ]
}}
```

请确保分析基于搜索结果中的实际数据，并提供具有可操作性的洞察。"""
        
        return prompt
    
    def _parse_market_analysis(self, analysis_text: str) -> Dict[str, Any]:
        """
        Parse LLM output into structured market analysis
        
        Args:
            analysis_text: Raw text from LLM
            
        Returns:
            Structured analysis dictionary
        """
        try:
            # Try to extract JSON from the response
            # LLM might wrap JSON in markdown code blocks
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = analysis_text[json_start:json_end]
                parsed = json.loads(json_str)
                
                # Validate structure
                required_keys = ["summary", "key_trends", "opportunities", "risks"]
                if all(key in parsed for key in required_keys):
                    return parsed
            
            # If JSON parsing fails, create a basic structure
            logger.warning("Failed to parse JSON from LLM response, using fallback")
            return {
                "summary": analysis_text[:500] if len(analysis_text) > 500 else analysis_text,
                "key_trends": [],
                "opportunities": [],
                "risks": [],
                "raw_text": analysis_text
            }
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            return {
                "summary": "分析结果解析失败，请查看原始文本",
                "key_trends": [],
                "opportunities": [],
                "risks": [],
                "raw_text": analysis_text
            }

    
    async def analyze_competitor(
        self,
        competitor_name: str,
        llm_provider: str,
        project_id: Optional[str] = None,
        db: Optional[Session] = None,
        search_provider: str = "auto",
        num_results: int = 10,
        mcp_servers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Analyze competitor products and strategies
        
        Args:
            competitor_name: Name of competitor or product to analyze
            llm_provider: LLM provider to use for analysis
            project_id: Optional project ID to associate analysis with
            db: Optional database session for saving results
            search_provider: Search provider to use
            num_results: Number of search results to retrieve
            mcp_servers: Optional list of MCP server names to use
            
        Returns:
            Dictionary containing:
                - id: Analysis ID
                - type: "competitor"
                - query: Competitor name
                - search_results: List of search results
                - analysis: Structured analysis with overview, strengths, weaknesses, comparison, strategy
                - created_at: Timestamp
                
        Raises:
            AnalysisException: If analysis fails
        """
        logger.info(f"Starting competitor analysis for: {competitor_name}")
        
        try:
            # Step 1: Search for competitor information
            search_query = f"{competitor_name} 产品 特点 定价 市场定位"
            logger.info(f"Searching with query: {search_query}")
            
            search_kwargs = {}
            if mcp_servers and search_provider == "mcp":
                search_kwargs["mcp_servers"] = mcp_servers
            
            search_results = await self.search.search(
                query=search_query,
                provider=search_provider,
                num_results=num_results,
                **search_kwargs
            )
            
            if not search_results:
                logger.warning("No search results found for competitor")
                raise AnalysisException("未找到竞品相关信息，请检查竞品名称")
            
            logger.info(f"Found {len(search_results)} search results")
            
            # Step 2: Format search results
            formatted_results = self.search.format_results_for_llm(search_results)
            
            # Step 3: Build competitor analysis prompt
            prompt = self._build_competitor_analysis_prompt(
                competitor_name,
                formatted_results
            )
            
            # Step 4: Call LLM for analysis
            logger.info(f"Calling LLM provider: {llm_provider}")
            analysis_text = await self.llm.generate(
                prompt=prompt,
                provider_name=llm_provider,
                temperature=0.7,
                max_tokens=2000
            )
            
            # Step 5: Parse and structure the analysis
            structured_analysis = self._parse_competitor_analysis(analysis_text)
            
            # Step 6: Prepare result
            result = {
                "id": None,
                "type": "competitor",
                "query": competitor_name,
                "search_results": [r.to_dict() for r in search_results],
                "analysis": structured_analysis,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Step 7: Save to database if session provided
            if db:
                analysis_record = self._save_analysis(
                    db=db,
                    project_id=project_id,
                    analysis_type="competitor",
                    query=competitor_name,
                    llm_provider=llm_provider,
                    search_results=search_results,
                    analysis_result=structured_analysis
                )
                result["id"] = analysis_record.id
            
            logger.info("Competitor analysis completed successfully")
            
            return result
            
        except SearchAPIException as e:
            logger.error(f"Search failed: {e}")
            raise AnalysisException(f"搜索失败: {str(e)}")
        except LLMAPIException as e:
            logger.error(f"LLM analysis failed: {e}")
            raise AnalysisException(f"AI分析失败: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in competitor analysis: {e}")
            raise AnalysisException(f"分析过程出错: {str(e)}")
    
    def _build_competitor_analysis_prompt(
        self,
        competitor_name: str,
        search_results: str
    ) -> str:
        """
        Build prompt for competitor analysis
        
        Args:
            competitor_name: Name of competitor
            search_results: Formatted search results
            
        Returns:
            Complete prompt for LLM
        """
        prompt = f"""你是一位资深的食品行业竞品分析专家。请基于以下搜索结果，对"{competitor_name}"进行全面的竞品分析。

{search_results}

请提供结构化的竞品分析报告，包含以下部分：

1. **竞品概况** (overview)
   - 品牌/产品简介
   - 主要产品线
   - 市场定位

2. **竞争优势** (strengths)
   - 列出3-5个主要优势
   - 每个优势包含：优势名称、详细说明

3. **竞争劣势** (weaknesses)
   - 列出2-4个主要劣势或弱点
   - 每个劣势包含：劣势名称、详细说明

4. **对比分析** (comparison)
   - 产品特点对比
   - 定价策略对比
   - 目标人群对比
   - 营销策略对比

5. **竞争策略建议** (strategy_recommendations)
   - 列出2-4个具体的竞争策略建议
   - 每个建议包含：策略描述、预期效果

请以JSON格式输出，结构如下：
```json
{{
  "overview": {{
    "brand_intro": "品牌简介",
    "product_lines": ["产品线1", "产品线2"],
    "positioning": "市场定位描述"
  }},
  "strengths": [
    {{
      "name": "优势名称",
      "description": "详细说明"
    }}
  ],
  "weaknesses": [
    {{
      "name": "劣势名称",
      "description": "详细说明"
    }}
  ],
  "comparison": {{
    "product_features": "产品特点对比",
    "pricing": "定价策略对比",
    "target_audience": "目标人群对比",
    "marketing": "营销策略对比"
  }},
  "strategy_recommendations": [
    {{
      "strategy": "策略描述",
      "expected_impact": "预期效果"
    }}
  ]
}}
```

请确保分析客观、全面，并提供可操作的竞争策略建议。"""
        
        return prompt
    
    def _parse_competitor_analysis(self, analysis_text: str) -> Dict[str, Any]:
        """
        Parse LLM output into structured competitor analysis
        
        Args:
            analysis_text: Raw text from LLM
            
        Returns:
            Structured analysis dictionary
        """
        try:
            # Extract JSON from response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = analysis_text[json_start:json_end]
                parsed = json.loads(json_str)
                
                # Validate structure
                required_keys = ["overview", "strengths", "weaknesses", "comparison", "strategy_recommendations"]
                if all(key in parsed for key in required_keys):
                    return parsed
            
            # Fallback structure
            logger.warning("Failed to parse JSON from LLM response, using fallback")
            return {
                "overview": {
                    "brand_intro": analysis_text[:200] if len(analysis_text) > 200 else analysis_text,
                    "product_lines": [],
                    "positioning": ""
                },
                "strengths": [],
                "weaknesses": [],
                "comparison": {},
                "strategy_recommendations": [],
                "raw_text": analysis_text
            }
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            return {
                "overview": {"brand_intro": "分析结果解析失败", "product_lines": [], "positioning": ""},
                "strengths": [],
                "weaknesses": [],
                "comparison": {},
                "strategy_recommendations": [],
                "raw_text": analysis_text
            }

    
    async def analyze_consumer_insights(
        self,
        target_audience: str,
        llm_provider: str,
        project_id: Optional[str] = None,
        db: Optional[Session] = None,
        search_provider: str = "auto",
        num_results: int = 10,
        mcp_servers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Analyze consumer insights for target audience
        
        Args:
            target_audience: Description of target audience (e.g., "年轻白领")
            llm_provider: LLM provider to use for analysis
            project_id: Optional project ID to associate analysis with
            db: Optional database session for saving results
            search_provider: Search provider to use
            num_results: Number of search results to retrieve
            mcp_servers: Optional list of MCP server names to use
            
        Returns:
            Dictionary containing:
                - id: Analysis ID
                - type: "consumer_insights"
                - query: Target audience description
                - search_results: List of search results
                - analysis: Structured analysis with demographics, psychographics, pain_points, preferences, recommendations
                - created_at: Timestamp
                
        Raises:
            AnalysisException: If analysis fails
        """
        logger.info(f"Starting consumer insights analysis for: {target_audience}")
        
        try:
            # Step 1: Search for consumer data
            search_query = f"{target_audience} 消费者 需求 偏好 购买行为 食品"
            logger.info(f"Searching with query: {search_query}")
            
            search_kwargs = {}
            if mcp_servers and search_provider == "mcp":
                search_kwargs["mcp_servers"] = mcp_servers
            
            search_results = await self.search.search(
                query=search_query,
                provider=search_provider,
                num_results=num_results,
                **search_kwargs
            )
            
            if not search_results:
                logger.warning("No search results found for consumer insights")
                raise AnalysisException("未找到目标人群相关数据")
            
            logger.info(f"Found {len(search_results)} search results")
            
            # Step 2: Format search results
            formatted_results = self.search.format_results_for_llm(search_results)
            
            # Step 3: Build consumer insights prompt
            prompt = self._build_consumer_insights_prompt(
                target_audience,
                formatted_results
            )
            
            # Step 4: Call LLM for analysis
            logger.info(f"Calling LLM provider: {llm_provider}")
            analysis_text = await self.llm.generate(
                prompt=prompt,
                provider_name=llm_provider,
                temperature=0.7,
                max_tokens=2000
            )
            
            # Step 5: Parse and structure the analysis
            structured_analysis = self._parse_consumer_insights(analysis_text)
            
            # Step 6: Prepare result
            result = {
                "id": None,
                "type": "consumer_insights",
                "query": target_audience,
                "search_results": [r.to_dict() for r in search_results],
                "analysis": structured_analysis,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Step 7: Save to database if session provided
            if db:
                analysis_record = self._save_analysis(
                    db=db,
                    project_id=project_id,
                    analysis_type="consumer_insights",
                    query=target_audience,
                    llm_provider=llm_provider,
                    search_results=search_results,
                    analysis_result=structured_analysis
                )
                result["id"] = analysis_record.id
            
            logger.info("Consumer insights analysis completed successfully")
            
            return result
            
        except SearchAPIException as e:
            logger.error(f"Search failed: {e}")
            raise AnalysisException(f"搜索失败: {str(e)}")
        except LLMAPIException as e:
            logger.error(f"LLM analysis failed: {e}")
            raise AnalysisException(f"AI分析失败: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in consumer insights analysis: {e}")
            raise AnalysisException(f"分析过程出错: {str(e)}")
    
    def _build_consumer_insights_prompt(
        self,
        target_audience: str,
        search_results: str
    ) -> str:
        """
        Build prompt for consumer insights analysis
        
        Args:
            target_audience: Target audience description
            search_results: Formatted search results
            
        Returns:
            Complete prompt for LLM
        """
        prompt = f"""你是一位资深的消费者洞察分析师。请基于以下搜索结果，对"{target_audience}"这一目标人群进行深入的消费者洞察分析。

{search_results}

请提供结构化的消费者洞察报告，包含以下部分：

1. **人口统计特征** (demographics)
   - 年龄范围
   - 性别分布
   - 收入水平
   - 地域分布
   - 教育程度

2. **心理特征与生活方式** (psychographics)
   - 价值观
   - 生活方式
   - 兴趣爱好
   - 消费态度

3. **痛点与需求** (pain_points)
   - 列出3-5个主要痛点
   - 每个痛点包含：痛点描述、重要程度

4. **产品偏好** (preferences)
   - 产品特性偏好
   - 口味偏好
   - 包装偏好
   - 价格敏感度
   - 购买渠道偏好

5. **产品开发建议** (product_recommendations)
   - 列出3-5个具体的产品开发建议
   - 每个建议包含：建议描述、理由、预期接受度

请以JSON格式输出，结构如下：
```json
{{
  "demographics": {{
    "age_range": "年龄范围",
    "gender": "性别分布",
    "income_level": "收入水平",
    "location": "地域分布",
    "education": "教育程度"
  }},
  "psychographics": {{
    "values": "价值观描述",
    "lifestyle": "生活方式描述",
    "interests": ["兴趣1", "兴趣2"],
    "consumption_attitude": "消费态度描述"
  }},
  "pain_points": [
    {{
      "description": "痛点描述",
      "importance": "high/medium/low"
    }}
  ],
  "preferences": {{
    "product_features": "产品特性偏好",
    "flavors": "口味偏好",
    "packaging": "包装偏好",
    "price_sensitivity": "价格敏感度",
    "purchase_channels": "购买渠道偏好"
  }},
  "product_recommendations": [
    {{
      "recommendation": "建议描述",
      "rationale": "理由",
      "acceptance_potential": "high/medium/low"
    }}
  ]
}}
```

请确保分析基于实际数据，并提供具有可操作性的产品开发建议。"""
        
        return prompt
    
    def _parse_consumer_insights(self, analysis_text: str) -> Dict[str, Any]:
        """
        Parse LLM output into structured consumer insights
        
        Args:
            analysis_text: Raw text from LLM
            
        Returns:
            Structured analysis dictionary
        """
        try:
            # Extract JSON from response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = analysis_text[json_start:json_end]
                parsed = json.loads(json_str)
                
                # Validate structure
                required_keys = ["demographics", "psychographics", "pain_points", "preferences", "product_recommendations"]
                if all(key in parsed for key in required_keys):
                    return parsed
            
            # Fallback structure
            logger.warning("Failed to parse JSON from LLM response, using fallback")
            return {
                "demographics": {},
                "psychographics": {},
                "pain_points": [],
                "preferences": {},
                "product_recommendations": [],
                "raw_text": analysis_text
            }
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            return {
                "demographics": {},
                "psychographics": {},
                "pain_points": [],
                "preferences": {},
                "product_recommendations": [],
                "raw_text": analysis_text
            }

    
    async def analyze_ingredient(
        self,
        ingredient_name: str,
        llm_provider: str,
        project_id: Optional[str] = None,
        db: Optional[Session] = None,
        search_provider: str = "auto",
        num_results: int = 10,
        mcp_servers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Analyze ingredient information and provide formulation recommendations
        
        Args:
            ingredient_name: Name of ingredient to analyze
            llm_provider: LLM provider to use for analysis
            project_id: Optional project ID to associate analysis with
            db: Optional database session for saving results
            search_provider: Search provider to use
            num_results: Number of search results to retrieve
            mcp_servers: Optional list of MCP server names to use
            
        Returns:
            Dictionary containing:
                - id: Analysis ID
                - type: "ingredient"
                - query: Ingredient name
                - search_results: List of search results
                - analysis: Structured analysis with properties, applications, formulation, allergens, regulations
                - created_at: Timestamp
                
        Raises:
            AnalysisException: If analysis fails
        """
        logger.info(f"Starting ingredient analysis for: {ingredient_name}")
        
        try:
            # Step 1: Search for ingredient information
            search_query = f"{ingredient_name} 成分 营养 功能 配方 法规 过敏原"
            logger.info(f"Searching with query: {search_query}")
            
            search_kwargs = {}
            if mcp_servers and search_provider == "mcp":
                search_kwargs["mcp_servers"] = mcp_servers
            
            search_results = await self.search.search(
                query=search_query,
                provider=search_provider,
                num_results=num_results,
                **search_kwargs
            )
            
            if not search_results:
                logger.warning("No search results found for ingredient")
                raise AnalysisException("未找到成分相关信息")
            
            logger.info(f"Found {len(search_results)} search results")
            
            # Step 2: Format search results
            formatted_results = self.search.format_results_for_llm(search_results)
            
            # Step 3: Build ingredient analysis prompt
            prompt = self._build_ingredient_analysis_prompt(
                ingredient_name,
                formatted_results
            )
            
            # Step 4: Call LLM for analysis
            logger.info(f"Calling LLM provider: {llm_provider}")
            analysis_text = await self.llm.generate(
                prompt=prompt,
                provider_name=llm_provider,
                temperature=0.7,
                max_tokens=2000
            )
            
            # Step 5: Parse and structure the analysis
            structured_analysis = self._parse_ingredient_analysis(analysis_text)
            
            # Step 6: Prepare result
            result = {
                "id": None,
                "type": "ingredient",
                "query": ingredient_name,
                "search_results": [r.to_dict() for r in search_results],
                "analysis": structured_analysis,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Step 7: Save to database if session provided
            if db:
                analysis_record = self._save_analysis(
                    db=db,
                    project_id=project_id,
                    analysis_type="ingredient",
                    query=ingredient_name,
                    llm_provider=llm_provider,
                    search_results=search_results,
                    analysis_result=structured_analysis
                )
                result["id"] = analysis_record.id
            
            logger.info("Ingredient analysis completed successfully")
            
            return result
            
        except SearchAPIException as e:
            logger.error(f"Search failed: {e}")
            raise AnalysisException(f"搜索失败: {str(e)}")
        except LLMAPIException as e:
            logger.error(f"LLM analysis failed: {e}")
            raise AnalysisException(f"AI分析失败: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in ingredient analysis: {e}")
            raise AnalysisException(f"分析过程出错: {str(e)}")
    
    def _build_ingredient_analysis_prompt(
        self,
        ingredient_name: str,
        search_results: str
    ) -> str:
        """
        Build prompt for ingredient analysis
        
        Args:
            ingredient_name: Name of ingredient
            search_results: Formatted search results
            
        Returns:
            Complete prompt for LLM
        """
        prompt = f"""你是一位资深的食品配方师和成分专家。请基于以下搜索结果，对"{ingredient_name}"这一食品成分进行全面的分析。

{search_results}

请提供结构化的成分分析报告，包含以下部分：

1. **成分基本信息** (basic_info)
   - 成分名称（中英文）
   - 成分类别
   - 来源
   - 基本描述

2. **营养与功能特性** (properties)
   - 营养价值
   - 功能特性（如抗氧化、增稠、乳化等）
   - 感官特性（口感、颜色、气味等）
   - 稳定性

3. **应用场景** (applications)
   - 列出3-5个适用的产品类型
   - 每个应用包含：产品类型、使用目的、典型用量

4. **配方建议** (formulation_recommendations)
   - 推荐用量范围
   - 配伍建议（与哪些成分搭配效果好）
   - 使用注意事项
   - 加工工艺建议

5. **过敏原信息** (allergen_info)
   - 是否为常见过敏原
   - 过敏原类型
   - 标注要求

6. **法规限制** (regulatory_info)
   - 使用限制
   - 标签要求
   - 相关法规标准
   - 认证要求（如有机、清真等）

请以JSON格式输出，结构如下：
```json
{{
  "basic_info": {{
    "name_cn": "中文名称",
    "name_en": "English Name",
    "category": "成分类别",
    "source": "来源",
    "description": "基本描述"
  }},
  "properties": {{
    "nutritional_value": "营养价值描述",
    "functional_properties": ["功能特性1", "功能特性2"],
    "sensory_properties": "感官特性描述",
    "stability": "稳定性描述"
  }},
  "applications": [
    {{
      "product_type": "产品类型",
      "purpose": "使用目的",
      "typical_dosage": "典型用量"
    }}
  ],
  "formulation_recommendations": {{
    "dosage_range": "推荐用量范围",
    "compatibility": "配伍建议",
    "precautions": "使用注意事项",
    "processing": "加工工艺建议"
  }},
  "allergen_info": {{
    "is_allergen": true/false,
    "allergen_type": "过敏原类型（如有）",
    "labeling_requirements": "标注要求"
  }},
  "regulatory_info": {{
    "usage_restrictions": "使用限制",
    "labeling_requirements": "标签要求",
    "standards": "相关法规标准",
    "certifications": "认证要求"
  }}
}}
```

请确保信息准确、全面，特别注意过敏原和法规信息的准确性。"""
        
        return prompt
    
    def _parse_ingredient_analysis(self, analysis_text: str) -> Dict[str, Any]:
        """
        Parse LLM output into structured ingredient analysis
        
        Args:
            analysis_text: Raw text from LLM
            
        Returns:
            Structured analysis dictionary
        """
        try:
            # Extract JSON from response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = analysis_text[json_start:json_end]
                parsed = json.loads(json_str)
                
                # Validate structure
                required_keys = ["basic_info", "properties", "applications", "formulation_recommendations", "allergen_info", "regulatory_info"]
                if all(key in parsed for key in required_keys):
                    return parsed
            
            # Fallback structure
            logger.warning("Failed to parse JSON from LLM response, using fallback")
            return {
                "basic_info": {},
                "properties": {},
                "applications": [],
                "formulation_recommendations": {},
                "allergen_info": {},
                "regulatory_info": {},
                "raw_text": analysis_text
            }
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            return {
                "basic_info": {},
                "properties": {},
                "applications": [],
                "formulation_recommendations": {},
                "allergen_info": {},
                "regulatory_info": {},
                "raw_text": analysis_text
            }
    
    def _save_analysis(
        self,
        db: Session,
        project_id: Optional[str],
        analysis_type: str,
        query: str,
        llm_provider: str,
        search_results: List[SearchResult],
        analysis_result: Dict[str, Any]
    ) -> Analysis:
        """
        Save analysis to database
        
        Args:
            db: Database session
            project_id: Optional project ID
            analysis_type: Type of analysis
            query: Original query
            llm_provider: LLM provider used
            search_results: List of search results
            analysis_result: Structured analysis result
            
        Returns:
            Saved Analysis record
        """
        try:
            # Convert search results to JSON string
            search_results_json = json.dumps(
                [r.to_dict() for r in search_results],
                ensure_ascii=False
            )
            
            # Convert analysis result to JSON string
            analysis_result_json = json.dumps(
                analysis_result,
                ensure_ascii=False
            )
            
            # Create analysis record
            analysis = Analysis(
                project_id=project_id,
                type=analysis_type,
                query=query,
                llm_provider=llm_provider,
                search_results=search_results_json,
                analysis_result=analysis_result_json
            )
            
            db.add(analysis)
            db.commit()
            db.refresh(analysis)
            
            logger.info(f"Saved analysis to database with ID: {analysis.id}")
            
            return analysis
            
        except Exception as e:
            logger.error(f"Failed to save analysis to database: {e}")
            db.rollback()
            raise AnalysisException(f"保存分析结果失败: {str(e)}")
