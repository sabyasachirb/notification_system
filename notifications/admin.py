from django.contrib import admin
from .models import Notification

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'title', 'status', 'retry_count', 'scheduled_time']
    list_filter = ['status']
    search_fields = ['title', 'message']