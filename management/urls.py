from django.urls import path
from .views import public, auth, dashboard, user, admin

urlpatterns = [
    # Public views
    path('', public.home, name='home'),
    path('about/', public.about, name='about'),
    path('contact/', public.contact, name='contact'),
    path('help/', public.help_center, name='help_center'),
    path('feedback/', public.feedback, name='feedback'),

    # Authentication views
    path('signup/', auth.signup_view, name='signup'),
    path('login/', auth.login_view, name='login'),
    path('logout/', auth.logout_view, name='logout'),
    path('settings/', auth.settings_view, name='settings'),
    path('settings/password/', auth.change_password_view, name='change_password'),

    # Dashboard & Stats views
    path('dashboard/', dashboard.dashboard_router, name='dashboard'),
    path('notifications/', dashboard.notifications_view, name='notifications'),
    path('notifications/read/<int:pk>/', dashboard.mark_notification_read, name='mark_notification_read'),
    path('reports/', dashboard.reports_view, name='reports'),
    path('analytics/', dashboard.analytics_view, name='analytics'),
    path('activity-logs/', dashboard.activity_logs_view, name='activity_logs'),
    path('history/', dashboard.history_view, name='history'),
    path('search/', dashboard.search_view, name='search'),

    # User-specific views
    path('profile/', user.profile_view, name='profile'),
    path('profile/edit/', user.edit_profile_view, name='edit_profile'),
    path('upload/', user.upload_files_view, name='upload_files'),
    path('upload/delete/<int:pk>/', user.delete_file_view, name='delete_file'),
    path('messages/', user.messages_view, name='messages'),

    # Admin panel views (CRUD Users)
    path('users/', admin.user_management, name='user_management'),
    path('users/create/', admin.user_create, name='user_create'),
    path('users/edit/<int:pk>/', admin.user_edit, name='user_edit'),
    path('users/delete/<int:pk>/', admin.user_delete, name='user_delete'),

    # Admin panel views (CRUD Forms/Records)
    path('records/', admin.data_management, name='data_management'),
    path('records/create/', admin.record_create, name='record_create'),
    path('records/edit/<int:pk>/', admin.record_edit, name='record_edit'),
    path('records/delete/<int:pk>/', admin.record_delete, name='record_delete'),
]
