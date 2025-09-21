#!/usr/bin/env python3
"""
Backend API Testing for Uma Pankajam Portfolio Website
Tests all contact form and legacy API endpoints
"""

import requests
import json
import uuid
from datetime import datetime
import sys
import os

# Load environment variables
sys.path.append('/app/frontend')
from dotenv import load_dotenv

# Load frontend .env to get the backend URL
load_dotenv('/app/frontend/.env')
BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'https://uma-tech-showcase.preview.emergentagent.com')

print(f"Testing backend at: {BACKEND_URL}")

class PortfolioAPITester:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
        self.created_submission_id = None
        
    def log_test(self, test_name, success, details=""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"   Details: {details}")
        self.test_results.append({
            'test': test_name,
            'success': success,
            'details': details
        })
        
    def test_root_endpoint(self):
        """Test the root API endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/api/")
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "Portfolio API" in data["message"]:
                    self.log_test("Root endpoint (/api/)", True, f"Response: {data}")
                else:
                    self.log_test("Root endpoint (/api/)", False, f"Unexpected response format: {data}")
            else:
                self.log_test("Root endpoint (/api/)", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Root endpoint (/api/)", False, f"Exception: {str(e)}")
    
    def test_contact_form_valid_submission(self):
        """Test contact form with valid data"""
        valid_data = {
            "name": "Sarah Johnson",
            "email": "sarah.johnson@techcorp.com",
            "subject": "Collaboration Opportunity - Full Stack Development",
            "message": "Hi Uma, I came across your portfolio and I'm impressed with your work. We have an exciting full-stack development opportunity that I think would be perfect for your skills. Would you be interested in discussing this further?"
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/api/contact",
                json=valid_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "submission_id" in data:
                    self.created_submission_id = data["submission_id"]
                    self.log_test("Contact form - Valid submission", True, f"Submission ID: {data['submission_id']}")
                else:
                    self.log_test("Contact form - Valid submission", False, f"Invalid response format: {data}")
            else:
                self.log_test("Contact form - Valid submission", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Contact form - Valid submission", False, f"Exception: {str(e)}")
    
    def test_contact_form_validation_errors(self):
        """Test contact form validation with various invalid inputs"""
        
        # Test empty name
        invalid_data = {
            "name": "",
            "email": "test@example.com",
            "subject": "Test Subject",
            "message": "Test message"
        }
        self._test_validation_error("Empty name", invalid_data)
        
        # Test invalid email
        invalid_data = {
            "name": "John Doe",
            "email": "invalid-email",
            "subject": "Test Subject",
            "message": "Test message"
        }
        self._test_validation_error("Invalid email format", invalid_data)
        
        # Test empty subject
        invalid_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "subject": "",
            "message": "Test message"
        }
        self._test_validation_error("Empty subject", invalid_data)
        
        # Test empty message
        invalid_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "subject": "Test Subject",
            "message": ""
        }
        self._test_validation_error("Empty message", invalid_data)
        
        # Test name too long (over 100 characters)
        invalid_data = {
            "name": "A" * 101,
            "email": "john@example.com",
            "subject": "Test Subject",
            "message": "Test message"
        }
        self._test_validation_error("Name too long", invalid_data)
        
        # Test subject too long (over 200 characters)
        invalid_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "subject": "A" * 201,
            "message": "Test message"
        }
        self._test_validation_error("Subject too long", invalid_data)
        
        # Test message too long (over 1000 characters)
        invalid_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "subject": "Test Subject",
            "message": "A" * 1001
        }
        self._test_validation_error("Message too long", invalid_data)
    
    def _test_validation_error(self, test_name, data):
        """Helper method to test validation errors"""
        try:
            response = self.session.post(
                f"{self.base_url}/api/contact",
                json=data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 400:
                self.log_test(f"Contact form validation - {test_name}", True, f"Correctly rejected with 400")
            elif response.status_code == 422:
                self.log_test(f"Contact form validation - {test_name}", True, f"Correctly rejected with 422 (validation error)")
            else:
                self.log_test(f"Contact form validation - {test_name}", False, f"Expected 400/422, got {response.status_code}: {response.text}")
        except Exception as e:
            self.log_test(f"Contact form validation - {test_name}", False, f"Exception: {str(e)}")
    
    def test_get_all_contact_submissions(self):
        """Test retrieving all contact submissions"""
        try:
            response = self.session.get(f"{self.base_url}/api/contact/submissions")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "data" in data and isinstance(data["data"], list):
                    submissions_count = len(data["data"])
                    self.log_test("Get all contact submissions", True, f"Retrieved {submissions_count} submissions")
                    
                    # Check if submissions are sorted by newest first (if we have multiple)
                    if submissions_count > 1:
                        timestamps = [sub.get("timestamp") for sub in data["data"]]
                        if all(timestamps[i] >= timestamps[i+1] for i in range(len(timestamps)-1)):
                            self.log_test("Submissions sorted by newest first", True)
                        else:
                            self.log_test("Submissions sorted by newest first", False, "Submissions not properly sorted")
                else:
                    self.log_test("Get all contact submissions", False, f"Invalid response format: {data}")
            else:
                self.log_test("Get all contact submissions", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Get all contact submissions", False, f"Exception: {str(e)}")
    
    def test_get_individual_contact_submission(self):
        """Test retrieving a specific contact submission by ID"""
        if not self.created_submission_id:
            self.log_test("Get individual contact submission", False, "No submission ID available from previous test")
            return
            
        try:
            response = self.session.get(f"{self.base_url}/api/contact/submissions/{self.created_submission_id}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("success") and "data" in data:
                    submission = data["data"]
                    if submission.get("id") == self.created_submission_id:
                        self.log_test("Get individual contact submission", True, f"Retrieved submission with ID: {self.created_submission_id}")
                    else:
                        self.log_test("Get individual contact submission", False, f"ID mismatch: expected {self.created_submission_id}, got {submission.get('id')}")
                else:
                    self.log_test("Get individual contact submission", False, f"Invalid response format: {data}")
            else:
                self.log_test("Get individual contact submission", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Get individual contact submission", False, f"Exception: {str(e)}")
    
    def test_get_nonexistent_contact_submission(self):
        """Test retrieving a non-existent contact submission"""
        fake_id = str(uuid.uuid4())
        
        try:
            response = self.session.get(f"{self.base_url}/api/contact/submissions/{fake_id}")
            
            if response.status_code == 404:
                self.log_test("Get non-existent contact submission", True, "Correctly returned 404 for non-existent ID")
            else:
                self.log_test("Get non-existent contact submission", False, f"Expected 404, got {response.status_code}: {response.text}")
        except Exception as e:
            self.log_test("Get non-existent contact submission", False, f"Exception: {str(e)}")
    
    def test_legacy_status_endpoints(self):
        """Test legacy status endpoints for backwards compatibility"""
        
        # Test POST /api/status
        status_data = {
            "client_name": "Portfolio Test Client"
        }
        
        try:
            response = self.session.post(
                f"{self.base_url}/api/status",
                json=status_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                if "id" in data and "client_name" in data and "timestamp" in data:
                    self.log_test("Legacy POST /api/status", True, f"Created status check with ID: {data['id']}")
                else:
                    self.log_test("Legacy POST /api/status", False, f"Invalid response format: {data}")
            else:
                self.log_test("Legacy POST /api/status", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Legacy POST /api/status", False, f"Exception: {str(e)}")
        
        # Test GET /api/status
        try:
            response = self.session.get(f"{self.base_url}/api/status")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Legacy GET /api/status", True, f"Retrieved {len(data)} status checks")
                else:
                    self.log_test("Legacy GET /api/status", False, f"Expected list, got: {type(data)}")
            else:
                self.log_test("Legacy GET /api/status", False, f"Status: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Legacy GET /api/status", False, f"Exception: {str(e)}")
    
    def run_all_tests(self):
        """Run all backend API tests"""
        print("=" * 60)
        print("PORTFOLIO WEBSITE BACKEND API TESTING")
        print("=" * 60)
        
        # Test in logical order
        self.test_root_endpoint()
        self.test_contact_form_valid_submission()
        self.test_contact_form_validation_errors()
        self.test_get_all_contact_submissions()
        self.test_get_individual_contact_submission()
        self.test_get_nonexistent_contact_submission()
        self.test_legacy_status_endpoints()
        
        # Summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result['success'])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        if total - passed > 0:
            print("\nFAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"❌ {result['test']}: {result['details']}")
        
        return passed == total

if __name__ == "__main__":
    tester = PortfolioAPITester(BACKEND_URL)
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed!")
        sys.exit(0)
    else:
        print("\n💥 Some tests failed!")
        sys.exit(1)