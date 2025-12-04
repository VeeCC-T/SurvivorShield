from django.urls import path
from . import views

urlpatterns = [
    path('', views.sos_alert, name='sos-alert'),
]
