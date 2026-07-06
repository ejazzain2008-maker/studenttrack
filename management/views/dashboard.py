from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Avg
from ..models import CustomUser, UploadedFile, FormData, ActivityLog, Notification, Feedback, ContactMessage
from ..decorators import admin_required
from ..utils import log_action

@login_required
def dashboard_router(request):
    if request.user.role == 'ADMIN' or request.user.is_superuser:
        # Admin Dashboard data
        total_students = CustomUser.objects.filter(role='STUDENT').count()
        total_files = UploadedFile.objects.count()
        total_records = FormData.objects.count()
        feedback_avg = Feedback.objects.aggregate(Avg('rating'))['rating__avg'] or 0.0
        
        recent_users = CustomUser.objects.filter(role='STUDENT').order_by('-date_joined')[:5]
        recent_activities = ActivityLog.objects.select_related('user').order_by('-timestamp')[:5]
        recent_files = UploadedFile.objects.select_related('user').order_by('-uploaded_at')[:5]
        recent_feedbacks = Feedback.objects.select_related('user').order_by('-created_at')[:5]

        # Forms status counts for visual meters
        form_stats = FormData.objects.values('status').annotate(count=Count('status'))
        forms_pending = 0
        forms_approved = 0
        forms_rejected = 0
        for stat in form_stats:
            if stat['status'] == 'Pending':
                forms_pending = stat['count']
            elif stat['status'] == 'Approved':
                forms_approved = stat['count']
            elif stat['status'] == 'Rejected':
                forms_rejected = stat['count']

        context = {
            'total_students': total_students,
            'total_files': total_files,
            'total_records': total_records,
            'feedback_avg': round(feedback_avg, 1),
            'recent_users': recent_users,
            'recent_activities': recent_activities,
            'recent_files': recent_files,
            'recent_feedbacks': recent_feedbacks,
            'forms_pending': forms_pending,
            'forms_approved': forms_approved,
            'forms_rejected': forms_rejected,
        }
        return render(request, 'dashboard/admin_dashboard.html', context)
    else:
        # User Dashboard data
        user_files = UploadedFile.objects.filter(user=request.user).order_by('-uploaded_at')[:5]
        user_files_count = UploadedFile.objects.filter(user=request.user).count()
        user_forms = FormData.objects.filter(user=request.user).order_by('-created_at')[:5]
        user_forms_count = FormData.objects.filter(user=request.user).count()
        unread_notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')[:5]
        unread_count = Notification.objects.filter(user=request.user, is_read=False).count()

        context = {
            'user_files': user_files,
            'user_files_count': user_files_count,
            'user_forms': user_forms,
            'user_forms_count': user_forms_count,
            'unread_notifications': unread_notifications,
            'unread_count': unread_count,
        }
        return render(request, 'dashboard/user_dashboard.html', context)

@login_required
def notifications_view(request):
    notifications_list = Notification.objects.filter(user=request.user).order_by('-created_at')
    
    # Mark all as read when they visit notifications page
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    
    return render(request, 'dashboard/notifications.html', {
        'notifications_list': notifications_list
    })

@login_required
def mark_notification_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save()
    return redirect('notifications')

@login_required
def reports_view(request):
    is_admin = request.user.role == 'ADMIN' or request.user.is_superuser
    if is_admin:
        # Detailed statistics for the entire database
        total_students = CustomUser.objects.filter(role='STUDENT').count()
        total_files = UploadedFile.objects.count()
        total_records = FormData.objects.count()
        total_feedback = Feedback.objects.count()
        avg_rating = Feedback.objects.aggregate(Avg('rating'))['rating__avg'] or 0.0
        
        # Form statistics
        form_categories = FormData.objects.values('category').annotate(count=Count('id')).order_by('-count')
        form_statuses = FormData.objects.values('status').annotate(count=Count('id')).order_by('-count')
        
        context = {
            'is_admin': True,
            'total_students': total_students,
            'total_files': total_files,
            'total_records': total_records,
            'total_feedback': total_feedback,
            'avg_rating': round(avg_rating, 2),
            'form_categories': form_categories,
            'form_statuses': form_statuses,
        }
    else:
        # Report summarizing user's own submissions
        my_files_count = UploadedFile.objects.filter(user=request.user).count()
        my_forms_count = FormData.objects.filter(user=request.user).count()
        my_approved_forms = FormData.objects.filter(user=request.user, status='Approved').count()
        my_pending_forms = FormData.objects.filter(user=request.user, status='Pending').count()
        my_logs_count = ActivityLog.objects.filter(user=request.user).count()
        
        context = {
            'is_admin': False,
            'my_files_count': my_files_count,
            'my_forms_count': my_forms_count,
            'my_approved_forms': my_approved_forms,
            'my_pending_forms': my_pending_forms,
            'my_logs_count': my_logs_count,
        }
    return render(request, 'dashboard/reports.html', context)

