from django.shortcuts import render

from courses.models import Course, Enrollment
from departments.models import Department
from students.models import Student


def home(request):
    context = {
        "total_students": Student.objects.count(),
        "active_students": Student.objects.filter(is_active=True).count(),
        "total_departments": Department.objects.count(),
        "total_courses": Course.objects.count(),
        "total_enrollments": Enrollment.objects.count(),
        "recent_students": Student.objects.select_related("department").order_by(
            "-joined_at", "-id"
        )[:5],
        "recent_enrollments": Enrollment.objects.select_related(
            "student", "course"
        ).order_by("-enrolled_at", "-id")[:5],
    }
    return render(request, "dashboard.html", context)
