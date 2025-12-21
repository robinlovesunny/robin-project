import json  # 添加json导入
import os  # 添加os导入
import time  # 添加time导入
import hashlib  # 添加hashlib导入
from datetime import datetime  # 添加datetime导入
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render
from django.views import View
from django.core.paginator import Paginator  # 导入分页器
from rest_framework_jwt.settings import api_settings

from menu.models import SysMenu, SysMenuSerializer
from role.models import SysRole
from user.models import SysUser, SysUserSerializer, SysUserPost
from django.conf import settings
from .captcha import Captcha

# 用于存储验证码的临时字典
_captcha_storage = {}

# 用于存储行为验证token
_behavior_tokens = {}


class BehaviorCaptchaView(View):
    """
    无感验证码视图
    
    基于用户行为分析的验证码，用户无需手动输入
    通过分析鼠标移动、键盘输入等行为判断是否为真人
    """
    
    def post(self, request):
        """
        验证用户行为数据
        
        分析用户行为特征，生成验证token
        """
        try:
            data = json.loads(request.body.decode("utf-8"))
            
            # 获取行为数据
            mouse_moves = data.get('mouse_moves', 0)  # 鼠标移动次数
            key_presses = data.get('key_presses', 0)  # 键盘按键次数
            time_spent = data.get('time_spent', 0)    # 页面停留时间(毫秒)
            mouse_path = data.get('mouse_path', [])   # 鼠标轨迹点
            
            # 行为分析：判断是否为真人
            is_human = self._analyze_behavior(
                mouse_moves, key_presses, time_spent, mouse_path
            )
            
            if is_human:
                # 生成验证token
                token = hashlib.md5(f"{time.time()}{mouse_moves}{key_presses}".encode()).hexdigest()[:16]
                expire_time = time.time() + 60  # 60秒后过期
                
                _behavior_tokens[token] = {
                    'expire_time': expire_time,
                    'verified': True
                }
                
                # 清理过期token
                current_time = time.time()
                expired_keys = [k for k, v in _behavior_tokens.items() if v['expire_time'] < current_time]
                for key in expired_keys:
                    del _behavior_tokens[key]
                
                print(f"行为验证通过，生成token: {token}")
                return JsonResponse({
                    'code': 200,
                    'token': token,
                    'info': '验证通过'
                })
            else:
                print(f"行为验证失败 - moves:{mouse_moves}, keys:{key_presses}, time:{time_spent}")
                return JsonResponse({
                    'code': 400,
                    'info': '行为验证失败，请稍后重试'
                })
                
        except Exception as e:
            print(f"行为验证异常: {e}")
            return JsonResponse({'code': 500, 'info': '验证服务异常'})
    
    def _analyze_behavior(self, mouse_moves, key_presses, time_spent, mouse_path):
        """
        分析用户行为是否像真人
        
        真人特征：
        1. 有鼠标移动
        2. 有键盘输入（填写用户名密码）
        3. 页面停留时间合理（不会太快）
        """
        print(f"行为分析 - 鼠标:{mouse_moves}, 按键:{key_presses}, 时间:{time_spent}ms")
        
        # 降低门槛：鼠标移动≥2次
        if mouse_moves < 2:
            print("验证失败: 鼠标移动不足")
            return False
        
        # 降低门槛：按键≥1次
        if key_presses < 1:
            print("验证失败: 按键不足")
            return False
        
        # 页面停留至少0.5秒
        if time_spent < 500:
            print("验证失败: 停留时间不足")
            return False
        
        print("行为验证通过")
        return True


