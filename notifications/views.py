from datetime import timedelta

from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.utils import timezone
import logging
from .models import Notification
from .serializers import NotificationCreateSerializer, NotificationListSerializer

logger = logging.getLogger('notifications')


class NotificationListCreateView(generics.ListCreateAPIView):
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return NotificationCreateSerializer
        return NotificationListSerializer

    def get_queryset(self):
        queryset = Notification.objects.filter(user=self.request.user)
        status_filter = self.request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter.upper())

        return queryset

    def perform_create(self, serializer):
        notification = serializer.save(user=self.request.user)
        logger.info(
            f"Notification created: id={notification.id}, "
            f"user={self.request.user.username}, "
            f"scheduled_time={notification.scheduled_time}"
        )


class NotificationDetailView(generics.RetrieveAPIView):
    serializer_class = NotificationListSerializer
    lookup_field = 'pk' 

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)


class NotificationRetryView(APIView):
    def post(self, request, pk):
        notification = get_object_or_404(
            Notification, pk=pk, user=request.user
        )

        if notification.status == Notification.Status.PERMANENTLY_FAILED:
            return Response(
                {
                    'error': 'This notification has permanently failed after '
                             f'{Notification.MAX_RETRIES} retry attempts and cannot be retried.'
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if notification.status != Notification.Status.FAILED:
            return Response(
                {
                    'error': f'Only failed notifications can be retried. '
                             f'Current status: {notification.status}'
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        notification.status = Notification.Status.PENDING
        notification.scheduled_time = timezone.now() - timedelta(seconds=1)
        notification.save()

        logger.info(
            f"Notification {notification.id} queued for retry "
            f"(attempt {notification.retry_count + 1}/{Notification.MAX_RETRIES})"
        )

        return Response(
            NotificationListSerializer(notification).data,
            status=status.HTTP_200_OK,
        )


class NotificationCancelView(APIView):

    def post(self, request, pk):
        notification = get_object_or_404(
            Notification, pk=pk, user=request.user
        )

        if notification.status != Notification.Status.PENDING:
            return Response(
                {
                    'error': f'Only pending notifications can be cancelled. '
                             f'Current status: {notification.status}'
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        notification.status = Notification.Status.PERMANENTLY_FAILED
        notification.failure_reason = 'Cancelled by user.'
        notification.save()

        logger.info(f"Notification {notification.id} cancelled by user {request.user.username}")

        return Response(
            NotificationListSerializer(notification).data,
            status=status.HTTP_200_OK,
        )