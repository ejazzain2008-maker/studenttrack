from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import CustomUser, FormData
from ..decorators import admin_required
from ..utils import log_action, notify_user

# ================= USER MANAGEMENT CRUD =================

@login_required
@admin_required
def user_management(request):
    search_query = request.GET.get('search', '').strip()
    role_filter = request.GET.get('role', '')
    course_filter = request.GET.get('course', '')
    
    users = CustomUser.objects.all().order_by('-date_joined')
    
    if search_query:
        users = users.filter(username__icontains=search_query) | users.filter(email__icontains=search_query) | users.filter(first_name__icontains=search_query)
        
    if role_filter:
        users = users.filter(role=role_filter)
        
    if course_filter:
        users = users.filter(course=course_filter)
        
    return render(request, 'admin_panel/user_management.html', {
        'users': users,
        'search_query': search_query,
        'role_filter': role_filter,
        'course_filter': course_filter,
        'courses': CustomUser.COURSE_CHOICES,
    })

@login_required
@admin_required
def user_create(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        role = request.POST.get('role', 'STUDENT')
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        roll_number = request.POST.get('roll_number', '').strip()
        course = request.POST.get('course', '')
        
        if not (username and email and password):
            messages.error(request, "Username, email, and password are required.")
        elif CustomUser.objects.filter(username=username).exists():
            messages.error(request, "Username is already taken.")
        elif roll_number and CustomUser.objects.filter(roll_number=roll_number).exists():
            messages.error(request, "Roll number is already assigned to another student.")
        else:
            new_user = CustomUser.objects.create_user(
                username=username,
                email=email,
                password=password,
                role=role,
                first_name=first_name,
                last_name=last_name,
                roll_number=roll_number if roll_number else None,
                course=course if course else None
            )
            log_action(request.user, f"Created user account: {username} ({role})", request)
            notify_user(new_user, "Account Created", "An administrator has created your account. Welcome!")
            messages.success(request, f"User '{username}' created successfully!")
            return redirect('user_management')
            
    return render(request, 'admin_panel/user_form.html', {
        'action': 'Create',
        'courses': CustomUser.COURSE_CHOICES
    })

@login_required
@admin_required
def user_edit(request, pk):
    edit_user = get_object_or_404(CustomUser, pk=pk)
    
    if request.method == 'POST':
        email = request.POST.get('email')
        role = request.POST.get('role')
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        roll_number = request.POST.get('roll_number', '').strip()
        course = request.POST.get('course', '')
        
        if not email:
            messages.error(request, "Email is required.")
        elif roll_number and CustomUser.objects.exclude(pk=pk).filter(roll_number=roll_number).exists():
            messages.error(request, "Roll number is already assigned to another student.")
        else:
            # Prevent demoting yourself if you are editing your own user profile
            if edit_user == request.user and role != 'ADMIN':
                messages.error(request, "You cannot remove your own Administrator role.")
            else:
                edit_user.email = email
                edit_user.role = role
                edit_user.first_name = first_name
                edit_user.last_name = last_name
                edit_user.roll_number = roll_number if roll_number else None
                edit_user.course = course if course else None
                edit_user.save()
                
                log_action(request.user, f"Edited user details: {edit_user.username}", request)
                messages.success(request, f"User '{edit_user.username}' updated successfully!")
                return redirect('user_management')
                
    return render(request, 'admin_panel/user_form.html', {
        'edit_user': edit_user,
        'action': 'Edit',
        'courses': CustomUser.COURSE_CHOICES
    })

@login_required
@admin_required
def user_delete(request, pk):
    delete_user = get_object_or_404(CustomUser, pk=pk)
    
    if delete_user == request.user:
        messages.error(request, "You cannot delete your own account.")
    else:
        username = delete_user.username
        delete_user.delete()
        log_action(request.user, f"Deleted user account: {username}", request)
        messages.success(request, f"User '{username}' deleted successfully!")
        
    return redirect('user_management')


# ================= DATA / FORM MANAGEMENT CRUD =================

@login_required
@admin_required
def data_management(request):
    # View all records (FormData submissions)
    records = FormData.objects.select_related('user').order_by('-created_at')
    return render(request, 'admin_panel/data_management.html', {
        'records': records
    })

@login_required
def record_create(request):
    # User dashboard can call this or it can run from admin panel
    # We allow students to submit forms here, and redirect back appropriately
    is_admin = request.user.role == 'ADMIN' or request.user.is_superuser
    
    if request.method == 'POST':
        category = request.POST.get('category')
        details = request.POST.get('details')
        # If admin, they can select which user this record is for. Defaults to current user.
        target_user = request.user
        if is_admin:
            user_id = request.POST.get('user_id')
            if user_id:
                target_user = get_object_or_404(CustomUser, pk=user_id)
                
        if not category or not details:
            messages.error(request, "Category and details are required.")
        else:
            record = FormData.objects.create(
                user=target_user,
                category=category,
                details=details,
                status='Pending'
            )
            log_action(request.user, f"Submitted form record #{record.id} ({category})", request)
            
            # Notify
            notify_user(target_user, "Form Submitted", f"Your form '{category}' has been submitted and is pending review.")
            if not is_admin:
                # Notify admins of new form
                admins = CustomUser.objects.filter(role='ADMIN')
                for admin in admins:
                    notify_user(admin, "New Form Submitted", f"User {request.user.username} submitted: {category}.")
                    
            messages.success(request, "Form record submitted successfully!")
            if is_admin:
                return redirect('data_management')
            return redirect('dashboard')
            
    users = CustomUser.objects.filter(role='STUDENT') if is_admin else []
    return render(request, 'admin_panel/record_form.html', {
        'action': 'Create',
        'is_admin': is_admin,
        'users': users
    })

@login_required
def record_edit(request, pk):
    # Retrieve record. Admins can edit any record. Students can edit their own Pending records.
    is_admin = request.user.role == 'ADMIN' or request.user.is_superuser
    
    if is_admin:
        record = get_object_or_404(FormData, pk=pk)
    else:
        record = get_object_or_404(FormData, pk=pk, user=request.user)
        if record.status != 'Pending':
            messages.error(request, "You can only edit pending form submissions.")
            return redirect('dashboard')
            
    if request.method == 'POST':
        category = request.POST.get('category')
        details = request.POST.get('details')
        status = request.POST.get('status') if is_admin else record.status
        
        if not category or not details:
            messages.error(request, "Category and details are required.")
        else:
            old_status = record.status
            record.category = category
            record.details = details
            if is_admin and status:
                record.status = status
            record.save()
            
            log_action(request.user, f"Updated record #{record.id} ({category})", request)
            
            # Notify user of status change if changed by admin
            if is_admin and status != old_status:
                notify_user(record.user, "Form Status Updated", f"Your form '{category}' status is now: {status}.")
                
            messages.success(request, "Record updated successfully!")
            if is_admin:
                return redirect('data_management')
            return redirect('dashboard')
            
    users = CustomUser.objects.filter(role='STUDENT') if is_admin else []
    return render(request, 'admin_panel/record_form.html', {
        'record': record,
        'action': 'Edit',
        'is_admin': is_admin,
        'users': users
    })

@login_required
def record_delete(request, pk):
    # Admins can delete any record. Students can only delete their own Pending records.
    is_admin = request.user.role == 'ADMIN' or request.user.is_superuser
    
    if is_admin:
        record = get_object_or_404(FormData, pk=pk)
    else:
        record = get_object_or_404(FormData, pk=pk, user=request.user)
        if record.status != 'Pending':
            messages.error(request, "You can only delete pending form submissions.")
            return redirect('dashboard')
            
    category = record.category
    record.delete()
    log_action(request.user, f"Deleted form record '{category}'", request)
    messages.success(request, f"Form '{category}' deleted successfully.")
    
    if is_admin:
        return redirect('data_management')
    return redirect('dashboard')
