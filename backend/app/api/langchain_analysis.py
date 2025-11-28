"""
LangChain-enhanced Analysis API endpoints
"""
from fastapi import APIRouter, HTTPException, status, Depends, BackgroundTasks
from typing import Dict, Any, Optional, List
import logging
from sqlalchemy.orm import Session

from ..schemas import (
    SuccessResponse,
    ErrorResponse,
)
from ..models.database import get_db
from ..services.langchain_integration_service import get_langchain_integration_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/langchain/analysis", tags=["langchain-analysis"])

# ============================================================================
# Market Trends Analysis Endpoints
# ============================================================================

@router.post("/market-trends", response_model=Dict[str, Any])
async def analyze_market_trends_langchain(
    request_data: Dict[str, Any],
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Advanced market trends analysis using LangChain chains
    
    Request body:
    {
        "query": "2025年健康零食趋势",
        "llm_provider": "gpt-4",
        "project_id": "optional-project-id",
        "search_provider": "auto",
        "num_results": 10,
        "mcp_servers": ["server1", "server2"],
        "use_structured_output": true,
        "use_agent": false
    }
    """
    try:
        # Extract request parameters
        query = request_data.get("query", "").strip()
        llm_provider = request_data.get("llm_provider", "")
        project_id = request_data.get("project_id")
        search_provider = request_data.get("search_provider", "auto")
        num_results = request_data.get("num_results", 10)
        mcp_servers = request_data.get("mcp_servers")
        use_structured_output = request_data.get("use_structured_output", True)
        use_agent = request_data.get("use_agent", False)
        
        # Validate required parameters
        if not query:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Query is required"
            )
        
        if not llm_provider:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="LLM provider is required"
            )
        
        # Get services
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        analysis_service = integration_service.get_analysis_service()
        
        # Perform analysis
        logger.info(f"Starting LangChain market trends analysis: {query}")
        
        if use_agent:
            # Use agent-based analysis
            result = await _analyze_market_trends_with_agent(
                analysis_service, query, llm_provider, project_id, db,
                search_provider, num_results, mcp_servers
            )
        else:
            # Use chain-based analysis
            result = await analysis_service.analyze_market_trends(
                query=query,
                llm_provider=llm_provider,
                project_id=project_id,
                db=db,
                search_provider=search_provider,
                num_results=num_results,
                mcp_servers=mcp_servers,
                use_structured_output=use_structured_output
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in LangChain market trends analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Market trends analysis failed: {str(e)}"
        )

# ============================================================================
# Competitor Analysis Endpoints
# ============================================================================

@router.post("/competitor", response_model=Dict[str, Any])
async def analyze_competitor_langchain(
    request_data: Dict[str, Any],
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Advanced competitor analysis using LangChain chains and agents
    
    Request body:
    {
        "competitor_name": "三只松鼠",
        "llm_provider": "gpt-4",
        "project_id": "optional-project-id",
        "search_provider": "auto",
        "num_results": 15,
        "use_agent": false,
        "detailed_analysis": true
    }
    """
    try:
        # Extract request parameters
        competitor_name = request_data.get("competitor_name", "").strip()
        llm_provider = request_data.get("llm_provider", "")
        project_id = request_data.get("project_id")
        search_provider = request_data.get("search_provider", "auto")
        num_results = request_data.get("num_results", 15)
        use_agent = request_data.get("use_agent", False)
        detailed_analysis = request_data.get("detailed_analysis", True)
        
        # Validate required parameters
        if not competitor_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Competitor name is required"
            )
        
        if not llm_provider:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="LLM provider is required"
            )
        
        # Get services
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        analysis_service = integration_service.get_analysis_service()
        
        # Perform analysis
        logger.info(f"Starting LangChain competitor analysis: {competitor_name}")
        
        result = await analysis_service.analyze_competitor_advanced(
            competitor_name=competitor_name,
            llm_provider=llm_provider,
            project_id=project_id,
            db=db,
            search_provider=search_provider,
            num_results=num_results,
            use_agent=use_agent
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in LangChain competitor analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Competitor analysis failed: {str(e)}"
        )

# ============================================================================
# Consumer Insights Analysis Endpoints
# ============================================================================