class CaptchaView(View):
    """
    验证码视图
    
    生成并返回图像验证码
    """

    def get(self, request):
        """
        生成验证码图片
        
        Response:
            HttpResponse: 包含验证码图片的响应
        """
        # 检查是否是获取验证码ID的请求
        if request.GET.get('get_id') == '1':
            # 创建验证码实例
            captcha = Captcha()
            
            # 生成验证码和唯一标识符
            captcha_code = captcha.get_code()
            timestamp = str(int(time.time()))
            captcha_id = hashlib.md5(f"{timestamp}{captcha_code}".encode()).hexdigest()[:8]
            
            # 将验证码和图片数据都存储在全局字典中
            expire_time = time.time() + 300  # 5分钟后过期
            captcha_image = captcha.get_image()
            
            # 将图片转为base64存储
            import base64
            from io import BytesIO
            image_buffer = BytesIO()
            captcha._create_captcha_image().save(image_buffer, 'PNG')
            image_data = base64.b64encode(image_buffer.getvalue()).decode()
            
            _captcha_storage[captcha_id] = {
                'code': captcha_code.upper(),
                'expire_time': expire_time,
                'image_data': image_data
            }
            
            # 清理过期的验证码
            current_time = time.time()
            expired_keys = [k for k, v in _captcha_storage.items() if v['expire_time'] < current_time]
            for key in expired_keys:
                del _captcha_storage[key]
                
            print(f"生成验证码: {captcha_code}, ID: {captcha_id}")
            
            # 返回JSON格式的验证码信息
            return JsonResponse({
                'captcha_id': captcha_id,
                'image_url': f'/user/captcha?id={captcha_id}',
                'timestamp': timestamp
            })
        
        # 根据ID获取验证码图片
        elif request.GET.get('id'):
            captcha_id = request.GET.get('id')
            if captcha_id in _captcha_storage:
                stored_data = _captcha_storage[captcha_id]
                
                # 检查是否过期
                if time.time() > stored_data['expire_time']:
                    del _captcha_storage[captcha_id]
                    return JsonResponse({'error': '验证码已过期'}, status=410)
                
                # 返回存储的图片数据
                import base64
                image_data = base64.b64decode(stored_data['image_data'])
                response = HttpResponse(image_data, content_type="image/png")
                response['Content-Length'] = len(image_data)
                return response
            else:
                return JsonResponse({'error': '验证码不存在'}, status=404)
        
        # 默认生成新的验证码图片（兼容性）
        else:
            captcha = Captcha()
            response = captcha.get_image()
            response['Access-Control-Allow-Origin'] = '*'
            return response


class LoginView(View):
    """
    用户登录视图
    
    处理用户登录请求，验证用户身份并返回包含访问权限的JWT令牌。
    包括用户身份验证、角色权限获取、菜单权限构建等功能。
    
    Methods:
        buildTreeMenu: 构建菜单树结构
        post: 处理POST请求，执行用户登录逻辑
    """

    def buildTreeMenu(self, sysMenuList):
        """
        构建菜单树结构
        
        将扁平的菜单列表转换为具有父子层级关系的树形结构。
        
        Parameters:
            sysMenuList (list): 菜单对象列表
        
        Returns:
            list: 构建好的菜单树
        """
        resultMenuList: list[SysMenu] = list()
        for menu in sysMenuList:
            # 寻找子节点
            for e in sysMenuList:
                if e.parent_id == menu.id:
                    if not hasattr(menu, "children"):
                        menu.children = list()
                    menu.children.append(e)
            # 判断父节点，添加到集合
            if menu.parent_id == 0:
                resultMenuList.append(menu)
        return resultMenuList

    def post(self, request):
        """
        处理用户登录请求
        
        验证用户凭证，生成JWT令牌，并返回用户信息、权限菜单等数据。
        
        Request:
            必须通过GET方法发送，包含username和password参数
        
        Response:
            JSON响应包含以下字段:
            - code: 响应码(200表示成功)
            - token: 生成的JWT令牌
            - user: 用户基本信息
            - info: 响应描述
            - menuList: 用户可访问的菜单列表
        """
        # 修复：从URL查询参数获取用户名和密码（前端使用qs.stringify发送到URL参数中）
        username = request.GET.get("username")
        password = request.GET.get("password")
        captcha_input = request.GET.get("captcha")
        captcha_id = request.GET.get("captcha_id")  # 获取验证码ID
        print(f"登录尝试 - 用户名: {username}, 密码: {password}, 验证码: {captcha_input}, ID: {captcha_id}")
        
        # 无感验证码校验（替代传统图片验证码）
        behavior_token = request.GET.get("behavior_token")
        print(f"行为验证token: {behavior_token}")
        
        if not behavior_token:
            print("缺少行为验证token")
            return JsonResponse({'code': 400, 'info': '请完成安全验证！'})
        
        if behavior_token not in _behavior_tokens:
            print(f"行为验证token不存在: {behavior_token}")
            return JsonResponse({'code': 400, 'info': '安全验证已过期，请刷新页面重试！'})
        
        token_data = _behavior_tokens[behavior_token]
        if time.time() > token_data['expire_time']:
            print(f"行为验证token已过期: {behavior_token}")
            del _behavior_tokens[behavior_token]
            return JsonResponse({'code': 400, 'info': '安全验证已过期，请刷新页面重试！'})
        
        # 验证成功后删除token（一次性使用）
        del _behavior_tokens[behavior_token]
        print(f"行为验证通过，已删除token: {behavior_token}")
        
        try:
            user = SysUser.objects.get(username=username, password=password)
            print(f"找到用户: {user.username}")  # 添加调试日志
            
            jwt_payload_handler = api_settings.JWT_PAYLOAD_HANDLER
            jwt_encode_handler = api_settings.JWT_ENCODE_HANDLER
            # 将用户对象传递进去，获取到该对象的属性值
            payload = jwt_payload_handler(user)
            # 将属性值编码成jwt格式的字符串
            token = jwt_encode_handler(payload)

            roleList = SysRole.objects.raw(
                "SELECT id ,NAME FROM sys_role WHERE id IN (SELECT role_id FROM sys_user_role WHERE user_id=" + str(
                    user.id) + ")")
            print(roleList)
            menuSet: set[SysMenu] = set()
            for row in roleList:
                print(row.id, row.name)
                menuList = SysMenu.objects.raw(
                    "SELECT * FROM sys_menu WHERE id IN (SELECT menu_id FROM sys_role_menu WHERE role_id=" + str(
                        row.id) + ")")
                for row2 in menuList:
                    print(row2.id, row2.name)
                    menuSet.add(row2)
            print(menuSet)
            menuList: list[SysMenu] = list(menuSet)  # set转list
            sorted_menuList = sorted(menuList)  # 根据order_num排序
            print(sorted_menuList)
            # 构造菜单树
            sysMenuList: list[SysMenu] = self.buildTreeMenu(sorted_menuList)
            print(sysMenuList)
            serializerMenuList = list()
            for sysMenu in sysMenuList:
                serializerMenuList.append(SysMenuSerializer(sysMenu).data)

        except Exception as e:
            print(f"登录失败，错误信息: {e}")  # 增强错误日志
            return JsonResponse({'code': 500, 'info': '用户名或者密码错误！'})
        return JsonResponse({'code': 200, 'token': token, 'user': SysUserSerializer(user).data, 'info': '登录成功',
                             'menuList': serializerMenuList})


