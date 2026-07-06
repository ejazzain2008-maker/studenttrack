from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from ..models import CustomUser, UploadedFile, ContactMessage
from ..utils import log_action, notify_user

@login_required
def profile_view(request):
    return render(request, 'user/profile.html')

@login_required
def edit_profile_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        phone_number = request.POST.get('phone_number')
        bio = request.POST.get('bio')
        profile_picture = request.FILES.get('profile_picture')
        
        # Validations
        if not email:
            messages.error(request, "Email is required.")
        else:
            user = request.user
            user.email = email
            user.first_name = first_name or ''
            user.last_name = last_name or ''
            user.phone_number = phone_number or ''
            user.bio = bio or ''
            
            if profile_picture:
                user.profile_picture = profile_picture
                
            user.save()
            log_action(user, "Updated profile details", request)
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
            
    return render(request, 'user/edit_profile.html')

@login_required
def upload_files_view(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        uploaded_file = request.FILES.get('file')
        
        if not title:
            messages.error(request, "File title is required.")
        elif not uploaded_file:
            messages.error(request, "Please choose a file to upload.")
        else:
            new_file = UploadedFile.objects.create(
                user=request.user,
                title=title,
                description=description,
                file=uploaded_file
            )
            log_action(request.user, f"Uploaded a file: {title}", request)
            
            # Send notification to user and admin
            notify_user(request.user, "File Upload Successful", f"You have successfully uploaded the file: {title}.")
            
            # Find and notify admins
            admins = CustomUser.objects.filter(role='ADMIN') | CustomUser.objects.filter(is_superuser=True)
            for admin in admins:
                if admin != request.user:
                    notify_user(admin, "New File Uploaded", f"User {request.user.username} uploaded: {title}.")
                    
            messages.success(request, f"File '{title}' uploaded successfully!")
            return redirect('upload_files')
            
    my_files = UploadedFile.objects.filter(user=request.user).order_by('-uploaded_at')
    return render(request, 'user/upload_files.html', {'my_files': my_files})

@login_required
def delete_file_view(request, pk):
    # Retrieve file. Standard user can only delete their own. Admin can delete any.
    if request.user.role == 'ADMIN' or request.user.is_superuser:
        uploaded_file = get_object_or_404(UploadedFile, pk=pk)
    else:
        uploaded_file = get_object_or_404(UploadedFile, pk=pk, user=request.user)
        
    title = uploaded_file.title
    uploaded_file.file.delete()  # Remove actual file from media root
    uploaded_file.delete()
    
    log_action(request.user, f"Deleted file: {title}", request)
    messages.success(request, f"File '{title}' was deleted successfully.")
    
    # Return to previous page or upload files
    referer = request.META.get('HTTP_REFERER')
    if referer and 'upload' in referer:
        return redirect('upload_files')
    return redirect('dashboard')

@login_required
def messages_view(request):
    is_admin = request.user.role == 'ADMIN' or request.user.is_superuser
    if is_admin:
        # Show all contact forms submitted
        contact_messages = ContactMessage.objects.all().order_by('-created_at')
        return render(request, 'user/messages.html', {
            'contact_messages': contact_messages,
            'is_admin': True
        })
    else:
        # Show notifications or a friendly user messagebox
        my_notifications = request.user.notifications.all().order_by('-created_at')
        return render(request, 'user/messages.html', {
            'my_notifications': my_notifications,
            'is_admin': False
        })
