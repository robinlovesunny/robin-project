#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
超级管理员账号验证脚本

此脚本用于验证超级管理员账号是否能正常登录系统。
包含完整的错误处理和用户友好的提示信息。

使用方法:
    python3 verify_admin_login.py

作者: Django + Vue.js 项目团队
创建时间: 2025-01-20
"""

import sys
import json
import requests
import logging
from typing import Dict, Optional, Tuple

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('admin_login_verification.log', encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)


class LoginVerifier:
    """
    登录验证器类
    
    提供用户登录验证功能，包含完整的错误处理机制
    """
    
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        """
        初始化登录验证器
        
        Args:
            base_url (str): Django后端服务的基础URL
        """
        self.base_url = base_url.rstrip('/')
        self.login_endpoint = f"{self.base_url}/api/auth/login/"
        self.session = requests.Session()
        
        # 设置请求超时时间
        self.timeout = 30
        
        logger.info(f"登录验证器初始化完成，目标服务: {self.base_url}")

    def check_server_availability(self) -> Tuple[bool, str]:
        """
        检查服务器可用性
        
        Returns:
            Tuple[bool, str]: (是否可用, 状态信息)
        """
        try:
            logger.info("正在检查Django服务器可用性...")
            
            # 尝试访问根路径
            response = self.session.get(self.base_url, timeout=self.timeout)
            
            if response.status_code == 200:
                return True, "Django服务器运行正常"
            elif response.status_code == 404:
                return True, "Django服务器运行正常（根路径404为正常情况）"
            else:
                return False, f"服务器响应异常，状态码: {response.status_code}"
                
        except requests.exceptions.ConnectionError:
            error_msg = "无法连接到Django服务器，请确认：\n" \
                       "1. Django服务是否已启动\n" \
                       "2. 服务地址是否正确 (默认: http://127.0.0.1:8000)\n" \
                       "3. 防火墙是否阻止了连接"
            return False, error_msg
            
        except requests.exceptions.Timeout:
            error_msg = f"连接超时({self.timeout}秒)，服务器可能响应缓慢"
            return False, error_msg
            
        except Exception as e:
            error_msg = f"检查服务器可用性时发生未知错误: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return False, error_msg

    def verify_admin_login(self, username: str = "admin", password: str = "123456") -> Dict:
        """
        验证管理员账号登录
        
        Args:
            username (str): 用户名，默认为 admin
            password (str): 密码，默认为 123456
            
        Returns:
            Dict: 验证结果，包含success, message, data等字段
        """
        try:
            logger.info(f"开始验证管理员账号登录: {username}")
            
            # 准备登录数据
            login_data = {
                "username": username,
                "password": password
            }
            
            # 设置请求头
            headers = {
                "Content-Type": "application/json",
                "User-Agent": "AdminLoginVerifier/1.0"
            }
            
            # 发送登录请求
            logger.info("正在发送登录请求...")
            response = self.session.post(
                self.login_endpoint,
                data=json.dumps(login_data),
                headers=headers,
                timeout=self.timeout
            )
            
            # 解析响应
            try:
                response_data = response.json()
            except json.JSONDecodeError as e:
                logger.error(f"响应解析失败: {str(e)}")
                return {
                    "success": False,
                    "message": "服务器响应格式错误，可能是Django配置问题",
                    "details": f"HTTP状态码: {response.status_code}",
                    "raw_response": response.text[:500]  # 只保留前500字符
                }
            
            # 分析登录结果
            return self._analyze_login_response(response, response_data)
            
        except requests.exceptions.ConnectionError:
            error_msg = "登录请求连接失败，请确认Django服务正在运行"
            logger.error(error_msg)
            return {
                "success": False,
                "message": error_msg,
                "suggestion": "请运行 'python manage.py runserver 127.0.0.1:8000' 启动Django服务"
            }
            
        except requests.exceptions.Timeout:
            error_msg = f"登录请求超时({self.timeout}秒)"
            logger.error(error_msg)
            return {
                "success": False,
                "message": error_msg,
                "suggestion": "请检查网络连接或增加超时时间"
            }
            
        except Exception as e:
            error_msg = f"登录验证过程中发生未知错误: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return {
                "success": False,
                "message": "登录验证失败",
                "details": str(e),
                "suggestion": "请检查Django服务配置和日志文件"
            }

    def _analyze_login_response(self, response: requests.Response, data: Dict) -> Dict:
        """
        分析登录响应结果
        
        Args:
            response: HTTP响应对象
            data: 响应数据字典
            
        Returns:
            Dict: 分析结果
        """
        # HTTP状态码分析
        if response.status_code == 404:
            return {
                "success": False,
                "message": "登录接口不存在",
                "details": f"接口路径 {self.login_endpoint} 返回404",
                "suggestion": "请检查Django的URL配置和登录视图是否正确设置"
            }
        elif response.status_code == 405:
            return {
                "success": False,
                "message": "登录接口不支持POST请求",
                "details": "HTTP方法不允许",
                "suggestion": "请检查Django视图是否正确配置POST方法"
            }
        elif response.status_code == 500:
            return {
                "success": False,
                "message": "服务器内部错误",
                "details": "Django应用发生异常",
                "suggestion": "请检查Django服务器日志获取详细错误信息"
            }
        
        # 业务逻辑分析
        if isinstance(data, dict):
            # 检查是否为标准格式响应
            if "code" in data and "message" in data:
                if data.get("code") == 200:
                    # 登录成功
                    user_info = data.get("data", {}).get("user", {})
                    return {
                        "success": True,
                        "message": "管理员账号登录成功！",
                        "user_info": {
                            "用户名": user_info.get("username", "未知"),
                            "邮箱": user_info.get("email", "未设置"),
                            "状态": "正常" if user_info.get("status") == "1" else "异常"
                        },
                        "token": data.get("data", {}).get("token", "")[:20] + "..." if data.get("data", {}).get("token") else "无"
                    }
                else:
                    # 登录失败
                    return {
                        "success": False,
                        "message": f"登录失败: {data.get('message', '未知错误')}",
                        "error_code": data.get("code"),
                        "suggestion": self._get_login_error_suggestion(data.get("message", ""))
                    }
            else:
                # 非标准格式响应
                return {
                    "success": False,
                    "message": "服务器响应格式不符合预期",
                    "details": f"响应数据: {str(data)[:200]}",
                    "suggestion": "请检查Django登录视图的响应格式是否正确"
                }
        else:
            return {
                "success": False,
                "message": "服务器响应数据格式错误",
                "details": f"期望JSON格式，实际收到: {type(data).__name__}",
                "suggestion": "请检查Django视图是否正确返回JSON响应"
            }

    def _get_login_error_suggestion(self, error_message: str) -> str:
        """
        根据错误消息提供解决建议
        
        Args:
            error_message: 错误消息
            
        Returns:
            str: 解决建议
        """
        error_message_lower = error_message.lower()
        
        if "用户名" in error_message or "username" in error_message_lower:
            return "请检查用户名是否正确，默认为 'admin'"
        elif "密码" in error_message or "password" in error_message_lower:
            return "请检查密码是否正确，默认为 '123456'"
        elif "不存在" in error_message or "not found" in error_message_lower:
            return "请确认管理员账号已创建，可能需要导入初始数据"
        elif "禁用" in error_message or "disabled" in error_message_lower:
            return "账号已被禁用，请联系系统管理员或检查数据库中的用户状态"
        else:
            return "请检查Django服务日志获取更多错误信息"

    def print_verification_report(self, result: Dict) -> None:
        """
        打印验证报告
        
        Args:
            result: 验证结果
        """
        print("\n" + "="*60)
        print("🔐 管理员账号登录验证报告")
        print("="*60)
        
        if result["success"]:
            print("✅ 验证结果: 登录成功")
            print(f"📝 消息: {result['message']}")
            
            if "user_info" in result:
                print("\n👤 用户信息:")
                for key, value in result["user_info"].items():
                    print(f"   {key}: {value}")
            
            if "token" in result:
                print(f"\n🔑 访问令牌: {result['token']}")
                
        else:
            print("❌ 验证结果: 登录失败")
            print(f"📝 错误消息: {result['message']}")
            
            if "details" in result:
                print(f"🔍 详细信息: {result['details']}")
                
            if "suggestion" in result:
                print(f"💡 解决建议: {result['suggestion']}")
                
            if "error_code" in result:
                print(f"🔢 错误代码: {result['error_code']}")
        
        print("="*60)

    def run_full_verification(self) -> bool:
        """
        运行完整的验证流程
        
        Returns:
            bool: 整体验证是否成功
        """
        try:
            print("🚀 开始管理员账号验证...")
            
            # 第一步：检查服务器可用性
            print("\n📡 步骤1: 检查Django服务器状态...")
            server_available, server_message = self.check_server_availability()
            
            if not server_available:
                print(f"❌ 服务器检查失败: {server_message}")
                return False
            else:
                print(f"✅ {server_message}")
            
            # 第二步：验证管理员登录
            print("\n🔐 步骤2: 验证管理员账号登录...")
            result = self.verify_admin_login()
            
            # 第三步：打印报告
            self.print_verification_report(result)
            
            return result["success"]
            
        except KeyboardInterrupt:
            print("\n\n⚠️  用户中断了验证过程")
            return False
        except Exception as e:
            print(f"\n\n💥 验证过程中发生意外错误: {str(e)}")
            logger.error("完整验证过程异常", exc_info=True)
            return False


def main():
    """
    主函数入口
    """
    try:
        print("🌟 Django + Vue.js 管理系统 - 管理员账号验证工具")
        print("=" * 60)
        
        # 创建验证器实例
        verifier = LoginVerifier()
        
        # 运行验证
        success = verifier.run_full_verification()
        
        # 输出最终结果
        if success:
            print("\n🎉 验证完成！管理员账号可以正常使用。")
            print("💡 您现在可以使用以下账号登录前端系统：")
            print("   用户名: admin")
            print("   密码: 123456")
            print("   前端地址: http://localhost:8080")
        else:
            print("\n😞 验证失败！请根据上述建议解决问题后重试。")
            print("💡 常见解决方案：")
            print("   1. 确保Django服务已启动: python manage.py runserver")
            print("   2. 检查数据库连接是否正常")
            print("   3. 确认用户数据已导入")
            
        return 0 if success else 1
        
    except Exception as e:
        print(f"\n💥 程序执行失败: {str(e)}")
        logger.error("主程序异常", exc_info=True)
        return 1


if __name__ == "__main__":
    """
    脚本直接运行入口
    """
    exit_code = main()
    sys.exit(exit_code)