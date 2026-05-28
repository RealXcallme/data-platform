# -*- coding: utf-8 -*-
"""Access Control URL Configuration."""
from django.urls import path
from .views import PolicyListCreateView, PolicyDetailView, RuleListCreateView, RuleDetailView

urlpatterns = []

policies_urlpatterns = [
    path('', PolicyListCreateView.as_view(), name='access-policy-list'),
    path('<int:policy_id>/', PolicyDetailView.as_view(), name='access-policy-detail'),
]

rules_urlpatterns = [
    path('', RuleListCreateView.as_view(), name='access-rule-list'),
    path('<int:rule_id>/', RuleDetailView.as_view(), name='access-rule-detail'),
]
