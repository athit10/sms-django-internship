# Week 3 Testing Checklist - Student Management System

## 1. Departments CRUD & Constraints
- [ ] Create department with unique code and name; verify redirect and success message.
- [ ] Reject duplicate department code or name (case-insensitive) on create and edit.
- [ ] View department detail with associated students and courses.
- [ ] Attempt deleting a department with students; verify deletion is blocked (ProtectedError) with an error message and redirect to department detail.
- [ ] Delete a department with no students; verify removal and redirect to department list.

## 2. Students CRUD, Validation, Search, Filter, Sort & Pagination
- [ ] Create student with valid details and optional profile image; verify redirect and success message.
- [ ] Reject future or today's date of birth (DOB >= today).
- [ ] Reject duplicate email or roll number (case-insensitive).
- [ ] Reject invalid phone number (digits only with optional leading +).
- [ ] Test search, department filter, status filter, sorting, and pagination while preserving query parameters.
- [ ] Edit and delete student records with confirmation and PRG redirects.

## 3. Courses & Enrollments
- [ ] Create course with unique code and credit hours between 1 and 6; reject out-of-range credits or duplicate codes.
- [ ] Edit and delete courses; verify related enrollments behave as expected.
- [ ] Enroll an active student into a course; verify inactive students are excluded from enrollment choices.
- [ ] Reject duplicate (student, course) enrollment.
- [ ] Update enrollment status and delete enrollments cleanly.

## 4. Home Dashboard & Shared UI
- [ ] Verify `/` renders total students, active students, total departments, total courses, total enrollments, and recent lists.
- [ ] Verify flash messages display and clear on reload.
- [ ] Run `python manage.py check` with zero issues.
