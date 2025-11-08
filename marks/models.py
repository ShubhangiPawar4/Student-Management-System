from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from students.models import StudentInfo

class ExamMarks(models.Model):
    """
    Model to store exam marks for students
    """
    EXAM_TYPE_CHOICES = [
        ('ISE1', 'Internal Semester Exam 1'),
        ('MidTerm', 'Mid Term Exam'),
        ('EndTerm', 'End Term Exam'),
    ]
    
    reg_no = models.ForeignKey(
        StudentInfo, 
        on_delete=models.CASCADE, 
        to_field='reg_no',
        help_text="Student registration number"
    )
    exam_type = models.CharField(max_length=10, choices=EXAM_TYPE_CHOICES)
    
    # Subject marks with validation (0-100)
    subject1_marks = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Marks for Subject 1 (0-100)"
    )
    subject2_marks = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Marks for Subject 2 (0-100)"
    )
    subject3_marks = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Marks for Subject 3 (0-100)"
    )
    subject4_marks = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Marks for Subject 4 (0-100)"
    )
    subject5_marks = models.IntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Marks for Subject 5 (0-100)"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'exam_marks'
        verbose_name = 'Exam Mark'
        verbose_name_plural = 'Exam Marks'
        unique_together = ['reg_no', 'exam_type']  # One record per student per exam type
        ordering = ['reg_no', 'exam_type']
        
    def __str__(self):
        return f"{self.reg_no} - {self.exam_type}"
    
    @property
    def total_marks(self):
        """Calculate total marks for this exam"""
        return (self.subject1_marks + self.subject2_marks + self.subject3_marks + 
                self.subject4_marks + self.subject5_marks)
    
    @property
    def average_marks(self):
        """Calculate average marks for this exam"""
        return self.total_marks / 5


