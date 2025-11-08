# Student Academic Records Management System

A comprehensive Django REST API backend for managing student academic records with automatic grade calculations and performance analytics.

## 🚀 Features

### Core Functionality
- **Complete CRUD Operations** for students and exam marks
- **Automatic Grade Calculation** with weighted totals (ISE1: 20%, MidTerm: 20%, EndTerm: 60%)
- **Real-time Final Results** computation with GPA calculation
- **Advanced Filtering & Search** capabilities
- **Bulk Operations** support for efficient data management
- **Statistical Reporting** and analytics
- **Grade Sheet Generation** with comprehensive reports

### API Capabilities
- **RESTful API Design** with Django REST Framework
- **Swagger/OpenAPI Documentation** for easy integration
- **Pagination** for large datasets
- **Error Handling** with detailed validation messages
- **Admin Panel** with custom actions and bulk operations

### Database Schema
- **Student Information** with academic branch and year tracking
- **Exam Marks** with subject-wise score recording
- **Final Results** with automatic computation using Django signals
- **Grade Assignment** based on percentage ranges (A/B/C/D/F)

## 📊 Grade Calculation Logic

The system uses the following weightage for final grade calculation:
- **ISE1 (Internal Semester Exam 1)**: 20%
- **MidTerm**: 20%
- **EndTerm**: 60%

### Grade Scale
- **A**: ≥85%
- **B**: 70–84%
- **C**: 55–69%
- **D**: 40–54%
- **F**: <40%

### Example Calculation
If a student scored:
- ISE1: 18/20, MidTerm: 15/20, EndTerm: 50/60
- Total: (18 × 0.2) + (15 × 0.2) + (50 × 0.6) = 36.6/60 × 100 = 61% (Grade B)

## 🛠 Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package installer)
- Git

### Quick Start

1. **Clone & Navigate**
   ```bash
   cd student_management_system
   ```

2. **Setup Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\\Scripts\\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Database Setup**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Load Sample Data**
   ```bash
   python manage.py loaddata fixtures/sample_data.json
   ```

6. **Create Admin User**
   ```bash
   python manage.py createsuperuser
   # Or use: admin/admin@example.com/admin123 (pre-created)
   ```

7. **Start Development Server**
   ```bash
   python manage.py runserver
   ```

8. **Access the Application**
   - **API Documentation**: http://127.0.0.1:8000/
   - **Admin Panel**: http://127.0.0.1:8000/admin/
   - **API Root**: http://127.0.0.1:8000/api/

## 📡 API Endpoints

### Student Management
- `GET /api/students/` - List all students with filtering
- `POST /api/students/` - Create new student
- `GET /api/students/{reg_no}/` - Get student details
- `PUT /api/students/{reg_no}/` - Update student
- `DELETE /api/students/{reg_no}/` - Delete student
- `GET /api/students/{reg_no}/full_details/` - Complete student record
- `GET /api/students/statistics/` - Student statistics
- `POST /api/students/bulk_create/` - Bulk create students

### Exam Marks Management
- `GET /api/exam-marks/` - List all exam marks
- `POST /api/exam-marks/` - Create exam marks
- `GET /api/exam-marks/{id}/` - Get specific marks
- `PUT /api/exam-marks/{id}/` - Update marks
- `DELETE /api/exam-marks/{id}/` - Delete marks
- `GET /api/exam-marks/by_student/?reg_no=CSE001` - Student's all marks
- `GET /api/exam-marks/by_exam_type/?exam_type=ISE1` - Marks by exam type
- `POST /api/exam-marks/bulk_create/` - Bulk create marks

### Final Results & Reports
- `GET /api/final-results/` - List all final results
- `GET /api/final-results/{reg_no}/` - Get student's final result
- `POST /api/final-results/{reg_no}/recalculate/` - Recalculate results
- `GET /api/final-results/grade_sheet/` - Generate grade sheets
- `GET /api/final-results/statistics/` - Results statistics

### Query Parameters
- **Filtering**: `?branch=CSE&year=3&exam_type=ISE1`
- **Search**: `?search=john`
- **Ordering**: `?ordering=-overall_percentage`
- **Pagination**: `?page=2&page_size=10`

## 💾 Database Models

### StudentInfo
- `reg_no` (PK): Unique registration number
- `name`: Full name
- `email`: Unique email address
- `mobile`: 10-digit phone number
- `gender`: Male/Female/Other
- `branch`: Academic branch (CSE, IT, ECE, etc.)
- `year`: Academic year (1-4)

### ExamMarks
- `reg_no` (FK): Reference to student
- `exam_type`: ISE1/MidTerm/EndTerm
- `subject1_marks` to `subject5_marks`: Individual subject scores (0-100)

