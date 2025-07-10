"""
基于大模型的历史遗迹信息交互平台 - RAGFlow检索服务
专门用于从RAGFlow知识库检索相关文档片段，不依赖Chat Assistant
"""

import httpx
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from fastapi import HTTPException

from app.core.config import settings


logger = logging.getLogger(__name__)


class RAGFlowRetrievalService:
    """RAGFlow检索服务 - 专门用于文档检索"""
    
    def __init__(self):
        """初始化检索服务"""
        self.base_url = settings.RAGFLOW_BASE_URL
        self.api_key = settings.RAGFLOW_API_KEY
        self.default_dataset_id = "474ca5ee5d3811f091b1c22a01c1c593"  # test知识库ID
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        logger.info(f"RAGFlow检索服务初始化完成 - Base URL: {self.base_url}")
    
    async def retrieve_documents(
        self,
        question: str,
        dataset_ids: List[str] = None,
        similarity_threshold: float = 0.1,
        vector_similarity_weight: float = 0.3,
        top_k: int = 10,
        page_size: int = 5,
        keyword: bool = True,
        highlight: bool = True
    ) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """
        从RAGFlow知识库检索相关文档片段
        
        Args:
            question: 用户查询问题
            dataset_ids: 知识库ID列表，默认使用test知识库
            similarity_threshold: 相似度阈值（0.0-1.0）
            vector_similarity_weight: 向量相似度权重（0.0-1.0）
            top_k: 检索的候选数量
            page_size: 返回结果数量
            keyword: 是否使用关键词搜索
            highlight: 是否返回高亮内容
            
        Returns:
            Tuple[检索到的文档片段列表, 检索元数据]
            
        Raises:
            HTTPException: 检索失败时抛出异常
        """
        try:
            # 默认使用test知识库
            if dataset_ids is None:
                dataset_ids = [self.default_dataset_id]
            
            # 构建检索请求
            request_data = {
                "question": question,
                "dataset_ids": dataset_ids,
                "page": 1,
                "page_size": page_size,
                "similarity_threshold": similarity_threshold,
                "vector_similarity_weight": vector_similarity_weight,
                "top_k": top_k,
                "keyword": keyword,
                "highlight": highlight
            }
            
            logger.info(f"开始文档检索 - 问题: {question[:50]}...")
            logger.debug(f"检索参数: {request_data}")
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/v1/retrieval",
                    headers=self.headers,
                    json=request_data
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    if result.get("code") == 0:
                        data = result.get("data", {})
                        chunks = data.get("chunks", [])
                        total = data.get("total", 0)
                        
                        logger.info(f"文档检索成功 - 返回 {len(chunks)} 个片段，总共找到 {total} 个相关结果")
                        
                        # 整理检索元数据
                        metadata = {
                            "total_results": total,
                            "returned_count": len(chunks),
                            "query": question,
                            "dataset_ids": dataset_ids,
                            "similarity_threshold": similarity_threshold,
                            "retrieval_params": {
                                "vector_weight": vector_similarity_weight,
                                "top_k": top_k,
                                "keyword_enabled": keyword,
                                "highlight_enabled": highlight
                            }
                        }
                        
                        return chunks, metadata
                    else:
                        error_msg = result.get("message", "检索请求失败")
                        logger.error(f"RAGFlow检索API返回错误: {error_msg}")
                        raise HTTPException(
                            status_code=500,
                            detail=f"文档检索失败: {error_msg}"
                        )
                else:
                    logger.error(f"RAGFlow检索请求失败: HTTP {response.status_code}")
                    logger.error(f"响应内容: {response.text}")
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"检索服务请求失败: HTTP {response.status_code}"
                    )
                    
        except httpx.TimeoutException:
            logger.error("RAGFlow检索请求超时")
            raise HTTPException(
                status_code=504,
                detail="检索服务请求超时"
            )
        except httpx.RequestError as e:
            logger.error(f"RAGFlow检索请求错误: {str(e)}")
            raise HTTPException(
                status_code=503,
                detail=f"检索服务连接失败: {str(e)}"
            )
        except Exception as e:
            logger.error(f"文档检索异常: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"检索过程中发生错误: {str(e)}"
            )
    
    async def get_dataset_info(self, dataset_id: str = None) -> Dict[str, Any]:
        """
        获取知识库信息
        
        Args:
            dataset_id: 知识库ID，默认使用test知识库
            
        Returns:
            知识库信息字典
        """
        try:
            if dataset_id is None:
                dataset_id = self.default_dataset_id
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/api/v1/datasets",
                    headers=self.headers,
                    params={"id": dataset_id}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("code") == 0 and result.get("data"):
                        dataset = result["data"][0]
                        logger.info(f"获取知识库信息成功: {dataset.get('name')}")
                        return dataset
                    else:
                        logger.warning(f"知识库 {dataset_id} 不存在或无权访问")
                        return {}
                else:
                    logger.error(f"获取知识库信息失败: HTTP {response.status_code}")
                    return {}
                    
        except Exception as e:
            logger.error(f"获取知识库信息异常: {str(e)}")
            return {}
    
    async def format_retrieval_context(
        self, 
        chunks: List[Dict[str, Any]], 
        max_context_length: int = 3000
    ) -> str:
        """
        将检索到的文档片段格式化为上下文字符串
        
        Args:
            chunks: 检索到的文档片段列表
            max_context_length: 最大上下文长度（字符数）
            
        Returns:
            格式化的上下文字符串
        """
        if not chunks:
            return ""
        
        context_parts = []
        current_length = 0
        
        for i, chunk in enumerate(chunks, 1):
            content = chunk.get("content", "").strip()
            highlight = chunk.get("highlight", "").strip()
            similarity = chunk.get("similarity", 0)
            document_name = chunk.get("document_keyword", "未知文档")
            
            # 优先使用高亮内容，如果没有则使用原始内容
            display_content = highlight if highlight else content
            
            if not display_content:
                continue
            
            # 格式化文档片段
            formatted_chunk = f"""【参考资料 {i}】
来源：{document_name}
相似度：{similarity:.3f}
内容：{display_content}
"""
            
            # 检查是否超过最大长度限制
            if current_length + len(formatted_chunk) > max_context_length:
                # 如果是第一个片段就超长，则截断
                if i == 1:
                    truncated_content = display_content[:max_context_length - 200]
                    context_parts.append(f"""【参考资料 1】
来源：{document_name}
相似度：{similarity:.3f}
内容：{truncated_content}...（内容已截断）
""")
                break
            
            context_parts.append(formatted_chunk)
            current_length += len(formatted_chunk)
        
        # 拼接所有参考资料
        context = "\n".join(context_parts)
        
        # 添加使用说明
        if context:
            context = f"""以下是从历史遗迹知识库中检索到的相关参考资料：

{context}

请基于以上参考资料回答用户的问题。如果参考资料中没有相关信息，请说明无法从现有资料中找到答案。"""
        
        logger.info(f"格式化上下文完成 - 包含 {len(context_parts)} 个文档片段，总长度 {len(context)} 字符")
        
        return context
    
    async def test_retrieval(self, test_question: str = "什么是历史遗迹？") -> bool:
        """
        测试检索功能是否正常
        
        Args:
            test_question: 测试问题
            
        Returns:
            测试是否成功
        """
        try:
            chunks, metadata = await self.retrieve_documents(
                question=test_question,
                page_size=3
            )
            
            success = len(chunks) > 0 and metadata["total_results"] > 0
            logger.info(f"检索功能测试结果: {'成功' if success else '失败'}")
            
            return success
            
        except Exception as e:
            logger.error(f"检索功能测试失败: {str(e)}")
            return False


# 创建全局检索服务实例
ragflow_retrieval_service = RAGFlowRetrievalService() 