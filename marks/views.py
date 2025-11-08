from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Avg, Count
from .models import ExamMarks, FinalResult
from students.models import StudentInfo
from .serializers import (
    ExamMarksSerializer,
    ExamMarksCreateSerializer,
    ExamMarksUpdateSerializer,
    FinalResultSerializer,
    GradeSheetSerializer
)

class ExamMarksViewSet(viewsets.ModelViewSet):
    """
    ViewSet for ExamMarks with full CRUD operations
    """
    queryset = ExamMarks.objects.select_related('reg_no').all()
    serializer_class = ExamMarksSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['reg_no', 'exam_type', 'reg_no__branch', 'reg_no__year']
    search_fields = ['reg_no__reg_no', 'reg_no__name', 'exam_type']
    ordering_fields = ['reg_no', 'exam_type', 'created_at']
    ordering = ['reg_no', 'exam_type']
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action"""
        if self.action == 'create':
            return ExamMarksCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return ExamMarksUpdateSerializer
        return ExamMarksSerializer
    
    def create(self, request, *args, **kwargs):
        """Create exam marks with enhanced response"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        exam_marks = serializer.save()
        
        # Return detailed response
        response_serializer = ExamMarksSerializer(exam_marks)
        return Response(
            {
                'message': 'Exam marks created successfully',
                'data': response_serializer.data
            },
            status=status.HTTP_201_CREATED
        )
    
    def update(self, request, *args, **kwargs):
        """Update exam marks with enhanced response"""
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        exam_marks = serializer.save()
        
        response_serializer = ExamMarksSerializer(exam_marks)
        return Response(
            {
                'message': 'Exam marks updated successfully',
                'data': response_serializer.data
            }
        )
    
    def destroy(self, request, *args, **kwargs):
        """Delete exam marks with confirmation message"""
        instance = self.get_object()
        reg_no = instance.reg_no.reg_no
        exam_type = instance.exam_type
        
        self.perform_destroy(instance)
        
        return Response(
            {
                'message': f'Exam marks for {reg_no} ({exam_type}) deleted successfully'
            },
            status=status.HTTP_200_OK
        )
    
    @action(detail=False, methods=['get'])
    def by_student(self, request):
        """
        Get all exam marks for a specific student
        """
        reg_no = request.query_params.get('reg_no')
        if not reg_no:
            return Response(
                {'error': 'reg_no parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset().filter(reg_no=reg_no)
        serializer = self.get_serializer(queryset, many=True)
        
        return Response({
            'reg_no': reg_no,
            'exam_marks': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def by_exam_type(self, request):
        """
        Get all marks for a specific exam type
        """
        exam_type = request.query_params.get('exam_type')
        if not exam_type:
            return Response(
                {'error': 'exam_type parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.get_queryset().filter(exam_type=exam_type)
        
        # Apply additional filters if provided
        branch = request.query_params.get('branch')
        year = request.query_params.get('year')
        
        if branch:
            queryset = queryset.filter(reg_no__branch=branch)
        if year:
            try:
                year_int = int(year)
                queryset = queryset.filter(reg_no__year=year_int)
            except ValueError:
                pass
        
        # Apply pagination
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get statistics about exam marks
        """
        total_records = ExamMarks.objects.count()
        
        # Statistics by exam type
        exam_type_stats = {}
        for exam_type_code, exam_type_name in ExamMarks.EXAM_TYPE_CHOICES:
            queryset = ExamMarks.objects.filter(exam_type=exam_type_code)
            count = queryset.count()
            
            if count > 0:
                avg_marks = {
                    'subject1': queryset.aggregate(avg=Avg('subject1_marks'))['avg'],
                    'subject2': queryset.aggregate(avg=Avg('subject2_marks'))['avg'],
                    'subject3': queryset.aggregate(avg=Avg('subject3_marks'))['avg'],
                    'subject4': queryset.aggregate(avg=Avg('subject4_marks'))['avg'],
                    'subject5': queryset.aggregate(avg=Avg('subject5_marks'))['avg'],
                }
                
                exam_type_stats[exam_type_code] = {
                    'name': exam_type_name,
                    'count': count,
                    'average_marks': avg_marks
                }
        
        return Response({
            'total_records': total_records,
            'by_exam_type': exam_type_stats,
        })
    
    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """
        Create multiple exam marks at once
        """
        data = request.data
        if not isinstance(data, list):
            return Response(
                {'error': 'Expected a list of exam marks data'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        created_marks = []
        errors = []
        
        for i, marks_data in enumerate(data):
            serializer = ExamMarksCreateSerializer(data=marks_data)
            if serializer.is_valid():
                marks = serializer.save()
                created_marks.append(marks)
            else:
                errors.append({
                    'index': i,
                    'data': marks_data,
                    'errors': serializer.errors
                })
        
        response_data = {
            'created_count': len(created_marks),
            'error_count': len(errors),
        }
        
        if created_marks:
            response_data['created_marks'] = ExamMarksSerializer(created_marks, many=True).data
        
        if errors:
            response_data['errors'] = errors
        
        status_code = status.HTTP_201_CREATED if created_marks else status.HTTP_400_BAD_REQUEST
        return Response(response_data, status=status_code)


class FinalResultViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for FinalResult (read-only as it's computed automatically)
    """
    queryset = FinalResult.objects.select_related('reg_no').all()
    serializer_class = FinalResultSerializer
    lookup_field = 'reg_no'
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['reg_no__branch', 'reg_no__year', 'overall_grade']
    search_fields = ['reg_no__reg_no', 'reg_no__name']
    ordering_fields = ['reg_no', 'overall_percentage', 'gpa', 'created_at']
    ordering = ['-overall_percentage']
    
    @action(detail=True, methods=['post'])
    def recalculate(self, request, reg_no=None):
        """
        Manually trigger recalculation of final results for a student
        """
        final_result = self.get_object()
        final_result.calculate_final_results()
        
        serializer = self.get_serializer(final_result)
        return Response({
            'message': 'Final results recalculated successfully',
            'data': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def grade_sheet(self, request):
        """
        Generate comprehensive grade sheet for students
        """
        branch = request.query_params.get('branch')
        year = request.query_params.get('year')
        reg_no = request.query_params.get('reg_no')
        
        queryset = self.get_queryset()
        
        if reg_no:
            queryset = queryset.filter(reg_no=reg_no)
        if branch:
            queryset = queryset.filter(reg_no__branch=branch)
        if year:
            try:
                year_int = int(year)
                queryset = queryset.filter(reg_no__year=year_int)
            except ValueError:
                pass
        
        grade_sheets = []
        
        for final_result in queryset:
            student = final_result.reg_no
            
            # Get all exam marks for this student
            ise1_marks = ExamMarks.objects.filter(reg_no=student, exam_type='ISE1').first()
            midterm_marks = ExamMarks.objects.filter(reg_no=student, exam_type='MidTerm').first()
            endterm_marks = ExamMarks.objects.filter(reg_no=student, exam_type='EndTerm').first()
            
            grade_sheet_data = {
                'reg_no': student.reg_no,
                'name': student.name,
                'branch': student.branch,
                'year': student.year,
                'class_name': student.class_name,
                
                # Subject 1
                'subject1_ise1': ise1_marks.subject1_marks if ise1_marks else 0,
                'subject1_midterm': midterm_marks.subject1_marks if midterm_marks else 0,
                'subject1_endterm': endterm_marks.subject1_marks if endterm_marks else 0,
                'subject1_total': final_result.subject1_total,
                'subject1_grade': final_result.subject1_grade,
                
                # Subject 2
                'subject2_ise1': ise1_marks.subject2_marks if ise1_marks else 0,
                'subject2_midterm': midterm_marks.subject2_marks if midterm_marks else 0,
                'subject2_endterm': endterm_marks.subject2_marks if endterm_marks else 0,
                'subject2_total': final_result.subject2_total,
                'subject2_grade': final_result.subject2_grade,
                
                # Subject 3
                'subject3_ise1': ise1_marks.subject3_marks if ise1_marks else 0,
                'subject3_midterm': midterm_marks.subject3_marks if midterm_marks else 0,
                'subject3_endterm': endterm_marks.subject3_marks if endterm_marks else 0,
                'subject3_total': final_result.subject3_total,
                'subject3_grade': final_result.subject3_grade,
                
                # Subject 4
                'subject4_ise1': ise1_marks.subject4_marks if ise1_marks else 0,
                'subject4_midterm': midterm_marks.subject4_marks if midterm_marks else 0,
                'subject4_endterm': endterm_marks.subject4_marks if endterm_marks else 0,
                'subject4_total': final_result.subject4_total,
                'subject4_grade': final_result.subject4_grade,
                
                # Subject 5
                'subject5_ise1': ise1_marks.subject5_marks if ise1_marks else 0,
                'subject5_midterm': midterm_marks.subject5_marks if midterm_marks else 0,
                'subject5_endterm': endterm_marks.subject5_marks if endterm_marks else 0,
                'subject5_total': final_result.subject5_total,
                'subject5_grade': final_result.subject5_grade,
                
                # Overall
                'overall_percentage': final_result.overall_percentage,
                'overall_grade': final_result.overall_grade,
                'gpa': final_result.gpa,
            }
            
            grade_sheets.append(grade_sheet_data)
        
        serializer = GradeSheetSerializer(grade_sheets, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get statistics about final results
        """
        total_results = FinalResult.objects.count()
        
        # Grade distribution
        grade_distribution = {}
        for grade_code, grade_name in FinalResult.GRADE_CHOICES:
            count = FinalResult.objects.filter(overall_grade=grade_code).count()
            percentage = (count / total_results * 100) if total_results > 0 else 0
            grade_distribution[grade_code] = {
                'name': grade_name,
                'count': count,
                'percentage': round(percentage, 2)
            }
        
        # Average statistics
        avg_stats = FinalResult.objects.aggregate(
            avg_percentage=Avg('overall_percentage'),
            avg_gpa=Avg('gpa')
        )
        
        # Top performers
        top_performers = FinalResult.objects.select_related('reg_no').order_by('-overall_percentage')[:10]
        top_performers_data = FinalResultSerializer(top_performers, many=True).data
        
        return Response({
            'total_results': total_results,
            'grade_distribution': grade_distribution,
            'average_percentage': round(avg_stats['avg_percentage'] or 0, 2),
            'average_gpa': round(avg_stats['avg_gpa'] or 0, 2),
            'top_performers': top_performers_data,
        })