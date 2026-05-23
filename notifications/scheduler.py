import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

logger = logging.getLogger('notifications')

_scheduler = None


def start_scheduler():
    global _scheduler

    if _scheduler is not None:
        logger.warning("Scheduler already running — skipping duplicate start.")
        return
    from .services import process_pending_notifications

    _scheduler = BackgroundScheduler()

    _scheduler.add_job(
        func=process_pending_notifications, 
        trigger=IntervalTrigger(seconds=10), 
        id='process_pending_notifications',  
        name='Process pending notifications',
        replace_existing=True,  
    )

    _scheduler.start()
    logger.info("Background notification scheduler STARTED (runs every 10 seconds)")