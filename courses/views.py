from django.db import IntegrityError
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CourseForm, EnrollmentForm, EnrollmentStatusForm
from .models import Course, Enrollment


def course_list(request):
    courses = (
        Course.objects.select_related("department")
        .annotate(enrollment_count=Count("enrollments"))
        .order_by("title")
    )
    return render(request, "courses/course_list.html", {"courses": courses})


def course_create(request):
    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("courses:list")
    else:
        form = CourseForm()
    return render(request, "courses/course_form.html", {"form": form})


def course_detail(request, pk):
    course = get_object_or_404(Course.objects.select_related("department"), pk=pk)
    enrollments = course.enrollments.select_related("student").order_by("-enrolled_at")
    return render(
        request,
        "courses/course_detail.html",
        {"course": course, "enrollments": enrollments},
    )


def enrollment_create(request):
    if request.method == "POST":
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                return redirect("courses:detail", pk=form.instance.course.pk)
            except IntegrityError:
                form.add_error(None, "This student is already enrolled in this course.")
    else:
        form = EnrollmentForm()
    return render(request, "courses/enrollment_form.html", {"form": form})


def enrollment_status_update(request, pk):
    enrollment = get_object_or_404(Enrollment.objects.select_related("course", "student"), pk=pk)
    if request.method == "POST":
        form = EnrollmentStatusForm(request.POST, instance=enrollment)
        if form.is_valid():
            form.save()
            return redirect("courses:detail", pk=enrollment.course.pk)
    else:
        form = EnrollmentStatusForm(instance=enrollment)
    return render(
        request,
        "courses/enrollment_status_form.html",
        {"form": form, "enrollment": enrollment},
    )