from urllib.parse import urlencode

from django.contrib import messages
from django.db.models import Prefetch, Q
from django.shortcuts import redirect
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from courses.models import Enrollment

from .forms import StudentForm, StudentSearchForm
from .models import Student


class StudentListView(ListView):
    model = Student
    template_name = "students/student_list.html"
    context_object_name = "students"
    paginate_by = 10

    def dispatch(self, request, *args, **kwargs):
        self.search_form = StudentSearchForm(request.GET or None)
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        qs = Student.objects.select_related("department")
        if self.search_form.is_valid():
            q = self.search_form.cleaned_data.get("q")
            department = self.search_form.cleaned_data.get("department")
            status = self.search_form.cleaned_data.get("status")
            sort = self.search_form.cleaned_data.get("sort")

            if q:
                qs = qs.filter(
                    Q(full_name__icontains=q)
                    | Q(email__icontains=q)
                    | Q(roll_number__icontains=q)
                )
            if department:
                qs = qs.filter(department=department)
            if status == "active":
                qs = qs.filter(is_active=True)
            elif status == "inactive":
                qs = qs.filter(is_active=False)

            sort_map = {
                "name_desc": ("-full_name", "-id"),
                "newest": ("-joined_at", "-id"),
                "roll": ("roll_number", "id"),
            }
            order_fields = sort_map.get(sort, ("full_name", "id"))
            return qs.order_by(*order_fields)

        return qs.order_by("full_name", "id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        paginator = context.get("paginator")
        total_count = paginator.count if paginator else self.get_queryset().count()

        query_params = {}
        for key in ("q", "department", "status", "sort"):
            val = self.request.GET.get(key, "").strip()
            if val:
                query_params[key] = val

        context["form"] = self.search_form
        context["total_students"] = total_count
        context["querystring"] = urlencode(query_params)
        return context


class StudentDetailView(DetailView):
    model = Student
    template_name = "students/student_detail.html"
    context_object_name = "student"

    def get_queryset(self):
        enrollments_qs = Enrollment.objects.select_related(
            "course", "course__department"
        ).order_by("-enrolled_at", "-id")
        return Student.objects.select_related("department").prefetch_related(
            Prefetch("enrollments", queryset=enrollments_qs)
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["enrollments"] = self.object.enrollments.all()
        return context


class StudentCreateView(CreateView):
    model = Student
    form_class = StudentForm
    template_name = "students/student_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Add Student"
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Student '{self.object.full_name}' was added.")
        return response

    def get_success_url(self):
        return reverse("students:detail", kwargs={"pk": self.object.pk})


class StudentUpdateView(UpdateView):
    model = Student
    form_class = StudentForm
    template_name = "students/student_form.html"
    context_object_name = "student"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Edit Student"
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f"Student '{self.object.full_name}' was updated.")
        return response

    def get_success_url(self):
        return reverse("students:detail", kwargs={"pk": self.object.pk})


class StudentDeleteView(DeleteView):
    model = Student
    template_name = "students/student_confirm_delete.html"
    context_object_name = "student"
    success_url = reverse_lazy("students:list")

    def form_valid(self, form):
        student_name = self.object.full_name
        try:
            response = super().form_valid(form)
            messages.success(self.request, f"Student '{student_name}' was deleted.")
            return response
        except Exception:
            messages.error(
                self.request,
                f"Cannot delete '{student_name}' due to related records.",
            )
            return redirect("students:detail", pk=self.object.pk)
