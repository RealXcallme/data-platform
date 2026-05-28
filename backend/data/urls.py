from django.urls import path
from .template_views import TemplateListCreateView, TemplateApplyView

urlpatterns = [
    # 真实清洗模板接口（V1.0，B-12）
    path('templates/', TemplateListCreateView.as_view(), name='template-list-create'),
    path('templates/library/', TemplateListCreateView.as_view(), name='template-library'),
    path('templates/apply/', TemplateApplyView.as_view(), name='template-apply'),
]
