from django.db import models
from django.contrib.auth.models import User
from courses.models import Course
from batches.models import Batch


class Assessment(models.Model):
    ASSESSMENT_TYPE_CHOICES = [
        ('mcq', 'MCQ'),
        ('assignment', 'Assignment'),
    ]
    
    title = models.CharField(max_length=200)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    batch = models.ForeignKey(Batch, on_delete=models.SET_NULL, null=True, blank=True)
    description = models.TextField()
    assessment_type = models.CharField(max_length=20, choices=ASSESSMENT_TYPE_CHOICES)
    due_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.title} - {self.course.name}"


class Question(models.Model):
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    
    def __str__(self):
        return f"{self.assessment.title} - Q{self.id}"


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.question} - {self.text[:50]}"


class Submission(models.Model):
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    submitted_at = models.DateTimeField(auto_now_add=True)
    file = models.FileField(upload_to='submissions/', blank=True)
    score = models.FloatField(blank=True, null=True)
    graded = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.student.username} - {self.assessment.title}"
    
    class Meta:
        unique_together = ['assessment', 'student']


class MCQResponse(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.CASCADE, related_name='mcq_responses')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(Choice, on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.submission} - {self.question}"