@router.post("/consumer-insights", response_model=Dict[str, Any])
async def analyze_consumer_insights_langchain(
    request_data: Dict[str, Any],
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Consumer insights analysis using LangChain chains
    
    Request body:
    {
        "target_audience": "年轻白领女性",
        "llm_provider": "gpt-4",
        "project_id": "optional-project-id",
        "search_provider": "auto",
        "num_results": 10,
        "use_structured_output": true
    }
    """
    try:
        # Extract request parameters
        target_audience = request_data.get("target_audience", "").strip()
        llm_provider = request_data.get("llm_provider", "")
        project_id = request_data.get("project_id")
        search_provider = request_data.get("search_provider", "auto")
        num_results = request_data.get("num_results", 10)
        use_structured_output = request_data.get("use_structured_output", True)
        
        # Validate required parameters
        if not target_audience:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Target audience is required"
            )
        
        if not llm_provider:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="LLM provider is required"
            )
        
        # Get services
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        analysis_service = integration_service.get_analysis_service()
        
        # Perform analysis
        logger.info(f"Starting LangChain consumer insights analysis: {target_audience}")
        
        # Create enhanced consumer insights analysis
        result = await _analyze_consumer_insights_with_langchain(
            analysis_service, target_audience, llm_provider, project_id, db,
            search_provider, num_results, use_structured_output
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in LangChain consumer insights analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Consumer insights analysis failed: {str(e)}"
        )

# ============================================================================
# Ingredient Analysis Endpoints
# ============================================================================

@router.post("/ingredient", response_model=Dict[str, Any])
async def analyze_ingredient_langchain(
    request_data: Dict[str, Any],
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Ingredient analysis using LangChain chains
    
    Request body:
    {
        "ingredient_name": "胶原蛋白",
        "llm_provider": "gpt-4",
        "project_id": "optional-project-id",
        "search_provider": "auto",
        "num_results": 10,
        "use_structured_output": true
    }
    """
    try:
        # Extract request parameters
        ingredient_name = request_data.get("ingredient_name", "").strip()
        llm_provider = request_data.get("llm_provider", "")
        project_id = request_data.get("project_id")
        search_provider = request_data.get("search_provider", "auto")
        num_results = request_data.get("num_results", 10)
        use_structured_output = request_data.get("use_structured_output", True)
        
        # Validate required parameters
        if not ingredient_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ingredient name is required"
            )
        
        if not llm_provider:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="LLM provider is required"
            )
        
        # Get services
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        analysis_service = integration_service.get_analysis_service()
        
        # Perform analysis
        logger.info(f"Starting LangChain ingredient analysis: {ingredient_name}")
        
        result = await _analyze_ingredient_with_langchain(
            analysis_service, ingredient_name, llm_provider, project_id, db,
            search_provider, num_results, use_structured_output
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in LangChain ingredient analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ingredient analysis failed: {str(e)}"
        )

# ============================================================================
# Multi-Modal Analysis Endpoints
# ============================================================================

