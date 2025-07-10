/**
 * 基于大模型的历史遗迹信息交互平台 - 聊天服务
 * 处理AI智能问答、会话管理等聊天相关API
 */

import { api, streamRequest } from './api';
import { 
  type ChatSession, 
  type ChatMessage, 
  type ChatCompletionRequest, 
  type ChatCompletionResponse,
  type ChatSessionListResponse,
  type PaginationParams 
} from '../types';

export const chatService = {
  /**
   * 创建新的聊天会话
   * @param title 会话标题
   * @returns 新创建的会话信息
   */
  async createSession(title?: string): Promise<ChatSession> {
    return api.post<ChatSession>('/v1/chat/sessions', { title });
  },

  /**
   * 获取用户的聊天会话列表
   * @param params 分页参数
   * @returns 会话列表
   */
  async getSessions(params?: PaginationParams): Promise<ChatSessionListResponse> {
    return api.get<ChatSessionListResponse>('/v1/chat/sessions', params);
  },

  /**
   * 获取指定会话的详细信息
   * @param sessionId 会话ID
   * @returns 会话详细信息
   */
  async getSession(sessionId: number): Promise<ChatSession> {
    return api.get<ChatSession>(`/v1/chat/sessions/${sessionId}`);
  },

  /**
   * 更新会话标题
   * @param sessionId 会话ID
   * @param title 新标题
   * @returns 更新后的会话信息
   */
  async updateSessionTitle(sessionId: number, title: string): Promise<ChatSession> {
    return api.put<ChatSession>(`/v1/chat/sessions/${sessionId}`, { title });
  },

  /**
   * 删除聊天会话
   * @param sessionId 会话ID
   * @returns 删除结果
   */
  async deleteSession(sessionId: number): Promise<{ message: string }> {
    return api.delete<{ message: string }>(`/v1/chat/sessions/${sessionId}`);
  },

  /**
   * 获取会话的消息历史
   * @param sessionId 会话ID
   * @param params 分页参数
   * @returns 消息列表
   */
  async getMessages(sessionId: number, params?: PaginationParams): Promise<ChatMessage[]> {
    return api.get<ChatMessage[]>(`/v1/chat/sessions/${sessionId}/messages`, params);
  },

  /**
   * 发送聊天消息（非流式）
   * @param request 聊天请求
   * @returns 聊天响应
   */
  async sendMessage(request: ChatCompletionRequest): Promise<ChatCompletionResponse> {
    return api.post<ChatCompletionResponse>('/v1/chat/completions', {
      ...request,
      stream: false,
    });
  },

  /**
   * 发送聊天消息（流式响应）
   * @param request 聊天请求
   * @param onMessage 消息回调函数
   * @param onError 错误回调函数
   * @param onComplete 完成回调函数
   * @returns Promise void
   */
  async sendMessageStream(
    request: ChatCompletionRequest,
    onMessage: (chunk: ChatCompletionResponse) => void,
    onError?: (error: Error) => void,
    onComplete?: () => void
  ): Promise<void> {
    return streamRequest(
      '/v1/chat/completions',
      {
        ...request,
        stream: true,
      },
      onMessage,
      onError,
      onComplete
    );
  },

  /**
   * 搜索消息内容
   * @param query 搜索关键词
   * @param sessionId 可选的会话ID，用于限制搜索范围
   * @returns 匹配的消息列表
   */
  async searchMessages(query: string, sessionId?: number): Promise<ChatMessage[]> {
    const params = { query, session_id: sessionId };
    return api.get<ChatMessage[]>('/v1/chat/search', params);
  },

  /**
   * 获取消息的详细信息（包括参考资料）
   * @param messageId 消息ID
   * @returns 消息详细信息
   */
  async getMessageDetail(messageId: number): Promise<ChatMessage> {
    return api.get<ChatMessage>(`/v1/chat/messages/${messageId}`);
  },

  /**
   * 删除指定消息
   * @param messageId 消息ID
   * @returns 删除结果
   */
  async deleteMessage(messageId: number): Promise<{ message: string }> {
    return api.delete<{ message: string }>(`/v1/chat/messages/${messageId}`);
  },

  /**
   * 为消息点赞或取消点赞
   * @param messageId 消息ID
   * @param like 是否点赞
   * @returns 操作结果
   */
  async likeMessage(messageId: number, like: boolean): Promise<{ message: string }> {
    return api.put<{ message: string }>(`/v1/chat/messages/${messageId}/like`, { like });
  },

  /**
   * 导出聊天会话为文本文件
   * @param sessionId 会话ID
   * @returns 文本内容
   */
  async exportSession(sessionId: number): Promise<string> {
    const response = await api.get<{ content: string }>(`/v1/chat/sessions/${sessionId}/export`);
    return response.content;
  },

  /**
   * 清除所有聊天历史
   * @returns 操作结果
   */
  async clearAllSessions(): Promise<{ message: string }> {
    return api.delete<{ message: string }>('/v1/chat/sessions');
  },
}; 