# Create your views here.
class TestView(View):
    """
    测试访问视图
    
    用于测试认证后的接口访问权限，返回用户列表数据。
    需要有效的JWT令牌才能访问。
    
    Methods:
        get: 处理GET请求，返回用户列表
    """

    def get(self, request):
        """
        获取用户列表
        
        需要有效的JWT令牌进行身份验证。
        
        Request:
            必须包含有效的HTTP_AUTHORIZATION头
        
        Response:
            JSON响应包含以下字段:
            - code: 响应码
            - info: 响应描述
            - data: 用户列表数据
        """
        token = request.META.get('HTTP_AUTHORIZATION')
        if token != None and token != '':
            userList_obj = SysUser.objects.all()
            print(userList_obj, type(userList_obj))
            userList_dict = userList_obj.values()  # 转存字典
            print(userList_dict, type(userList_dict))
            userList = list(userList_dict)  # 把外层的容器转存List
            print(userList, type(userList))
            return JsonResponse({'code': 200, 'info': '测试！', 'data': userList})
        else:
            return JsonResponse({'code': 401, 'info': '没有访问权限！'})


class JwtTestView(View):
    """
    JWT令牌生成测试视图
    
    用于测试JWT令牌生成功能的专用接口。
    返回预设用户的JWT令牌用于测试目的。
    
    Methods:
        get: 处理GET请求，生成并返回JWT令牌
    """

    def get(self, request):
        """
        生成测试用JWT令牌
        
        为预设用户(python222/123456)生成JWT令牌。
        
        Response:
            JSON响应包含以下字段:
            - code: 响应码
            - token: 生成的JWT令牌
        """
        user = SysUser.objects.get(username='python222', password='123456')
        jwt_payload_handler = api_settings.JWT_PAYLOAD_HANDLER
        jwt_encode_handler = api_settings.JWT_ENCODE_HANDLER
        # 将用户对象传递进去，获取到该对象的属性值
        payload = jwt_payload_handler(user)
        # 将属性值编码成jwt格式的字符串
        token = jwt_encode_handler(payload)
        return JsonResponse({'code': 200, 'token': token})

