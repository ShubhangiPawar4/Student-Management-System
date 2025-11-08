from django.db import models
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator

class StudentInfo(models.Model):
    """
    Model to store student information
    """
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    ]
    
    BRANCH_CHOICES = [
        ('CSE', 'Computer Science Engineering'),
        ('IT', 'Information Technology'),
        ('ECE', 'Electronics and Communication Engineering'),
        ('ME', 'Mechanical Engineering'),
        ('CE', 'Civil Engineering'),
        ('EE', 'Electrical Engineering'),
        ('AI-ML', 'Artificial Intelligence and Machine Learning'),
        ('DS', 'Data Science'),
        ('IOT', 'Internet of Things'),
        ('BT', 'Biotechnology'),
    ]
    
    YEAR_CHOICES = [
        (1, 'First Year'),
        (2, 'Second Year'),
        (3, 'Third Year'),
        (4, 'Fourth Year'),
    ]
    
    reg_no = models.CharField(
        max_length=20, 
        primary_key=True, 
        unique=True,
        validators=[RegexValidator(
            regex=r'^[A-Z0-9]+$',
            message='Registration number should contain only uppercase letters and numbers'
        )],
        help_text="Unique registration number for the student"
    )
    name = models.CharField(max_length=100, help_text="Full name of the student")
    email = models.EmailField(unique=True, help_text="Unique email address")
    mobile = models.CharField(
        max_length=10,
        validators=[RegexValidator(
            regex=r'^\d{10}$',
            message='Mobile number must be exactly 10 digits'
        )],
        help_text="10-digit mobile number"
    )
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    branch = models.CharField(max_length=10, choices=BRANCH_CHOICES)
    year = models.IntegerField(
        choices=YEAR_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(4)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'student_info'
        verbose_name = 'Student Information'
        verbose_name_plural = 'Students Information'
        ordering = ['reg_no']
        
    def __str__(self):
        return f"{self.reg_no} - {self.name}"
    
    @property
    def class_name(self):
        """Return class name based on year"""
        class_mapping = {
            1: 'FY',  # First Year
            2: 'SY',  # Second Year
            3: 'TY',  # Third Year
            4: 'BE',  # Bachelor of Engineering (Final Year)
        }
        return class_mapping.get(self.year, 'Unknown')
    
    def get_branch_display_full(self):
        """Get full branch name"""
        return dict(self.BRANCH_CHOICES).get(self.branch, self.branch)