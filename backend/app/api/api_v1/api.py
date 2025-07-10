"""
基于大模型的历史遗迹信息交互平台 - API v1主路由
集成所有API路由模块
"""

from fastapi import APIRouter
from .endpoints import auth, users, chat, heritage, admin

api_router = APIRouter()

# 认证相关路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])

# 用户相关路由
api_router.include_router(users.router, prefix="/users", tags=["用户"])

# 聊天相关路由
api_router.include_router(chat.router, prefix="/chat", tags=["聊天"])

# 历史遗迹相关路由
api_router.include_router(heritage.router, prefix="/heritage", tags=["历史遗迹"])

# 管理员相关路由
api_router.include_router(admin.router, prefix="/admin", tags=["管理员"]) 