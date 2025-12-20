-- 创建unicom数据库
CREATE DATABASE IF NOT EXISTS unicom CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 使用unicom数据库
USE unicom;

-- 创建sys_user表
CREATE TABLE IF NOT EXISTS sys_user (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    avatar VARCHAR(255) DEFAULT 'default.jpg',
    email VARCHAR(100),
    phonenumber VARCHAR(20),
    login_date DATE,
    status CHAR(1) DEFAULT '1' COMMENT '用户状态（0停用 1正常）',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    remark VARCHAR(500)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户信息表';

-- 插入测试数据
INSERT INTO sys_user (id, username, password, avatar, email, phonenumber, login_date, status, create_time, update_time, remark) VALUES
(1, 'python222', '123456', '20240906202303.jpg', 'caofeng2014@126.com', '18862857104', '2024-08-08', '1', '2024-08-08', '2024-08-08', '超级管理员'),
(3, 'testuser1', '123456', '20240808230603.jpg', 'caofeng2014@126.com', '18862857104', '2024-08-08', '0', '2024-08-08', '2024-08-14', '测试用户'),
(14, '666', '123456', 'default.jpg', 'caofeng2014@126.com', '18862857104', NULL, '1', '2024-08-13', NULL, '33'),
(15, 'jack', '123456', 'default.jpg', 'caofeng2014@126.com', '18862857104', NULL, '1', '2024-08-13', '2024-09-06', '禁用用户测试4'),
(16, '12323232', '123456', 'default.jpg', '1@126.com', '18862857104', NULL, '1', '2024-08-18', '2024-08-18', '115'),
(17, 'marry', '123456', 'default.jpg', NULL, NULL, NULL, '1', '2024-09-05', '2024-09-05', '555');

-- 查询验证数据
SELECT * FROM sys_user; 