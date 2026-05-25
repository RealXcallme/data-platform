import logging
import json
import time
from django.utils.deprecation import MiddlewareMixin
from django.http import HttpRequest

logger = logging.getLogger('api_logger')

class APILoggingMiddleware(MiddlewareMixin):
    """
    API 请求和响应日志中间件
    记录完整的 API 请求和响应过程
    """
    
    def __init__(self, get_response=None):
        super().__init__(get_response)
        self.logger = logging.getLogger('api_logger')
    
    def process_request(self, request):
        """
        请求到达时记录
        """
        request.start_time = time.time()
        request_id = self._get_request_id(request)
        request._request_id = request_id
        
        # 记录请求信息
        log_data = {
            'request_id': request_id,
            'type': 'REQUEST',
            'method': request.method,
            'path': request.path,
            'full_path': request.get_full_path(),
            'client_ip': self._get_client_ip(request),
            'user_agent': request.META.get('HTTP_USER_AGENT', ''),
            'content_type': request.META.get('CONTENT_TYPE', ''),
            'content_length': request.META.get('CONTENT_LENGTH', ''),
            'headers': self._get_headers(request),
            'query_params': dict(request.GET),
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        }
        
        # 记录请求体
        if request.method in ['POST', 'PUT', 'PATCH']:
            try:
                if hasattr(request, 'body') and request.body:
                    log_data['request_body'] = self._safe_decode(request.body)
                # 也可以尝试从 request.POST 读取
                if request.POST:
                    log_data['request_post_data'] = dict(request.POST)
            except Exception as e:
                log_data['request_body_error'] = str(e)
        
        self.logger.info(f"[REQUEST] [{request_id}] {json.dumps(log_data, ensure_ascii=False)}")
    
    def process_response(self, request, response):
        """
        响应返回时记录
        """
        if hasattr(request, 'start_time'):
            duration = round((time.time() - request.start_time) * 1000, 2)  # 毫秒
        else:
            duration = 0
        
        request_id = getattr(request, '_request_id', 'unknown')
        
        # 记录响应信息
        log_data = {
            'request_id': request_id,
            'type': 'RESPONSE',
            'method': request.method,
            'path': request.path,
            'status_code': response.status_code,
            'content_type': response.get('Content-Type', ''),
            'duration_ms': duration,
            'headers': dict(response.headers),
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        }
        
        # 记录响应体（根据内容类型）
        if hasattr(response, 'content'):
            try:
                content_type = response.get('Content-Type', '')
                if 'application/json' in content_type:
                    response_content = self._safe_decode(response.content)
                    try:
                        # 尝试解析为 JSON
                        log_data['response_body'] = json.loads(response_content)
                    except:
                        log_data['response_body'] = response_content
                elif 'text' in content_type:
                    log_data['response_body'] = self._safe_decode(response.content)
                else:
                    log_data['response_body'] = f"[Binary content, length: {len(response.content)}]"
            except Exception as e:
                log_data['response_body_error'] = str(e)
        
        log_level = logging.INFO
        if response.status_code >= 500:
            log_level = logging.ERROR
        elif response.status_code >= 400:
            log_level = logging.WARNING
        
        self.logger.log(log_level, f"[RESPONSE] [{request_id}] [{duration}ms] {json.dumps(log_data, ensure_ascii=False)}")
        
        return response
    
    def process_exception(self, request, exception):
        """
        异常发生时记录
        """
        request_id = getattr(request, '_request_id', 'unknown')
        
        log_data = {
            'request_id': request_id,
            'type': 'EXCEPTION',
            'method': request.method,
            'path': request.path,
            'exception_type': exception.__class__.__name__,
            'exception_message': str(exception),
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
        }
        
        import traceback
        log_data['stack_trace'] = traceback.format_exc()
        
        self.logger.error(f"[EXCEPTION] [{request_id}] {json.dumps(log_data, ensure_ascii=False)}")
    
    def _get_request_id(self, request):
        """
        生成或获取请求 ID
        """
        import uuid
        return request.META.get('HTTP_X_REQUEST_ID', str(uuid.uuid4()))
    
    def _get_client_ip(self, request):
        """
        获取客户端 IP 地址
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', '')
        return ip
    
    def _get_headers(self, request):
        """
        获取请求头（过滤掉敏感信息）
        """
        headers = {}
        sensitive_headers = ['HTTP_AUTHORIZATION', 'HTTP_COOKIE', 'HTTP_PROXY_AUTHORIZATION']
        
        for key, value in request.META.items():
            if key.startswith('HTTP_') and key not in sensitive_headers:
                header_name = key[5:].replace('_', '-').title()
                headers[header_name] = value
        
        return headers
    
    def _safe_decode(self, content):
        """
        安全解码内容
        """
        if isinstance(content, bytes):
            try:
                return content.decode('utf-8')
            except UnicodeDecodeError:
                try:
                    return content.decode('gbk')
                except:
                    return f"[Binary content, length: {len(content)}]"
        return str(content)


class RequestTimingMiddleware(MiddlewareMixin):
    """
    请求计时中间件 - 用于性能分析
    """
    
    def __init__(self, get_response=None):
        super().__init__(get_response)
        self.logger = logging.getLogger('performance_logger')
    
    def process_request(self, request):
        request.start_time = time.time()
    
    def process_response(self, request, response):
        if hasattr(request, 'start_time'):
            duration = (time.time() - request.start_time) * 1000
            
            if duration > 1000:  # 超过 1 秒的慢请求
                self.logger.warning(
                    f"[SLOW_REQUEST] {request.method} {request.path} "
                    f"- {round(duration, 2)}ms"
                )
            elif duration > 500:  # 超过 500ms
                self.logger.info(
                    f"[MEDIUM_REQUEST] {request.method} {request.path} "
                    f"- {round(duration, 2)}ms"
                )
        
        return response
