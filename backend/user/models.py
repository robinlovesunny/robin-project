from django.db import models
from rest_framework import serializers


class SysUser(models.Model):
    """ 用户模型 """
    id = models.AutoField(primary_key=True)
    username = models.CharField(max_length=100, unique=True, verbose_name="用户名")
    password = models.CharField(max_length=100, verbose_name="密码")
    avatar = models.CharField(max_length=255, null=True, blank=True, verbose_name="用户头像")
    email = models.CharField(max_length=100, null=True, blank=True, verbose_name="用户邮箱")
    phonenumber = models.CharField(max_length=20, null=True, blank=True, verbose_name="手机号码")
    login_date = models.DateField(null=True, blank=True, verbose_name="最后登录时间")
    status = models.CharField(max_length=1, null=True, default='0', verbose_name="帐号状态（0正常 1停用）")
    create_time = models.DateTimeField(null=True, blank=True, verbose_name="创建时间")
    update_time = models.DateTimeField(null=True, blank=True, verbose_name="更新时间")
    remark = models.CharField(max_length=500, null=True, blank=True, verbose_name="备注")
    
    # 新增：关联部门（一对一）
    dept = models.ForeignKey(
        'bsns.SysDept',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        verbose_name="所属部门"
    )
    
    class Meta:
        db_table = "sys_user"
        
    def __str__(self):
        return self.username


class SysUserPost(models.Model):
    """ 用户-岗位关联表（多对多） """
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(SysUser, on_delete=models.CASCADE, related_name='user_posts')
    post = models.ForeignKey('bsns.SysPost', on_delete=models.CASCADE, related_name='post_users')
    
    class Meta:
        db_table = "sys_user_post"
        unique_together = ('user', 'post')  # 防止重复关联


class SysUserSerializer(serializers.ModelSerializer):
    dept_name = serializers.SerializerMethodField()
    post_list = serializers.SerializerMethodField()
    
    class Meta:
        model = SysUser
        fields = '__all__'
    
    def get_dept_name(self, obj):
        if obj.dept:
            return obj.dept.name
        return None
    
    def get_post_list(self, obj):
        user_posts = obj.user_posts.all()
        return [{'id': up.post.id, 'name': up.post.name} for up in user_posts]