### FinalResult
- `reg_no` (FK): Reference to student
- `subject1_total` to `subject5_total`: Weighted totals
- `subject1_grade` to `subject5_grade`: Letter grades
- `overall_percentage`: Overall performance
- `overall_grade`: Final grade
- `gpa`: Grade Point Average

## 🔧 Configuration

### Environment Variables
Create a `.env` file:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3
```

### Database Configuration
The system supports both SQLite (default) and PostgreSQL:

**PostgreSQL Setup**:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'student_records',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## 📋 Sample Data

The system includes sample data for 6 students across different branches:
- **CSE001**: Arjun Sharma (CSE, 3rd Year)
- **IT002**: Priya Patel (IT, 2nd Year)
- **ECE003**: Rahul Kumar (ECE, 4th Year)
- **AI001**: Sneha Gupta (AI-ML, 1st Year)
- **ME005**: Vikram Singh (ME, 3rd Year)
- **DS006**: Ananya Reddy (DS, 2nd Year)

Each student has complete exam records with calculated final results.

## 🧪 Testing the API

### Using cURL
```bash
# Get all students
curl -X GET http://127.0.0.1:8000/api/students/

# Create new student
curl -X POST http://127.0.0.1:8000/api/students/ \\
  -H "Content-Type: application/json" \\
  -d '{
    "reg_no": "CSE999",
    "name": "Test Student",
    "email": "test@student.edu",
    "mobile": "9999999999",
    "gender": "Male",
    "branch": "CSE",
    "year": 2
  }'

# Add exam marks
curl -X POST http://127.0.0.1:8000/api/exam-marks/ \\
  -H "Content-Type: application/json" \\
  -d '{
    "reg_no": "CSE999",
    "exam_type": "ISE1",
    "subject1_marks": 85,
    "subject2_marks": 90,
    "subject3_marks": 78,
    "subject4_marks": 88,
    "subject5_marks": 92
  }'
```

### Using Python requests
```python
import requests

# API base URL
BASE_URL = "http://127.0.0.1:8000/api"

# Get all students
response = requests.get(f"{BASE_URL}/students/")
students = response.json()

# Get final results with grade sheet
response = requests.get(f"{BASE_URL}/final-results/grade_sheet/")
grade_sheet = response.json()
```

## 🎯 Advanced Features

### Bulk Operations
```python
# Bulk create students
students_data = [
    {
        "reg_no": "CSE100",
        "name": "Student 1",
        "email": "student1@edu.com",
        "mobile": "1234567890",
        "gender": "Male",
        "branch": "CSE",
        "year": 1
    },
    # ... more students
]

response = requests.post(f"{BASE_URL}/students/bulk_create/", json=students_data)
```

### Advanced Filtering
```python
# Filter by multiple criteria
params = {
    'branch': 'CSE',
    'year': 3,
    'search': 'arjun',
    'ordering': '-overall_percentage'
}
response = requests.get(f"{BASE_URL}/final-results/", params=params)
```

### Statistical Reports
```python
# Get comprehensive statistics
stats = requests.get(f"{BASE_URL}/final-results/statistics/").json()
print(f"Average GPA: {stats['average_gpa']}")
print(f"Grade Distribution: {stats['grade_distribution']}")
```

## 🔒 Security Features

- **Input Validation** with Django forms and serializers
- **SQL Injection Protection** through Django ORM
- **CSRF Protection** for web forms
- **CORS Configuration** for API access
- **Permission Classes** for API endpoints
- **Data Sanitization** for all user inputs

## 📈 Performance Optimizations

- **Database Indexing** on frequently queried fields
- **Select Related** for foreign key optimizations
- **Pagination** for large dataset handling
- **Caching Support** for computed results
- **Bulk Operations** for efficient data processing

## 🛡 Error Handling

The API provides comprehensive error responses:
```json
{
  "error": "Validation failed",
  "details": {
    "reg_no": ["Registration number must be in uppercase"],
    "subject1_marks": ["Ensure this value is less than or equal to 100"]
  }
}
```

## 📚 Documentation

- **Swagger UI**: Interactive API documentation at `/swagger/`
- **ReDoc**: Alternative documentation at `/redoc/`
- **Django Admin**: Administrative interface at `/admin/`
- **API Schema**: JSON schema at `/swagger.json`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue on GitHub
- Check the API documentation
- Review the sample data and test cases

## 🔄 Version History

- **v1.0.0**: Initial release with core CRUD functionality
- **v1.1.0**: Added bulk operations and advanced filtering
- **v1.2.0**: Enhanced statistics and reporting features
- **v1.3.0**: Improved error handling and validation

---

**Built with Django REST Framework** ❤️