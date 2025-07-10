/**
 * 基于大模型的历史遗迹信息交互平台 - 调试工具
 * 用于排查API配置和网络请求问题
 */

// 调试API配置信息
export const debugApiConfig = () => {
  const config = {
    // 环境变量
    VITE_API_BASE_URL: import.meta.env.VITE_API_BASE_URL,
    NODE_ENV: import.meta.env.NODE_ENV,
    MODE: import.meta.env.MODE,
    
    // 当前窗口信息
    currentOrigin: window.location.origin,
    currentHost: window.location.host,
    currentProtocol: window.location.protocol,
    
    // 时间戳
    timestamp: new Date().toISOString(),
  };
  
  console.group('🔍 API配置调试信息');
  console.table(config);
  console.log('🌍 所有环境变量:', import.meta.env);
  console.groupEnd();
  
  return config;
};

// 调试网络请求
export const debugNetworkRequest = (url: string, method: string, data?: any) => {
  console.group(`🚀 网络请求调试: ${method} ${url}`);
  console.log('📍 请求URL:', url);
  console.log('🔧 请求方法:', method);
  console.log('📦 请求数据:', data);
  console.log('⏰ 请求时间:', new Date().toISOString());
  console.groupEnd();
};

// 调试响应信息
export const debugNetworkResponse = (url: string, status: number, data?: any, error?: any) => {
  const isSuccess = status >= 200 && status < 300;
  const emoji = isSuccess ? '✅' : '❌';
  
  console.group(`${emoji} 网络响应调试: ${status} ${url}`);
  console.log('📊 响应状态:', status);
  console.log('📄 响应数据:', data);
  if (error) {
    console.error('🚨 错误信息:', error);
  }
  console.log('⏰ 响应时间:', new Date().toISOString());
  console.groupEnd();
};

// 在页面加载时自动输出调试信息
if (import.meta.env.NODE_ENV === 'development') {
  window.addEventListener('DOMContentLoaded', () => {
    debugApiConfig();
  });
} 