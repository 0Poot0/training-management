from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from courses.models import Course
from enrollment.models import Enrollment
from accounts.models import StudentProfile


class Command(BaseCommand):
    help = 'Seeds demo enrollments for student1'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== Seeding Demo Enrollments ===\n'))
        
        # Ensure demo student exists
        student_user, created = User.objects.get_or_create(
            username='student1',
            defaults={'email': 'student1@test.com'}
        )
        if created:
            student_user.set_password('Test@123')
            student_user.save()
            self.stdout.write(self.style.SUCCESS(f'[OK] Created student: {student_user.username}'))
        else:
            self.stdout.write(f'[OK] Student already exists: {student_user.username}')
        
        # Ensure StudentProfile exists
        StudentProfile.objects.get_or_create(user=student_user)
        self.stdout.write(f'[OK] StudentProfile ensured for: {student_user.username}')
        
        # Get first 3 courses
        courses = Course.objects.all()[:3]
        
        if not courses:
            self.stdout.write(self.style.ERROR('No courses found! Please run: python manage.py seedcourses'))
            return
        
        self.stdout.write(f'[OK] Found {courses.count()} courses to enroll in\n')
        
        # Create enrollments for first 3 courses
        enrollment_count = 0
        for course in courses:
            enrollment, created = Enrollment.objects.get_or_create(
                student=student_user,
                course=course,
                defaults={'status': 'applied'}
            )
            if created:
                enrollment_count += 1
                self.stdout.write(self.style.SUCCESS(f'[OK] Created enrollment: {student_user.username} -> {course.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'[SKIP] Enrollment already exists: {student_user.username} -> {course.name}'))
        
        # Summary
        total_enrollments = Enrollment.objects.filter(student=student_user).count()
        self.stdout.write(self.style.SUCCESS(f'\n=== Summary ==='))
        self.stdout.write(f'Total enrollments for {student_user.username}: {total_enrollments}')
        self.stdout.write(f'New enrollments created: {enrollment_count}')
        self.stdout.write(self.style.SUCCESS('\n[OK] Demo enrollments seeded successfully!\n'))

