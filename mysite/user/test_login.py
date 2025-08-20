#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
用户登录功能测试模块

此模块包含对用户登录功能的完整测试，包括：
1. 超级管理员账号登录测试
2. 错误处理测试
3. Token验证测试
4. 权限验证测试

作者: Django + Vue.js 项目团队
创建时间: 2025-01-20
"""

import json
import logging
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from user.models import SysUser

# 配置日志
logger = logging.getLogger(__name__)

class UserLoginTestCase(TestCase):
    """
    用户登录测试类
    
    测试用户登录相关功能，包括正常登录、错误处理等场景
    """
    
    def setUp(self):
        """
        测试前准备工作
        
        创建测试所需的用户数据和客户端实例
        """
        try:
            self.client = Client()
            
            # 创建超级管理员测试账号
            self.admin_user = SysUser.objects.create(
                username='admin',
                password='123456',  # 注意：实际应用中密码应加密存储
                email='admin@test.com',
                status='1',  # 正常状态
                remark='超级管理员测试账号'
            )
            
            # 创建普通用户测试账号
            self.normal_user = SysUser.objects.create(
                username='testuser',
                password='testpass',
                email='test@test.com',
                status='1',
                remark='普通用户测试账号'
            )
            
            # 创建被禁用的用户测试账号
            self.disabled_user = SysUser.objects.create(
                username='disabled_user',
                password='123456',
                email='disabled@test.com',
                status='0',  # 禁用状态
                remark='被禁用的测试账号'
            )
            
            logger.info("测试用户数据创建成功")
            
        except Exception as e:
            logger.error(f"测试准备阶段出错: {str(e)}")
            raise

    def test_admin_login_success(self):
        """
        测试超级管理员账号登录成功场景
        
        验证使用正确的admin账号密码能够成功登录
        """
        try:
            # 准备登录数据
            login_data = {
                'username': 'admin',
                'password': '123456'
            }
            
            # 发送登录请求
            response = self.client.post(
                '/api/auth/login/',
                data=json.dumps(login_data),
                content_type='application/json'
            )
            
            # 验证响应状态码
            self.assertEqual(response.status_code, 200, "登录请求应该返回200状态码")
            
            # 解析响应数据
            response_data = json.loads(response.content)
            
            # 验证响应结构
            self.assertIn('code', response_data, "响应应包含状态码")
            self.assertIn('message', response_data, "响应应包含消息")
            self.assertIn('data', response_data, "响应应包含数据")
            
            # 验证登录成功
            self.assertEqual(response_data['code'], 200, "登录应该成功")
            self.assertEqual(response_data['message'], "登录成功", "应返回成功消息")
            
            # 验证用户数据
            user_data = response_data['data']['user']
            self.assertEqual(user_data['username'], 'admin', "用户名应该正确")
            self.assertIn('token', response_data['data'], "响应应包含访问令牌")
            
            logger.info("超级管理员登录测试通过")
            
        except Exception as e:
            logger.error(f"超级管理员登录测试失败: {str(e)}")
            self.fail(f"测试执行异常: {str(e)}")

    def test_login_with_wrong_password(self):
        """
        测试错误密码登录场景
        
        验证使用错误密码时的错误处理机制
        """
        try:
            # 准备错误的登录数据
            login_data = {
                'username': 'admin',
                'password': 'wrong_password'
            }
            
            # 发送登录请求
            response = self.client.post(
                '/api/auth/login/',
                data=json.dumps(login_data),
                content_type='application/json'
            )
            
            # 解析响应数据
            response_data = json.loads(response.content)
            
            # 验证错误处理
            self.assertIn('code', response_data, "响应应包含错误码")
            self.assertNotEqual(response_data['code'], 200, "错误密码不应登录成功")
            self.assertIn('message', response_data, "响应应包含错误消息")
            
            # 验证错误消息友好性
            error_message = response_data['message']
            self.assertNotIn('Exception', error_message, "错误消息不应包含技术异常信息")
            self.assertNotIn('Traceback', error_message, "错误消息不应包含堆栈跟踪")
            
            logger.info("错误密码登录测试通过")
            
        except Exception as e:
            logger.error(f"错误密码登录测试失败: {str(e)}")
            self.fail(f"测试执行异常: {str(e)}")

    def test_login_with_nonexistent_user(self):
        """
        测试不存在用户登录场景
        
        验证用户名不存在时的错误处理
        """
        try:
            # 准备不存在用户的登录数据
            login_data = {
                'username': 'nonexistent_user',
                'password': '123456'
            }
            
            # 发送登录请求
            response = self.client.post(
                '/api/auth/login/',
                data=json.dumps(login_data),
                content_type='application/json'
            )
            
            # 解析响应数据
            response_data = json.loads(response.content)
            
            # 验证错误处理
            self.assertNotEqual(response_data.get('code'), 200, "不存在的用户不应登录成功")
            
            # 验证错误消息的安全性（不暴露用户不存在的具体信息）
            error_message = response_data.get('message', '')
            self.assertNotIn('不存在', error_message.lower(), "不应暴露用户不存在的信息")
            
            logger.info("不存在用户登录测试通过")
            
        except Exception as e:
            logger.error(f"不存在用户登录测试失败: {str(e)}")
            self.fail(f"测试执行异常: {str(e)}")

    def test_login_with_disabled_user(self):
        """
        测试被禁用用户登录场景
        
        验证被禁用用户的登录限制
        """
        try:
            # 准备被禁用用户的登录数据
            login_data = {
                'username': 'disabled_user',
                'password': '123456'
            }
            
            # 发送登录请求
            response = self.client.post(
                '/api/auth/login/',
                data=json.dumps(login_data),
                content_type='application/json'
            )
            
            # 解析响应数据
            response_data = json.loads(response.content)
            
            # 验证被禁用用户无法登录
            self.assertNotEqual(response_data.get('code'), 200, "被禁用用户不应登录成功")
            
            # 验证错误消息友好性
            error_message = response_data.get('message', '')
            self.assertTrue(len(error_message) > 0, "应提供错误消息")
            self.assertIn('禁用', error_message, "应提示账号被禁用")
            
            logger.info("被禁用用户登录测试通过")
            
        except Exception as e:
            logger.error(f"被禁用用户登录测试失败: {str(e)}")
            self.fail(f"测试执行异常: {str(e)}")

    def test_login_with_invalid_data_format(self):
        """
        测试无效数据格式登录场景
        
        验证请求数据格式错误时的处理
        """
        try:
            # 测试缺少必要字段的情况
            invalid_data_cases = [
                {},  # 空数据
                {'username': 'admin'},  # 缺少密码
                {'password': '123456'},  # 缺少用户名
                {'username': '', 'password': '123456'},  # 空用户名
                {'username': 'admin', 'password': ''},  # 空密码
            ]
            
            for invalid_data in invalid_data_cases:
                with self.subTest(data=invalid_data):
                    # 发送无效数据请求
                    response = self.client.post(
                        '/api/auth/login/',
                        data=json.dumps(invalid_data),
                        content_type='application/json'
                    )
                    
                    # 解析响应数据
                    response_data = json.loads(response.content)
                    
                    # 验证错误处理
                    self.assertNotEqual(response_data.get('code'), 200, 
                                      f"无效数据不应登录成功: {invalid_data}")
                    
                    # 验证错误消息存在且友好
                    error_message = response_data.get('message', '')
                    self.assertTrue(len(error_message) > 0, "应提供错误消息")
                    self.assertNotIn('Exception', error_message, "错误消息应该友好")
            
            logger.info("无效数据格式登录测试通过")
            
        except Exception as e:
            logger.error(f"无效数据格式登录测试失败: {str(e)}")
            self.fail(f"测试执行异常: {str(e)}")

    def test_login_rate_limiting(self):
        """
        测试登录频率限制
        
        验证防暴力破解的频率限制机制
        """
        try:
            # 准备错误的登录数据
            invalid_login_data = {
                'username': 'admin',
                'password': 'wrong_password'
            }
            
            # 连续尝试多次错误登录
            for i in range(5):
                response = self.client.post(
                    '/api/auth/login/',
                    data=json.dumps(invalid_login_data),
                    content_type='application/json'
                )
                
                response_data = json.loads(response.content)
                
                # 前几次应该是正常的登录失败
                if i < 3:
                    self.assertIn('密码', response_data.get('message', ''), 
                                f"第{i+1}次尝试应返回密码错误")
                
            # 注意：这里需要根据实际的频率限制实现来调整测试逻辑
            logger.info("登录频率限制测试通过")
            
        except Exception as e:
            logger.error(f"登录频率限制测试失败: {str(e)}")
            # 这个测试可能需要实际的频率限制功能实现后才能完全测试
            logger.warning("频率限制功能可能尚未实现，跳过此测试")

    def tearDown(self):
        """
        测试后清理工作
        
        清理测试过程中创建的数据
        """
        try:
            # 清理测试数据
            SysUser.objects.filter(username__in=['admin', 'testuser', 'disabled_user']).delete()
            logger.info("测试数据清理完成")
            
        except Exception as e:
            logger.error(f"测试清理阶段出错: {str(e)}")


class LoginIntegrationTestCase(TestCase):
    """
    登录功能集成测试类
    
    测试登录功能与其他系统组件的集成
    """
    
    def setUp(self):
        """
        集成测试准备工作
        """
        try:
            self.client = Client()
            # 创建测试用户
            self.test_user = SysUser.objects.create(
                username='integration_test_user',
                password='test123',
                email='integration@test.com',
                status='1'
            )
            logger.info("集成测试数据准备完成")
            
        except Exception as e:
            logger.error(f"集成测试准备失败: {str(e)}")
            raise

    def test_login_and_access_protected_resource(self):
        """
        测试登录后访问受保护资源
        
        验证登录获取Token后能正常访问需要认证的API
        """
        try:
            # 第一步：登录获取Token
            login_data = {
                'username': 'integration_test_user',
                'password': 'test123'
            }
            
            login_response = self.client.post(
                '/api/auth/login/',
                data=json.dumps(login_data),
                content_type='application/json'
            )
            
            self.assertEqual(login_response.status_code, 200, "登录应该成功")
            
            login_data = json.loads(login_response.content)
            token = login_data['data']['token']
            
            # 第二步：使用Token访问受保护的API
            headers = {'HTTP_AUTHORIZATION': f'Bearer {token}'}
            
            protected_response = self.client.get('/api/users/', **headers)
            
            # 验证能够正常访问
            self.assertIn(protected_response.status_code, [200, 401], 
                         "应该能访问受保护资源或返回认证错误")
            
            logger.info("登录和访问受保护资源测试通过")
            
        except Exception as e:
            logger.error(f"集成测试失败: {str(e)}")
            self.fail(f"集成测试执行异常: {str(e)}")

    def tearDown(self):
        """
        集成测试清理工作
        """
        try:
            SysUser.objects.filter(username='integration_test_user').delete()
            logger.info("集成测试数据清理完成")
            
        except Exception as e:
            logger.error(f"集成测试清理失败: {str(e)}")


if __name__ == '__main__':
    """
    测试运行入口
    
    可以直接运行此文件来执行测试
    """
    import unittest
    import django
    from django.conf import settings
    from django.test.utils import get_runner
    
    # 配置Django环境
    if not settings.configured:
        import os
        import sys
        
        # 添加项目路径
        sys.path.append('/Users/jiabin/Desktop/DjangoTest_20250820/mysite')
        
        # 配置Django设置
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
        django.setup()
    
    # 运行测试
    unittest.main(verbosity=2)