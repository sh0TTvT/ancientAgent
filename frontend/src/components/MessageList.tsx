/**
 * 基于大模型的历史遗迹信息交互平台 - 消息列表组件
 * 显示聊天消息，支持流式显示和参考资料展示
 */

import React, { useEffect, useRef } from 'react';
import { Avatar, Spin, Collapse, Card, Typography, Tag } from 'antd';
import { UserOutlined, RobotOutlined, LinkOutlined } from '@ant-design/icons';

const { Text } = Typography;
const { Panel } = Collapse;

interface Message {
  id: string;
  content: string;
  isUser: boolean;
  timestamp: Date;
  references?: any;
  isStreaming?: boolean;
}

interface MessageListProps {
  messages: Message[];
  loading?: boolean;
}

const MessageList: React.FC<MessageListProps> = ({ messages, loading = false }) => {
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // 自动滚动到最新消息
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const renderReferences = (references: any) => {
    if (!references || !references.chunks || references.chunks.length === 0) {
      return null;
    }

    return (
      <Collapse size="small" className="mt-2">
        <Panel 
          header={`参考资料 (${references.chunks.length})`}
          key="references"
          extra={<LinkOutlined />}
        >
          <div className="space-y-2">
            {references.chunks.map((chunk: any, index: number) => (
              <Card key={index} size="small" className="bg-gray-50">
                <Text className="text-sm text-gray-600 block mb-1">
                  来源: {chunk.document_name || '未知文档'}
                </Text>
                <Text className="text-sm">{chunk.content}</Text>
                {chunk.similarity && (
                  <Tag color="blue" className="mt-1">
                    相似度: {(chunk.similarity * 100).toFixed(1)}%
                  </Tag>
                )}
              </Card>
            ))}
          </div>
        </Panel>
      </Collapse>
    );
  };

  return (
    <div className="h-96 overflow-y-auto p-4 space-y-4">
      {messages.map((message) => (
        <div
          key={message.id}
          className={`flex ${message.isUser ? 'justify-end' : 'justify-start'}`}
        >
          <div className={`flex max-w-xs lg:max-w-md xl:max-w-lg ${message.isUser ? 'flex-row-reverse' : 'flex-row'}`}>
            <Avatar
              icon={message.isUser ? <UserOutlined /> : <RobotOutlined />}
              className={`${message.isUser ? 'ml-2 bg-blue-500' : 'mr-2 bg-green-500'} flex-shrink-0`}
            />
            <div
              className={`rounded-lg p-3 ${
                message.isUser
                  ? 'bg-blue-500 text-white'
                  : 'bg-gray-100 text-gray-800'
              }`}
            >
              <div>
                <Text className={message.isUser ? 'text-white' : 'text-gray-800'}>
                  {message.content}
                </Text>
                {message.isStreaming && (
                  <Spin size="small" className="ml-2" />
                )}
              </div>
              <div className={`text-xs mt-1 opacity-70 ${message.isUser ? 'text-blue-100' : 'text-gray-500'}`}>
                {message.timestamp.toLocaleTimeString()}
              </div>
              {/* 参考资料 */}
              {!message.isUser && message.references && renderReferences(message.references)}
            </div>
          </div>
        </div>
      ))}
      <div ref={messagesEndRef} />
    </div>
  );
};

export default MessageList; 