from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import FormData, UploadedFile

User = get_user_model()

class StudentSystemTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Create standard student user
        self.student = User.objects.create_user(
            username='teststudent',
            email='teststudent@studenttrack.com',
            password='testpassword123',
            role='STUDENT'
        )
        # Create administrator user
        self.admin = User.objects.create_superuser(
            username='testadmin',
            email='testadmin@studenttrack.com',
            password='testpassword123',
            role='ADMIN'
        )

    def test_user_creation_roles(self):
        """Verify role fields are assigned correctly."""
        self.assertEqual(self.student.role, 'STUDENT')
        self.assertEqual(self.admin.role, 'ADMIN')
        self.assertTrue(self.admin.is_admin())
        self.assertFalse(self.student.is_admin())

    def test_public_pages_accessible(self):
        """Verify landing pages load for anonymous users."""
        urls = ['home', 'about', 'contact', 'help_center']
        for url_name in urls:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 200)

    def test_student_login_redirect_dashboard(self):
        """Verify student login works and logs in successfully."""
        login_data = {
            'username': 'teststudent',
            'password': 'testpassword123'
        }
        response = self.client.post(reverse('login'), login_data)
        self.assertRedirects(response, reverse('dashboard'))

    def test_security_access_control(self):
        """Verify students cannot view administrator pages."""
        # Log in as a student
        self.client.login(username='teststudent', password='testpassword123')
        
        admin_urls = ['user_management', 'data_management', 'activity_logs', 'user_create']
        for url_name in admin_urls:
            response = self.client.get(reverse(url_name))
            # Checks that they are redirected to student dashboard or home with error alert
            self.assertEqual(response.status_code, 302)
            self.assertRedirects(response, reverse('dashboard'))

    def test_admin_access_control(self):
        """Verify administrators can access administrative views."""
        # Log in as admin
        self.client.login(username='testadmin', password='testpassword123')
        
        admin_urls = ['user_management', 'data_management', 'activity_logs']
        for url_name in admin_urls:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 200)

    def test_form_submission_by_student(self):
        """Verify students can submit forms and they save to DB."""
        self.client.login(username='teststudent', password='testpassword123')
        
        form_data = {
            'category': 'Leave Request',
            'details': 'Need 3 days leave for research work.'
        }
        response = self.client.post(reverse('record_create'), form_data)
        self.assertEqual(response.status_code, 302)
        
        # Check record was created in database
        self.assertEqual(FormData.objects.count(), 1)
        record = FormData.objects.first()
        self.assertEqual(record.user, self.student)
        self.assertEqual(record.category, 'Leave Request')
        self.assertEqual(record.status, 'Pending')

    def test_roll_number_auto_generation(self):
        """Verify sequential roll numbers are automatically generated for students."""
        student_a = User.objects.create_user(
            username='studenta',
            email='studenta@studenttrack.com',
            password='testpassword123',
            role='STUDENT',
            course='CS'
        )
        student_b = User.objects.create_user(
            username='studentb',
            email='studentb@studenttrack.com',
            password='testpassword123',
            role='STUDENT',
            course='IT'
        )
        # Verify roll numbers are generated sequentially (e.g., ST-2026-0001, ST-2026-0002)
        self.assertIsNotNone(student_a.roll_number)
        self.assertTrue(student_a.roll_number.startswith("ST-2026-"))
        self.assertNotEqual(student_a.roll_number, student_b.roll_number)

    def test_admin_course_filtering(self):
        """Verify administrators can filter and list students course-wise."""
        # Create students in different courses
        User.objects.create_user(
            username='csstudent',
            email='cs@studenttrack.com',
            password='testpassword123',
            role='STUDENT',
            course='CS'
        )
        User.objects.create_user(
            username='itstudent',
            email='it@studenttrack.com',
            password='testpassword123',
            role='STUDENT',
            course='IT'
        )
        
        self.client.login(username='testadmin', password='testpassword123')
        
        # Request CS filtered view
        response_cs = self.client.get(reverse('user_management') + '?course=CS')
        self.assertEqual(response_cs.status_code, 200)
        # Check that only CS student is visible in results
        users_cs = list(response_cs.context['users'])
        # Filter matching students
        cs_usernames = [u.username for u in users_cs]
        self.assertIn('csstudent', cs_usernames)
        self.assertNotIn('itstudent', cs_usernames)
        
        # Request IT filtered view
        response_it = self.client.get(reverse('user_management') + '?course=IT')
        self.assertEqual(response_it.status_code, 200)
        it_usernames = [u.username for u in response_it.context['users']]
        self.assertIn('itstudent', it_usernames)
        self.assertNotIn('csstudent', it_usernames)
