from django.urls import path
from .views import (
    assessments_home,
    instructor_create_assessment,
    add_questions,
    student_take_assessment,
    instructor_grade_assignment,
    assessment_list_student,
    assessment_list_instructor,
    submission_success,
    view_submissions
)

urlpatterns = [
    path('', assessments_home, name='assessments_home'),
    path('create/', instructor_create_assessment, name='instructor_create_assessment'),
    path('add-questions/<int:assessment_id>/', add_questions, name='add_questions'),
    path('take/<int:assessment_id>/', student_take_assessment, name='student_take_assessment'),
    path('submissions/grade/<int:submission_id>/', instructor_grade_assignment, name='instructor_grade_assignment'),
    path('submissions/<int:assessment_id>/', view_submissions, name='view_submissions'),
    path('student/', assessment_list_student, name='assessment_list_student'),
    path('instructor/', assessment_list_instructor, name='assessment_list_instructor'),
    path('success/', submission_success, name='submission_success'),
]
