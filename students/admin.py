from django.contrib import admin
from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("full_name", "roll_number", "email", "department", "is_active")
    search_fields = ("full_name", "email", "roll_number")
    list_filter = ("department", "is_active", "joined_at")
    ordering = ("full_name",)
    list_per_page = 15
    readonly_fields = ("joined_at",)
    list_select_related = ("department",)