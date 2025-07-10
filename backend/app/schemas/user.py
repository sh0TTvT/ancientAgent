"""
基于大模型的历史遗迹信息交互平台 - 用户数据模式
定义用户相关API的输入输出数据结构
"""

from typing import Optional
from pydantic import BaseModel, validator
from datetime import datetime
from app.models.user import UserRole


class UserBase(BaseModel):
    """用户基础模式"""
    username: str
    email: Optional[str] = None
    role: UserRole = UserRole.user
    
    @validator('username')
    def validate_username(cls, v):
        if len(v) < 3 or len(v) > 50:
            raise ValueError('用户名长度必须在3-50个字符之间')
        return v


class UserCreate(UserBase):
    """创建用户请求模式"""
    password: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('密码长度不能少于6个字符')
        return v


class UserLogin(BaseModel):
    """用户登录请求模式"""
    username: str
    password: str


class UserUpdate(BaseModel):
    """更新用户请求模式"""
    email: Optional[str] = None
    role: Optional[UserRole] = None


class UserResponse(UserBase):
    """用户响应模式"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserResetPassword(BaseModel):
    """重置密码请求模式"""
    old_password: str
    new_password: str
    
    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < 6:
            raise ValueError('新密码长度不能少于6个字符')
        return v