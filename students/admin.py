from django.contrib import admin
from .models import StudentInfo

@admin.register(StudentInfo)
class StudentInfoAdmin(admin.ModelAdmin):
    """
    Admin configuration for StudentInfo model
    """
    list_display = [
        'reg_no', 'name', 'email', 'mobile', 
        'gender', 'branch', 'year', 'class_name', 
        'created_at'
    ]
    list_filter = ['branch', 'year', 'gender', 'created_at']
    search_fields = ['reg_no', 'name', 'email', 'mobile']
    ordering = ['reg_no']
    readonly_fields = ['created_at', 'updated_at', 'class_name']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('reg_no', 'name', 'email', 'mobile')
        }),
        ('Academic Information', {
            'fields': ('branch', 'year', 'class_name', 'gender')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_readonly_fields(self, request, obj=None):
        """Make reg_no readonly when editing existing student"""
        if obj:  # editing an existing object
            return self.readonly_fields + ('reg_no',)
        return self.readonly_fields
    
    def has_delete_permission(self, request, obj=None):
        """Custom delete permission logic if needed"""
        return super().has_delete_permission(request, obj)
    
    # Custom admin actions
    actions = ['export_students_csv']
    
    def export_students_csv(self, request, queryset):
        """Export selected students to CSV"""
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="students.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'Registration No', 'Name', 'Email', 'Mobile', 
            'Gender', 'Branch', 'Year', 'Class', 'Created Date'
        ])
        
        for student in queryset:
            writer.writerow([
                student.reg_no,
                student.name,
                student.email,
                student.mobile,
                student.gender,
                student.get_branch_display(),
                student.get_year_display(),
                student.class_name,
                student.created_at.strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        return response
    
    export_students_csv.short_description = "Export selected students to CSV"