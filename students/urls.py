from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import StudentInfoViewSet

router = DefaultRouter()
router.register(r'students', StudentInfoViewSet, basename='student')

urlpatterns = [
    path('api/', include(router.urls)),
]