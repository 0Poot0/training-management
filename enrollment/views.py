from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from courses.models import Course
from .models import Enrollment


@login_required
def apply_enrollment(request, course_slug):
    course = get_object_or_404(Course, slug=course_slug)
    
    # Check if already enrolled
    existing_enrollment = Enrollment.objects.filter(
        student=request.user,
        course=course
    ).first()
    
    if existing_enrollment:
        if existing_enrollment.status == 'applied':
            messages.info(request, 'You have already applied for this course.')
            return redirect('my_enrollments')
        elif existing_enrollment.status == 'approved':
            messages.info(request, 'You are already enrolled in this course.')
            return redirect('my_enrollments')
    
    if request.method == 'POST':
        # Create new enrollment or update existing
        enrollment, created = Enrollment.objects.get_or_create(
            student=request.user,
            course=course,
            defaults={'status': 'applied'}
        )
        if not created:
            # Re-apply if previously rejected
            enrollment.status = 'applied'
            enrollment.applied_at = timezone.now()
            enrollment.approved_at = None
            enrollment.save()
        
        return redirect('enrollment_success')
    
    return render(request, 'enrollment/apply_enrollment.html', {'course': course})


@login_required
def enrollment_success(request):
    return render(request, 'enrollment/enrollment_success.html')


@login_required
def my_enrollments(request):
    enrollments = Enrollment.objects.filter(student=request.user).order_by('-applied_at')
    return render(request, 'enrollment/my_enrollments.html', {'enrollments': enrollments})


def is_staff_or_instructor(user):
    return user.is_staff


@user_passes_test(is_staff_or_instructor)
def admin_pending_enrollments(request):
    from certificates.models import Certificate
    
    pending_enrollments = Enrollment.objects.filter(status='applied').order_by('-applied_at')
    
    # Get approved enrollments without certificates
    approved_enrollments = Enrollment.objects.filter(status='approved').order_by('-approved_at')
    approved_without_certs = []
    for enrollment in approved_enrollments:
        if not Certificate.objects.filter(student=enrollment.student, course=enrollment.course).exists():
            approved_without_certs.append(enrollment)
    
    return render(request, 'enrollment/pending_list.html', {
        'enrollments': pending_enrollments,
        'approved_without_certs': approved_without_certs
    })


@user_passes_test(is_staff_or_instructor)
def approve_enrollment(request, id):
    enrollment = get_object_or_404(Enrollment, id=id)
    enrollment.status = 'approved'
    enrollment.approved_at = timezone.now()
    enrollment.save()
    messages.success(request, f'Enrollment for {enrollment.student.username} approved successfully!')
    return redirect('pending_enrollments')


@user_passes_test(is_staff_or_instructor)
def reject_enrollment(request, id):
    enrollment = get_object_or_404(Enrollment, id=id)
    enrollment.status = 'rejected'
    enrollment.save()
    messages.success(request, f'Enrollment for {enrollment.student.username} rejected.')
    return redirect('pending_enrollments')
