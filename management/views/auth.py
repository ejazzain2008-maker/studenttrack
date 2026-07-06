from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import PasswordChangeForm
from ..models import CustomUser
from ..utils import log_action, notify_user

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password_confirm = request.POST.get('password_confirm')
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        course = request.POST.get('course')
        
        # Simple validations
        if not (username and email and password and password_confirm):
            messages.error(request, "All fields are required.")
        elif password != password_confirm:
            messages.error(request, "Passwords do not match.")
        elif CustomUser.objects.filter(username=username).exists():
            messages.error(request, "Username is already taken.")
        elif CustomUser.objects.filter(email=email).exists():
            messages.error(request, "Email is already registered.")
        else:
            # Create user
            user = CustomUser.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                course=course,
                role='STUDENT'  # Regular signups are always student role
            )
            log_action(user, "Created account via signup", request)
            notify_user(user, "Welcome!", "Welcome to the Student Management System. Please update your profile in settings.")
            messages.success(request, "Registration successful! Please log in.")
            return redirect('login')
            
    return render(request, 'auth/signup.html', {'courses': CustomUser.COURSE_CHOICES})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if username and password:
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                log_action(user, "Logged in to the system", request)
                messages.success(request, f"Welcome back, {user.first_name or user.username}!")
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Please enter both username and password.")
            
    return render(request, 'auth/login.html')

def logout_view(request):
    if request.user.is_authenticated:
        log_action(request.user, "Logged out of the system", request)
        logout(request)
        messages.info(request, "You have been logged out.")
    return render(request, 'auth/logout.html')

@login_required
def settings_view(request):
    return render(request, 'user/settings.html')

@login_required
def change_password_view(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Keep the user logged in
            log_action(user, "Changed password", request)
            notify_user(user, "Security Alert", "Your password was successfully updated.")
            messages.success(request, "Your password was successfully updated!")
            return redirect('settings')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'auth/change_password.html', {'form': form})
