from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, username, password=None, **extra_fields):
        """
        Tạo user bình thường
        """
        if not username:
            raise ValueError("User must have a username")
        user = self.model(username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        """
        Tạo superuser (admin Django)
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("user_type", None)  # superuser không bị tính là student

        return self.create_user(username, password, **extra_fields)

    def create_student(self, username, password=None, full_name=None, student_id=None, faculty=None,
                       student_class=None, academic_year=None, **extra_fields):
        """
        Tạo user loại Student
        """
        extra_fields.setdefault("user_type", "student")
        user = self.create_user(username, password, **extra_fields)
        user.full_name = full_name
        user.student_id = student_id
        user.faculty = faculty
        user.student_class = student_class
        user.academic_year = academic_year
        user.save(using=self._db)
        return user

    def create_librarian(self, username, password=None, **extra_fields):
        """
        Tạo user loại Librarian
        """
        extra_fields.setdefault("user_type", "librarian")
        return self.create_user(username, password, **extra_fields)


class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('student', 'Student'),
        ('librarian', 'Librarian'),
    )

    user_type = models.CharField(
        max_length=20,
        choices=USER_TYPE_CHOICES,
        default='student'
    )

    # Thông tin sinh viên
    full_name = models.CharField(max_length=150, blank=True)
    student_id = models.CharField(max_length=20, blank=True, null=True, unique=True)
    faculty = models.CharField(max_length=100, blank=True, null=True)
    student_class = models.CharField(max_length=100, blank=True, null=True)
    academic_year = models.CharField(max_length=20, blank=True, null=True)

    objects = UserManager()

    def __str__(self):
        if self.is_superuser:
            return f"{self.username} (Superuser)"
        return f"{self.username} ({self.get_user_type_display()})"
