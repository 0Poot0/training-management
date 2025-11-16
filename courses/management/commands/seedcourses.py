from django.core.management.base import BaseCommand
from courses.models import Course
from courses.sample_courses import SAMPLE_COURSES


class Command(BaseCommand):
    help = 'Seeds the database with sample courses'

    def handle(self, *args, **options):
        created_count = 0
        skipped_count = 0
        
        for course_data in SAMPLE_COURSES:
            course, created = Course.objects.get_or_create(
                slug=course_data['slug'],
                defaults={
                    'name': course_data['name'],
                    'description': course_data['description'],
                    'duration_in_weeks': course_data['duration_in_weeks'],
                    'fees': course_data['fees'],
                    'syllabus': course_data['syllabus']
                }
            )
            
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'[OK] Created course: {course.name}')
                )
            else:
                skipped_count += 1
                self.stdout.write(
                    self.style.WARNING(f'[SKIP] Skipped course (already exists): {course.name}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nCompleted! Created {created_count} courses, skipped {skipped_count} courses.'
            )
        )

