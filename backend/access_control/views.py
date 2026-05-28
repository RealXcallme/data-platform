# -*- coding: utf-8 -*-
"""Access Control API Views — Department Isolation Policies + Resource Access Rules CRUD."""
import logging
from rest_framework.views import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from common.crud import ListCreateMixin, DetailMixin
from .models import DepartmentIsolationPolicy, ResourceAccessRule
from .serializers import DepartmentIsolationPolicySerializer, ResourceAccessRuleSerializer
from permissions.drf_permissions import RBACPermission

logger = logging.getLogger('api')


@extend_schema(tags=['部门隔离策略'])
class PolicyListCreateView(APIView, ListCreateMixin):
    """部门隔离策略 列表/创建."""
    permission_classes = [IsAuthenticated, RBACPermission]
    permission_map = {'GET': 'access_control:view', 'POST': 'access_control:create'}
    model = DepartmentIsolationPolicy
    serializer_class = DepartmentIsolationPolicySerializer
    filter_config = {
        'department': 'icontains',
        'project': 'icontains',
        'status': None,
    }
    create_message = '隔离策略创建成功'

    @extend_schema(
        summary='获取部门隔离策略列表',
        description='支持按部门、项目、状态筛选，返回分页列表',
        parameters=[
            OpenApiParameter(name='department', description='部门名称（模糊）', required=False, type=str),
            OpenApiParameter(name='project', description='项目名称（模糊）', required=False, type=str),
            OpenApiParameter(name='status', description='状态：enabled/disabled/expired', required=False, type=str),
            OpenApiParameter(name='page', description='页码', required=False, type=int),
            OpenApiParameter(name='page_size', description='每页数量（最大200）', required=False, type=int),
        ],
    )
    def get(self, request):
        return self.list(request)

    @extend_schema(summary='创建部门隔离策略', description='新建一条部门项目隔离策略')
    def post(self, request):
        return self.create(request)


@extend_schema(tags=['部门隔离策略'])
class PolicyDetailView(APIView, DetailMixin):
    """部门隔离策略 详情/更新/删除."""
    permission_classes = [IsAuthenticated, RBACPermission]
    permission_map = {
        'GET': 'access_control:view',
        'PUT': 'access_control:update',
        'PATCH': 'access_control:update',
        'DELETE': 'access_control:delete',
    }
    model = DepartmentIsolationPolicy
    serializer_class = DepartmentIsolationPolicySerializer
    lookup_url_kwarg = 'policy_id'

    @extend_schema(summary='获取部门隔离策略详情')
    def get(self, request, policy_id):
        return self.retrieve(request, pk=policy_id)

    @extend_schema(summary='全量更新部门隔离策略')
    def put(self, request, policy_id):
        return self.update(request, pk=policy_id)

    @extend_schema(summary='部分更新部门隔离策略')
    def patch(self, request, policy_id):
        return self.partial_update(request, pk=policy_id)

    @extend_schema(summary='删除部门隔离策略')
    def delete(self, request, policy_id):
        return self.destroy(request, pk=policy_id)


@extend_schema(tags=['资源访问控制'])
class RuleListCreateView(APIView, ListCreateMixin):
    """资源访问规则 列表/创建."""
    permission_classes = [IsAuthenticated, RBACPermission]
    permission_map = {'GET': 'access_control:view', 'POST': 'access_control:create'}
    model = ResourceAccessRule
    serializer_class = ResourceAccessRuleSerializer
    filter_config = {
        'resource_type': None,
        'subject_name': 'icontains',
        'subject_type': None,
        'permission_scope': None,
        'status': None,
    }
    create_message = '访问规则创建成功'

    @extend_schema(
        summary='获取资源访问规则列表',
        description='支持按资源类型、授权对象、状态等筛选',
        parameters=[
            OpenApiParameter(name='resource_type', description='资源类型', required=False, type=str),
            OpenApiParameter(name='subject_name', description='授权对象名称（模糊）', required=False, type=str),
            OpenApiParameter(name='subject_type', description='授权对象类型：user/role/department', required=False, type=str),
            OpenApiParameter(name='status', description='状态：active/inactive/expired', required=False, type=str),
            OpenApiParameter(name='page', description='页码', required=False, type=int),
            OpenApiParameter(name='page_size', description='每页数量', required=False, type=int),
        ],
    )
    def get(self, request):
        return self.list(request)

    @extend_schema(summary='创建资源访问规则', description='新建一条资源级访问控制规则，permission_scope 为权限数组如 ["read","write"]')
    def post(self, request):
        return self.create(request)


@extend_schema(tags=['资源访问控制'])
class RuleDetailView(APIView, DetailMixin):
    """资源访问规则 详情/更新/删除."""
    permission_classes = [IsAuthenticated, RBACPermission]
    permission_map = {
        'GET': 'access_control:view',
        'PUT': 'access_control:update',
        'PATCH': 'access_control:update',
        'DELETE': 'access_control:delete',
    }
    model = ResourceAccessRule
    serializer_class = ResourceAccessRuleSerializer
    lookup_url_kwarg = 'rule_id'

    @extend_schema(summary='获取资源访问规则详情')
    def get(self, request, rule_id):
        return self.retrieve(request, pk=rule_id)

    @extend_schema(summary='全量更新资源访问规则')
    def put(self, request, rule_id):
        return self.update(request, pk=rule_id)

    @extend_schema(summary='部分更新资源访问规则')
    def patch(self, request, rule_id):
        return self.partial_update(request, pk=rule_id)

    @extend_schema(summary='删除资源访问规则')
    def delete(self, request, rule_id):
        return self.destroy(request, pk=rule_id)
