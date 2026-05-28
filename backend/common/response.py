"""统一 API 响应工具——所有 views 共用"""
import json
import uuid
from datetime import datetime

from django.http import JsonResponse


def _trace_id(request=None):
    """从 request 获取 trace_id，不存在则生成"""
    if request and hasattr(request, 'trace_id'):
        return request.trace_id
    return uuid.uuid4().hex[:16]


def success_response(data=None, message='Success', code=200, request=None):
    return JsonResponse({
        'code': code,
        'message': message,
        'data': data if data is not None else {},
        'trace_id': _trace_id(request),
        'timestamp': datetime.now().isoformat()
    }, status=code)


def error_response(message='Error', code=400, errors=None, request=None):
    body = {
        'code': code,
        'message': message,
        'errors': errors or [],
        'trace_id': _trace_id(request),
        'timestamp': datetime.now().isoformat()
    }
    resp = JsonResponse(body, status=code)
    resp['X-Trace-Id'] = body['trace_id']
    return resp


def get_json_body(request):
    """安全解析 request body，兼容 UTF-8 / GBK 编码"""
    body = request.body
    if not body:
        return {}
    if isinstance(body, bytes):
        try:
            body = body.decode('utf-8')
        except UnicodeDecodeError:
            body = body.decode('gbk')
    return json.loads(body)


# 别名
success = success_response
fail = error_response
