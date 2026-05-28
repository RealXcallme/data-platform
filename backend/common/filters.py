# -*- coding: utf-8 -*-
"""Unified filter helpers — apply common filter patterns to Django QuerySets."""


def apply_filters(queryset, request, filter_config):
    for field, config in filter_config.items():
        value = _get_param(request, field)
        if value in (None, '', []):
            continue

        lookup = config if isinstance(config, str) else config.get('lookup', field)
        cast = config.get('cast') if isinstance(config, dict) else None

        if cast:
            try:
                value = cast(value)
            except (ValueError, TypeError):
                continue

        if lookup == 'icontains':
            queryset = queryset.filter(**{f'{field}__icontains': value})
        elif lookup == 'in':
            values = value if isinstance(value, (list, tuple)) else [v.strip() for v in value.split(',') if v.strip()]
            if values:
                queryset = queryset.filter(**{f'{field}__in': values})
        elif lookup in ('gte', 'lte', 'gt', 'lt'):
            queryset = queryset.filter(**{f'{field}__{lookup}': value})
        else:
            queryset = queryset.filter(**{field: value})

    return queryset


def apply_date_range(queryset, request, field='created_at', param_prefix=''):
    start_key = f'{param_prefix}start_date' if param_prefix else 'start_date'
    end_key = f'{param_prefix}end_date' if param_prefix else 'end_date'

    start = _get_param(request, start_key)
    end = _get_param(request, end_key)

    if start:
        queryset = queryset.filter(**{f'{field}__gte': start})
    if end:
        queryset = queryset.filter(**{f'{field}__lte': end})

    return queryset


def apply_ordering(queryset, request, allowed_fields=None, default='-created_at'):
    ordering = _get_param(request, 'ordering')
    if ordering and allowed_fields:
        clean = ordering.lstrip('-')
        if clean not in allowed_fields:
            ordering = default
    if not ordering:
        ordering = default
    return queryset.order_by(ordering)


def apply_keyword_search(queryset, request, search_fields, param='keyword'):
    keyword = _get_param(request, param)
    if not keyword:
        return queryset

    from django.db.models import Q
    q = Q()
    for f in search_fields:
        q |= Q(**{f'{f}__icontains': keyword})
    return queryset.filter(q)


def _get_param(request, key):
    if hasattr(request, 'query_params'):
        return request.query_params.get(key)
    return request.GET.get(key)
