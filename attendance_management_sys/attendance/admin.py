from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Semester)
admin.site.register(AttendanceRule)
admin.site.register(AttendanceRecord)
admin.site.register(SuspiciousAttendance)
admin.site.register(AttendanceSummary)
