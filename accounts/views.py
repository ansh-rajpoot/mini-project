from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import LoginForm, StudentRegistrationForm, UserUpdateForm
from .models import User


def login_view(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard_redirect')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            user = authenticate(request, email=email, password=password)

            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {user.display_name}!")
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                return redirect('core:dashboard_redirect')
            else:
                messages.error(request, "Invalid email or password. Please try again.")
    else:
        # Check if role preset was clicked on landing page
        role_param = request.GET.get('role', '')
        initial_email = ''
        if role_param == 'student':
            initial_email = 'student@example.com'
        elif role_param == 'officer':
            initial_email = 'officer@example.com'
        elif role_param == 'admin':
            initial_email = 'admin@example.com'

        form = LoginForm(initial={'email': initial_email} if initial_email else None)

    return render(request, 'accounts/login.html', {'form': form})


def register_student_view(request):
    if request.user.is_authenticated:
        return redirect('core:dashboard_redirect')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created successfully! Welcome to CampusTrack.")
            return redirect('students:profile')
    else:
        form = StudentRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out safely.")
    return redirect('core:landing')


@login_required
def profile_settings_view(request):
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your account settings have been updated.")
            return redirect('accounts:settings')
    else:
        form = UserUpdateForm(instance=request.user)

    return render(request, 'accounts/settings.html', {'form': form})
