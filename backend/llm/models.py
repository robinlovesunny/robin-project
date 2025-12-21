from django.db import models
from user.models import SysUser


class Conversation(models.Model):
    """对话会话模型 - 用于存储对话历史"""
    user = models.ForeignKey(
        SysUser, 
        on_delete=models.CASCADE, 
        related_name='conversations',
        verbose_name='用户',
        null=True,
        blank=True
    )
    title = models.CharField(max_length=255, verbose_name='对话标题', default='新对话')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    is_active = models.BooleanField(default=True, verbose_name='是否激活')

    class Meta:
        db_table = 'llm_conversation'
        verbose_name = '对话会话'
        verbose_name_plural = verbose_name
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.title} - {self.user.username if self.user else '匿名'}"


class Message(models.Model):
    """消息模型 - 存储每条对话消息"""
    ROLE_CHOICES = [
        ('user', '用户'),
        ('assistant', '助手'),
        ('system', '系统'),
    ]

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name='messages',
        verbose_name='所属对话'
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, verbose_name='角色')
    content = models.TextField(verbose_name='消息内容')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    
    # 扩展字段，用于未来的 RAG 和工具调用
    metadata = models.JSONField(default=dict, blank=True, verbose_name='元数据')

    class Meta:
        db_table = 'llm_message'
        verbose_name = '对话消息'
        verbose_name_plural = verbose_name
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.role}] {self.content[:50]}..."
