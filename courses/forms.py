from django import forms
from django.apps import apps

from .models import Course, Enrollment

INPUT_CLASS = (
    "w-full rounded-lg border border-slate-300 px-3 py-2 text-sm "
    "focus:border-indigo-500 focus:outline-none"
)
SELECT_CLASS = (
    "w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm "
    "focus:border-indigo-500 focus:outline-none"
)


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["code", "title", "department", "credit_hours", "description"]
        widgets = {
            "code": forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "e.g. CS101"}),
            "title": forms.TextInput(attrs={"class": INPUT_CLASS, "placeholder": "Course title"}),
            "department": forms.Select(attrs={"class": SELECT_CLASS}),
            "credit_hours": forms.NumberInput(
                attrs={"class": INPUT_CLASS, "min": 1, "max": 6}
            ),
            "description": forms.Textarea(
                attrs={"class": INPUT_CLASS, "rows": 3, "placeholder": "Optional description"}
            ),
        }

    def clean_code(self):
        code = (self.cleaned_data.get("code") or "").strip().upper()
        if not code:
            raise forms.ValidationError("Course code is required.")

        qs = Course.objects.filter(code__iexact=code)
        if self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("A course with this code already exists.")
        return code

    def clean_credit_hours(self):
        credits = self.cleaned_data.get("credit_hours")
        if credits is None or not (1 <= credits <= 6):
            raise forms.ValidationError("Credit hours must be between 1 and 6.")
        return credits


class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ["student", "course", "status"]
        widgets = {
            "student": forms.Select(attrs={"class": SELECT_CLASS}),
            "course": forms.Select(attrs={"class": SELECT_CLASS}),
            "status": forms.Select(attrs={"class": SELECT_CLASS}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        Student = apps.get_model("students", "Student")
        active_qs = Student.objects.filter(is_active=True).order_by("full_name", "id")
        if self.instance.pk and self.instance.student_id:
            active_qs = (active_qs | Student.objects.filter(pk=self.instance.student_id)).distinct()
        self.fields["student"].queryset = active_qs


class EnrollmentStatusForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ["status"]
        widgets = {
            "status": forms.Select(attrs={"class": SELECT_CLASS}),
        }
