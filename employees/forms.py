from django import forms
from .models import Employee


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['full_name', 'email', 'position', 'department', 'date_hired']

        widgets = {
            'full_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter full name',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address',
            }), 
            'position': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter position',
            }),
            'department': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter department',
            }),
            'date_hired': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
        }