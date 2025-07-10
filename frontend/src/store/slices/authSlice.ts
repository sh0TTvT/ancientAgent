/**
 * 基于大模型的历史遗迹信息交互平台 - 认证状态管理
 * 管理用户登录状态、用户信息等认证相关状态
 */

import { createSlice, createAsyncThunk, type PayloadAction } from '@reduxjs/toolkit';
import { authService } from '../../services/authService';
import { type User, type UserLogin, type UserRegister, type AuthResponse } from '../../types';

// 认证状态接口
interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  loading: boolean;
  error: string | null;
}

// 初始状态
const initialState: AuthState = {
  user: authService.getCurrentUserFromStorage(),
  isAuthenticated: authService.isAuthenticated(),
  loading: false,
  error: null,
};

// 异步动作：用户登录
export const loginAsync = createAsyncThunk(
  'auth/login',
  async (credentials: UserLogin, { rejectWithValue }) => {
    try {
      const response = await authService.login(credentials);
      return response;
    } catch (error: any) {
      // 详细的错误处理和分类
      if (error.status === 401) {
        return rejectWithValue('用户名或密码错误');
      } else if (error.status === 403) {
        return rejectWithValue('账户被禁用，请联系管理员');
      } else if (error.status >= 500) {
        return rejectWithValue('服务器错误，请稍后重试');
      } else if (!navigator.onLine) {
        return rejectWithValue('网络连接失败，请检查网络设置');
      } else {
        return rejectWithValue(error.detail || error.message || '登录失败，请重试');
      }
    }
  }
);

// 异步动作：用户注册
export const registerAsync = createAsyncThunk(
  'auth/register',
  async (userData: UserRegister, { rejectWithValue }) => {
    try {
      const user = await authService.register(userData);
      return user;
    } catch (error: any) {
      return rejectWithValue(error.detail || 'Registration failed');
    }
  }
);

// 异步动作：获取当前用户信息
export const getCurrentUserAsync = createAsyncThunk(
  'auth/getCurrentUser',
  async (_, { rejectWithValue }) => {
    try {
      const user = await authService.getCurrentUser();
      return user;
    } catch (error: any) {
      return rejectWithValue(error.detail || 'Failed to get user info');
    }
  }
);

// 异步动作：用户登出
export const logoutAsync = createAsyncThunk(
  'auth/logout',
  async () => {
    await authService.logout();
  }
);

// 创建认证slice
const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    // 清除错误
    clearError: (state) => {
      state.error = null;
    },
    // 清除用户信息（用于强制登出）
    clearUser: (state) => {
      state.user = null;
      state.isAuthenticated = false;
      state.error = null;
    },
    // 更新用户信息
    updateUser: (state, action: PayloadAction<User>) => {
      state.user = action.payload;
      // 同步到localStorage
      localStorage.setItem('user', JSON.stringify(action.payload));
    },
  },
  extraReducers: (builder) => {
    // 登录
    builder
      .addCase(loginAsync.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(loginAsync.fulfilled, (state, action: PayloadAction<AuthResponse>) => {
        state.loading = false;
        state.user = action.payload.user;
        state.isAuthenticated = true;
        state.error = null;
      })
      .addCase(loginAsync.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
        state.isAuthenticated = false;
        state.user = null;
      });

    // 注册
    builder
      .addCase(registerAsync.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(registerAsync.fulfilled, (state) => {
        state.loading = false;
        state.error = null;
        // 注册成功后不自动登录，需要用户手动登录
      })
      .addCase(registerAsync.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
      });

    // 获取当前用户信息
    builder
      .addCase(getCurrentUserAsync.pending, (state) => {
        state.loading = true;
      })
      .addCase(getCurrentUserAsync.fulfilled, (state, action: PayloadAction<User>) => {
        state.loading = false;
        state.user = action.payload;
        state.isAuthenticated = true;
        state.error = null;
        // 同步到localStorage
        localStorage.setItem('user', JSON.stringify(action.payload));
      })
      .addCase(getCurrentUserAsync.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload as string;
        state.isAuthenticated = false;
        state.user = null;
        // 清除localStorage
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
      });

    // 登出
    builder
      .addCase(logoutAsync.pending, (state) => {
        state.loading = true;
      })
      .addCase(logoutAsync.fulfilled, (state) => {
        state.loading = false;
        state.user = null;
        state.isAuthenticated = false;
        state.error = null;
      });
  },
});

// 导出action creators
export const { clearError, clearUser, updateUser } = authSlice.actions;

// 选择器
export const selectAuth = (state: { auth: AuthState }) => state.auth;
export const selectUser = (state: { auth: AuthState }) => state.auth.user;
export const selectIsAuthenticated = (state: { auth: AuthState }) => state.auth.isAuthenticated;
export const selectAuthLoading = (state: { auth: AuthState }) => state.auth.loading;
export const selectAuthError = (state: { auth: AuthState }) => state.auth.error;
export const selectIsAdmin = (state: { auth: AuthState }) => state.auth.user?.role === 'admin';

export default authSlice.reducer; 