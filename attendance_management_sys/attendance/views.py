from django.shortcuts import render
from users.models import User

# Create your views here.
def home(request):
    return render(request, "attendance/base.html")

def student_list(request):
    # Lấy danh sách tất cả student
    students = User.objects.filter(user_type='student')

    context = {
        'student_lists': students
    }
    return render(request, "attendance/students.html", context)


def attendance_page(request):
    return render(request, "attendance/attendance_page.html")