from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import HttpResponse, Http404
from django.conf import settings
import os
from .models import Certificate
from enrollment.models import Enrollment
from courses.models import Course


def is_staff_or_instructor(user):
    return user.is_staff


@user_passes_test(is_staff_or_instructor)
def admin_issue_certificate(request, enrollment_id):
    enrollment = get_object_or_404(Enrollment, id=enrollment_id, status='approved')
    
    # Check if certificate already exists
    existing_certificate = Certificate.objects.filter(
        student=enrollment.student,
        course=enrollment.course
    ).first()
    
    if existing_certificate:
        messages.warning(request, 'Certificate already issued for this enrollment.')
        return redirect('certificate_detail', certificate_id=existing_certificate.certificate_id)
    
    if request.method == 'POST':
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
        try:
            certificate.generate_pdf()
            certificate.save()
            messages.success(request, f'Certificate issued successfully for {certificate.student.username}!')
            return redirect('certificate_detail', certificate_id=certificate.certificate_id)
        except Exception as e:
            messages.error(request, f'Error generating PDF: {str(e)}')
            certificate.delete()
            return redirect('pending_enrollments')
    
    return render(request, 'certificates/admin_issue_certificate.html', {
        'enrollment': enrollment
    })


@login_required
def certificate_detail(request, certificate_id):
    certificate = get_object_or_404(Certificate, certificate_id=certificate_id)
    
    # Check if user has permission to view this certificate
    if not request.user.is_staff and certificate.student != request.user:
        messages.error(request, 'You do not have permission to view this certificate.')
        return redirect('student_certificates')
    
    return render(request, 'certificates/certificate_detail.html', {
        'certificate': certificate
    })


@login_required
def certificate_download(request, certificate_id):
    certificate = get_object_or_404(Certificate, certificate_id=certificate_id)
    
    # Check if user has permission to download this certificate
    if not request.user.is_staff and certificate.student != request.user:
        raise Http404("Certificate not found")
    
    if not certificate.pdf_file:
        # Generate PDF if it doesn't exist
        try:
            certificate.generate_pdf()
            certificate.save()
        except Exception as e:
            messages.error(request, f'Error generating PDF: {str(e)}')
            return redirect('certificate_detail', certificate_id=certificate_id)
    
    # Serve the PDF file
    file_path = certificate.pdf_file.path
    if os.path.exists(file_path):
        with open(file_path, 'rb') as pdf:
            response = HttpResponse(pdf.read(), content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="certificate_{certificate.certificate_id}.pdf"'
            return response
    else:
        # If file doesn't exist, regenerate it
        try:
            certificate.generate_pdf()
            certificate.save()
            with open(certificate.pdf_file.path, 'rb') as pdf:
                response = HttpResponse(pdf.read(), content_type='application/pdf')
                response['Content-Disposition'] = f'attachment; filename="certificate_{certificate.certificate_id}.pdf"'
                return response
        except Exception as e:
            messages.error(request, f'Error generating PDF: {str(e)}')
            return redirect('certificate_detail', certificate_id=certificate_id)


@login_required
def student_certificates(request):
    certificates = Certificate.objects.filter(student=request.user).order_by('-issued_date')
    return render(request, 'certificates/student_certificates.html', {
        'certificates': certificates
    })
