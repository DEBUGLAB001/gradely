from datetime import datetime, timezone as dt_timezone

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from gradebook.models import Assignment, Enrollment, Score, Student, TeacherComment


ASSIGNMENTS_DATA = [
    ('Quiz 1', 'Quiz 1', 100, 1),
    ('Quiz 2', 'Quiz 2', 100, 2),
    ('Homework 1', 'HW 1', 100, 3),
    ('Homework 2', 'HW 2', 100, 4),
    ('Midterm', 'Midterm', 100, 5),
    ('Project', 'Project', 100, 6),
]

ENROLLED_STUDENTS_DATA = [
    ('STU-001', 'Ava', 'Johnson', None, datetime(2026, 9, 1, 9, 0, tzinfo=dt_timezone.utc), [92, 88, 95, 90, 94, 93]),
    ('STU-002', 'Maya', 'Patel', 'Section A', datetime(2026, 9, 1, 9, 15, tzinfo=dt_timezone.utc), [88, 85, 90, 84, 87, 85]),
    ('STU-003', 'Owen', 'Carter', 'Section B', datetime(2026, 9, 2, 10, 0, tzinfo=dt_timezone.utc), [80, 84, 83, 82, 86, 80]),
    ('STU-004', 'Ethan', 'Brooks', 'Section C', datetime(2026, 9, 2, 10, 30, tzinfo=dt_timezone.utc), [95, 92, 96, 94, 98, 96]),
    ('STU-005', 'Sophia', 'Williams', 'Section A', datetime(2026, 9, 3, 9, 0, tzinfo=dt_timezone.utc), [78, 82, 75, 80, 79, 77]),
    ('STU-006', 'Liam', 'Chen', 'Section B', datetime(2026, 9, 4, 11, 0, tzinfo=dt_timezone.utc), [90, 88, 85, 89, 91, 90]),
    ('STU-007', 'Isabella', 'Garcia', 'Section C', datetime(2026, 9, 4, 11, 30, tzinfo=dt_timezone.utc), [94, 91, 93, 92, 95, 94]),
    ('STU-008', 'Noah', 'Anderson', 'Section A', datetime(2026, 9, 5, 9, 0, tzinfo=dt_timezone.utc), [74, 76, 72, 75, 78, 74]),
    ('STU-009', 'Amelia', 'Wilson', 'Section B', datetime(2026, 9, 5, 9, 30, tzinfo=dt_timezone.utc), [84, 86, 82, 85, 88, 84]),
    ('STU-010', 'Lucas', 'Martin', 'Section C', datetime(2026, 9, 6, 10, 0, tzinfo=dt_timezone.utc), [79, 81, 77, 80, 82, 78]),
    ('STU-011', 'Charlotte', 'Davis', 'Section A', datetime(2026, 9, 6, 10, 15, tzinfo=dt_timezone.utc), [91, 89, 92, 90, 93, 91]),
    ('STU-012', 'Arjun', 'Sharma', 'Section B', datetime(2026, 9, 7, 9, 0, tzinfo=dt_timezone.utc), [85, 87, 84, 86, 88, 85]),
    ('STU-013', 'Emily', 'Thompson', 'Section C', datetime(2026, 9, 7, 9, 45, tzinfo=dt_timezone.utc), [71, 73, 70, 72, 75, 74]),
    ('STU-014', 'Daniel', 'Kim', 'Section A', datetime(2026, 9, 8, 10, 0, tzinfo=dt_timezone.utc), [83, 85, 81, 84, 86, 83]),
]

AVAILABLE_STUDENTS_DATA = [
    ('STU-015', 'Olivia', 'Brown'),
    ('STU-016', 'Aditya', 'Singh'),
    ('STU-017', 'James', 'Miller'),
]

COMMENTS_DATA = [
    (
        'STU-002',
        'Sarah Mitchell',
        'Great job on your code structure! Your functions are well-organized and easy to follow.',
        datetime(2026, 12, 10, 14, 30, tzinfo=dt_timezone.utc),
    ),
    (
        'STU-002',
        'Sarah Mitchell',
        'Solid understanding of programming fundamentals. Keep building on this foundation!',
        datetime(2026, 12, 3, 11, 15, tzinfo=dt_timezone.utc),
    ),
    (
        'STU-003',
        'Sarah Mitchell',
        '<strong>Note:</strong> Review loop boundary conditions before <em>Friday\'s</em> lab.',
        datetime(2026, 12, 8, 16, 0, tzinfo=dt_timezone.utc),
    ),
    (
        'STU-003',
        'Sarah Mitchell',
        'Steady improvement in problem-solving approach during pair programming.',
        datetime(2026, 12, 1, 10, 45, tzinfo=dt_timezone.utc),
    ),
    (
        'STU-001',
        'Sarah Mitchell',
        'Consistently submits thorough, well-tested solutions ahead of schedule.',
        datetime(2026, 12, 9, 15, 20, tzinfo=dt_timezone.utc),
    ),
    (
        'STU-005',
        'Sarah Mitchell',
        'Encouraged to attend office hours for extra practice on recursion.',
        datetime(2026, 12, 7, 13, 10, tzinfo=dt_timezone.utc),
    ),
]


class Command(BaseCommand):
    help = 'Seed initial classroom, assignment, score, enrollment, and comment data.'

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        teacher, created = User.objects.get_or_create(
            username='sarah@gradely.local',
            defaults={
                'email': 'sarah@gradely.local',
                'first_name': 'Sarah',
                'last_name': 'Mitchell',
            },
        )
        if created or not teacher.check_password('Gradely@2026'):
            teacher.set_password('Gradely@2026')
            teacher.save()

        assignments = []
        for title, short_title, max_marks, order in ASSIGNMENTS_DATA:
            assignment, _ = Assignment.objects.update_or_create(
                title=title,
                defaults={
                    'short_title': short_title,
                    'maximum_marks': max_marks,
                    'display_order': order,
                },
            )
            assignments.append(assignment)

        for student_id, first_name, last_name, section, enrolled_at, marks_list in ENROLLED_STUDENTS_DATA:
            student, _ = Student.objects.update_or_create(
                student_id=student_id,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                },
            )
            if not Enrollment.objects.filter(student=student).exists():
                Enrollment.objects.create(
                    student=student,
                    section=section,
                    enrolled_at=enrolled_at,
                )
            for assignment, marks in zip(assignments, marks_list):
                Score.objects.update_or_create(
                    student=student,
                    assignment=assignment,
                    defaults={'marks': marks},
                )

        for student_id, first_name, last_name in AVAILABLE_STUDENTS_DATA:
            Student.objects.update_or_create(
                student_id=student_id,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name,
                },
            )

        for student_id, author_name, text, created_at in COMMENTS_DATA:
            student = Student.objects.get(student_id=student_id)
            TeacherComment.objects.get_or_create(
                student=student,
                text=text,
                defaults={
                    'author_name': author_name,
                    'created_at': created_at,
                },
            )

        self.stdout.write(self.style.SUCCESS('Seeded Gradely database successfully.'))
