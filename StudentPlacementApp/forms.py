from django import forms
from .models import Student

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'rollno', 'name_first', 'name_last', 'email',
            'phone', 'student_class', 'year',
            'branch', 'cgpa', 'skills', 'resume'
        ]

        widgets = {
            'rollno': forms.TextInput(attrs={'class': 'form-control readonly', 'readonly': True}),
            'name_first': forms.TextInput(attrs={'class': 'form-control'}),
            'name_last': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control readonly', 'readonly': True}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'student_class': forms.TextInput(attrs={'class': 'form-control'}),
            'year': forms.TextInput(attrs={'class': 'form-control'}),
            'branch': forms.TextInput(attrs={'class': 'form-control'}),
            'cgpa': forms.NumberInput(attrs={'class': 'form-control'}),
            'skills': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
            'resume': forms.FileInput(attrs={'class': 'form-control'}),
        }