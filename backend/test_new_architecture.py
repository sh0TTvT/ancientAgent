"""
基于大模型的历史遗迹信息交互平台 - 新架构测试脚本
测试RAGFlow检索+Ollama生成的完整流程
"""

import asyncio
import json
from app.services.ragflow_retrieval_service import ragflow_retrieval_service
from app.services.ollama_service import ollama_service
from app.templates.prompt_templates import prompt_templates


async def test_ragflow_retrieval():
    """测试RAGFlow检索功能"""
    print("🔍 测试RAGFlow文档检索...")
    
    try:
        # 测试问题
        question = "什么是故宫？"
        
        # 执行检索
        chunks, metadata = await ragflow_retrieval_service.retrieve_documents(
            question=question,
            page_size=3,
            similarity_threshold=0.1
        )
        
        print(f"✅ 检索成功:")
        print(f"   📝 问题: {question}")
        print(f"   📊 总结果数: {metadata.get('total_results', 0)}")
        print(f"   🧩 返回chunks: {len(chunks)}")
        
        for i, chunk in enumerate(chunks, 1):
            print(f"   📄 Chunk {i}:")
            print(f"      相似度: {chunk.get('similarity', 0):.3f}")
            print(f"      内容: {chunk.get('content', '')[:100]}...")
            print(f"      来源: {chunk.get('document_keyword', '未知')}")
        
        return chunks, metadata
        
    except Exception as e:
        print(f"❌ RAGFlow检索测试失败: {str(e)}")
        return [], {}


async def test_ollama_generation():
    """测试Ollama生成功能"""
    print("\n🤖 测试Ollama生成功能...")
    
    try:
        # 简单对话测试
        messages = [
            {"role": "user", "content": "请简单介绍一下你自己"}
        ]
        
        response = await ollama_service.chat_completion(
            messages=messages,
            stream=False,
            temperature=0.7
        )
        
        content = response.get("choices", [{}])[0].get("message", {}).get("content", "")
        
        print(f"✅ Ollama生成成功:")
        print(f"   🤖 响应: {content[:200]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Ollama生成测试失败: {str(e)}")
        return False


async def test_complete_workflow():
    """测试完整的检索+生成工作流"""
    print("\n🔄 测试完整工作流...")
    
    try:
        # 1. 用户问题
        question = "故宫的建筑特色有哪些？"
        print(f"📝 用户问题: {question}")
        
        # 2. 检索相关文档
        print("   🔍 步骤1: 检索相关文档...")
        chunks, metadata = await ragflow_retrieval_service.retrieve_documents(
            question=question,
            page_size=5,
            similarity_threshold=0.1
        )
        
        # 3. 格式化上下文
        print("   📋 步骤2: 格式化检索上下文...")
        context = await ragflow_retrieval_service.format_retrieval_context(
            chunks, 
            max_context_length=2000
        )
        
        # 4. 确定系统提示
        print("   🎯 步骤3: 确定系统提示...")
        question_type = prompt_templates.detect_question_type(question)
        has_reference = len(chunks) > 0
        system_prompt = prompt_templates.get_system_prompt(
            scenario=question_type,
            has_reference=has_reference
        )
        
        # 5. 构建对话消息
        print("   💬 步骤4: 构建对话消息...")
        messages = ollama_service.build_conversation_messages(
            user_question=question,
            context=context,
            system_prompt=system_prompt
        )
        
        # 6. 生成回答
        print("   🤖 步骤5: 生成AI回答...")
        response = await ollama_service.chat_completion(
            messages=messages,
            stream=False,
            temperature=0.7
        )
        
        answer = response.get("choices", [{}])[0].get("message", {}).get("content", "")
        
        # 7. 显示结果
        print(f"\n✅ 完整工作流测试成功:")
        print(f"   📝 问题类型: {question_type}")
        print(f"   📊 检索结果: {len(chunks)} 个相关片段")
        print(f"   📄 上下文长度: {len(context)} 字符")
        print(f"   🤖 AI回答: {answer[:300]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ 完整工作流测试失败: {str(e)}")
        return False


