from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import StudentProfile, InstructorProfile


class Command(BaseCommand):
    help = 'Fixes login issues by creating superuser, resetting passwords, and creating demo accounts'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== Fixing Logins ===\n'))
        
        # Print all existing users
        self.stdout.write('Existing users:')
        users = User.objects.all()
        for user in users:
            self.stdout.write(f'  ID: {user.id}, Username: {user.username}, Superuser: {user.is_superuser}')
        
        # Check if superuser exists
        superuser_exists = User.objects.filter(is_superuser=True).exists()
        
        if not superuser_exists:
            self.stdout.write(self.style.WARNING('\nNo superuser found. Creating admin user...'))
            admin_user = User.objects.create_user(
                username='admin',
                email='admin@test.com',
                is_superuser=True,
                is_staff=True
            )
            self.stdout.write(self.style.SUCCESS(f'[OK] Created superuser: {admin_user.username}'))
        else:
            admin_user = User.objects.filter(is_superuser=True).first()
            self.stdout.write(self.style.SUCCESS(f'\n[OK] Superuser already exists: {admin_user.username}'))
        
        # Reset passwords for ALL existing users (except admin)
        self.stdout.write('\nResetting passwords for all users...')
        for user in User.objects.all():
            if user.username == 'admin':
                user.set_password('Admin@123')
                self.stdout.write(f'  [OK] Set admin password for: {user.username}')
            else:
                user.set_password('Test@123')
                self.stdout.write(f'  [OK] Reset password for: {user.username}')
            user.save()
        
        # Create demo student account
        student_user, student_created = User.objects.get_or_create(
            username='student1',
            defaults={
                'email': 'student1@test.com'
            }
        )
        student_user.set_password('Test@123')
        student_user.save()
        if student_created:
            self.stdout.write(self.style.SUCCESS(f'[OK] Created student: {student_user.username}'))
        else:
            self.stdout.write(self.style.WARNING(f'[SKIP] Student already exists: {student_user.username} (password reset)'))
        
        # Ensure StudentProfile exists for student1
        student_profile, _ = StudentProfile.objects.get_or_create(user=student_user)
        self.stdout.write(f'  [OK] StudentProfile ensured for: {student_user.username}')
        
        # Create demo instructor account
        instructor_user, instructor_created = User.objects.get_or_create(
            username='instructor1',
            defaults={
                'email': 'instructor1@test.com',
                'is_staff': True
            }
        )
        instructor_user.set_password('Test@123')
        instructor_user.is_staff = True
        instructor_user.save()
        if instructor_created:
            self.stdout.write(self.style.SUCCESS(f'[OK] Created instructor: {instructor_user.username}'))
        else:
            self.stdout.write(self.style.WARNING(f'[SKIP] Instructor already exists: {instructor_user.username} (password reset)'))
        
        # Ensure InstructorProfile exists for instructor1
        instructor_profile, _ = InstructorProfile.objects.get_or_create(user=instructor_user)
        self.stdout.write(f'  [OK] InstructorProfile ensured for: {instructor_user.username}')
        
        # Print summary
        total_users = User.objects.count()
        self.stdout.write(self.style.SUCCESS('\n=== Summary ==='))
        self.stdout.write(f'Total users: {total_users}')
        self.stdout.write(self.style.SUCCESS('\nLogin Credentials:'))
        self.stdout.write(self.style.SUCCESS('  Superuser: admin / Admin@123'))
        self.stdout.write(self.style.SUCCESS('  Student: student1 / Test@123'))
        self.stdout.write(self.style.SUCCESS('  Instructor: instructor1 / Test@123'))
        self.stdout.write(self.style.SUCCESS('\n[OK] All logins fixed successfully!\n'))

