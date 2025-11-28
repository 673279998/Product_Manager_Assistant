"""
Innovation Service for product innovation suggestions
Integrates LLM service to generate creative product ideas
"""
from typing import Dict, Any, Optional, List
import json
import logging
from datetime import datetime
from sqlalchemy.orm import Session

from .langchain_llm_service import LangChainLLMService
from ..models.innovation import Innovation


logger = logging.getLogger(__name__)


class InnovationException(Exception):
    """Exception raised for innovation generation errors"""
    pass


class InnovationService:
    """
    Service for generating and managing product innovation suggestions
    
    Uses LLM to generate creative product concepts based on:
    - Product category
    - Target market
    - Constraints and requirements
    """
    
    def __init__(self, llm_service: LangChainLLMService):
        """
        Initialize innovation service
        
        Args:
            llm_service: LLM service instance
        """
        self.llm = llm_service
        logger.info("Initialized InnovationService")
    
    async def generate_innovations(
        self,
        category: str,
        target_market: str,
        constraints: List[str],
        llm_provider: str,
        num_suggestions: int = 3,
        project_id: Optional[str] = None,
        db: Optional[Session] = None
    ) -> Dict[str, Any]:
        """
        Generate product innovation suggestions
        
        Args:
            category: Product category (e.g., "饮料", "零食")
            target_market: Target market description (e.g., "健身人群", "年轻白领")
            constraints: List of constraints (e.g., ["低糖", "高蛋白", "便携"])
            llm_provider: LLM provider to use for generation
            num_suggestions: Number of suggestions to generate (default: 3, min: 3)
            project_id: Optional project ID to associate innovations with
            db: Optional database session for saving results
            
        Returns:
            Dictionary containing:
                - suggestions: List of innovation suggestion dictionaries
                - created_at: Timestamp
                
        Raises:
            InnovationException: If generation fails
        """
        logger.info(f"Generating {num_suggestions} innovation suggestions for category: {category}, target: {target_market}")
        
        try:
            # Step 1: Validate that the provider is configured
            if not self.llm.is_provider_available(llm_provider):
                logger.error(f"LLM provider '{llm_provider}' is not configured or not available")
                raise InnovationException(f"Provider not configured: {llm_provider}")
            
            # Step 2: Build innovation generation prompt
            prompt = self._build_innovation_prompt(
                category=category,
                target_market=target_market,
                constraints=constraints,
                num_suggestions=num_suggestions
            )
            
            # Step 3: Call LLM for innovation generation
            logger.info(f"Calling LLM provider: {llm_provider}")
            innovation_text = await self.llm.generate(
                prompt=prompt,
                provider_name=llm_provider,
                temperature=0.9,  # Higher temperature for more creativity
                max_tokens=3000
            )
            
            # Step 4: Parse and structure the innovations
            innovations = self._parse_innovations(innovation_text, num_suggestions)
            
            if not innovations or len(innovations) < num_suggestions:
                logger.warning(f"Generated fewer innovations than requested: {len(innovations)} < {num_suggestions}")
            
            # Step 5: Save to database if session provided
            saved_innovations = []
            if db:
                for innovation_data in innovations:
                    saved_innovation = self._save_innovation(
                        db=db,
                        project_id=project_id,
                        innovation_data=innovation_data
                    )
                    saved_innovations.append(self._innovation_to_dict(saved_innovation))
            else:
                # Return innovations without IDs if not saving to DB
                saved_innovations = innovations
            
            result = {
                "suggestions": saved_innovations,
                "created_at": datetime.utcnow().isoformat()
            }
            
            logger.info(f"Successfully generated {len(saved_innovations)} innovation suggestions")
            
            return result
            
        except LangChainLLMService.LangChainLLMException as e:
            logger.error(f"LLM generation failed: {e}")
            raise InnovationException(f"AI生成失败: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in innovation generation: {e}")
            raise InnovationException(f"创新建议生成出错: {str(e)}")
    
    def _build_innovation_prompt(
        self,
        category: str,
        target_market: str,
        constraints: List[str],
        num_suggestions: int
    ) -> str:
        """
        Build prompt for innovation generation
        
        Args:
            category: Product category
            target_market: Target market description
            constraints: List of constraints
            num_suggestions: Number of suggestions to generate
            
        Returns:
            Complete prompt for LLM
        """
        constraints_text = "、".join(constraints) if constraints else "无特殊限制"
        
        prompt = f"""你是一位富有创意的食品产品开发专家。请为以下需求生成{num_suggestions}个创新的产品概念。

**产品需求：**
- 产品类别：{category}
- 目标市场：{target_market}
- 约束条件：{constraints_text}

**要求：**
1. 每个创新概念都应该是独特的、有市场潜力的
2. 充分考虑目标市场的需求和偏好
3. 遵守所有约束条件
4. 提供具体、可执行的产品描述

请为每个创新概念提供以下信息：

1. **产品标题** (title)
   - 简洁、吸引人的产品名称

2. **详细描述** (description)
   - 产品的核心概念和创新点
   - 为什么这个产品能满足目标市场需求
   - 产品的独特价值主张

3. **产品特点** (features)
   - 列出3-5个关键产品特点
   - 每个特点应该具体、可衡量

4. **目标人群** (target_audience)
   - 详细描述最适合的消费者群体
   - 包括人口统计和心理特征

5. **核心卖点** (selling_points)
   - 列出2-4个主要卖点
   - 为什么消费者会选择这个产品

6. **潜在挑战** (challenges)
   - 列出2-3个产品开发或市场推广中可能遇到的挑战
   - 每个挑战应该实际、具体

请以JSON格式输出，结构如下：
```json
{{
  "innovations": [
    {{
      "title": "产品标题",
      "description": "详细描述...",
      "features": ["特点1", "特点2", "特点3"],
      "target_audience": "目标人群描述",
      "selling_points": ["卖点1", "卖点2"],
      "challenges": ["挑战1", "挑战2"]
    }}
  ]
}}
```

请确保生成{num_suggestions}个完整的创新概念，每个概念都应该具有可行性和市场吸引力。"""
        
        return prompt
    
    def _parse_innovations(
        self,
        innovation_text: str,
        expected_count: int
    ) -> List[Dict[str, Any]]:
        """
        Parse LLM output into structured innovation suggestions
        
        Args:
            innovation_text: Raw text from LLM
            expected_count: Expected number of innovations
            
        Returns:
            List of innovation dictionaries
        """
        try:
            # Extract JSON from response
            json_start = innovation_text.find('{')
            json_end = innovation_text.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = innovation_text[json_start:json_end]
                parsed = json.loads(json_str)
                
                # Extract innovations array
                if "innovations" in parsed and isinstance(parsed["innovations"], list):
                    innovations = parsed["innovations"]
                    
                    # Validate each innovation has required fields
                    valid_innovations = []
                    required_fields = ["title", "description", "features", "target_audience", "selling_points", "challenges"]
                    
                    for innovation in innovations:
                        if all(field in innovation for field in required_fields):
                            valid_innovations.append(innovation)
                        else:
                            logger.warning(f"Innovation missing required fields: {innovation.get('title', 'Unknown')}")
                    
                    if valid_innovations:
                        return valid_innovations
            
            # If JSON parsing fails, try to create basic structure from text
            logger.warning("Failed to parse JSON from LLM response, attempting fallback parsing")
            
            # Create a single innovation from the text as fallback
            return [{
                "title": "创新产品概念",
                "description": innovation_text[:500] if len(innovation_text) > 500 else innovation_text,
                "features": ["待完善"],
                "target_audience": "待定义",
                "selling_points": ["待分析"],
                "challenges": ["待评估"]
            }]
            
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
            # Return a fallback innovation with all required fields
            return [{
                "title": "创新建议生成失败",
                "description": "无法解析AI生成的内容，请重试。原始内容：" + (innovation_text[:200] if innovation_text else "无内容"),
                "features": ["解析失败"],
                "target_audience": "未知",
                "selling_points": ["需要重新生成"],
                "challenges": ["内容解析错误"]
            }]
        except Exception as e:
            logger.error(f"Unexpected error parsing innovations: {e}")
            # Return a safe fallback
            return [{
                "title": "系统错误",
                "description": f"处理创新建议时出错: {str(e)}",
                "features": ["系统错误"],
                "target_audience": "未知",
                "selling_points": ["请重试"],
                "challenges": ["系统异常"]
            }]
    
    def _save_innovation(
        self,
        db: Session,
        project_id: Optional[str],
        innovation_data: Dict[str, Any]
    ) -> Innovation:
        """
        Save innovation to database
        
        Args:
            db: Database session
            project_id: Optional project ID
            innovation_data: Innovation data dictionary
            
        Returns:
            Saved Innovation model instance
        """
        # Convert features list to JSON string
        features_json = json.dumps(innovation_data.get("features", []), ensure_ascii=False)
        
        # Create full description including all details
        full_description = innovation_data.get("description", "")
        if "target_audience" in innovation_data:
            full_description += f"\n\n**目标人群：** {innovation_data['target_audience']}"
        if "selling_points" in innovation_data and innovation_data["selling_points"]:
            full_description += f"\n\n**核心卖点：**\n" + "\n".join(f"- {sp}" for sp in innovation_data["selling_points"])
        if "challenges" in innovation_data and innovation_data["challenges"]:
            full_description += f"\n\n**潜在挑战：**\n" + "\n".join(f"- {ch}" for ch in innovation_data["challenges"])
        
        innovation = Innovation(
            project_id=project_id,
            title=innovation_data.get("title", "未命名创新"),
            description=full_description,
            features=features_json
        )
        
        db.add(innovation)
        db.commit()
        db.refresh(innovation)
        
        logger.info(f"Saved innovation to database: {innovation.id}")
        
        return innovation
    
    def _innovation_to_dict(self, innovation: Innovation) -> Dict[str, Any]:
        """
        Convert Innovation model to dictionary
        
        Args:
            innovation: Innovation model instance
            
        Returns:
            Dictionary representation
        """
        # Parse features from JSON string
        try:
            features = json.loads(innovation.features) if innovation.features else []
        except json.JSONDecodeError:
            features = []
        
        return {
            "id": innovation.id,
            "project_id": innovation.project_id,
            "title": innovation.title,
            "description": innovation.description,
            "features": features,
            "rating": innovation.rating,
            "notes": innovation.notes,
            "created_at": innovation.created_at.isoformat() if innovation.created_at else None
        }
    
    def rate_innovation(
        self,
        innovation_id: str,
        rating: int,
        notes: Optional[str],
        db: Session
    ) -> Dict[str, Any]:
        """
        Rate an innovation suggestion
        
        Args:
            innovation_id: Innovation ID
            rating: Rating value (1-5)
            notes: Optional notes
            db: Database session
            
        Returns:
            Updated innovation dictionary
            
        Raises:
            InnovationException: If innovation not found or update fails
        """
        logger.info(f"Rating innovation {innovation_id} with rating {rating}")
        
        try:
            # Find innovation
            innovation = db.query(Innovation).filter(Innovation.id == innovation_id).first()
            
            if not innovation:
                raise InnovationException(f"创新建议不存在: {innovation_id}")
            
            # Update rating and notes
            innovation.rating = rating
            if notes is not None:
                innovation.notes = notes
            
            db.commit()
            db.refresh(innovation)
            
            logger.info(f"Successfully rated innovation {innovation_id}")
            
            return {
                "id": innovation.id,
                "rating": innovation.rating,
                "notes": innovation.notes,
                "updated_at": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to rate innovation: {e}")
            raise InnovationException(f"评分失败: {str(e)}")
    
    def get_innovation(
        self,
        innovation_id: str,
        db: Session
    ) -> Optional[Dict[str, Any]]:
        """
        Get a single innovation by ID
        
        Args:
            innovation_id: Innovation ID
            db: Database session
            
        Returns:
            Innovation dictionary or None if not found
        """
        innovation = db.query(Innovation).filter(Innovation.id == innovation_id).first()
        
        if not innovation:
            return None
        
        return self._innovation_to_dict(innovation)
    
    def list_innovations(
        self,
        project_id: Optional[str],
        db: Session,
        limit: int = 100,
        offset: int = 0
    ) -> Dict[str, Any]:
        """
        List innovations, optionally filtered by project
        
        Args:
            project_id: Optional project ID to filter by
            db: Database session
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            Dictionary with innovations list and total count
        """
        query = db.query(Innovation)
        
        if project_id:
            query = query.filter(Innovation.project_id == project_id)
        
        total = query.count()
        innovations = query.order_by(Innovation.created_at.desc()).limit(limit).offset(offset).all()
        
        return {
            "innovations": [self._innovation_to_dict(i) for i in innovations],
            "total": total
        }
