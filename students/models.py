from django.db import models


class Student(models.Model):
    id = models.BigAutoField(primary_key=True)
    full_name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    roll_number = models.CharField(max_length=30, unique=True)
    department = models.ForeignKey(
        "departments.Department",
        on_delete=models.PROTECT,
        related_name="students",
    )
    date_of_birth = models.DateField()
    phone = models.CharField(max_length=15, blank=True)
    profile_image = models.ImageField(
        upload_to="students/",
        blank=True,
        null=True,
    )
    joined_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.full_name} ({self.roll_number})"