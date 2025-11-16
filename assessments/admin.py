from django.contrib import admin
from .models import Assessment, Question, Choice, Submission, MCQResponse


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1
    show_change_link = True


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'assessment_type', 'due_date', 'created_at')
    list_filter = ('assessment_type', 'course', 'created_at')
    search_fields = ('title', 'description', 'course__name')
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'assessment')
    list_filter = ('assessment',)
    search_fields = ('text', 'assessment__title')
    inlines = [ChoiceInline]


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ('text', 'question', 'is_correct')
    list_filter = ('is_correct', 'question__assessment')
    search_fields = ('text', 'question__text')


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('student', 'assessment', 'submitted_at', 'score', 'graded')
    list_filter = ('graded', 'assessment', 'submitted_at')
    search_fields = ('student__username', 'assessment__title')


@admin.register(MCQResponse)
class MCQResponseAdmin(admin.ModelAdmin):
    list_display = ('submission', 'question', 'selected_choice')
    list_filter = ('submission__assessment',)
    search_fields = ('submission__student__username', 'question__text')
