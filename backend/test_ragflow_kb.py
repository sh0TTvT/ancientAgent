"""
基于大模型的历史遗迹信息交互平台 - RAGFlow知识库诊断脚本
用于检查RAGFlow知识库的状态和可用性
"""

import asyncio
import httpx
import json
from typing import Dict, Any, List, Optional
from app.core.config import settings


class RAGFlowKBDiagnostic:
    """RAGFlow知识库诊断工具"""
    
    def __init__(self):
        """初始化诊断工具"""
        self.base_url = settings.RAGFLOW_BASE_URL
        self.api_key = settings.RAGFLOW_API_KEY
        self.test_kb_id = "474ca5ee5d3811f091b1c22a01c1c593"  # 测试知识库ID
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        print(f"🔧 RAGFlow诊断工具初始化")
        print(f"📡 Base URL: {self.base_url}")
        print(f"🔑 API Key: {self.api_key[:20]}...")
        print(f"📚 测试知识库ID: {self.test_kb_id}")
    
    async def check_ragflow_connection(self) -> bool:
        """检查RAGFlow服务连接"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/api/v1/datasets",
                    headers=self.headers
                )
                
                if response.status_code == 200:
                    print("✅ RAGFlow服务连接正常")
                    return True
                else:
                    print(f"❌ RAGFlow服务连接失败: {response.status_code}")
                    print(f"响应内容: {response.text}")
                    return False
                    
        except Exception as e:
            print(f"❌ RAGFlow服务连接异常: {str(e)}")
            return False
    
    async def check_dataset_info(self) -> Optional[Dict[str, Any]]:
        """检查知识库基本信息"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/api/v1/datasets",
                    headers=self.headers,
                    params={"id": self.test_kb_id}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("code") == 0 and result.get("data"):
                        dataset = result["data"][0]
                        print("✅ 知识库信息获取成功:")
                        print(f"   📛 名称: {dataset.get('name')}")
                        print(f"   📄 文档数量: {dataset.get('document_count', 0)}")
                        print(f"   🧩 块数量: {dataset.get('chunk_count', 0)}")
                        print(f"   📊 状态: {dataset.get('status')}")
                        print(f"   🔧 解析方法: {dataset.get('chunk_method')}")
                        print(f"   🧠 嵌入模型: {dataset.get('embedding_model')}")
                        return dataset
                    else:
                        print(f"❌ 知识库不存在或无权访问")
                        print(f"响应: {result}")
                        return None
                else:
                    print(f"❌ 获取知识库信息失败: {response.status_code}")
                    print(f"响应内容: {response.text}")
                    return None
                    
        except Exception as e:
            print(f"❌ 获取知识库信息异常: {str(e)}")
            return None
    
    async def check_documents(self) -> List[Dict[str, Any]]:
        """检查知识库中的文档"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/api/v1/datasets/{self.test_kb_id}/documents",
                    headers=self.headers
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("code") == 0:
                        docs = result.get("data", {}).get("docs", [])
                        print(f"✅ 文档列表获取成功，共{len(docs)}个文档:")
                        
                        for i, doc in enumerate(docs, 1):
                            print(f"   📄 文档{i}:")
                            print(f"      🆔 ID: {doc.get('id')}")
                            print(f"      📛 名称: {doc.get('name')}")
                            print(f"      📏 大小: {doc.get('size')} bytes")
                            print(f"      🧩 块数量: {doc.get('chunk_count', 0)}")
                            print(f"      🔧 解析状态: {doc.get('run')}")
                            print(f"      📊 进度: {doc.get('progress', 0)}%")
                            print(f"      ⚡ 状态: {doc.get('status')}")
                        
                        return docs
                    else:
                        print(f"❌ 获取文档列表失败: {result.get('message')}")
                        return []
                else:
                    print(f"❌ 获取文档列表失败: {response.status_code}")
                    print(f"响应内容: {response.text}")
                    return []
                    
        except Exception as e:
            print(f"❌ 获取文档列表异常: {str(e)}")
            return []
    
    async def check_chunks(self, document_id: str, document_name: str) -> List[Dict[str, Any]]:
        """检查指定文档的chunks"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/api/v1/datasets/{self.test_kb_id}/documents/{document_id}/chunks",
                    headers=self.headers,
                    params={"page_size": 10}  # 只获取前10个chunk作为示例
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result.get("code") == 0:
                        chunks = result.get("data", {}).get("chunks", [])
                        total = result.get("data", {}).get("total", 0)
                        print(f"✅ 文档 '{document_name}' 的chunks获取成功:")
                        print(f"   🧩 总chunk数量: {total}")
                        print(f"   📄 展示前{len(chunks)}个chunks:")
                        
                        for i, chunk in enumerate(chunks[:3], 1):  # 只显示前3个
                            content_preview = chunk.get("content", "")[:100]
                            print(f"      🧩 Chunk {i}:")
                            print(f"         🆔 ID: {chunk.get('id')}")
                            print(f"         📝 内容预览: {content_preview}...")
                            print(f"         ✅ 可用性: {chunk.get('available', 'Unknown')}")
                        
                        return chunks
                    else:
                        print(f"❌ 获取chunks失败: {result.get('message')}")
                        return []
                else:
                    print(f"❌ 获取chunks失败: {response.status_code}")
                    print(f"响应内容: {response.text}")
                    return []
                    
        except Exception as e:
            print(f"❌ 获取chunks异常: {str(e)}")
            return []
    
    async def test_retrieval(self, question: str = "什么是历史遗迹？") -> Optional[Dict[str, Any]]:
        """测试检索功能"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                request_data = {
                    "question": question,
                    "dataset_ids": [self.test_kb_id],
                    "page": 1,
                    "page_size": 5,
                    "similarity_threshold": 0.1,
                    "vector_similarity_weight": 0.3,
                    "top_k": 10,
                    "keyword": True,
                    "highlight": True
                }
                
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
                        
                        print(f"✅ 检索测试成功:")
                        print(f"   🔍 查询: {question}")
                        print(f"   📊 总结果数: {total}")
                        print(f"   🧩 返回chunks: {len(chunks)}")
                        
                        for i, chunk in enumerate(chunks[:2], 1):  # 只显示前2个结果
                            print(f"      🧩 结果 {i}:")
                            print(f"         📄 文档: {chunk.get('document_keyword', 'Unknown')}")
                            print(f"         🎯 相似度: {chunk.get('similarity', 0):.3f}")
                            print(f"         📝 内容: {chunk.get('content', '')[:150]}...")
                            if chunk.get('highlight'):
                                print(f"         🔆 高亮: {chunk.get('highlight', '')[:100]}...")
                        
                        return data
                    else:
                        print(f"❌ 检索测试失败: {result.get('message')}")
                        return None
                else:
                    print(f"❌ 检索测试失败: {response.status_code}")
                    print(f"响应内容: {response.text}")
                    return None
                    
        except Exception as e:
            print(f"❌ 检索测试异常: {str(e)}")
            return None
    
    async def run_full_diagnostic(self):
        """运行完整诊断"""
        print("🚀 开始RAGFlow知识库完整诊断...")
        print("=" * 60)
        
        # 1. 检查连接
        print("\n1️⃣ 检查RAGFlow服务连接...")
        connection_ok = await self.check_ragflow_connection()
        if not connection_ok:
            print("❌ 连接失败，终止诊断")
            return
        
        # 2. 检查知识库信息
        print("\n2️⃣ 检查知识库基本信息...")
        dataset_info = await self.check_dataset_info()
        if not dataset_info:
            print("❌ 知识库不可用，终止诊断")
            return
        
        # 3. 检查文档
        print("\n3️⃣ 检查知识库文档...")
        documents = await self.check_documents()
        if not documents:
            print("⚠️ 知识库中没有文档")
        
        # 4. 检查chunks
        print("\n4️⃣ 检查文档chunks...")
        for doc in documents[:2]:  # 只检查前2个文档
            await self.check_chunks(doc.get("id"), doc.get("name"))
        
        # 5. 测试检索
        print("\n5️⃣ 测试检索功能...")
        retrieval_result = await self.test_retrieval()
        
        # 6. 总结
        print("\n" + "=" * 60)
        print("📋 诊断总结:")
        print(f"   🔗 RAGFlow连接: {'✅ 正常' if connection_ok else '❌ 失败'}")
        print(f"   📚 知识库状态: {'✅ 正常' if dataset_info else '❌ 异常'}")
        print(f"   📄 文档数量: {len(documents)}")
        print(f"   🔍 检索功能: {'✅ 正常' if retrieval_result else '❌ 异常'}")
        
        if retrieval_result and len(documents) > 0:
            print("🎉 知识库诊断完成，状态良好！")
        else:
            print("⚠️ 知识库存在问题，需要进一步检查")


async def main():
    """主函数"""
    diagnostic = RAGFlowKBDiagnostic()
    await diagnostic.run_full_diagnostic()


if __name__ == "__main__":
    asyncio.run(main()) 