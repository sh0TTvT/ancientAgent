/**
 * 基于大模型的历史遗迹信息交互平台 - 错误边界组件
 * 捕获和处理React应用中的错误
 */

import React, { Component, type ReactNode } from 'react';
import { Result, Button } from 'antd';

interface ErrorBoundaryState {
  hasError: boolean;
  error: Error | null;
  errorInfo: any;
}

interface ErrorBoundaryProps {
  children: ReactNode;
  fallback?: ReactNode;
  onError?: (error: Error, errorInfo: any) => void;
}

class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = {
      hasError: false,
      error: null,
      errorInfo: null
    };
  }

  static getDerivedStateFromError(error: Error): Partial<ErrorBoundaryState> {
    return {
      hasError: true,
      error
    };
  }

  componentDidCatch(error: Error, errorInfo: any) {
    console.error('ErrorBoundary 捕获到错误:', error, errorInfo);
    
    this.setState({
      error,
      errorInfo
    });

    // 调用外部错误处理函数
    if (this.props.onError) {
      this.props.onError(error, errorInfo);
    }
  }

  handleReset = () => {
    this.setState({
      hasError: false,
      error: null,
      errorInfo: null
    });
  };

  handleReload = () => {
    window.location.reload();
  };

  render() {
    if (this.state.hasError) {
      // 如果提供了自定义的fallback，使用它
      if (this.props.fallback) {
        return this.props.fallback;
      }

      // 默认错误界面
      return (
        <div className="min-h-screen flex items-center justify-center bg-gray-50">
          <div className="max-w-md w-full">
            <Result
              status="error"
              title="页面出现错误"
              subTitle={
                <div className="space-y-2">
                  <p>抱歉，页面遇到了意外错误。请尝试刷新页面或联系技术支持。</p>
                  {import.meta.env.DEV && this.state.error && (
                    <details className="mt-4 p-3 bg-gray-100 rounded text-left text-sm">
                      <summary className="cursor-pointer font-medium">错误详情 (开发模式)</summary>
                      <pre className="mt-2 whitespace-pre-wrap text-xs">
                        {this.state.error.toString()}
                        {this.state.errorInfo?.componentStack}
                      </pre>
                    </details>
                  )}
                </div>
              }
              extra={[
                <Button key="reset" onClick={this.handleReset}>
                  重试
                </Button>,
                <Button key="reload" type="primary" onClick={this.handleReload}>
                  刷新页面
                </Button>
              ]}
            />
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary; 