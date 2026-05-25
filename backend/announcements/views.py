from django.http import JsonResponse
from .models import Announcement

def announcement_list(request):
    data = list(
        Announcement.objects.values(
            'id',
            'title',
            'priority',
            'created_by'
        )
    )

    return JsonResponse({
        'results': data,
        'total_count': len(data),
        'current_page': 1
    })
