"""
基于大模型的历史遗迹信息交互平台 - 历史遗迹API路由
提供历史遗迹搜索、查看详情等功能
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.user import User
from app.schemas.heritage_site import (
    HeritageSiteResponse,
    HeritageSiteSearch,
    HeritageSiteSearchResponse
)
from app.services.heritage_service import heritage_service
from app.utils.auth import get_current_active_user
from loguru import logger

router = APIRouter()


@router.get("/search", response_model=HeritageSiteSearchResponse, summary="搜索历史遗迹")
async def search_heritage_sites(
    query: str = Query(None, description="搜索关键词"),
    dynasty: str = Query(None, description="朝代筛选"),
    address: str = Query(None, description="地址筛选"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_active_user)
):
    """
    搜索历史遗迹
    支持按名称、朝代、地址等条件搜索和筛选
    """
    try:
        search_request = HeritageSiteSearch(
            query=query,
            dynasty=dynasty,
            address=address,
            page=page,
            size=size
        )
        return heritage_service.search_heritage_sites(search_request)
    except Exception as e:
        logger.error(f"搜索历史遗迹异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="搜索失败，请稍后重试"
        )


@router.get("/list", response_model=HeritageSiteSearchResponse, summary="获取历史遗迹列表")
async def get_heritage_sites(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(20, ge=1, le=100, description="每页数量"),
    dynasty: str = Query(None, description="朝代筛选"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """获取历史遗迹列表，支持分页和朝代筛选"""
    try:
        return heritage_service.get_heritage_sites(db, page, size, dynasty)
    except Exception as e:
        logger.error(f"获取历史遗迹列表异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取失败，请稍后重试"
        )


@router.get("/{site_id}", response_model=HeritageSiteResponse, summary="获取历史遗迹详情")
async def get_heritage_site(
    site_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """获取指定历史遗迹的详细信息"""
    try:
        site = heritage_service.get_heritage_site_by_id(db, site_id)
        if not site:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="历史遗迹不存在"
            )
        return site
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取历史遗迹详情异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取失败，请稍后重试"
        ) 