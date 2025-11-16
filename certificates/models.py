from django.db import models
from django.contrib.auth.models import User
from courses.models import Course
from batches.models import Batch
from django.utils import timezone
from datetime import date
import random
import string
from io import BytesIO
from django.core.files.base import ContentFile
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT


class Certificate(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='certificates')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='certificates')
    batch = models.ForeignKey(Batch, on_delete=models.SET_NULL, null=True, blank=True)
    issued_date = models.DateField(auto_now_add=True)
    certificate_id = models.CharField(max_length=50, unique=True)
    pdf_file = models.FileField(upload_to='certificates/', null=True, blank=True)
    
    def __str__(self):
        return f"{self.student.username} - {self.course.name}"
    
    def generate_certificate_id(self):
        """Generate unique certificate ID in format CERT-YYYY-RANDOM"""
        year = date.today().year
        random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        cert_id = f"CERT-{year}-{random_part}"
        
        # Ensure uniqueness
        while Certificate.objects.filter(certificate_id=cert_id).exists():
            random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            cert_id = f"CERT-{year}-{random_part}"
        
        return cert_id
    
    def generate_pdf(self):
        """Generate PDF certificate using ReportLab"""
        if not self.certificate_id:
            self.certificate_id = self.generate_certificate_id()
            self.save()
        
        # Create PDF in memory
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
        
        # Container for PDF elements
        elements = []
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=28,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=20,
            textColor=colors.HexColor('#283593'),
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['Normal'],
            fontSize=14,
            textColor=colors.HexColor('#424242'),
            spaceAfter=12,
            alignment=TA_CENTER,
            leading=20
        )
        
        # Certificate Title
        elements.append(Spacer(1, 0.5*inch))
        elements.append(Paragraph("CERTIFICATE OF COMPLETION", title_style))
        elements.append(Spacer(1, 0.3*inch))
        
        # This is to certify that
        elements.append(Paragraph("This is to certify that", body_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Student Name
        student_name_style = ParagraphStyle(
            'StudentName',
            parent=styles['Heading2'],
            fontSize=24,
            textColor=colors.HexColor('#1565c0'),
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        elements.append(Paragraph(self.student.get_full_name() or self.student.username, student_name_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Course completion text
        course_text = f"has successfully completed the course"
        elements.append(Paragraph(course_text, body_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Course Name
        elements.append(Paragraph(self.course.name, heading_style))
        elements.append(Spacer(1, 0.1*inch))
        
        # Batch info if available
        if self.batch:
            batch_text = f"Batch: {self.batch.name}"
            elements.append(Paragraph(batch_text, body_style))
            elements.append(Spacer(1, 0.1*inch))
        
        # Duration and details
        details_text = f"Duration: {self.course.duration_in_weeks} weeks"
        elements.append(Paragraph(details_text, body_style))
        elements.append(Spacer(1, 0.4*inch))
        
        # Issued Date
        date_text = f"Issued on: {self.issued_date.strftime('%B %d, %Y')}"
        elements.append(Paragraph(date_text, body_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Certificate ID
        cert_id_style = ParagraphStyle(
            'CertID',
            parent=styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#757575'),
            alignment=TA_CENTER
        )
        elements.append(Paragraph(f"Certificate ID: {self.certificate_id}", cert_id_style))
        elements.append(Spacer(1, 0.5*inch))
        
        # Signature section
        signature_data = [
            ['', ''],
            ['___________________', '___________________'],
            ['Director', 'Date']
        ]
        signature_table = Table(signature_data, colWidths=[3*inch, 3*inch])
        signature_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#424242')),
        ]))
        elements.append(signature_table)
        elements.append(Spacer(1, 0.2*inch))
        
        # Organization name
        org_style = ParagraphStyle(
            'Organization',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#616161'),
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        elements.append(Paragraph("Training Centre Management System", org_style))
        
        # Build PDF
        doc.build(elements)
        
        # Save to model
        filename = f"certificate_{self.certificate_id}.pdf"
        self.pdf_file.save(filename, ContentFile(buffer.getvalue()), save=False)
        buffer.close()
        
        return self.pdf_file
