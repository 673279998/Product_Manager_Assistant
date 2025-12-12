"""
LangChain-based Analysis Service
Advanced analysis using LangChain chains, agents, and structured outputs
"""
from typing import Dict, Any, Optional, List, Union
import json
import logging
from datetime import datetime
from sqlalchemy.orm import Session

# LangChain imports (minimal for 1.1.0+ compatibility)
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import JsonOutputParser, PydanticOutputParser, StrOutputParser
from langchain_core.messages import HumanMessage, SystemMessage

# Remove chain imports that are causing issues
Chain = None
LLMChain = None
RunnableParallel = None
RunnablePassthrough = None

# Agent-related imports
try:
    from langchain.agents import AgentExecutor, create_openai_functions_agent
except ImportError:
    AgentExecutor = None
    create_openai_functions_agent = None

create_stuff_documents_chain = None
load_summarize_chain = None

# Pydantic for structured outputs
from pydantic import BaseModel, Field

# Import our LangChain services
from .langchain_llm_service import get_langchain_llm_service, LangChainLLMException
from .langchain_search_service import get_langchain_search_service, EnhancedSearchResult
from .langchain_mcp_service import get_langchain_mcp_service

# Define analysis exception
class LangChainAnalysisException(Exception):
    """LangChain analysis service exception"""
    pass

logger = logging.getLogger(__name__)

# Nested models for Market Trends Analysis
class MarketTrendItem(BaseModel):
    name: str = Field(description="趋势名称 (Trend name)")
    description: str = Field(description="趋势描述 (Trend description)")
    impact: str = Field(description="趋势影响 (Trend impact)")

class OpportunityItem(BaseModel):
    description: str = Field(description="机会描述 (Opportunity description)")
    target_audience: str = Field(description="目标受众 (Target audience)")
    recommendation: str = Field(description="行动建议 (Action recommendation)")

class RiskItem(BaseModel):
    description: str = Field(description="风险描述 (Risk description)")
    severity: str = Field(description="严重程度 (Severity: High/Medium/Low)")
    mitigation: str = Field(description="缓解措施 (Mitigation strategy)")

# Pydantic models for structured outputs
class MarketTrendsAnalysis(BaseModel):
    """Structured market trends analysis"""
    summary: str = Field(description="市场概况总结 (Market overview summary)")
    key_trends: List[MarketTrendItem] = Field(description="关键趋势列表 (List of key trends)")
    opportunities: List[OpportunityItem] = Field(description="市场机会列表 (List of market opportunities)")
    risks: List[RiskItem] = Field(description="潜在风险列表 (List of potential risks)")

# Nested models for Competitor Analysis
class CompetitorOverview(BaseModel):
    brand_intro: str = Field(description="品牌介绍 (Brand introduction)")
    product_lines: List[str] = Field(description="主要产品线 (Key product lines)")
    positioning: str = Field(description="市场定位 (Market positioning)")

class StrengthWeaknessItem(BaseModel):
    name: str = Field(description="优势/劣势名称 (Name)")
    description: str = Field(description="详细描述 (Detailed description)")

class CompetitorComparison(BaseModel):
    product_features: str = Field(description="产品特性比较 (Product features comparison)")
    pricing: str = Field(description="定价策略比较 (Pricing strategy comparison)")
    target_audience: str = Field(description="目标受众比较 (Target audience comparison)")
    marketing: str = Field(description="营销策略比较 (Marketing strategy comparison)")

class StrategyRecommendation(BaseModel):
    strategy: str = Field(description="战略建议 (Strategic recommendation)")
    expected_impact: str = Field(description="预期影响 (Expected impact)")

class CompetitorAnalysis(BaseModel):
    """Structured competitor analysis"""
    overview: CompetitorOverview = Field(description="竞争对手概况 (Competitor overview)")
    strengths: List[StrengthWeaknessItem] = Field(description="竞争优势列表 (List of competitive strengths)")
    weaknesses: List[StrengthWeaknessItem] = Field(description="竞争劣势列表 (List of competitive weaknesses)")
    comparison: CompetitorComparison = Field(description="多维度比较 (Multi-dimensional comparison)")
    strategy_recommendations: List[StrategyRecommendation] = Field(description="战略建议 (Strategic recommendations)")

class Demographics(BaseModel):
    """Demographics information"""
    age_range: str = Field(description="年龄范围 (Age range)")
    gender: str = Field(description="性别分布 (Gender distribution)")
    income_level: str = Field(description="收入水平 (Income level)")
    location: str = Field(description="地域分布 (Geographic location)")
    education: str = Field(description="教育程度 (Education level)")

class Psychographics(BaseModel):
    """Psychographics information"""
    values: str = Field(description="价值观 (Values)")
    lifestyle: str = Field(description="生活方式 (Lifestyle)")
    interests: List[str] = Field(description="兴趣爱好 (Interests)")
    consumption_attitude: str = Field(description="消费态度 (Consumption attitude)")

class PainPoint(BaseModel):
    """Consumer pain point"""
    description: str = Field(description="痛点描述 (Pain point description)")
    importance: str = Field(description="重要性 (Importance level: High/Medium/Low)")

class ConsumerPreferences(BaseModel):
    """Consumer preferences"""
    product_features: str = Field(description="产品特性偏好 (Preferred product features)")
    flavors: str = Field(description="口味偏好 (Preferred flavors)")
    packaging: str = Field(description="包装偏好 (Preferred packaging)")
    price_sensitivity: str = Field(description="价格敏感度 (Price sensitivity)")
    purchase_channels: str = Field(description="购买渠道 (Purchase channels)")

class ProductRecommendation(BaseModel):
    """Product recommendation"""
    recommendation: str = Field(description="具体建议 (Specific recommendation)")
    rationale: str = Field(description="理由 (Rationale)")
    acceptance_potential: str = Field(description="接受度潜力 (Acceptance potential)")

class ConsumerInsights(BaseModel):
    """Structured consumer insights analysis"""
    demographics: Demographics = Field(description="人口统计特征 (Demographic characteristics)")
    psychographics: Psychographics = Field(description="心理特征和生活方式 (Psychographic characteristics and lifestyle)")
    pain_points: List[PainPoint] = Field(description="消费者痛点和需求 (Consumer pain points and needs)")
    preferences: ConsumerPreferences = Field(description="产品和品牌偏好 (Product and brand preferences)")
    product_recommendations: List[ProductRecommendation] = Field(description="产品开发建议 (Product development recommendations)")

class IngredientBasicInfo(BaseModel):
    """Ingredient basic information"""
    name_cn: str = Field(description="中文名称 (Chinese name)")
    name_en: str = Field(description="英文名称 (English name)")
    category: str = Field(description="分类 (Category)")
    source: str = Field(description="来源 (Source)")
    description: str = Field(description="详细描述 (Detailed description)")

class IngredientProperties(BaseModel):
    """Ingredient properties"""
    nutritional_value: str = Field(description="营养价值 (Nutritional value)")
    functional_properties: List[str] = Field(description="功能特性 (Functional properties)")
    sensory_properties: str = Field(description="感官特性 (Sensory properties)")
    stability: str = Field(description="稳定性 (Stability)")

class IngredientApplication(BaseModel):
    """Ingredient application"""
    product_type: str = Field(description="产品类型 (Product type)")
    purpose: str = Field(description="添加目的 (Purpose of addition)")
    typical_dosage: str = Field(description="典型添加量 (Typical dosage)")

class FormulationRecommendations(BaseModel):
    """Formulation recommendations"""
    dosage_range: str = Field(description="建议添加范围 (Suggested dosage range)")
    compatibility: str = Field(description="配伍性 (Compatibility)")
    precautions: str = Field(description="注意事项 (Precautions)")
    processing: str = Field(description="加工工艺要求 (Processing requirements)")

class AllergenInfo(BaseModel):
    """Allergen information"""
    is_allergen: bool = Field(description="是否为过敏原 (Is allergen)")
    allergen_type: str = Field(description="过敏原类型 (Allergen type)")
    labeling_requirements: str = Field(description="标签要求 (Labeling requirements)")

class RegulatoryInfo(BaseModel):
    """Regulatory information"""
    usage_restrictions: str = Field(description="使用限制 (Usage restrictions)")
    labeling_requirements: str = Field(description="标签规范 (Labeling standards)")
    standards: str = Field(description="相关标准 (Relevant standards)")
    certifications: str = Field(description="认证要求 (Certifications)")

