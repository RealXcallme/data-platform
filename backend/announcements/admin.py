from django.contrib import admin
from .models import Announcement


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'priority',
        'status',
        'created_by',
        'created_at'
    )

    search_fields = ('title', 'content')
    list_filter = ('priority', 'status')

# Register your models here.
