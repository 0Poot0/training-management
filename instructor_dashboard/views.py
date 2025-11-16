from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from django.utils import timezone
from datetime import timedelta
from batches.models import Batch, Session
from enrollment.models import Enrollment
from assessments.models import Assessment
from accounts.models import InstructorProfile
from courses.models import Course


def is_instructor(user):
    """Check if user is an instructor"""
    return user.is_staff or hasattr(user, 'instructorprofile')


@user_passes_test(is_instructor)
def instructor_dashboard(request):
    # Get instructor profile
    try:
        instructor_profile = request.user.instructorprofile
    except:
        instructor_profile = None
    
    # Get assigned batches (first 5)
    assigned_batches = Batch.objects.filter(instructor=request.user).order_by('start_date')[:5]
    
    # Get upcoming class sessions (next 7 days) for assigned batches
    today = timezone.now()
    seven_days_later = today + timedelta(days=7)
    batch_ids = assigned_batches.values_list('id', flat=True)
    upcoming_sessions = Session.objects.filter(
        batch_id__in=batch_ids,
        date__gte=today,
        date__lte=seven_days_later
    ).order_by('date')[:10]
    
    # Get pending enrollments for instructor's courses
    instructor_courses = Course.objects.filter(batches__instructor=request.user).distinct()
    pending_enrollments = Enrollment.objects.filter(
        course__in=instructor_courses,
        status='applied'
    ).order_by('-applied_at')[:5]
    
    # Get assessments created for instructor's courses
    assessments_created = Assessment.objects.filter(
        course__in=instructor_courses
    ).order_by('-created_at')[:5]
    
    # Instructor profile data
    profile_data = {
        'name': request.user.get_full_name() or request.user.username,
        'email': request.user.email,
        'specialization': instructor_profile.specialization if instructor_profile else 'Not specified',
    }
    
    context = {
        'assigned_batches': assigned_batches,
        'upcoming_sessions': upcoming_sessions,
        'pending_enrollments': pending_enrollments,
        'assessments_created': assessments_created,
        'profile_data': profile_data,
    }
    
    return render(request, 'instructor_dashboard/dashboard.html', context)

