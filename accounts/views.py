from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .forms import StudentRegistrationForm, InstructorRegistrationForm
from django.contrib.auth.decorators import login_required


def register_student(request):
    form = StudentRegistrationForm()
    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    return render(request, 'accounts/register_student.html', {'form': form})


def register_instructor(request):
    form = InstructorRegistrationForm()
    if request.method == "POST":
        form = InstructorRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    return render(request, 'accounts/register_instructor.html', {'form': form})


def login_view(request):
    username_value = ""
    
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        username_value = username  # Keep username in form after failed login

        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, "Logged in successfully!")
            # Redirect based on user role
            if user.is_superuser:
                return redirect('/admin/')
            elif hasattr(user, 'instructorprofile') or user.is_staff:
                return redirect('/dashboard/instructor/')
            else:
                return redirect('/dashboard/student/')
        else:
            messages.error(request, "Incorrect username or password.")

    return render(request, 'accounts/login.html', {
        'username_value': username_value
    })


def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully!")
    return redirect('login')
