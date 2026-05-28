# -*- coding: utf-8 -*-
"""Real CleanTemplate views — list / create / apply.

POST /api/v1/data/templates/         create custom template
GET  /api/v1/data/templates/library/ list (built-in + custom)
POST /api/v1/data/templates/apply/   apply template to an existing ETLFlow
"""
import logging
from datetime import datetime

from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from common.response import success_response, error_response
from .models import CleanTemplate
from etl.models import ETLFlow

logger = logging.getLogger('api')

# Built-in templates (read-only seeds; not stored in DB but always returned)
BUILTIN_TEMPLATES = [
    {
        'id': 'builtin:finance',
        'name': '金融交易标准化',
        'category': 'finance',
        'description': '统一交易金额单位、去重交易号、补齐时间戳',
        'rules': [
            {'type': 'deduplicate', 'key': 'transaction_id'},
            {'type': 'cast', 'field': 'amount', 'to': 'decimal'},
            {'type': 'fillna', 'field': 'created_at', 'value': 'now'},
        ],
        'required_fields': ['transaction_id', 'amount', 'created_at'],
        'builtin': True,
    },
    {
        'id': 'builtin:behavior',
        'name': '行为日志标准化',
        'category': 'behavior',
        'description': '小写化 event_type、去除空 user_id、按 timestamp 排序',
        'rules': [
            {'type': 'lowercase', 'field': 'event_type'},
            {'type': 'dropna', 'field': 'user_id'},
            {'type': 'sort', 'field': 'timestamp'},
        ],
        'required_fields': ['user_id', 'event_type', 'timestamp'],
        'builtin': True,
    },
]


class TemplateListCreateView(APIView):
    """GET /api/v1/data/templates/library/  +  POST /api/v1/data/templates/"""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        custom = list(CleanTemplate.objects.all())
        items = list(BUILTIN_TEMPLATES) + [t.to_dict() for t in custom]
        return success_response({
            'items': items, 'total': len(items),
            'builtin_count': len(BUILTIN_TEMPLATES), 'custom_count': len(custom),
        }, request=request)

    def post(self, request):
        data = request.data or {}
        name = (data.get('name') or '').strip()
        if not name:
            return error_response('name 必填', 400, request=request)
        if CleanTemplate.objects.filter(name=name).exists():
            return error_response('模板名称已存在', 400, request=request)
        rules = data.get('rules') or []
        if not isinstance(rules, list):
            return error_response('rules 必须是数组', 400, request=request)
        obj = CleanTemplate.objects.create(
            name=name,
            category=data.get('category', 'general'),
            description=data.get('description', ''),
            rules=rules,
            required_fields=data.get('required_fields') or [],
            created_by=request.user if request.user.is_authenticated else None,
        )
        return success_response(obj.to_dict(), '创建成功', code=201, request=request)


class TemplateApplyView(APIView):
    """POST /api/v1/data/templates/apply/

    body: {
      "template_id": <int|"builtin:finance"|"builtin:behavior">,
      "etl_flow_id": <int>,
      "field_mapping": {"src_field": "tgt_field", ...}   // 可选
    }
    把模板规则写入 etl_flow.canvas_json.cleaning_rules，并返回更新后的 flow。
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        data = request.data or {}
        tid = data.get('template_id')
        flow_id = data.get('etl_flow_id')
        if tid is None or flow_id is None:
            return error_response('template_id 与 etl_flow_id 必填', 400, request=request)

        # Resolve template
        template = None
        if isinstance(tid, str) and tid.startswith('builtin:'):
            for b in BUILTIN_TEMPLATES:
                if b['id'] == tid:
                    template = b
                    break
            if not template:
                return error_response('内置模板不存在', 404, request=request)
            tpl_name, tpl_rules = template['name'], template['rules']
            tpl_required = template['required_fields']
        else:
            try:
                tpl_obj = CleanTemplate.objects.get(pk=int(tid))
            except (CleanTemplate.DoesNotExist, ValueError):
                return error_response('模板不存在', 404, request=request)
            tpl_name, tpl_rules = tpl_obj.name, tpl_obj.rules
            tpl_required = tpl_obj.required_fields

        try:
            flow = ETLFlow.objects.get(pk=int(flow_id))
        except (ETLFlow.DoesNotExist, ValueError):
            return error_response('ETL 流程不存在', 404, request=request)

        # Merge field mapping
        mapping = data.get('field_mapping') or {}
        merged_rules = []
        for rule in tpl_rules:
            r = dict(rule)
            if 'field' in r and r['field'] in mapping:
                r['field'] = mapping[r['field']]
            if 'key' in r and r['key'] in mapping:
                r['key'] = mapping[r['key']]
            merged_rules.append(r)

        canvas = dict(flow.canvas_json or {})
        canvas['cleaning_rules'] = merged_rules
        canvas['applied_template'] = {
            'name': tpl_name,
            'applied_at': datetime.utcnow().isoformat(),
            'applied_by': request.user.username if request.user.is_authenticated else None,
        }
        flow.canvas_json = canvas
        flow.save(update_fields=['canvas_json', 'updated_at'])

        return success_response({
            'etl_flow': flow.to_dict(include_canvas=True),
            'template_name': tpl_name,
            'rules_applied': len(merged_rules),
            'required_fields': tpl_required,
            'unmapped_required': [f for f in tpl_required if f not in mapping.values() and f not in mapping],
        }, '模板已应用', request=request)
