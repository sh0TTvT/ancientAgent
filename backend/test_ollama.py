"""
基于大模型的历史遗迹信息交互平台 - Ollama服务测试脚本
用于验证本地Ollama服务和模型的可用性
"""

import asyncio
import httpx
import json
from typing import Dict, Any, Optional, AsyncGenerator


class OllamaDiagnostic:
    """Ollama服务诊断工具"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        """初始化诊断工具"""
        self.base_url = base_url
        self.model_name = "deepseek-r1:7b"
        print(f"🔧 Ollama诊断工具初始化")
        print(f"📡 Ollama URL: {self.base_url}")
        print(f"🤖 测试模型: {self.model_name}")
    
    async def check_ollama_connection(self) -> bool:
        """检查Ollama服务连接"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                
                if response.status_code == 200:
                    print("✅ Ollama服务连接正常")
                    return True
                else:
                    print(f"❌ Ollama服务连接失败: {response.status_code}")
                    print(f"响应内容: {response.text}")
                    return False
                    
        except Exception as e:
            print(f"❌ Ollama服务连接异常: {str(e)}")
            return False
    
    async def list_models(self) -> list:
        """获取可用模型列表"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                
                if response.status_code == 200:
                    result = response.json()
                    models = result.get("models", [])
                    print(f"✅ 获取模型列表成功，共{len(models)}个模型:")
                    
                    for model in models:
                        print(f"   🤖 模型: {model.get('name')}")
                        print(f"      📏 大小: {model.get('size', 0) / (1024**3):.1f} GB")
                        print(f"      📅 修改时间: {model.get('modified_at')}")
                    
                    return models
                else:
                    print(f"❌ 获取模型列表失败: {response.status_code}")
                    return []
                    
        except Exception as e:
            print(f"❌ 获取模型列表异常: {str(e)}")
            return []
    
    async def check_model_availability(self, model_name: str) -> bool:
        """检查指定模型是否可用"""
        models = await self.list_models()
        model_names = [model.get("name", "") for model in models]
        
        if model_name in model_names:
            print(f"✅ 模型 '{model_name}' 可用")
            return True
        else:
            print(f"❌ 模型 '{model_name}' 不可用")
            print(f"可用模型: {model_names}")
            return False
    
    async def test_simple_chat(self, model_name: str) -> Optional[str]:
        """测试简单对话"""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                request_data = {
                    "model": model_name,
                    "messages": [
                        {"role": "user", "content": "你好，请简单介绍一下自己。"}
                    ],
                    "stream": False
                }
                
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=request_data
                )
                
                if response.status_code == 200:
                    result = response.json()
                    answer = result.get("message", {}).get("content", "")
                    print(f"✅ 简单对话测试成功:")
                    print(f"   🤖 模型响应: {answer[:200]}...")
                    return answer
                else:
                    print(f"❌ 简单对话测试失败: {response.status_code}")
                    print(f"响应内容: {response.text}")
                    return None
                    
        except Exception as e:
            print(f"❌ 简单对话测试异常: {str(e)}")
            return None
    
    async def test_stream_chat(self, model_name: str) -> bool:
        """测试流式对话"""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                request_data = {
                    "model": model_name,
                    "messages": [
                        {"role": "user", "content": "请用中文简要介绍北京故宫。"}
                    ],
                    "stream": True
                }
                
                print("✅ 开始流式对话测试:")
                print("   🔄 流式响应内容:")
                
                full_content = ""
                async with client.stream(
                    "POST",
                    f"{self.base_url}/api/chat",
                    json=request_data
                ) as response:
                    if response.status_code == 200:
                        async for line in response.aiter_lines():
                            if line:
                                try:
                                    chunk = json.loads(line)
                                    if not chunk.get("done"):
                                        content = chunk.get("message", {}).get("content", "")
                                        if content:
                                            full_content += content
                                            print(content, end="", flush=True)
                                    else:
                                        print("\n   ✅ 流式响应完成")
                                        break
                                except json.JSONDecodeError:
                                    continue
                        
                        print(f"\n   📝 完整响应长度: {len(full_content)} 字符")
                        return True
                    else:
                        print(f"❌ 流式对话测试失败: {response.status_code}")
                        return False
                        
        except Exception as e:
            print(f"❌ 流式对话测试异常: {str(e)}")
            return False
    
    async def test_chinese_processing(self, model_name: str) -> bool:
        """测试中文处理能力"""
        try:
            questions = [
                "什么是历史遗迹？",
                "请介绍一下中国的世界文化遗产。",
                "故宫的建筑特色有哪些？"
            ]
            
            print("✅ 开始中文处理能力测试:")
            success_count = 0
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                for i, question in enumerate(questions, 1):
                    print(f"\n   📝 测试问题 {i}: {question}")
                    
                    request_data = {
                        "model": model_name,
                        "messages": [
                            {"role": "user", "content": question}
                        ],
                        "stream": False
                    }
                    
                    response = await client.post(
                        f"{self.base_url}/api/chat",
                        json=request_data
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        answer = result.get("message", {}).get("content", "")
                        if answer and len(answer) > 10:  # 简单验证回答质量
                            print(f"   ✅ 回答正常: {answer[:100]}...")
                            success_count += 1
                        else:
                            print(f"   ❌ 回答异常: {answer}")
                    else:
                        print(f"   ❌ 请求失败: {response.status_code}")
            
            success_rate = success_count / len(questions)
            print(f"\n   📊 中文处理测试结果: {success_count}/{len(questions)} 成功")
            print(f"   🎯 成功率: {success_rate:.1%}")
            
            return success_rate >= 0.5  # 至少50%成功率
            
        except Exception as e:
            print(f"❌ 中文处理测试异常: {str(e)}")
            return False
    
    async def test_knowledge_qa(self, model_name: str) -> bool:
        """测试历史知识问答能力"""
        try:
            # 模拟带有上下文的历史遗迹问答
            context = """
            参考资料：
            故宫，又称紫禁城，位于北京市中心，是明清两代的皇家宫殿。始建于明成祖永乐四年（1406年），
            建成于永乐十八年（1420年）。故宫占地面积72万平方米，建筑面积约15万平方米，
            有大小宫殿七十多座，房屋九千余间。故宫建筑群体现了中国古代建筑艺术的精华，
            是世界上现存规模最大、保存最为完整的木质结构古建筑群。
            """
            
            question = "根据提供的资料，请介绍故宫的基本信息，包括建造时间、规模和特色。"
            full_prompt = f"{context}\n\n问题：{question}"
            
            print("✅ 开始历史知识问答测试:")
            print(f"   📚 测试场景: 基于上下文的历史遗迹问答")
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                request_data = {
                    "model": model_name,
                    "messages": [
                        {
                            "role": "system", 
                            "content": "你是一个专业的历史遗迹智能助手，请根据提供的参考资料准确回答用户的问题。"
                        },
                        {"role": "user", "content": full_prompt}
                    ],
                    "stream": False
                }
                
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=request_data
                )
                
                if response.status_code == 200:
                    result = response.json()
                    answer = result.get("message", {}).get("content", "")
                    
                    print(f"   🤖 模型回答: {answer[:300]}...")
                    
                    # 简单验证回答质量
                    keywords = ["故宫", "紫禁城", "明清", "建筑", "规模"]
                    found_keywords = sum(1 for keyword in keywords if keyword in answer)
                    
                    print(f"   🔍 关键词覆盖: {found_keywords}/{len(keywords)}")
                    
                    if found_keywords >= 3 and len(answer) > 50:
                        print("   ✅ 知识问答测试通过")
                        return True
                    else:
                        print("   ❌ 知识问答测试未通过")
                        return False
                else:
                    print(f"   ❌ 请求失败: {response.status_code}")
                    return False
                    
        except Exception as e:
            print(f"❌ 知识问答测试异常: {str(e)}")
            return False
    
    async def run_full_diagnostic(self):
        """运行完整诊断"""
        print("🚀 开始Ollama服务完整诊断...")
        print("=" * 60)
        
        # 1. 检查连接
        print("\n1️⃣ 检查Ollama服务连接...")
        connection_ok = await self.check_ollama_connection()
        if not connection_ok:
            print("❌ 连接失败，终止诊断")
            return
        
        # 2. 获取模型列表
        print("\n2️⃣ 获取可用模型列表...")
        models = await self.list_models()
        
        # 3. 检查目标模型
        print(f"\n3️⃣ 检查目标模型 '{self.model_name}'...")
        model_available = await self.check_model_availability(self.model_name)
        if not model_available:
            print("❌ 目标模型不可用，终止诊断")
            return
        
        # 4. 测试简单对话
        print(f"\n4️⃣ 测试简单对话...")
        simple_chat_ok = await self.test_simple_chat(self.model_name)
        
        # 5. 测试流式对话
        print(f"\n5️⃣ 测试流式对话...")
        stream_chat_ok = await self.test_stream_chat(self.model_name)
        
        # 6. 测试中文处理
        print(f"\n6️⃣ 测试中文处理能力...")
        chinese_ok = await self.test_chinese_processing(self.model_name)
        
        # 7. 测试知识问答
        print(f"\n7️⃣ 测试历史知识问答...")
        qa_ok = await self.test_knowledge_qa(self.model_name)
        
        # 8. 总结
        print("\n" + "=" * 60)
        print("📋 诊断总结:")
        print(f"   🔗 Ollama连接: {'✅ 正常' if connection_ok else '❌ 失败'}")
        print(f"   🤖 模型可用性: {'✅ 正常' if model_available else '❌ 异常'}")
        print(f"   💬 简单对话: {'✅ 正常' if simple_chat_ok else '❌ 异常'}")
        print(f"   🔄 流式对话: {'✅ 正常' if stream_chat_ok else '❌ 异常'}")
        print(f"   🇨🇳 中文处理: {'✅ 正常' if chinese_ok else '❌ 异常'}")
        print(f"   📚 知识问答: {'✅ 正常' if qa_ok else '❌ 异常'}")
        
        all_tests_passed = all([
            connection_ok, model_available, simple_chat_ok, 
            stream_chat_ok, chinese_ok, qa_ok
        ])
        
        if all_tests_passed:
            print("🎉 Ollama服务诊断完成，状态良好！")
        else:
            print("⚠️ Ollama服务存在问题，需要进一步检查")


async def main():
    """主函数"""
    # 可以通过参数自定义Ollama地址
    diagnostic = OllamaDiagnostic()
    await diagnostic.run_full_diagnostic()


if __name__ == "__main__":
    asyncio.run(main()) 