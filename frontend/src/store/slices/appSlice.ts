/**
 * 基于大模型的历史遗迹信息交互平台 - 应用状态管理
 * 管理应用全局状态，如主题、侧边栏、加载状态等
 */

import { createSlice, type PayloadAction } from '@reduxjs/toolkit';
import { type AppState } from '../../types';

// 初始状态
const initialState: AppState = {
  theme: 'light',
  collapsed: false,
  loading: false,
};

// 创建应用slice
const appSlice = createSlice({
  name: 'app',
  initialState,
  reducers: {
    // 切换主题
    toggleTheme: (state) => {
      state.theme = state.theme === 'light' ? 'dark' : 'light';
    },
    // 设置主题
    setTheme: (state, action: PayloadAction<'light' | 'dark'>) => {
      state.theme = action.payload;
    },
    // 切换侧边栏折叠状态
    toggleSidebar: (state) => {
      state.collapsed = !state.collapsed;
    },
    // 设置侧边栏折叠状态
    setSidebarCollapsed: (state, action: PayloadAction<boolean>) => {
      state.collapsed = action.payload;
    },
    // 设置全局加载状态
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload;
    },
  },
});

// 导出action creators
export const { 
  toggleTheme, 
  setTheme, 
  toggleSidebar, 
  setSidebarCollapsed,
  setLoading 
} = appSlice.actions;

// 选择器
export const selectApp = (state: { app: AppState }) => state.app;
export const selectTheme = (state: { app: AppState }) => state.app.theme;
export const selectSidebarCollapsed = (state: { app: AppState }) => state.app.collapsed;
export const selectAppLoading = (state: { app: AppState }) => state.app.loading;

export default appSlice.reducer; 