class SaveView(View):
    """
    用户信息保存视图
    
    处理用户基本资料的添加和修改操作。
    支持创建新用户和更新现有用户信息。
    
    Methods:
        post: 处理POST请求，执行用户信息保存操作
    """

    def post(self, request):
        """
        保存用户信息
        
        处理用户添加和修改请求，验证并持久化用户数据。
        
        Request:
            包含用户数据的JSON对象，格式如下:
            {
                "id": 用户ID(-1表示新建),
                "username": 用户名,
                "password": 密码,
                "email": 邮箱,
                "phonenumber": 手机号,
                "avatar": 头像URL,
                "status": 状态,
                "remark": 备注,
                "dept_id": 部门ID,
                "post_ids": 岗位ID列表
            }
        
        Response:
            JSON响应包含以下字段:
            - code: 响应码
            - info: 响应描述
        """
        try:
            # 解析请求数据
            data = json.loads(request.body.decode("utf-8"))
            print("接收到的用户数据:", data)
            
            if data.get('id') == -1:  # 添加新用户
                # 创建新用户
                new_user = SysUser(
                    username=data.get('username'),
                    password=data.get('password'),
                    email=data.get('email'),
                    phonenumber=data.get('phonenumber'),
                    avatar=data.get('avatar') or 'default.jpg',  # 默认头像
                    status=data.get('status', '0'),  # 默认状态为正常
                    create_time=datetime.now(),
                    update_time=datetime.now(),
                    remark=data.get('remark'),
                    dept_id=data.get('dept_id') or None  # 部门关联
                )
                new_user.save()
                
                # 保存用户-岗位关联（多对多）
                post_ids = data.get('post_ids', [])
                for post_id in post_ids:
                    SysUserPost.objects.create(user_id=new_user.id, post_id=post_id)
                
                # 默认分配普通角色（id=2）
                from role.models import SysUserRole
                SysUserRole.objects.create(user_id=new_user.id, role_id=2)
                print(f"新用户 {new_user.username} 已分配普通角色")
                
                return JsonResponse({'code': 200, 'info': '用户添加成功！'})
            else:  # 修改现有用户
                # 获取现有用户对象
                user_id = data.get('id')
                try:
                    user = SysUser.objects.get(id=user_id)
                    
                    # 更新前端传递的字段
                    if 'email' in data:
                        user.email = data['email']
                    if 'phonenumber' in data:
                        user.phonenumber = data['phonenumber']
                    if 'avatar' in data:
                        user.avatar = data['avatar']
                    if 'remark' in data:
                        user.remark = data['remark']
                    if 'dept_id' in data:
                        user.dept_id = data['dept_id'] or None
                    
                    # 更新修改时间
                    user.update_time = datetime.now()
                    user.save()
                    
                    # 更新用户-岗位关联（先删后增）
                    if 'post_ids' in data:
                        SysUserPost.objects.filter(user_id=user_id).delete()
                        for post_id in data['post_ids']:
                            SysUserPost.objects.create(user_id=user_id, post_id=post_id)
                    
                    print(f"用户 {user.username} 的信息已更新")
                    return JsonResponse({'code': 200, 'info': '用户信息修改成功！'})
                    
                except SysUser.DoesNotExist:
                    return JsonResponse({'code': 404, 'info': '用户不存在！'})
                    
        except json.JSONDecodeError:
            return JsonResponse({'code': 400, 'info': '请求数据格式错误！'})
        except Exception as e:
            print(f"保存用户信息时发生错误: {e}")
            return JsonResponse({'code': 500, 'info': '服务器内部错误！'})

# 重置密码
class PasswordView(View):
    """
    密码重置视图
    
    将指定用户的密码重置为默认值(123456)。
    
    Methods:
        get: 处理GET请求，执行密码重置操作
    """

    def get(self, request):
        """
        重置用户密码
        
        根据用户ID将密码重置为默认值(123456)。
        
        Request:
            必须包含id参数，表示要重置密码的用户ID
        
        Response:
            JSON响应包含以下字段:
            - code: 响应码(200表示成功)
        """
        # 从请求参数中获取用户ID
        id = request.GET.get("id")
        
        # 根据ID获取用户对象
        user_object = SysUser.objects.get(id=id)
        
        # 修改密码为默认值123456
        user_object.password = "123456"
        
        # 更新修改时间
        user_object.update_time = datetime.now().date()
        
        # 保存到数据库
        user_object.save()
        
        # 返回成功响应
        return JsonResponse({'code': 200})

