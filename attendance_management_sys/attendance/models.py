from django.db import models
from django.conf import settings
from django.utils import timezone


class Semester(models.Model):
    """
    Quản lý học kỳ (ví dụ: 01/01/2025 – 01/05/2025)
    """
    name = models.CharField(max_length=100)  # Ví dụ: "Học kỳ 1 - 2025"
    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return f"{self.name} ({self.start_date} → {self.end_date})"


class AttendanceRule(models.Model):
    """
    Quy định giờ hợp lệ cho việc tính điểm danh theo từng học kỳ
    """
    semester = models.ForeignKey(
        Semester, 
        on_delete=models.CASCADE, 
        related_name="semester",
        help_text="Học kỳ mà quy định này áp dụng",
        default=Semester.objects.first()
    )
    start_time = models.TimeField()  # Ví dụ: 07:00
    end_time = models.TimeField()    # Ví dụ: 17:00

    def __str__(self):
        return f"{self.semester.name}: {self.start_time} → {self.end_time}"


class AttendanceRecord(models.Model):
    """
    Lưu sự kiện checkin / checkout của sinh viên
    """
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'student'}
    )
    checkin_time = models.DateTimeField(default=timezone.now)
    checkout_time = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.student.username} ({self.checkin_time} → {self.checkout_time})"

    @property
    def duration_minutes(self):
        """
        Tính số phút sinh viên ở lại trong khung giờ quy định.
        Chỉ tính khi có checkout.
        """
        if not self.checkout_time:
            return 0

        # Lấy rule đầu tiên (vd: 07:00 – 17:00)
        rule = AttendanceRule.objects.first()
        if not rule:
            return int((self.checkout_time - self.checkin_time).total_seconds() / 60)

        # Tạo copy để tránh modify instance
        checkin_date = self.checkin_time.date()
        checkout_date = self.checkout_time.date()
        
        # Giới hạn giờ trong khung rule - dùng datetime.combine thay vì timezone.datetime.combine
        from datetime import datetime, time
        
        start_dt = max(self.checkin_time, timezone.make_aware(
            datetime.combine(checkin_date, rule.start_time)
        ))
        end_dt = min(self.checkout_time, timezone.make_aware(
            datetime.combine(checkout_date, rule.end_time)
        ))

        if end_dt <= start_dt:
            return 0

        return int((end_dt - start_dt).total_seconds() / 60)

class SuspiciousAttendance(models.Model):
    """
    Lưu các event check-in nhưng không checkout (gian lận hoặc bất thường)
    """
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'student'}
    )
    checkin_time = models.DateTimeField()
    detected_at = models.DateTimeField(auto_now_add=True)  # thời điểm hệ thống phát hiện gian lận
    reason = models.CharField(max_length=255, default="Không checkout")  # mô tả lý do

    def __str__(self):
        return f"[Suspicious] {self.student.username} tại {self.checkin_time} ({self.reason})"

class AttendanceSummary(models.Model):
    """
    Tổng kết số giờ tích lũy của sinh viên trong từng học kỳ
    """
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'student'}
    )
    semester = models.ForeignKey(Semester, on_delete=models.CASCADE)
    total_minutes = models.PositiveIntegerField(default=0)  # lưu bằng phút để tính chính xác

    class Meta:
        unique_together = ('student', 'semester')

    def __str__(self):
        return f"{self.student.username} - {self.semester.name}: {self.total_minutes/60:.2f} giờ"
