from django.urls import path

from .views import home, student_list, attendance_page

urlpatterns = [
    path('', student_list),
    path('attendance/', attendance_page),

    
]