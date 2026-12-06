from django.db.models import Count
from django.shortcuts import redirect, render

from .models import Department


def department_list(request):
    departments = (
        Department.objects.annotate(
            student_count=Count("students", distinct=True),
            course_count=Count("courses", distinct=True),
        )
        .order_by("name")
    )
    return render(request, "departments/department_list.html", {"departments": departments})


def department_create(request):
    errors = {}
    values = {"name": "", "code": "", "description": ""}

    if request.method == "POST":
        values = {
            "name": request.POST.get("name", "").strip(),
            "code": request.POST.get("code", "").strip(),
            "description": request.POST.get("description", "").strip(),
        }

        if not values["name"]:
            errors["name"] = "Department name is required."
        elif len(values["name"]) > 100:
            errors["name"] = "Department name must be 100 characters or fewer."
        elif Department.objects.filter(name__iexact=values["name"]).exists():
            errors["name"] = "A department with this name already exists."

        if not values["code"]:
            errors["code"] = "Department code is required."
        elif len(values["code"]) > 20:
            errors["code"] = "Department code must be 20 characters or fewer."
        elif Department.objects.filter(code__iexact=values["code"]).exists():
            errors["code"] = "A department with this code already exists."

        if not errors:
            Department.objects.create(
                name=values["name"],
                code=values["code"].upper(),
                description=values["description"],
            )
            return redirect("departments:list")

    return render(
        request,
        "departments/department_form.html",
        {"errors": errors, "values": values},
    )