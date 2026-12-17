# Gradely — Classroom Gradebook Management

Gradely is a single-classroom gradebook management application built with Python, Django, SQLite3, Django Templates, HTML5, CSS3, and Vanilla JavaScript. Classroom teachers use it to review enrolled students and assignment scores, track student averages and letter grades, read and post teacher comments, manage classroom section enrollments, and monitor database query counts per page.

Our QA team found four bugs in this application. None of them crash the server—instead, each bug quietly miscalculates boundary letter grades, executes far too many database queries, allows duplicate unassigned enrollments, or renders markup in a teacher comment.

Your job is to explore the app, see how each feature works, figure out why these four bugs happen, and fix them without breaking any normal features.

---

### BUG-01: Teacher Comment Renders HTML Markup Instead of Plain Text

**Problem:** On **Owen Carter's** student profile, one of the existing teacher comments renders with bold and italicized formatting (**Note:** and *Friday's*) instead of displaying the literal text. All teacher comments should be presented consistently as plain text without interpreting HTML tags.

**How to identify it:**
1. Open the Live Preview and sign in using the teacher credentials (`sarah@gradely.local` / `Gradely@2026`) to reach the **Gradebook** dashboard (`/`).
2. Click **Owen Carter** (`STU-003`) to open his student profile (`/students/3/`).
3. Look at the **Teacher Comments** panel on the right:
   - The `Dec 8, 2026` comment displays **`Note:`** in bold and *`Friday's`* in italics instead of literal plain text.
4. Submit a new comment using the **Add a comment** form (for example, `<b>Test</b>`) and click **Post Comment**:
   - Newly submitted comments display literally as plain text (`<b>Test</b>`).

> **Note**
>
> User-submitted comments are already escaped properly. Only the seeded demonstration comment renders with HTML formatting.

