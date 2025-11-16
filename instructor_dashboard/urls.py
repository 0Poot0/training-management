from django.urls import path
from .views import instructor_dashboard

urlpatterns = [
    path('', instructor_dashboard, name='instructor_dashboard'),
]

