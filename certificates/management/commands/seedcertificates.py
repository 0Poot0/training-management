from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from enrollment.models import Enrollment
from certificates.models import Certificate
from accounts.models import StudentProfile, InstructorProfile


class Command(BaseCommand):
    help = 'Seeds demo certificates for approved enrollments'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== Seeding Demo Certificates ===\n'))
        
        # Ensure demo users exist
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
        
        instructor_user, created = User.objects.get_or_create(
            username='instructor1',
            defaults={'email': 'instructor1@test.com', 'is_staff': True}
        )
        if created:
            instructor_user.set_password('Test@123')
            instructor_user.is_staff = True
            instructor_user.save()
            self.stdout.write(self.style.SUCCESS(f'[OK] Created instructor: {instructor_user.username}'))
        else:
            self.stdout.write(f'[OK] Instructor already exists: {instructor_user.username}')
        
        InstructorProfile.objects.get_or_create(user=instructor_user)
        
        # Find approved enrollments
        approved_enrollments = Enrollment.objects.filter(
            status='approved',
            student=student_user
        )[:2]
        
        if not approved_enrollments:
            self.stdout.write(self.style.WARNING('No approved enrollments found. Creating demo enrollments...'))
            
            # Get first 2 courses
            from courses.models import Course
            courses = Course.objects.all()[:2]
            
            if not courses:
                self.stdout.write(self.style.ERROR('No courses found! Please run: python manage.py seedcourses'))
                return
            
            # Create and approve enrollments
            for course in courses:
                enrollment, created = Enrollment.objects.get_or_create(
                    student=student_user,
                    course=course,
                    defaults={'status': 'applied'}
                )
                if created or enrollment.status != 'approved':
                    enrollment.status = 'approved'
                    from django.utils import timezone
                    enrollment.approved_at = timezone.now()
                    enrollment.save()
                    self.stdout.write(self.style.SUCCESS(f'[OK] Created and approved enrollment: {course.name}'))
            
            # Refresh approved enrollments
            approved_enrollments = Enrollment.objects.filter(
                status='approved',
                student=student_user
            )[:2]
        
        if not approved_enrollments:
            self.stdout.write(self.style.ERROR('Still no approved enrollments found. Cannot create certificates.'))
            return
        
        # Create certificates for approved enrollments
        certificate_count = 0
        for enrollment in approved_enrollments:
            # Check if certificate already exists
            existing_cert = Certificate.objects.filter(
                student=enrollment.student,
                course=enrollment.course
            ).first()
            
            if existing_cert:
                self.stdout.write(self.style.WARNING(f'[SKIP] Certificate already exists: {enrollment.course.name}'))
                continue
            
            try:
                # Create certificate
                certificate = Certificate.objects.create(
                    student=enrollment.student,
                    course=enrollment.course,
                    batch=enrollment.batch
                )
                
                # Generate certificate ID
                certificate.certificate_id = certificate.generate_certificate_id()
                certificate.save()
                
                # Generate PDF
                certificate.generate_pdf()
                certificate.save()
                
                certificate_count += 1
                self.stdout.write(self.style.SUCCESS(f'[OK] Created certificate: {certificate.certificate_id} for {enrollment.course.name}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'[ERROR] Failed to create certificate for {enrollment.course.name}: {str(e)}'))
        
        # Summary
        total_certificates = Certificate.objects.filter(student=student_user).count()
        self.stdout.write(self.style.SUCCESS(f'\n=== Summary ==='))
        self.stdout.write(f'Total certificates for {student_user.username}: {total_certificates}')
        self.stdout.write(f'New certificates created: {certificate_count}')
        self.stdout.write(self.style.SUCCESS('\n[OK] Demo certificates generated.\n'))

