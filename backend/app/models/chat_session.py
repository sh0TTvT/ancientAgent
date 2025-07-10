"""
基于大模型的历史遗迹信息交互平台 - 聊天会话数据模型
定义聊天会话记录表的SQLAlchemy模型
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class ChatSession(Base):
    """聊天会话数据模型"""
    
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True, index=True, comment="会话ID")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户ID")
    ragflow_session_id = Column(String(100), index=True, comment="RAGFlow会话ID")
    title = Column(String(200), default="新对话", comment="会话标题")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 建立关系
    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ChatSession(id={self.id}, user_id={self.user_id}, title='{self.title}')>"
    
    @property
    def message_count(self):
        """获取消息数量"""
        return len(self.messages) if self.messages else 0
    
    def get_last_message(self):
        """获取最后一条消息"""
        if self.messages:
            return max(self.messages, key=lambda x: x.created_at)
        return None 