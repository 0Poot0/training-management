from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from courses.models import Course
from batches.models import Batch
from certificates.models import Certificate
from accounts.models import StudentProfile


class Command(BaseCommand):
    help = 'Generates demo certificates for student1'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== Generating Demo Certificates ===\n'))
        
        # PART A: Ensure demo users exist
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
        self.stdout.write(f'[OK] StudentProfile ensured for: {student_user.username}\n')
        
        # PART B: Get or create demo course
        course = Course.objects.first()
        if not course:
            self.stdout.write(self.style.WARNING('No course found. Creating demo course...'))
            course = Course.objects.create(
                name='Demo Course',
                slug='demo-course',
                description='This is a demo course for testing purposes.',
                duration_in_weeks=4,
                fees=1999.00,
                syllabus='Sample syllabus content for the demo course.'
            )
            self.stdout.write(self.style.SUCCESS(f'[OK] Created course: {course.name}'))
        else:
            self.stdout.write(f'[OK] Using existing course: {course.name}')
        
        # Get or create demo batch
        batch = Batch.objects.first()
        if not batch:
            self.stdout.write(self.style.WARNING('No batch found. Creating demo batch...'))
            batch = Batch.objects.create(
                name='Demo Batch'
            )
            self.stdout.write(self.style.SUCCESS(f'[OK] Created batch: {batch.name}'))
        else:
            self.stdout.write(f'[OK] Using existing batch: {batch.name}\n')
        
        # PART C: Create certificates
        self.stdout.write('Creating certificates...\n')
        
        # Delete existing certificates for student1 to avoid duplicates
        Certificate.objects.filter(student=student_user, course=course).delete()
        
        certificates_created = 0
        
        # Certificate 1
        try:
            cert1 = Certificate.objects.create(
                student=student_user,
                course=course,
                batch=batch
            )
            cert1.certificate_id = cert1.generate_certificate_id()
            cert1.save()
            
            # Generate PDF
            cert1.generate_pdf()
            cert1.save()
            
            certificates_created += 1
            self.stdout.write(self.style.SUCCESS(f'[OK] Created Certificate 1: {cert1.certificate_id}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'[ERROR] Failed to create Certificate 1: {str(e)}'))
        
        # Certificate 2
        try:
            cert2 = Certificate.objects.create(
                student=student_user,
                course=course,
                batch=batch
            )
            cert2.certificate_id = cert2.generate_certificate_id()
            cert2.save()
            
            # Generate PDF
            cert2.generate_pdf()
            cert2.save()
            
            certificates_created += 1
            self.stdout.write(self.style.SUCCESS(f'[OK] Created Certificate 2: {cert2.certificate_id}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'[ERROR] Failed to create Certificate 2: {str(e)}'))
        
        # PART D: Display instructions
        self.stdout.write(self.style.SUCCESS('\n=== Summary ==='))
        self.stdout.write(f'Certificates created: {certificates_created}')
        self.stdout.write(self.style.SUCCESS('\nDemo certificates generated.'))
        self.stdout.write(self.style.SUCCESS('Login as student1 / Test@123'))
        self.stdout.write(self.style.SUCCESS('View certificates at /certificates/student/\n'))

