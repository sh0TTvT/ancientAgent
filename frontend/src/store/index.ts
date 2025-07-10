/**
 * 基于大模型的历史遗迹信息交互平台 - Redux Store配置
 * 配置Redux状态管理，包含用户认证、应用状态等
 */

import { configureStore } from '@reduxjs/toolkit';
import authSlice from './slices/authSlice';
import appSlice from './slices/appSlice';
import chatSlice from './slices/chatSlice';
import heritageSlice from './slices/heritageSlice';

export const store = configureStore({
  reducer: {
    auth: authSlice,
    app: appSlice,
    chat: chatSlice,
    heritage: heritageSlice,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ['persist/PERSIST'],
      },
    }),
  devTools: import.meta.env.MODE !== 'production',
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;

export default store; 