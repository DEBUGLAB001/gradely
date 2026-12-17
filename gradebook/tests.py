from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from gradebook.grading import calculate_letter_grade
from gradebook.models import Enrollment, Student


class BugVerificationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_data')
        cls.teacher = get_user_model().objects.get(username='sarah@gradely.local')

    def setUp(self):
        self.client.force_login(self.teacher)

    def test_bug_01_comment_plain_text_rendering(self):
        owen = Student.objects.get(student_id='STU-003')
        response = self.client.get(reverse('gradebook:student_detail', args=[owen.id]))
        self.assertEqual(response.status_code, 200)
        body = response.content.decode('utf-8')
        self.assertNotIn('<strong>Note:</strong>', body, 'Expected escaped plain text, got raw HTML')
        self.assertIn('&lt;strong&gt;Note:&lt;/strong&gt;', body)

    def test_bug_02_gradebook_query_efficiency(self):
        with CaptureQueriesContext(connection) as ctx:
            response = self.client.get(reverse('gradebook:index'))
        self.assertEqual(response.status_code, 200)
        self.assertLessEqual(len(ctx), 10, f'Expected <= 10 queries, got {len(ctx)}')

    def test_bug_03_optional_section_duplicate_prevention(self):
        ava = Student.objects.get(student_id='STU-001')
        self.assertEqual(Enrollment.objects.filter(student=ava, section__isnull=True).count(), 1)

        url = reverse('gradebook:enroll')
        self.client.post(url, {'student': ava.id, 'section': ''}, follow=True)
        self.assertEqual(
            Enrollment.objects.filter(student=ava, section__isnull=True).count(),
            1,
            'Expected duplicate unassigned enrollment to be rejected',
        )

    def test_bug_04_half_up_letter_grade_rounding(self):
        self.assertEqual(calculate_letter_grade(86.5), 'B+')
        self.assertEqual(calculate_letter_grade(82.5), 'B')
