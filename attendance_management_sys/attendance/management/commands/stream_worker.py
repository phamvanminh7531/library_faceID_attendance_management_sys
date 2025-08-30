import asyncio
import redis
from datetime import datetime, timezone as dt_timezone
from django.core.management.base import BaseCommand
from attendance.models import AttendanceRecord
from users.models import User
from asgiref.sync import sync_to_async


class Command(BaseCommand):
    help = "Run Redis stream worker for attendance"

    async def run_worker(self):
        try:
            r = redis.Redis(host="localhost", port=6379, decode_responses=True)
            stream_key = "attendance_events"
            last_id = "0-0"

            # ⚠️ Cẩn thận: flushall() sẽ xoá toàn bộ dữ liệu Redis
            r.flushall()

            self.stdout.write(self.style.SUCCESS("Listening for Redis stream events..."))

            while True:
                try:
                    events = r.xread({stream_key: last_id}, block=2000, count=10)

                    if events:
                        for stream, messages in events:
                            for message_id, data in messages:
                                student_code = data.get("student_code")
                                try:
                                    timestamp = float(data.get("timestamp"))
                                except (TypeError, ValueError):
                                    print(f"⚠️ Invalid timestamp in event: {data}")
                                    last_id = message_id
                                    continue

                                # Luôn giữ UTC trong DB
                                event_time = datetime.fromtimestamp(timestamp)  # naive datetime (VN giờ)

                                print(f"Processing message {message_id}: {data}")

                                key = f"attendance_status:{student_code}"
                                checkin_time = r.get(key)

                                student = await sync_to_async(
                                    User.objects.filter(student_id=student_code, user_type="student").first
                                )()
                                if student is None:
                                    print("⚠️ Sinh viên chưa đăng ký trong cơ sở dữ liệu!!")
                                    last_id = message_id
                                    continue

                                if checkin_time is None:
                                    # ✅ Checkin
                                    r.set(key, timestamp)

                                    await sync_to_async(AttendanceRecord.objects.create)(
                                        student=student,
                                        checkin_time=event_time
                                    )
                                    print(f"[CHECKIN] {student_code} at {event_time.isoformat()}")

                                else:
                                    # ✅ Checkout
                                    checkin_time = float(checkin_time)
                                    checkin_dt = datetime.fromtimestamp(checkin_time)

                                    record = await sync_to_async(
                                        lambda: AttendanceRecord.objects.filter(
                                            student=student,
                                            checkin_time=checkin_dt,
                                            checkout_time__isnull=True
                                        ).first()
                                    )()

                                    if record:
                                        record.checkout_time = event_time
                                        await sync_to_async(record.save)()

                                        duration = (event_time - record.checkin_time).total_seconds() / 60
                                        print(f"=> Total valid minutes: {duration:.2f}")

                                        # Xoá key để cho phép checkin lại
                                        r.delete(key)
                                    else:
                                        print(f"⚠️ No matching AttendanceRecord found for checkout {student_code}")
                                        r.delete(key)

                                last_id = message_id

                except redis.RedisError as e:
                    print(f"Redis error: {e}")
                    await asyncio.sleep(5)
                except Exception as e:
                    print(f"Unexpected error: {e}")
                    await asyncio.sleep(1)

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Failed to start worker: {e}"))

    def handle(self, *args, **kwargs):
        try:
            asyncio.run(self.run_worker())
        except KeyboardInterrupt:
            self.stdout.write(self.style.SUCCESS("Worker stopped by user"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Worker failed: {e}"))
