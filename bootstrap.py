import os
import sys
import django

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'student_manager.settings')
    django.setup()

    from django.contrib.auth import get_user_model
    User = get_user_model()

    print("Bootstrapping users...")
    
    # 1. Ensure only one admin exists
    admin_qs = User.objects.filter(role='ADMIN')
    if not admin_qs.exists():
        admin = User.objects.create_superuser(
            username='admin',
            email='admin@studenttrack.com',
            password='adminpassword123',
            first_name='System',
            last_name='Administrator',
            role='ADMIN'
        )
        print("SUCCESS: Admin account created:")
        print("  Username: admin")
        print("  Password: adminpassword123")
    else:
        print("INFO: Admin account already exists.")

    # 2. Add a dummy student for testing
    student_qs = User.objects.filter(username='student')
    if not student_qs.exists():
        student = User.objects.create_user(
            username='student',
            email='student@studenttrack.com',
            password='studentpassword123',
            first_name='John',
            last_name='Doe',
            role='STUDENT'
        )
        print("SUCCESS: Student account created:")
        print("  Username: student")
        print("  Password: studentpassword123")
    else:
        print("INFO: Student account already exists.")

if __name__ == '__main__':
    main()
