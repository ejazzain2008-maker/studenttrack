from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('ADMIN', 'Administrator'),
        ('STUDENT', 'Student/User'),
    )
    COURSE_CHOICES = (
        ('CS', 'Computer Science'),
        ('IT', 'Information Technology'),
        ('BA', 'Business Administration'),
        ('EE', 'Electrical Engineering'),
        ('ME', 'Mechanical Engineering'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='STUDENT')
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    bio = models.TextField(blank=True, max_length=500)
    phone_number = models.CharField(max_length=15, blank=True)
    roll_number = models.CharField(max_length=20, blank=True, null=True, unique=True)
    course = models.CharField(max_length=10, choices=COURSE_CHOICES, blank=True, null=True)

    def is_admin(self):
        return self.role == 'ADMIN' or self.is_superuser

    def save(self, *args, **kwargs):
        if self.role == 'STUDENT' and not self.roll_number:
            import random
            year = 2026
            last_user = CustomUser.objects.filter(
                role='STUDENT', 
                roll_number__startswith=f"ST-{year}-"
            ).order_by('-roll_number').first()
            if last_user and last_user.roll_number:
                try:
                    last_num = int(last_user.roll_number.split('-')[-1])
                    new_num = last_num + 1
                except ValueError:
                    new_num = random.randint(1000, 9999)
            else:
                new_num = 1
            self.roll_number = f"ST-{year}-{new_num:04d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

class UploadedFile(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='uploaded_files')
    title = models.CharField(max_length=100)
    file = models.FileField(upload_to='uploads/')
    description = models.TextField(blank=True, max_length=1000)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} uploaded by {self.user.username}"

class FormData(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    )
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='forms_submitted')
    category = models.CharField(max_length=100)
    details = models.TextField(max_length=2000)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Form {self.id} ({self.category}) - {self.status} by {self.user.username}"

class ActivityLog(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True, related_name='activities')
    action = models.CharField(max_length=255)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        user_str = self.user.username if self.user else "Anonymous"
        return f"{user_str} - {self.action} at {self.timestamp}"

class Notification(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=100)
    message = models.TextField(max_length=1000)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.username}: {self.title}"

class Feedback(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='feedbacks')
    rating = models.IntegerField(default=5)  # 1 to 5 stars
    comments = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback from {self.user.username} - {self.rating} Stars"

class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.name} - {self.subject}"
