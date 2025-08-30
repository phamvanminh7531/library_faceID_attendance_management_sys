# signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import AttendanceRecord

@receiver(post_save, sender=AttendanceRecord)
def attendance_record_changed(sender, instance, created, **kwargs):
    channel_layer = get_channel_layer()
    data = {
        "student_code": instance.student.student_id,
        "checkin_time": instance.checkin_time.strftime("%Y-%m-%d %H:%M:%S"),
        "checkout_time": instance.checkout_time.strftime("%Y-%m-%d %H:%M:%S") if instance.checkout_time else None,
        "duration_minutes": int((instance.checkout_time - instance.checkin_time).total_seconds() / 60) if instance.checkout_time else 0,
        "event": "checkin" if created else "checkout",
        "test": "signal"
    }
    print(data["student_code"])
    async_to_sync(channel_layer.group_send)(
        "attendance_group",
        {
            "type": "attendance_event",
            "data": data
        }
    )
