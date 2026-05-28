# -*- coding: utf-8 -*-
"""Execution Task Views — CRUD with Redis cache support."""
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import ExecutionTask
from .serializers import ExecutionTaskSerializer
from common.cache_helper import invalidate_category, cache_get, cache_result
from common.cache_keys import (
    EXECUTION_STATS, EXECUTION_TRENDS, EXECUTION_LIST,
    execution_stats_key, execution_trends_key,
    get_ttl,
)


def _invalidate_execution_caches():
    invalidate_category('execution')


@api_view(['GET'])
def execution_task_list(request):
    cache_key = EXECUTION_LIST
    cached = cache_get(cache_key)
    if cached is not None:
        return cached

    queryset = ExecutionTask.objects.all()
    serializer = ExecutionTaskSerializer(queryset, many=True)
    response = Response(serializer.data)
    cache_result(cache_key, response, ttl='short')
    return response


@api_view(['POST'])
def create_execution_task(request):
    serializer = ExecutionTaskSerializer(data=request.data)
    if serializer.is_valid():
        item = serializer.save()
        _invalidate_execution_caches()
        return Response(
            ExecutionTaskSerializer(item).data,
            status=status.HTTP_201_CREATED,
        )
    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST,
    )
