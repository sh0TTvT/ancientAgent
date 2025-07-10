"""
基于大模型的历史遗迹信息交互平台 - Elasticsearch配置
提供搜索引擎连接和索引管理功能
"""

from elasticsearch import Elasticsearch
from app.core.config import settings
from loguru import logger
import json


class ElasticsearchManager:
    """Elasticsearch管理器"""
    
    def __init__(self):
        """初始化Elasticsearch连接"""
        self.es = Elasticsearch([settings.ELASTICSEARCH_URL])
        self.heritage_index = f"{settings.ELASTICSEARCH_INDEX_PREFIX}heritage_sites"
    
    def create_heritage_index(self):
        """创建历史遗迹索引"""
        index_mapping = {
            "mappings": {
                "properties": {
                    "id": {"type": "integer"},
                    "name": {
                        "type": "text",
                        "analyzer": "ik_max_word",
                        "search_analyzer": "ik_smart",
                        "fields": {
                            "keyword": {"type": "keyword"}
                        }
                    },
                    "address": {
                        "type": "text", 
                        "analyzer": "ik_max_word",
                        "search_analyzer": "ik_smart"
                    },
                    "dynasty": {
                        "type": "keyword"
                    },
                    "description": {
                        "type": "text",
                        "analyzer": "ik_max_word",
                        "search_analyzer": "ik_smart"
                    },
                    "location": {
                        "type": "geo_point"
                    },
                    "images": {
                        "type": "keyword"
                    },
                    "created_at": {
                        "type": "date"
                    },
                    "updated_at": {
                        "type": "date"
                    }
                }
            },
            "settings": {
                "number_of_shards": 1,
                "number_of_replicas": 0,
                "analysis": {
                    "analyzer": {
                        "default": {
                            "type": "standard"
                        }
                    }
                }
            }
        }
        
        try:
            if not self.es.indices.exists(index=self.heritage_index):
                self.es.indices.create(
                    index=self.heritage_index,
                    body=index_mapping
                )
                logger.info(f"创建Elasticsearch索引成功: {self.heritage_index}")
            else:
                logger.info(f"Elasticsearch索引已存在: {self.heritage_index}")
                
        except Exception as e:
            logger.error(f"创建Elasticsearch索引失败: {str(e)}")
            raise e
    
    def index_heritage_site(self, heritage_site_data):
        """索引单个遗迹信息"""
        try:
            doc = {
                "id": heritage_site_data["id"],
                "name": heritage_site_data["name"],
                "address": heritage_site_data.get("address", ""),
                "dynasty": heritage_site_data.get("dynasty", ""),
                "description": heritage_site_data.get("description", ""),
                "images": heritage_site_data.get("images", []),
                "created_at": heritage_site_data.get("created_at"),
                "updated_at": heritage_site_data.get("updated_at")
            }
            
            # 添加地理位置信息
            if heritage_site_data.get("latitude") and heritage_site_data.get("longitude"):
                doc["location"] = {
                    "lat": float(heritage_site_data["latitude"]),
                    "lon": float(heritage_site_data["longitude"])
                }
            
            self.es.index(
                index=self.heritage_index,
                id=heritage_site_data["id"],
                body=doc
            )
            logger.info(f"索引遗迹信息成功: {heritage_site_data['name']}")
            
        except Exception as e:
            logger.error(f"索引遗迹信息失败: {str(e)}")
            raise e
    
    def search_heritage_sites(self, query=None, dynasty=None, address=None, page=1, size=10):
        """搜索历史遗迹"""
        try:
            # 构建搜索条件
            must_clauses = []
            
            if query:
                must_clauses.append({
                    "multi_match": {
                        "query": query,
                        "fields": ["name^3", "description^2", "address"],
                        "type": "best_fields",
                        "fuzziness": "AUTO"
                    }
                })
            
            if dynasty:
                must_clauses.append({
                    "term": {"dynasty": dynasty}
                })
            
            if address:
                must_clauses.append({
                    "match": {"address": address}
                })
            
            # 如果没有任何查询条件，返回所有结果
            if not must_clauses:
                search_body = {
                    "query": {"match_all": {}},
                    "from": (page - 1) * size,
                    "size": size,
                    "sort": [{"created_at": {"order": "desc"}}]
                }
            else:
                search_body = {
                    "query": {
                        "bool": {
                            "must": must_clauses
                        }
                    },
                    "from": (page - 1) * size,
                    "size": size,
                    "sort": [{"_score": {"order": "desc"}}, {"created_at": {"order": "desc"}}]
                }
            
            response = self.es.search(
                index=self.heritage_index,
                body=search_body
            )
            
            return {
                "total": response["hits"]["total"]["value"],
                "results": [hit["_source"] for hit in response["hits"]["hits"]],
                "page": page,
                "size": size
            }
            
        except Exception as e:
            logger.error(f"搜索遗迹信息失败: {str(e)}")
            return {"total": 0, "results": [], "page": page, "size": size}
    
    def delete_heritage_site(self, heritage_id):
        """删除遗迹索引"""
        try:
            self.es.delete(
                index=self.heritage_index,
                id=heritage_id
            )
            logger.info(f"删除遗迹索引成功: {heritage_id}")
        except Exception as e:
            logger.error(f"删除遗迹索引失败: {str(e)}")
    
    def health_check(self):
        """检查Elasticsearch健康状态"""
        try:
            health = self.es.cluster.health()
            return health["status"] in ["green", "yellow"]
        except Exception as e:
            logger.error(f"Elasticsearch健康检查失败: {str(e)}")
            return False


# 全局Elasticsearch管理器实例
es_manager = ElasticsearchManager() 