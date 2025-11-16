from django.contrib import admin
from .models import Batch, Session


@admin.register(Batch)
class BatchAdmin(admin.ModelAdmin):
    list_display = ('name', 'course', 'instructor', 'start_date', 'end_date', 'created_at')
    list_filter = ('course', 'instructor', 'start_date')
    search_fields = ('name', 'course__name', 'instructor__username')


@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ('topic', 'batch', 'date', 'duration_minutes')
    list_filter = ('batch', 'date')
    search_fields = ('topic', 'batch__name')
