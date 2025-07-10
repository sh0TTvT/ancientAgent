/**
 * 基于大模型的历史遗迹信息交互平台 - 主页面
 * 系统主页，包含智能问答和遗迹搜索功能
 */

import React, { useState, useEffect } from 'react';
import { Layout, Input, Card, Row, Col, Typography, Button, message } from 'antd';
import { SearchOutlined, MessageOutlined, UserOutlined, LogoutOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useRedux';
import { logoutAsync } from '../store/slices/authSlice';

const { Header, Content } = Layout;
const { Title, Paragraph } = Typography;
const { Search } = Input;

const HomePage: React.FC = () => {
  const [searchValue, setSearchValue] = useState('');
  const { auth, dispatch } = useAuth();
  const navigate = useNavigate();

  // 处理搜索
  const handleSearch = (value: string) => {
    if (value.trim()) {
      navigate(`/heritage?search=${encodeURIComponent(value)}`);
    }
  };

  // 处理智能问答
  const handleChat = () => {
    navigate('/chat');
  };

  // 处理个人中心
  const handleProfile = () => {
    navigate('/profile');
  };

  // 处理遗迹浏览
  const handleBrowseHeritage = () => {
    navigate('/heritage');
  };

  // 处理推荐遗迹点击
  const handleHeritageClick = (siteName: string) => {
    navigate(`/heritage?site=${encodeURIComponent(siteName)}`);
  };

  // 处理登出
  const handleLogout = async () => {
    try {
      await dispatch(logoutAsync()).unwrap();
      message.success('登出成功');
      navigate('/login');
    } catch (error) {
      console.error('Logout failed:', error);
    }
  };

  return (
    <Layout className="min-h-screen">
      <Header className="bg-white shadow-sm border-b">
        <div className="max-w-6xl mx-auto flex justify-between items-center h-full">
          <div className="flex items-center">
            <Title level={3} className="m-0 text-blue-600">
              历史遗迹平台
            </Title>
          </div>
          
          <div className="flex items-center gap-4">
            <span className="text-gray-600">
              欢迎, {auth.user?.username}
              {auth.user?.role === 'admin' && (
                <span className="ml-2 px-2 py-1 bg-red-100 text-red-600 text-xs rounded">
                  管理员
                </span>
              )}
            </span>
            <Button
              type="text"
              icon={<UserOutlined />}
              onClick={handleProfile}
            >
              个人中心
            </Button>
            <Button
              type="text"
              icon={<LogoutOutlined />}
              onClick={handleLogout}
            >
              登出
            </Button>
          </div>
        </div>
      </Header>

      <Content className="bg-gray-50">
        {/* 欢迎区域 */}
        <div className="bg-gradient-to-r from-blue-500 to-purple-600 text-white py-16">
          <div className="max-w-6xl mx-auto px-4 text-center">
            <Title level={1} className="text-white mb-4">
              探索千年历史，感受文化传承
            </Title>
            <Paragraph className="text-xl text-blue-100 mb-8">
              通过AI智能问答和强大搜索功能，深入了解中华历史遗迹
            </Paragraph>
            
            <div className="max-w-2xl mx-auto">
              <Search
                placeholder="搜索历史遗迹、朝代、地址..."
                size="large"
                enterButton={
                  <Button type="primary" size="large" icon={<SearchOutlined />}>
                    搜索
                  </Button>
                }
                onSearch={handleSearch}
                value={searchValue}
                onChange={(e) => setSearchValue(e.target.value)}
                className="text-lg"
              />
            </div>
          </div>
        </div>

        {/* 功能卡片区域 */}
        <div className="max-w-6xl mx-auto px-4 py-12">
          <Row gutter={[24, 24]}>
            <Col xs={24} md={12}>
              <Card
                hoverable
                className="h-full cursor-pointer transition-transform hover:scale-105"
                onClick={handleChat}
              >
                <div className="text-center p-8">
                  <MessageOutlined className="text-5xl text-blue-500 mb-4" />
                  <Title level={3}>智能问答助手</Title>
                  <Paragraph className="text-gray-600">
                    基于RAGFlow知识库，为您提供专业的历史遗迹问答服务。
                    支持流式对话，获得详细的答案和参考资料。
                  </Paragraph>
                  <Button type="primary" size="large">
                    开始对话
                  </Button>
                </div>
              </Card>
            </Col>

            <Col xs={24} md={12}>
              <Card
                hoverable
                className="h-full cursor-pointer transition-transform hover:scale-105"
                onClick={handleBrowseHeritage}
              >
                <div className="text-center p-8">
                  <SearchOutlined className="text-5xl text-green-500 mb-4" />
                  <Title level={3}>遗迹搜索浏览</Title>
                  <Paragraph className="text-gray-600">
                    按名称、朝代、地址搜索筛选历史遗迹，
                    查看详细信息、图片和地理位置。
                  </Paragraph>
                  <Button type="primary" size="large">
                    浏览遗迹
                  </Button>
                </div>
              </Card>
            </Col>
          </Row>

          {/* 管理员功能 */}
          {auth.user?.role === 'admin' && (
            <Row gutter={[24, 24]} className="mt-8">
              <Col span={24}>
                <Card title="管理员功能" className="border-red-200">
                  <Row gutter={[16, 16]}>
                    <Col xs={24} sm={12} md={8}>
                      <Button
                        block
                        size="large"
                        onClick={() => navigate('/admin/dashboard')}
                      >
                        数据仪表盘
                      </Button>
                    </Col>
                    <Col xs={24} sm={12} md={8}>
                      <Button
                        block
                        size="large"
                        onClick={() => navigate('/admin/heritage')}
                      >
                        遗迹管理
                      </Button>
                    </Col>
                    <Col xs={24} sm={12} md={8}>
                      <Button
                        block
                        size="large"
                        onClick={() => navigate('/admin/users')}
                      >
                        用户管理
                      </Button>
                    </Col>
                  </Row>
                </Card>
              </Col>
            </Row>
          )}
        </div>

        {/* 推荐遗迹区域 */}
        <div className="bg-white py-12">
          <div className="max-w-6xl mx-auto px-4">
            <Title level={2} className="text-center mb-8">
              推荐历史遗迹
            </Title>
            <Row gutter={[24, 24]}>
              {[
                { name: '故宫博物院', dynasty: '明清', location: '北京' },
                { name: '兵马俑', dynasty: '秦', location: '西安' },
                { name: '万里长城', dynasty: '明', location: '北京' },
                { name: '天坛', dynasty: '明清', location: '北京' },
              ].map((site, index) => (
                <Col xs={24} sm={12} md={6} key={index}>
                  <Card
                    hoverable
                    cover={
                      <div className="h-48 bg-gradient-to-br from-gray-200 to-gray-300 flex items-center justify-center">
                        <span className="text-gray-500">图片加载中...</span>
                      </div>
                    }
                    onClick={() => handleHeritageClick(site.name)}
                  >
                    <Card.Meta
                      title={site.name}
                      description={
                        <div>
                          <p className="text-sm text-gray-600">朝代: {site.dynasty}</p>
                          <p className="text-sm text-gray-600">位置: {site.location}</p>
                        </div>
                      }
                    />
                  </Card>
                </Col>
              ))}
            </Row>
          </div>
        </div>
      </Content>
    </Layout>
  );
};

export default HomePage; 