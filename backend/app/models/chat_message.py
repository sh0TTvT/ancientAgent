"""
基于大模型的历史遗迹信息交互平台 - 聊天消息数据模型
定义聊天消息历史表的SQLAlchemy模型
"""

from sqlalchemy import Column, Integer, Text, JSON, DateTime, ForeignKey, Enum, func
from sqlalchemy.orm import relationship
from app.core.database import Base
import enum


class MessageRole(str, enum.Enum):
    """消息角色枚举"""
    user = "user"
    assistant = "assistant"


class ChatMessage(Base):
    """聊天消息数据模型"""
    
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True, comment="消息ID")
    session_id = Column(Integer, ForeignKey("chat_sessions.id"), nullable=False, comment="会话ID")
    role = Column(Enum(MessageRole), nullable=False, comment="消息角色")
    content = Column(Text, nullable=False, comment="消息内容")
    references = Column(JSON, comment="参考资料信息")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")
    
    # 建立关系
    session = relationship("ChatSession", back_populates="messages")
    
    def __repr__(self):
        return f"<ChatMessage(id={self.id}, session_id={self.session_id}, role='{self.role}')>"
    
    @property
    def reference_count(self):
        """获取参考资料数量"""
        if self.references and isinstance(self.references, dict):
            chunks = self.references.get("chunks", [])
            return len(chunks) if chunks else 0
        return 0
    
    def get_references(self):
        """获取格式化的参考资料"""
        if self.references and isinstance(self.references, dict):
            return self.references
        return {"chunks": [], "total": 0} 