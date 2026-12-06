"""ORM practice for Week 2.
Run one function at a time:
python manage.py shell -c "from orm_practice import b1; print(b1())"
"""
from datetime import date

from django.db import connection, transaction
from django.db.models import Avg, Count, F, Max, Min, Q, Sum
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from courses.models import Course, Enrollment
from departments.models import Department
from students.models import Student


def count_queries(func):
    """Helper: returns how many SQL queries func() ran (use it for A8 and A9)."""
    with CaptureQueriesContext(connection) as ctx:
        result = func()
    return result, len(ctx)


def example_1():
    """EXAMPLE: courses worth 4 or more credit hours, ordered by title."""
    return Course.objects.filter(credit_hours__gte=4).order_by("title")


def example_2():
    """EXAMPLE: how many enrollments have the status 'completed'."""
    return Enrollment.objects.filter(status=Enrollment.Status.COMPLETED).count()


# --- Basic queries (B1 - B8) ---


def b1():
    """B1: Retrieve all students."""
    # Printed result (20 students): [<Student: Athit Rijal (1)>, <Student: Manish Shah (2)>, ..., <Student: Angel Roka (20)>]
    return Student.objects.all()


def b2():
    """B2: Retrieve only active students."""
    return Student.objects.filter(is_active=True)


def b3():
    """B3: Retrieve all students in the department whose code is CS (filter through the relationship)."""
    return Student.objects.filter(department__code="CS")


def b4():
    """B4: Return all students ordered alphabetically by full name; break ties with roll number."""
    return Student.objects.order_by("full_name", "roll_number")


def b5():
    """B5: Retrieve students who joined after 1 January of the current year."""
    start_of_year = timezone.make_aware(
        timezone.datetime(timezone.now().year, 1, 1, 0, 0, 0)
    )
    return Student.objects.filter(joined_at__gt=start_of_year)


def b6(roll_number="CE-01"):
    """B6: Fetch one student by roll number using get(). Handle DoesNotExist safely."""
    try:
        return Student.objects.get(roll_number=roll_number)
    except Student.DoesNotExist:
        return f"No student found with roll number '{roll_number}'."


def b7(substring="a"):
    """B7: Find students whose full name contains a substring (case-insensitive)."""
    return Student.objects.filter(full_name__icontains=substring)


def b8():
    """B8: Retrieve the 5 most recently joined students."""
    return list(Student.objects.order_by("-joined_at")[:5])


# --- Intermediate queries (I1 - I8) ---


def i1():
    """I1: Count the students in each department."""
    # Printed result: [{'name': 'Computer Engineering', 'student_count': 4}, {'name': 'Civil Engineering', 'student_count': 6}, {'name': 'Hydropower Engineering', 'student_count': 4}, {'name': 'Mechanical Engineering', 'student_count': 6}]
    return Department.objects.annotate(student_count=Count("students")).values(
        "name", "student_count"
    )


def i2():
    """I2: Retrieve all courses belonging to the CS department."""
    return Course.objects.filter(department__code="CS")


def i3(course_code="CS201"):
    """I3: Find all students enrolled in one specific course (distinct)."""
    return Student.objects.filter(enrollments__course__code=course_code).distinct()


def i4():
    """I4: Count the enrollments of every course (including 0)."""
    return Course.objects.annotate(enrollment_count=Count("enrollments")).order_by("title")


def i5():
    """I5: Retrieve students who have no enrollments."""
    return Student.objects.filter(enrollments__isnull=True)


def i6():
    """I6: Find students who have at least one completed enrollment, without duplicates."""
    return Student.objects.filter(
        enrollments__status=Enrollment.Status.COMPLETED
    ).distinct()


def i7():
    """I7: Retrieve departments that have no courses."""
    return Department.objects.filter(courses__isnull=True)