@login_required
def analytics_view(request):
    # Analytics page fetches data to render Chart.js
    # Returns statistics for users or admins
    is_admin = request.user.role == 'ADMIN' or request.user.is_superuser
    
    # Registration count by date or rating counts for charts
    rating_counts = Feedback.objects.values('rating').annotate(count=Count('id')).order_by('rating')
    rating_data = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
    for r in rating_counts:
        rating_data[r['rating']] = r['count']
        
    form_status_counts = FormData.objects.values('status').annotate(count=Count('id'))
    status_data = {'Pending': 0, 'Approved': 0, 'Rejected': 0}
    for s in form_status_counts:
        status_data[s['status']] = s['count']
        
    # File category counts
    # Simple list of recent registrations
    recent_joins = CustomUser.objects.filter(role='STUDENT').order_by('-date_joined')[:10]
    
    context = {
        'rating_chart_labels': list(rating_data.keys()),
        'rating_chart_values': list(rating_data.values()),
        'status_chart_labels': list(status_data.keys()),
        'status_chart_values': list(status_data.values()),
        'is_admin': is_admin,
        'recent_joins': recent_joins,
    }
    return render(request, 'dashboard/analytics.html', context)

@login_required
@admin_required
def activity_logs_view(request):
    # Full list of user activities for administrator
    logs = ActivityLog.objects.select_related('user').order_by('-timestamp')
    return render(request, 'dashboard/activity_logs.html', {'logs': logs})

@login_required
def history_view(request):
    # User's own action history
    my_logs = ActivityLog.objects.filter(user=request.user).order_by('-timestamp')
    my_files = UploadedFile.objects.filter(user=request.user).order_by('-uploaded_at')
    return render(request, 'dashboard/history.html', {
        'my_logs': my_logs,
        'my_files': my_files
    })

@login_required
def search_view(request):
    query = request.GET.get('q', '').strip()
    is_admin = request.user.role == 'ADMIN' or request.user.is_superuser
    
    users_results = []
    files_results = []
    records_results = []
    logs_results = []
    
    if query:
        if is_admin:
            # Admin can search users, files, records, logs
            users_results = CustomUser.objects.filter(username__icontains=query) | CustomUser.objects.filter(email__icontains=query) | CustomUser.objects.filter(first_name__icontains=query) | CustomUser.objects.filter(last_name__icontains=query)
            files_results = UploadedFile.objects.filter(title__icontains=query) | UploadedFile.objects.filter(description__icontains=query)
            records_results = FormData.objects.filter(category__icontains=query) | FormData.objects.filter(details__icontains=query)
            logs_results = ActivityLog.objects.filter(action__icontains=query)
        else:
            # Regular user can search their own files and their own records
            files_results = UploadedFile.objects.filter(user=request.user, title__icontains=query) | UploadedFile.objects.filter(user=request.user, description__icontains=query)
            records_results = FormData.objects.filter(user=request.user, category__icontains=query) | FormData.objects.filter(user=request.user, details__icontains=query)
            
    context = {
        'query': query,
        'users_results': users_results,
        'files_results': files_results,
        'records_results': records_results,
        'logs_results': logs_results,
        'is_admin': is_admin,
    }
    return render(request, 'dashboard/search.html', context)
