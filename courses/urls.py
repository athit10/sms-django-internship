from django.urls import path

from . import views

app_name = "courses"

urlpatterns = [
    path("", views.course_list, name="list"),
    path("create/", views.course_create, name="create"),
    path("enroll/", views.enrollment_create, name="enroll"),
    path("enrollments/<int:pk>/status/", views.enrollment_status_update, name="enrollment_status"),
    path("<int:pk>/", views.course_detail, name="detail"),
]