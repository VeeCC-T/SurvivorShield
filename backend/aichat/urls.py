"""
URL configuration for AI Chat endpoints.
"""
from django.urls import path
from . import views

app_name = 'aichat'

urlpatterns = [
    path('chat/', views.chat, name='chat'),
]
