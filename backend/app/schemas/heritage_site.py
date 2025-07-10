"""
基于大模型的历史遗迹信息交互平台 - 历史遗迹数据模式
定义历史遗迹相关API的输入输出数据结构
"""

from typing import Optional, List
from pydantic import BaseModel, validator
from datetime import datetime
from decimal import Decimal


class HeritageSiteBase(BaseModel):
    """历史遗迹基础模式"""
    name: str
    address: Optional[str] = None
    dynasty: Optional[str] = None
    description: Optional[str] = None
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None
    
    @validator('name')
    def validate_name(cls, v):
        if len(v.strip()) == 0:
            raise ValueError('遗迹名称不能为空')
        return v.strip()


class HeritageSiteCreate(HeritageSiteBase):
    """创建历史遗迹请求模式"""
    images: Optional[List[str]] = []


class HeritageSiteUpdate(BaseModel):
    """更新历史遗迹请求模式"""
    name: Optional[str] = None
    address: Optional[str] = None
    dynasty: Optional[str] = None
    description: Optional[str] = None
    images: Optional[List[str]] = None
    latitude: Optional[Decimal] = None
    longitude: Optional[Decimal] = None


class HeritageSiteResponse(HeritageSiteBase):
    """历史遗迹响应模式"""
    id: int
    images: Optional[List[str]] = []
    created_at: datetime
    updated_at: datetime
    created_by: Optional[int] = None
    
    class Config:
        from_attributes = True


class HeritageSiteSearch(BaseModel):
    """历史遗迹搜索请求模式"""
    query: Optional[str] = None
    dynasty: Optional[str] = None
    address: Optional[str] = None
    page: int = 1
    size: int = 10
    
    @validator('page')
    def validate_page(cls, v):
        if v < 1:
            raise ValueError('页码必须大于0')
        return v
    
    @validator('size')
    def validate_size(cls, v):
        if v < 1 or v > 100:
            raise ValueError('每页数量必须在1-100之间')
        return v


class HeritageSiteSearchResponse(BaseModel):
    """历史遗迹搜索响应模式"""
    total: int
    results: List[HeritageSiteResponse]
    page: int
    size: int 