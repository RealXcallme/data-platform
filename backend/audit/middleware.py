"""审计中间件 — 自动记录 POST/PUT/DELETE 请求"""
import json
from copy import deepcopy

from django.utils.deprecation import MiddlewareMixin

from .service import log_action

EXCLUDE_PREFIXES = ['/admin', '/static', '/media', '/health']
SENSITIVE_FIELDS = ['password', 'token', 'secret', 'refresh_token']


def _get_client_ip(request):
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded:
        return x_forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


def _sanitize_body(body_str):
    """脱敏敏感字段"""
    try:
        data = json.loads(body_str)
        if isinstance(data, dict):
            for key in list(data.keys()):
                if any(s in key.lower() for s in SENSITIVE_FIELDS):
                    data[key] = '***'
        return json.dumps(data, ensure_ascii=False)
    except (json.JSONDecodeError, TypeError):
        return body_str[:200] if body_str else ''


class AuditMiddleware(MiddlewareMixin):
    def process_response(self, request, response):
        path = request.path
        for prefix in EXCLUDE_PREFIXES:
            if path.startswith(prefix):
                return response

        if request.method not in ('POST', 'PUT', 'DELETE'):
            return response

        # 解析模块
        module = 'system'
        if '/datasources' in path:
            module = 'datasource'
        elif '/sync-tasks' in path:
            module = 'sync'
        elif '/executions' in path:
            module = 'execution'
        elif '/etl-flows' in path:
            module = 'etl'
        elif '/dashboards' in path:
            module = 'dashboard'
        elif '/workspaces' in path:
            module = 'workspace'
        elif '/auth' in path:
            module = 'auth'

        # 解析操作
        action_map = {method: method.lower() for method in ('POST', 'PUT', 'DELETE')}
        action = action_map.get(request.method, request.method.lower())
        if request.method == 'POST' and 'run' in path:
            action = 'run'
        if request.method == 'POST' and 'login' in path:
            action = 'login'

        # 状态
        status_code = getattr(response, 'status_code', 200)
        is_error = status_code >= 400

        try:
            log_action(
                module=module,
                action=action,
                method=request.method,
                path=path,
                operator=request.headers.get('X-User', 'anonymous'),
                role=request.headers.get('X-Role', ''),
                ip=_get_client_ip(request),
                status='failed' if is_error else 'success',
                error_message=str(getattr(response, 'data', ''))[:500] if is_error else '',
            )
        except Exception:
            pass  # 审计失败不影响主流程

        return response
