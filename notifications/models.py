import uuid
from django.db import models
from django.contrib.auth.models import User


class Notification(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        SENDING = 'SENDING', 'Sending'
        SENT = 'SENT', 'Sent'
        FAILED = 'FAILED', 'Failed'
        PERMANENTLY_FAILED = 'PERMANENTLY_FAILED', 'Permanently Failed'

    MAX_RETRIES = 3
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,   
        editable=False,        
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications', 
    )
    title = models.CharField(max_length=255)
    message = models.TextField()  
    scheduled_time = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING, 
    )
    retry_count = models.IntegerField(default=0)
    failure_reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'scheduled_time']),
            models.Index(fields=['user', '-created_at']),
        ]

    def __str__(self):
        return f"[{self.status}] {self.title} (scheduled: {self.scheduled_time})"