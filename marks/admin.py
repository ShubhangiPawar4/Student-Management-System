from django.contrib import admin
from .models import ExamMarks, FinalResult

@admin.register(ExamMarks)
class ExamMarksAdmin(admin.ModelAdmin):
    """
    Admin configuration for ExamMarks model
    """
    list_display = [
        'reg_no', 'exam_type', 'subject1_marks', 'subject2_marks', 
        'subject3_marks', 'subject4_marks', 'subject5_marks', 
        'total_marks', 'average_marks', 'created_at'
    ]
    list_filter = ['exam_type', 'reg_no__branch', 'reg_no__year', 'created_at']
    search_fields = ['reg_no__reg_no', 'reg_no__name', 'exam_type']
    ordering = ['reg_no', 'exam_type']
    readonly_fields = ['total_marks', 'average_marks', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Exam Information', {
            'fields': ('reg_no', 'exam_type')
        }),
        ('Subject Marks', {
            'fields': (
                'subject1_marks', 'subject2_marks', 'subject3_marks',
                'subject4_marks', 'subject5_marks'
            )
        }),
        ('Calculated Fields', {
            'fields': ('total_marks', 'average_marks'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        """Make reg_no and exam_type readonly when editing"""
        if obj:  # editing an existing object
            return self.readonly_fields + ('reg_no', 'exam_type')
        return self.readonly_fields
    
    # Custom admin actions
    actions = ['export_marks_csv', 'recalculate_final_results']
    
    def export_marks_csv(self, request, queryset):
        """Export selected marks to CSV"""
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="exam_marks.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'Registration No', 'Student Name', 'Exam Type',
            'Subject 1', 'Subject 2', 'Subject 3', 'Subject 4', 'Subject 5',
            'Total', 'Average', 'Date Created'
        ])
        
        for marks in queryset:
            writer.writerow([
                marks.reg_no.reg_no,
                marks.reg_no.name,
                marks.get_exam_type_display(),
                marks.subject1_marks,
                marks.subject2_marks,
                marks.subject3_marks,
                marks.subject4_marks,
                marks.subject5_marks,
                marks.total_marks,
                marks.average_marks,
                marks.created_at.strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        return response
    
    export_marks_csv.short_description = "Export selected marks to CSV"
    
    def recalculate_final_results(self, request, queryset):
        """Recalculate final results for affected students"""
        student_reg_nos = set(marks.reg_no for marks in queryset)
        
        for student in student_reg_nos:
            try:
                final_result = FinalResult.objects.get(reg_no=student)
                final_result.calculate_final_results()
            except FinalResult.DoesNotExist:
                FinalResult.objects.create(reg_no=student)
        
        self.message_user(
            request, 
            f"Final results recalculated for {len(student_reg_nos)} students."
        )
    
    recalculate_final_results.short_description = "Recalculate final results for affected students"


@admin.register(FinalResult)
class FinalResultAdmin(admin.ModelAdmin):
    """
    Admin configuration for FinalResult model
    """
    list_display = [
        'reg_no', 'branch', 'year', 'class_name',
        'subject1_total', 'subject1_grade',
        'subject2_total', 'subject2_grade',
        'subject3_total', 'subject3_grade',
        'subject4_total', 'subject4_grade',
        'subject5_total', 'subject5_grade',
        'overall_percentage', 'overall_grade', 'gpa'
    ]
    list_filter = [
        'reg_no__branch', 'reg_no__year', 'overall_grade',
        'subject1_grade', 'subject2_grade', 'subject3_grade',
        'subject4_grade', 'subject5_grade'
    ]
    search_fields = ['reg_no__reg_no', 'reg_no__name']
    ordering = ['-overall_percentage']
    readonly_fields = [
        'branch', 'year', 'class_name', 'created_at', 'updated_at'
    ]
    
    fieldsets = (
        ('Student Information', {
            'fields': ('reg_no', 'branch', 'year', 'class_name')
        }),
        ('Subject 1', {
            'fields': ('subject1_total', 'subject1_grade'),
            'classes': ('collapse',)
        }),
        ('Subject 2', {
            'fields': ('subject2_total', 'subject2_grade'),
            'classes': ('collapse',)
        }),
        ('Subject 3', {
            'fields': ('subject3_total', 'subject3_grade'),
            'classes': ('collapse',)
        }),
        ('Subject 4', {
            'fields': ('subject4_total', 'subject4_grade'),
            'classes': ('collapse',)
        }),
        ('Subject 5', {
            'fields': ('subject5_total', 'subject5_grade'),
            'classes': ('collapse',)
        }),
        ('Overall Results', {
            'fields': ('overall_percentage', 'overall_grade', 'gpa')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        """Make reg_no readonly when editing"""
        if obj:  # editing an existing object
            return self.readonly_fields + ('reg_no',)
        return self.readonly_fields
    
    def has_add_permission(self, request):
        """Disable manual addition of final results"""
        return False
    
    # Custom admin actions
    actions = ['recalculate_results', 'export_results_csv']
    
    def recalculate_results(self, request, queryset):
        """Recalculate final results for selected students"""
        count = 0
        for final_result in queryset:
            final_result.calculate_final_results()
            count += 1
        
        self.message_user(
            request, 
            f"Final results recalculated for {count} students."
        )
    
    recalculate_results.short_description = "Recalculate selected final results"
    
    def export_results_csv(self, request, queryset):
        """Export selected final results to CSV"""
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="final_results.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'Registration No', 'Name', 'Branch', 'Year', 'Class',
            'Subject 1 Total', 'Subject 1 Grade',
            'Subject 2 Total', 'Subject 2 Grade',
            'Subject 3 Total', 'Subject 3 Grade',
            'Subject 4 Total', 'Subject 4 Grade',
            'Subject 5 Total', 'Subject 5 Grade',
            'Overall Percentage', 'Overall Grade', 'GPA'
        ])
        
        for result in queryset:
            writer.writerow([
                result.reg_no.reg_no,
                result.reg_no.name,
                result.reg_no.get_branch_display(),
                result.reg_no.get_year_display(),
                result.class_name,
                round(result.subject1_total, 2),
                result.subject1_grade,
                round(result.subject2_total, 2),
                result.subject2_grade,
                round(result.subject3_total, 2),
                result.subject3_grade,
                round(result.subject4_total, 2),
                result.subject4_grade,
                round(result.subject5_total, 2),
                result.subject5_grade,
                round(result.overall_percentage, 2),
                result.overall_grade,
                round(result.gpa, 2)
            ])
        
        return response
    
    export_results_csv.short_description = "Export selected results to CSV"