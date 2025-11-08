from rest_framework import serializers
from .models import StudentInfo

class StudentInfoSerializer(serializers.ModelSerializer):
    """
    Serializer for StudentInfo model with additional computed fields
    """
    class_name = serializers.ReadOnlyField()
    branch_display = serializers.CharField(source='get_branch_display_full', read_only=True)
    year_display = serializers.CharField(source='get_year_display', read_only=True)
    
    class Meta:
        model = StudentInfo
        fields = [
            'reg_no', 'name', 'email', 'mobile', 'gender', 
            'branch', 'branch_display', 'year', 'year_display', 
            'class_name', 'created_at', 'updated_at'
        ]
        extra_kwargs = {
            'reg_no': {'help_text': 'Unique registration number (uppercase letters and numbers only)'},
            'name': {'help_text': 'Full name of the student'},
            'email': {'help_text': 'Unique email address'},
            'mobile': {'help_text': '10-digit mobile number'},
            'gender': {'help_text': 'Student gender'},
            'branch': {'help_text': 'Academic branch/department'},
            'year': {'help_text': 'Current academic year (1-4)'},
        }
    
    def validate_reg_no(self, value):
        """Custom validation for registration number"""
        if not value.isupper():
            raise serializers.ValidationError("Registration number must be in uppercase")
        if not value.replace('-', '').isalnum():
            raise serializers.ValidationError("Registration number can only contain letters, numbers, and hyphens")
        return value
    
    def validate_mobile(self, value):
        """Custom validation for mobile number"""
        if not value.isdigit():
            raise serializers.ValidationError("Mobile number must contain only digits")
        if len(value) != 10:
            raise serializers.ValidationError("Mobile number must be exactly 10 digits")
        return value


class StudentInfoDetailSerializer(StudentInfoSerializer):
    """
    Detailed serializer for StudentInfo with related data
    """
    exam_marks_count = serializers.SerializerMethodField()
    has_final_result = serializers.SerializerMethodField()
    
    class Meta(StudentInfoSerializer.Meta):
        fields = StudentInfoSerializer.Meta.fields + ['exam_marks_count', 'has_final_result']
    
    def get_exam_marks_count(self, obj):
        """Get count of exam marks entries for this student"""
        return obj.exammarks_set.count()
    
    def get_has_final_result(self, obj):
        """Check if student has final result calculated"""
        return hasattr(obj, 'finalresult')


class StudentInfoCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new students with enhanced validation
    """
    class Meta:
        model = StudentInfo
        fields = ['reg_no', 'name', 'email', 'mobile', 'gender', 'branch', 'year']
    
    def validate(self, data):
        """Cross-field validation"""
        # Check if email domain is appropriate for academic institution
        email = data.get('email', '').lower()
        if email and not any(domain in email for domain in ['edu', 'ac', 'student']):
            # This is just a warning, not a strict validation
            pass
        
        return data


class StudentInfoUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating student information (excluding reg_no)
    """
    reg_no = serializers.CharField(read_only=True)
    
    class Meta:
        model = StudentInfo
        fields = ['reg_no', 'name', 'email', 'mobile', 'gender', 'branch', 'year']
        extra_kwargs = {
            'email': {'required': False},
            'mobile': {'required': False},
        }