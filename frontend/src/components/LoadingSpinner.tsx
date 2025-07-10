/**
 * 基于大模型的历史遗迹信息交互平台 - 加载状态组件
 * 显示各种加载状态和进度
 */

import React from 'react';
import { Spin, Typography } from 'antd';
import { LoadingOutlined } from '@ant-design/icons';

const { Text } = Typography;

interface LoadingSpinnerProps {
  size?: 'small' | 'default' | 'large';
  text?: string;
  className?: string;
  spinning?: boolean;
  children?: React.ReactNode;
}

const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  size = 'default',
  text = '加载中...',
  className = '',
  spinning = true,
  children
}) => {
  const customIcon = <LoadingOutlined style={{ fontSize: size === 'large' ? 24 : size === 'small' ? 14 : 18 }} spin />;

  if (children) {
    return (
      <Spin spinning={spinning} indicator={customIcon} className={className}>
        {children}
      </Spin>
    );
  }

  return (
    <div className={`flex flex-col items-center justify-center p-8 ${className}`}>
      <Spin size={size} indicator={customIcon} />
      {text && (
        <Text className="mt-2 text-gray-600">
          {text}
        </Text>
      )}
    </div>
  );
};

export default LoadingSpinner; 