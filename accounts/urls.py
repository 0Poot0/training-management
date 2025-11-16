from django.urls import path
from .views import register_student, register_instructor, login_view, logout_view

urlpatterns = [
    path('register/student/', register_student, name='register_student'),
    path('register/instructor/', register_instructor, name='register_instructor'),
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
]
