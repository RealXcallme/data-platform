# -*- coding: utf-8 -*-
"""CRUD mixins for DRF APIView — shared list/create/retrieve/update/delete logic."""

from django.shortcuts import get_object_or_404
from common.response import success_response, error_response
from common.pagination import paginate_queryset


class ListCreateMixin:
    """
    Mixin providing list() and create() for APIView subclasses.

    Subclass must define:
        - model
        - serializer_class
        - queryset (optional, defaults to model.objects.all())
        - filter_config (optional, dict for apply_filters)
        - search_fields (optional, list for keyword search)
    """
    model = None
    serializer_class = None
    queryset = None
    filter_config = None
    search_fields = None
    ordering_allowed = None
    default_ordering = '-created_at'
    list_message = 'Success'
    create_message = '创建成功'
    create_code = 201

    def get_base_queryset(self):
        if self.queryset is not None:
            return self.queryset.all()
        return self.model.objects.all()

    def apply_list_filters(self, qs, request):
        if self.filter_config:
            from common.filters import apply_filters
            qs = apply_filters(qs, request, self.filter_config)
        if self.search_fields:
            from common.filters import apply_keyword_search
            qs = apply_keyword_search(qs, request, self.search_fields)
        return qs

    def apply_list_ordering(self, qs, request):
        from common.filters import apply_ordering
        return apply_ordering(qs, request, self.ordering_allowed, self.default_ordering)

    def list(self, request):
        qs = self.get_base_queryset()
        qs = self.apply_list_filters(qs, request)
        qs = self.apply_list_ordering(qs, request)
        result = paginate_queryset(request, qs)
        result['items'] = self.serializer_class(result['items'], many=True).data
        return success_response(result, self.list_message, request=request)

    def create(self, request):
        serializer = self.serializer_class(data=request.data)
        if not serializer.is_valid():
            return error_response('参数验证失败', 400, errors=serializer.errors, request=request)
        obj = serializer.save()
        return success_response(
            self.serializer_class(obj).data,
            self.create_message,
            code=self.create_code,
            request=request,
        )


class DetailMixin:
    """
    Mixin providing retrieve/update/partial_update/delete for APIView subclasses.

    Subclass must define:
        - model
        - serializer_class
        - lookup_url_kwarg (optional, defaults to 'pk')
    """
    model = None
    serializer_class = None
    lookup_url_kwarg = 'pk'

    def get_object(self, **lookup_kwargs):
        if not lookup_kwargs:
            lookup_kwargs = {self.lookup_url_kwarg: self.kwargs.get(self.lookup_url_kwarg)}
        return get_object_or_404(self.model, **lookup_kwargs)

    def retrieve(self, request, **lookup_kwargs):
        obj = self.get_object(**lookup_kwargs)
        return success_response(self.serializer_class(obj).data, request=request)

    def update(self, request, partial=False, **lookup_kwargs):
        obj = self.get_object(**lookup_kwargs)
        serializer = self.serializer_class(obj, data=request.data, partial=partial)
        if not serializer.is_valid():
            return error_response('参数验证失败', 400, errors=serializer.errors, request=request)
        serializer.save()
        return success_response(serializer.data, '更新成功', request=request)

    def partial_update(self, request, **lookup_kwargs):
        return self.update(request, partial=True, **lookup_kwargs)

    def destroy(self, request, **lookup_kwargs):
        obj = self.get_object(**lookup_kwargs)
        obj.delete()
        return success_response(None, '删除成功', request=request)
