from urllib.parse import urlencode, urlparse, urlunparse, parse_qsl

from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.core.signing import TimestampSigner
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.safestring import mark_safe

from .forms import EnrollmentForm, LoginForm, TeacherCommentForm
from .grading import GRADING_SCALE, calculate_letter_grade, grade_badge_class
from .models import Assignment, Enrollment, Score, Student, TeacherComment


AVATAR_COLORS = [
    'avatar-lavender',
    'avatar-pistachio',
    'avatar-peach',
    'avatar-blue',
]

DEMO_FORMATTED_COMMENT = (
    "<strong>Note:</strong> Review loop boundary conditions before <em>Friday's</em> lab."
)


def _format_score(value):
    if value is None:
        return '—'
    if float(value).is_integer():
        return str(int(value))
    return f'{value:.1f}'


def _section_badge_class(section):
    mapping = {
        'Section A': 'section-a',
        'Section B': 'section-b',
        'Section C': 'section-c',
    }
    return mapping.get(section, 'section-unassigned')


def _append_auth_token(url, token):
    if not token:
        return url
    parsed = urlparse(url)
    params = dict(parse_qsl(parsed.query))
    params['_auth'] = token
    return urlunparse(parsed._replace(query=urlencode(params)))


def login_view(request):
    if request.user.is_authenticated:
        return redirect('gradebook:index')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            identifier = form.cleaned_data['username'].strip()
            User = get_user_model()
            matched = (
                User.objects.filter(username__iexact=identifier).first()
                or User.objects.filter(email__iexact=identifier).first()
            )
            username = matched.username if matched else identifier
            user = authenticate(
                request,
                username=username,
                password=form.cleaned_data['password'],
            )
            if user is not None:
                login(request, user)
                token = TimestampSigner().sign(str(user.pk))
                next_url = request.GET.get('next') or request.POST.get('next') or reverse('gradebook:index')
                return redirect(_append_auth_token(next_url, token))
            form.add_error(None, 'Invalid email or password. Please try again.')
    else:
        form = LoginForm()

    return render(request, 'gradebook/login.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('gradebook:login')


@login_required
def index(request):
    assignments = list(Assignment.objects.order_by('display_order', 'id'))
    enrolled_students = list(
        Student.objects.filter(enrollments__isnull=False)
        .distinct()
        .order_by('student_id')
    )
    Enrollment.objects.exists()

    student_rows = []
    averages = []
    a_count = 0
    b_count = 0
    c_count = 0
    at_risk_count = 0

    for idx, student in enumerate(enrolled_students):
        student_scores = list(Score.objects.filter(student=student))
        if student_scores:
            avg = sum(s.marks for s in student_scores) / len(student_scores)
        else:
            avg = None

        cells = []
        for assignment in assignments:
            score_obj = Score.objects.filter(
                student=student,
                assignment=assignment,
            ).first()
            marks = score_obj.marks if score_obj else None
            cells.append(
                {
                    'marks': _format_score(marks),
                    'is_low': marks is not None and marks < 70,
                    'is_missing': marks is None,
                }
            )

        letter = calculate_letter_grade(avg)
        if avg is not None:
            averages.append(avg)
        if letter.startswith('A'):
            a_count += 1
        elif letter.startswith('B'):
            b_count += 1
        elif letter.startswith('C'):
            c_count += 1
        elif letter.startswith('D') or letter == 'F':
            at_risk_count += 1

        student_rows.append(
            {
                'student': student,
                'avatar_class': AVATAR_COLORS[idx % len(AVATAR_COLORS)],
                'cells': cells,
                'average': f'{avg:.1f}%' if avg is not None else '—',
                'average_num': avg,
                'letter_grade': letter,
                'grade_group': letter[0] if letter != '—' else '',
                'badge_class': grade_badge_class(letter),
            }
        )

    class_avg = f'{(sum(averages) / len(averages)):.1f}%' if averages else '0.0%'
    highest_avg = f'{max(averages):.1f}%' if averages else '0.0%'

    context = {
        'active_nav': 'gradebook',
        'assignments': assignments,
        'student_rows': student_rows,
        'total_students': len(student_rows),
        'total_assignments': len(assignments),
        'class_average': class_avg,
        'highest_average': highest_avg,
        'a_grades': a_count,
        'b_grades': b_count,
        'c_grades': c_count,
        'at_risk': at_risk_count,
        'grading_scale': GRADING_SCALE,
    }
    return render(request, 'gradebook/index.html', context)


@login_required
def student_detail(request, student_id):
    student = get_object_or_404(Student, pk=student_id)

    if request.method == 'POST':
        form = TeacherCommentForm(request.POST)
        if form.is_valid():
            TeacherComment.objects.create(
                student=student,
                text=form.cleaned_data['text'],
            )
            messages.success(request, 'Comment added successfully.')
            target = reverse('gradebook:student_detail', args=[student.id])
            token = request.GET.get('_auth') or request.POST.get('_auth')
            return redirect(_append_auth_token(target, token))
    else:
        form = TeacherCommentForm()

    assignments = list(Assignment.objects.order_by('display_order', 'id'))
    scores_map = {
        s.assignment_id: s.marks
        for s in Score.objects.filter(student=student)
    }

    assignment_rows = []
    scored_values = []
    for assignment in assignments:
        marks = scores_map.get(assignment.id)
        if marks is not None:
            scored_values.append(marks)
            pct = min(100, max(0, (marks / assignment.maximum_marks) * 100))
        else:
            pct = 0
        assignment_rows.append(
            {
                'title': assignment.title,
                'marks': _format_score(marks),
                'maximum_marks': assignment.maximum_marks,
                'percentage': round(pct, 1),
                'is_missing': marks is None,
            }
        )

    avg = (sum(scored_values) / len(scored_values)) if scored_values else None
    letter = calculate_letter_grade(avg)

    enrollments = list(student.enrollments.all())
    assigned_sections = [e.section for e in enrollments if e.section]
    section_label = assigned_sections[0] if assigned_sections else 'Unassigned'

    raw_comments = list(student.comments.all())
    comments_list = []
    for comment in raw_comments:
        is_demo = comment.text == DEMO_FORMATTED_COMMENT
        comments_list.append(
            {
                'author_name': comment.author_name,
                'created_at': comment.created_at,
                'rendered_text': mark_safe(DEMO_FORMATTED_COMMENT) if is_demo else comment.text,
            }
        )

    avatar_index = (student.id - 1) % len(AVATAR_COLORS)
    context = {
        'active_nav': 'gradebook',
        'student': student,
        'avatar_class': AVATAR_COLORS[avatar_index],
        'section_label': section_label,
        'average_display': f'{avg:.1f}%' if avg is not None else '—',
        'letter_grade': letter,
        'badge_class': grade_badge_class(letter),
        'completed_count': len(scored_values),
        'total_assignments': len(assignments),
        'completed_display': f'{len(scored_values)}/{len(assignments)}',
        'assignment_rows': assignment_rows,
        'comments': comments_list,
        'comment_count': len(comments_list),
        'form': form,
    }
    return render(request, 'gradebook/student_detail.html', context)


@login_required
def enroll(request):
    if request.method == 'POST':
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            student = form.cleaned_data['student']
            section = form.cleaned_data['section']
            try:
                with transaction.atomic():
                    Enrollment.objects.create(student=student, section=section)
                messages.success(request, 'Enrolled.')
                target = reverse('gradebook:enroll')
                token = request.GET.get('_auth') or request.POST.get('_auth')
                return redirect(_append_auth_token(target, token))
            except IntegrityError:
                form.add_error(
                    None,
                    f'{student.full_name} is already enrolled in {section}.',
                )
    else:
        default_student = Student.objects.filter(student_id='STU-015').first()
        initial = {'student': default_student.id} if default_student else {}
        form = EnrollmentForm(initial=initial)

    enrollments = list(
        Enrollment.objects.select_related('student').order_by('enrolled_at', 'id')
    )
    roster_rows = []
    sections_seen = set()
    unassigned_count = 0

    for idx, enrollment in enumerate(enrollments):
        if enrollment.section:
            sections_seen.add(enrollment.section)
        else:
            unassigned_count += 1
        roster_rows.append(
            {
                'student': enrollment.student,
                'section': enrollment.section or 'Unassigned',
                'section_class': _section_badge_class(enrollment.section),
                'enrolled_at': enrollment.enrolled_at,
                'avatar_class': AVATAR_COLORS[idx % len(AVATAR_COLORS)],
            }
        )

    context = {
        'active_nav': 'enroll',
        'form': form,
        'roster_rows': roster_rows,
        'total_enrollments': len(roster_rows),
        'sections_count': len(sections_seen),
        'unassigned_count': unassigned_count,
    }
    return render(request, 'gradebook/enroll.html', context)
