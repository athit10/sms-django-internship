from django.db.models import Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render

from courses.models import Enrollment

from .forms import StudentForm, StudentSearchForm
from .models import Student


def student_list(request):
    form = StudentSearchForm(request.GET or None)
    students = Student.objects.select_related("department")

    if form.is_valid():
        q = form.cleaned_data.get("q")
        department = form.cleaned_data.get("department")
        status = form.cleaned_data.get("status")

        if q:
            students = students.filter(
                Q(full_name__icontains=q)
                | Q(email__icontains=q)
                | Q(roll_number__icontains=q)
            )
        if department:
            students = students.filter(department=department)
        if status == "active":
            students = students.filter(is_active=True)
        elif status == "inactive":
            students = students.filter(is_active=False)

    students = students.order_by("full_name")
    context = {
        "students": students,
        "total_students": students.count(),
        "form": form,
    }
    return render(request, "students/student_list.html", context)


def student_create(request):
    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("students:list")
    else:
        form = StudentForm()
    return render(
        request,
        "students/student_form.html",
        {"form": form, "title": "Add Student"},
    )


def student_detail(request, pk):
    enrollments_qs = Enrollment.objects.select_related("course", "course__department").order_by(
        "-enrolled_at"
    )
    student = get_object_or_404(
        Student.objects.select_related("department").prefetch_related(
            Prefetch("enrollments", queryset=enrollments_qs)
        ),
        pk=pk,
    )
    return render(
        request,
        "students/student_detail.html",
        {"student": student, "enrollments": student.enrollments.all()},
    )


def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == "POST":
        form = StudentForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            return redirect("students:detail", pk=student.pk)
    else:
        form = StudentForm(instance=student)
    return render(
        request,
        "students/student_form.html",
        {"form": form, "student": student, "title": "Edit Student"},
    )
