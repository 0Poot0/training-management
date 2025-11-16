from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from courses.models import Course
from batches.models import Batch
from assessments.models import Assessment, Question, Choice
from accounts.models import StudentProfile, InstructorProfile


class Command(BaseCommand):
    help = 'Seeds the database with demo assessments (MCQ and Assignments)'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n=== Seeding Demo Assessments ===\n'))
        
        # Ensure demo users exist
        student_user, _ = User.objects.get_or_create(
            username='student1',
            defaults={'email': 'student1@test.com'}
        )
        student_user.set_password('Test@123')
        student_user.save()
        StudentProfile.objects.get_or_create(user=student_user)
        self.stdout.write(f'[OK] Student user ensured: {student_user.username}')
        
        instructor_user, _ = User.objects.get_or_create(
            username='instructor1',
            defaults={'email': 'instructor1@test.com', 'is_staff': True}
        )
        instructor_user.set_password('Test@123')
        instructor_user.is_staff = True
        instructor_user.save()
        InstructorProfile.objects.get_or_create(user=instructor_user)
        self.stdout.write(f'[OK] Instructor user ensured: {instructor_user.username}')
        
        # Get first course
        course = Course.objects.first()
        if not course:
            self.stdout.write(self.style.ERROR('No courses found! Please run: python manage.py seedcourses'))
            return
        
        self.stdout.write(f'[OK] Using course: {course.name}')
        
        # Get first batch (optional)
        batch = Batch.objects.first()
        if batch:
            self.stdout.write(f'[OK] Using batch: {batch.name}')
        else:
            self.stdout.write(self.style.WARNING('[SKIP] No batches found, assessments will be created without batch'))
        
        # MCQ Assessment 1: Python Basics Quiz
        mcq1, created = Assessment.objects.get_or_create(
            title='Python Basics Quiz',
            defaults={
                'course': course,
                'batch': batch,
                'description': 'Test your knowledge of Python fundamentals including variables, data types, and basic syntax.',
                'assessment_type': 'mcq',
                'due_date': timezone.now() + timedelta(days=7)
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'[OK] Created MCQ: {mcq1.title}'))
            self._create_mcq_questions(mcq1, [
                {
                    'text': 'What is the correct way to declare a variable in Python?',
                    'choices': [
                        ('var x = 5', False),
                        ('x = 5', True),
                        ('int x = 5', False),
                        ('variable x = 5', False),
                    ]
                },
                {
                    'text': 'Which data type is mutable in Python?',
                    'choices': [
                        ('String', False),
                        ('Tuple', False),
                        ('List', True),
                        ('Integer', False),
                    ]
                },
                {
                    'text': 'What does the len() function return?',
                    'choices': [
                        ('The last element', False),
                        ('The number of items in an object', True),
                        ('The sum of elements', False),
                        ('The average of elements', False),
                    ]
                },
                {
                    'text': 'Which keyword is used to define a function in Python?',
                    'choices': [
                        ('function', False),
                        ('def', True),
                        ('define', False),
                        ('func', False),
                    ]
                },
                {
                    'text': 'What is the output of: print(2 ** 3)?',
                    'choices': [
                        ('6', False),
                        ('8', True),
                        ('9', False),
                        ('5', False),
                    ]
                }
            ])
        else:
            self.stdout.write(self.style.WARNING(f'[SKIP] MCQ already exists: {mcq1.title}'))
        
        # MCQ Assessment 2: HTML & CSS Quick Test
        mcq2, created = Assessment.objects.get_or_create(
            title='HTML & CSS Quick Test',
            defaults={
                'course': course,
                'batch': batch,
                'description': 'Quick assessment on HTML structure and CSS styling fundamentals.',
                'assessment_type': 'mcq',
                'due_date': timezone.now() + timedelta(days=7)
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'[OK] Created MCQ: {mcq2.title}'))
            self._create_mcq_questions(mcq2, [
                {
                    'text': 'What does HTML stand for?',
                    'choices': [
                        ('Hyper Text Markup Language', True),
                        ('High Tech Modern Language', False),
                        ('Home Tool Markup Language', False),
                        ('Hyperlink and Text Markup Language', False),
                    ]
                },
                {
                    'text': 'Which CSS property is used to change the text color?',
                    'choices': [
                        ('font-color', False),
                        ('text-color', False),
                        ('color', True),
                        ('text-style', False),
                    ]
                },
                {
                    'text': 'What is the correct HTML element for the largest heading?',
                    'choices': [
                        ('<heading>', False),
                        ('<h1>', True),
                        ('<head>', False),
                        ('<h6>', False),
                    ]
                },
                {
                    'text': 'Which property is used to change the background color?',
                    'choices': [
                        ('bgcolor', False),
                        ('background-color', True),
                        ('color-background', False),
                        ('bg-color', False),
                    ]
                },
                {
                    'text': 'What is the correct way to create a hyperlink in HTML?',
                    'choices': [
                        ('<a href="url">Link</a>', True),
                        ('<link href="url">Link</link>', False),
                        ('<a url="href">Link</a>', False),
                        ('<hyperlink>Link</hyperlink>', False),
                    ]
                }
            ])
        else:
            self.stdout.write(self.style.WARNING(f'[SKIP] MCQ already exists: {mcq2.title}'))
        
        # MCQ Assessment 3: JavaScript Fundamentals Quiz
        mcq3, created = Assessment.objects.get_or_create(
            title='JavaScript Fundamentals Quiz',
            defaults={
                'course': course,
                'batch': batch,
                'description': 'Test your understanding of JavaScript basics including variables, functions, and DOM manipulation.',
                'assessment_type': 'mcq',
                'due_date': timezone.now() + timedelta(days=7)
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'[OK] Created MCQ: {mcq3.title}'))
            self._create_mcq_questions(mcq3, [
                {
                    'text': 'Which keyword is used to declare a variable in JavaScript?',
                    'choices': [
                        ('var, let, or const', True),
                        ('variable', False),
                        ('v', False),
                        ('declare', False),
                    ]
                },
                {
                    'text': 'What is the correct way to write a JavaScript array?',
                    'choices': [
                        ('var colors = (1:"red", 2:"green", 3:"blue")', False),
                        ('var colors = ["red", "green", "blue"]', True),
                        ('var colors = "red", "green", "blue"', False),
                        ('var colors = {red, green, blue}', False),
                    ]
                },
                {
                    'text': 'How do you call a function named "myFunction"?',
                    'choices': [
                        ('call myFunction()', False),
                        ('myFunction()', True),
                        ('call function myFunction', False),
                        ('function myFunction()', False),
                    ]
                },
                {
                    'text': 'Which operator is used to assign a value to a variable?',
                    'choices': [
                        ('*', False),
                        ('=', True),
                        ('-', False),
                        ('x', False),
                    ]
                },
                {
                    'text': 'What will this return: Boolean(10 > 9)?',
                    'choices': [
                        ('true', True),
                        ('false', False),
                        ('NaN', False),
                        ('undefined', False),
                    ]
                }
            ])
        else:
            self.stdout.write(self.style.WARNING(f'[SKIP] MCQ already exists: {mcq3.title}'))
        
        # Assignment 1: Python Mini Project
        assignment1, created = Assessment.objects.get_or_create(
            title='Python Mini Project',
            defaults={
                'course': course,
                'batch': batch,
                'description': 'Create a simple Python application that demonstrates your understanding of functions, loops, and data structures. Submit your code file (.py) with comments explaining your approach.',
                'assessment_type': 'assignment',
                'due_date': timezone.now() + timedelta(days=10)
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'[OK] Created Assignment: {assignment1.title}'))
        else:
            self.stdout.write(self.style.WARNING(f'[SKIP] Assignment already exists: {assignment1.title}'))
        
        # Assignment 2: Frontend Capstone Assignment
        assignment2, created = Assessment.objects.get_or_create(
            title='Frontend Capstone Assignment',
            defaults={
                'course': course,
                'batch': batch,
                'description': 'Build a responsive web page using HTML, CSS, and JavaScript. Include at least 3 interactive elements and ensure the page is mobile-friendly. Submit your HTML, CSS, and JS files.',
                'assessment_type': 'assignment',
                'due_date': timezone.now() + timedelta(days=10)
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'[OK] Created Assignment: {assignment2.title}'))
        else:
            self.stdout.write(self.style.WARNING(f'[SKIP] Assignment already exists: {assignment2.title}'))
        
        # Summary
        total_assessments = Assessment.objects.count()
        total_mcq = Assessment.objects.filter(assessment_type='mcq').count()
        total_assignments = Assessment.objects.filter(assessment_type='assignment').count()
        
        self.stdout.write(self.style.SUCCESS('\n=== Summary ==='))
        self.stdout.write(f'Total assessments: {total_assessments}')
        self.stdout.write(f'  - MCQ assessments: {total_mcq}')
        self.stdout.write(f'  - Assignment assessments: {total_assignments}')
        self.stdout.write(self.style.SUCCESS('\n[OK] Demo assessments seeded successfully!\n'))
    
    def _create_mcq_questions(self, assessment, questions_data):
        """Helper method to create questions and choices for an MCQ assessment"""
        for q_data in questions_data:
            question = Question.objects.create(
                assessment=assessment,
                text=q_data['text']
            )
            
            for choice_text, is_correct in q_data['choices']:
                Choice.objects.create(
                    question=question,
                    text=choice_text,
                    is_correct=is_correct
                )
            
            self.stdout.write(f'  [OK] Created question with {len(q_data["choices"])} choices')

