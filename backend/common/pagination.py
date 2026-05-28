# -*- coding: utf-8 -*-
"""Unified pagination helper for all list APIs."""


def paginate_queryset(request, queryset):
    page = int(request.GET.get('page', request.query_params.get('page', 1)))
    page_size = int(request.GET.get('page_size', request.query_params.get('page_size', 20)))

    if page < 1:
        page = 1
    if page_size < 1:
        page_size = 20
    if page_size > 200:
        page_size = 200

    total = queryset.count()
    offset = (page - 1) * page_size
    items = queryset[offset:offset + page_size]

    return {
        'items': items,
        'total': total,
        'page': page,
        'page_size': page_size,
    }
