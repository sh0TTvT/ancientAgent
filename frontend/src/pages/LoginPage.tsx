/**
 * 基于大模型的历史遗迹信息交互平台 - 登录页面
 * 用户登录和注册功能
 */

import React, { useState, useEffect } from 'react';
import { Form, Input, Button, Card, Tabs, message, Spin, Alert } from 'antd';
import { UserOutlined, LockOutlined, MailOutlined } from '@ant-design/icons';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../hooks/useRedux';
import { loginAsync, registerAsync, clearError } from '../store/slices/authSlice';
import { type UserLogin, type UserRegister } from '../types';
import './LoginPage.css';

const { TabPane } = Tabs;

const LoginPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState('login');
  const [loginForm] = Form.useForm();
  const [registerForm] = Form.useForm();
  
  const { auth, dispatch } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  
  const from = (location.state as any)?.from?.pathname || '/';

  // 如果已登录，重定向到目标页面
  useEffect(() => {
    if (auth.isAuthenticated) {
      navigate(from, { replace: true });
    }
  }, [auth.isAuthenticated, navigate, from]);

  // 处理登录
  const handleLogin = async (values: UserLogin) => {
    try {
      await dispatch(loginAsync(values)).unwrap();
      message.success('登录成功！');
      navigate(from, { replace: true });
    } catch (error) {
      // 错误已经在Redux中处理，不需要额外处理
    }
  };

  // 处理注册
  const handleRegister = async (values: UserRegister) => {
    try {
      await dispatch(registerAsync(values)).unwrap();
      message.success('注册成功，请登录！');
      setActiveTab('login');
      registerForm.resetFields();
    } catch (error) {
      console.error('Registration failed:', error);
    }
  };

  return (
    <div className="login-container">
      <div className="login-background">
        <div className="login-content">
          <div className="login-header">
            <h1>历史遗迹信息交互平台</h1>
            <p>探索千年历史，感受文化传承</p>
          </div>
          
          <Card className="login-card">
            <Tabs activeKey={activeTab} onChange={setActiveTab} centered>
              <TabPane tab="登录" key="login">
                {/* 显示登录错误信息 */}
                {auth.error && activeTab === 'login' && (
                  <Alert
                    message="登录失败"
                    description={auth.error}
                    type="error"
                    showIcon
                    closable
                    style={{ marginBottom: 16 }}
                    onClose={() => dispatch(clearError())}
                  />
                )}
                
                <Form
                  form={loginForm}
                  name="login"
                  size="large"
                  onFinish={handleLogin}
                  autoComplete="off"
                >
                  <Form.Item
                    name="username"
                    rules={[
                      { required: true, message: '请输入用户名!' },
                      { min: 3, message: '用户名至少3个字符!' },
                    ]}
                  >
                    <Input
                      prefix={<UserOutlined />}
                      placeholder="用户名"
                      autoComplete="username"
                    />
                  </Form.Item>

                  <Form.Item
                    name="password"
                    rules={[
                      { required: true, message: '请输入密码!' },
                      { min: 6, message: '密码至少6个字符!' },
                    ]}
                  >
                    <Input.Password
                      prefix={<LockOutlined />}
                      placeholder="密码"
                      autoComplete="current-password"
                    />
                  </Form.Item>

                  <Form.Item>
                    <Button
                      type="primary"
                      htmlType="submit"
                      loading={auth.loading}
                      block
                    >
                      登录
                    </Button>
                  </Form.Item>
                </Form>
              </TabPane>

              <TabPane tab="注册" key="register">
                {/* 显示注册错误信息 */}
                {auth.error && activeTab === 'register' && (
                  <Alert
                    message="注册失败"
                    description={auth.error}
                    type="error"
                    showIcon
                    closable
                    style={{ marginBottom: 16 }}
                    onClose={() => dispatch(clearError())}
                  />
                )}
                
                <Form
                  form={registerForm}
                  name="register"
                  size="large"
                  onFinish={handleRegister}
                  autoComplete="off"
                >
                  <Form.Item
                    name="username"
                    rules={[
                      { required: true, message: '请输入用户名!' },
                      { min: 3, max: 20, message: '用户名长度3-20个字符!' },
                      { pattern: /^[a-zA-Z0-9_]+$/, message: '用户名只能包含字母、数字和下划线!' },
                    ]}
                  >
                    <Input
                      prefix={<UserOutlined />}
                      placeholder="用户名"
                      autoComplete="username"
                    />
                  </Form.Item>

                  <Form.Item
                    name="email"
                    rules={[
                      { type: 'email', message: '请输入有效的邮箱地址!' },
                    ]}
                  >
                    <Input
                      prefix={<MailOutlined />}
                      placeholder="邮箱（可选）"
                      autoComplete="email"
                    />
                  </Form.Item>

                  <Form.Item
                    name="password"
                    rules={[
                      { required: true, message: '请输入密码!' },
                      { min: 6, message: '密码至少6个字符!' },
                    ]}
                  >
                    <Input.Password
                      prefix={<LockOutlined />}
                      placeholder="密码"
                      autoComplete="new-password"
                    />
                  </Form.Item>

                  <Form.Item
                    name="confirmPassword"
                    dependencies={['password']}
                    rules={[
                      { required: true, message: '请确认密码!' },
                      ({ getFieldValue }) => ({
                        validator(_, value) {
                          if (!value || getFieldValue('password') === value) {
                            return Promise.resolve();
                          }
                          return Promise.reject(new Error('两次输入的密码不一致!'));
                        },
                      }),
                    ]}
                  >
                    <Input.Password
                      prefix={<LockOutlined />}
                      placeholder="确认密码"
                      autoComplete="new-password"
                    />
                  </Form.Item>

                  <Form.Item>
                    <Button
                      type="primary"
                      htmlType="submit"
                      loading={auth.loading}
                      block
                    >
                      注册
                    </Button>
                  </Form.Item>
                </Form>
              </TabPane>
            </Tabs>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default LoginPage; 