from django.db import models
from rest_framework import serializers


class SysDept(models.Model):
    """部门模型 - 支持树形结构"""
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50, verbose_name="部门名称")
    parent = models.ForeignKey(
        'self', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='children',
        verbose_name="上级部门"
    )
    order_num = models.IntegerField(default=0, verbose_name="显示顺序")
    leader = models.CharField(max_length=50, null=True, blank=True, verbose_name="负责人")
    phone = models.CharField(max_length=20, null=True, blank=True, verbose_name="联系电话")
    email = models.CharField(max_length=100, null=True, blank=True, verbose_name="邮箱")
    status = models.CharField(max_length=1, default='0', verbose_name="状态（0正常 1停用）")
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    update_time = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    remark = models.CharField(max_length=500, null=True, blank=True, verbose_name="备注")

    class Meta:
        db_table = "sys_dept"
        verbose_name = "部门"
        verbose_name_plural = "部门"
        ordering = ['order_num', 'id']

    def __str__(self):
        return self.name


class SysPost(models.Model):
    """岗位模型"""
    id = models.AutoField(primary_key=True)
    code = models.CharField(max_length=64, unique=True, verbose_name="岗位编码")
    name = models.CharField(max_length=50, verbose_name="岗位名称")
    order_num = models.IntegerField(default=0, verbose_name="显示顺序")
    status = models.CharField(max_length=1, default='0', verbose_name="状态（0正常 1停用）")
    create_time = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    update_time = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    remark = models.CharField(max_length=500, null=True, blank=True, verbose_name="备注")

    class Meta:
        db_table = "sys_post"
        verbose_name = "岗位"
        verbose_name_plural = "岗位"
        ordering = ['order_num', 'id']

    def __str__(self):
        return self.name


# 序列化器
class SysDeptSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    parent_name = serializers.SerializerMethodField()
    
    class Meta:
        model = SysDept
        fields = '__all__'
    
    def get_children(self, obj):
        children = obj.children.all()
        if children:
            return SysDeptSerializer(children, many=True).data
        return []
    
    def get_parent_name(self, obj):
        if obj.parent:
            return obj.parent.name
        return None


class SysPostSerializer(serializers.ModelSerializer):
    class Meta:
        model = SysPost
        fields = '__all__'
