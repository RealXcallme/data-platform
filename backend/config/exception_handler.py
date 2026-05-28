import os

from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None and response.status_code == 403:
        request = context.get('request')
        if request is not None:
            user = getattr(request, 'user', None)
            if user is None or not user.is_authenticated:
                response.status_code = 401
                response.data = {
                    'detail': '身份认证凭据未提供。',
                    'code': 'not_authenticated',
                }

    return response
