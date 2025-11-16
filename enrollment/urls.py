from django.urls import path
from .views import (
    apply_enrollment,
    enrollment_success,
    my_enrollments,
    admin_pending_enrollments,
    approve_enrollment,
    reject_enrollment
)

urlpatterns = [
    path('apply/<slug:course_slug>/', apply_enrollment, name='apply_enrollment'),
    path('success/', enrollment_success, name='enrollment_success'),
    path('my/', my_enrollments, name='my_enrollments'),
    # Admin side
    path('admin/pending/', admin_pending_enrollments, name='pending_enrollments'),
    path('admin/approve/<int:id>/', approve_enrollment, name='approve_enrollment'),
    path('admin/reject/<int:id>/', reject_enrollment, name='reject_enrollment'),
]
