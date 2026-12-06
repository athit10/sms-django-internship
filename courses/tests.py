from datetime import date

from django.test import TestCase
from django.urls import reverse

from departments.models import Department
from students.models import Student

from .models import Course, Enrollment


class SMSRoutesTestCase(TestCase):
    def setUp(self):
        self.dept = Department.objects.create(
            name="Computer Engineering",
            code="CE",
            description="Computer engineering department",
        )
        self.student = Student.objects.create(
            full_name="Aarav Sharma",
            email="aarav@example.com",
            roll_number="CE-01",
            department=self.dept,
            date_of_birth=date(2002, 5, 10),
        )
        self.course = Course.objects.create(
            title="Data Structures",
            code="CS201",
            department=self.dept,
            credit_hours=3,
        )

    def test_department_routes(self):
        res = self.client.get(reverse("departments:list"))
        self.assertEqual(res.status_code, 200)

        res_create = self.client.post(
            reverse("departments:create"),
            {"name": "Electronics", "code": "EX", "description": "Electronics dept"},
        )
        self.assertRedirects(res_create, reverse("departments:list"))
        self.assertTrue(Department.objects.filter(code="EX").exists())

    def test_student_routes(self):
        self.assertEqual(self.client.get(reverse("students:list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("students:create")).status_code, 200)
        self.assertEqual(
            self.client.get(reverse("students:detail", args=[self.student.pk])).status_code,
            200,
        )
        self.assertEqual(
            self.client.get(reverse("students:update", args=[self.student.pk])).status_code,
            200,
        )

    def test_course_and_enrollment_routes(self):
        self.assertEqual(self.client.get(reverse("courses:list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("courses:create")).status_code, 200)
        self.assertEqual(
            self.client.get(reverse("courses:detail", args=[self.course.pk])).status_code,
            200,
        )

        enroll_res = self.client.post(
            reverse("courses:enroll"),
            {
                "student": self.student.pk,
                "course": self.course.pk,
                "status": Enrollment.Status.ENROLLED,
            },
        )
        self.assertRedirects(
            enroll_res, reverse("courses:detail", args=[self.course.pk])
        )

        enrollment = Enrollment.objects.get(student=self.student, course=self.course)
        status_res = self.client.post(
            reverse("courses:enrollment_status", args=[enrollment.pk]),
            {"status": Enrollment.Status.COMPLETED},
        )
        self.assertRedirects(
            status_res, reverse("courses:detail", args=[self.course.pk])
        )
        enrollment.refresh_from_db()
        self.assertEqual(enrollment.status, Enrollment.Status.COMPLETED)
