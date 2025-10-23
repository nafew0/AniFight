"""
URL configuration for API endpoints
"""
from django.urls import path
from . import views

app_name = 'api'

urlpatterns = [
    # GET endpoints
    path('templates/', views.list_templates, name='list_templates'),
    path('anime/', views.list_anime, name='list_anime'),
    path('characters/', views.list_characters, name='list_characters'),

    # POST endpoints
    path('draw/', views.draw_character, name='draw_character'),
    path('score/', views.calculate_score, name='calculate_score'),
]
