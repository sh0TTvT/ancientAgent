/**
 * 基于大模型的历史遗迹信息交互平台 - Redux Hooks
 * 提供类型安全的Redux hooks
 */

import { useSelector, useDispatch, type TypedUseSelectorHook } from 'react-redux';
import { type RootState, type AppDispatch } from '../store';

// 创建类型安全的hooks
export const useAppDispatch = () => useDispatch<AppDispatch>();
export const useAppSelector: TypedUseSelectorHook<RootState> = useSelector;

// 认证相关hooks
export const useAuth = () => {
  const auth = useAppSelector((state) => state.auth);
  const dispatch = useAppDispatch();
  
  return { auth, dispatch };
};

// 应用状态相关hooks
export const useApp = () => {
  const app = useAppSelector((state) => state.app);
  const dispatch = useAppDispatch();
  
  return { app, dispatch };
};

// 聊天相关hooks
export const useChat = () => {
  const chat = useAppSelector((state) => state.chat);
  const dispatch = useAppDispatch();
  
  return { chat, dispatch };
};

// 遗迹相关hooks
export const useHeritage = () => {
  const heritage = useAppSelector((state) => state.heritage);
  const dispatch = useAppDispatch();
  
  return { heritage, dispatch };
}; 