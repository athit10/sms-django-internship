"""ORM practice for Week 2.

Run one function at a time:
python manage.py shell -c "from orm_practice import b1; print(b1())"
"""

from datetime import date
from django.db import connection
from django.db.models import Avg, Count, F, Max, Min, Q, Sum
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from courses.models import Course, Enrollment
from departments.models import Department
from students.models import Student


def count_queries(func):
    """Helper: returns how many SQL queries func() ran (use it for A8 and A9)."""
    with CaptureQueriesContext(connection) as ctx:
        list(func())
    return len(ctx)


def b1():
    """Retrieve all students."""
    return Student.objects.all()


def b2():
    """Retrieve only active students."""
    return Student.objects.filter(is_active=True)


def b3():
    """Retrieve all students in the department whose code is CE (filter through the relationship)."""
    return Student.objects.filter(department__code="CE")


def b4():
    """Return all students ordered alphabetically by full name; break ties with roll number."""
    return Student.objects.order_by("full_name", "roll_number")


def b5():
    """Retrieve students who joined after 1 January of the current year."""
    return Student.objects.filter(joined_at__date__gt=date(2026, 1, 1))


def b6(roll_number="CS-01"):
    """Fetch one student by roll number using get(). Handle DoesNotExist safely."""
    try:
        return Student.objects.get(roll_number=roll_number)
    except Student.DoesNotExist:
        return f"No student found with roll number '{roll_number}'."


def b7(keyword="a"):
    """Find students whose full name contains an (case-insensitive)."""
    return Student.objects.filter(full_name__icontains=keyword)


def b8():
    """Retrieve the 5 most recently joined students."""
    return list(Student.objects.order_by("-joined_at")[:5])
def i1():
    """Count the students in each department."""
    return Department.objects.annotate(student_count=Count("students")).values("name", "student_count")


def i2(dept_code="CE"):
    """Retrieve all courses belonging to the CS department."""
    return Course.objects.filter(department__code=dept_code)


def i3(course_code="CE101"):
    """Find all students enrolled in one specific course (choose a course code)."""
    return Student.objects.filter(enrollments__course__code=course_code).distinct()


def i4():
    """Count the enrollments of every course."""
    return Course.objects.annotate(enrollment_count=Count("enrollments")).values("title", "enrollment_count")


def i5():
    """Retrieve students who have no enrollments."""
    return Student.objects.filter(enrollments__isnull=True)


def i6():
    """Find students who have at least one completed enrollment, without duplicates."""
    return Student.objects.filter(enrollments__status=Enrollment.Status.COMPLETED).distinct()


def i7():
    """Retrieve departments that have no courses."""
    return Department.objects.filter(courses__isnull=True)


def i8():
    """Calculate the total credit hours offered by each department."""
    return Department.objects.annotate(total_credits=Sum("courses__credit_hours")).values("name", "total_credits")
def a1():
    """Find students enrolled in more than 1 course."""
    return Student.objects.annotate(course_count=Count("enrollments", distinct=True)).filter(course_count__gt=1)


def a2(dept_code="CE", min_credits=3):
    """Retrieve courses in CE that have at least 3 credit hours."""
    return Course.objects.filter(department__code=dept_code, credit_hours__gte=min_credits)


def a3(dept_code="CE"):
    """Find inactive students OR students in CE (use Q objects)."""
    return Student.objects.filter(Q(is_active=False) | Q(department__code=dept_code))


def a4():
    """Find active students who are NOT in Civil Engineering (use ~Q or exclude)."""
    return Student.objects.filter(is_active=True).exclude(department__code="CIVIL")


def a5():
    """Return the single department with the highest student count (first() or order_by()[:1])."""
    return Department.objects.annotate(student_count=Count("students")).order_by("-student_count").first()


def a6():
    """Return all courses annotated with enrollment_count, ordered from most to least enrolled."""
    return Course.objects.annotate(enrollment_count=Count("enrollments")).order_by("-enrollment_count")


def a7():
    """Count total, active, and inactive students in one aggregate query."""
    return Student.objects.aggregate(
        total=Count("id"),
        active=Count("id", filter=Q(is_active=True)),
        inactive=Count("id", filter=Q(is_active=False)),
    )


def a8_bad():
    """Naive loop that causes N+1 queries when reading student department name."""
    students = list(Student.objects.all())
    return [f"{s.full_name} - {s.department.name}" for s in students]


def a8_good():
    """Optimized query using select_related('department') to avoid N+1 queries."""
    students = list(Student.objects.select_related("department"))
    return [f"{s.full_name} - {s.department.name}" for s in students]


def a9_bad():
    """Naive loop that causes N+1 queries when reading course enrollments."""
    courses = list(Course.objects.all())
    return [(c.title, [e.id for e in c.enrollments.all()]) for c in courses]


def a9_good():
    """Optimized query using prefetch_related('enrollments') to avoid N+1 queries."""
    courses = list(Course.objects.prefetch_related("enrollments"))
    return [(c.title, [e.id for e in c.enrollments.all()]) for c in courses]


def a10(enrollment_id, new_status):
    """Update an enrollment's status with update() and return affected row count."""
    return Enrollment.objects.filter(pk=enrollment_id).update(status=new_status)


def a11(status_to_delete="dropped"):
    """Delete enrollments matching a status (check count first or test safely)."""
    return Enrollment.objects.filter(status=status_to_delete).delete()


def a12():
    """Update a numeric field using F() expression (e.g., increment credit_hours by 1 on a test course)."""
    return Course.objects.filter(pk=1).update(credit_hours=F("credit_hours") + 1)