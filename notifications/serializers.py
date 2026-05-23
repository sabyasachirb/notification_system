from rest_framework import serializers
from django.utils import timezone
from .models import Notification


class NotificationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            'id', 'title', 'message', 'scheduled_time',
            'status', 'retry_count', 'created_at',
        ]
        read_only_fields = ['id', 'status', 'retry_count', 'created_at']

    def validate_scheduled_time(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError(
                "Scheduled time must be in the future. "
                "You cannot schedule a notification for a time that has already passed."
            )
        return value

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError("Title cannot be empty or whitespace only.")
        return value.strip()

    def validate_message(self, value):
        if not value.strip():
            raise serializers.ValidationError("Message cannot be empty or whitespace only.")
        return value.strip()


class NotificationListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = [
            'id', 'title', 'message', 'scheduled_time',
            'status', 'retry_count', 'failure_reason',
            'created_at', 'updated_at',
        ]
        read_only_fields = fields  