@router.post("/comprehensive", response_model=Dict[str, Any])
async def analyze_comprehensive_langchain(
    request_data: Dict[str, Any],
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Comprehensive analysis combining multiple analysis types
    
    Request body:
    {
        "analysis_types": ["market_trends", "competitor", "consumer_insights"],
        "queries": {
            "market_trends": "2025年健康零食趋势",
            "competitor": "三只松鼠",
            "consumer_insights": "年轻白领女性"
        },
        "llm_provider": "gpt-4",
        "project_id": "optional-project-id",
        "search_provider": "auto",
        "num_results": 8,
        "use_agent": false
    }
    """
    try:
        # Extract request parameters
        analysis_types = request_data.get("analysis_types", [])
        queries = request_data.get("queries", {})
        llm_provider = request_data.get("llm_provider", "")
        project_id = request_data.get("project_id")
        search_provider = request_data.get("search_provider", "auto")
        num_results = request_data.get("num_results", 8)
        use_agent = request_data.get("use_agent", False)
        
        # Validate required parameters
        if not analysis_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one analysis type is required"
            )
        
        if not llm_provider:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="LLM provider is required"
            )
        
        # Get services
        integration_service = get_langchain_integration_service()
        await integration_service.initialize()
        
        analysis_service = integration_service.get_analysis_service()
        
        # Perform comprehensive analysis
        logger.info(f"Starting comprehensive LangChain analysis: {analysis_types}")
        
        results = {}
        
        for analysis_type in analysis_types:
            query = queries.get(analysis_type, "")
            if not query:
                results[analysis_type] = {
                    "error": f"No query provided for {analysis_type} analysis"
                }
                continue
            
            try:
                if analysis_type == "market_trends":
                    result = await analysis_service.analyze_market_trends(
                        query=query,
                        llm_provider=llm_provider,
                        project_id=project_id,
                        db=db,
                        search_provider=search_provider,
                        num_results=num_results,
                        use_structured_output=True
                    )
                elif analysis_type == "competitor":
                    result = await analysis_service.analyze_competitor_advanced(
                        competitor_name=query,
                        llm_provider=llm_provider,
                        project_id=project_id,
                        db=db,
                        search_provider=search_provider,
                        num_results=num_results,
                        use_agent=use_agent
                    )
                elif analysis_type == "consumer_insights":
                    result = await _analyze_consumer_insights_with_langchain(
                        analysis_service, query, llm_provider, project_id, db,
                        search_provider, num_results, True
                    )
                elif analysis_type == "ingredient":
                    result = await _analyze_ingredient_with_langchain(
                        analysis_service, query, llm_provider, project_id, db,
                        search_provider, num_results, True
                    )
                else:
                    result = {"error": f"Unknown analysis type: {analysis_type}"}
                
                results[analysis_type] = result
                
            except Exception as e:
                logger.error(f"Error in {analysis_type} analysis: {e}")
                results[analysis_type] = {
                    "error": str(e),
                    "type": "analysis_failed"
                }
        
        return {
            "comprehensive_analysis": results,
            "analysis_types": analysis_types,
            "llm_provider": llm_provider,
            "completed_analyses": len([r for r in results.values() if "error" not in r]),
            "total_analyses": len(analysis_types)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in comprehensive LangChain analysis: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Comprehensive analysis failed: {str(e)}"
        )

# ============================================================================
# Helper Functions
# ============================================================================

async def _analyze_market_trends_with_agent(
    analysis_service, query: str, llm_provider: str, project_id: Optional[str],
    db: Session, search_provider: str, num_results: int, mcp_servers: Optional[List[str]]
) -> Dict[str, Any]:
    """Perform market trends analysis using LangChain agent"""
    # Create analysis agent if not exists
    await analysis_service._create_analysis_agent(llm_provider)
    
    agent_prompt = f"""
    Please conduct a comprehensive market trends analysis for: {query}
    
    Your analysis should include:
    1. Current market overview and size
    2. Key emerging trends and patterns
    3. Growth opportunities and potential
    4. Risks and challenges
    5. Future outlook and predictions
    
    Use available search tools to gather current market data and provide actionable insights.
    Focus on the food industry and provide specific, data-driven analysis.
    """
    
    # Execute agent
    agent_result = await analysis_service.analysis_agent.ainvoke({"input": agent_prompt})
    
    return {
        "id": None,
        "type": "market_trends_agent",
        "query": query,
        "search_results": [],
        "analysis": {
            "agent_output": agent_result.get("output", ""),
            "intermediate_steps": agent_result.get("intermediate_steps", [])
        },
        "chain_used": "autonomous_agent",
        "provider": llm_provider,
        "created_at": "2025-11-28T00:00:00Z"
    }

async def _analyze_consumer_insights_with_langchain(
    analysis_service, target_audience: str, llm_provider: str, project_id: Optional[str],
    db: Session, search_provider: str, num_results: int, use_structured_output: bool
) -> Dict[str, Any]:
    """Enhanced consumer insights analysis using LangChain"""
    # Search for consumer data
    search_service = analysis_service.search_service
    
    search_results = await search_service.search(
        query=f"{target_audience} 消费者 需求 偏好 购买行为 食品",
        provider=search_provider,
        num_results=num_results
    )
    
    if not search_results:
        raise Exception("未找到目标人群相关数据")
    
    # Prepare context
    context = search_service.format_results_for_llm(search_results)
    
    # Create structured analysis using LangChain
    llm_service = analysis_service.llm_service
    
    system_prompt = """
    你是一位资深的消费者洞察分析师。请基于提供的搜索结果，对目标人群进行深入的消费者洞察分析。

    请提供结构化的消费者洞察报告，包含以下部分：

    1. **人口统计特征** (demographics)
       - 年龄范围、性别分布、收入水平、地域分布、教育程度

    2. **心理特征与生活方式** (psychographics)
       - 价值观、生活方式、兴趣爱好、消费态度

    3. **痛点与需求** (pain_points)
       - 主要痛点、重要程度分析

    4. **产品偏好** (preferences)
       - 产品特性偏好、口味偏好、包装偏好、价格敏感度、购买渠道偏好

    5. **产品开发建议** (product_recommendations)
       - 具体建议、理由、预期接受度

    请基于搜索结果提供具体、可操作的洞察。
    """

    if use_structured_output:
        # Use structured output with JSON parsing
        result = await llm_service.generate_structured(
            prompt=f"{system_prompt}\n\n目标人群: {target_audience}\n\n搜索结果:\n{context}",
            provider_name=llm_provider,
            output_schema={
                "type": "object",
                "properties": {
                    "demographics": {"type": "object"},
                    "psychographics": {"type": "object"},
                    "pain_points": {"type": "array"},
                    "preferences": {"type": "object"},
                    "product_recommendations": {"type": "array"}
                }
            }
        )
    else:
        # Use text output
        result = await llm_service.generate(
            prompt=f"{system_prompt}\n\n目标人群: {target_audience}\n\n搜索结果:\n{context}",
            provider_name=llm_provider
        )
    
    return {
        "id": None,
        "type": "consumer_insights_langchain",
        "query": target_audience,
        "search_results": [r.to_dict() for r in search_results],
        "analysis": result if isinstance(result, dict) else {"text_analysis": result},
        "chain_used": "consumer_insights_retrieval_analysis",
        "provider": llm_provider,
        "created_at": "2025-11-28T00:00:00Z"
    }

async def _analyze_ingredient_with_langchain(
    analysis_service, ingredient_name: str, llm_provider: str, project_id: Optional[str],
    db: Session, search_provider: str, num_results: int, use_structured_output: bool
) -> Dict[str, Any]:
    """Enhanced ingredient analysis using LangChain"""
    # Search for ingredient information
    search_service = analysis_service.search_service
    
    search_results = await search_service.search(
        query=f"{ingredient_name} 成分 营养 功能 配方 法规 过敏原",
        provider=search_provider,
        num_results=num_results
    )
    
    if not search_results:
        raise Exception("未找到成分相关信息")
    
    # Prepare context
    context = search_service.format_results_for_llm(search_results)
    
    # Create structured analysis using LangChain
    llm_service = analysis_service.llm_service
    
    system_prompt = """
    你是一位资深的食品配方师和成分专家。请基于以下搜索结果，对指定食品成分进行全面的分析。

    请提供结构化的成分分析报告，包含以下部分：

    1. **成分基本信息** (basic_info)
       - 中文名称、英文名称、成分类别、来源、基本描述

    2. **营养与功能特性** (properties)
       - 营养价值、功能特性、感官特性、稳定性

    3. **应用场景** (applications)
       - 适用产品类型、使用目的、典型用量

    4. **配方建议** (formulation_recommendations)
       - 推荐用量范围、配伍建议、使用注意事项、加工工艺建议

    5. **过敏原信息** (allergen_info)
       - 是否为过敏原、过敏原类型、标注要求

    6. **法规限制** (regulatory_info)
       - 使用限制、标签要求、相关法规标准、认证要求

    请确保信息准确、全面，特别注意过敏原和法规信息的准确性。
    """

    if use_structured_output:
        # Use structured output with JSON parsing
        result = await llm_service.generate_structured(
            prompt=f"{system_prompt}\n\n成分名称: {ingredient_name}\n\n搜索结果:\n{context}",
            provider_name=llm_provider,
            output_schema={
                "type": "object",
                "properties": {
                    "basic_info": {"type": "object"},
                    "properties": {"type": "object"},
                    "applications": {"type": "array"},
                    "formulation_recommendations": {"type": "object"},
                    "allergen_info": {"type": "object"},
                    "regulatory_info": {"type": "object"}
                }
            }
        )
    else:
        # Use text output
        result = await llm_service.generate(
            prompt=f"{system_prompt}\n\n成分名称: {ingredient_name}\n\n搜索结果:\n{context}",
            provider_name=llm_provider
        )
    
    return {
        "id": None,
        "type": "ingredient_langchain",
        "query": ingredient_name,
        "search_results": [r.to_dict() for r in search_results],
        "analysis": result if isinstance(result, dict) else {"text_analysis": result},
        "chain_used": "ingredient_retrieval_analysis",
        "provider": llm_provider,
        "created_at": "2025-11-28T00:00:00Z"
    }