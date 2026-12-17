from urllib.parse import urlencode

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from departments.models import Department

from .forms import CourseForm, EnrollmentForm, EnrollmentStatusForm
from .models import Course, Enrollment


def course_list(request):
    q = (request.GET.get("q") or "").strip()
    department_id = (request.GET.get("department") or "").strip()
    sort = (request.GET.get("sort") or "").strip()

    courses_qs = (
        Course.objects.select_related("department")
        .annotate(enrollment_count=Count("enrollments"))
    )

    if q:
        courses_qs = courses_qs.filter(
            Q(code__icontains=q) | Q(title__icontains=q)
        )
    if department_id.isdigit():
        courses_qs = courses_qs.filter(department_id=int(department_id))

    sort_map = {
        "code": ("code", "id"),
        "credits": ("-credit_hours", "title", "id"),
        "popular": ("-enrollment_count", "title", "id"),
    }
    courses_qs = courses_qs.order_by(*sort_map.get(sort, ("title", "id")))

    paginator = Paginator(courses_qs, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    query_params = {}
    for key, val in [("q", q), ("department", department_id), ("sort", sort)]:
        if val:
            query_params[key] = val

    context = {
        "courses": page_obj.object_list,
        "page_obj": page_obj,
        "is_paginated": page_obj.has_other_pages(),
        "total_courses": paginator.count,
        "departments": Department.objects.order_by("name"),
        "q": q,
        "selected_department": int(department_id) if department_id.isdigit() else None,
        "sort": sort,
        "querystring": urlencode(query_params),
    }
    return render(request, "courses/course_list.html", context)


def course_create(request):
    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save()
            messages.success(request, f"Course '{course.title}' was created successfully.")
            return redirect("courses:detail", pk=course.pk)
    else:
        form = CourseForm()
    return render(request, "courses/course_form.html", {"form": form, "title": "Add Course"})


def course_detail(request, pk):
    course = get_object_or_404(Course.objects.select_related("department"), pk=pk)
    enrollments = course.enrollments.select_related("student").order_by("-enrolled_at", "-id")
    return render(
        request,
        "courses/course_detail.html",
        {"course": course, "enrollments": enrollments},
    )


def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            course = form.save()
            messages.success(request, f"Course '{course.title}' was updated successfully.")
            return redirect("courses:detail", pk=course.pk)
    else:
        form = CourseForm(instance=course)
    return render(
        request,
        "courses/course_form.html",
        {"form": form, "course": course, "title": "Edit Course"},
    )


def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == "POST":
        title = course.title
        course.delete()
        messages.success(request, f"Course '{title}' was deleted.")
        return redirect("courses:list")
    return render(
        request,
        "courses/course_confirm_delete.html",
        {"course": course, "enrollment_count": course.enrollments.count()},
    )


def enrollment_list(request):
    enrollments = (
        Enrollment.objects.select_related("student", "course", "course__department")
        .order_by("-enrolled_at", "-id")
    )
    return render(
        request,
        "courses/enrollment_list.html",
        {"enrollments": enrollments},
    )


def enrollment_create(request):
    if request.method == "POST":
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            try:
                enrollment = form.save(commit=False)
                enrollment.full_clean()
                enrollment.save()
                messages.success(request, "Enrollment created successfully.")
                return redirect("courses:enrollment_list")
            except (IntegrityError, ValidationError) as exc:
                msg = (
                    exc.messages[0]
                    if isinstance(exc, ValidationError) and exc.messages
                    else "This student is already enrolled in this course."
                )
                form.add_error(None, msg)
    else:
        form = EnrollmentForm()
    return render(
        request,
        "courses/enrollment_form.html",
        {"form": form, "title": "New Enrollment"},
    )


def enrollment_update(request, pk):
    enrollment = get_object_or_404(
        Enrollment.objects.select_related("student", "course"), pk=pk
    )
    if request.method == "POST":
        form = EnrollmentForm(request.POST, instance=enrollment)
        if form.is_valid():
            try:
                updated = form.save(commit=False)
                updated.full_clean()
                updated.save()
                messages.success(request, "Enrollment updated successfully.")
                return redirect("courses:enrollment_list")
            except (IntegrityError, ValidationError) as exc:
                msg = (
                    exc.messages[0]
                    if isinstance(exc, ValidationError) and exc.messages
                    else "This student is already enrolled in this course."
                )
                form.add_error(None, msg)
    else:
        form = EnrollmentForm(instance=enrollment)
    return render(
        request,
        "courses/enrollment_form.html",
        {"form": form, "enrollment": enrollment, "title": "Edit Enrollment"},
    )


def enrollment_status_update(request, pk):
    enrollment = get_object_or_404(
        Enrollment.objects.select_related("course", "student"), pk=pk
    )
    if request.method == "POST":
        form = EnrollmentStatusForm(request.POST, instance=enrollment)
        if form.is_valid():
            form.save()
            messages.success(request, "Enrollment status updated.")
            return redirect("courses:detail", pk=enrollment.course.pk)
    else:
        form = EnrollmentStatusForm(instance=enrollment)
    return render(
        request,
        "courses/enrollment_status_form.html",
        {"form": form, "enrollment": enrollment},
    )


def enrollment_delete(request, pk):
    enrollment = get_object_or_404(
        Enrollment.objects.select_related("student", "course"), pk=pk
    )
    if request.method == "POST":
        enrollment.delete()
        messages.success(request, "Enrollment removed.")
        return redirect("courses:enrollment_list")
    return render(
        request,
        "courses/enrollment_confirm_delete.html",
        {"enrollment": enrollment},
    )
