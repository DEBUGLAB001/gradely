from django import forms

from .models import Enrollment, Student


class LoginForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(
            attrs={
                'class': 'form-input',
                'placeholder': 'sarah@gradely.local',
                'autocomplete': 'username',
            }
        ),
        error_messages={'required': 'Please enter your email or username.'},
    )
    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(
            attrs={
                'class': 'form-input',
                'placeholder': 'Enter your password',
                'autocomplete': 'current-password',
            }
        ),
        error_messages={'required': 'Please enter your password.'},
    )


class TeacherCommentForm(forms.Form):
    text = forms.CharField(
        max_length=500,
        required=True,
        widget=forms.Textarea(
            attrs={
                'rows': 3,
                'maxlength': 500,
                'class': 'comment-textarea',
            }
        ),
        error_messages={
            'required': 'Please enter a comment before posting.',
            'max_length': 'Comment cannot exceed 500 characters.',
        },
    )

    def clean_text(self):
        text = self.cleaned_data.get('text', '').strip()
        if not text:
            raise forms.ValidationError('Please enter a comment before posting.')
        return text


class StudentChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f'{obj.full_name} {obj.student_id}'


class EnrollmentForm(forms.Form):
    student = StudentChoiceField(
        queryset=Student.objects.order_by('student_id'),
        empty_label=None,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    section = forms.ChoiceField(
        choices=[('', 'No section')] + Enrollment.SECTION_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    def clean_section(self):
        section = self.cleaned_data.get('section', '')
        return section if section else None
