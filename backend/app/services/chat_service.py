"""
基于大模型的历史遗迹信息交互平台 - 聊天服务
提供聊天会话和消息管理的业务逻辑功能
"""

from typing import Optional, List, Dict, Any, AsyncGenerator
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage, MessageRole
from app.models.user import User
from app.schemas.chat import (
    ChatSessionCreate, 
    ChatCompletionRequest,
    ChatSessionListResponse
)
from app.services.ragflow_retrieval_service import ragflow_retrieval_service
from app.services.ollama_service import ollama_service
from app.templates.prompt_templates import prompt_templates
from loguru import logger


class ChatService:
    """聊天服务类"""
    
    def create_session(
        self, 
        db: Session, 
        user: User, 
        session_create: ChatSessionCreate
    ) -> Optional[ChatSession]:
        """
        创建新的聊天会话
        
        Args:
            db: 数据库会话
            user: 当前用户
            session_create: 会话创建数据
            
        Returns:
            ChatSession: 创建的会话对象，失败返回None
        """
        try:
            # 创建本地会话记录
            db_session = ChatSession(
                user_id=user.id,
                title=session_create.title,
                ragflow_session_id=None  # 稍后创建RAGFlow会话时更新
            )
            
            db.add(db_session)
            db.commit()
            db.refresh(db_session)
            
            logger.info(f"创建聊天会话成功: {db_session.id}, 用户: {user.username}")
            return db_session
            
        except Exception as e:
            db.rollback()
            logger.error(f"创建聊天会话失败: {str(e)}")
            return None
    
    def get_user_sessions(
        self, 
        db: Session, 
        user_id: int,
        page: int = 1,
        size: int = 20
    ) -> ChatSessionListResponse:
        """
        获取用户的聊天会话列表
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            page: 页码
            size: 每页数量
            
        Returns:
            ChatSessionListResponse: 会话列表响应
        """
        try:
            # 查询总数
            total = db.query(ChatSession).filter(ChatSession.user_id == user_id).count()
            
            # 分页查询会话
            sessions = db.query(ChatSession)\
                .filter(ChatSession.user_id == user_id)\
                .order_by(desc(ChatSession.updated_at))\
                .offset((page - 1) * size)\
                .limit(size)\
                .all()
            
            # 转换为响应格式
            session_responses = []
            for session in sessions:
                session_responses.append({
                    "id": session.id,
                    "user_id": session.user_id,
                    "ragflow_session_id": session.ragflow_session_id,
                    "title": session.title,
                    "created_at": session.created_at,
                    "updated_at": session.updated_at,
                    "message_count": session.message_count
                })
            
            return ChatSessionListResponse(
                total=total,
                sessions=session_responses,
                page=page,
                size=size
            )
            
        except Exception as e:
            logger.error(f"获取用户会话列表失败: {str(e)}")
            return ChatSessionListResponse(
                total=0,
                sessions=[],
                page=page,
                size=size
            )
    
    def get_session_by_id(
        self, 
        db: Session, 
        session_id: int, 
        user_id: int
    ) -> Optional[ChatSession]:
        """
        根据ID获取用户的聊天会话
        
        Args:
            db: 数据库会话
            session_id: 会话ID
            user_id: 用户ID
            
        Returns:
            ChatSession: 会话对象，不存在返回None
        """
        return db.query(ChatSession)\
            .filter(ChatSession.id == session_id, ChatSession.user_id == user_id)\
            .first()
    
    def get_session_messages(
        self, 
        db: Session, 
        session_id: int,
        page: int = 1,
        size: int = 50
    ) -> List[ChatMessage]:
        """
        获取会话的消息历史
        
        Args:
            db: 数据库会话
            session_id: 会话ID
            page: 页码
            size: 每页数量
            
        Returns:
            List[ChatMessage]: 消息列表
        """
        try:
            messages = db.query(ChatMessage)\
                .filter(ChatMessage.session_id == session_id)\
                .order_by(ChatMessage.created_at)\
                .offset((page - 1) * size)\
                .limit(size)\
                .all()
            
            return messages
            
        except Exception as e:
            logger.error(f"获取会话消息失败: {str(e)}")
            return []
    
    def save_message(
        self,
        db: Session,
        session_id: int,
        role: MessageRole,
        content: str,
        references: Optional[Dict[str, Any]] = None
    ) -> Optional[ChatMessage]:
        """
        保存聊天消息
        
        Args:
            db: 数据库会话
            session_id: 会话ID
            role: 消息角色
            content: 消息内容
            references: 参考资料
            
        Returns:
            ChatMessage: 保存的消息对象，失败返回None
        """
        try:
            message = ChatMessage(
                session_id=session_id,
                role=role,
                content=content,
                references=references
            )
            
            db.add(message)
            
            # 更新会话的更新时间
            session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
            if session:
                # 触发updated_at自动更新
                session.title = session.title
            
            db.commit()
            db.refresh(message)
            
            return message
            
        except Exception as e:
            db.rollback()
            logger.error(f"保存消息失败: {str(e)}")
            return None
    
    async def chat_completion(
        self,
        db: Session,
        user: User,
        request: ChatCompletionRequest
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        处理聊天完成请求 - 使用RAGFlow检索+Ollama生成的新架构
        
        Args:
            db: 数据库会话
            user: 当前用户
            request: 聊天完成请求
            
        Yields:
            Dict[str, Any]: 流式响应数据
        """
        try:
            session = None
            
            # 获取或创建会话
            if request.session_id:
                session = self.get_session_by_id(db, request.session_id, user.id)
                if not session:
                    yield {"error": "会话不存在"}
                    return
            else:
                # 创建新会话
                session_create = ChatSessionCreate(title="新对话")
                session = self.create_session(db, user, session_create)
                if not session:
                    yield {"error": "创建会话失败"}
                    return
            
            # 保存用户消息
            user_message = self.save_message(
                db, session.id, MessageRole.user, request.question
            )
            if not user_message:
                yield {"error": "保存用户消息失败"}
                return
            
            # 第一步：从RAGFlow检索相关文档
            logger.info(f"开始处理用户问题: {request.question[:50]}...")
            
            try:
                # 检索相关文档片段
                chunks, retrieval_metadata = await ragflow_retrieval_service.retrieve_documents(
                    question=request.question,
                    page_size=5,  # 获取5个最相关的片段
                    similarity_threshold=0.1,
                    keyword=True,
                    highlight=True
                )
                
                # 格式化检索上下文
                context = await ragflow_retrieval_service.format_retrieval_context(
                    chunks, 
                    max_context_length=3000
                )
                
                logger.info(f"文档检索完成 - 找到 {len(chunks)} 个相关片段")
                
            except Exception as e:
                logger.warning(f"文档检索失败: {str(e)}")
                chunks = []
                context = ""
                retrieval_metadata = {"total_results": 0}
            
            # 第二步：构建对话历史
            conversation_history = []
            try:
                # 获取最近的对话历史（最多5轮）
                recent_messages = db.query(ChatMessage)\
                    .filter(ChatMessage.session_id == session.id)\
                    .filter(ChatMessage.id < user_message.id)\
                    .order_by(ChatMessage.created_at.desc())\
                    .limit(10)\
                    .all()
                
                # 转换为对话格式（按时间正序）
                for msg in reversed(recent_messages):
                    conversation_history.append({
                        "role": "user" if msg.role == MessageRole.user else "assistant",
                        "content": msg.content
                    })
                
                logger.info(f"加载对话历史 - {len(conversation_history)} 条消息")
                
            except Exception as e:
                logger.warning(f"加载对话历史失败: {str(e)}")
                conversation_history = []
            
            # 第三步：确定问题类型和系统提示
            question_type = prompt_templates.detect_question_type(request.question)
            has_reference = len(chunks) > 0
            has_history = len(conversation_history) > 0
            
            system_prompt = prompt_templates.get_system_prompt(
                scenario=question_type,
                has_reference=has_reference,
                conversation_history=has_history
            )
            
            # 第四步：构建Ollama对话消息
            messages = ollama_service.build_conversation_messages(
                user_question=request.question,
                context=context,
                conversation_history=conversation_history[-10:] if has_history else None,  # 限制历史长度
                system_prompt=system_prompt
            )
            
            logger.info(f"构建对话消息完成 - 问题类型: {question_type}, 有参考资料: {has_reference}")
            
            # 第五步：调用Ollama生成回答
            try:
                if request.stream:
                    # 流式响应
                    complete_answer = ""
                    async for chunk in ollama_service.chat_completion(
                        messages=messages,
                        stream=True,
                        temperature=0.7
                    ):
                        content = chunk.get("choices", [{}])[0].get("delta", {}).get("content", "")
                        finish_reason = chunk.get("choices", [{}])[0].get("finish_reason")
                        
                        if content:
                            complete_answer += content
                            
                            # 流式输出给前端
                            yield {
                                "answer": content,
                                "session_id": session.id,
                                "references": self._format_references(chunks) if chunks else None,
                                "complete": False,
                                "retrieval_info": {
                                    "total_chunks": len(chunks),
                                    "total_results": retrieval_metadata.get("total_results", 0)
                                }
                            }
                        
                        if finish_reason == "stop":
                            # 完成标志
                            yield {
                                "answer": "",
                                "session_id": session.id,
                                "references": self._format_references(chunks) if chunks else None,
                                "complete": True,
                                "retrieval_info": {
                                    "total_chunks": len(chunks),
                                    "total_results": retrieval_metadata.get("total_results", 0)
                                }
                            }
                            break
                else:
                    # 非流式响应
                    response = await ollama_service.chat_completion(
                        messages=messages,
                        stream=False,
                        temperature=0.7
                    )
                    
                    complete_answer = response.get("choices", [{}])[0].get("message", {}).get("content", "")
                    
                    # 一次性返回完整回答
                    yield {
                        "answer": complete_answer,
                        "session_id": session.id,
                        "references": self._format_references(chunks) if chunks else None,
                        "complete": True,
                        "retrieval_info": {
                            "total_chunks": len(chunks),
                            "total_results": retrieval_metadata.get("total_results", 0)
                        }
                    }
                
                # 第六步：保存助手回答
                if complete_answer:
                    assistant_message = self.save_message(
                        db, 
                        session.id, 
                        MessageRole.assistant, 
                        complete_answer,
                        self._format_references(chunks) if chunks else None
                    )
                    
                    if assistant_message:
                        # 更新会话标题（如果是第一次对话）
                        if session.title == "新对话" and len(request.question) <= 50:
                            session.title = request.question[:50]
                            db.commit()
                        
                        logger.info(f"聊天完成，会话: {session.id}, 回答长度: {len(complete_answer)}")
                else:
                    logger.warning("生成的回答为空")
                    yield {"error": "未能生成有效回答"}
            
            except Exception as e:
                logger.error(f"Ollama生成回答失败: {str(e)}")
                # 提供降级回答
                fallback_msg = prompt_templates.get_fallback_message("service_error")
                yield {
                    "answer": fallback_msg,
                    "session_id": session.id,
                    "references": None,
                    "complete": True,
                    "error": "AI服务暂时不可用"
                }
            
        except Exception as e:
            logger.error(f"聊天完成处理异常: {str(e)}")
            yield {"error": f"处理失败: {str(e)}"}
    
    def _format_references(self, chunks: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """
        格式化参考资料为前端需要的格式
        
        Args:
            chunks: 检索到的文档片段
            
        Returns:
            格式化的参考资料字典
        """
        if not chunks:
            return None
        
        try:
            references = []
            for i, chunk in enumerate(chunks, 1):
                references.append({
                    "id": i,
                    "content": chunk.get("content", ""),
                    "highlight": chunk.get("highlight", ""),
                    "similarity": chunk.get("similarity", 0),
                    "source": chunk.get("document_keyword", "未知来源"),
                    "chunk_id": chunk.get("id", "")
                })
            
            return {
                "total": len(references),
                "chunks": references
            }
            
        except Exception as e:
            logger.error(f"格式化参考资料失败: {str(e)}")
            return None
    
    def delete_session(self, db: Session, session_id: int, user_id: int) -> bool:
        """
        删除聊天会话
        
        Args:
            db: 数据库会话
            session_id: 会话ID
            user_id: 用户ID
            
        Returns:
            bool: 删除是否成功
        """
        try:
            session = self.get_session_by_id(db, session_id, user_id)
            if not session:
                return False
            
            db.delete(session)
            db.commit()
            
            logger.info(f"删除会话成功: {session_id}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"删除会话失败: {str(e)}")
            return False


# 全局聊天服务实例
chat_service = ChatService() 