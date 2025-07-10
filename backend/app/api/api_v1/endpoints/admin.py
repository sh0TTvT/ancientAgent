"""
基于大模型的历史遗迹信息交互平台 - 管理员API路由
提供管理员仪表盘和遗迹信息管理功能
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.schemas.heritage_site import (
    HeritageSiteCreate,
    HeritageSiteUpdate,
    HeritageSiteResponse
)
from app.services.heritage_service import heritage_service
from app.utils.auth import get_current_admin_user
from loguru import logger

router = APIRouter()


@router.get("/dashboard", summary="管理员仪表盘")
async def get_dashboard_stats(
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """获取管理员仪表盘统计数据"""
    try:
        stats = heritage_service.get_dashboard_stats(db)
        return {
            "total_sites": stats["total_sites"],
            "total_locations": stats["total_locations"],
            "dynasty_stats": stats["dynasty_stats"],
            "status": "success"
        }
    except Exception as e:
        logger.error(f"获取仪表盘数据异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取失败，请稍后重试"
        )


@router.post("/heritage", response_model=HeritageSiteResponse, summary="创建历史遗迹")
async def create_heritage_site(
    site_create: HeritageSiteCreate,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """创建新的历史遗迹信息"""
    try:
        site = heritage_service.create_heritage_site(db, current_admin, site_create)
        if not site:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="创建历史遗迹失败"
            )
        return site
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"创建历史遗迹异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建失败，请稍后重试"
        )


@router.put("/heritage/{site_id}", response_model=HeritageSiteResponse, summary="更新历史遗迹")
async def update_heritage_site(
    site_id: int,
    site_update: HeritageSiteUpdate,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """更新历史遗迹信息"""
    try:
        site = heritage_service.update_heritage_site(db, site_id, site_update)
        if not site:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="历史遗迹不存在或更新失败"
            )
        return site
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"更新历史遗迹异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新失败，请稍后重试"
        )


@router.delete("/heritage/{site_id}", summary="删除历史遗迹")
async def delete_heritage_site(
    site_id: int,
    current_admin: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db)
):
    """删除历史遗迹信息"""
    try:
        success = heritage_service.delete_heritage_site(db, site_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="历史遗迹不存在或删除失败"
            )
        return {"message": "历史遗迹删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除历史遗迹异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除失败，请稍后重试"
        ) 