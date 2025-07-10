"""
基于大模型的历史遗迹信息交互平台 - 历史遗迹数据模型
定义历史遗迹信息表的SQLAlchemy模型
"""

from sqlalchemy import Column, Integer, String, Text, JSON, DateTime, Numeric, ForeignKey, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class HeritageSite(Base):
    """历史遗迹数据模型"""
    
    __tablename__ = "heritage_sites"
    
    id = Column(Integer, primary_key=True, index=True, comment="遗迹ID")
    name = Column(String(200), nullable=False, index=True, comment="遗迹名称")
    address = Column(String(500), comment="遗迹地址")
    dynasty = Column(String(100), index=True, comment="所属朝代")
    description = Column(Text, comment="遗迹描述")
    images = Column(JSON, comment="图片信息")
    latitude = Column(Numeric(10, 8), comment="纬度")
    longitude = Column(Numeric(11, 8), comment="经度")
    created_at = Column(DateTime, default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), comment="更新时间")
    created_by = Column(Integer, ForeignKey("users.id"), comment="创建者ID")
    
    # 建立关系
    creator = relationship("User", back_populates="heritage_sites")
    
    def __repr__(self):
        return f"<HeritageSite(id={self.id}, name='{self.name}', dynasty='{self.dynasty}')>"
    
    @property
    def image_list(self):
        """获取图片列表，如果images为空则返回空列表"""
        return self.images if self.images else []
    
    @property
    def location(self):
        """获取地理位置，返回经纬度字典"""
        if self.latitude and self.longitude:
            return {
                "latitude": float(self.latitude),
                "longitude": float(self.longitude)
            }
        return None 