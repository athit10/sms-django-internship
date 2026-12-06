from django import forms

from .models import Student


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        # Aafno Student model ko exact fields rakha (e.g., full_name, email, department, photo, is_active)
        fields = ["full_name", "department", "is_active"]