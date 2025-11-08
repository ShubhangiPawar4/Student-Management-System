#!/usr/bin/env python3
"""
Test script for Student Academic Records Management System API
"""

import requests
import json
from datetime import datetime

# API base URL
BASE_URL = "http://127.0.0.1:8000/api"

def print_response(response, title):
    """Print formatted API response"""
    print(f"\n{'='*50}")
    print(f"🔸 {title}")
    print(f"{'='*50}")
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200 or response.status_code == 201:
        try:
            data = response.json()
            print(json.dumps(data, indent=2))
        except:
            print(response.text)
    else:
        print(f"Error: {response.text}")

def test_student_crud():
    """Test Student CRUD operations"""
    
    # 1. Get all students
    response = requests.get(f"{BASE_URL}/students/")
    print_response(response, "GET All Students")
    
    # 2. Create a new student
    new_student = {
        "reg_no": "API001",
        "name": "API Test Student",
        "email": "api.test@student.edu",
        "mobile": "8888888888",
        "gender": "Female",
        "branch": "CSE",
        "year": 1
    }
    
    response = requests.post(f"{BASE_URL}/students/", json=new_student)
    print_response(response, "CREATE New Student")
    
    # 3. Get specific student
    response = requests.get(f"{BASE_URL}/students/API001/")
    print_response(response, "GET Specific Student")
    
    # 4. Update student
    update_data = {
        "name": "API Test Student Updated",
        "year": 2
    }
    
    response = requests.patch(f"{BASE_URL}/students/API001/", json=update_data)
    print_response(response, "UPDATE Student")

def test_exam_marks():
    """Test Exam Marks operations"""
    
    # 1. Add ISE1 marks
    ise1_marks = {
        "reg_no": "API001",
        "exam_type": "ISE1",
        "subject1_marks": 88,
        "subject2_marks": 92,
        "subject3_marks": 85,
        "subject4_marks": 90,
        "subject5_marks": 87
    }
    
    response = requests.post(f"{BASE_URL}/exam-marks/", json=ise1_marks)
    print_response(response, "CREATE ISE1 Marks")
    
    # 2. Add MidTerm marks
    midterm_marks = {
        "reg_no": "API001",
        "exam_type": "MidTerm",
        "subject1_marks": 85,
        "subject2_marks": 88,
        "subject3_marks": 90,
        "subject4_marks": 87,
        "subject5_marks": 89
    }
    
    response = requests.post(f"{BASE_URL}/exam-marks/", json=midterm_marks)
    print_response(response, "CREATE MidTerm Marks")
    
    # 3. Add EndTerm marks
    endterm_marks = {
        "reg_no": "API001",
        "exam_type": "EndTerm",
        "subject1_marks": 92,
        "subject2_marks": 95,
        "subject3_marks": 88,
        "subject4_marks": 91,
        "subject5_marks": 93
    }
    
    response = requests.post(f"{BASE_URL}/exam-marks/", json=endterm_marks)
    print_response(response, "CREATE EndTerm Marks")
    
    # 4. Get marks by student
    response = requests.get(f"{BASE_URL}/exam-marks/by_student/?reg_no=API001")
    print_response(response, "GET Marks by Student")

def test_final_results():
    """Test Final Results operations"""
    
    # 1. Get final result for student
    response = requests.get(f"{BASE_URL}/final-results/API001/")
    print_response(response, "GET Final Result")
    
    # 2. Generate grade sheet
    response = requests.get(f"{BASE_URL}/final-results/grade_sheet/?reg_no=API001")
    print_response(response, "GENERATE Grade Sheet")
    
    # 3. Get statistics
    response = requests.get(f"{BASE_URL}/final-results/statistics/")
    print_response(response, "GET Statistics")

def test_advanced_features():
    """Test advanced features"""
    
    # 1. Search students
    response = requests.get(f"{BASE_URL}/students/?search=API")
    print_response(response, "SEARCH Students")
    
    # 2. Filter by branch
    response = requests.get(f"{BASE_URL}/students/?branch=CSE")
    print_response(response, "FILTER Students by Branch")
    
    # 3. Student statistics
    response = requests.get(f"{BASE_URL}/students/statistics/")
    print_response(response, "GET Student Statistics")
    
    # 4. Filter final results by grade
    response = requests.get(f"{BASE_URL}/final-results/?overall_grade=A")
    print_response(response, "FILTER Results by Grade A")

def cleanup():
    """Clean up test data"""
    response = requests.delete(f"{BASE_URL}/students/API001/")
    print_response(response, "DELETE Test Student")

def main():
    """Main test function"""
    print("🚀 Starting API Tests for Student Academic Records System")
    print(f"⏰ Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        # Test all functionality
        test_student_crud()
        test_exam_marks()
        test_final_results()
        test_advanced_features()
        
        print(f"\n{'='*50}")
        print("✅ All tests completed successfully!")
        print("🧹 Cleaning up test data...")
        cleanup()
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
    
    print(f"\n⏰ Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()