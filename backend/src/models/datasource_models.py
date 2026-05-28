import json
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
from django.core.exceptions import ValidationError
from django.contrib.postgres.fields import JSONField
from cryptography.fernet import Fernet
class DatabaseSource(models.Model):
    SOURCE_TYPES = (
        ('mysql', 'MySQL'),
        ('postgres', 'PostgreSQL'),
        ('oracle', 'Oracle'),
        ('sqlserver', 'Microsoft SQL Server'),
    )
    name = models.CharField(max_length=255, unique=True, verbose_name="数据源名称")
    source_type = models.CharField(max_length=20, choices=SOURCE_TYPES, verbose_name="数据库类型")
    host = models.CharField(max_length=255, verbose_name="主机地址", default="localhost")
    port = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(65535)], default=3306, verbose_name="端口")
    username = models.CharField(max_length=255, verbose_name="用户名")
    password = models.CharField(max_length=512, verbose_name="加密密码")
    database = models.CharField(max_length=255, verbose_name="数据库名")
    schema = models.CharField(max_length=255, blank=True, null=True, verbose_name="模式名")
    connection_timeout = models.IntegerField(default=30, validators=[MinValueValidator(5), MaxValueValidator(300)], verbose_name="连接超时(秒)")
    pool_size = models.IntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(100)], verbose_name="连接池大小")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    def save(self, *args, **kwargs):
        if self.password and not self.password.startswith('ENCRYPTED_'):
            key = settings.DATABASE_SECRET_KEY.encode()
            f = Fernet(key)
            encrypted = f.encrypt(self.password.encode())
            self.password = f"ENCRYPTED_{encrypted.decode()}"
        super().save(*args, **kwargs)
    def clean(self):
        if self.source_type == 'oracle' and not self.schema:
            raise ValidationError("Oracle数据库必须配置Schema名称")
        if self.port == 1521 and self.source_type != 'oracle':
            raise ValidationError("1521端口专用于Oracle数据库")
class APISource(models.Model):
    AUTH_METHODS = (
        ('basic', 'Basic认证'),
        ('apikey', 'API密钥'),
        ('oauth2', 'OAuth2.0'),
        ('jwt', 'JWT令牌'),
    )
    name = models.CharField(max_length=255, unique=True, verbose_name="API名称")
    url = models.URLField(max_length=512, verbose_name="API基础URL")
    auth_method = models.CharField(max_length=20, choices=AUTH_METHODS, verbose_name="认证方式")
    api_key = models.CharField(max_length=512, blank=True, null=True, verbose_name="API密钥")
    client_id = models.CharField(max_length=512, blank=True, null=True, verbose_name="客户端ID")
    client_secret = models.CharField(max_length=512, blank=True, null=True, verbose_name="客户端密钥")
    token_endpoint = models.URLField(max_length=512, blank=True, null=True, verbose_name="令牌端点")
    scopes = models.TextField(blank=True, null=True, verbose_name="授权范围")
    headers = JSONField(default=dict, verbose_name="请求头")
    request_timeout = models.IntegerField(default=10, validators=[MinValueValidator(1), MaxValueValidator(60)], verbose_name="请求超时(秒)")
    retry_attempts = models.IntegerField(default=3, validators=[MinValueValidator(0), MaxValueValidator(10)], verbose_name="重试次数")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    def save(self, *args, **kwargs):
        for field in ['api_key', 'client_secret']:
            value = getattr(self, field)
            if value and not value.startswith('ENCRYPTED_'):
                key = settings.API_SECRET_KEY.encode()
                f = Fernet(key)
                encrypted = f.encrypt(value.encode())
                setattr(self, field, f"ENCRYPTED_{encrypted.decode()}")
        super().save(*args, **kwargs)
    def clean(self):
        if self.auth_method == 'oauth2' and not all([self.token_endpoint, self.client_id, self.client_secret]):
            raise ValidationError("OAuth2.0认证需提供令牌端点、客户端ID和密钥")
        if self.auth_method == 'apikey' and not self.api_key:
            raise ValidationError("API密钥认证必须提供API密钥")
        if self.headers.get('Content-Type') and 'application/json' not in self.headers['Content-Type']:
            raise ValidationError("JSON数据必须设置Content-Type为application/json")
class FileSource(models.Model):
    FILE_TYPES = (
        ('csv', 'CSV'),
        ('xlsx', 'Excel'),
        ('json', 'JSON'),
        ('parquet', 'Parquet'),
    )
    name = models.CharField(max_length=255, unique=True, verbose_name="文件源名称")
    file_type = models.CharField(max_length=10, choices=FILE_TYPES, verbose_name="文件类型")
    file_path = models.CharField(max_length=1024, verbose_name="文件路径")
    delimiter = models.CharField(max_length=1, default=',', verbose_name="分隔符")
    has_header = models.BooleanField(default=True, verbose_name="含表头")
    encoding = models.CharField(max_length=20, default='utf-8', verbose_name="编码")
    compression = models.CharField(max_length=20, blank=True, null=True, choices=[
        ('gzip', 'GZIP'), ('bz2', 'BZIP2'), ('zip', 'ZIP'), ('xz', 'XZ')
    ], verbose_name="压缩格式")
    chunk_size = models.IntegerField(default=10000, validators=[MinValueValidator(100), MaxValueValidator(1000000)], verbose_name="数据块大小")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    def clean(self):
        if self.file_type == 'csv' and self.delimiter not in [',', ';', '\t', '|']:
            raise ValidationError("CSV文件分隔符必须为, ; \\t 或 |")
        if self.file_type == 'xlsx' and self.compression:
            raise ValidationError("Excel文件不支持压缩格式")
        if self.file_type == 'json' and self.chunk_size > 500000:
            raise ValidationError("JSON文件处理块大小建议不超过50万条")
class KafkaSource(models.Model):
    AUTO_OFFSET_RESET_CHOICES = [
        ('earliest', '从最早偏移量开始'),
        ('latest', '从最新偏移量开始'),
    ]
    name = models.CharField(max_length=255, unique=True, verbose_name="Kafka源名称")
    bootstrap_servers = models.CharField(max_length=1024, verbose_name="Broker列表")
    topic = models.CharField(max_length=255, verbose_name="主题名称")
    group_id = models.CharField(max_length=255, default='miles_consumer_group', verbose_name="消费者组ID")
    auto_offset_reset = models.CharField(max_length=10, choices=AUTO_OFFSET_RESET_CHOICES, default='latest', verbose_name="偏移量重置策略")
    enable_auto_commit = models.BooleanField(default=True, verbose_name="自动提交偏移量")
    max_poll_records = models.IntegerField(default=500, validators=[MinValueValidator(1), MaxValueValidator(5000)], verbose_name="单次拉取记录数")
    session_timeout_ms = models.IntegerField(default=30000, validators=[MinValueValidator(5000), MaxValueValidator(300000)], verbose_name="会话超时(ms)")
    heartbeat_interval_ms = models.IntegerField(default=3000, validators=[MinValueValidator(1000), MaxValueValidator(10000)], verbose_name="心跳间隔(ms)")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    def save(self, *args, **kwargs):
        servers = self.bootstrap_servers.split(',')
        for server in servers:
            parts = server.strip().split(':')
            if len(parts) != 2:
                raise ValidationError(f"无效的Broker格式: {server}")
            try:
                port = int(parts[1])
                if port < 1 or port > 65535:
                    raise ValueError
            except (ValueError, IndexError):
                raise ValidationError(f"无效的端口配置: {server}")
        super().save(*args, **kwargs)