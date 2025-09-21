#!/usr/bin/env python3
"""
Additional Backend API Tests for Edge Cases
"""

import requests
import json
import sys
import os
from dotenv import load_dotenv

# Load frontend .env to get the backend URL
load_dotenv('/app/frontend/.env')
BACKEND_URL = os.getenv('REACT_APP_BACKEND_URL', 'https://uma-tech-showcase.preview.emergentagent.com')

def test_contact_form_edge_cases():
    """Test additional edge cases for contact form"""
    print("Testing additional edge cases...")
    
    # Test with whitespace-only fields
    whitespace_data = {
        "name": "   ",
        "email": "test@example.com",
        "subject": "Test Subject",
        "message": "Test message"
    }
    
    response = requests.post(
        f"{BACKEND_URL}/api/contact",
        json=whitespace_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code in [400, 422]:
        print("✅ PASS Whitespace-only name validation")
    else:
        print(f"❌ FAIL Whitespace-only name validation: {response.status_code}")
    
    # Test with special characters in name
    special_char_data = {
        "name": "José María García-López",
        "email": "jose@example.com",
        "subject": "Consulta sobre desarrollo web",
        "message": "Hola, me interesa conocer más sobre sus servicios de desarrollo web."
    }
    
    response = requests.post(
        f"{BACKEND_URL}/api/contact",
        json=special_char_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        print("✅ PASS Special characters in contact form")
    else:
        print(f"❌ FAIL Special characters in contact form: {response.status_code}")
    
    # Test with maximum valid lengths
    max_length_data = {
        "name": "A" * 100,  # Maximum allowed
        "email": "test@example.com",
        "subject": "B" * 200,  # Maximum allowed
        "message": "C" * 1000  # Maximum allowed
    }
    
    response = requests.post(
        f"{BACKEND_URL}/api/contact",
        json=max_length_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        print("✅ PASS Maximum length validation")
    else:
        print(f"❌ FAIL Maximum length validation: {response.status_code}")

def test_malformed_requests():
    """Test malformed requests"""
    print("\nTesting malformed requests...")
    
    # Test with invalid JSON
    response = requests.post(
        f"{BACKEND_URL}/api/contact",
        data="invalid json",
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code in [400, 422]:
        print("✅ PASS Invalid JSON handling")
    else:
        print(f"❌ FAIL Invalid JSON handling: {response.status_code}")
    
    # Test with missing required fields
    incomplete_data = {
        "name": "John Doe"
        # Missing email, subject, message
    }
    
    response = requests.post(
        f"{BACKEND_URL}/api/contact",
        json=incomplete_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code in [400, 422]:
        print("✅ PASS Missing required fields handling")
    else:
        print(f"❌ FAIL Missing required fields handling: {response.status_code}")

def test_database_persistence():
    """Test that data is properly persisted"""
    print("\nTesting database persistence...")
    
    # Submit a test contact form
    test_data = {
        "name": "Database Test User",
        "email": "dbtest@example.com",
        "subject": "Testing Database Persistence",
        "message": "This is a test to verify that contact submissions are properly stored in the database."
    }
    
    response = requests.post(
        f"{BACKEND_URL}/api/contact",
        json=test_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        submission_id = response.json().get("submission_id")
        
        # Verify it appears in the list
        list_response = requests.get(f"{BACKEND_URL}/api/contact/submissions")
        if list_response.status_code == 200:
            submissions = list_response.json().get("data", [])
            found = any(sub.get("id") == submission_id for sub in submissions)
            
            if found:
                print("✅ PASS Database persistence verification")
            else:
                print("❌ FAIL Database persistence verification - submission not found in list")
        else:
            print(f"❌ FAIL Database persistence verification - list endpoint error: {list_response.status_code}")
    else:
        print(f"❌ FAIL Database persistence verification - submission failed: {response.status_code}")

if __name__ == "__main__":
    print("=" * 60)
    print("ADDITIONAL BACKEND API EDGE CASE TESTING")
    print("=" * 60)
    
    test_contact_form_edge_cases()
    test_malformed_requests()
    test_database_persistence()
    
    print("\n" + "=" * 60)
    print("ADDITIONAL TESTING COMPLETE")
    print("=" * 60)