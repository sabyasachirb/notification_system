import logging
import random
from django.utils import timezone
from django.db import transaction

import notifications
from .models import Notification

logger = logging.getLogger('notifications')


def process_pending_notifications():
    now = timezone.now()

    with transaction.atomic():
        pending_notifications = Notification.objects.select_for_update(
            skip_locked=True
        ).filter(
            status=Notification.Status.PENDING,
            scheduled_time__lte=now, 
        )

        notifications = list(pending_notifications)
        count = len(notifications)
        logger.info(f"Found {count} pending notification(s) to process.")

        for notification in notifications:
            send_notification(notification)


def send_notification(notification):
    notification.status = Notification.Status.SENDING
    notification.save()

    logger.info(
        f" Attempting to send notification {notification.id} "
        f" title='{notification.title}' "
        f" user={notification.user_id} "
        f" attempt={notification.retry_count + 1}/{Notification.MAX_RETRIES}"
    )

    try:
        simulate_send(notification)


        notification.status = Notification.Status.SENT
        notification.failure_reason = None 
        notification.save()

        logger.info(f"Notification {notification.id} sent successfully!")

    except Exception as e:
        notification.retry_count += 1
        notification.failure_reason = str(e)

        if notification.retry_count >= Notification.MAX_RETRIES:
            notification.status = Notification.Status.PERMANENTLY_FAILED
            logger.error(
                f"Notification {notification.id} PERMANENTLY FAILED "
                f"after {notification.retry_count} attempts. "
                f"Last error: {e}"
            )
        else:
            notification.status = Notification.Status.FAILED
            logger.warning(
                f"Notification {notification.id} FAILED "
                f"(attempt {notification.retry_count}/{Notification.MAX_RETRIES}). "
                f"Error: {e}"
            )

        notification.save()


def simulate_send(notification):
    if random.random() < 0.2:
        raise Exception(
            "Simulated delivery failure: external service temporarily unavailable"
        )

    logger.info(
        f"[SIMULATED] Notification delivered to user {notification.user_id}: "
        f"'{notification.title}'"
    )