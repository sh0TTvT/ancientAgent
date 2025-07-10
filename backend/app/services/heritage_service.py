"""
基于大模型的历史遗迹信息交互平台 - 历史遗迹服务
提供历史遗迹信息管理的业务逻辑功能
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import desc, or_, and_
from app.models.heritage_site import HeritageSite
from app.models.user import User
from app.schemas.heritage_site import (
    HeritageSiteCreate, 
    HeritageSiteUpdate,
    HeritageSiteSearch,
    HeritageSiteSearchResponse
)
from app.core.elasticsearch import es_manager
from loguru import logger


class HeritageService:
    """历史遗迹服务类"""
    
    def create_heritage_site(
        self, 
        db: Session, 
        user: User, 
        site_create: HeritageSiteCreate
    ) -> Optional[HeritageSite]:
        """
        创建历史遗迹信息
        
        Args:
            db: 数据库会话
            user: 当前用户
            site_create: 遗迹创建数据
            
        Returns:
            HeritageSite: 创建的遗迹对象，失败返回None
        """
        try:
            db_site = HeritageSite(
                name=site_create.name,
                address=site_create.address,
                dynasty=site_create.dynasty,
                description=site_create.description,
                images=site_create.images,
                latitude=site_create.latitude,
                longitude=site_create.longitude,
                created_by=user.id
            )
            
            db.add(db_site)
            db.commit()
            db.refresh(db_site)
            
            # 同步到Elasticsearch
            try:
                site_data = {
                    "id": db_site.id,
                    "name": db_site.name,
                    "address": db_site.address,
                    "dynasty": db_site.dynasty,
                    "description": db_site.description,
                    "images": db_site.images,
                    "latitude": db_site.latitude,
                    "longitude": db_site.longitude,
                    "created_at": db_site.created_at.isoformat(),
                    "updated_at": db_site.updated_at.isoformat()
                }
                es_manager.index_heritage_site(site_data)
            except Exception as e:
                logger.warning(f"同步到Elasticsearch失败: {str(e)}")
            
            logger.info(f"创建历史遗迹成功: {db_site.name}, 创建者: {user.username}")
            return db_site
            
        except Exception as e:
            db.rollback()
            logger.error(f"创建历史遗迹失败: {str(e)}")
            return None
    
    def get_heritage_site_by_id(self, db: Session, site_id: int) -> Optional[HeritageSite]:
        """
        根据ID获取历史遗迹信息
        
        Args:
            db: 数据库会话
            site_id: 遗迹ID
            
        Returns:
            HeritageSite: 遗迹对象，不存在返回None
        """
        return db.query(HeritageSite).filter(HeritageSite.id == site_id).first()
    
    def update_heritage_site(
        self, 
        db: Session, 
        site_id: int,
        site_update: HeritageSiteUpdate
    ) -> Optional[HeritageSite]:
        """
        更新历史遗迹信息
        
        Args:
            db: 数据库会话
            site_id: 遗迹ID
            site_update: 更新数据
            
        Returns:
            HeritageSite: 更新后的遗迹对象，失败返回None
        """
        try:
            site = self.get_heritage_site_by_id(db, site_id)
            if not site:
                return None
            
            # 更新字段
            if site_update.name is not None:
                site.name = site_update.name
            if site_update.address is not None:
                site.address = site_update.address
            if site_update.dynasty is not None:
                site.dynasty = site_update.dynasty
            if site_update.description is not None:
                site.description = site_update.description
            if site_update.images is not None:
                site.images = site_update.images
            if site_update.latitude is not None:
                site.latitude = site_update.latitude
            if site_update.longitude is not None:
                site.longitude = site_update.longitude
            
            db.commit()
            db.refresh(site)
            
            # 同步到Elasticsearch
            try:
                site_data = {
                    "id": site.id,
                    "name": site.name,
                    "address": site.address,
                    "dynasty": site.dynasty,
                    "description": site.description,
                    "images": site.images,
                    "latitude": site.latitude,
                    "longitude": site.longitude,
                    "created_at": site.created_at.isoformat(),
                    "updated_at": site.updated_at.isoformat()
                }
                es_manager.index_heritage_site(site_data)
            except Exception as e:
                logger.warning(f"同步到Elasticsearch失败: {str(e)}")
            
            logger.info(f"更新历史遗迹成功: {site.name}")
            return site
            
        except Exception as e:
            db.rollback()
            logger.error(f"更新历史遗迹失败: {str(e)}")
            return None
    
    def delete_heritage_site(self, db: Session, site_id: int) -> bool:
        """
        删除历史遗迹信息
        
        Args:
            db: 数据库会话
            site_id: 遗迹ID
            
        Returns:
            bool: 删除是否成功
        """
        try:
            site = self.get_heritage_site_by_id(db, site_id)
            if not site:
                return False
            
            db.delete(site)
            db.commit()
            
            # 从Elasticsearch中删除
            try:
                es_manager.delete_heritage_site(site_id)
            except Exception as e:
                logger.warning(f"从Elasticsearch删除失败: {str(e)}")
            
            logger.info(f"删除历史遗迹成功: {site.name}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"删除历史遗迹失败: {str(e)}")
            return False
    
    def get_heritage_sites(
        self, 
        db: Session,
        page: int = 1,
        size: int = 20,
        dynasty: Optional[str] = None
    ) -> HeritageSiteSearchResponse:
        """
        获取历史遗迹列表
        
        Args:
            db: 数据库会话
            page: 页码
            size: 每页数量
            dynasty: 朝代筛选
            
        Returns:
            HeritageSiteSearchResponse: 遗迹列表响应
        """
        try:
            query = db.query(HeritageSite)
            
            # 朝代筛选
            if dynasty:
                query = query.filter(HeritageSite.dynasty == dynasty)
            
            # 查询总数
            total = query.count()
            
            # 分页查询
            sites = query.order_by(desc(HeritageSite.created_at))\
                .offset((page - 1) * size)\
                .limit(size)\
                .all()
            
            return HeritageSiteSearchResponse(
                total=total,
                results=sites,
                page=page,
                size=size
            )
            
        except Exception as e:
            logger.error(f"获取历史遗迹列表失败: {str(e)}")
            return HeritageSiteSearchResponse(
                total=0,
                results=[],
                page=page,
                size=size
            )
    
    def search_heritage_sites(self, search_request: HeritageSiteSearch) -> HeritageSiteSearchResponse:
        """
        搜索历史遗迹（使用Elasticsearch）
        
        Args:
            search_request: 搜索请求
            
        Returns:
            HeritageSiteSearchResponse: 搜索结果
        """
        try:
            # 使用Elasticsearch搜索
            search_result = es_manager.search_heritage_sites(
                query=search_request.query,
                dynasty=search_request.dynasty,
                address=search_request.address,
                page=search_request.page,
                size=search_request.size
            )
            
            # 转换搜索结果
            results = []
            for item in search_result["results"]:
                results.append({
                    "id": item["id"],
                    "name": item["name"],
                    "address": item.get("address", ""),
                    "dynasty": item.get("dynasty", ""),
                    "description": item.get("description", ""),
                    "images": item.get("images", []),
                    "latitude": item.get("location", {}).get("lat"),
                    "longitude": item.get("location", {}).get("lon"),
                    "created_at": item.get("created_at"),
                    "updated_at": item.get("updated_at")
                })
            
            return HeritageSiteSearchResponse(
                total=search_result["total"],
                results=results,
                page=search_result["page"],
                size=search_result["size"]
            )
            
        except Exception as e:
            logger.error(f"搜索历史遗迹失败: {str(e)}")
            return HeritageSiteSearchResponse(
                total=0,
                results=[],
                page=search_request.page,
                size=search_request.size
            )
    
    def get_heritage_sites_by_dynasty(self, db: Session) -> List[dict]:
        """
        获取按朝代分组的遗迹统计信息
        
        Args:
            db: 数据库会话
            
        Returns:
            List[dict]: 朝代统计信息
        """
        try:
            # 使用原生SQL查询朝代统计
            result = db.execute("""
                SELECT dynasty, COUNT(*) as count 
                FROM heritage_sites 
                WHERE dynasty IS NOT NULL AND dynasty != ''
                GROUP BY dynasty 
                ORDER BY count DESC
            """)
            
            dynasty_stats = []
            for row in result:
                dynasty_stats.append({
                    "dynasty": row.dynasty,
                    "count": row.count
                })
            
            return dynasty_stats
            
        except Exception as e:
            logger.error(f"获取朝代统计失败: {str(e)}")
            return []
    
    def get_dashboard_stats(self, db: Session) -> dict:
        """
        获取管理员仪表盘统计数据
        
        Args:
            db: 数据库会话
            
        Returns:
            dict: 统计数据
        """
        try:
            # 遗迹总数
            total_sites = db.query(HeritageSite).count()
            
            # 地区数量（根据地址前缀统计）
            unique_locations = db.execute("""
                SELECT COUNT(DISTINCT 
                    CASE 
                        WHEN address LIKE '%省%' THEN SUBSTRING_INDEX(address, '省', 1)
                        WHEN address LIKE '%市%' THEN SUBSTRING_INDEX(address, '市', 1)
                        WHEN address LIKE '%自治区%' THEN SUBSTRING_INDEX(address, '自治区', 1)
                        ELSE SUBSTRING_INDEX(address, ' ', 1)
                    END
                ) as count
                FROM heritage_sites 
                WHERE address IS NOT NULL AND address != ''
            """).scalar()
            
            # 朝代统计
            dynasty_stats = self.get_heritage_sites_by_dynasty(db)
            
            return {
                "total_sites": total_sites,
                "total_locations": unique_locations or 0,
                "dynasty_stats": dynasty_stats[:10]  # 前10个朝代
            }
            
        except Exception as e:
            logger.error(f"获取仪表盘统计失败: {str(e)}")
            return {
                "total_sites": 0,
                "total_locations": 0,
                "dynasty_stats": []
            }


# 全局历史遗迹服务实例
heritage_service = HeritageService() 