def i8():
    """I8: Calculate the total credit hours offered by each department."""
    return Department.objects.annotate(
        total_credits=Sum("courses__credit_hours")
    ).values("name", "total_credits")


# --- Advanced / Aggregation / Optimization queries (A1 - A12) ---


def a1():
    """A1: Using Q objects: students who are inactive or belong to department MATH."""
    return Student.objects.filter(Q(is_active=False) | Q(department__code="MATH"))


def a2():
    """A2: Using Q with ~ (NOT): active students whose name starts with A and who are not in CS."""
    return Student.objects.filter(
        Q(is_active=True) & Q(full_name__istartswith="A") & ~Q(department__code="CS")
    )


def a3():
    """A3: Using F(): add 1 credit hour to every CS course in a single UPDATE query, then revert."""
    with transaction.atomic():
        updated_count = Course.objects.filter(department__code="CS").update(
            credit_hours=F("credit_hours") + 1
        )
        Course.objects.filter(department__code="CS").update(
            credit_hours=F("credit_hours") - 1
        )
    return updated_count


def a4():
    """A4: Using F() in annotate(): annotate each course with credits_doubled and order desc."""
    return Course.objects.annotate(
        credits_doubled=F("credit_hours") * 2
    ).order_by("-credits_doubled")


def a5():
    """A5: Using aggregate(): return count, average, minimum and maximum of credit hours."""
    # Printed result: {'count': 10, 'average': 3.2, 'minimum': 2, 'maximum': 4}
    return Course.objects.aggregate(
        count=Count("id"),
        average=Avg("credit_hours"),
        minimum=Min("credit_hours"),
        maximum=Max("credit_hours"),
    )


def a6(min_enrollments=3):
    """A6: Find courses that have more than N enrollments."""
    return Course.objects.annotate(num_enrollments=Count("enrollments")).filter(
        num_enrollments__gt=min_enrollments
    )


def a7():
    """A7: Find the top 3 courses by number of enrollments."""
    return Course.objects.annotate(num_enrollments=Count("enrollments")).order_by(
        "-num_enrollments", "title"
    )[:3]


def a8():
    """A8: Using select_related(): list every student's name with department name (1 query)."""
    # Printed result: query_count == 1
    def _run():
        qs = Student.objects.select_related("department").order_by("full_name")
        return [(s.full_name, s.department.name) for s in qs]

    rows, query_count = count_queries(_run)
    return {"rows": rows, "query_count": query_count}


def a9():
    """A9: Using prefetch_related(): print titles of enrolled courses per student (<= 3 queries)."""
    # Printed result: query_count == 3
    def _run():
        qs = Student.objects.prefetch_related("enrollments__course").order_by("full_name")
        return {
            s.full_name: [e.course.title for e in s.enrollments.all()]
            for s in qs
        }

    data, query_count = count_queries(_run)
    return {"enrollments_by_student": data, "query_count": query_count}


def a10():
    """A10: Reverse ForeignKey queries using related_name managers."""
    dept = Department.objects.first()
    course = Course.objects.first()
    student = Student.objects.first()
    return {
        "dept_students": dept.students.all() if dept else Student.objects.none(),
        "dept_courses": dept.courses.all() if dept else Course.objects.none(),
        "course_enrollments": course.enrollments.all()
        if course
        else Enrollment.objects.none(),
        "student_enrollments": student.enrollments.all()
        if student
        else Enrollment.objects.none(),
    }


def a11():
    """A11: Find students with 2 or more enrollments that are not dropped."""
    return Student.objects.annotate(
        active_learning_count=Count(
            "enrollments",
            filter=~Q(enrollments__status=Enrollment.Status.DROPPED),
        )
    ).filter(active_learning_count__gte=2)


def a12():
    """A12: Using values() and annotate(Avg(...)): average course credit hours per department."""
    return (
        Department.objects.annotate(avg_credits=Avg("courses__credit_hours"))
        .values("name", "avg_credits")
        .order_by("name")
    )
