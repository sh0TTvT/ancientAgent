"""
基于大模型的历史遗迹信息交互平台 - 认证数据模式
定义认证相关API的输入输出数据结构
"""

from pydantic import BaseModel
from app.schemas.user import UserResponse


class Token(BaseModel):
    """JWT令牌模式"""
    access_token: str
    token_type: str = "bearer"


class TokenResponse(BaseModel):
    """令牌响应模式"""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class TokenData(BaseModel):
    """令牌数据模式"""
    username: str = None 