from django.db import models

class AppLeaderboard(models.Model):
    id = models.AutoField(primary_key=True)
    rank = models.IntegerField(verbose_name="排名")
    name = models.CharField(max_length=255, verbose_name="应用名称")
    description = models.TextField(verbose_name="描述", null=True, blank=True)
    revenue = models.CharField(max_length=100, verbose_name="营收/MRR", null=True, blank=True)
    growth = models.CharField(max_length=50, verbose_name="增长率", null=True, blank=True)
    founder = models.CharField(max_length=255, verbose_name="创始人", null=True, blank=True)
    status = models.CharField(max_length=100, verbose_name="状态", null=True, blank=True)
    website_url = models.CharField(max_length=500, verbose_name="网站链接", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        db_table = "app_leaderboard"
        verbose_name = "热门APP榜单"
        verbose_name_plural = verbose_name
        ordering = ['rank']


    def __str__(self):
        return f"{self.rank}. {self.name}"


class SweBenchLeaderboard(models.Model):
    id = models.AutoField(primary_key=True)
    rank = models.IntegerField(verbose_name="排名", null=True, blank=True)
    name = models.CharField(max_length=255, verbose_name="模型名称")
    resolved_rate = models.FloatField(verbose_name="解决率(%)", default=0.0)
    instance_cost = models.DecimalField(max_digits=10, decimal_places=4, verbose_name="平均成本($)", null=True)
    date = models.DateField(verbose_name="发布日期", null=True)
    release_version = models.CharField(max_length=100, verbose_name="版本", null=True)
    logo_url = models.CharField(max_length=500, verbose_name="Logo链接", null=True, blank=True)
    is_open_source = models.BooleanField(default=False, verbose_name="是否开源")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        db_table = "swe_bench_leaderboard"
        verbose_name = "编码大模型榜单"
        verbose_name_plural = verbose_name
        ordering = ['-resolved_rate', 'id']

    def __str__(self):
        return self.name
