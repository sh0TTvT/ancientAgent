/**
 * 基于大模型的历史遗迹信息交互平台 - 会话侧边栏组件
 * 显示和管理聊天会话列表
 */

import React from 'react';
import { Layout, List, Button, Typography, Space, Popconfirm, Empty } from 'antd';
import { PlusOutlined, MessageOutlined, DeleteOutlined, ClockCircleOutlined } from '@ant-design/icons';
import type { ChatSession } from '../types';

const { Sider } = Layout;
const { Text, Title } = Typography;

interface SessionSidebarProps {
  sessions: ChatSession[];
  currentSession: ChatSession | null;
  loading?: boolean;
  onCreateSession: () => void;
  onSelectSession: (session: ChatSession) => void;
  onDeleteSession: (sessionId: number) => void;
  collapsed?: boolean;
}

const SessionSidebar: React.FC<SessionSidebarProps> = ({
  sessions,
  currentSession,
  loading = false,
  onCreateSession,
  onSelectSession,
  onDeleteSession,
  collapsed = false
}) => {
  const formatTime = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInHours = (now.getTime() - date.getTime()) / (1000 * 60 * 60);

    if (diffInHours < 24) {
      return date.toLocaleTimeString('zh-CN', { 
        hour: '2-digit', 
        minute: '2-digit' 
      });
    } else if (diffInHours < 24 * 7) {
      return date.toLocaleDateString('zh-CN', { 
        month: 'short', 
        day: 'numeric' 
      });
    } else {
      return date.toLocaleDateString('zh-CN', { 
        year: '2-digit',
        month: 'short', 
        day: 'numeric' 
      });
    }
  };

  return (
    <Sider 
      width={300} 
      collapsed={collapsed}
      className="bg-white border-r border-gray-200"
      collapsedWidth={0}
    >
      <div className="h-full flex flex-col">
        {/* 头部 */}
        <div className="p-4 border-b border-gray-200">
          <div className="flex items-center justify-between mb-3">
            <Title level={5} className="m-0">
              对话记录
            </Title>
            <Button
              type="primary"
              icon={<PlusOutlined />}
              onClick={onCreateSession}
              loading={loading}
              size="small"
            >
              新对话
            </Button>
          </div>
        </div>

        {/* 会话列表 */}
        <div className="flex-1 overflow-y-auto">
          {sessions.length === 0 ? (
            <div className="p-4">
              <Empty
                image={Empty.PRESENTED_IMAGE_SIMPLE}
                description="暂无对话记录"
                className="py-8"
              >
                <Button type="primary" onClick={onCreateSession}>
                  开始新对话
                </Button>
              </Empty>
            </div>
          ) : (
            <List
              dataSource={sessions}
              renderItem={(session) => (
                <List.Item
                  key={session.id}
                  className={`cursor-pointer border-0 border-b border-gray-100 px-4 py-3 hover:bg-gray-50 ${
                    currentSession?.id === session.id ? 'bg-blue-50 border-l-4 border-l-blue-500' : ''
                  }`}
                  onClick={() => onSelectSession(session)}
                  actions={[
                    <Popconfirm
                      key="delete"
                      title="确认删除"
                      description="删除后无法恢复，确认删除这个对话吗？"
                      onConfirm={(e) => {
                        e?.stopPropagation();
                        onDeleteSession(session.id);
                      }}
                      onCancel={(e) => e?.stopPropagation()}
                      okText="删除"
                      cancelText="取消"
                      okType="danger"
                    >
                      <Button
                        type="text"
                        danger
                        size="small"
                        icon={<DeleteOutlined />}
                        onClick={(e) => e.stopPropagation()}
                        className="opacity-0 group-hover:opacity-100 transition-opacity"
                      />
                    </Popconfirm>
                  ]}
                >
                  <div className="flex-1 min-w-0 group">
                    <div className="flex items-start justify-between">
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center mb-1">
                          <MessageOutlined className="text-gray-400 mr-2 flex-shrink-0" />
                          <Text 
                            className={`truncate font-medium ${
                              currentSession?.id === session.id ? 'text-blue-600' : 'text-gray-800'
                            }`}
                          >
                            {session.title || '新对话'}
                          </Text>
                        </div>
                        <div className="flex items-center text-xs text-gray-500">
                          <ClockCircleOutlined className="mr-1" />
                          <Text className="text-xs text-gray-500">
                            {formatTime(session.updated_at || session.created_at)}
                          </Text>
                        </div>
                      </div>
                    </div>
                  </div>
                </List.Item>
              )}
            />
          )}
        </div>
      </div>
    </Sider>
  );
};

export default SessionSidebar; 