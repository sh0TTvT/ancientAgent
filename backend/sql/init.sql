-- 基于大模型的历史遗迹信息交互平台 - 数据库初始化脚本

-- 创建数据库
CREATE DATABASE IF NOT EXISTS heritage_platform CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE heritage_platform;

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '用户ID',
    username VARCHAR(50) UNIQUE NOT NULL COMMENT '用户名',
    password_hash VARCHAR(255) NOT NULL COMMENT '密码哈希',
    role ENUM('admin', 'user') DEFAULT 'user' COMMENT '用户角色',
    email VARCHAR(100) COMMENT '邮箱地址',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_username (username),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户信息表';

-- 遗迹信息表
CREATE TABLE IF NOT EXISTS heritage_sites (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '遗迹ID',
    name VARCHAR(200) NOT NULL COMMENT '遗迹名称',
    address VARCHAR(500) COMMENT '遗迹地址',
    dynasty VARCHAR(100) COMMENT '所属朝代',
    description TEXT COMMENT '遗迹描述',
    images JSON COMMENT '图片信息',
    latitude DECIMAL(10, 8) COMMENT '纬度',
    longitude DECIMAL(11, 8) COMMENT '经度',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    created_by INT COMMENT '创建者ID',
    FOREIGN KEY (created_by) REFERENCES users(id),
    INDEX idx_name (name),
    INDEX idx_dynasty (dynasty),
    INDEX idx_created_by (created_by),
    FULLTEXT idx_description (description)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='历史遗迹信息表';

-- 会话记录表
CREATE TABLE IF NOT EXISTS chat_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '会话ID',
    user_id INT NOT NULL COMMENT '用户ID',
    ragflow_session_id VARCHAR(100) COMMENT 'RAGFlow会话ID',
    title VARCHAR(200) DEFAULT '新对话' COMMENT '会话标题',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (user_id) REFERENCES users(id),
    INDEX idx_user_id (user_id),
    INDEX idx_ragflow_session_id (ragflow_session_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='聊天会话记录表';

-- 对话历史表
CREATE TABLE IF NOT EXISTS chat_messages (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '消息ID',
    session_id INT NOT NULL COMMENT '会话ID',
    role ENUM('user', 'assistant') NOT NULL COMMENT '消息角色',
    content TEXT NOT NULL COMMENT '消息内容',
    references JSON COMMENT '参考资料信息',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (session_id) REFERENCES chat_sessions(id),
    INDEX idx_session_id (session_id),
    INDEX idx_role (role),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='聊天消息历史表';

-- 插入默认管理员账户
INSERT INTO users (username, password_hash, role, email) VALUES 
('root', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'admin', 'admin@heritage.com')
ON DUPLICATE KEY UPDATE 
username = VALUES(username);

-- 插入一些示例遗迹数据
INSERT INTO heritage_sites (name, address, dynasty, description, images, latitude, longitude, created_by) VALUES 
('故宫博物院', '北京市东城区景山前街4号', '明清', '故宫博物院是中国明清两代的皇家宫殿，旧称紫禁城，位于北京中轴线的中心。是中国古代宫廷建筑之精华，无与伦比的建筑杰作。', '["palace1.jpg", "palace2.jpg"]', 39.9163, 116.3972, 1),
('秦始皇兵马俑博物馆', '陕西省西安市临潼区秦始皇陵以东1.5公里处', '秦', '兵马俑是古代墓葬雕塑的一个类别，制成兵马形状用作殉葬的物品，位于今西安市临潼区秦始皇陵以东1.5千米处的兵马俑坑内。', '["terracotta1.jpg", "terracotta2.jpg"]', 34.3848, 109.2734, 1),
('长城', '中国北方地区', '秦汉明', '长城是中国古代的军事防御工程，是一道高大、坚固而连绵不断的长垣，用以限隔敌骑的行动。', '["greatwall1.jpg", "greatwall2.jpg"]', 40.4319, 116.5704, 1)
ON DUPLICATE KEY UPDATE 
name = VALUES(name);

-- 创建索引优化查询性能
CREATE INDEX IF NOT EXISTS idx_heritage_location ON heritage_sites(latitude, longitude);
CREATE INDEX IF NOT EXISTS idx_chat_session_user_time ON chat_sessions(user_id, created_at);
CREATE INDEX IF NOT EXISTS idx_chat_message_session_time ON chat_messages(session_id, created_at); 