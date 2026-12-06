from django import forms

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
            "credit_hours": forms.NumberInput(attrs={"class": INPUT_CLASS, "min": 1}),
            "description": forms.Textarea(
                attrs={"class": INPUT_CLASS, "rows": 3, "placeholder": "Optional description"}
            ),
        }


class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ["student", "course", "status"]
        widgets = {
            "student": forms.Select(attrs={"class": SELECT_CLASS}),
            "course": forms.Select(attrs={"class": SELECT_CLASS}),
            "status": forms.Select(attrs={"class": SELECT_CLASS}),
        }


class EnrollmentStatusForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ["status"]
        widgets = {
            "status": forms.Select(attrs={"class": SELECT_CLASS}),
        }