from django.urls import path
from .views import (
    student_certificates,
    certificate_detail,
    certificate_download,
    admin_issue_certificate
)

urlpatterns = [
    path('student/', student_certificates, name='student_certificates'),
    path('<str:certificate_id>/', certificate_detail, name='certificate_detail'),
    path('<str:certificate_id>/download/', certificate_download, name='certificate_download'),
    path('admin/issue/<int:enrollment_id>/', admin_issue_certificate, name='admin_issue_certificate'),
]
