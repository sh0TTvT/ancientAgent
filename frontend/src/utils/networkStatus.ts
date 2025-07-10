/**
 * 基于大模型的历史遗迹信息交互平台 - 网络状态检测工具
 * 提供网络连接状态检测、离线/在线状态提示和重试机制
 */

import { message } from 'antd';

export interface NetworkStatus {
  isOnline: boolean;
  connectionType: string;
  effectiveType: string;
}

class NetworkStatusManager {
  private isOnline: boolean = navigator.onLine;
  private listeners: Array<(status: NetworkStatus) => void> = [];
  private retryQueue: Array<() => Promise<any>> = [];

  constructor() {
    this.init();
  }

  private init() {
    // 监听网络状态变化
    window.addEventListener('online', this.handleOnline.bind(this));
    window.addEventListener('offline', this.handleOffline.bind(this));

    // 如果支持Network Information API，监听连接变化
    if ('connection' in navigator) {
      const connection = (navigator as any).connection;
      connection.addEventListener('change', this.handleConnectionChange.bind(this));
    }
  }

  private handleOnline() {
    this.isOnline = true;
    message.success('网络连接已恢复');
    this.notifyListeners();
    this.processRetryQueue();
  }

  private handleOffline() {
    this.isOnline = false;
    message.warning('网络连接已断开，请检查网络设置');
    this.notifyListeners();
  }

  private handleConnectionChange() {
    const connection = (navigator as any).connection;
    console.log('网络连接类型变更:', {
      effectiveType: connection.effectiveType,
      type: connection.type,
      downlink: connection.downlink,
      rtt: connection.rtt
    });
    this.notifyListeners();
  }

  private notifyListeners() {
    const status = this.getNetworkStatus();
    this.listeners.forEach(listener => listener(status));
  }

  private async processRetryQueue() {
    if (!this.isOnline || this.retryQueue.length === 0) {
      return;
    }

    const pendingRequests = [...this.retryQueue];
    this.retryQueue = [];

    for (const request of pendingRequests) {
      try {
        await request();
      } catch (error) {
        console.error('重试请求失败:', error);
        // 如果重试失败，可以选择重新加入队列或显示错误
      }
    }
  }

  /**
   * 获取当前网络状态
   */
  getNetworkStatus(): NetworkStatus {
    const connection = (navigator as any).connection;
    return {
      isOnline: this.isOnline,
      connectionType: connection?.type || 'unknown',
      effectiveType: connection?.effectiveType || 'unknown'
    };
  }

  /**
   * 检查网络连接是否可用
   */
  async checkConnectivity(): Promise<boolean> {
    try {
      // 尝试请求一个小的资源来检测实际连接
      const response = await fetch('/api/health', {
        method: 'GET',
        cache: 'no-cache',
        headers: {
          'Cache-Control': 'no-cache'
        }
      });
      return response.ok;
    } catch (error) {
      return false;
    }
  }

  /**
   * 添加网络状态监听器
   */
  addListener(listener: (status: NetworkStatus) => void) {
    this.listeners.push(listener);
    // 立即调用一次，提供当前状态
    listener(this.getNetworkStatus());
  }

  /**
   * 移除网络状态监听器
   */
  removeListener(listener: (status: NetworkStatus) => void) {
    const index = this.listeners.indexOf(listener);
    if (index > -1) {
      this.listeners.splice(index, 1);
    }
  }

  /**
   * 添加请求到重试队列
   */
  addToRetryQueue(request: () => Promise<any>) {
    this.retryQueue.push(request);
  }

  /**
   * 获取是否在线状态
   */
  get online(): boolean {
    return this.isOnline;
  }

  /**
   * 清理监听器和资源
   */
  destroy() {
    window.removeEventListener('online', this.handleOnline.bind(this));
    window.removeEventListener('offline', this.handleOffline.bind(this));
    
    if ('connection' in navigator) {
      const connection = (navigator as any).connection;
      connection.removeEventListener('change', this.handleConnectionChange.bind(this));
    }
    
    this.listeners = [];
    this.retryQueue = [];
  }
}

// 创建全局实例
export const networkStatusManager = new NetworkStatusManager();

// 导出便捷函数
export const isOnline = () => networkStatusManager.online;
export const getNetworkStatus = () => networkStatusManager.getNetworkStatus();
export const checkConnectivity = () => networkStatusManager.checkConnectivity();
export const addNetworkListener = (listener: (status: NetworkStatus) => void) => 
  networkStatusManager.addListener(listener);
export const removeNetworkListener = (listener: (status: NetworkStatus) => void) => 
  networkStatusManager.removeListener(listener);
export const addToRetryQueue = (request: () => Promise<any>) => 
  networkStatusManager.addToRetryQueue(request); 