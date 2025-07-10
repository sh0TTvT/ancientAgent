/**
 * 基于大模型的历史遗迹信息交互平台 - 认证服务
 * 处理用户登录、注册、密码重置等认证相关API
 */

import { api } from './api';
import { 
  type User, 
  type UserLogin, 
  type UserRegister, 
  type UserResetPassword, 
  type AuthResponse 
} from '../types';

export const authService = {
  /**
   * 用户登录
   * @param credentials 登录凭据
   * @returns 认证响应包含token和用户信息
   */
  async login(credentials: UserLogin): Promise<AuthResponse> {
    const data: AuthResponse = await api.post<AuthResponse>('/v1/auth/login', credentials);
    
    // 保存认证信息到本地存储
    if (data.access_token) {
      localStorage.setItem('access_token', data.access_token);
      localStorage.setItem('user', JSON.stringify(data.user));
    }
    
    return data;
  },

  /**
   * 用户注册
   * @param userData 注册数据
   * @returns 用户信息
   */
  async register(userData: UserRegister): Promise<User> {
    return api.post<User>('/v1/auth/register', userData);
  },

  /**
   * 用户登出
   * 清除本地存储的认证信息
   */
  async logout(): Promise<void> {
    try {
      // 可以调用后端的登出接口，如果需要的话
      // await api.post('/v1/auth/logout');
    } finally {
      // 无论是否成功调用后端，都清除本地存储
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
    }
  },

  /**
   * 获取当前用户信息
   * @returns 当前用户信息
   */
  async getCurrentUser(): Promise<User> {
    return api.get<User>('/v1/users/me');
  },

  /**
   * 重置密码
   * @param passwords 旧密码和新密码
   * @returns 操作结果消息
   */
  async resetPassword(passwords: UserResetPassword): Promise<{ message: string }> {
    return api.put<{ message: string }>('/v1/users/reset-password', passwords);
  },

  /**
   * 检查用户名是否可用
   * @param username 要检查的用户名
   * @returns 是否可用
   */
  async checkUsernameAvailable(username: string): Promise<{ available: boolean }> {
    return api.get<{ available: boolean }>(`/v1/auth/check-username/${username}`);
  },

  /**
   * 从本地存储获取当前用户信息
   * @returns 用户信息或null
   */
  getCurrentUserFromStorage(): User | null {
    try {
      const userStr = localStorage.getItem('user');
      return userStr ? JSON.parse(userStr) : null;
    } catch (error) {
      console.error('解析本地用户信息失败:', error);
      return null;
    }
  },

  /**
   * 从本地存储获取访问令牌
   * @returns 访问令牌或null
   */
  getAccessTokenFromStorage(): string | null {
    return localStorage.getItem('access_token');
  },

  /**
   * 检查是否已登录
   * @returns 是否已登录
   */
  isAuthenticated(): boolean {
    const token = this.getAccessTokenFromStorage();
    const user = this.getCurrentUserFromStorage();
    return !!(token && user);
  },

  /**
   * 检查当前用户是否为管理员
   * @returns 是否为管理员
   */
  isAdmin(): boolean {
    const user = this.getCurrentUserFromStorage();
    return user?.role === 'admin';
  },
}; 