class IngredientAnalysis(BaseModel):
    """Structured ingredient analysis"""
    basic_info: IngredientBasicInfo = Field(description="成分基本信息 (Basic ingredient information)")
    properties: IngredientProperties = Field(description="营养和功能特性 (Nutritional and functional properties)")
    applications: List[IngredientApplication] = Field(description="应用场景和用例 (Application scenarios and use cases)")
    formulation_recommendations: FormulationRecommendations = Field(description="配方和使用建议 (Formulation and usage recommendations)")
    allergen_info: AllergenInfo = Field(description="过敏原信息和标签要求 (Allergen information and labeling requirements)")
    regulatory_info: RegulatoryInfo = Field(description="法规信息和合规性 (Regulatory information and compliance)")

class InnovationAnalysis(BaseModel):
    """Structured innovation analysis output from LLM"""
    title: str = Field(description="创新标题 (Title of the innovation)")
    description: str = Field(description="创新详细描述 (Detailed description of the innovation)")
    features: List[str] = Field(description="关键特性 (Key features of the innovation)")
    market_potential: str = Field(description="市场潜力分析 (Analysis of market potential)")
    feasibility_score: float = Field(description="可行性评分 (0-10) (Feasibility score (0-10))")
    innovation_score: float = Field(description="创新评分 (0-10) (Innovation score (0-10))")
    target_audience: str = Field(description="目标受众描述 (Target audience description)")
    estimated_timeline: str = Field(description="预计开发时间线 (Estimated development timeline)")
    required_resources: List[str] = Field(description="所需资源列表 (List of required resources)")
    competitive_advantages: List[str] = Field(description="竞争优势 (Competitive advantages)")
    next_steps: List[str] = Field(description="建议的后续步骤 (Recommended next steps)")
    supporting_data: Dict[str, Any] = Field(description="支持数据和理由 (Supporting data and rationale)")

class InnovationRating(BaseModel):
    """Structured innovation rating output from LLM"""
    rating_score: float = Field(description="总体评分 (0-10) (Overall rating score (0-10))")
    detailed_ratings: Dict[str, float] = Field(description="各标准详细评分 (Detailed ratings for each criterion)")
    analysis: str = Field(description="详细分析和反馈 (Detailed analysis and feedback)")
    suggestions: List[str] = Field(description="改进建议 (Suggestions for improvement)")

