from django.utils import timezone
from django.contrib.auth.models import User
from django.db.models import Q, Count
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from common.response import success_response, error_response, get_json_body
from common.pagination import paginate_queryset
from common.permissions import IsAdmin
from .models import Announcement, AnnouncementRead, AnnouncementReceipt, get_user_department_codes
from .serializers import (
    AnnouncementSerializer, AnnouncementCreateSerializer,
    AnnouncementUpdateSerializer, AnnouncementReadSerializer,
    AnnouncementReceiptSerializer, AnnouncementStatsSerializer,
)


def _get_visible_announcements_queryset(user):
    qs = Announcement.objects.filter(status='active', archived_at__isnull=True)
    qs = qs.filter(Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now()))
    codes = get_user_department_codes(user)
    if codes is None:
        return qs
    qs = qs.filter(
        Q(target_departments__isnull=True)
        | Q(target_departments__exact=[])
        | Q(target_departments__overlap=codes)
    )
    return qs


def _can_user_see_announcement(user, announcement):
    if user.is_superuser:
        return True
    if announcement.status == 'archived' or announcement.archived_at is not None:
        return False
    if announcement.expires_at and announcement.expires_at < timezone.now():
        return False
    codes = get_user_department_codes(user)
    if codes is None:
        return True
    depts = announcement.target_departments
    if not depts:
        return True
    if codes:
        return bool(set(codes) & set(depts))
    return False


class AnnouncementListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method == 'GET':
            return [IsAdmin()]
        return [IsAdmin()]

    def get(self, request):
        qs = Announcement.objects.select_related('created_by').all()
        status = request.query_params.get('status')
        if status:
            qs = qs.filter(status=status)
        priority = request.query_params.get('priority')
        if priority:
            qs = qs.filter(priority=priority)
        keyword = request.query_params.get('keyword')
        if keyword:
            qs = qs.filter(Q(title__icontains=keyword) | Q(content__icontains=keyword))

        result = paginate_queryset(request, qs)
        result['items'] = AnnouncementSerializer(result['items'], many=True).data
        return success_response(result, request=request)

    def post(self, request):
        body = get_json_body(request)
        serializer = AnnouncementCreateSerializer(data=body, context={'request': request})
        if not serializer.is_valid():
            return error_response('参数校验失败', code=422, errors=serializer.errors, request=request)
        announcement = serializer.save()
        return success_response(AnnouncementSerializer(announcement).data, message='创建成功', code=201, request=request)


class AnnouncementDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH', 'DELETE'):
            return [IsAdmin()]
        return [IsAuthenticated()]

    def _get_announcement(self, pk):
        try:
            return Announcement.objects.select_related('created_by').get(pk=pk)
        except Announcement.DoesNotExist:
            return None

    def get(self, request, pk):
        announcement = self._get_announcement(pk)
        if not announcement:
            return error_response('公告不存在', code=404, request=request)
        if not _can_user_see_announcement(request.user, announcement):
            return error_response('无权限查看此公告', code=403, request=request)
        return success_response(AnnouncementSerializer(announcement).data, request=request)

    def put(self, request, pk):
        announcement = self._get_announcement(pk)
        if not announcement:
            return error_response('公告不存在', code=404, request=request)
        body = get_json_body(request)
        serializer = AnnouncementUpdateSerializer(announcement, data=body, partial=True)
        if not serializer.is_valid():
            return error_response('参数校验失败', code=422, errors=serializer.errors, request=request)
        serializer.save()
        return success_response(AnnouncementSerializer(announcement).data, message='更新成功', request=request)

    def delete(self, request, pk):
        announcement = self._get_announcement(pk)
        if not announcement:
            return error_response('公告不存在', code=404, request=request)
        announcement.status = 'archived'
        announcement.archived_at = timezone.now()
        announcement.save(update_fields=['status', 'archived_at'])
        return success_response(None, message='已归档', request=request)


class AnnouncementStatsView(APIView):
    permission_classes = [IsAdmin]

    def get(self, request, pk):
        try:
            announcement = Announcement.objects.get(pk=pk)
        except Announcement.DoesNotExist:
            return error_response('公告不存在', code=404, request=request)

        reads = AnnouncementRead.objects.filter(announcement=announcement).select_related('user')
        receipts = AnnouncementReceipt.objects.filter(announcement=announcement).select_related('user')

        read_users_data = []
        for r in reads:
            read_users_data.append({
                'id': r.user.id,
                'username': r.user.username,
                'email': r.user.email,
                'read_at': r.read_at.isoformat() if r.read_at else None,
            })

        receipt_users_data = []
        for r in receipts:
            receipt_users_data.append({
                'id': r.user.id,
                'username': r.user.username,
                'email': r.user.email,
                'confirmed_at': r.confirmed_at.isoformat() if r.confirmed_at else None,
                'notes': r.notes,
            })

        total_users = User.objects.filter(is_active=True).count()
        read_count = reads.count()
        receipt_count = receipts.count()

        return success_response({
            'announcement_id': announcement.id,
            'announcement_title': announcement.title,
            'total_users': total_users,
            'read_count': read_count,
            'unread_count': total_users - read_count,
            'receipt_count': receipt_count,
            'read_users': read_users_data,
            'receipt_users': receipt_users_data,
        }, request=request)


class MyAnnouncementsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = _get_visible_announcements_queryset(request.user).select_related('created_by')
        priority = request.query_params.get('priority')
        if priority:
            qs = qs.filter(priority=priority)
        keyword = request.query_params.get('keyword')
        if keyword:
            qs = qs.filter(Q(title__icontains=keyword) | Q(content__icontains=keyword))

        result = paginate_queryset(request, qs)
        data = AnnouncementSerializer(result['items'], many=True).data

        read_announcement_ids = set(
            AnnouncementRead.objects.filter(
                user=request.user,
                announcement__in=result['items']
            ).values_list('announcement_id', flat=True)
        )
        receipt_announcement_ids = set(
            AnnouncementReceipt.objects.filter(
                user=request.user,
                announcement__in=result['items']
            ).values_list('announcement_id', flat=True)
        )

        for item in data:
            item['is_read'] = item['id'] in read_announcement_ids
            item['has_receipt'] = item['id'] in receipt_announcement_ids

        return success_response({
            'items': data,
            'total': result['total'],
            'page': result['page'],
            'page_size': result['page_size'],
        }, request=request)


class AnnouncementReadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            announcement = Announcement.objects.get(pk=pk)
        except Announcement.DoesNotExist:
            return error_response('公告不存在', code=404, request=request)

        if not _can_user_see_announcement(request.user, announcement):
            return error_response('无权限操作此公告', code=403, request=request)

        obj, created = AnnouncementRead.objects.get_or_create(
            user=request.user,
            announcement=announcement,
            defaults={'read_at': timezone.now()},
        )
        return success_response({'read_at': obj.read_at.isoformat(), 'is_new': created}, message='已标记为已读', request=request)


class AnnouncementReceiptView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            announcement = Announcement.objects.get(pk=pk)
        except Announcement.DoesNotExist:
            return error_response('公告不存在', code=404, request=request)

        if not _can_user_see_announcement(request.user, announcement):
            return error_response('无权限操作此公告', code=403, request=request)

        body = get_json_body(request)
        notes = body.get('notes', '') if body else ''

        obj, created = AnnouncementReceipt.objects.get_or_create(
            user=request.user,
            announcement=announcement,
            defaults={'confirmed_at': timezone.now(), 'notes': notes},
        )
        return success_response({'confirmed_at': obj.confirmed_at.isoformat(), 'notes': obj.notes, 'is_new': created}, message='回执已确认', request=request)
