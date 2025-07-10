"""
基于大模型的历史遗迹信息交互平台 - 用户管理API路由
提供用户信息管理和密码重置功能
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate, UserResetPassword
from app.services.user_service import user_service
from app.utils.auth import get_current_active_user
from loguru import logger

router = APIRouter()


@router.get("/me", response_model=UserResponse, summary="获取当前用户信息")
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """获取当前登录用户的信息"""
    return current_user


@router.put("/me", response_model=UserResponse, summary="更新当前用户信息")
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """更新当前登录用户的信息"""
    try:
        updated_user = user_service.update_user(db, current_user.id, user_update)
        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="更新用户信息失败"
            )
        return updated_user
    except Exception as e:
        logger.error(f"更新用户信息异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新失败，请稍后重试"
        )


@router.post("/reset-password", summary="重置密码")
async def reset_password(
    reset_data: UserResetPassword,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """重置当前用户密码"""
    try:
        success = user_service.reset_password(db, current_user.id, reset_data)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="旧密码错误或重置失败"
            )
        return {"message": "密码重置成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"密码重置异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="重置失败，请稍后重试"
        ) 