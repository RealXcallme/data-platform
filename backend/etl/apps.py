from django.apps import AppConfig


class ETLConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'etl'
    verbose_name = 'ETL 流程管理'
