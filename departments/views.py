from django.contrib import messages
from django.db.models import Count, ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from .forms import DepartmentForm
from .models import Department


def department_list(request):
    departments = (
        Department.objects.annotate(
            student_count=Count("students", distinct=True),
            course_count=Count("courses", distinct=True),
        )
        .order_by("name", "id")
    )
    return render(
        request,
        "departments/department_list.html",
        {"departments": departments},
    )


def department_detail(request, pk):
    department = get_object_or_404(Department, pk=pk)
    students = department.students.order_by("full_name", "id")
    courses = department.courses.order_by("title", "id")
    return render(
        request,
        "departments/department_detail.html",
        {
            "department": department,
            "students": students,
            "courses": courses,
        },
    )


def department_create(request):
    if request.method == "POST":
        form = DepartmentForm(request.POST)
        if form.is_valid():
            department = form.save()
            messages.success(request, f"Department '{department.name}' was created successfully.")
            return redirect("departments:detail", pk=department.pk)
    else:
        form = DepartmentForm()

    return render(
        request,
        "departments/department_form.html",
        {"form": form, "title": "Add Department"},
    )


def department_update(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == "POST":
        form = DepartmentForm(request.POST, instance=department)
        if form.is_valid():
            department = form.save()
            messages.success(request, f"Department '{department.name}' was updated successfully.")
            return redirect("departments:detail", pk=department.pk)
    else:
        form = DepartmentForm(instance=department)

    return render(
        request,
        "departments/department_form.html",
        {"form": form, "department": department, "title": "Edit Department"},
    )


def department_delete(request, pk):
    department = get_object_or_404(Department, pk=pk)
    if request.method == "POST":
        try:
            department.delete()
        except ProtectedError:
            messages.error(
                request,
                f"Cannot delete '{department.name}': students are still assigned to it.",
            )
            return redirect("departments:detail", pk=department.pk)

        messages.success(request, f"Department '{department.name}' was deleted.")
        return redirect("departments:list")

    context = {
        "department": department,
        "student_count": department.students.count(),
        "course_count": department.courses.count(),
    }
    return render(request, "departments/department_confirm_delete.html", context)