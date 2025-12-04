from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SafetyPlanViewSet

router = DefaultRouter()
router.register(r'', SafetyPlanViewSet, basename='safetyplan')

urlpatterns = [
    path('', include(router.urls)),
]
