from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, UploadedFile, FormData, ActivityLog, Notification, Feedback, ContactMessage

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'roll_number', 'course', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('role', 'profile_picture', 'bio', 'phone_number', 'roll_number', 'course')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('role', 'profile_picture', 'bio', 'phone_number', 'roll_number', 'course')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(UploadedFile)
admin.site.register(FormData)
admin.site.register(ActivityLog)
admin.site.register(Notification)
admin.site.register(Feedback)
admin.site.register(ContactMessage)
