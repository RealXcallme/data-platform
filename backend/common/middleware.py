"""全局中间件 — exception handler + request logging + trace_id"""
import uuid
import time
import logging
import traceback

from django.http import JsonResponse, Http404
from django.utils.deprecation import MiddlewareMixin

from .exceptions import BusinessException

logger = logging.getLogger('api')


class ExceptionHandlerMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request.trace_id = uuid.uuid4().hex[:16]
        request._start_time = time.time()

    def process_response(self, request, response):
        trace_id = getattr(request, 'trace_id', '-')
        response['X-Trace-Id'] = trace_id

        duration_ms = 0
        if hasattr(request, '_start_time'):
            duration_ms = round((time.time() - request._start_time) * 1000)

        role = request.headers.get('X-Role', '-')
        ip = request.META.get('REMOTE_ADDR', '-')

        log_msg = (
            f'[{trace_id}] {request.method} {request.path} '
            f'{response.status_code} {duration_ms}ms role={role} ip={ip}'
        )

        if duration_ms > 500:
            logger.warning(log_msg + ' [SLOW]')
        elif response.status_code >= 500:
            logger.error(log_msg)
        elif response.status_code >= 400:
            logger.warning(log_msg)
        else:
            logger.info(log_msg)

        return response

    def process_exception(self, request, exception):
        trace_id = getattr(request, 'trace_id', uuid.uuid4().hex[:16])
        duration_ms = 0
        if hasattr(request, '_start_time'):
            duration_ms = round((time.time() - request._start_time) * 1000)

        if isinstance(exception, BusinessException):
            logger.warning(
                f'[{trace_id}] {exception.code} {exception.message} '
                f'{request.method} {request.path} {duration_ms}ms'
            )
            return JsonResponse({
                'code': exception.code, 'message': exception.message,
                'errors': exception.errors, 'trace_id': trace_id,
            }, status=exception.code, headers={'X-Trace-Id': trace_id})

        if isinstance(exception, Http404):
            logger.warning(f'[{trace_id}] 404 {request.method} {request.path}')
            return JsonResponse({
                'code': 404, 'message': '资源不存在', 'errors': [], 'trace_id': trace_id,
            }, status=404, headers={'X-Trace-Id': trace_id})

        logger.exception(
            f'[{trace_id}] Unhandled exception '
            f'{request.method} {request.path} {duration_ms}ms'
        )
        return JsonResponse({
            'code': 500, 'message': '服务器内部错误', 'errors': [], 'trace_id': trace_id,
        }, status=500, headers={'X-Trace-Id': trace_id})
