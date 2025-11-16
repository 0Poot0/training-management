from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from .models import Assessment, Question, Choice, Submission, MCQResponse
from .forms import AssessmentForm, QuestionForm, SubmissionForm, GradeForm
from courses.models import Course


@login_required
def assessments_home(request):
    """Redirect to appropriate assessment list based on user role"""
    if request.user.is_staff:
        return redirect('assessment_list_instructor')
    else:
        return redirect('assessment_list_student')


def is_staff_or_instructor(user):
    return user.is_staff


@user_passes_test(is_staff_or_instructor)
def instructor_create_assessment(request):
    if request.method == 'POST':
        form = AssessmentForm(request.POST)
        if form.is_valid():
            assessment = form.save()
            if assessment.assessment_type == 'mcq':
                return redirect('add_questions', assessment_id=assessment.id)
            else:
                messages.success(request, 'Assessment created successfully!')
                return redirect('assessment_list_instructor')
    else:
        form = AssessmentForm()
    return render(request, 'assessments/instructor_create_assessment.html', {'form': form})


@user_passes_test(is_staff_or_instructor)
def add_questions(request, assessment_id):
    assessment = get_object_or_404(Assessment, id=assessment_id)
    
    if request.method == 'POST':
        if 'add_question' in request.POST:
            form = QuestionForm(request.POST)
            if form.is_valid():
                question = Question.objects.create(
                    assessment=assessment,
                    text=form.cleaned_data['question_text']
                )
                
                choices_data = [
                    ('choice1', form.cleaned_data['choice1']),
                    ('choice2', form.cleaned_data['choice2']),
                    ('choice3', form.cleaned_data.get('choice3', '')),
                    ('choice4', form.cleaned_data.get('choice4', '')),
                ]
                
                correct_choice_num = int(form.cleaned_data['correct_choice'])
                
                for idx, (field_name, choice_text) in enumerate(choices_data, 1):
                    if choice_text:
                        Choice.objects.create(
                            question=question,
                            text=choice_text,
                            is_correct=(idx == correct_choice_num)
                        )
                
                messages.success(request, 'Question added successfully!')
                form = QuestionForm()
        elif 'save_all' in request.POST:
            messages.success(request, 'All questions saved!')
            return redirect('assessment_list_instructor')
    else:
        form = QuestionForm()
    
    questions = assessment.questions.all()
    return render(request, 'assessments/add_questions.html', {
        'assessment': assessment,
        'form': form,
        'questions': questions
    })


@login_required
def student_take_assessment(request, assessment_id):
    assessment = get_object_or_404(Assessment, id=assessment_id)
    
    # Check if already submitted
    existing_submission = Submission.objects.filter(
        assessment=assessment,
        student=request.user
    ).first()
    
    if existing_submission:
        messages.warning(request, 'You have already submitted this assessment.')
        return redirect('assessment_list_student')
    
    if assessment.assessment_type == 'mcq':
        if request.method == 'POST':
            submission = Submission.objects.create(
                assessment=assessment,
                student=request.user
            )
            
            total_questions = assessment.questions.count()
            correct_answers = 0
            
            for question in assessment.questions.all():
                choice_id = request.POST.get(f'question_{question.id}')
                if choice_id:
                    try:
                        selected_choice = Choice.objects.get(id=choice_id)
                        MCQResponse.objects.create(
                            submission=submission,
                            question=question,
                            selected_choice=selected_choice
                        )
                        if selected_choice.is_correct:
                            correct_answers += 1
                    except Choice.DoesNotExist:
                        pass
            
            # Auto-grade MCQ
            if total_questions > 0:
                score = (correct_answers / total_questions) * 100
                submission.score = score
                submission.graded = True
                submission.save()
            
            request.session['last_submission_id'] = submission.id
            return redirect('submission_success')
        
        questions = assessment.questions.all().prefetch_related('choices')
        return render(request, 'assessments/take_assessment_mcq.html', {
            'assessment': assessment,
            'questions': questions
        })
    
    else:  # Assignment
        if request.method == 'POST':
            form = SubmissionForm(request.POST, request.FILES)
            if form.is_valid():
                submission = form.save(commit=False)
                submission.assessment = assessment
                submission.student = request.user
                submission.save()
                return redirect('submission_success')
        else:
            form = SubmissionForm()
        
        return render(request, 'assessments/take_assessment_assignment.html', {
            'assessment': assessment,
            'form': form
        })


@user_passes_test(is_staff_or_instructor)
def instructor_grade_assignment(request, submission_id):
    submission = get_object_or_404(Submission, id=submission_id)
    
    if request.method == 'POST':
        form = GradeForm(request.POST)
        if form.is_valid():
            submission.score = form.cleaned_data['score']
            submission.graded = True
            submission.save()
            messages.success(request, 'Assignment graded successfully!')
            return redirect('view_submissions', assessment_id=submission.assessment.id)
    else:
        form = GradeForm(initial={'score': submission.score})
    
    return render(request, 'assessments/grade_assignment.html', {
        'submission': submission,
        'form': form
    })


@login_required
def assessment_list_student(request):
    assessments = Assessment.objects.filter(
        due_date__gte=timezone.now()
    ).order_by('due_date')
    
    # Get submissions for current user
    submissions = Submission.objects.filter(student=request.user)
    submitted_assessment_ids = submissions.values_list('assessment_id', flat=True)
    
    for assessment in assessments:
        assessment.is_submitted = assessment.id in submitted_assessment_ids
    
    return render(request, 'assessments/assessment_list_student.html', {
        'assessments': assessments
    })


@user_passes_test(is_staff_or_instructor)
def assessment_list_instructor(request):
    assessments = Assessment.objects.all().order_by('-created_at')
    
    for assessment in assessments:
        assessment.submission_count = assessment.submissions.count()
        assessment.graded_count = assessment.submissions.filter(graded=True).count()
        assessment.pending_count = assessment.submissions.filter(graded=False).count()
    
    return render(request, 'assessments/assessment_list_instructor.html', {
        'assessments': assessments
    })


@user_passes_test(is_staff_or_instructor)
def view_submissions(request, assessment_id):
    assessment = get_object_or_404(Assessment, id=assessment_id)
    submissions = assessment.submissions.all().order_by('-submitted_at')
    
    return render(request, 'assessments/view_submissions.html', {
        'assessment': assessment,
        'submissions': submissions
    })


@login_required
def submission_success(request):
    submission = None
    submission_id = request.session.get('last_submission_id')
    if submission_id:
        try:
            submission = Submission.objects.get(id=submission_id, student=request.user)
        except Submission.DoesNotExist:
            pass
        finally:
            if 'last_submission_id' in request.session:
                del request.session['last_submission_id']
    
    return render(request, 'assessments/submission_success.html', {'submission': submission})
