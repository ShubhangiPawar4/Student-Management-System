from rest_framework import serializers
from .models import ExamMarks, FinalResult
from students.models import StudentInfo
from students.serializers import StudentInfoSerializer

class ExamMarksSerializer(serializers.ModelSerializer):
    """
    Serializer for ExamMarks model
    """
    student_name = serializers.CharField(source='reg_no.name', read_only=True)
    student_branch = serializers.CharField(source='reg_no.branch', read_only=True)
    student_year = serializers.IntegerField(source='reg_no.year', read_only=True)
    exam_type_display = serializers.CharField(source='get_exam_type_display', read_only=True)
    total_marks = serializers.ReadOnlyField()
    average_marks = serializers.ReadOnlyField()
    
    class Meta:
        model = ExamMarks
        fields = [
            'id', 'reg_no', 'student_name', 'student_branch', 'student_year',
            'exam_type', 'exam_type_display',
            'subject1_marks', 'subject2_marks', 'subject3_marks', 
            'subject4_marks', 'subject5_marks',
            'total_marks', 'average_marks',
            'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'reg_no': {'help_text': 'Student registration number'},
            'exam_type': {'help_text': 'Type of exam (ISE1, MidTerm, EndTerm)'},
            'subject1_marks': {'help_text': 'Marks for Subject 1 (0-100)'},
            'subject2_marks': {'help_text': 'Marks for Subject 2 (0-100)'},
            'subject3_marks': {'help_text': 'Marks for Subject 3 (0-100)'},
            'subject4_marks': {'help_text': 'Marks for Subject 4 (0-100)'},
            'subject5_marks': {'help_text': 'Marks for Subject 5 (0-100)'},
        }
    
    def validate_reg_no(self, value):
        """Validate that the student exists"""
        if not StudentInfo.objects.filter(reg_no=value).exists():
            raise serializers.ValidationError(f"Student with registration number {value} does not exist")
        return value
    
    def validate(self, data):
        """Cross-field validation for marks"""
        marks_fields = ['subject1_marks', 'subject2_marks', 'subject3_marks', 
                       'subject4_marks', 'subject5_marks']
        
        for field in marks_fields:
            if field in data:
                mark = data[field]
                if mark < 0 or mark > 100:
                    raise serializers.ValidationError(f"{field} must be between 0 and 100")
        
        return data


class ExamMarksCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating exam marks
    """
    class Meta:
        model = ExamMarks
        fields = [
            'reg_no', 'exam_type',
            'subject1_marks', 'subject2_marks', 'subject3_marks', 
            'subject4_marks', 'subject5_marks'
        ]
    
    def create(self, validated_data):
        """Custom create method to handle unique constraint"""
        reg_no = validated_data['reg_no']
        exam_type = validated_data['exam_type']
        
        # Check if marks already exist for this student and exam type
        existing_marks = ExamMarks.objects.filter(reg_no=reg_no, exam_type=exam_type).first()
        if existing_marks:
            raise serializers.ValidationError(
                f"Marks for {exam_type} already exist for student {reg_no.reg_no}. Use PUT to update."
            )
        
        return super().create(validated_data)


class ExamMarksUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating exam marks (excluding reg_no and exam_type)
    """
    reg_no = serializers.CharField(read_only=True)
    exam_type = serializers.CharField(read_only=True)
    
    class Meta:
        model = ExamMarks
        fields = [
            'reg_no', 'exam_type',
            'subject1_marks', 'subject2_marks', 'subject3_marks', 
            'subject4_marks', 'subject5_marks'
        ]


class FinalResultSerializer(serializers.ModelSerializer):
    """
    Serializer for FinalResult model
    """
    student_info = StudentInfoSerializer(source='reg_no', read_only=True)
    branch = serializers.ReadOnlyField()
    year = serializers.ReadOnlyField()
    class_name = serializers.ReadOnlyField()
    
    # Grade displays
    subject1_grade_display = serializers.CharField(source='get_subject1_grade_display', read_only=True)
    subject2_grade_display = serializers.CharField(source='get_subject2_grade_display', read_only=True)
    subject3_grade_display = serializers.CharField(source='get_subject3_grade_display', read_only=True)
    subject4_grade_display = serializers.CharField(source='get_subject4_grade_display', read_only=True)
    subject5_grade_display = serializers.CharField(source='get_subject5_grade_display', read_only=True)
    overall_grade_display = serializers.CharField(source='get_overall_grade_display', read_only=True)
    
    class Meta:
        model = FinalResult
        fields = [
            'reg_no', 'student_info', 'branch', 'year', 'class_name',
            'subject1_total', 'subject2_total', 'subject3_total', 
            'subject4_total', 'subject5_total',
            'subject1_grade', 'subject1_grade_display',
            'subject2_grade', 'subject2_grade_display',
            'subject3_grade', 'subject3_grade_display',
            'subject4_grade', 'subject4_grade_display',
            'subject5_grade', 'subject5_grade_display',
            'overall_percentage', 'overall_grade', 'overall_grade_display',
            'gpa', 'created_at', 'updated_at'
        ]


class StudentMarksDetailSerializer(serializers.ModelSerializer):
    """
    Comprehensive serializer showing student with all marks and final result
    """
    exam_marks = ExamMarksSerializer(source='exammarks_set', many=True, read_only=True)
    final_result = FinalResultSerializer(source='finalresult', read_only=True)
    class_name = serializers.ReadOnlyField()
    
    class Meta:
        model = StudentInfo
        fields = [
            'reg_no', 'name', 'email', 'mobile', 'gender', 
            'branch', 'year', 'class_name',
            'exam_marks', 'final_result',
            'created_at', 'updated_at'
        ]


class GradeSheetSerializer(serializers.Serializer):
    """
    Serializer for grade sheet report
    """
    reg_no = serializers.CharField()
    name = serializers.CharField()
    branch = serializers.CharField()
    year = serializers.IntegerField()
    class_name = serializers.CharField()
    
    # Subject-wise details
    subject1_ise1 = serializers.IntegerField(default=0)
    subject1_midterm = serializers.IntegerField(default=0)
    subject1_endterm = serializers.IntegerField(default=0)
    subject1_total = serializers.FloatField()
    subject1_grade = serializers.CharField()
    
    subject2_ise1 = serializers.IntegerField(default=0)
    subject2_midterm = serializers.IntegerField(default=0)
    subject2_endterm = serializers.IntegerField(default=0)
    subject2_total = serializers.FloatField()
    subject2_grade = serializers.CharField()
    
    subject3_ise1 = serializers.IntegerField(default=0)
    subject3_midterm = serializers.IntegerField(default=0)
    subject3_endterm = serializers.IntegerField(default=0)
    subject3_total = serializers.FloatField()
    subject3_grade = serializers.CharField()
    
    subject4_ise1 = serializers.IntegerField(default=0)
    subject4_midterm = serializers.IntegerField(default=0)
    subject4_endterm = serializers.IntegerField(default=0)
    subject4_total = serializers.FloatField()
    subject4_grade = serializers.CharField()
    
    subject5_ise1 = serializers.IntegerField(default=0)
    subject5_midterm = serializers.IntegerField(default=0)
    subject5_endterm = serializers.IntegerField(default=0)
    subject5_total = serializers.FloatField()
    subject5_grade = serializers.CharField()
    
    overall_percentage = serializers.FloatField()
    overall_grade = serializers.CharField()
    gpa = serializers.FloatField()