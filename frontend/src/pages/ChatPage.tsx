/**
 * 基于大模型的历史遗迹信息交互平台 - 智能问答页面
 * 基于RAGFlow的AI聊天对话功能
 */

import React, { useState, useEffect, useRef } from 'react';
import { Layout, Input, Button, Card, Typography, Space, Avatar, Spin, Alert, Collapse, Tag } from 'antd';
import { MessageOutlined, SendOutlined, UserOutlined, RobotOutlined, ArrowLeftOutlined, LinkOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { chatService } from '../services/chatService';
import type { ChatCompletionResponse } from '../types';

const { Header, Content } = Layout;
const { Title, Text } = Typography;
const { TextArea } = Input;
const { Panel } = Collapse;

interface Message {
  id: string;
  content: string;
  isUser: boolean;
  timestamp: Date;
  references?: any;
  isStreaming?: boolean;
}

const ChatPage: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [currentSessionId, setCurrentSessionId] = useState<number | null>(null);
  const [streamingMessageId, setStreamingMessageId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();

  // 滚动到最新消息
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // 初始化欢迎消息
  useEffect(() => {
    setMessages([
      {
        id: 'welcome',
        content: '您好！我是历史遗迹智能助手，可以为您提供关于历史文化遗迹的详细信息。请问有什么可以帮助您的？',
        isUser: false,
        timestamp: new Date(),
      }
    ]);
  }, []);

  const handleSendMessage = async () => {
    if (!inputValue.trim() || loading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      content: inputValue.trim(),
      isUser: true,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setLoading(true);
    setError(null);

    // 创建AI响应消息
    const aiMessageId = (Date.now() + 1).toString();
    const aiMessage: Message = {
      id: aiMessageId,
      content: '',
      isUser: false,
      timestamp: new Date(),
      isStreaming: true,
    };

    setMessages(prev => [...prev, aiMessage]);
    setStreamingMessageId(aiMessageId);

    try {
      await chatService.sendMessageStream(
        {
          question: userMessage.content,
          session_id: currentSessionId || undefined,
          stream: true,
        },
        (chunk: ChatCompletionResponse) => {
          // 更新流式消息内容
          setMessages(prev => prev.map(msg => 
            msg.id === aiMessageId 
              ? { 
                  ...msg, 
                  content: chunk.answer || '',
                  references: chunk.references,
                  isStreaming: !chunk.complete 
                }
              : msg
          ));

          // 设置会话ID
          if (chunk.session_id && !currentSessionId) {
            setCurrentSessionId(chunk.session_id);
          }
        },
        (error: Error) => {
          console.error('流式请求错误:', error);
          setError('发送消息失败，请稍后重试');
          setMessages(prev => prev.filter(msg => msg.id !== aiMessageId));
        },
        () => {
          // 流式响应完成
          setStreamingMessageId(null);
        }
      );
    } catch (error) {
      console.error('发送消息异常:', error);
      setError('发送消息失败，请稍后重试');
      setMessages(prev => prev.filter(msg => msg.id !== aiMessageId));
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleSuggestedQuestion = (question: string) => {
    setInputValue(question);
  };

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
    <Layout className="min-h-screen bg-gray-50">
      <Header className="bg-white shadow-sm border-b">
        <div className="max-w-4xl mx-auto flex items-center h-full">
          <Button
            type="text"
            icon={<ArrowLeftOutlined />}
            onClick={() => navigate('/')}
            className="mr-4"
          >
            返回首页
          </Button>
          <MessageOutlined className="text-xl text-blue-600 mr-2" />
          <Title level={4} className="m-0 text-gray-800">
            智能问答助手
          </Title>
        </div>
      </Header>

      <Content className="p-4">
        <div className="max-w-4xl mx-auto h-full flex flex-col">
          {/* 错误提示 */}
          {error && (
            <Alert
              message={error}
              type="error"
              closable
              onClose={() => setError(null)}
              className="mb-4"
            />
          )}

          {/* 聊天消息区域 */}
          <Card className="flex-1 mb-4 p-0 overflow-hidden">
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
          </Card>

          {/* 输入区域 */}
          <Card>
            <Space.Compact style={{ width: '100%' }}>
              <TextArea
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="请输入您想了解的历史遗迹问题..."
                autoSize={{ minRows: 1, maxRows: 4 }}
                disabled={loading}
              />
              <Button
                type="primary"
                icon={<SendOutlined />}
                onClick={handleSendMessage}
                loading={loading}
                disabled={!inputValue.trim()}
              >
                发送
              </Button>
            </Space.Compact>
          </Card>

          {/* 建议问题 */}
          <Card className="mt-4">
            <Title level={5} className="mb-3">推荐问题：</Title>
            <div className="flex flex-wrap gap-2">
              {[
                '故宫的历史背景是什么？',
                '兵马俑是如何被发现的？',
                '万里长城的建造历程',
                '天坛的建筑特色',
                '颐和园有什么特色建筑？',
                '明十三陵的历史意义'
              ].map((question, index) => (
                <Button
                  key={index}
                  size="small"
                  onClick={() => handleSuggestedQuestion(question)}
                  disabled={loading}
                  className="text-blue-600"
                >
                  {question}
                </Button>
              ))}
            </div>
          </Card>
        </div>
      </Content>
    </Layout>
  );
};

export default ChatPage; 