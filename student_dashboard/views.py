from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from enrollment.models import Enrollment
from assessments.models import Assessment
from certificates.models import Certificate
from courses.models import Course


@login_required
def student_dashboard(request):
    # Get student's enrollments
    all_enrollments = Enrollment.objects.filter(student=request.user).order_by('-applied_at')
    latest_enrollments = all_enrollments[:5]
    
    # Enrollment statistics
    total_enrollments = all_enrollments.count()
    approved_enrollments = all_enrollments.filter(status='approved').count()
    pending_enrollments = all_enrollments.filter(status='applied').count()
    rejected_enrollments = all_enrollments.filter(status='rejected').count()
    
    # Get upcoming assessments (next 7 days)
    today = timezone.now()
    seven_days_later = today + timedelta(days=7)
    upcoming_assessments = Assessment.objects.filter(
        due_date__gte=today,
        due_date__lte=seven_days_later
    ).order_by('due_date')[:10]
    
    # Get student's certificates (latest 3)
    latest_certificates = Certificate.objects.filter(
        student=request.user
    ).order_by('-issued_date')[:3]
    
    # Get recommended courses (courses not enrolled in)
    enrolled_course_ids = all_enrollments.values_list('course_id', flat=True)
    recommended_courses = Course.objects.exclude(id__in=enrolled_course_ids)[:6]
    
    # Basic profile info
    profile_info = {
        'name': request.user.get_full_name() or request.user.username,
        'username': request.user.username,
        'email': request.user.email,
    }
    
    # Check if user has student profile
    try:
        student_profile = request.user.studentprofile
        if student_profile.phone:
            profile_info['phone'] = student_profile.phone
        if student_profile.address:
            profile_info['address'] = student_profile.address
    except:
        pass
    
    context = {
        'latest_enrollments': latest_enrollments,
        'total_enrollments': total_enrollments,
        'approved_enrollments': approved_enrollments,
        'pending_enrollments': pending_enrollments,
        'rejected_enrollments': rejected_enrollments,
        'upcoming_assessments': upcoming_assessments,
        'latest_certificates': latest_certificates,
        'recommended_courses': recommended_courses,
        'profile_info': profile_info,
    }
    
    return render(request, 'student_dashboard/dashboard.html', context)

