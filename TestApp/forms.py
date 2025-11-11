"""
Forms for DTR System
"""
from django import forms
from .models import User, Attendance


class LoginForm(forms.Form):
    student_id = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter Student ID (e.g., 023A-10620)'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter Password'
        })
    )


class UserCreationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label='Confirm Password'
    )
    
    class Meta:
        model = User
        fields = ['student_id', 'username', 'first_name', 'last_name', 'email']
        widgets = {
            'student_id': forms.TextInput(attrs={'class': 'form-control'}),
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError('Passwords do not match')
        
        return cleaned_data
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class AttendanceEditForm(forms.ModelForm):
    class Meta:
        model = Attendance
        fields = ['am_in', 'am_out', 'pm_in', 'pm_out']
        widgets = {
            'am_in': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'am_out': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'pm_in': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'pm_out': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }
