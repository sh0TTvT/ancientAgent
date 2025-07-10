"""
基于大模型的历史遗迹信息交互平台 - Ollama集成服务
用于与本地Ollama服务进行对话交互
"""

import httpx
import json
import logging
import asyncio
from typing import List, Dict, Any, Optional, AsyncGenerator, Union
from fastapi import HTTPException

from app.core.config import settings


logger = logging.getLogger(__name__)


class OllamaService:
    """Ollama集成服务 - 用于本地大模型对话"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        """
        初始化Ollama服务
        
        Args:
            base_url: Ollama服务地址，默认为本地11434端口
        """
        self.base_url = base_url
        self.model_name = "deepseek-r1:7b"  # 默认使用deepseek-r1:7b模型
        self.default_system_prompt = """你是一个专业的历史遗迹智能助手。请根据提供的参考资料准确回答用户关于历史遗迹的问题。

要求：
1. 基于参考资料回答，确保信息准确
2. 如果参考资料不包含相关信息，请明确说明
3. 回答要详细且有条理
4. 使用中文回答
5. 保持专业和友好的语调"""
        
        logger.info(f"Ollama服务初始化完成 - Base URL: {self.base_url}, Model: {self.model_name}")
    
    async def check_connection(self) -> bool:
        """
        检查Ollama服务连接
        
        Returns:
            连接是否成功
        """
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                
                if response.status_code == 200:
                    logger.info("Ollama服务连接正常")
                    return True
                else:
                    logger.error(f"Ollama服务连接失败: HTTP {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"Ollama服务连接异常: {str(e)}")
            return False
    
    async def check_model_availability(self, model_name: str = None) -> bool:
        """
        检查指定模型是否可用
        
        Args:
            model_name: 模型名称，默认使用配置的模型
            
        Returns:
            模型是否可用
        """
        try:
            if model_name is None:
                model_name = self.model_name
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                
                if response.status_code == 200:
                    result = response.json()
                    models = result.get("models", [])
                    model_names = [model.get("name", "") for model in models]
                    
                    if model_name in model_names:
                        logger.info(f"模型 '{model_name}' 可用")
                        return True
                    else:
                        logger.warning(f"模型 '{model_name}' 不可用，可用模型: {model_names}")
                        return False
                else:
                    logger.error(f"获取模型列表失败: HTTP {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"检查模型可用性异常: {str(e)}")
            return False
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = None,
        stream: bool = False,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Union[Dict[str, Any], AsyncGenerator[Dict[str, Any], None]]:
        """
        执行聊天对话完成
        
        Args:
            messages: 对话消息列表，格式为[{"role": "user/system/assistant", "content": "..."}]
            model: 使用的模型名称，默认使用配置的模型
            stream: 是否使用流式响应
            temperature: 温度参数，控制生成的随机性
            max_tokens: 最大生成token数（Ollama暂不支持此参数）
            
        Returns:
            如果stream=False，返回完整响应字典
            如果stream=True，返回异步生成器
            
        Raises:
            HTTPException: 对话失败时抛出异常
        """
        try:
            if model is None:
                model = self.model_name
            
            # 构建请求数据
            request_data = {
                "model": model,
                "messages": messages,
                "stream": stream,
                "options": {
                    "temperature": temperature
                }
            }
            
            if max_tokens is not None:
                request_data["options"]["num_predict"] = max_tokens
            
            logger.info(f"开始Ollama对话 - 模型: {model}, 流式: {stream}")
            logger.debug(f"对话消息: {[msg['role'] for msg in messages]}")
            
            if stream:
                return self._stream_chat(request_data)
            else:
                return await self._complete_chat(request_data)
                
        except Exception as e:
            logger.error(f"Ollama对话异常: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"对话服务异常: {str(e)}"
            )
    
    async def _complete_chat(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """执行非流式对话"""
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json=request_data
                )
                
                if response.status_code == 200:
                    result = response.json()
                    message = result.get("message", {})
                    content = message.get("content", "")
                    
                    logger.info(f"Ollama对话完成 - 响应长度: {len(content)} 字符")
                    
                    # 返回OpenAI兼容格式
                    return {
                        "id": f"ollama-{hash(content) % 10000:04d}",
                        "object": "chat.completion",
                        "model": request_data["model"],
                        "choices": [{
                            "index": 0,
                            "message": {
                                "role": "assistant",
                                "content": content
                            },
                            "finish_reason": "stop"
                        }],
                        "usage": {
                            "prompt_tokens": -1,  # Ollama不提供token计数
                            "completion_tokens": -1,
                            "total_tokens": -1
                        }
                    }
                else:
                    logger.error(f"Ollama对话请求失败: HTTP {response.status_code}")
                    logger.error(f"响应内容: {response.text}")
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"对话请求失败: HTTP {response.status_code}"
                    )
                    
        except httpx.TimeoutException:
            logger.error("Ollama对话请求超时")
            raise HTTPException(
                status_code=504,
                detail="对话服务请求超时"
            )
        except httpx.RequestError as e:
            logger.error(f"Ollama对话请求错误: {str(e)}")
            raise HTTPException(
                status_code=503,
                detail=f"对话服务连接失败: {str(e)}"
            )
    
    async def _stream_chat(self, request_data: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        """执行流式对话"""
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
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
                                        # 未完成的chunk
                                        content = chunk.get("message", {}).get("content", "")
                                        if content:
                                            yield {
                                                "id": f"ollama-stream-{hash(line) % 10000:04d}",
                                                "object": "chat.completion.chunk",
                                                "model": request_data["model"],
                                                "choices": [{
                                                    "index": 0,
                                                    "delta": {
                                                        "content": content,
                                                        "role": "assistant"
                                                    },
                                                    "finish_reason": None
                                                }]
                                            }
                                    else:
                                        # 完成标志
                                        yield {
                                            "id": f"ollama-stream-final",
                                            "object": "chat.completion.chunk",
                                            "model": request_data["model"],
                                            "choices": [{
                                                "index": 0,
                                                "delta": {},
                                                "finish_reason": "stop"
                                            }]
                                        }
                                        break
                                        
                                except json.JSONDecodeError:
                                    continue
                                    
                        logger.info("Ollama流式对话完成")
                    else:
                        logger.error(f"Ollama流式对话失败: HTTP {response.status_code}")
                        raise HTTPException(
                            status_code=response.status_code,
                            detail=f"流式对话请求失败: HTTP {response.status_code}"
                        )
                        
        except httpx.TimeoutException:
            logger.error("Ollama流式对话超时")
            raise HTTPException(
                status_code=504,
                detail="流式对话服务超时"
            )
        except httpx.RequestError as e:
            logger.error(f"Ollama流式对话请求错误: {str(e)}")
            raise HTTPException(
                status_code=503,
                detail=f"流式对话服务连接失败: {str(e)}"
            )
    
    def build_conversation_messages(
        self,
        user_question: str,
        context: str = "",
        conversation_history: List[Dict[str, str]] = None,
        system_prompt: str = None
    ) -> List[Dict[str, str]]:
        """
        构建对话消息列表
        
        Args:
            user_question: 用户问题
            context: 检索到的上下文信息
            conversation_history: 对话历史，格式为[{"role": "user/assistant", "content": "..."}]
            system_prompt: 系统提示，默认使用历史遗迹助手提示
            
        Returns:
            构建好的消息列表
        """
        messages = []
        
        # 添加系统提示
        if system_prompt is None:
            system_prompt = self.default_system_prompt
        
        messages.append({
            "role": "system",
            "content": system_prompt
        })
        
        # 添加对话历史（如果有）
        if conversation_history:
            # 限制历史长度，避免上下文过长
            max_history = 10  # 最多保留10轮对话
            recent_history = conversation_history[-max_history:] if len(conversation_history) > max_history else conversation_history
            messages.extend(recent_history)
        
        # 构建当前用户问题
        if context:
            # 如果有检索上下文，将其包含在用户问题中
            user_content = f"{context}\n\n用户问题：{user_question}"
        else:
            user_content = user_question
        
        messages.append({
            "role": "user",
            "content": user_content
        })
        
        logger.info(f"构建对话消息完成 - 总消息数: {len(messages)}")
        logger.debug(f"消息角色序列: {[msg['role'] for msg in messages]}")
        
        return messages
    
    async def test_chat(self, test_message: str = "你好，请简单介绍一下自己。") -> bool:
        """
        测试对话功能是否正常
        
        Args:
            test_message: 测试消息
            
        Returns:
            测试是否成功
        """
        try:
            messages = [{"role": "user", "content": test_message}]
            response = await self.chat_completion(messages, stream=False)
            
            content = response.get("choices", [{}])[0].get("message", {}).get("content", "")
            success = len(content) > 0
            
            logger.info(f"对话功能测试结果: {'成功' if success else '失败'}")
            if success:
                logger.debug(f"测试响应: {content[:100]}...")
            
            return success
            
        except Exception as e:
            logger.error(f"对话功能测试失败: {str(e)}")
            return False


# 创建全局Ollama服务实例
ollama_service = OllamaService() 