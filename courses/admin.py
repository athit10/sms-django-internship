from django.contrib import admin
from .models import Course, Enrollment


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("code", "title", "department", "credit_hours", "created_at")
    search_fields = ("title", "code")
    list_filter = ("department", "credit_hours")
    ordering = ("code",)
    list_per_page = 10
    readonly_fields = ("created_at",)
    list_select_related = ("department",)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "status", "enrolled_at")
    search_fields = (
        "student__full_name",
        "student__roll_number",
        "course__title",
        "course__code",
    )
    list_filter = ("status", "course", "enrolled_at")
    ordering = ("-enrolled_at",)
    list_per_page = 20
    readonly_fields = ("enrolled_at",)