*Owen Carter's profile showing the `Dec 8, 2026` comment rendered with bold and italicized HTML markup instead of plain text:*
![BUG-01 Comment Renders HTML Markup](https://cdn.debuglab.online/Lab/gradely/uploads/bug_01_comment_markup.png)

**Why this matters:** Mixing raw markup rendering into comment output creates inconsistent presentation and risks unintended HTML interpretation if untrusted content ever reaches that rendering path.

**Your task:** Ensure all teacher comments are rendered uniformly as escaped plain text.

---

### BUG-02: Gradebook Dashboard Executes Excessive Database Queries

**Problem:** Loading the **Gradebook** dashboard (`/`) with 14 enrolled students and 6 assignments executes **101** database queries for a single page load. As more students or assignments are added, the query count climbs rapidly instead of staying small and constant.

**How to identify it:**
1. Open the **Gradebook** dashboard (`/`).
2. Scroll to the bottom-right of the **Student Performance** table footer and check the **Database queries** counter:
   - With 14 students and 6 assignments, it reports **`Database queries: 101`**.
3. Compare this with **Enroll Students** (`/enroll/`), which reports `Database queries: 4`, and **Student Profile** (`/students/2/`), which reports `Database queries: 5`.

> **Note**
>
> The displayed scores, averages, and summary statistics on the Gradebook page are accurate, but the page triggers separate database queries for each student and assignment cell.

*Gradebook dashboard footer reporting `Database queries: 101` for 14 students and 6 assignments on a single page load:*
![BUG-02 Excessive Gradebook Database Queries](https://cdn.debuglab.online/Lab/gradely/uploads/bug_02_gradebook_queries.png)

**Why this matters:** Per-row and per-cell database queries degrade page load times and database performance as class sizes and assignment counts grow.

**Your task:** Optimize the Gradebook data loading so it fetches students, assignments, and scores efficiently in a small, constant number of queries without changing the displayed data.

---

### BUG-03: Students Without an Assigned Section Can Be Enrolled Repeatedly

**Problem:** On the **Enroll Students** page (`/enroll/`), **Ava Johnson** (`STU-001`) starts with one enrollment and no assigned section (`Unassigned`). If you enroll Ava again while leaving **Section** set to `No section`, the application accepts the submission and creates duplicate `Unassigned` enrollment records for her in the **Class Roster**.

**How to identify it:**
1. Click **Enroll Students** in the left sidebar (`/enroll/`).
2. Look at the **Class Roster** table on the right:
   - **Ava Johnson** (`STU-001`) appears once with the **`Unassigned`** badge (`Total Enrollments` = `14`, `Unassigned` = `1`).
3. In **Add to Classroom** on the left:
   - Select **Ava Johnson STU-001** in **Student**.
   - Leave **Section (optional)** on **No section**.
   - Click **+ Enroll Student**.
4. Repeat step 3 one more time:
   - Both submissions show **`Enrolled.`**.
   - **Total Enrollments** rises to `16`, **Unassigned** rises to `3`, and **Ava Johnson** appears three times in **Class Roster**.
5. Now select **Maya Patel STU-002** with **Section A** and click **+ Enroll Student**:
   - This duplicate is rejected with `Maya Patel is already enrolled in Section A.`

> **Note**
>
> Duplicate enrollments are only blocked when a specific section (`Section A`, `Section B`, or `Section C`) is chosen. Leaving the section blank bypasses the duplicate check.

*Class Roster showing Ava Johnson's initial `Unassigned` enrollment before submitting repeat unassigned enrollments:*
![BUG-03 Initial Unassigned Enrollment](https://cdn.debuglab.online/Lab/gradely/uploads/bug_03_unassigned_initial.png)

*Class Roster after submitting Ava Johnson twice more with `No section`, showing 3 `Unassigned` rows and `Total Enrollments` raised to `16`:*
![BUG-03 Duplicate Unassigned Enrollments](https://cdn.debuglab.online/Lab/gradely/uploads/bug_03_unassigned_duplicates.png)

**Why this matters:** A student should not be enrolled multiple times into the same classroom without a section, which inflates enrollment totals and clutters the class roster.

**Your task:** Prevent duplicate unassigned enrollments for the same student so each student can only hold one unassigned enrollment record, matching the behavior for assigned sections.

---

### BUG-04: Half-Point Averages Round to the Lower Letter Grade at Boundaries

**Problem:** Under the classroom grading policy, numerical averages ending in `.5` should round up using conventional half-up rounding to determine the letter grade. Instead, boundary averages like `86.5%` and `82.5%` round down to the even integer, assigning a lower letter grade than expected.

**How to identify it:**
1. Open the **Gradebook** dashboard (`/`).
2. Check **Maya Patel** (`STU-002`):
   - Her **Average** is **`86.5%`**, but her **Grade** badge shows **`B`** instead of **`B+`**.
3. Check **Owen Carter** (`STU-003`):
   - His **Average** is **`82.5%`**, but his **Grade** badge shows **`B-`** instead of **`B`**.
4. Expand **Grading Scale Reference** at the bottom of the Gradebook page:
   - `B+` is `87–89`, `B` is `83–86`, and `B-` is `80–82`.
5. Click **Maya Patel** or **Owen Carter** to open their student profiles—the same boundary letter grade appears on their profile summary card and assignment breakdown footer.

> **Note**
>
> Averages that do not land on an even `.5` boundary (such as Ethan Brooks at `95.2%` -> `A` or Liam Chen at `88.8%` -> `B+`) already receive the expected letter grade.

*Gradebook table showing Maya Patel (`86.5%`) assigned `B` instead of `B+` and Owen Carter (`82.5%`) assigned `B-` instead of `B`:*
![BUG-04 Gradebook Boundary Rounding](https://cdn.debuglab.online/Lab/gradely/uploads/bug_04_gradebook_boundaries.png)

*Maya Patel's student profile showing `86.5%` paired with a `B` letter grade instead of `B+`:*
![BUG-04 Maya Patel Profile Grade](https://cdn.debuglab.online/Lab/gradely/uploads/bug_04_maya_profile_grade.png)

**Why this matters:** Students at exact half-point grade boundaries (`86.5%`, `82.5%`) unfairly receive a lower letter grade on their report cards than the academic policy specifies.

**Your task:** Update the letter-grade calculation to use conventional half-up rounding so `.5` boundary averages round up to the next integer before mapping to a letter grade.

---

## 2. Get Familiar With the Application

Gradely runs as a single Django process backed by SQLite (`db.sqlite3`).

### What You Can Do in the App
- **Gradebook Dashboard (`/`):** View 8 live class summary cards (**Total Students**, **Assignments**, **Class Average**, **Highest Average**, **A Grades**, **B Grades**, **C Grades**, **At Risk**), search students by name or ID, filter by letter grade group, paginate through the spreadsheet table, and expand the **Grading Scale Reference**.
- **Student Profile (`/students/<student_id>/`):** Inspect an individual student's average, letter grade, completed assignment count, per-assignment score and progress bar breakdown, and read or post **Teacher Comments**.
- **Enroll Students (`/enroll/`):** Enroll students into the classroom with an optional section (`No section`, `Section A`, `Section B`, `Section C`), search the **Class Roster**, and paginate through enrollment records.
- **Database Query Counter:** View the live `Database queries: N` count in the footer of every page.

---

## 3. Expected Behaviour After Fixing the Bugs

Once all four bugs are fixed, the application should behave as follows:

- **Safe Plain-Text Comments:** All teacher comments—including seeded comments—render as escaped plain text without interpreting HTML markup.
- **Efficient Gradebook Queries:** Loading the Gradebook dashboard executes a small, constant number of database queries regardless of student and assignment count.
- **Consistent Enrollment Uniqueness:** Students cannot be enrolled multiple times with `No section`, while assigned section uniqueness continues to be enforced.
- **Half-Up Letter Grade Rounding:** `86.5%` maps to **`B+`** and `82.5%` maps to **`B`** consistently across the Gradebook and Student Profile pages.
- **No Regressions:** Searching, grade filtering, pagination, comment validation, and enrollment feedback continue to work normally.

---

### Teacher Login Credentials & Sample Records

| Field | Value | Usage |
| :--- | :--- | :--- |
| **Teacher Email** | `sarah@gradely.local` | Sign in on the Gradely `/login/` screen |
| **Password** | `Gradely@2026` | Sign in on the Gradely `/login/` screen |
| **Maya Patel** | `STU-002` | Average `86.5%` (expected `B+`, `Section A`) |
| **Owen Carter** | `STU-003` | Average `82.5%` (expected `B`, `Section B`) |
| **Ava Johnson** | `STU-001` | Initial `Unassigned` enrollment |
| **Start Server** | `python manage.py runserver 0.0.0.0:8000` | Starts the Django application |
| **Run Tests** | `pytest` | Runs the test suite and outputs JSON results |
# gradely
