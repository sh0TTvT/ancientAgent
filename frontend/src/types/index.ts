/**
 * 基于大模型的历史遗迹信息交互平台 - TypeScript类型定义
 * 定义前端应用中使用的所有数据类型
 */

// 用户相关类型
export interface User {
  id: number;
  username: string;
  email?: string;
  role: 'admin' | 'user';
  created_at: string;
  updated_at: string;
}

export interface UserLogin {
  username: string;
  password: string;
}

export interface UserRegister {
  username: string;
  password: string;
  email?: string;
  role?: 'admin' | 'user';
}

export interface UserResetPassword {
  old_password: string;
  new_password: string;
}

// 认证相关类型
export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

// 历史遗迹相关类型
export interface HeritageSite {
  id: number;
  name: string;
  address?: string;
  dynasty?: string;
  description?: string;
  images?: string[];
  latitude?: number;
  longitude?: number;
  created_at: string;
  updated_at: string;
  created_by?: number;
}

export interface HeritageSiteCreate {
  name: string;
  address?: string;
  dynasty?: string;
  description?: string;
  images?: string[];
  latitude?: number;
  longitude?: number;
}

export interface HeritageSiteUpdate {
  name?: string;
  address?: string;
  dynasty?: string;
  description?: string;
  images?: string[];
  latitude?: number;
  longitude?: number;
}

export interface HeritageSiteSearchParams {
  query?: string;
  dynasty?: string;
  address?: string;
  page?: number;
  size?: number;
}

export interface HeritageSiteSearchResponse {
  total: number;
  results: HeritageSite[];
  page: number;
  size: number;
}

// 聊天相关类型
export interface ChatSession {
  id: number;
  user_id: number;
  ragflow_session_id?: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count: number;
}

export interface ChatMessage {
  id: number;
  session_id: number;
  role: 'user' | 'assistant';
  content: string;
  references?: ChatReference;
  created_at: string;
}

export interface ChatReference {
  total: number;
  chunks: Array<{
    id: number;
    content: string;
    highlight?: string;
    similarity: number;
    source: string;
    chunk_id: string;
  }>;
}

export interface ChatCompletionRequest {
  question: string;
  session_id?: number;
  stream?: boolean;
}

export interface ChatCompletionResponse {
  answer: string;
  session_id: number;
  message_id?: number;
  references?: ChatReference;
  complete: boolean;
  retrieval_info?: {
    total_chunks: number;
    total_results: number;
    similarity_threshold?: number;
    query?: string;
  };
  error?: string;
}

export interface ChatSessionListResponse {
  total: number;
  sessions: ChatSession[];
  page: number;
  size: number;
}

// 管理员仪表盘类型
export interface DashboardStats {
  total_sites: number;
  total_locations: number;
  dynasty_stats: Array<{
    dynasty: string;
    count: number;
  }>;
}

// API响应通用类型
export interface ApiResponse<T = any> {
  data?: T;
  message?: string;
  code?: number;
}

export interface ApiError {
  detail: string;
  status?: number;
}

// 分页参数类型
export interface PaginationParams {
  page: number;
  size: number;
}

// 表单状态类型
export interface FormState {
  loading: boolean;
  error?: string;
}

// 应用状态类型
export interface AppState {
  theme: 'light' | 'dark';
  collapsed: boolean;
  loading: boolean;
}

// 路由相关类型
export interface RouteConfig {
  path: string;
  component: React.ComponentType<any>;
  exact?: boolean;
  private?: boolean;
  admin?: boolean;
  title?: string;
} 