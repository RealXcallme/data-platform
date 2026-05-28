"""Auth API Views — JWT login / refresh / me / logout"""
import json
import logging
from django.contrib.auth import authenticate, login as django_login
from django.contrib.auth.models import User
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework_simplejwt.tokens import RefreshToken

from common.response import success_response, error_response, get_json_body
from permissions.constants import ROLE_PERMISSIONS

logger = logging.getLogger('api')


def _user_to_dict(user):
    return {
        'id': user.id,
        'username': user.username,
        'name': user.first_name or user.username,
        'email': user.email,
        'role': 'admin' if user.is_superuser else ('developer' if user.is_staff else 'viewer'),
        'is_superuser': bool(user.is_superuser),
        'is_staff': bool(user.is_staff),
    }


def _get_permissions(user):
    if user.is_superuser:
        return ROLE_PERMISSIONS.get('admin', [])
    if user.is_staff:
        return ROLE_PERMISSIONS.get('developer', [])
    return ROLE_PERMISSIONS.get('viewer', [])


@method_decorator(csrf_exempt, name='dispatch')
class LoginView(View):
    def post(self, request):
        try:
            data = get_json_body(request)
            username = data.get('username', '').strip()
            password = data.get('password', '')

            user = authenticate(username=username, password=password)
            if not user:
                return error_response('用户名或密码错误', 401)

            refresh = RefreshToken.for_user(user)
            return success_response({
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
                'user': _user_to_dict(user),
                'permissions': _get_permissions(user),
                'role': _user_to_dict(user)['role'],
            })
        except Exception:
            logger.exception('Login failed')
            return error_response('登录失败，请稍后重试', 500)


@method_decorator(csrf_exempt, name='dispatch')
class RefreshView(View):
    def post(self, request):
        try:
            data = get_json_body(request)
            refresh_token = data.get('refresh', '')
            if not refresh_token:
                return error_response('refresh token required', 400)

            refresh = RefreshToken(refresh_token)
            user_id = refresh.get('user_id')
            user = User.objects.get(id=user_id)

            # rotate: blacklist old, issue new
            refresh.blacklist()

            new_refresh = RefreshToken.for_user(user)
            return success_response({
                'access_token': str(new_refresh.access_token),
                'refresh_token': str(new_refresh),
            })
        except Exception:
            logger.exception('Token refresh failed')
            return error_response('令牌刷新失败', 401)


@method_decorator(csrf_exempt, name='dispatch')
class MeView(View):
    def get(self, request):
        try:
            # JWT auth sets request.user via middleware or DRF
            from rest_framework_simplejwt.authentication import JWTAuthentication
            auth = JWTAuthentication()
            try:
                validated = auth.authenticate(request)
                if validated:
                    user, _ = validated
                else:
                    return error_response('未登录', 401)
            except Exception:
                return error_response('Token 无效或已过期', 401)

            return success_response({
                'user': _user_to_dict(user),
                'permissions': _get_permissions(user),
                'role': _user_to_dict(user)['role'],
            })
        except Exception:
            logger.exception('Get user info failed')
            return error_response('获取用户信息失败', 500)


@method_decorator(csrf_exempt, name='dispatch')
class LogoutView(View):
    def post(self, request):
        try:
            data = get_json_body(request)
            refresh_token = data.get('refresh', '')
            if refresh_token:
                try:
                    token = RefreshToken(refresh_token)
                    token.blacklist()
                except Exception:
                    pass  # token already invalid
            return success_response(None, '已登出')
        except Exception:
            logger.exception('Logout failed')
            return error_response('登出失败', 500)
