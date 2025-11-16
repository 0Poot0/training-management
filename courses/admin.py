from django.contrib import admin
from .models import Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'duration_in_weeks', 'fees')
    search_fields = ('name',)
    ordering = ['-created_at']
    prepopulated_fields = {'slug': ('name',)}
