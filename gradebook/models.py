from django.db import models
from django.utils import timezone


class Student(models.Model):
    student_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['student_id']

    def __str__(self):
        return f'{self.full_name} ({self.student_id})'

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    @property
    def initials(self):
        first = self.first_name[0].upper() if self.first_name else ''
        last = self.last_name[0].upper() if self.last_name else ''
        return f'{first}{last}'


class Assignment(models.Model):
    title = models.CharField(max_length=100, unique=True)
    short_title = models.CharField(max_length=30, blank=True)
    maximum_marks = models.PositiveIntegerField(default=100)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order', 'id']

    def __str__(self):
        return self.title

    @property
    def header_label(self):
        return self.short_title or self.title


class Score(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='scores',
    )
    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name='scores',
    )
    marks = models.FloatField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'assignment'],
                name='unique_student_assignment_score',
            )
        ]

    def __str__(self):
        return f'{self.student.student_id} - {self.assignment.title}: {self.marks}'


class TeacherComment(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='comments',
    )
    author_name = models.CharField(max_length=100, default='Sarah Mitchell')
    text = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-created_at', '-id']

    def __str__(self):
        return f'Comment for {self.student.student_id} by {self.author_name}'


class Enrollment(models.Model):
    SECTION_CHOICES = [
        ('Section A', 'Section A'),
        ('Section B', 'Section B'),
        ('Section C', 'Section C'),
    ]

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='enrollments',
    )
    section = models.CharField(
        max_length=20,
        choices=SECTION_CHOICES,
        null=True,
        blank=True,
    )
    enrolled_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['enrolled_at', 'id']
        constraints = [
            models.UniqueConstraint(
                fields=['student', 'section'],
                name='unique_student_section',
            )
        ]

    def __str__(self):
        section_label = self.section or 'Unassigned'
        return f'{self.student.full_name} - {section_label}'
