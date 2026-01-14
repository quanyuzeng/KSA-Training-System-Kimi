-- KSA Training System 数据库初始化脚本

-- 创建数据库（如果不存在）
CREATE DATABASE IF NOT EXISTS ksa_training;

-- 切换到新创建的数据库
\c ksa_training;

-- 设置编码
SET client_encoding = 'UTF8';

-- 创建扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 创建超级用户（如果还不存在）
DO
$do$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles
      WHERE  rolname = 'ksa_user') THEN

      CREATE ROLE ksa_user LOGIN PASSWORD 'ksa_password';
   END IF;
END
$do$;

-- 授予权限
GRANT ALL PRIVILEGES ON DATABASE ksa_training TO ksa_user;
GRANT ALL PRIVILEGES ON SCHEMA public TO ksa_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO ksa_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO ksa_user;

-- 创建初始数据
-- 这里可以添加一些初始数据，如超级管理员等

-- 完成
SELECT '数据库初始化完成' AS message;
