from django.contrib import admin
from .models import Announcement, AnnouncementRead, AnnouncementReceipt


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'title', 'priority', 'status', 'created_by',
        'created_at', 'expires_at', 'archived_at',
    )
    search_fields = ('title', 'content')
    list_filter = ('priority', 'status', 'created_at')
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('created_by',)


@admin.register(AnnouncementRead)
class AnnouncementReadAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'announcement', 'read_at')
    search_fields = ('user__username', 'announcement__title')
    list_filter = ('read_at',)
    date_hierarchy = 'read_at'


@admin.register(AnnouncementReceipt)
class AnnouncementReceiptAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'announcement', 'confirmed_at', 'notes')
    search_fields = ('user__username', 'announcement__title')
    list_filter = ('confirmed_at',)
    date_hierarchy = 'confirmed_at'