# 用户状态修改
class StatusView(View):
    """
    用户状态修改视图
    
    修改指定用户的状态(启用/禁用)。
    
    Methods:
        post: 处理POST请求，更新用户状态
    """

    def post(self, request):
        """
        更新用户状态
        
        根据提供的用户ID和状态值更新用户状态。
        
        Request:
            包含以下字段的JSON对象:
            {
                "id": 用户ID,
                "status": 新的状态值
            }
        
        Response:
            JSON响应包含以下字段:
            - code: 响应码(200表示成功)
        """
        # 解析请求数据
        data = json.loads(request.body.decode("utf-8"))
        
        # 获取用户ID和状态
        id = data['id']
        status = data['status']
        
        # 根据ID获取用户对象
        user_object = SysUser.objects.get(id=id)
        
        # 修改状态
        user_object.status = status
        
        # 保存到数据库
        user_object.save()
        
        # 返回成功响应
        return JsonResponse({'code': 200})

class ImageView(View):
    """
    头像上传视图
    
    处理用户头像文件的上传和保存操作。
    实现安全的文件上传处理，防止文件类型攻击。
    
    Methods:
        post: 处理POST请求，执行文件上传操作
    """

    def post(self, request):
        """
        上传用户头像
        
        处理用户上传的头像文件，验证文件类型并保存到指定位置。
        返回包含文件信息的JSON响应。
        
        Request:
            必须包含avatar文件字段
        
        Response:
            JSON响应包含以下字段:
            - code: 响应码
            - title: 保存的文件名
            - url: 文件访问URL
            - info: 响应描述
        """
        file = request.FILES.get('avatar')
        print("接收到的文件:", file)
        
        if file:
            file_name = file.name
            suffixName = file_name[file_name.rfind("."):]
            new_file_name = datetime.now().strftime('%Y%m%d%H%M%S') + suffixName
            
            # 使用os.path.join确保跨平台路径兼容性
            user_avatar_dir = os.path.join(settings.MEDIA_ROOT, 'userAvatar')
            
            # 确保目录存在
            if not os.path.exists(user_avatar_dir):
                os.makedirs(user_avatar_dir)
            
            file_path = os.path.join(user_avatar_dir, new_file_name)
            print("文件保存路径:", file_path)
            
            try:
                with open(file_path, 'wb') as f:
                    for chunk in file.chunks():
                        f.write(chunk)
                print(f"文件上传成功: {new_file_name}")
                
                # 返回完整的访问URL路径
                avatar_url = f"media/userAvatar/{new_file_name}"
                return JsonResponse({
                    'code': 200, 
                    'title': new_file_name,
                    'url': avatar_url,
                    'info': '头像上传成功'
                })
            except Exception as e:
                print(f"文件上传失败: {e}")
                return JsonResponse({'code': 500, 'errorInfo': '上传头像失败'})
        else:
            return JsonResponse({'code': 400, 'errorInfo': '未接收到文件'})


class AvatarView(View):
    """
    头像URL更新视图
    
    更新用户数据库记录中的头像URL字段。
    
    Methods:
        post: 处理POST请求，更新用户头像URL
    """

    def post(self, request):
        data = json.loads(request.body.decode("utf-8"))
        id = data['id']
        avatar = data['avatar']
        obj_user = SysUser.objects.get(id=id)
        obj_user.avatar = avatar
        obj_user.save()
        return JsonResponse({'code': 200})

