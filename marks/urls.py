from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ExamMarksViewSet, FinalResultViewSet

router = DefaultRouter()
router.register(r'exam-marks', ExamMarksViewSet, basename='exammarks')
router.register(r'final-results', FinalResultViewSet, basename='finalresult')

urlpatterns = [
    path('api/', include(router.urls)),
]