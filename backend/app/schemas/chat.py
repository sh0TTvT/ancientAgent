"""
基于大模型的历史遗迹信息交互平台 - 聊天数据模式
定义聊天相关API的输入输出数据结构
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, validator
from datetime import datetime
from app.models.chat_message import MessageRole


class ChatSessionBase(BaseModel):
    """聊天会话基础模式"""
    title: str = "新对话"


class ChatSessionCreate(ChatSessionBase):
    """创建聊天会话请求模式"""
    pass


class ChatSessionResponse(ChatSessionBase):
    """聊天会话响应模式"""
    id: int
    user_id: int
    ragflow_session_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    message_count: int = 0
    
    class Config:
        from_attributes = True


class ChatMessageBase(BaseModel):
    """聊天消息基础模式"""
    role: MessageRole
    content: str


class ChatMessageCreate(ChatMessageBase):
    """创建聊天消息请求模式"""
    session_id: int
    references: Optional[Dict[str, Any]] = None


class ChatMessageResponse(ChatMessageBase):
    """聊天消息响应模式"""
    id: int
    session_id: int
    references: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChatCompletionRequest(BaseModel):
    """聊天完成请求模式"""
    question: str
    session_id: Optional[int] = None
    stream: bool = True
    
    @validator('question')
    def validate_question(cls, v):
        if len(v.strip()) == 0:
            raise ValueError('问题内容不能为空')
        return v.strip()


class ChatCompletionResponse(BaseModel):
    """聊天完成响应模式"""
    answer: str
    session_id: int
    message_id: Optional[int] = None
    references: Optional[Dict[str, Any]] = None
    complete: bool = False
    retrieval_info: Optional[Dict[str, Any]] = None  # 检索信息（总结果数、使用的chunks数等）
    error: Optional[str] = None  # 错误信息


class ChatReference(BaseModel):
    """聊天参考资料模式"""
    total: int
    chunks: List[Dict[str, Any]]


class RetrievalInfo(BaseModel):
    """检索信息模式"""
    total_chunks: int = 0  # 检索到的总chunks数
    total_results: int = 0  # 知识库中找到的总结果数
    similarity_threshold: float = 0.1  # 相似度阈值
    query: Optional[str] = None  # 原始查询


class ChatSessionListResponse(BaseModel):
    """聊天会话列表响应模式"""
    total: int
    sessions: List[ChatSessionResponse]
    page: int
    size: int 