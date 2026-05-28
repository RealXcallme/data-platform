# -*- coding: utf-8 -*-
"""Unified cache helpers — decorators and invalidation for Django views."""
import functools
import hashlib
import json
from django.core.cache import cache
from common.cache_keys import get_ttl, get_invalidation_keys
from common.logging import api_logger


def cache_view(key_func, ttl='medium', skip_args=None):
    def decorator(view_func):
        @functools.wraps(view_func)
        def wrapper(self_or_request, request=None, *args, **kwargs):
            if request is None:
                request = self_or_request

            if request.method not in ('GET', 'HEAD'):
                return view_func(self_or_request, request, *args, **kwargs)

            cache_key = key_func(self_or_request, request, *args, **kwargs)
            cached = cache.get(cache_key)
            if cached is not None:
                return cached

            result = view_func(self_or_request, request, *args, **kwargs)
            _cache_set(cache_key, result, ttl)
            return result
        return wrapper
    return decorator


def cache_result(key, value, ttl='medium'):
    _cache_set(key, value, ttl)


def cache_get(key):
    return cache.get(key)


def cache_delete(key):
    cache.delete(key)


def invalidate_category(category):
    patterns = get_invalidation_keys(category)
    for pattern in patterns:
        cache.delete(pattern)

    prefix = f'dmp:{category}'
    try:
        if hasattr(cache, 'delete_pattern'):
            cache.delete_pattern(f'{prefix}:*')
        else:
            _delete_by_prefix(prefix)
    except Exception as e:
        api_logger.warning(f'cache invalidation warning for category={category}: {e}')


def _cache_set(key, value, ttl_name):
    try:
        timeout = get_ttl(ttl_name)
        cache.set(key, value, timeout)
    except Exception as e:
        api_logger.warning(f'cache set failed key={key}: {e}')


def _delete_by_prefix(prefix):
    try:
        keys = cache.keys(f'{prefix}:*')
        if keys:
            cache.delete_many(keys)
    except Exception:
        pass


def build_key(*parts):
    return ':'.join(str(p) for p in parts)


def build_key_from_request(prefix, request):
    qs = request.GET.copy() if hasattr(request, 'GET') else request.query_params.copy()
    args_str = json.dumps(sorted(qs.items()), sort_keys=True)
    hash_val = hashlib.md5(args_str.encode()).hexdigest()[:12]
    return f'{prefix}:{hash_val}'
