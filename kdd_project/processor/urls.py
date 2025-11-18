# processor/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # ahora va directo a los resultados
]