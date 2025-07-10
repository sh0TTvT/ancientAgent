/**
 * 基于大模型的历史遗迹信息交互平台 - 聊天状态管理
 * 管理聊天会话、消息等状态
 */

import { createSlice, createAsyncThunk, type PayloadAction } from '@reduxjs/toolkit';
import { chatService } from '../../services/chatService';
import { type ChatSession, type ChatMessage } from '../../types';

// 聊天状态接口
interface ChatState {
  sessions: ChatSession[];
  currentSession: ChatSession | null;
  messages: ChatMessage[];
  loading: boolean;
  error: string | null;
  streaming: boolean;
}

// 初始状态
const initialState: ChatState = {
  sessions: [],
  currentSession: null,
  messages: [],
  loading: false,
  error: null,
  streaming: false,
};

// 异步动作：获取会话列表
export const getSessionsAsync = createAsyncThunk(
  'chat/getSessions',
  async (_, { rejectWithValue }) => {
    try {
      const response = await chatService.getSessions();
      return response.sessions;
    } catch (error: any) {
      return rejectWithValue(error.detail || 'Failed to get sessions');
    }
  }
);

// 异步动作：创建新会话
export const createSessionAsync = createAsyncThunk(
  'chat/createSession',
  async (title: string = '新对话', { rejectWithValue }) => {
    try {
      const session = await chatService.createSession(title);
      return session;
    } catch (error: any) {
      return rejectWithValue(error.detail || 'Failed to create session');
    }
  }
);

// 异步动作：获取消息历史
export const getMessagesAsync = createAsyncThunk(
  'chat/getMessages',
  async (sessionId: number, { rejectWithValue }) => {
    try {
      const messages = await chatService.getMessages(sessionId);
      return messages;
    } catch (error: any) {
      return rejectWithValue(error.detail || 'Failed to get messages');
    }
  }
);

// 创建聊天slice
const chatSlice = createSlice({
  name: 'chat',
  initialState,
  reducers: {
    // 设置当前会话
    setCurrentSession: (state, action: PayloadAction<ChatSession | null>) => {
      state.currentSession = action.payload;
    },
    // 添加消息到当前会话
    addMessage: (state, action: PayloadAction<ChatMessage>) => {
      state.messages.push(action.payload);
    },
    // 更新流式消息
    updateStreamingMessage: (state, action: PayloadAction<{ content: string; messageId?: number }>) => {
      const { content, messageId } = action.payload;
      const lastMessage = state.messages[state.messages.length - 1];
      
      if (lastMessage && lastMessage.role === 'assistant') {
        lastMessage.content = content;
        if (messageId) {
          lastMessage.id = messageId;
        }
      } else {
        // 创建新的助手消息
        state.messages.push({
          id: messageId || 0,
          session_id: state.currentSession?.id || 0,
          role: 'assistant',
          content,
          created_at: new Date().toISOString(),
        });
      }
    },
    // 设置流式状态
    setStreaming: (state, action: PayloadAction<boolean>) => {
      state.streaming = action.payload;
    },
    // 清除消息
    clearMessages: (state) => {
      state.messages = [];
    },
    // 清除错误
    clearError: (state) => {
      state.error = null;
    },
    // 删除会话
    removeSession: (state, action: PayloadAction<number>) => {
      state.sessions = state.sessions.filter(session => session.id !== action.payload);
      if (state.currentSession?.id === action.payload) {
        state.currentSession = null;
        state.messages = [];
      }
    },
  },
  extraReducers: (builder) => {
    // 获取会话列表
    builder
      .addCase(getSessionsAsync.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(getSessionsAsync.fulfilled, (state, action: PayloadAction<ChatSession[]>) => {
        state.loading = false;
        state.sessions = action.payload;
        state.error = null;
      })
      .addCase(getSessionsAsync.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });

    // 创建会话
    builder
      .addCase(createSessionAsync.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createSessionAsync.fulfilled, (state, action: PayloadAction<ChatSession>) => {
        state.loading = false;
        state.sessions.unshift(action.payload);
        state.currentSession = action.payload;
        state.messages = [];
        state.error = null;
      })
      .addCase(createSessionAsync.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });

    // 获取消息历史
    builder
      .addCase(getMessagesAsync.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(getMessagesAsync.fulfilled, (state, action: PayloadAction<ChatMessage[]>) => {
        state.loading = false;
        state.messages = action.payload;
        state.error = null;
      })
      .addCase(getMessagesAsync.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });
  },
});

// 导出action creators
export const {
  setCurrentSession,
  addMessage,
  updateStreamingMessage,
  setStreaming,
  clearMessages,
  clearError,
  removeSession,
} = chatSlice.actions;

// 选择器
export const selectChat = (state: { chat: ChatState }) => state.chat;
export const selectSessions = (state: { chat: ChatState }) => state.chat.sessions;
export const selectCurrentSession = (state: { chat: ChatState }) => state.chat.currentSession;
export const selectMessages = (state: { chat: ChatState }) => state.chat.messages;
export const selectChatLoading = (state: { chat: ChatState }) => state.chat.loading;
export const selectChatError = (state: { chat: ChatState }) => state.chat.error;
export const selectStreaming = (state: { chat: ChatState }) => state.chat.streaming;

export default chatSlice.reducer; 