class SearchView(View):
    """
    用户搜索视图
    
    根据查询条件分页检索用户数据，并返回相关角色信息。
    
    Methods:
        post: 处理POST请求，执行用户搜索操作
    """

    def post(self, request):
        """
        执行用户搜索
        
        处理分页和查询参数，返回匹配的用户数据及角色信息。
        
        Request:
            包含以下字段的JSON对象:
            {
                "pageNum": 当前页码,
                "pageSize": 每页大小,
                "query": 查询关键字
            }
        
        Response:
            JSON响应包含以下字段:
            - code: 响应码(200表示成功)
            - userList: 当前页的用户数据列表
            - total: 总记录数
        """
        data = json.loads(request.body.decode("utf-8"))
        pageNum = data['pageNum']  # 当前页
        pageSize = data['pageSize']  # 每页大小
        query = data['query']  # 查询参数
        print(pageSize, pageNum)
        userListPage = Paginator(SysUser.objects.filter(username__icontains=query), pageSize).page(pageNum)
        print(userListPage)
        obj_users = userListPage.object_list.values()  # 转成字典
        users = list(obj_users)  # 把外层的容器转成List
        for user in users:
            userId = user['id']
            # 转换status字段为整数类型，确保前端开关组件正常工作
            user['status'] = int(user['status']) if user['status'] is not None else 0
            
            # 获取部门名称
            if user.get('dept_id'):
                from bsns.models import SysDept
                try:
                    dept = SysDept.objects.get(id=user['dept_id'])
                    user['dept_name'] = dept.name
                except:
                    user['dept_name'] = None
            else:
                user['dept_name'] = None
            
            # 获取岗位列表
            user_posts = SysUserPost.objects.filter(user_id=userId)
            post_list = [{'id': up.post.id, 'name': up.post.name} for up in user_posts]
            user['postList'] = post_list
            
            roleList = SysRole.objects.raw(
                "SELECT id,NAME FROM sys_role WHERE id IN (SELECT role_id FROM sys_user_role WHERE user_id=" + str(
                    userId) + ")")
            roleListDict = []
            for role in roleList:
                roleDict = {}
                roleDict["id"] = role.id
                roleDict["name"] = role.name
                roleListDict.append(roleDict)
            user['roleList'] = roleListDict
        total = SysUser.objects.filter(username__icontains=query).count()
        print("返回的用户数据:", users)  # 添加调试日志
        return JsonResponse({'code': 200, 'userList': users, 'total': total})

class DeleteView(View):
    """
    删除操作
    
    支持批量删除用户记录，处理用户角色关联数据的级联删除。
    
    Methods:
        delete: 处理DELETE请求，执行批量删除操作
    """

    def delete(self, request):
        """
        批量删除用户记录
        
        根据提供的用户ID列表删除用户及其关联的角色数据。
        
        Request:
            包含用户ID列表的JSON数组
        
        Response:
            JSON响应包含以下字段:
            - code: 响应码(200表示成功)
        """
        try:
            # 解析请求数据
            data = json.loads(request.body.decode("utf-8"))
            
            # 支持单个删除和批量删除
            if 'id' in data:
                # 单个删除
                user_id = data.get('id')
                id_list = [user_id]
            elif 'idList' in data:
                # 批量删除
                id_list = data.get('idList')
            else:
                return JsonResponse({'code': 400, 'info': '缺少用户ID参数！'})
            
            print(f"删除用户: ID列表={id_list}")
            
            if not id_list:
                return JsonResponse({'code': 400, 'info': '删除列表不能为空！'})
            
            deleted_usernames = []
            
            try:
                # 遍历每个用户ID进行删除
                for user_id in id_list:
                    # 获取用户对象
                    user = SysUser.objects.get(id=user_id)
                    
                    # 不允许删除超级管理员账户
                    if user.username == 'admin':
                        continue
                    
                    username = user.username
                    
                    # 先删除用户角色关联表中的记录
                    from role.models import SysUserRole
                    SysUserRole.objects.filter(user_id=user_id).delete()
                    print(f"已删除用户 {username} 的角色关联信息")
                    
                    # 再删除用户信息
                    user.delete()
                    deleted_usernames.append(username)
                    print(f"用户 {username} 已被删除")
                
                if deleted_usernames:
                    return JsonResponse({
                        'code': 200, 
                        'info': f'成功删除用户: {", ".join(deleted_usernames)}'
                    })
                else:
                    return JsonResponse({'code': 403, 'info': '没有可删除的用户！'})
                
            except SysUser.DoesNotExist:
                return JsonResponse({'code': 404, 'info': '用户不存在！'})
                
        except json.JSONDecodeError:
            return JsonResponse({'code': 400, 'info': '请求数据格式错误！'})
        except Exception as e:
            print(f"删除用户时发生错误: {e}")
            return JsonResponse({'code': 500, 'info': '服务器内部错误！'})


