"""
基于大模型的历史遗迹信息交互平台 - 聊天管理API路由
提供聊天会话管理和智能问答功能
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.user import User
from app.schemas.chat import (
    ChatSessionCreate,
    ChatSessionResponse,
    ChatSessionListResponse,
    ChatCompletionRequest,
    ChatMessageResponse
)
from app.services.chat_service import chat_service
from app.utils.auth import get_current_active_user
from loguru import logger
import json

router = APIRouter()


@router.post("/sessions", response_model=ChatSessionResponse, summary="创建聊天会话")
async def create_chat_session(
    session_create: ChatSessionCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """创建新的聊天会话"""
    try:
        session = chat_service.create_session(db, current_user, session_create)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="创建会话失败"
            )
        return session
    except Exception as e:
        logger.error(f"创建聊天会话异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建失败，请稍后重试"
        )


@router.get("/sessions", response_model=ChatSessionListResponse, summary="获取聊天会话列表")
async def get_chat_sessions(
    page: int = 1,
    size: int = 20,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """获取当前用户的聊天会话列表"""
    try:
        return chat_service.get_user_sessions(db, current_user.id, page, size)
    except Exception as e:
        logger.error(f"获取聊天会话列表异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取失败，请稍后重试"
        )


@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageResponse], summary="获取会话消息")
async def get_session_messages(
    session_id: int,
    page: int = 1,
    size: int = 50,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """获取指定会话的消息历史"""
    try:
        # 验证会话所有权
        session = chat_service.get_session_by_id(db, session_id, current_user.id)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="会话不存在"
            )
        
        messages = chat_service.get_session_messages(db, session_id, page, size)
        return messages
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取会话消息异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取失败，请稍后重试"
        )


@router.post("/completions", summary="智能问答")
async def chat_completion(
    request: ChatCompletionRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    智能问答接口，支持流式响应
    基于RAGFlow的历史遗迹知识库回答用户问题
    """
    try:
        async def generate_response():
            async for chunk in chat_service.chat_completion(db, current_user, request):
                yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
        
        return StreamingResponse(
            generate_response(),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Content-Type": "text/event-stream"
            }
        )
    except Exception as e:
        logger.error(f"智能问答异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="问答失败，请稍后重试"
        )


@router.delete("/sessions/{session_id}", summary="删除聊天会话")
async def delete_chat_session(
    session_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """删除指定的聊天会话"""
    try:
        success = chat_service.delete_session(db, session_id, current_user.id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="会话不存在或删除失败"
            )
        return {"message": "会话删除成功"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除聊天会话异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除失败，请稍后重试"
        ) 