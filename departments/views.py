from django.db.models import Count
from django.shortcuts import redirect, render

from .forms import DepartmentForm
from .models import Department


def department_list(request):
    departments = Department.objects.annotate(student_count=Count("students")).order_by("name")
    return render(request, "departments/department_list.html", {"departments": departments})


def department_create(request):
    if request.method == "POST":
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("departments:list")
    else:
        form = DepartmentForm()
    return render(request, "departments/department_form.html", {"form": form})