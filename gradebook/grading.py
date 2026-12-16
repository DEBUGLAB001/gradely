GRADING_SCALE = [
    ('A+', 97, '97–100'),
    ('A', 93, '93–96'),
    ('A-', 90, '90–92'),
    ('B+', 87, '87–89'),
    ('B', 83, '83–86'),
    ('B-', 80, '80–82'),
    ('C+', 77, '77–79'),
    ('C', 73, '73–76'),
    ('C-', 70, '70–72'),
    ('D+', 67, '67–69'),
    ('D', 63, '63–66'),
    ('D-', 60, '60–62'),
    ('F', 0, 'Below 60'),
]


def calculate_letter_grade(average):
    if average is None:
        return '—'
    rounded_score = round(average)
    for letter, threshold, _ in GRADING_SCALE:
        if rounded_score >= threshold:
            return letter
    return 'F'


def grade_badge_class(letter):
    if not letter or letter == '—':
        return 'grade-neutral'
    prefix = letter[0].upper()
    mapping = {
        'A': 'grade-a',
        'B': 'grade-b',
        'C': 'grade-c',
        'D': 'grade-d',
        'F': 'grade-f',
    }
    return mapping.get(prefix, 'grade-neutral')
