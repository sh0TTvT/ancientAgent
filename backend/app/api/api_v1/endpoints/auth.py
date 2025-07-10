"""
基于大模型的历史遗迹信息交互平台 - 认证API路由
提供用户注册、登录、令牌刷新等认证功能
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.user import UserCreate, UserLogin
from app.schemas.auth import TokenResponse
from app.services.user_service import user_service
from app.utils.security import create_access_token
from loguru import logger

router = APIRouter()


@router.post("/register", response_model=TokenResponse, summary="用户注册")
async def register(
    user_create: UserCreate,
    db: Session = Depends(get_db)
):
    """
    用户注册接口
    
    Args:
        user_create: 用户注册信息
        db: 数据库会话
        
    Returns:
        TokenResponse: 包含访问令牌和用户信息的响应
        
    Raises:
        HTTPException: 用户名已存在或注册失败时抛出400异常
    """
    try:
        # 创建用户
        user = user_service.create_user(db, user_create)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在或注册失败"
            )
        
        # 生成访问令牌
        access_token = create_access_token(data={"sub": user.username})
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user={
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role,
                "created_at": user.created_at,
                "updated_at": user.updated_at
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"用户注册异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="注册失败，请稍后重试"
        )


@router.post("/login", response_model=TokenResponse, summary="用户登录")
async def login(
    user_login: UserLogin,
    db: Session = Depends(get_db)
):
    """
    用户登录接口
    
    Args:
        user_login: 用户登录信息
        db: 数据库会话
        
    Returns:
        TokenResponse: 包含访问令牌和用户信息的响应
        
    Raises:
        HTTPException: 用户名或密码错误时抛出401异常
    """
    try:
        # 验证用户身份
        user = user_service.authenticate_user(
            db, user_login.username, user_login.password
        )
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误"
            )
        
        # 生成访问令牌
        access_token = create_access_token(data={"sub": user.username})
        
        logger.info(f"用户登录成功: {user.username}")
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user={
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role,
                "created_at": user.created_at,
                "updated_at": user.updated_at
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"用户登录异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="登录失败，请稍后重试"
        )