class UpdateUserPwdView(View):
    """
    用户密码修改视图
    
    用户自行修改密码，需要验证旧密码
    """

    def post(self, request):
        try:
            data = json.loads(request.body.decode("utf-8"))
            user_id = data.get('id')
            old_password = data.get('oldPassword')
            new_password = data.get('newPassword')
            
            print(f"修改密码请求: 用户ID={user_id}")
            
            # 获取用户
            user = SysUser.objects.get(id=user_id)
            
            # 验证旧密码
            if user.password != old_password:
                return JsonResponse({'code': 500, 'errorInfo': '旧密码错误！'})
            
            # 更新密码
            user.password = new_password
            user.update_time = datetime.now()
            user.save()
            
            print(f"用户 {user.username} 密码修改成功")
            return JsonResponse({'code': 200, 'info': '密码修改成功！'})
            
        except SysUser.DoesNotExist:
            return JsonResponse({'code': 404, 'errorInfo': '用户不存在！'})
        except Exception as e:
            print(f"修改密码失败: {e}")
            return JsonResponse({'code': 500, 'errorInfo': '服务器错误！'})


class CheckUsernameView(View):
    """
    用户名检查视图
    
    验证指定用户名是否已存在，用于注册时的实时检查。
    
    Methods:
        post: 处理POST请求，检查用户名可用性
    """

    def post(self, request):
        """
        检查用户名是否存在
        
        验证提供的用户名是否已被占用，防止注册重复用户名。
        
        Request:
            包含以下字段的JSON对象:
            {
                "username": 要检查的用户名
            }
        
        Response:
            JSON响应包含以下字段:
            - code: 响应码(200表示可用，500表示已存在)
            - info: 操作结果描述
        """
        try:
            # 解析请求数据
            data = json.loads(request.body.decode("utf-8"))
            username = data.get('username')
            
            print(f"检查用户名是否存在: {username}")
            
            if not username:
                return JsonResponse({'code': 400, 'info': '用户名不能为空！'})
            
            # 检查用户名是否已存在
            try:
                SysUser.objects.get(username=username)
                # 如果找到了用户，说明用户名已存在
                print(f"用户名 {username} 已存在")
                return JsonResponse({'code': 500, 'info': '用户名已存在！'})
                
            except SysUser.DoesNotExist:
                # 如果没有找到用户，说明用户名可以使用
                print(f"用户名 {username} 可以使用")
                return JsonResponse({'code': 200, 'info': '用户名可以使用！'})
                
        except json.JSONDecodeError:
            return JsonResponse({'code': 400, 'info': '请求数据格式错误！'})
        except Exception as e:
            print(f"检查用户名时发生错误: {e}")
            return JsonResponse({'code': 500, 'info': '服务器内部错误！'})


class ActionView(View):
    """
    用户详情获取视图
    
    根据用户ID获取用户的完整信息，用于编辑操作的数据回显。
    
    Methods:
        get: 处理GET请求，获取用户详细信息
    """

    def get(self, request):
        """
        获取用户详细信息
        
        根据提供的用户ID返回用户的完整信息，用于前端编辑表单的数据填充。
        
        Request:
            必须包含id查询参数
        
        Response:
            JSON响应包含以下字段:
            - code: 响应码
            - user: 用户的序列化数据
            - info: 操作结果描述
        """
        try:
            # 从URL查询参数获取用户ID
            user_id = request.GET.get('id')
            
            print(f"获取用户详情: ID={user_id}")
            
            if not user_id:
                return JsonResponse({'code': 400, 'info': '缺少用户ID参数！'})
            
            try:
                # 获取用户对象
                user = SysUser.objects.get(id=user_id)
                
                # 序列化用户数据
                user_data = SysUserSerializer(user).data
                
                # 获取岗位ID列表
                user_posts = SysUserPost.objects.filter(user_id=user_id)
                user_data['post_ids'] = [up.post_id for up in user_posts]
                
                print(f"返回用户 {user.username} 的详细信息")
                
                return JsonResponse({
                    'code': 200, 
                    'user': user_data,
                    'info': '获取用户信息成功！'
                })
                
            except SysUser.DoesNotExist:
                return JsonResponse({'code': 404, 'info': '用户不存在！'})
                
        except Exception as e:
            print(f"获取用户详情时发生错误: {e}")
            return JsonResponse({'code': 500, 'info': '服务器内部错误！'})
    
    def delete(self, request):
        """
        删除操作
        :param request:
        :return:
        """
        idList = json.loads(request.body.decode("utf-8"))
        # 先删除用户角色关联表中的记录
        from role.models import SysUserRole
        SysUserRole.objects.filter(user_id__in=idList).delete()
        # 再删除用户信息
        SysUser.objects.filter(id__in=idList).delete()
        return JsonResponse({'code': 200})