class LangChainAnalysisService:
    """
    LangChain-enhanced analysis service with advanced chain orchestration
    
    Features:
    - Structured output using Pydantic models
    - Chain-based analysis workflows
    - Agent-powered autonomous analysis
    - Multi-step reasoning with memory
    - Enhanced error handling and retries
    """
    
    def __init__(
        self,
        llm_service=None,
        search_service=None,
        mcp_service=None
    ):
        """
        Initialize LangChain analysis service
        
        Args:
            llm_service: LangChain LLM service instance
            search_service: LangChain search service instance
            mcp_service: LangChain MCP service instance
        """
        self.llm_service = llm_service or get_langchain_llm_service()
        self.search_service = search_service or get_langchain_search_service(mcp_service=mcp_service)
        self.mcp_service = mcp_service or get_langchain_mcp_service()
        
        # Pre-built analysis chains
        self.chains: Dict[str, Chain] = {}
        
        # Agent for autonomous analysis
        self.analysis_agent: Optional[AgentExecutor] = None
        
        logger.info("Initialized LangChain Analysis Service")
    
    def _build_analysis_chain(
        self,
        provider_name: str,
        prompt_template: str,
        output_model: Optional[BaseModel] = None
    ) -> Chain:
        """
        Build a reusable analysis chain with structured output
        
        Args:
            provider_name: LLM provider name
            prompt_template: Prompt template string
            output_model: Optional Pydantic model for structured output
            
        Returns:
            Configured LangChain chain
        """
        model = self.llm_service.get_model(provider_name)
        if not model:
            raise LangChainLLMException(f"Provider not available: {provider_name}")
        
        if output_model:
            # Use Pydantic output parser for structured output
            parser = PydanticOutputParser(pydantic_object=output_model)
            format_instructions = parser.get_format_instructions()
            
            # Replace format_instructions placeholder in template
            final_prompt_template = prompt_template.replace(
                "{format_instructions}", 
                format_instructions
            )
            
            # Create prompt with format instructions embedded
            prompt = ChatPromptTemplate.from_template(final_prompt_template)
            
            # Create chain with structured output
            chain = prompt | model | parser
        else:
            # Use string output parser
            parser = StrOutputParser()
            prompt = ChatPromptTemplate.from_template(prompt_template)
            chain = prompt | model | parser
        
        return chain
    
    def _build_retrieval_analysis_chain(
        self,
        provider_name: str,
        system_prompt: str,
        output_model: Optional[BaseModel] = None
    ) -> Chain:
        """
        Build a retrieval-augmented analysis chain
        
        Args:
            provider_name: LLM provider name
            system_prompt: System prompt for analysis
            output_model: Optional Pydantic model for structured output
            
        Returns:
            Retrieval-augmented chain
        """
        model = self.llm_service.get_model(provider_name)
        if not model:
            raise LangChainLLMException(f"Provider not available: {provider_name}")
        
        # Create prompt template with context
        prompt_template = """
        {system_prompt}

        基于以下搜索结果，提供全面的分析：

        搜索结果：
        {context}

        分析请求：{input}

        请基于搜索结果提供详细的分析。
        """
        
        if output_model:
            parser = PydanticOutputParser(pydantic_object=output_model)
            prompt = ChatPromptTemplate.from_template(prompt_template + "\n\n{format_instructions}")
            
            # Use partial to inject system_prompt and format_instructions
            prompt = prompt.partial(
                system_prompt=system_prompt,
                format_instructions=parser.get_format_instructions()
            )
            
            chain = prompt | model | parser
        else:
            prompt = ChatPromptTemplate.from_template(prompt_template)
            
            # Use partial to inject system_prompt
            prompt = prompt.partial(system_prompt=system_prompt)
            
            chain = prompt | model | StrOutputParser()
        
        return chain
    
    async def analyze_market_trends(
        self,
        query: str,
        llm_provider: str,
        project_id: Optional[str] = None,
        db: Optional[Session] = None,
        search_provider: str = "auto",
        num_results: int = 10,
        mcp_servers: Optional[List[str]] = None,
        use_structured_output: bool = True,
        use_agent: bool = False
    ) -> Dict[str, Any]:
        """
        Advanced market trends analysis using LangChain chains or Agents
        
        Args:
            query: Market trend query
            llm_provider: LLM provider to use
            project_id: Optional project ID
            db: Optional database session
            search_provider: Search provider
            num_results: Number of search results
            mcp_servers: Optional MCP servers
            use_structured_output: Whether to use structured output
            use_agent: Whether to use autonomous agent analysis
            
        Returns:
            Enhanced analysis result
        """
        logger.info(f"Starting LangChain market trends analysis for: {query}")
        
        # Force agent mode if search provider is MCP, as requested by user
        if search_provider == "mcp":
            if create_openai_functions_agent is not None and AgentExecutor is not None:
                use_agent = True
                logger.info("MCP search provider selected, switching to Agent mode automatically")
            else:
                logger.warning("MCP search provider selected but Agent components not available. Falling back to chain mode.")
            
        if use_agent:
            return await self._analyze_market_trends_with_agent(
                query=query,
                llm_provider=llm_provider,
                project_id=project_id,
                db=db,
                search_provider=search_provider,
                num_results=num_results,
                mcp_servers=mcp_servers
            )
        
        try:
            # Step 1: Enhanced search
            search_kwargs = {}
            if mcp_servers:
                search_kwargs["mcp_servers"] = mcp_servers
            
            search_results = await self.search_service.search(
                query=query,
                provider=search_provider,
                num_results=num_results,
                **search_kwargs
            )
            
            logger.info(f"Search completed. Found {len(search_results)} results for query: {query}")
            if search_results:
                logger.debug(f"First search result: {search_results[0].to_dict()}")
            
            if not search_results:
                raise LangChainLLMException("No search results found for market trends analysis")
            
            # Step 2: Prepare context
            context = self.search_service.format_results_for_llm(search_results)
            
            # Step 3: Create analysis chain
            if use_structured_output:
                chain = self._build_retrieval_analysis_chain(
                    provider_name=llm_provider,
                    system_prompt=self._get_market_trends_system_prompt(),
                    output_model=MarketTrendsAnalysis
                )
            else:
                chain = self._build_retrieval_analysis_chain(
                    provider_name=llm_provider,
                    system_prompt=self._get_market_trends_system_prompt()
                )
            
            # Step 4: Execute analysis
            result = await chain.ainvoke({
                "input": query,
                "context": context
            })
            
            # Log LLM output
            logger.info("LLM analysis completed")
            if hasattr(result, 'dict'):
                logger.debug(f"LLM Structured Output: {json.dumps(result.dict(), ensure_ascii=False, default=str)}")
            else:
                logger.debug(f"LLM Raw Output: {result}")
            
            # Step 5: Prepare enhanced result
            if use_structured_output and isinstance(result, MarketTrendsAnalysis):
                analysis_dict = result.dict()
            else:
                # Parse string output
                analysis_dict = self._parse_string_analysis(result)
            
            logger.debug(f"Final analysis dict: {json.dumps(analysis_dict, ensure_ascii=False, default=str)}")
            
            enhanced_result = {
                "id": None,
                "type": "market_trends_langchain",
                "query": query,
                "search_results": [r.to_dict() for r in search_results],
                "analysis": analysis_dict,
                "chain_used": "retrieval_analysis",
                "structured_output": use_structured_output,
                "provider": llm_provider,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Step 6: Save to database if session provided
            if db:
                analysis_record = self._save_analysis_to_db(
                    db=db,
                    project_id=project_id,
                    analysis_type="market_trends_langchain",
                    query=query,
                    llm_provider=llm_provider,
                    search_results=[r.to_dict() for r in search_results],
                    analysis_result=analysis_dict
                )
                enhanced_result["id"] = analysis_record.id
            
            logger.info("LangChain market trends analysis completed successfully")
            return enhanced_result
            
        except Exception as e:
            logger.error(f"LangChain market trends analysis failed: {e}")
            raise LangChainLLMException(f"Market trends analysis failed: {str(e)}")
    
    async def _analyze_market_trends_with_agent(
        self,
        query: str,
        llm_provider: str,
        project_id: Optional[str],
        db: Optional[Session],
        search_provider: str,
        num_results: int,
        mcp_servers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Analyze market trends using autonomous agent"""
        # Create analysis agent
        agent_executor = None
        
        if mcp_servers:
            # If specific MCP servers are requested, create a custom agent for this request
            agent_executor = await self._create_custom_agent(llm_provider, mcp_servers)
        else:
            # Use default cached agent
            if not self.analysis_agent:
                await self._create_analysis_agent(llm_provider)
            agent_executor = self.analysis_agent
        
        # Prepare agent prompt
        agent_prompt = f"""
        请为主题"{query}"进行全面的市场趋势分析。
        
        你需要利用可用的工具（特别是MCP工具）来搜集实时数据和信息。
        
        分析报告应包含以下结构：
        1. 市场概况总结：市场的当前状态和规模。
        2. 关键趋势：列出3-5个主要趋势，每个趋势包括名称、描述和影响。
        3. 市场机会：列出潜在的增长机会。
        4. 潜在风险：列出可能面临的挑战和风险。
        
        请确保分析基于事实和数据。如果使用搜索工具，请引用来源。
        """
        
        try:
            # Execute agent
            agent_result = await agent_executor.ainvoke({"input": agent_prompt})
            
            logger.info(f"Agent market trends analysis completed for {query}")
            logger.debug(f"Agent Result: {json.dumps(agent_result, ensure_ascii=False, default=str)}")
            
            # Extract output and steps
            output_text = agent_result.get("output", "")
            intermediate_steps = agent_result.get("intermediate_steps", [])
            
            # Try to structure the output using the LLM again or parsing
            # For now, we'll create a basic structure from the text
            # In a full implementation, we might ask the agent to output JSON directly or use a structured output parser
            
            # Basic fallback structure
            analysis_dict = {
                "summary": output_text[:200] + "...",
                "key_trends": [{"name": "Trend Analysis", "description": output_text, "impact": "High"}],
                "opportunities": [],
                "risks": []
            }
            
            # Try to parse structure if the agent followed instructions well or used a structured tool
            # For now, we'll use the text as the main analysis content
            # You might want to use another LLM call to structure this text into MarketTrendsAnalysis model
            
            enhanced_result = {
                "id": None,
                "type": "market_trends_agent",
                "query": query,
                "search_results": [], # Agent handles search internally, or we can extract from intermediate_steps
                "analysis": analysis_dict,
                "raw_output": output_text,
                "chain_used": "market_trends_autonomous_agent",
                "provider": llm_provider,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Save to database if session provided
            if db:
                analysis_record = self._save_analysis_to_db(
                    db=db,
                    project_id=project_id,
                    analysis_type="market_trends_agent",
                    query=query,
                    llm_provider=llm_provider,
                    search_results=[],
                    analysis_result=enhanced_result["analysis"]
                )
                enhanced_result["id"] = analysis_record.id
            
            return enhanced_result

        except Exception as e:
            logger.error(f"Agent market trends analysis failed: {e}")
            raise LangChainLLMException(f"Agent analysis failed: {str(e)}")

    async def analyze_competitor_advanced(
        self,
        competitor_name: str,
        llm_provider: str,
        project_id: Optional[str] = None,
        db: Optional[Session] = None,
        search_provider: str = "auto",
        num_results: int = 15,
        use_agent: bool = False,
        mcp_servers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Advanced competitor analysis with optional agent autonomy
        
        Args:
            competitor_name: Name of competitor
            llm_provider: LLM provider
            project_id: Optional project ID
            db: Optional database session
            search_provider: Search provider
            num_results: Number of search results
            use_agent: Whether to use autonomous agent analysis
            mcp_servers: Optional list of MCP servers to use
            
        Returns:
            Enhanced competitor analysis
        """
        logger.info(f"Starting advanced competitor analysis for: {competitor_name}")
        
        # Force agent mode if search provider is MCP
        if search_provider == "mcp":
            if create_openai_functions_agent is not None and AgentExecutor is not None:
                use_agent = True
                logger.info("MCP search provider selected, switching to Agent mode automatically")
            else:
                logger.warning("MCP search provider selected but Agent components not available. Falling back to chain mode.")
            
        try:
            if use_agent:
                return await self._analyze_competitor_with_agent(
                    competitor_name, llm_provider, project_id, db, search_provider, num_results, mcp_servers
                )
            else:
                return await self._analyze_competitor_with_chain(
                    competitor_name, llm_provider, project_id, db, search_provider, num_results, mcp_servers
                )
                
        except Exception as e:
            logger.error(f"Advanced competitor analysis failed: {e}")
            raise LangChainLLMException(f"Competitor analysis failed: {str(e)}")
    
    async def _analyze_competitor_with_chain(
        self,
        competitor_name: str,
        llm_provider: str,
        project_id: Optional[str],
        db: Optional[Session],
        search_provider: str,
        num_results: int,
        mcp_servers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Analyze competitor using structured chain"""
        # Search for comprehensive competitor information
        search_queries = [
            f"{competitor_name} company overview products",
            f"{competitor_name} pricing strategy market position",
            f"{competitor_name} customer reviews feedback",
            f"{competitor_name} competitive advantages disadvantages"
        ]
        
        # Prepare search arguments
        search_kwargs = {}
        if mcp_servers:
            search_kwargs["mcp_servers"] = mcp_servers

        all_results = []
        for query in search_queries:
            results = await self.search_service.search(
                query=query,
                provider=search_provider,
                num_results=num_results // len(search_queries),
                **search_kwargs
            )
            logger.debug(f"Search for '{query}' returned {len(results)} results")
            all_results.extend(results)
        
        logger.info(f"Total search results for competitor analysis: {len(all_results)}")
        
        # Prepare context
        context = self.search_service.format_results_for_llm(all_results)
        
        # Create analysis chain
        chain = self._build_retrieval_analysis_chain(
            provider_name=llm_provider,
            system_prompt=self._get_competitor_analysis_system_prompt(),
            output_model=CompetitorAnalysis
        )
        
        # Execute analysis
        result = await chain.ainvoke({
            "input": f"Provide comprehensive analysis of {competitor_name}",
            "context": context
        })
        
        logger.info(f"Competitor analysis LLM completed for {competitor_name}")
        if hasattr(result, 'dict'):
            logger.debug(f"LLM Structured Output: {json.dumps(result.dict(), ensure_ascii=False, default=str)}")
        else:
            logger.debug(f"LLM Raw Output: {result}")
        
        # Prepare result
        analysis_dict = result.dict() if isinstance(result, CompetitorAnalysis) else self._parse_string_analysis(result)
        
        enhanced_result = {
            "id": None,
            "type": "competitor_analysis_langchain",
            "query": competitor_name,
            "search_results": [r.to_dict() for r in all_results],
            "analysis": analysis_dict,
            "chain_used": "competitor_retrieval_analysis",
            "search_queries_used": search_queries,
            "provider": llm_provider,
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Save to database if session provided
        if db:
            analysis_record = self._save_analysis_to_db(
                db=db,
                project_id=project_id,
                analysis_type="competitor_analysis_langchain",
                query=competitor_name,
                llm_provider=llm_provider,
                search_results=[r.to_dict() for r in all_results],
                analysis_result=analysis_dict
            )
            enhanced_result["id"] = analysis_record.id
        
        return enhanced_result
    
    async def _analyze_competitor_with_agent(
        self,
        competitor_name: str,
        llm_provider: str,
        project_id: Optional[str],
        db: Optional[Session],
        search_provider: str,
        num_results: int,
        mcp_servers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Analyze competitor using autonomous agent"""
        # Create analysis agent
        agent_executor = None
        
        if mcp_servers:
            # If specific MCP servers are requested, create a custom agent for this request
            # We don't cache this agent as it has specific tools
            agent_executor = await self._create_custom_agent(llm_provider, mcp_servers)
        else:
            # Use default cached agent
            if not self.analysis_agent:
                await self._create_analysis_agent(llm_provider)
            agent_executor = self.analysis_agent
        
        # Prepare agent prompt
        agent_prompt = f"""
        请为{competitor_name}进行全面的竞争分析。
        
        你的分析应包括：
        1. 公司概况和市场定位
        2. 产品组合分析
        3. 定价策略评估
        4. 优势和劣势评估
        5. 市场份额和竞争格局
        6. 战略建议
        
        使用可用的搜索工具收集相关信息，并提供详细、结构化的分析。
        """
        
        # Execute agent
        agent_result = await agent_executor.ainvoke({"input": agent_prompt})
        
        logger.info(f"Agent analysis completed for {competitor_name}")
        logger.debug(f"Agent Result: {json.dumps(agent_result, ensure_ascii=False, default=str)}")
        
        # Extract output
        output_text = agent_result.get("output", "")
        
        # Create fallback structured output to prevent frontend crash
        # In a real implementation, we would try to parse this or use a structured output agent
        analysis_dict = {
            "overview": {
                "brand_intro": output_text[:200] + "..." if output_text else "Agent analysis completed",
                "product_lines": [],
                "positioning": "See detailed analysis in agent output"
            },
            "strengths": [{"name": "Analysis Result", "description": "See agent output for details"}],
            "weaknesses": [],
            "comparison": {
                "product_features": "See agent output",
                "pricing": "See agent output",
                "target_audience": "See agent output",
                "marketing": "See agent output"
            },
            "strategy_recommendations": [],
            "agent_output": output_text,
            "intermediate_steps": agent_result.get("intermediate_steps", [])
        }
        
        # Prepare enhanced result
        enhanced_result = {
            "id": None,
            "type": "competitor_analysis_agent",
            "query": competitor_name,
            "search_results": [],  # Agent handles its own search
            "analysis": analysis_dict,
            "chain_used": "autonomous_agent",
            "provider": llm_provider,
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Save to database if session provided
        if db:
            analysis_record = self._save_analysis_to_db(
                db=db,
                project_id=project_id,
                analysis_type="competitor_analysis_agent",
                query=competitor_name,
                llm_provider=llm_provider,
                search_results=[],
                analysis_result=enhanced_result["analysis"]
            )
            enhanced_result["id"] = analysis_record.id
        
        return enhanced_result
    
    async def _create_analysis_agent(self, llm_provider: str):
        """Create autonomous analysis agent with search tools"""
        # Check if agent components are available
        if create_openai_functions_agent is None or AgentExecutor is None:
            raise LangChainAnalysisException(
                "LangChain agent components not available. "
                "Please ensure compatible langchain version is installed."
            )

        model = self.llm_service.get_model(llm_provider)
        if not model:
            raise LangChainLLMException(f"Provider not available: {llm_provider}")
        
        # Get search tools
        search_tools = self.search_service.get_langchain_tools()
        
        # Add MCP tools if available
        if self.mcp_service:
            mcp_tools = self.mcp_service.create_langchain_tools_list()
            search_tools.extend(mcp_tools)
        
        # Create prompt for analysis agent
        prompt = ChatPromptTemplate.from_messages([
            ("system", """
            你是一位全能的食品行业产品经理助手和商业分析专家。
            你的专业领域涵盖：
            1. 市场趋势分析
            2. 竞争对手分析
            3. 消费者洞察
            4. 食品成分与配方研究
            
            你可以使用各种搜索工具（特别是MCP工具）来收集信息。
            如果用户选择了MCP搜索或你发现有相关的MCP工具可用，请优先使用它们获取高质量、实时的行业数据。
            
            对于分析任务：
            1. 积极使用搜索工具收集全面的信息，不要仅依赖训练数据
            2. 综合来自多个来源的信息
            3. 提供结构化、可操作的洞察
            4. 尽可能引用来源和证据
            5. 考虑多种视角和局限性
            """),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        # Create agent
        agent = create_openai_functions_agent(model, search_tools, prompt)
        self.analysis_agent = AgentExecutor(
            agent=agent,
            tools=search_tools,
            verbose=True,
            max_iterations=5,
            handle_parsing_errors=True
        )
    
    async def _create_custom_agent(self, llm_provider: str, mcp_servers: List[str]):
        """Create a custom agent with specific MCP tools"""
        # Check if agent components are available
        if create_openai_functions_agent is None or AgentExecutor is None:
            raise LangChainAnalysisException(
                "LangChain agent components not available. "
                "Please ensure compatible langchain version is installed."
            )

        model = self.llm_service.get_model(llm_provider)
        if not model:
            raise LangChainLLMException(f"Provider not available: {llm_provider}")
        
        # Get basic search tools
        search_tools = self.search_service.get_langchain_tools()
        
        # Add filtered MCP tools
        if self.mcp_service:
            all_mcp_tools = self.mcp_service.create_langchain_tools_list()
            
            # Filter tools based on selected servers
            filtered_mcp_tools = []
            for tool in all_mcp_tools:
                # Tool name format is usually "{server_name}_{tool_name}"
                for server in mcp_servers:
                    if tool.name.startswith(f"{server}_"):
                        filtered_mcp_tools.append(tool)
                        break
            
            search_tools.extend(filtered_mcp_tools)
            logger.info(f"Created custom agent with {len(filtered_mcp_tools)} MCP tools from servers: {mcp_servers}")
        
        # Create prompt for analysis agent
        prompt = ChatPromptTemplate.from_messages([
            ("system", """
            你是一位全能的食品行业产品经理助手和商业分析专家。
            你的专业领域涵盖：
            1. 市场趋势分析
            2. 竞争对手分析
            3. 消费者洞察
            4. 食品成分与配方研究
            
            你可以使用各种搜索工具（特别是MCP工具）来收集信息。
            用户指定了特定的MCP工具服务器，请重点使用这些工具获取信息。
            
            对于分析任务：
            1. 积极使用搜索工具收集全面的信息，不要仅依赖训练数据
            2. 综合来自多个来源的信息
            3. 提供结构化、可操作的洞察
            4. 尽可能引用来源和证据
            5. 考虑多种视角和局限性
            """),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        # Create agent
        agent = create_openai_functions_agent(model, search_tools, prompt)
        return AgentExecutor(
            agent=agent,
            tools=search_tools,
            verbose=True,
            max_iterations=5,
            handle_parsing_errors=True
        )
    
    def _get_market_trends_system_prompt(self) -> str:
        """Get system prompt for market trends analysis"""
        return """
        你是一位资深的食品行业市场分析师。
        基于提供的搜索结果（其中可能包含来自MCP工具的实时数据），进行全面的市场趋势分析。
        
        如果搜索结果中包含来自MCP（Model Context Protocol）工具的数据，请特别关注，因为这些数据通常是实时且针对性强的。
        
        你的分析应该基于数据、客观且具有可操作性。
        重点关注识别当前趋势、机会和潜在风险。
        """
    
    def _get_competitor_analysis_system_prompt(self) -> str:
        """Get system prompt for competitor analysis"""
        return """
        你是一位食品行业竞争情报专家。
        基于提供的搜索结果，进行全面的竞争分析。
        
        提供关于竞争对手优势、劣势、市场定位和战略建议的客观洞察。
        """
    
    def _parse_string_analysis(self, analysis_text: str) -> Dict[str, Any]:
        """Parse string analysis output into structured format"""
        try:
            # Try to extract JSON from the response
            json_start = analysis_text.find('{')
            json_end = analysis_text.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = analysis_text[json_start:json_end]
                parsed = json.loads(json_str)
                
                # Normalize keys to English for consistency
                parsed = self._normalize_json_keys(parsed)
                return parsed
            else:
                # Return as text if no JSON found
                return {
                    "text_analysis": analysis_text,
                    "structure": "raw_text"
                }
        except json.JSONDecodeError:
            return {
                "text_analysis": analysis_text,
                "structure": "parse_error",
                "raw_text": analysis_text
            }
    
    def _normalize_json_keys(self, data: Any) -> Any:
        """Normalize JSON keys from Chinese to English for consistency"""
        if isinstance(data, dict):
            normalized = {}
            for key, value in data.items():
                # Normalize nested values
                normalized_value = self._normalize_json_keys(value)
                
                # Map Chinese keys to English keys
                english_key = self._map_chinese_key_to_english(key)
                normalized[english_key] = normalized_value
            return normalized
        elif isinstance(data, list):
            return [self._normalize_json_keys(item) for item in data]
        else:
            return data
    
    def _map_chinese_key_to_english(self, key: str) -> str:
        """Map Chinese keys to English keys for consistency"""
        key_mapping = {
            # Market trends analysis
            "市场概况": "summary",
            "概况": "summary",
            "总结": "summary",
            "关键趋势": "key_trends",
            "趋势": "key_trends",
            "市场机会": "opportunities",
            "机会": "opportunities",
            "潜在风险": "risks",
            "风险": "risks",
            
            # Trend item fields
            "名称": "name",
            "描述": "description",
            "影响": "impact",
            
            # Opportunity item fields
            "目标人群": "target_audience",
            "建议": "recommendation",
            
            # Risk item fields
            "严重程度": "severity",
            "缓解措施": "mitigation",
            
            # Competitor analysis
            "竞争对手概况": "overview",
            "概况": "overview",
            "优势": "strengths",
            "劣势": "weaknesses",
            "比较": "comparison",
            "战略建议": "strategy_recommendations",
            "建议": "strategy_recommendations",
            
            # Consumer insights
            "人口统计特征": "demographics",
            "心理特征": "psychographics",
            "痛点": "pain_points",
            "偏好": "preferences",
            "产品建议": "product_recommendations",
            
            # Ingredient analysis
            "基本信息": "basic_info",
            "特性": "properties",
            "应用场景": "applications",
            "配方建议": "formulation_recommendations",
            "过敏原信息": "allergen_info",
            "法规信息": "regulatory_info",
            
            # Innovation analysis
            "标题": "title",
            "创新标题": "title",
            "描述": "description",
            "特性": "features",
            "市场潜力": "market_potential",
            "可行性评分": "feasibility_score",
            "创新评分": "innovation_score",
            "目标受众": "target_audience",
            "时间线": "estimated_timeline",
            "所需资源": "required_resources",
            "竞争优势": "competitive_advantages",
            "后续步骤": "next_steps",
            "支持数据": "supporting_data",
            
            # Innovation rating
            "评分": "rating_score",
            "详细评分": "detailed_ratings",
            "分析": "analysis",
            "建议": "suggestions",
        }
        
        # Return mapped key or original if not found
        return key_mapping.get(key.strip(), key)

    async def analyze_consumer_insights(
        self,
        target_audience: str,
        llm_provider: str,
        project_id: Optional[str] = None,
        db: Optional[Session] = None,
        search_provider: str = "auto",
        num_results: int = 10,
        mcp_servers: Optional[List[str]] = None,
        use_structured_output: bool = True,
        use_agent: bool = False
    ) -> Dict[str, Any]:
        """
        Consumer insights analysis using LangChain or Agent
        
        Args:
            target_audience: Target audience description
            llm_provider: LLM provider to use
            project_id: Optional project ID
            db: Optional database session
            search_provider: Search provider
            num_results: Number of search results
            mcp_servers: Optional MCP servers
            use_structured_output: Whether to use structured output
            use_agent: Whether to use autonomous agent analysis
            
        Returns:
            Consumer insights analysis result
        """
        logger.info(f"Starting consumer insights analysis for: {target_audience}")
        
        # Force agent mode if search provider is MCP
        if search_provider == "mcp":
            if create_openai_functions_agent is not None and AgentExecutor is not None:
                use_agent = True
                logger.info("MCP search provider selected, switching to Agent mode automatically")
            else:
                logger.warning("MCP search provider selected but Agent components not available. Falling back to chain mode.")
            
        if use_agent:
            return await self._analyze_consumer_insights_with_agent(
                target_audience, llm_provider, project_id, db, search_provider, num_results, mcp_servers
            )
        
        try:
            # Step 1: Enhanced search
            search_kwargs = {}
            if mcp_servers:
                search_kwargs["mcp_servers"] = mcp_servers
            
            search_results = await self.search_service.search(
                query=f"{target_audience} 消费者 需求 偏好 购买行为 食品",
                provider=search_provider,
                num_results=num_results,
                **search_kwargs
            )
            
            if not search_results:
                raise LangChainLLMException("未找到目标人群相关数据")
            
            # Step 2: Prepare context
            context = self.search_service.format_results_for_llm(search_results)
            
            # Step 3: Create analysis chain
            system_prompt = """
            你是一位资深的消费者洞察分析师。请基于提供的搜索结果，对目标人群进行深入的消费者洞察分析。
            
            请提供结构化的消费者洞察报告，包含以下部分：
            1. 人口统计特征 (demographics)
            2. 心理特征与生活方式 (psychographics)
            3. 痛点与需求 (pain_points)
            4. 产品偏好 (preferences)
            5. 产品开发建议 (product_recommendations)
            
            请基于搜索结果提供具体、可操作的洞察。
            """
            
            if use_structured_output:
                chain = self._build_retrieval_analysis_chain(
                    provider_name=llm_provider,
                    system_prompt=system_prompt,
                    output_model=ConsumerInsights
                )
            else:
                chain = self._build_retrieval_analysis_chain(
                    provider_name=llm_provider,
                    system_prompt=system_prompt
                )
            
            # Step 4: Execute analysis
            result = await chain.ainvoke({
                "system_prompt": system_prompt,
                "input": target_audience,
                "context": context
            })
            
            # Step 5: Prepare enhanced result
            if use_structured_output and isinstance(result, ConsumerInsights):
                analysis_dict = result.dict()
            else:
                analysis_dict = self._parse_string_analysis(result)
            
            enhanced_result = {
                "id": None,
                "type": "consumer_insights_langchain",
                "query": target_audience,
                "search_results": [r.to_dict() for r in search_results],
                "analysis": analysis_dict,
                "chain_used": "consumer_insights_retrieval_analysis",
                "structured_output": use_structured_output,
                "provider": llm_provider,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Step 6: Save to database if session provided
            if db:
                analysis_record = self._save_analysis_to_db(
                    db=db,
                    project_id=project_id,
                    analysis_type="consumer_insights_langchain",
                    query=target_audience,
                    llm_provider=llm_provider,
                    search_results=[r.to_dict() for r in search_results],
                    analysis_result=analysis_dict
                )
                enhanced_result["id"] = analysis_record.id
            
            logger.info("Consumer insights analysis completed successfully")
            return enhanced_result
            
        except Exception as e:
            logger.error(f"Consumer insights analysis failed: {e}")
            raise LangChainLLMException(f"Consumer insights analysis failed: {str(e)}")

    async def _analyze_consumer_insights_with_agent(
        self,
        target_audience: str,
        llm_provider: str,
        project_id: Optional[str],
        db: Optional[Session],
        search_provider: str,
        num_results: int,
        mcp_servers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Analyze consumer insights using autonomous agent"""
        # Create analysis agent
        agent_executor = None
        
        if mcp_servers:
            # If specific MCP servers are requested, create a custom agent for this request
            agent_executor = await self._create_custom_agent(llm_provider, mcp_servers)
        else:
            # Use default cached agent
            if not self.analysis_agent:
                await self._create_analysis_agent(llm_provider)
            agent_executor = self.analysis_agent
        
        # Prepare agent prompt
        agent_prompt = f"""
        请为目标受众"{target_audience}"进行深入的消费者洞察分析。
        
        你的分析应包括：
        1. 人口统计特征：年龄、性别、地域、收入水平等
        2. 心理特征与生活方式：价值观、兴趣爱好、生活态度
        3. 痛点与需求：他们在食品消费中遇到的问题和未满足的需求
        4. 产品偏好：喜欢的口味、包装、品牌类型等
        5. 产品开发建议：针对该人群的创新机会
        
        使用可用的搜索工具（特别是MCP工具）来收集相关信息，并提供详细、结构化的分析。
        """
        
        # Execute agent
        agent_result = await agent_executor.ainvoke({"input": agent_prompt})
        
        logger.info(f"Agent consumer insights analysis completed for {target_audience}")
        logger.debug(f"Agent Result: {json.dumps(agent_result, ensure_ascii=False, default=str)}")
        
        # Extract output
        output_text = agent_result.get("output", "")
        
        # Create fallback structured output to prevent frontend crash
        analysis_dict = {
            "demographics": {
                "age_range": "See agent output",
                "gender": "See agent output",
                "income_level": "See agent output",
                "location": "See agent output",
                "education": "See agent output"
            },
            "psychographics": {
                "values": "See agent output",
                "lifestyle": "See agent output",
                "interests": [],
                "consumption_attitude": "See agent output"
            },
            "pain_points": [{"description": "See agent output", "importance": "High"}],
            "preferences": {
                "product_features": "See agent output",
                "flavors": "See agent output",
                "packaging": "See agent output",
                "price_sensitivity": "See agent output",
                "purchase_channels": "See agent output"
            },
            "product_recommendations": [],
            "agent_output": output_text,
            "intermediate_steps": agent_result.get("intermediate_steps", [])
        }
        
        # Prepare enhanced result
        enhanced_result = {
            "id": None,
            "type": "consumer_insights_agent",
            "query": target_audience,
            "search_results": [],  # Agent handles its own search
            "analysis": analysis_dict,
            "chain_used": "autonomous_agent",
            "provider": llm_provider,
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Save to database if session provided
        if db:
            analysis_record = self._save_analysis_to_db(
                db=db,
                project_id=project_id,
                analysis_type="consumer_insights_agent",
                query=target_audience,
                llm_provider=llm_provider,
                search_results=[],
                analysis_result=enhanced_result["analysis"]
            )
            enhanced_result["id"] = analysis_record.id
        
        return enhanced_result

    async def analyze_ingredients(
        self,
        ingredient_name: str,
        llm_provider: str,
        project_id: Optional[str] = None,
        db: Optional[Session] = None,
        search_provider: str = "auto",
        num_results: int = 10,
        mcp_servers: Optional[List[str]] = None,
        use_structured_output: bool = True,
        use_agent: bool = False
    ) -> Dict[str, Any]:
        """
        Ingredient analysis using LangChain or Agent
        
        Args:
            ingredient_name: Name of ingredient to analyze
            llm_provider: LLM provider to use
            project_id: Optional project ID
            db: Optional database session
            search_provider: Search provider
            num_results: Number of search results
            mcp_servers: Optional MCP servers
            use_structured_output: Whether to use structured output
            use_agent: Whether to use autonomous agent analysis
            
        Returns:
            Ingredient analysis result
        """
        logger.info(f"Starting ingredient analysis for: {ingredient_name}")
        
        # Force agent mode if search provider is MCP
        if search_provider == "mcp":
            if create_openai_functions_agent is not None and AgentExecutor is not None:
                use_agent = True
                logger.info("MCP search provider selected, switching to Agent mode automatically")
            else:
                logger.warning("MCP search provider selected but Agent components not available. Falling back to chain mode.")
            
        if use_agent:
            return await self._analyze_ingredients_with_agent(
                ingredient_name, llm_provider, project_id, db, search_provider, num_results, mcp_servers
            )
        
        try:
            # Step 1: Enhanced search
            search_kwargs = {}
            if mcp_servers:
                search_kwargs["mcp_servers"] = mcp_servers
            
            search_results = await self.search_service.search(
                query=f"{ingredient_name} 成分 营养 功能 配方 法规 过敏原",
                provider=search_provider,
                num_results=num_results,
                **search_kwargs
            )
            
            if not search_results:
                raise LangChainLLMException("未找到成分相关信息")
            
            # Step 2: Prepare context
            context = self.search_service.format_results_for_llm(search_results)
            
            # Step 3: Create analysis chain
            system_prompt = """
            你是一位资深的食品配方师和成分专家。请基于以下搜索结果，对指定食品成分进行全面的分析。
            
            请提供结构化的成分分析报告，包含以下部分：
            1. 成分基本信息 (basic_info)
            2. 营养与功能特性 (properties)
            3. 应用场景 (applications)
            4. 配方建议 (formulation_recommendations)
            5. 过敏原信息 (allergen_info)
            6. 法规限制 (regulatory_info)
            
            请确保信息准确、全面，特别注意过敏原和法规信息的准确性。
            """
            
            if use_structured_output:
                chain = self._build_retrieval_analysis_chain(
                    provider_name=llm_provider,
                    system_prompt=system_prompt,
                    output_model=IngredientAnalysis
                )
            else:
                chain = self._build_retrieval_analysis_chain(
                    provider_name=llm_provider,
                    system_prompt=system_prompt
                )
            
            # Step 4: Execute analysis
            result = await chain.ainvoke({
                "system_prompt": system_prompt,
                "input": ingredient_name,
                "context": context
            })
            
            # Step 5: Prepare enhanced result
            if use_structured_output and isinstance(result, IngredientAnalysis):
                analysis_dict = result.dict()
            else:
                analysis_dict = self._parse_string_analysis(result)
            
            enhanced_result = {
                "id": None,
                "type": "ingredient_langchain",
                "query": ingredient_name,
                "search_results": [r.to_dict() for r in search_results],
                "analysis": analysis_dict,
                "chain_used": "ingredient_retrieval_analysis",
                "structured_output": use_structured_output,
                "provider": llm_provider,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # Step 6: Save to database if session provided
            if db:
                analysis_record = self._save_analysis_to_db(
                    db=db,
                    project_id=project_id,
                    analysis_type="ingredient_langchain",
                    query=ingredient_name,
                    llm_provider=llm_provider,
                    search_results=[r.to_dict() for r in search_results],
                    analysis_result=analysis_dict
                )
                enhanced_result["id"] = analysis_record.id
            
            logger.info("Ingredient analysis completed successfully")
            return enhanced_result
            
        except Exception as e:
            logger.error(f"Ingredient analysis failed: {e}")
            raise LangChainLLMException(f"Ingredient analysis failed: {str(e)}")

    async def _analyze_ingredients_with_agent(
        self,
        ingredient_name: str,
        llm_provider: str,
        project_id: Optional[str],
        db: Optional[Session],
        search_provider: str,
        num_results: int,
        mcp_servers: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Analyze ingredients using autonomous agent"""
        # Create analysis agent
        agent_executor = None
        
        if mcp_servers:
            # If specific MCP servers are requested, create a custom agent for this request
            agent_executor = await self._create_custom_agent(llm_provider, mcp_servers)
        else:
            # Use default cached agent
            if not self.analysis_agent:
                await self._create_analysis_agent(llm_provider)
            agent_executor = self.analysis_agent
        
        # Prepare agent prompt
        agent_prompt = f"""
        请为成分"{ingredient_name}"进行全面的分析。
        
        你的分析应包括：
        1. 基本信息：来源、化学结构（如适用）、分类
        2. 营养与功能特性：健康益处、功能作用（如增稠、防腐等）
        3. 应用场景：在各类食品饮料中的应用
        4. 配方建议：添加量、复配建议、工艺注意事项
        5. 过敏原信息与法规：各国法规限制、标签要求、安全性评估
        
        使用可用的搜索工具（特别是MCP工具）来收集相关信息，并提供详细、结构化的分析。
        """
        
        # Execute agent
        agent_result = await agent_executor.ainvoke({"input": agent_prompt})
        
        logger.info(f"Agent ingredient analysis completed for {ingredient_name}")
        logger.debug(f"Agent Result: {json.dumps(agent_result, ensure_ascii=False, default=str)}")
        
        # Extract output
        output_text = agent_result.get("output", "")
        
        # Create fallback structured output to prevent frontend crash
        analysis_dict = {
            "basic_info": {
                "name_cn": ingredient_name,
                "name_en": "See agent output",
                "category": "See agent output",
                "source": "See agent output",
                "description": output_text[:200] + "..." if output_text else "Agent analysis completed"
            },
            "properties": {
                "nutritional_value": "See agent output",
                "functional_properties": [],
                "sensory_properties": "See agent output",
                "stability": "See agent output"
            },
            "applications": [], 
            "formulation_recommendations": {
                "dosage_range": "See agent output",
                "compatibility": "See agent output",
                "precautions": "See agent output",
                "processing": "See agent output"
            },
            "allergen_info": {
                 "is_allergen": False,
                 "allergen_type": "See agent output",
                 "labeling_requirements": "See agent output"
            },
            "regulatory_info": {
                "usage_restrictions": "See agent output",
                "labeling_requirements": "See agent output",
                "standards": "See agent output",
                "certifications": "See agent output"
            },
            "agent_output": output_text,
            "intermediate_steps": agent_result.get("intermediate_steps", [])
        }
        
        # Prepare enhanced result
        enhanced_result = {
            "id": None,
            "type": "ingredient_agent",
            "query": ingredient_name,
            "search_results": [],  # Agent handles its own search
            "analysis": analysis_dict,
            "chain_used": "autonomous_agent",
            "provider": llm_provider,
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Save to database if session provided
        if db:
            analysis_record = self._save_analysis_to_db(
                db=db,
                project_id=project_id,
                analysis_type="ingredient_agent",
                query=ingredient_name,
                llm_provider=llm_provider,
                search_results=[],
                analysis_result=enhanced_result["analysis"]
            )
            enhanced_result["id"] = analysis_record.id
        
        return enhanced_result

    async def generate_innovation(
        self,
        product_category: str,
        target_market: str,
        innovation_type: str = "incremental",
        constraints: Optional[List[str]] = None,
        inspiration_sources: Optional[List[str]] = None,
        innovation_depth: str = "standard",
        llm_provider: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate innovation proposals using LangChain
        """
        # 1. Select provider
        provider_name = llm_provider or self.llm_service.default_provider
        
        # 2. Build prompt with strict JSON output requirement
        # Use double braces {{ }} to escape JSON schema in format instructions if needed,
        # but here we just need to ensure the template itself doesn't have unescaped braces 
        # that look like variables unless they ARE variables.
        # The previous error "Input to ChatPromptTemplate is missing variables..." suggests
        # that format_instructions or other parts contained { } that were interpreted as variables.
        
        prompt_template = """你是一位资深的产品创新顾问。请为以下需求生成一份结构化的创新提案：

产品类别: {product_category}
目标市场: {target_market}
创新类型: {innovation_type}

约束条件:
{constraints}

灵感来源:
{inspiration_sources}

请严格按照以下JSON格式输出你的创新提案。
重要提示：
1. 必须只输出纯JSON字符串
2. 不要使用markdown代码块（不要用```json包裹）
3. 不要包含任何开场白或结束语
4. 确保JSON格式合法

{format_instructions}"""
        
        # 3. Build chain with structured output
        chain = self._build_analysis_chain(
            provider_name=provider_name,
            prompt_template=prompt_template,
            output_model=InnovationAnalysis
        )
        
        try:
            # 4. Execute (format_instructions is already embedded in the chain)
            result = await chain.ainvoke({
                "product_category": product_category,
                "target_market": target_market,
                "innovation_type": innovation_type,
                "constraints": "\\n".join(f"- {c}" for c in constraints) if constraints else "None",
                "inspiration_sources": "\\n".join(f"- {s}" for s in inspiration_sources) if inspiration_sources else "None"
            })
            
            # 5. Add ID and other fields
            result_dict = result.dict()
            result_dict["innovation_id"] = f"inn_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            return result_dict
            
        except Exception as e:
            logger.warning(f"Structured output failed, trying fallback text parsing: {e}")
            
            # Fallback: Create text-only prompt without format instructions
            # We explicitly remove format_instructions to avoid the variable error
            text_prompt_template = """你是一位资深的产品创新顾问。请为以下需求生成一份结构化的创新提案：

产品类别: {product_category}
目标市场: {target_market}
创新类型: {innovation_type}

约束条件:
{constraints}

灵感来源:
{inspiration_sources}

请输出一份JSON格式的创新提案，包含以下字段：
- title (创新名称)
- description (详细描述)
- features (核心功能列表)
- target_audience (目标人群)
- innovation_score (创新评分 1-10)
- market_potential (市场潜力分析)
- feasibility_score (可行性评分 1-10)
- competitive_advantages (竞争优势列表)

请直接输出JSON字符串，不要包含markdown代码块标记。"""
            
            # Fallback: Use text output parser and parse manually
            text_chain = self._build_analysis_chain(
                provider_name=provider_name,
                prompt_template=text_prompt_template
            )
            
            text_result = await text_chain.ainvoke({
                "product_category": product_category,
                "target_market": target_market,
                "innovation_type": innovation_type,
                "constraints": "\\n".join(f"- {c}" for c in constraints) if constraints else "None",
                "inspiration_sources": "\\n".join(f"- {s}" for s in inspiration_sources) if inspiration_sources else "None"
            })
            
            # LOGGING: Log the full raw response as requested
            logger.info(f"LLM Raw Output (Fallback): {text_result}")
            
            # Try to extract JSON from text response
            try:
                # Clean up markdown code blocks if present
                clean_text = text_result.strip()
                if clean_text.startswith("```json"):
                    clean_text = clean_text[7:]
                elif clean_text.startswith("```"):
                    clean_text = clean_text[3:]
                if clean_text.endswith("```"):
                    clean_text = clean_text[:-3]
                clean_text = clean_text.strip()
                
                # Look for JSON pattern in the response
                json_start = clean_text.find('{')
                json_end = clean_text.rfind('}') + 1
                
                if json_start >= 0 and json_end > json_start:
                    json_str = clean_text[json_start:json_end]
                    parsed = json.loads(json_str)
                    
                    # Normalize structure if the LLM returned nested JSON (like in the screenshot)
                    # Screenshot shows: {"创新提案": {"产品名称": "...", ...}}
                    if "创新提案" in parsed and isinstance(parsed["创新提案"], dict):
                        inner = parsed["创新提案"]
                        # Map inner fields to expected fields
                        parsed = {
                            "title": inner.get("产品名称") or inner.get("title") or inner.get("name"),
                            "description": inner.get("方案描述") or inner.get("description") or inner.get("核心概念"),
                            "features": inner.get("功能细分") or inner.get("features") or inner.get("主要创新点") or [],
                            "target_audience": inner.get("目标用户画像") or inner.get("target_audience") or target_market,
                            "innovation_score": inner.get("innovation_score", 8.0),
                            "market_potential": inner.get("market_potential", "高"),
                            "feasibility_score": inner.get("feasibility_score", 8.0),
                            "competitive_advantages": inner.get("清洁标签") or inner.get("competitive_advantages") or [],
                            **parsed # Keep other top-level fields if any
                        }
                        # Remove the wrapper key
                        if "创新提案" in parsed:
                            del parsed["创新提案"]

                    # Add required fields
                    parsed["innovation_id"] = f"inn_{datetime.now().strftime('%Y%m%d%H%M%S')}"
                    
                    # Ensure all required fields exist with defaults
                    defaults = {
                        "title": f"{product_category}创新提案",
                        "description": text_result[:500] + "..." if len(text_result) > 500 else text_result,
                        "features": [],
                        "market_potential": "待分析",
                        "feasibility_score": 5.0,
                        "innovation_score": 5.0,
                        "target_audience": target_market,
                        "estimated_timeline": "6-12个月",
                        "required_resources": [],
                        "competitive_advantages": [],
                        "next_steps": [],
                        "supporting_data": {}
                    }
                    
                    for key, value in defaults.items():
                        if key not in parsed:
                            parsed[key] = value
                    
                    return parsed
                else:
                    # If no JSON found, try regex extraction for "messy" text
                    import re
                    
                    title_match = re.search(r'(?:Title|名称|标题)[:：]\s*(.+)', text_result)
                    desc_match = re.search(r'(?:Description|描述|说明)[:：]\s*(.+)', text_result)
                    
                    # Create structured result from text
                    return {
                        "innovation_id": f"inn_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                        "title": title_match.group(1).strip() if title_match else f"{product_category}创新提案",
                        "description": desc_match.group(1).strip() if desc_match else (text_result[:1000] + "..." if len(text_result) > 1000 else text_result),
                        "features": [],
                        "market_potential": "待分析",
                        "feasibility_score": 5.0,
                        "innovation_score": 5.0,
                        "target_audience": target_market,
                        "estimated_timeline": "6-12个月",
                        "required_resources": [],
                        "competitive_advantages": [],
                        "next_steps": [],
                        "supporting_data": {
                            "raw_response": text_result,
                            "fallback_used": True
                        }
                    }
                    
            except json.JSONDecodeError as json_e:
                logger.error(f"Failed to parse JSON from text response: {json_e}")
                
                # Final fallback: return structured result with text content
                return {
                    "innovation_id": f"inn_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    "title": f"{product_category}创新提案",
                    "description": text_result[:1000] + "..." if len(text_result) > 1000 else text_result,
                    "features": [],
                    "market_potential": "待分析",
                    "feasibility_score": 5.0,
                    "innovation_score": 5.0,
                    "target_audience": target_market,
                    "estimated_timeline": "6-12个月",
                    "required_resources": [],
                    "competitive_advantages": [],
                    "next_steps": [],
                    "supporting_data": {
                        "raw_response": text_result,
                        "fallback_used": True,
                        "parsing_error": str(json_e)
                    }
                }

    async def rate_innovation(
        self,
        innovation_id: str,
        innovation_content: Dict[str, Any],
        evaluation_criteria: List[str],
        market_context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Rate an innovation proposal
        """
        provider_name = self.llm_service.default_provider
        
        prompt_template = """
        你是一位产品验证专家。
        请根据提供的标准评估以下创新提案。
        
        创新标题：{title}
        描述：{description}
        
        评估标准：
        {criteria}
        
        市场背景：
        {market_context}
        
        提供公平、客观的评分和建设性的反馈。
        """
        
        chain = self._build_analysis_chain(
            provider_name=provider_name,
            prompt_template=prompt_template,
            output_model=InnovationRating
        )
        
        result = await chain.ainvoke({
            "title": innovation_content.get("title", "Untitled"),
            "description": innovation_content.get("description", "No description"),
            "criteria": "\\n".join(f"- {c}" for c in evaluation_criteria) if evaluation_criteria else "- Feasibility\\n- Market Potential\\n- Innovation",
            "market_context": market_context or "General market context"
        })
        
        result_dict = result.dict()
        result_dict["innovation_id"] = innovation_id
        
        return result_dict
    
    def _save_analysis_to_db(
        self,
        db: Session,
        project_id: Optional[str],
        analysis_type: str,
        query: str,
        llm_provider: str,
        search_results: List[Dict[str, Any]],
        analysis_result: Dict[str, Any]
    ):
        """Save analysis result to database (implementation depends on your models)"""
        # This is a placeholder - implement based on your actual database models
        try:
            from ..models.analysis import Analysis
            
            analysis = Analysis(
                project_id=project_id,
                type=analysis_type,
                query=query,
                llm_provider=llm_provider,
                search_results=json.dumps(search_results, ensure_ascii=False),
                analysis_result=json.dumps(analysis_result, ensure_ascii=False)
            )
            
            db.add(analysis)
            db.commit()
            db.refresh(analysis)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Failed to save analysis to database: {e}")
            db.rollback()
            raise

    async def generate_document(
        self,
        template_type: str,
        data: Dict[str, Any],
        llm_provider: str = "openai"
    ) -> Dict[str, Any]:
        """
        Generate document using LangChain
        """
        # Document templates
        TEMPLATES = {
            "product_brief": {
                "name": "产品简报",
                "prompt_template": """请基于以下信息生成一份产品简报：

产品名称：{product_name}
产品类别：{category}
目标市场：{target_market}
{additional_info}

请生成一份专业的产品简报，包含以下部分：
1. 产品概述
2. 市场定位
3. 目标消费者
4. 核心卖点
5. 产品特点
6. 竞争优势

使用Markdown格式，结构清晰，内容专业。"""
            },
            "market_analysis": {
                "name": "市场分析报告",
                "prompt_template": """请基于以下信息生成一份市场分析报告：

产品类别：{product_category}
目标市场：{target_market}
{additional_info}

请生成一份专业的市场分析报告，包含以下部分：
1. 执行摘要
2. 市场概况
3. 市场规模与增长趋势
4. 消费者洞察
5. 竞争格局分析
6. 市场机会与威胁
7. 战略建议

使用Markdown格式，包含数据分析和专业见解。"""
            },
            "product_specification": {
                "name": "产品规格书",
                "prompt_template": """请基于以下信息生成一份产品规格书：

产品名称：{product_name}
产品类别：{category}
功能特性：{features}
{additional_info}

请生成一份专业的产品规格书，包含以下部分：
1. 产品基本信息
2. 产品描述
3. 技术规格
4. 功能特性详解
5. 性能指标
6. 质量标准
7. 包装与储存

使用Markdown格式，内容详细准确。"""
            },
            "innovation_proposal": {
                "name": "创新提案",
                "prompt_template": """请基于以下信息生成一份创新项目提案：

项目标题：{project_title}
创新类型：{innovation_type}
目标：{objectives}
{additional_info}

请生成一份专业的创新提案，包含以下部分：
1. 项目背景
2. 创新方案描述
3. 预期目标与价值
4. 实施方法
5. 资源需求
6. 风险评估
7. 时间规划

使用Markdown格式，逻辑严密，具有说服力。"""
            },
            "consumer_insights": {
                "name": "消费者洞察报告",
                "prompt_template": """请基于以下信息生成一份消费者洞察报告：

目标受众：{target_audience}
产品类别：{product_category}
{additional_info}

请生成一份深度的消费者洞察报告，包含以下部分：
1. 受众画像
2. 消费行为分析
3. 需求与痛点
4. 购买决策因素
5. 使用场景分析
6. 产品改进建议

使用Markdown格式，洞察深刻，数据支持。"""
            },
            "competitive_analysis": {
                "name": "竞争分析报告",
                "prompt_template": """请基于以下信息生成一份竞争分析报告：

竞争对手：{competitors}
产品类别：{product_category}
{additional_info}

请生成一份全面的竞争分析报告，包含以下部分：
1. 竞争对手概览
2. 产品对比分析
3. 价格策略分析
4. 渠道策略分析
5. 营销策略分析
6. SWOT分析
7. 竞争策略建议

使用Markdown格式，分析透彻，对比鲜明。"""
            }
        }

        if template_type not in TEMPLATES:
            # Fallback for product_spec vs product_specification if needed, 
            # though we standardized on product_specification
            if template_type == "product_spec" and "product_specification" in TEMPLATES:
                template = TEMPLATES["product_specification"]
            else:
                raise LangChainAnalysisException(f"Unknown template type: {template_type}")
        else:
            template = TEMPLATES[template_type]
        
        # Prepare variables
        prompt_template = template["prompt_template"]
        
        # Extract variables from prompt template (simple extraction)
        import re
        vars_in_prompt = re.findall(r'\{(\w+)\}', prompt_template)
        
        template_vars = {}
        additional_data = {}
        
        for key, value in data.items():
            if key in vars_in_prompt:
                template_vars[key] = value
            else:
                additional_data[key] = value
                
        # Handle missing variables
        for var in vars_in_prompt:
            if var not in template_vars and var != "additional_info":
                template_vars[var] = "未提供"
        
        # Format additional info
        if "additional_info" in vars_in_prompt:
            if additional_data:
                info_str = "\n".join([f"{k}: {v}" for k, v in additional_data.items()])
                template_vars["additional_info"] = f"\n附加信息：\n{info_str}"
            else:
                template_vars["additional_info"] = ""
        
        # Build chain
        chain = self._build_analysis_chain(
            provider_name=llm_provider,
            prompt_template=prompt_template
        )
        
        # Execute
        try:
            content = await chain.ainvoke(template_vars)
            
            # Format result
            return {
                "document_id": f"doc_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                "title": data.get("title", f"{template['name']} - {datetime.now().strftime('%Y-%m-%d')}"),
                "content": content,
                "format": "markdown",
                "created_at": datetime.utcnow().isoformat(),
                "metadata": {
                    "template_type": template_type,
                    "llm_provider": llm_provider
                },
                "word_count": len(content),
                "sections": [] # Could parse sections if needed
            }
        except Exception as e:
            logger.error(f"Document generation failed: {e}")
            raise LangChainAnalysisException(f"Document generation failed: {str(e)}")

# Global service instance
_langchain_analysis_service: Optional[LangChainAnalysisService] = None

def get_langchain_analysis_service(
    llm_service=None,
    search_service=None,
    mcp_service=None
) -> LangChainAnalysisService:
    """
    Get or create global LangChain analysis service instance
    
    Args:
        llm_service: Optional LangChain LLM service
        search_service: Optional LangChain search service
        mcp_service: Optional LangChain MCP service
        
    Returns:
        LangChainAnalysisService instance
    """
    global _langchain_analysis_service
    
    # Check for stale instance (missing new methods)
    if _langchain_analysis_service is not None:
        if not hasattr(_langchain_analysis_service, 'generate_innovation'):
            logger.warning("Detected stale LangChainAnalysisService instance. Re-initializing.")
            _langchain_analysis_service = None
    
    if _langchain_analysis_service is None:
        _langchain_analysis_service = LangChainAnalysisService(
            llm_service=llm_service,
            search_service=search_service,
            mcp_service=mcp_service
        )
    
    return _langchain_analysis_service