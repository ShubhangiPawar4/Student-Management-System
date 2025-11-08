from django.contrib import admin
from django.urls import path, include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

# Swagger/OpenAPI schema configuration
schema_view = get_schema_view(
    openapi.Info(
        title="Student Academic Records API",
        default_version='v1',
        description="""
        A comprehensive Django REST API for managing student academic records.
        
        ## Features
        - Complete CRUD operations for students and exam marks
        - Automatic calculation of weighted totals and grades
        - Final result computation with GPA calculation
        - Filtering, searching, and pagination
        - Bulk operations support
        - Statistical reporting
        - Grade sheet generation
        
        ## Grade Calculation
        - ISE1: 20% weightage
        - MidTerm: 20% weightage  
        - EndTerm: 60% weightage
        
        ## Grading Scale
        - A: ≥85%
        - B: 70–84%
        - C: 55–69%
        - D: 40–54%
        - F: <40%
        """,
        terms_of_service="https://www.example.com/terms/",
        contact=openapi.Contact(email="admin@studentrecords.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    # Admin
    path('admin/', admin.site.urls),
    
    # API Documentation
    path('', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('swagger.json', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    
    # API endpoints
    path('', include('students.urls')),
    path('', include('marks.urls')),
    
    # DRF Browsable API
    path('api-auth/', include('rest_framework.urls')),
]