from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from courses.models import Course
from batches.models import Batch, Session
from enrollment.models import Enrollment
from assessments.models import Assessment
from accounts.models import InstructorProfile


class Command(BaseCommand):
    help = 'Seeds demo data for instructor dashboard'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== Seeding Instructor Dashboard Demo Data ===\n'))
        
        # Ensure instructor1 exists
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
            instructor_user.is_staff = True
            instructor_user.save()
            self.stdout.write(f'[OK] Instructor already exists: {instructor_user.username}')
        
        InstructorProfile.objects.get_or_create(
            user=instructor_user,
            defaults={'specialization': 'Full Stack Development'}
        )
        
        # Get or create courses
        courses = Course.objects.all()[:2]
        if not courses:
            self.stdout.write(self.style.WARNING('No courses found. Creating demo courses...'))
            course1 = Course.objects.create(
                name='Demo Course 1',
                slug='demo-course-1',
                description='Demo course',
                duration_in_weeks=4,
                fees=1999.00,
                syllabus='Demo syllabus'
            )
            courses = [course1]
        
        # Create batches and assign to instructor
        self.stdout.write('\nCreating batches...')
        batches_created = 0
        for i, course in enumerate(courses, 1):
            batch, created = Batch.objects.get_or_create(
                name=f'Batch {i} - {course.name}',
                course=course,
                defaults={
                    'instructor': instructor_user,
                    'start_date': timezone.now().date(),
                    'end_date': (timezone.now() + timedelta(days=30)).date()
                }
            )
            if created:
                batches_created += 1
                self.stdout.write(f'  [OK] Created batch: {batch.name}')
            else:
                batch.instructor = instructor_user
                if not batch.start_date:
                    batch.start_date = timezone.now().date()
                if not batch.end_date:
                    batch.end_date = (timezone.now() + timedelta(days=30)).date()
                batch.save()
                self.stdout.write(f'  [OK] Updated batch: {batch.name}')
        
        # Create demo class sessions
        self.stdout.write('\nCreating class sessions...')
        batches = Batch.objects.filter(instructor=instructor_user)
        sessions_created = 0
        for batch in batches:
            for i in range(1, 4):  # Create 3 sessions per batch
                session_date = timezone.now() + timedelta(days=i+1)
                session, created = Session.objects.get_or_create(
                    batch=batch,
                    topic=f'Session {i}: {batch.course.name} Fundamentals',
                    defaults={
                        'date': session_date,
                        'duration_minutes': 90,
                        'description': f'Class session {i} for {batch.name}'
                    }
                )
                if created:
                    sessions_created += 1
                    self.stdout.write(f'  [OK] Created session: {session.topic}')
        
        # Create assessments for instructor's courses
        self.stdout.write('\nCreating assessments...')
        instructor_courses = Course.objects.filter(batches__instructor=instructor_user).distinct()
        assessments_created = 0
        for i, course in enumerate(instructor_courses[:2], 1):
            assessment, created = Assessment.objects.get_or_create(
                title=f'Assessment {i} - {course.name}',
                course=course,
                defaults={
                    'description': f'Assessment for {course.name}',
                    'assessment_type': 'mcq' if i % 2 == 0 else 'assignment',
                    'due_date': timezone.now() + timedelta(days=7+i),
                    'batch': batches.first() if batches.exists() else None
                }
            )
            if created:
                assessments_created += 1
                self.stdout.write(f'  [OK] Created assessment: {assessment.title}')
        
        # Create pending enrollments
        self.stdout.write('\nCreating pending enrollments...')
        # Ensure student1 exists
        student_user, _ = User.objects.get_or_create(
            username='student1',
            defaults={'email': 'student1@test.com'}
        )
        
        enrollments_created = 0
        for course in instructor_courses[:3]:
            enrollment, created = Enrollment.objects.get_or_create(
                student=student_user,
                course=course,
                defaults={'status': 'applied'}
            )
            if created:
                enrollments_created += 1
                self.stdout.write(f'  [OK] Created enrollment: {student_user.username} -> {course.name}')
        
        self.stdout.write(self.style.SUCCESS('\n=== Summary ==='))
        self.stdout.write(f'Batches created/updated: {batches_created}')
        self.stdout.write(f'Sessions created: {sessions_created}')
        self.stdout.write(f'Assessments created: {assessments_created}')
        self.stdout.write(f'Pending enrollments: {enrollments_created}')
        self.stdout.write(self.style.SUCCESS('\nInstructor dashboard demo data created.\n'))

