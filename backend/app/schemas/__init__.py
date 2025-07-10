"""
基于大模型的历史遗迹信息交互平台 - Pydantic模式模块
定义API的输入输出数据结构
"""

from .user import UserCreate, UserLogin, UserResponse, UserUpdate
from .auth import Token, TokenResponse
from .heritage_site import (
    HeritageSiteCreate, 
    HeritageSiteUpdate, 
    HeritageSiteResponse,
    HeritageSiteSearch
)
from .chat import (
    ChatSessionCreate,
    ChatSessionResponse, 
    ChatMessageCreate,
    ChatMessageResponse,
    ChatCompletionRequest,
    ChatCompletionResponse
)

__all__ = [
    "UserCreate",
    "UserLogin", 
    "UserResponse",
    "UserUpdate",
    "Token",
    "TokenResponse",
    "HeritageSiteCreate",
    "HeritageSiteUpdate",
    "HeritageSiteResponse", 
    "HeritageSiteSearch",
    "ChatSessionCreate",
    "ChatSessionResponse",
    "ChatMessageCreate", 
    "ChatMessageResponse",
    "ChatCompletionRequest",
    "ChatCompletionResponse"
] 