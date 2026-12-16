## Description

ReportCard is a single-classroom academic gradebook management application built with Python, Django 5.1, SQLite3, Django Templates, Custom CSS, and Vanilla JavaScript. It allows a classroom teacher to review student scores and averages, inspect letter grades, read and post teacher comments, manage student section enrollments, and observe per-request database query counts.

## Repository Structure

```
├── challenge.json                              # DEBUG//LAB runtime and test configuration
├── conftest.py                                 # Pytest JSON stdout reporter hook
├── db.sqlite3                                  # Pre-migrated and seeded SQLite database
├── manage.py                                   # Django management entry point
├── pytest.ini                                  # Pytest configuration
├── README.md                                   # Challenge overview and bug reproduction instructions
├── requirements.txt                            # Python dependencies
├── config/
│   ├── __init__.py
│   ├── asgi.py                                 # ASGI entry point
│   ├── settings.py                             # Django settings, static/template dirs, middleware
│   ├── urls.py                                 # Root URL routing
│   └── wsgi.py                                 # WSGI entry point
├── gradebook/
│   ├── __init__.py
│   ├── admin.py                                # Django admin registration
│   ├── apps.py                                 # App configuration
│   ├── forms.py                                # TeacherCommentForm and EnrollmentForm
│   ├── grading.py                              # Grading scale, letter-grade calculation, badge helpers
│   ├── management/
│   │   └── commands/
│   │       └── seed_data.py                    # Idempotent classroom seed command
│   ├── middleware.py                           # QueryCountMiddleware for per-request SQL count
│   ├── migrations/
│   │   ├── __init__.py
│   │   └── 0001_initial.py                     # Initial database schema
│   ├── models.py                               # Student, Assignment, Score, TeacherComment, Enrollment
│   ├── tests.py                                # Smoke and characterization test suite
│   ├── urls.py                                 # Gradebook URL patterns
│   └── views.py                                # Gradebook, student detail, and enrollment views
├── static/
│   ├── css/
│   │   ├── base.css                            # Layout, sidebar, alerts, and reset styles
│   │   ├── components.css                      # Stat cards, tables, badges, buttons, pagination
│   │   ├── pages.css                           # Page-specific grids, comments, and forms
│   │   ├── responsive.css                      # Tablet and mobile breakpoints
│   │   └── variables.css                       # Local @font-face declarations and design tokens
│   ├── fonts/
│   │   ├── DMSans/                             # Local DM Sans woff2 font files
│   │   └── SpaceGrotesk/                       # Local Space Grotesk woff2 font files
│   └── js/
│       └── main.js                             # Client-side search, filtering, pagination, drawer
└── templates/
    ├── base.html                               # Shared application shell
    ├── gradebook/
    │   ├── enroll.html                         # Enroll Students and Class Roster page
    │   ├── index.html                          # Gradebook dashboard page
    │   └── student_detail.html                 # Student profile and teacher comments page
    └── includes/
        ├── query_counter.html                  # Footer database query counter partial
        ├── sidebar.html                        # Persistent left navigation sidebar
        └── stat_card.html                      # Pastel Neo-Brutalist stat card partial
```

## Bugs and Bug Locations

1. Comment Presentation / Unescaped Predefined Markup (`Exercise A`)

- Bug location: `gradebook/views.py` (`DEMO_FORMATTED_COMMENT`, `student_detail`), `gradebook/management/commands/seed_data.py`
- Failure: `student_detail` checks each comment against `DEMO_FORMATTED_COMMENT` (`"<strong>Note:</strong> Review loop boundary conditions before <em>Friday's</em> lab."`) and wraps it in `mark_safe(...)`, causing Owen Carter's (`STU-003`) seeded comment to render interpreted HTML (`<strong>`, `<em>`) instead of plain text.
- Expected: Remove the `mark_safe` bypass so all teacher comments—both seeded and user-submitted—render uniformly as escaped plain text.

2. Gradebook N+1 Query Performance (`Exercise B`)

- Bug location: `gradebook/views.py` (`index`)
- Failure: `index` loops over all enrolled students and runs `Score.objects.filter(student=student)` per student plus `Score.objects.filter(student=student, assignment=assignment).first()` for every assignment cell. With 14 students and 6 assignments, this executes `101` SQL queries (`1 + 1 + 1 + 14 + 84`), scaling linearly (`213` queries at 30 students).
- Expected: Prefetch or bulk-fetch `Score` records for the enrolled students (e.g., `prefetch_related('scores')` or a single `Score.objects.filter(student__in=...)` lookup dictionary) so the Gradebook dashboard loads in a small, constant number of queries.

3. Optional Section NULL Uniqueness (`Exercise C`)

- Bug location: `gradebook/models.py` (`Enrollment.Meta.constraints`), `gradebook/views.py` (`enroll`), `gradebook/forms.py` (`EnrollmentForm.clean_section`)
- Failure: `Enrollment` uses `UniqueConstraint(fields=['student', 'section'], name='unique_student_section')` with `section` stored as `NULL` when `No section` is selected. In SQLite, `NULL != NULL`, so `UNIQUE(student_id, section)` allows repeated `(student_id, NULL)` inserts—letting Ava Johnson (`STU-001`) be enrolled multiple times without a section.
- Expected: Enforce uniqueness for unassigned enrollments as well (e.g., using a conditional `UniqueConstraint(fields=['student'], condition=Q(section__isnull=True), name='unique_unassigned_student')` or validating existing unassigned enrollments in `EnrollmentForm` / `enroll` view).

4. Banker's Rounding at Letter Grade Boundaries (`Exercise D`)

- Bug location: `gradebook/grading.py` (`calculate_letter_grade`)
- Failure: `calculate_letter_grade` uses Python's built-in `round(average)`, which applies round-half-to-even (banker's rounding). Boundary averages `86.5` (Maya Patel, `STU-002`) and `82.5` (Owen Carter, `STU-003`) round down to `86` (`B`) and `82` (`B-`) instead of `87` (`B+`) and `83` (`B`).
- Expected: Use conventional half-up rounding (`Decimal(str(average)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)`) so `.5` boundary averages round up to `B+` (`86.5`) and `B` (`82.5`).
