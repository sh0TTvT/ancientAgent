/**
 * 基于大模型的历史遗迹信息交互平台 - API基础配置
 * 提供统一的HTTP请求配置和拦截器
 */

import axios, { type AxiosInstance, type AxiosResponse, type AxiosError } from 'axios';
import { type ApiError } from '../types';
import { debugApiConfig, debugNetworkRequest, debugNetworkResponse } from '../utils/debug';

// API基础URL配置
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

// 开发环境下输出调试信息
if (import.meta.env.NODE_ENV === 'development') {
  console.log('🔧 API配置初始化');
  console.log('📡 API_BASE_URL:', API_BASE_URL);
  console.log('🌍 VITE_API_BASE_URL环境变量:', import.meta.env.VITE_API_BASE_URL);
  debugApiConfig();
}

// 创建axios实例
const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60秒超时，考虑到AI回答可能需要较长时间
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
apiClient.interceptors.request.use(
  (config) => {
    // 从localStorage获取token并添加到请求头
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    // 构建完整URL用于调试
    const fullUrl = (config.baseURL || '') + (config.url || '');
    
    // 记录请求日志
    console.log('🚀 API Request:', {
      method: config.method?.toUpperCase(),
      url: config.url,
      fullUrl: fullUrl,
      baseURL: config.baseURL,
      data: config.data,
    });
    
    // 开发环境下详细调试
    if (import.meta.env.NODE_ENV === 'development') {
      debugNetworkRequest(fullUrl, config.method?.toUpperCase() || 'GET', config.data);
    }
    
    return config;
  },
  (error) => {
    console.error('❌ Request Error:', error);
    return Promise.reject(error);
  }
);

// 响应拦截器
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    // 记录响应日志
    console.log('✅ API Response:', {
      status: response.status,
      url: response.config.url,
      data: response.data,
    });
    
    return response;
  },
  (error: AxiosError) => {
    // 统一错误处理
    console.error('❌ API Error:', {
      status: error.response?.status,
      url: error.config?.url,
      message: error.message,
      data: error.response?.data,
    });
    
    let errorMessage = '请求失败';
    
    // 网络连接错误检测
    if (!navigator.onLine) {
      errorMessage = '网络连接失败，请检查网络设置';
    } else if (error.code === 'ECONNABORTED' || error.message.includes('timeout')) {
      errorMessage = '请求超时，请稍后重试';
    } else if (error.code === 'ERR_NETWORK') {
      errorMessage = '网络错误，请检查服务器连接';
    } else if (error.response) {
      // 服务器响应的错误
      const status = error.response.status;
      const data = error.response.data as any;
      
      switch (status) {
        case 401:
      // 清除本地存储的认证信息
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      
      // 重定向到登录页
      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
          errorMessage = '认证失败，请重新登录';
          break;
        case 403:
          errorMessage = '权限不足，请联系管理员';
          break;
        case 404:
          errorMessage = '请求的资源不存在';
          break;
        case 422:
          errorMessage = data?.detail || '请求参数错误';
          break;
        case 429:
          errorMessage = '请求过于频繁，请稍后重试';
          break;
        case 500:
          errorMessage = '服务器内部错误，请稍后重试';
          break;
        case 502:
          errorMessage = '服务器网关错误，请稍后重试';
          break;
        case 503:
          errorMessage = '服务暂时不可用，请稍后重试';
          break;
        default:
          errorMessage = data?.detail || `服务器错误 (${status})`;
      }
    } else {
      // 请求未发送成功
      errorMessage = '无法连接到服务器，请检查网络连接';
    }
    
    // 构造标准化错误对象
    const apiError: ApiError = {
      detail: errorMessage,
      status: error.response?.status,
    };
    
    return Promise.reject(apiError);
  }
);

// 通用API请求方法
export const api = {
  // GET请求
  get: async <T = any>(url: string, params?: any): Promise<T> => {
    const response = await apiClient.get(url, { params });
    return response.data;
  },
  
  // POST请求
  post: async <T = any>(url: string, data?: any): Promise<T> => {
    const response = await apiClient.post(url, data);
    return response.data;
  },
  
  // PUT请求
  put: async <T = any>(url: string, data?: any): Promise<T> => {
    const response = await apiClient.put(url, data);
    return response.data;
  },
  
  // DELETE请求
  delete: async <T = any>(url: string): Promise<T> => {
    const response = await apiClient.delete(url);
    return response.data;
  },
  
  // PATCH请求
  patch: async <T = any>(url: string, data?: any): Promise<T> => {
    const response = await apiClient.patch(url, data);
    return response.data;
  },
};

// 流式请求方法（用于AI聊天）
export const streamRequest = async (
  url: string,
  data: any,
  onMessage: (chunk: any) => void,
  onError?: (error: Error) => void,
  onComplete?: () => void
): Promise<void> => {
  try {
    const token = localStorage.getItem('access_token');
    const response = await fetch(`${API_BASE_URL}${url}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : '',
      },
      body: JSON.stringify(data),
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    const reader = response.body?.getReader();
    if (!reader) {
      throw new Error('Failed to get response reader');
    }
    
    const decoder = new TextDecoder();
    
    while (true) {
      const { done, value } = await reader.read();
      
      if (done) {
        onComplete?.();
        break;
      }
      
      const chunk = decoder.decode(value);
      const lines = chunk.split('\n');
      
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6));
            onMessage(data);
          } catch (error) {
            console.warn('Failed to parse SSE data:', line);
          }
        }
      }
    }
  } catch (error) {
    console.error('Stream request error:', error);
    onError?.(error as Error);
  }
};

export default apiClient; 