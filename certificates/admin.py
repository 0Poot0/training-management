from django.contrib import admin
from .models import Certificate


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'certificate_id', 'issued_date')
    list_filter = ('issued_date', 'course')
    search_fields = ('student__username', 'course__name', 'certificate_id')
    readonly_fields = ('certificate_id', 'issued_date', 'pdf_file')
