from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from enrollment.models import Enrollment
from assessments.models import Assessment
from certificates.models import Certificate
from courses.models import Course
from batches.models import Batch
from accounts.models import StudentProfile


class Command(BaseCommand):
    help = 'Seeds demo data for student dashboard'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== Seeding Student Dashboard Demo Data ===\n'))
        
        # Ensure student1 exists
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
        
        StudentProfile.objects.get_or_create(user=student_user)
        
        # Get or create courses
        courses = Course.objects.all()[:3]
        if not courses:
            self.stdout.write(self.style.WARNING('No courses found. Creating demo courses...'))
            course1 = Course.objects.create(
                name='Demo Course 1',
                slug='demo-course-1',
                description='Demo course for dashboard',
                duration_in_weeks=4,
                fees=1999.00,
                syllabus='Demo syllabus'
            )
            course2 = Course.objects.create(
                name='Demo Course 2',
                slug='demo-course-2',
                description='Demo course for dashboard',
                duration_in_weeks=6,
                fees=2499.00,
                syllabus='Demo syllabus'
            )
            courses = [course1, course2]
            self.stdout.write(self.style.SUCCESS(f'[OK] Created {len(courses)} demo courses'))
        
        # Get or create batch
        batch = Batch.objects.first()
        if not batch:
            batch = Batch.objects.create(name='Demo Batch')
            self.stdout.write(self.style.SUCCESS(f'[OK] Created batch: {batch.name}'))
        
        # Approve enrollments for demo courses
        self.stdout.write('\nApproving enrollments...')
        for course in courses:
            enrollment, created = Enrollment.objects.get_or_create(
                student=student_user,
                course=course,
                defaults={'status': 'applied'}
            )
            if enrollment.status != 'approved':
                enrollment.status = 'approved'
                enrollment.approved_at = timezone.now()
                enrollment.batch = batch
                enrollment.save()
                self.stdout.write(f'  [OK] Approved enrollment: {course.name}')
            else:
                self.stdout.write(f'  [SKIP] Enrollment already approved: {course.name}')
        
        # Add certificates if missing
        self.stdout.write('\nChecking certificates...')
        for course in courses[:2]:  # Create certificates for first 2 courses
            cert_exists = Certificate.objects.filter(
                student=student_user,
                course=course
            ).exists()
            
            if not cert_exists:
                try:
                    cert = Certificate.objects.create(
                        student=student_user,
                        course=course,
                        batch=batch
                    )
                    cert.certificate_id = cert.generate_certificate_id()
                    cert.save()
                    cert.generate_pdf()
                    cert.save()
                    self.stdout.write(f'  [OK] Created certificate: {course.name}')
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f'  [ERROR] Failed to create certificate: {str(e)}'))
            else:
                self.stdout.write(f'  [SKIP] Certificate already exists: {course.name}')
        
        # Create upcoming assessments (due within next 7 days)
        self.stdout.write('\nCreating upcoming assessments...')
        today = timezone.now()
        for i, course in enumerate(courses[:2], 1):
            assessment, created = Assessment.objects.get_or_create(
                title=f'Assessment {i} - {course.name}',
                course=course,
                defaults={
                    'description': f'Upcoming assessment for {course.name}',
                    'assessment_type': 'mcq' if i % 2 == 0 else 'assignment',
                    'due_date': today + timedelta(days=i+2),
                    'batch': batch
                }
            )
            if created:
                self.stdout.write(f'  [OK] Created assessment: {assessment.title}')
            else:
                self.stdout.write(f'  [SKIP] Assessment already exists: {assessment.title}')
        
        self.stdout.write(self.style.SUCCESS('\n=== Summary ==='))
        self.stdout.write('Student dashboard demo data created.')
        self.stdout.write(self.style.SUCCESS('\n[OK] Demo data seeding completed!\n'))

