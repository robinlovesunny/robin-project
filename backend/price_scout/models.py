from django.db import models
from user.models import SysUser


class PricingCache(models.Model):
    source = models.CharField(max_length=100, verbose_name='数据源')
    category = models.CharField(max_length=100, verbose_name='分类')
    model_name = models.CharField(max_length=255, verbose_name='模型名称')
    pricing_data = models.JSONField(verbose_name='定价详情')
    cache_time = models.DateTimeField(auto_now=True, verbose_name='缓存时间')
    is_valid = models.BooleanField(default=True, verbose_name='缓存是否有效')

    class Meta:
        db_table = 'pricing_cache'
        verbose_name = '定价缓存'
        verbose_name_plural = verbose_name
        ordering = ['-cache_time']

    def __str__(self):
        return f"{self.model_name} - {self.category}"


class Quotation(models.Model):
    STATUS_CHOICES = [
        ('draft', '草稿'),
        ('completed', '已完成'),
    ]

    user = models.ForeignKey(
        SysUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='创建用户'
    )
    customer_name = models.CharField(max_length=255, verbose_name='客户名称')
    quote_date = models.DateField(verbose_name='报价日期')
    valid_days = models.IntegerField(default=30, verbose_name='有效期(天)')
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=100, verbose_name='折扣(百分比)')
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='合计金额')
    final_price = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='折后金额')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft', verbose_name='状态')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        db_table = 'quotation'
        verbose_name = '报价单'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.customer_name} - {self.quote_date}"


class QuotationItem(models.Model):
    quotation = models.ForeignKey(
        Quotation,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='报价单'
    )
    pricing = models.ForeignKey(
        PricingCache,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='定价缓存'
    )
    model_name = models.CharField(max_length=255, verbose_name='模型名称')
    category = models.CharField(max_length=100, verbose_name='分类')
    config_data = models.JSONField(null=True, blank=True, verbose_name='配置参数')
    input_price = models.CharField(max_length=100, verbose_name='输入单价')
    output_price = models.CharField(max_length=100, verbose_name='输出单价')
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='小计金额')

    class Meta:
        db_table = 'quotation_item'
        verbose_name = '报价单明细'
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.model_name} - {self.quotation.customer_name}"


class QueryHistory(models.Model):
    STATUS_CHOICES = [
        ('pending', '待处理'),
        ('processing', '处理中'),
        ('completed', '已完成'),
        ('failed', '失败'),
    ]

    user = models.ForeignKey(
        SysUser,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='用户'
    )
    query_type = models.CharField(max_length=50, verbose_name='查询类型')
    query_params = models.JSONField(null=True, blank=True, verbose_name='查询参数')
    result_count = models.IntegerField(default=0, verbose_name='返回结果数')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, verbose_name='执行状态')
    error_message = models.TextField(null=True, blank=True, verbose_name='错误信息')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    duration_ms = models.IntegerField(null=True, blank=True, verbose_name='执行耗时(毫秒)')

    class Meta:
        db_table = 'query_history'
        verbose_name = '查询历史'
        verbose_name_plural = verbose_name
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.query_type} - {self.status}"