class FinalResult(models.Model):
    """
    Model to store computed final results with weighted totals and grades
    """
    GRADE_CHOICES = [
        ('A', 'A (85% and above)'),
        ('B', 'B (70% - 84%)'),
        ('C', 'C (55% - 69%)'),
        ('D', 'D (40% - 54%)'),
        ('F', 'F (Below 40%)'),
    ]
    
    reg_no = models.OneToOneField(
        StudentInfo, 
        on_delete=models.CASCADE, 
        to_field='reg_no',
        primary_key=True,
        help_text="Student registration number"
    )
    
    # Weighted total marks for each subject (out of 100)
    subject1_total = models.FloatField(default=0.0, help_text="Weighted total for Subject 1")
    subject2_total = models.FloatField(default=0.0, help_text="Weighted total for Subject 2")
    subject3_total = models.FloatField(default=0.0, help_text="Weighted total for Subject 3")
    subject4_total = models.FloatField(default=0.0, help_text="Weighted total for Subject 4")
    subject5_total = models.FloatField(default=0.0, help_text="Weighted total for Subject 5")
    
    # Grades for each subject
    subject1_grade = models.CharField(max_length=1, choices=GRADE_CHOICES, default='F')
    subject2_grade = models.CharField(max_length=1, choices=GRADE_CHOICES, default='F')
    subject3_grade = models.CharField(max_length=1, choices=GRADE_CHOICES, default='F')
    subject4_grade = models.CharField(max_length=1, choices=GRADE_CHOICES, default='F')
    subject5_grade = models.CharField(max_length=1, choices=GRADE_CHOICES, default='F')
    
    # Overall statistics
    overall_percentage = models.FloatField(default=0.0, help_text="Overall percentage")
    overall_grade = models.CharField(max_length=1, choices=GRADE_CHOICES, default='F')
    gpa = models.FloatField(default=0.0, help_text="Grade Point Average (4.0 scale)")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'final_result'
        verbose_name = 'Final Result'
        verbose_name_plural = 'Final Results'
        ordering = ['reg_no']
        
    def __str__(self):
        return f"{self.reg_no} - Final Result"
    
    @staticmethod
    def calculate_grade(percentage):
        """Calculate grade based on percentage"""
        if percentage >= 85:
            return 'A'
        elif percentage >= 70:
            return 'B'
        elif percentage >= 55:
            return 'C'
        elif percentage >= 40:
            return 'D'
        else:
            return 'F'
    
    @staticmethod
    def grade_to_points(grade):
        """Convert grade to points for GPA calculation"""
        grade_points = {
            'A': 4.0,
            'B': 3.0,
            'C': 2.0,
            'D': 1.0,
            'F': 0.0,
        }
        return grade_points.get(grade, 0.0)
    
    def calculate_final_results(self):
        """
        Calculate weighted totals and grades based on exam weightages:
        ISE1: 20%, MidTerm: 20%, EndTerm: 60%
        """
        try:
            # Get all exam marks for this student
            ise1_marks = ExamMarks.objects.filter(reg_no=self.reg_no, exam_type='ISE1').first()
            midterm_marks = ExamMarks.objects.filter(reg_no=self.reg_no, exam_type='MidTerm').first()
            endterm_marks = ExamMarks.objects.filter(reg_no=self.reg_no, exam_type='EndTerm').first()
            
            # Weightages
            ise1_weight = 0.20
            midterm_weight = 0.20
            endterm_weight = 0.60
            
            # Calculate weighted totals for each subject
            subjects = ['subject1', 'subject2', 'subject3', 'subject4', 'subject5']
            subject_totals = []
            subject_grades = []
            
            for subject in subjects:
                ise1_score = getattr(ise1_marks, f'{subject}_marks', 0) if ise1_marks else 0
                midterm_score = getattr(midterm_marks, f'{subject}_marks', 0) if midterm_marks else 0
                endterm_score = getattr(endterm_marks, f'{subject}_marks', 0) if endterm_marks else 0
                
                # Calculate weighted total
                weighted_total = (ise1_score * ise1_weight + 
                                midterm_score * midterm_weight + 
                                endterm_score * endterm_weight)
                
                subject_totals.append(weighted_total)
                subject_grades.append(self.calculate_grade(weighted_total))
            
            # Update subject totals and grades
            self.subject1_total = subject_totals[0]
            self.subject2_total = subject_totals[1]
            self.subject3_total = subject_totals[2]
            self.subject4_total = subject_totals[3]
            self.subject5_total = subject_totals[4]
            
            self.subject1_grade = subject_grades[0]
            self.subject2_grade = subject_grades[1]
            self.subject3_grade = subject_grades[2]
            self.subject4_grade = subject_grades[3]
            self.subject5_grade = subject_grades[4]
            
            # Calculate overall statistics
            self.overall_percentage = sum(subject_totals) / 5
            self.overall_grade = self.calculate_grade(self.overall_percentage)
            
            # Calculate GPA (average of grade points)
            grade_points = [self.grade_to_points(grade) for grade in subject_grades]
            self.gpa = sum(grade_points) / 5
            
            self.save()
            
        except Exception as e:
            print(f"Error calculating final results for {self.reg_no}: {e}")
    
    @property
    def branch(self):
        """Get student's branch"""
        return self.reg_no.branch
    
    @property
    def year(self):
        """Get student's year"""
        return self.reg_no.year
    
    @property
    def class_name(self):
        """Get student's class name"""
        return self.reg_no.class_name


# Signal handlers to automatically update FinalResult when ExamMarks change
@receiver(post_save, sender=ExamMarks)
def update_final_result_on_marks_save(sender, instance, **kwargs):
    """Update final result when exam marks are saved"""
    final_result, created = FinalResult.objects.get_or_create(reg_no=instance.reg_no)
    final_result.calculate_final_results()


@receiver(post_delete, sender=ExamMarks)
def update_final_result_on_marks_delete(sender, instance, **kwargs):
    """Update final result when exam marks are deleted"""
    try:
        final_result = FinalResult.objects.get(reg_no=instance.reg_no)
        final_result.calculate_final_results()
    except FinalResult.DoesNotExist:
        pass


@receiver(post_save, sender=StudentInfo)
def create_final_result_for_new_student(sender, instance, created, **kwargs):
    """Create FinalResult entry when a new student is created"""
    if created:
        FinalResult.objects.get_or_create(reg_no=instance)