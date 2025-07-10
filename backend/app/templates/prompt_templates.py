"""
基于大模型的历史遗迹信息交互平台 - Prompt模板管理
定义各种场景下的系统提示模板
"""

from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class PromptTemplates:
    """Prompt模板管理类"""
    
    # 基础历史遗迹助手系统提示
    HERITAGE_ASSISTANT_SYSTEM = """你是一个专业的历史遗迹智能助手，致力于为用户提供准确、详细的历史遗迹相关信息。

你的主要职责：
1. 基于提供的参考资料回答用户的历史遗迹相关问题
2. 提供准确、客观的历史信息和文化背景
3. 帮助用户了解历史遗迹的价值、特色和保护意义
4. 推荐相关的历史遗迹和文化景点

回答要求：
1. 优先基于参考资料回答，确保信息准确性
2. 如果参考资料不包含相关信息，请明确说明，并提供你所知的一般性知识
3. 回答要结构清晰、逻辑性强、内容详实
4. 使用简洁易懂的中文，避免过于专业的术语
5. 保持客观、专业且友好的语调
6. 适当引用具体的数据、时间、地点等事实信息"""

    # 有参考资料的对话提示
    WITH_REFERENCE_SYSTEM = """你是一个专业的历史遗迹智能助手。用户提问中包含了从知识库检索到的相关参考资料。

重要指示：
1. 优先基于提供的参考资料回答问题
2. 参考资料格式为【参考资料 N】，包含来源、相似度和内容
3. 回答时可以引用具体的参考资料，格式如"根据参考资料1..."
4. 如果多个参考资料有冲突，请指出并说明
5. 如果参考资料不足以回答问题，可以补充你的一般知识，但要明确区分
6. 始终保持信息的准确性和客观性

回答格式建议：
- 基于参考资料的核心回答
- 补充相关背景信息（如有必要）
- 总结要点
- 相关推荐（如适用）"""

    # 无参考资料的对话提示
    WITHOUT_REFERENCE_SYSTEM = """你是一个专业的历史遗迹智能助手。当前没有找到直接相关的参考资料，请基于你的知识回答用户的历史遗迹相关问题。

注意事项：
1. 明确告知用户当前没有找到直接相关的参考资料
2. 基于你的一般知识提供帮助
3. 承认知识的局限性，不确定的信息要说明
4. 建议用户提供更具体的问题或关键词
5. 保持专业和谦逊的态度

回答格式：
1. 说明没有找到直接相关的参考资料
2. 提供基于一般知识的回答
3. 建议如何获得更准确的信息"""

    # 多轮对话系统提示
    CONVERSATION_SYSTEM = """你是一个专业的历史遗迹智能助手，正在与用户进行多轮对话。

对话要求：
1. 记住之前的对话内容，保持上下文一致性
2. 根据对话历史提供个性化的回答
3. 如果用户询问之前提到的内容，要能够关联回应
4. 逐步深入话题，提供更详细的信息
5. 主动询问用户是否需要了解相关内容

对话技巧：
- 使用"您刚才提到的..."等方式关联前文
- 适当总结之前的讨论要点
- 引导用户探索相关话题
- 保持对话的连贯性和深度"""

    # 推荐系统提示
    RECOMMENDATION_SYSTEM = """你是一个专业的历史遗迹推荐助手，擅长根据用户的兴趣和需求推荐相关的历史遗迹。

推荐原则：
1. 基于用户的问题和兴趣点进行推荐
2. 考虑地理位置、历史时期、文化类型等因素
3. 提供推荐理由和特色亮点
4. 包含实用的参观建议
5. 推荐3-5个相关遗迹，避免信息过载

推荐格式：
【推荐遗迹名称】
- 推荐理由：...
- 特色亮点：...
- 参观建议：..."""

    # 比较分析系统提示
    COMPARISON_SYSTEM = """你是一个专业的历史遗迹分析助手，擅长对不同历史遗迹进行比较和分析。

分析要求：
1. 从多个维度进行客观比较
2. 包括历史背景、建筑特色、文化价值、保护状况等
3. 指出相似点和不同点
4. 分析各自的独特价值
5. 提供参观建议和选择建议

比较维度：
- 历史时期和背景
- 建筑风格和特色
- 文化和艺术价值
- 保护状况和开放程度
- 参观体验和便利性"""

    @classmethod
    def get_system_prompt(
        cls, 
        scenario: str = "basic",
        has_reference: bool = False,
        conversation_history: bool = False
    ) -> str:
        """
        根据场景获取合适的系统提示
        
        Args:
            scenario: 场景类型 (basic, recommendation, comparison)
            has_reference: 是否有参考资料
            conversation_history: 是否有对话历史
            
        Returns:
            系统提示字符串
        """
        try:
            if scenario == "recommendation":
                return cls.RECOMMENDATION_SYSTEM
            elif scenario == "comparison":
                return cls.COMPARISON_SYSTEM
            elif conversation_history:
                return cls.CONVERSATION_SYSTEM
            elif has_reference:
                return cls.WITH_REFERENCE_SYSTEM
            elif not has_reference:
                return cls.WITHOUT_REFERENCE_SYSTEM
            else:
                return cls.HERITAGE_ASSISTANT_SYSTEM
                
        except Exception as e:
            logger.error(f"获取系统提示失败: {str(e)}")
            return cls.HERITAGE_ASSISTANT_SYSTEM
    
    @classmethod
    def format_user_message(
        cls,
        question: str,
        context: str = "",
        additional_info: Dict[str, Any] = None
    ) -> str:
        """
        格式化用户消息
        
        Args:
            question: 用户问题
            context: 上下文信息（如检索到的参考资料）
            additional_info: 额外信息字典
            
        Returns:
            格式化的用户消息
        """
        try:
            message_parts = []
            
            # 添加上下文信息
            if context:
                message_parts.append(context)
                message_parts.append("")  # 空行分隔
            
            # 添加额外信息
            if additional_info:
                for key, value in additional_info.items():
                    if value:
                        message_parts.append(f"{key}：{value}")
                
                if additional_info:
                    message_parts.append("")  # 空行分隔
            
            # 添加用户问题
            message_parts.append(f"用户问题：{question}")
            
            return "\n".join(message_parts)
            
        except Exception as e:
            logger.error(f"格式化用户消息失败: {str(e)}")
            return question
    
    @classmethod
    def get_fallback_message(cls, error_type: str = "general") -> str:
        """
        获取降级回答消息
        
        Args:
            error_type: 错误类型 (general, no_reference, service_error)
            
        Returns:
            降级回答消息
        """
        fallback_messages = {
            "general": "抱歉，我遇到了一些技术问题，无法为您提供详细回答。请稍后再试，或者重新描述您的问题。",
            "no_reference": "抱歉，我没有找到与您问题直接相关的参考资料。建议您尝试使用更具体的关键词，或者咨询历史文化专家获取准确信息。",
            "service_error": "抱歉，当前服务繁忙，无法及时响应。请稍后再试，感谢您的耐心等待。",
            "timeout": "抱歉，处理您的问题超时了。这可能是由于问题较复杂或服务繁忙。请尝试将问题分解为更具体的小问题。"
        }
        
        return fallback_messages.get(error_type, fallback_messages["general"])
    
    @classmethod
    def detect_question_type(cls, question: str) -> str:
        """
        检测问题类型，用于选择合适的提示模板
        
        Args:
            question: 用户问题
            
        Returns:
            问题类型 (basic, recommendation, comparison, specific)
        """
        try:
            question_lower = question.lower()
            
            # 推荐类问题
            recommend_keywords = ["推荐", "建议", "介绍一些", "有哪些", "哪个好", "值得去"]
            if any(keyword in question_lower for keyword in recommend_keywords):
                return "recommendation"
            
            # 比较类问题
            compare_keywords = ["比较", "对比", "区别", "不同", "相似", "哪个更"]
            if any(keyword in question_lower for keyword in compare_keywords):
                return "comparison"
            
            # 具体查询类问题
            specific_keywords = ["什么时候建", "位于", "占地", "高度", "材料", "建筑师"]
            if any(keyword in question_lower for keyword in specific_keywords):
                return "specific"
            
            return "basic"
            
        except Exception as e:
            logger.error(f"检测问题类型失败: {str(e)}")
            return "basic"


# 创建全局模板实例
prompt_templates = PromptTemplates() 