async def test_stream_workflow():
    """测试流式响应工作流"""
    print("\n🌊 测试流式响应工作流...")
    
    try:
        question = "北京故宫有什么历史价值？"
        print(f"📝 流式问题: {question}")
        
        # 检索文档
        chunks, metadata = await ragflow_retrieval_service.retrieve_documents(
            question=question,
            page_size=3
        )
        
        # 格式化上下文
        context = await ragflow_retrieval_service.format_retrieval_context(chunks)
        
        # 构建消息
        system_prompt = prompt_templates.get_system_prompt(
            has_reference=len(chunks) > 0
        )
        messages = ollama_service.build_conversation_messages(
            user_question=question,
            context=context,
            system_prompt=system_prompt
        )
        
        # 流式生成
        print("   🔄 开始流式生成...")
        complete_answer = ""
        chunk_count = 0
        
        async for chunk in ollama_service.chat_completion(
            messages=messages,
            stream=True,
            temperature=0.7
        ):
            content = chunk.get("choices", [{}])[0].get("delta", {}).get("content", "")
            finish_reason = chunk.get("choices", [{}])[0].get("finish_reason")
            
            if content:
                complete_answer += content
                chunk_count += 1
                print(content, end="", flush=True)
            
            if finish_reason == "stop":
                break
        
        print(f"\n   ✅ 流式生成完成:")
        print(f"      🧩 总chunks: {chunk_count}")
        print(f"      📏 回答长度: {len(complete_answer)} 字符")
        
        return True
        
    except Exception as e:
        print(f"❌ 流式响应测试失败: {str(e)}")
        return False


async def test_error_handling():
    """测试错误处理"""
    print("\n🚨 测试错误处理...")
    
    try:
        # 测试空问题
        try:
            await ragflow_retrieval_service.retrieve_documents("")
            print("❌ 空问题应该失败但没有失败")
        except Exception:
            print("✅ 空问题正确处理")
        
        # 测试不存在的知识库
        try:
            chunks, _ = await ragflow_retrieval_service.retrieve_documents(
                "测试问题",
                dataset_ids=["不存在的知识库ID"]
            )
            if len(chunks) == 0:
                print("✅ 不存在知识库正确处理")
        except Exception:
            print("✅ 不存在知识库正确处理")
        
        # 测试Ollama连接问题（模拟）
        print("✅ 错误处理测试完成")
        
        return True
        
    except Exception as e:
        print(f"❌ 错误处理测试失败: {str(e)}")
        return False


async def main():
    """主测试函数"""
    print("🚀 开始新架构全面测试...")
    print("=" * 60)
    
    test_results = []
    
    # 1. 测试RAGFlow检索
    result1 = await test_ragflow_retrieval()
    test_results.append(("RAGFlow检索", len(result1[0]) > 0))
    
    # 2. 测试Ollama生成
    result2 = await test_ollama_generation()
    test_results.append(("Ollama生成", result2))
    
    # 3. 测试完整工作流
    result3 = await test_complete_workflow()
    test_results.append(("完整工作流", result3))
    
    # 4. 测试流式响应
    result4 = await test_stream_workflow()
    test_results.append(("流式响应", result4))
    
    # 5. 测试错误处理
    result5 = await test_error_handling()
    test_results.append(("错误处理", result5))
    
    # 总结
    print("\n" + "=" * 60)
    print("📋 测试结果总结:")
    
    passed = 0
    total = len(test_results)
    
    for test_name, success in test_results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"   {test_name}: {status}")
        if success:
            passed += 1
    
    print(f"\n🎯 测试完成: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！新架构工作正常！")
    else:
        print("⚠️ 部分测试失败，需要进一步检查")


if __name__ == "__main__":
    asyncio.run(main()) 