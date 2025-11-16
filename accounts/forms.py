from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class StudentRegistrationForm(UserCreationForm):
    email = forms.EmailField()
    phone = forms.CharField(required=False)
    address = forms.CharField(required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'phone', 'address', 'password1', 'password2']


class InstructorRegistrationForm(UserCreationForm):
    email = forms.EmailField()
    phone = forms.CharField(required=False)
    specialization = forms.CharField(required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'phone', 'specialization', 'password1', 'password2']

