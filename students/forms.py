from datetime import date

from django import forms

from departments.models import Department

from .models import Student

INPUT = (
    "block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm "
    "text-slate-900 shadow-sm focus:border-indigo-500 focus:outline-none "
    "focus:ring-2 focus:ring-indigo-200"
)
FILE_INPUT = (
    "block w-full text-sm text-slate-600 file:mr-4 file:rounded-lg file:border-0 "
    "file:bg-indigo-50 file:px-4 file:py-2 file:text-sm file:font-semibold "
    "file:text-indigo-700 hover:file:bg-indigo-100"
)
CHECKBOX = "h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"


class StudentSearchForm(forms.Form):
    STATUS_CHOICES = [
        ("", "All statuses"),
        ("active", "Active"),
        ("inactive", "Inactive"),
    ]

    q = forms.CharField(
        required=False,
        max_length=100,
        label="Search",
        widget=forms.TextInput(
            attrs={"class": INPUT, "placeholder": "Name, email or roll number"}
        ),
    )
    department = forms.ModelChoiceField(
        queryset=Department.objects.order_by("name"),
        required=False,
        empty_label="All departments",
        widget=forms.Select(attrs={"class": INPUT}),
    )
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": INPUT}),
    )

    def clean_q(self):
        return self.cleaned_data["q"].strip()


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            "full_name",
            "email",
            "roll_number",
            "department",
            "date_of_birth",
            "phone",
            "profile_image",
            "is_active",
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": INPUT, "placeholder": "Full name"}),
            "email": forms.EmailInput(
                attrs={"class": INPUT, "placeholder": "name@example.com"}
            ),
            "roll_number": forms.TextInput(
                attrs={"class": INPUT, "placeholder": "e.g. ROLL-001"}
            ),
            "department": forms.Select(attrs={"class": INPUT}),
            "date_of_birth": forms.DateInput(
                attrs={"type": "date", "class": INPUT}, format="%Y-%m-%d"
            ),
            "phone": forms.TextInput(
                attrs={"class": INPUT, "placeholder": "Digits only"}
            ),
            "profile_image": forms.FileInput(
                attrs={"class": FILE_INPUT, "accept": "image/*"}
            ),
            "is_active": forms.CheckboxInput(attrs={"class": CHECKBOX}),
        }
        labels = {
            "full_name": "Full name",
            "date_of_birth": "Date of birth",
            "profile_image": "Profile image",
            "is_active": "Active student",
        }

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()

    def clean_date_of_birth(self):
        dob = self.cleaned_data.get("date_of_birth")
        if dob and dob >= date.today():
            raise forms.ValidationError("Date of birth must be in the past.")
        return dob
    
    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if phone and not phone.lstrip("+").isdigit():
            raise forms.ValidationError("Use digits only, with an optional leading +.")
        return phone
