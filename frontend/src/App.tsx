/**
 * 基于大模型的历史遗迹信息交互平台 - 主应用组件
 * 配置应用路由和全局组件
 */

import React, { useEffect } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './hooks/useRedux';
import { getCurrentUserAsync } from './store/slices/authSlice';
import ProtectedRoute from './components/ProtectedRoute';
import LoginPage from './pages/LoginPage';
import HomePage from './pages/HomePage';
import ChatPage from './pages/ChatPage';
import ProfilePage from './pages/ProfilePage';
import { networkStatusManager } from './utils/networkStatus';
import './App.css';

function App() {
  const { auth, dispatch } = useAuth();

  // 应用启动时检查用户认证状态
  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token && !auth.isAuthenticated) {
      // 如果本地有token但Redux中没有用户信息，尝试获取用户信息
      dispatch(getCurrentUserAsync());
    }
  }, [auth.isAuthenticated, dispatch]);

  // 初始化网络状态监听器
  useEffect(() => {
    // 网络状态监听器在组件卸载时会自动清理
    return () => {
      networkStatusManager.destroy();
    };
  }, []);

  return (
    <div className="App">
      <Routes>
        {/* 登录页面 */}
        <Route path="/login" element={<LoginPage />} />
        
        {/* 受保护的路由 */}
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <HomePage />
            </ProtectedRoute>
          }
        />
        
        {/* 智能问答页面 */}
        <Route
          path="/chat"
          element={
            <ProtectedRoute>
              <ChatPage />
            </ProtectedRoute>
          }
        />
        
        {/* 个人中心页面 */}
        <Route
          path="/profile"
          element={
            <ProtectedRoute>
              <ProfilePage />
            </ProtectedRoute>
          }
        />
        
        {/* 遗迹搜索页面（开发中） */}
        <Route
          path="/heritage"
          element={
            <ProtectedRoute>
              <div className="flex items-center justify-center min-h-screen">
                <h1>遗迹搜索功能开发中...</h1>
              </div>
            </ProtectedRoute>
          }
        />
        
        {/* 管理员页面（开发中） */}
        <Route
          path="/admin/*"
          element={
            <ProtectedRoute adminOnly>
              <div className="flex items-center justify-center min-h-screen">
                <h1>管理员功能开发中...</h1>
              </div>
            </ProtectedRoute>
          }
        />
        
        {/* 404页面 */}
        <Route
          path="*"
          element={
            <div className="flex items-center justify-center min-h-screen flex-col">
              <h1 className="text-4xl font-bold text-gray-600 mb-4">404</h1>
              <p className="text-gray-500">页面未找到</p>
            </div>
          }
        />
      </Routes>
    </div>
  );
}

export default App;
