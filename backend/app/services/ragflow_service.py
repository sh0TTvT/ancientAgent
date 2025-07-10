"""
基于大模型的历史遗迹信息交互平台 - RAGFlow知识库管理服务  
提供与RAGFlow API的集成功能，专注于知识库管理和文档操作
注意：Chat Assistant功能已移除，现在使用检索+Ollama的方式
"""

import httpx
import json
from typing import Optional, Dict, Any, List
from loguru import logger
from app.core.config import settings


class RAGFlowService:
    """RAGFlow知识库管理服务类"""
    
    def __init__(self):
        """初始化RAGFlow服务"""
        self.base_url = settings.RAGFLOW_BASE_URL
        self.api_key = settings.RAGFLOW_API_KEY
        self.knowledge_base_id = settings.RAGFLOW_KNOWLEDGE_BASE_ID
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        logger.info(f"RAGFlow知识库管理服务初始化完成 - KB ID: {self.knowledge_base_id}")
    
    async def get_knowledge_base_info(self, kb_id: str = None) -> Optional[Dict[str, Any]]:
        """
        获取知识库基本信息
        
        Args:
            kb_id: 知识库ID，默认使用配置的知识库
            
        Returns:
            知识库信息字典，失败返回None
        """
        try:
            if kb_id is None:
                kb_id = self.knowledge_base_id
                
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/api/v1/datasets",
                    headers=self.headers,
                    params={"id": kb_id}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("code") == 0 and result.get("data"):
                        kb_info = result["data"][0]
                        logger.info(f"获取知识库信息成功: {kb_info.get('name')}")
                        return kb_info
                    else:
                        logger.warning(f"知识库 {kb_id} 不存在或无权访问")
                        return None
                else:
                    logger.error(f"获取知识库信息失败: HTTP {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"获取知识库信息异常: {str(e)}")
            return None
    
    async def get_knowledge_base_documents(self, kb_id: str = None) -> List[Dict[str, Any]]:
        """
        获取知识库中的文档列表
        
        Args:
            kb_id: 知识库ID，默认使用配置的知识库
            
        Returns:
            文档列表，失败返回空列表
        """
        try:
            if kb_id is None:
                kb_id = self.knowledge_base_id
                
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/api/v1/datasets/{kb_id}/documents",
                    headers=self.headers
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("code") == 0:
                        docs = result.get("data", {}).get("docs", [])
                        logger.info(f"获取知识库文档成功，共 {len(docs)} 个文档")
                        return docs
                    else:
                        logger.error(f"获取知识库文档失败: {result.get('message')}")
                        return []
                else:
                    logger.error(f"获取知识库文档失败: HTTP {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.error(f"获取知识库文档异常: {str(e)}")
            return []
    
    async def get_document_chunks(self, document_id: str, kb_id: str = None) -> List[Dict[str, Any]]:
        """
        获取指定文档的chunks
        
        Args:
            document_id: 文档ID
            kb_id: 知识库ID，默认使用配置的知识库
            
        Returns:
            文档chunks列表，失败返回空列表
        """
        try:
            if kb_id is None:
                kb_id = self.knowledge_base_id
                
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/api/v1/datasets/{kb_id}/documents/{document_id}/chunks",
                    headers=self.headers,
                    params={"page_size": 1000}  # 获取更多chunks
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("code") == 0:
                        chunks = result.get("data", {}).get("chunks", [])
                        total = result.get("data", {}).get("total", 0)
                        logger.info(f"获取文档chunks成功，共 {total} 个chunks")
                        return chunks
                    else:
                        logger.error(f"获取文档chunks失败: {result.get('message')}")
                        return []
                else:
                    logger.error(f"获取文档chunks失败: HTTP {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.error(f"获取文档chunks异常: {str(e)}")
            return []
    
    async def check_knowledge_base_status(self, kb_id: str = None) -> bool:
        """
        检查知识库状态是否正常
        
        Args:
            kb_id: 知识库ID，默认使用配置的知识库
            
        Returns:
            知识库是否可用
        """
        try:
            kb_info = await self.get_knowledge_base_info(kb_id)
            if not kb_info:
                return False
            
            # 检查知识库是否有文档和chunks
            documents = await self.get_knowledge_base_documents(kb_id)
            if not documents:
                logger.warning("知识库中没有文档")
                return False
            
            # 检查是否有可用的chunks
            total_chunks = 0
            for doc in documents:
                if doc.get("chunk_count", 0) > 0:
                    total_chunks += doc["chunk_count"]
            
            if total_chunks == 0:
                logger.warning("知识库中没有可用的chunks")
                return False
            
            logger.info(f"知识库状态正常 - 文档数: {len(documents)}, 总chunks: {total_chunks}")
            return True
            
        except Exception as e:
            logger.error(f"检查知识库状态异常: {str(e)}")
            return False


# 全局RAGFlow服务实例
ragflow_service = RAGFlowService()