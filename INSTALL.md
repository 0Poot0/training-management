# Installation & Setup Instructions

## 1. Create and activate virtual environment

Windows:

    python -m venv venv

    venv\Scripts\activate

Mac/Linux:

    python3 -m venv venv

    source venv/bin/activate

## 2. Install required packages

pip install django django-crispy-forms crispy-bootstrap5 pillow reportlab django-filter

(optional)

pip install djangorestframework

## 3. Start Django Project

django-admin startproject trainingcentre .

## 4. Run initial server test

python manage.py migrate

python manage.py runserver

