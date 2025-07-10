/**
 * 基于大模型的历史遗迹信息交互平台 - 个人中心页面
 * 用户个人信息管理和系统设置
 */

import React, { useState } from 'react';
import { Layout, Card, Row, Col, Typography, Button, Descriptions, Avatar, Statistic, List, Tag } from 'antd';
import { UserOutlined, ArrowLeftOutlined, EditOutlined, HistoryOutlined, MessageOutlined, SearchOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useRedux';

const { Header, Content } = Layout;
const { Title, Text } = Typography;

const ProfilePage: React.FC = () => {
  const { auth } = useAuth();
  const navigate = useNavigate();

  // 模拟用户活动数据
  const activityData = [
    { title: '搜索了"故宫博物院"', time: '2小时前', type: 'search' },
    { title: '与AI助手对话了5分钟', time: '1天前', type: 'chat' },
    { title: '浏览了兵马俑详情', time: '2天前', type: 'view' },
    { title: '搜索了"明朝建筑"', time: '3天前', type: 'search' },
  ];

  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'search': return <SearchOutlined className="text-blue-500" />;
      case 'chat': return <MessageOutlined className="text-green-500" />;
      case 'view': return <HistoryOutlined className="text-orange-500" />;
      default: return <UserOutlined />;
    }
  };

  return (
    <Layout className="min-h-screen bg-gray-50">
      <Header className="bg-white shadow-sm border-b">
        <div className="max-w-6xl mx-auto flex items-center h-full">
          <Button
            type="text"
            icon={<ArrowLeftOutlined />}
            onClick={() => navigate('/')}
            className="mr-4"
          >
            返回首页
          </Button>
          <UserOutlined className="text-xl text-blue-600 mr-2" />
          <Title level={4} className="m-0 text-gray-800">
            个人中心
          </Title>
        </div>
      </Header>

      <Content className="p-6">
        <div className="max-w-6xl mx-auto">
          <Row gutter={[24, 24]}>
            {/* 用户信息卡片 */}
            <Col xs={24} lg={8}>
              <Card className="text-center">
                <Avatar
                  size={80}
                  icon={<UserOutlined />}
                  className="bg-blue-500 mb-4"
                />
                <Title level={4} className="mb-2">
                  {auth.user?.username || '用户'}
                </Title>
                <Text type="secondary">
                  {auth.user?.email || '暂无邮箱'}
                </Text>
                <div className="mt-4">
                  <Tag color={auth.user?.role === 'admin' ? 'red' : 'blue'}>
                    {auth.user?.role === 'admin' ? '管理员' : '普通用户'}
                  </Tag>
                </div>
                <Button
                  type="primary"
                  icon={<EditOutlined />}
                  className="mt-4"
                  block
                  onClick={() => {/* TODO: 编辑资料功能 */}}
                >
                  编辑资料
                </Button>
              </Card>

              {/* 统计卡片 */}
              <Card title="使用统计" className="mt-6">
                <Row gutter={16}>
                  <Col span={12}>
                    <Statistic
                      title="搜索次数"
                      value={23}
                      valueStyle={{ color: '#1890ff' }}
                    />
                  </Col>
                  <Col span={12}>
                    <Statistic
                      title="聊天次数"
                      value={8}
                      valueStyle={{ color: '#52c41a' }}
                    />
                  </Col>
                </Row>
                <Row gutter={16} className="mt-4">
                  <Col span={12}>
                    <Statistic
                      title="浏览遗迹"
                      value={15}
                      valueStyle={{ color: '#fa8c16' }}
                    />
                  </Col>
                  <Col span={12}>
                    <Statistic
                      title="使用天数"
                      value={7}
                      valueStyle={{ color: '#722ed1' }}
                    />
                  </Col>
                </Row>
              </Card>
            </Col>

            {/* 详细信息和活动记录 */}
            <Col xs={24} lg={16}>
              {/* 账户详情 */}
              <Card title="账户详情" className="mb-6">
                <Descriptions column={2} bordered>
                  <Descriptions.Item label="用户名">
                    {auth.user?.username || '未设置'}
                  </Descriptions.Item>
                  <Descriptions.Item label="角色">
                    {auth.user?.role === 'admin' ? '管理员' : '普通用户'}
                  </Descriptions.Item>
                  <Descriptions.Item label="邮箱">
                    {auth.user?.email || '未设置'}
                  </Descriptions.Item>
                  <Descriptions.Item label="注册时间">
                    {auth.user?.created_at 
                      ? new Date(auth.user.created_at).toLocaleDateString()
                      : '未知'
                    }
                  </Descriptions.Item>
                  <Descriptions.Item label="最后更新">
                    {auth.user?.updated_at 
                      ? new Date(auth.user.updated_at).toLocaleDateString()
                      : '未知'
                    }
                  </Descriptions.Item>
                  <Descriptions.Item label="账户状态">
                    <Tag color="green">正常</Tag>
                  </Descriptions.Item>
                </Descriptions>
              </Card>

              {/* 最近活动 */}
              <Card title="最近活动" className="mb-6">
                <List
                  dataSource={activityData}
                  renderItem={(item) => (
                    <List.Item>
                      <List.Item.Meta
                        avatar={getActivityIcon(item.type)}
                        title={item.title}
                        description={item.time}
                      />
                    </List.Item>
                  )}
                />
              </Card>

              {/* 快捷操作 */}
              <Card title="快捷操作">
                <Row gutter={[16, 16]}>
                  <Col xs={24} sm={12} md={8}>
                    <Button
                      type="primary"
                      block
                      icon={<MessageOutlined />}
                      onClick={() => navigate('/chat')}
                    >
                      开始对话
                    </Button>
                  </Col>
                  <Col xs={24} sm={12} md={8}>
                    <Button
                      block
                      icon={<SearchOutlined />}
                      onClick={() => navigate('/heritage')}
                    >
                      浏览遗迹
                    </Button>
                  </Col>
                  <Col xs={24} sm={12} md={8}>
                    <Button
                      block
                      icon={<HistoryOutlined />}
                      onClick={() => {/* TODO: 浏览历史功能 */}}
                    >
                      浏览历史
                    </Button>
                  </Col>
                </Row>
              </Card>
            </Col>
          </Row>
        </div>
      </Content>
    </Layout>
  );
};

export default ProfilePage; 