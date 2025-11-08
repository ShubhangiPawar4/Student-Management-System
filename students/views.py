from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from .models import StudentInfo
from .serializers import (
    StudentInfoSerializer, 
    StudentInfoDetailSerializer,
    StudentInfoCreateSerializer,
    StudentInfoUpdateSerializer
)
from marks.serializers import StudentMarksDetailSerializer

class StudentInfoViewSet(viewsets.ModelViewSet):
    """
    ViewSet for StudentInfo with full CRUD operations
    """
    queryset = StudentInfo.objects.all()
    serializer_class = StudentInfoSerializer
    lookup_field = 'reg_no'
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['branch', 'year', 'gender']
    search_fields = ['reg_no', 'name', 'email', 'mobile']
    ordering_fields = ['reg_no', 'name', 'branch', 'year', 'created_at']
    ordering = ['reg_no']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'create':
            return StudentInfoCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return StudentInfoUpdateSerializer
        elif self.action == 'retrieve':
            return StudentInfoDetailSerializer
        elif self.action == 'full_details':
            return StudentMarksDetailSerializer
        return StudentInfoSerializer
    
    def create(self, request, *args, **kwargs):
        """Create a new student with enhanced response"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        student = serializer.save()
        
        # Return detailed response
        response_serializer = StudentInfoDetailSerializer(student)
        return Response(
            {
                'message': 'Student created successfully',
                'data': response_serializer.data
            }, 
            status=status.HTTP_201_CREATED
        )
    
    def update(self, request, *args, **kwargs):
        """Update student with enhanced response"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        student = serializer.save()
        
        response_serializer = StudentInfoDetailSerializer(student)
        return Response(
            {
                'message': 'Student updated successfully',
                'data': response_serializer.data
            }
        )
    
    def destroy(self, request, *args, **kwargs):
        """Delete student with confirmation message"""
        instance = self.get_object()
        reg_no = instance.reg_no
        name = instance.name
        
        self.perform_destroy(instance)
        
        return Response(
            {
                'message': f'Student {reg_no} ({name}) deleted successfully'
            },
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['get'])
    def full_details(self, request, reg_no=None):
        """
        Get complete student details including all exam marks and final results
        """
        student = self.get_object()
        serializer = StudentMarksDetailSerializer(student)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get statistics about students
        """
        total_students = StudentInfo.objects.count()
        
        # Statistics by branch
        branch_stats = {}
        for branch_code, branch_name in StudentInfo.BRANCH_CHOICES:
            count = StudentInfo.objects.filter(branch=branch_code).count()
            branch_stats[branch_code] = {
                'name': branch_name,
                'count': count
            }
        
        # Statistics by year
        year_stats = {}
        for year_num, year_name in StudentInfo.YEAR_CHOICES:
            count = StudentInfo.objects.filter(year=year_num).count()
            year_stats[year_num] = {
                'name': year_name,
                'count': count
            }
        
        # Gender statistics
        gender_stats = {}
        for gender_code, gender_name in StudentInfo.GENDER_CHOICES:
            count = StudentInfo.objects.filter(gender=gender_code).count()
            gender_stats[gender_code] = {
                'name': gender_name,
                'count': count
            }
        
        return Response({
            'total_students': total_students,
            'by_branch': branch_stats,
            'by_year': year_stats,
            'by_gender': gender_stats,
        })
    
    @action(detail=False, methods=['get'])
    def search_advanced(self, request):
        """
        Advanced search functionality
        """
        query = request.query_params.get('q', '')
        branch = request.query_params.get('branch', '')
        year = request.query_params.get('year', '')
        gender = request.query_params.get('gender', '')
        
        queryset = self.get_queryset()
        
        if query:
            queryset = queryset.filter(
                Q(reg_no__icontains=query) |
                Q(name__icontains=query) |
                Q(email__icontains=query) |
                Q(mobile__icontains=query)
            )
        
        if branch:
            queryset = queryset.filter(branch=branch)
        
        if year:
            try:
                year_int = int(year)
                queryset = queryset.filter(year=year_int)
            except ValueError:
                pass
        
        if gender:
            queryset = queryset.filter(gender=gender)
        
        # Apply pagination
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """
        Create multiple students at once
        """
        data = request.data
        if not isinstance(data, list):
            return Response(
                {'error': 'Expected a list of student data'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        created_students = []
        errors = []
        
        for i, student_data in enumerate(data):
            serializer = StudentInfoCreateSerializer(data=student_data)
            if serializer.is_valid():
                student = serializer.save()
                created_students.append(student)
            else:
                errors.append({
                    'index': i,
                    'data': student_data,
                    'errors': serializer.errors
                })
        
        response_data = {
            'created_count': len(created_students),
            'error_count': len(errors),
        }
        
        if created_students:
            response_data['created_students'] = StudentInfoSerializer(created_students, many=True).data
        
        if errors:
            response_data['errors'] = errors
        
        status_code = status.HTTP_201_CREATED if created_students else status.HTTP_400_BAD_REQUEST
        return Response(response_data, status=status_code)