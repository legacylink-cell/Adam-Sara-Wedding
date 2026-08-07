#!/usr/bin/env python3
"""
Backend API Testing for Digital Wedding Invitation App
Tests all endpoints with various scenarios including auth, validation, and persistence
"""

import requests
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
frontend_env = Path("/app/frontend/.env")
load_dotenv(frontend_env)

BASE_URL = os.getenv("REACT_APP_BACKEND_URL", "")
if not BASE_URL:
    raise ValueError("REACT_APP_BACKEND_URL not found in frontend/.env")

API_BASE = f"{BASE_URL}/api"

# Test credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "lovewins"

# Color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_test(name):
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}TEST: {name}{RESET}")
    print(f"{BLUE}{'='*60}{RESET}")

def print_success(msg):
    print(f"{GREEN}✓ {msg}{RESET}")

def print_error(msg):
    print(f"{RED}✗ {msg}{RESET}")

def print_info(msg):
    print(f"{YELLOW}ℹ {msg}{RESET}")


class TestResults:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
    
    def add_pass(self):
        self.passed += 1
    
    def add_fail(self, error):
        self.failed += 1
        self.errors.append(error)
    
    def summary(self):
        total = self.passed + self.failed
        print(f"\n{BLUE}{'='*60}{RESET}")
        print(f"{BLUE}TEST SUMMARY{RESET}")
        print(f"{BLUE}{'='*60}{RESET}")
        print(f"Total Tests: {total}")
        print(f"{GREEN}Passed: {self.passed}{RESET}")
        print(f"{RED}Failed: {self.failed}{RESET}")
        if self.errors:
            print(f"\n{RED}FAILED TESTS:{RESET}")
            for i, error in enumerate(self.errors, 1):
                print(f"{RED}{i}. {error}{RESET}")
        return self.failed == 0


results = TestResults()


def test_rsvp_create_attending_yes():
    """Test 1: POST /api/rsvp with attending='yes' and valid data"""
    print_test("RSVP Create - Attending YES")
    
    payload = {
        "full_name": "Emily Johnson",
        "email": "emily.johnson@example.com",
        "attending": "yes",
        "guests": "1",
        "meal": "Vegetarian",
        "notes": "Excited to celebrate with you!"
    }
    
    try:
        response = requests.post(f"{API_BASE}/rsvp", json=payload, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {data}")
            
            # Verify response has required fields
            if "id" in data and "created_at" in data:
                print_success("RSVP created successfully with id and created_at")
                
                # Verify all fields are present
                for key in payload.keys():
                    if key in data:
                        print_success(f"Field '{key}' present in response")
                    else:
                        print_error(f"Field '{key}' missing in response")
                        results.add_fail("RSVP Create (YES) - Missing field in response")
                        return None
                
                results.add_pass()
                return data["id"]
            else:
                print_error("Response missing 'id' or 'created_at'")
                results.add_fail("RSVP Create (YES) - Missing required fields")
                return None
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"RSVP Create (YES) - Wrong status code: {response.status_code}")
            return None
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"RSVP Create (YES) - Exception: {str(e)}")
        return None


def test_rsvp_create_attending_no():
    """Test 2: POST /api/rsvp with attending='no'"""
    print_test("RSVP Create - Attending NO")
    
    payload = {
        "full_name": "Michael Chen",
        "email": "michael.chen@example.com",
        "attending": "no",
        "guests": "0",
        "meal": "",
        "notes": "Sorry, can't make it. Best wishes!"
    }
    
    try:
        response = requests.post(f"{API_BASE}/rsvp", json=payload, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {data}")
            
            if "id" in data and "created_at" in data and data.get("attending") == "no":
                print_success("RSVP with attending='no' created successfully")
                results.add_pass()
                return data["id"]
            else:
                print_error("Response validation failed")
                results.add_fail("RSVP Create (NO) - Response validation failed")
                return None
        else:
            print_error(f"Expected 200, got {response.status_code}")
            results.add_fail(f"RSVP Create (NO) - Wrong status code: {response.status_code}")
            return None
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"RSVP Create (NO) - Exception: {str(e)}")
        return None


def test_rsvp_invalid_email():
    """Test 3: POST /api/rsvp with invalid email - should return 422"""
    print_test("RSVP Create - Invalid Email")
    
    payload = {
        "full_name": "Invalid User",
        "email": "not-an-email",
        "attending": "yes",
        "guests": "1"
    }
    
    try:
        response = requests.post(f"{API_BASE}/rsvp", json=payload, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 422:
            print_success("Invalid email correctly rejected with 422")
            results.add_pass()
        else:
            print_error(f"Expected 422, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"RSVP Invalid Email - Expected 422, got {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"RSVP Invalid Email - Exception: {str(e)}")


def test_admin_login_success():
    """Test 4: POST /api/admin/login with correct credentials"""
    print_test("Admin Login - Correct Credentials")
    
    payload = {
        "username": ADMIN_USERNAME,
        "password": ADMIN_PASSWORD
    }
    
    try:
        response = requests.post(f"{API_BASE}/admin/login", json=payload, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response keys: {data.keys()}")
            
            if "token" in data and data["token"]:
                print_success(f"Login successful, JWT token received (length: {len(data['token'])})")
                results.add_pass()
                return data["token"]
            else:
                print_error("Response missing 'token' field")
                results.add_fail("Admin Login Success - Missing token in response")
                return None
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Admin Login Success - Wrong status code: {response.status_code}")
            return None
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Admin Login Success - Exception: {str(e)}")
        return None


def test_admin_login_wrong_password():
    """Test 5: POST /api/admin/login with wrong password - should return 401"""
    print_test("Admin Login - Wrong Password")
    
    payload = {
        "username": ADMIN_USERNAME,
        "password": "wrongpassword"
    }
    
    try:
        response = requests.post(f"{API_BASE}/admin/login", json=payload, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 401:
            print_success("Wrong password correctly rejected with 401")
            results.add_pass()
        else:
            print_error(f"Expected 401, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Admin Login Wrong Password - Expected 401, got {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Admin Login Wrong Password - Exception: {str(e)}")


def test_get_rsvp_no_auth():
    """Test 6: GET /api/rsvp without Authorization header - should return 401/403"""
    print_test("GET RSVPs - No Authorization")
    
    try:
        response = requests.get(f"{API_BASE}/rsvp", timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code in [401, 403]:
            print_success(f"Correctly rejected with {response.status_code}")
            results.add_pass()
        else:
            print_error(f"Expected 401 or 403, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"GET RSVPs No Auth - Expected 401/403, got {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"GET RSVPs No Auth - Exception: {str(e)}")


def test_get_rsvp_with_auth(token, expected_ids):
    """Test 7: GET /api/rsvp with valid Bearer token"""
    print_test("GET RSVPs - With Valid Token")
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        response = requests.get(f"{API_BASE}/rsvp", headers=headers, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Number of RSVPs returned: {len(data)}")
            
            if isinstance(data, list):
                print_success("Response is a list")
                
                # Check if our created RSVPs are in the list
                returned_ids = [item.get("id") for item in data]
                print_info(f"Returned IDs: {returned_ids[:5]}...")  # Show first 5
                
                found_count = 0
                for expected_id in expected_ids:
                    if expected_id in returned_ids:
                        found_count += 1
                        print_success(f"Found RSVP with id: {expected_id}")
                    else:
                        print_error(f"RSVP with id {expected_id} not found in list")
                
                # Check if sorted by newest first (created_at descending)
                if len(data) >= 2:
                    first_date = data[0].get("created_at", "")
                    second_date = data[1].get("created_at", "")
                    if first_date >= second_date:
                        print_success("RSVPs sorted by newest first")
                    else:
                        print_error("RSVPs not sorted correctly")
                
                if found_count == len(expected_ids):
                    print_success("All created RSVPs found in list")
                    results.add_pass()
                else:
                    print_error(f"Only {found_count}/{len(expected_ids)} RSVPs found")
                    results.add_fail(f"GET RSVPs With Auth - Missing RSVPs in list")
            else:
                print_error("Response is not a list")
                results.add_fail("GET RSVPs With Auth - Response not a list")
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"GET RSVPs With Auth - Wrong status code: {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"GET RSVPs With Auth - Exception: {str(e)}")


def test_guestbook_create():
    """Test 8: POST /api/guestbook - public endpoint"""
    print_test("Guestbook Create")
    
    payload = {
        "name": "Jane Smith",
        "message": "Congratulations on your special day! Wishing you both a lifetime of happiness!"
    }
    
    try:
        response = requests.post(f"{API_BASE}/guestbook", json=payload, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {data}")
            
            if "id" in data and "created_at" in data:
                print_success("Guestbook entry created successfully")
                
                # Verify fields
                if data.get("name") == payload["name"] and data.get("message") == payload["message"]:
                    print_success("All fields match")
                    results.add_pass()
                    return data["id"]
                else:
                    print_error("Fields don't match")
                    results.add_fail("Guestbook Create - Fields mismatch")
                    return None
            else:
                print_error("Response missing 'id' or 'created_at'")
                results.add_fail("Guestbook Create - Missing required fields")
                return None
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Guestbook Create - Wrong status code: {response.status_code}")
            return None
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Guestbook Create - Exception: {str(e)}")
        return None


def test_guestbook_list(expected_id):
    """Test 9: GET /api/guestbook - public endpoint"""
    print_test("Guestbook List")
    
    try:
        response = requests.get(f"{API_BASE}/guestbook", timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Number of guestbook entries: {len(data)}")
            
            if isinstance(data, list):
                print_success("Response is a list")
                
                # Check if our created entry is in the list
                returned_ids = [item.get("id") for item in data]
                
                if expected_id in returned_ids:
                    print_success(f"Found guestbook entry with id: {expected_id}")
                    
                    # Check if sorted by newest first
                    if len(data) >= 2:
                        first_date = data[0].get("created_at", "")
                        second_date = data[1].get("created_at", "")
                        if first_date >= second_date:
                            print_success("Guestbook entries sorted by newest first")
                        else:
                            print_error("Guestbook entries not sorted correctly")
                    
                    results.add_pass()
                else:
                    print_error(f"Guestbook entry with id {expected_id} not found")
                    results.add_fail("Guestbook List - Created entry not found")
            else:
                print_error("Response is not a list")
                results.add_fail("Guestbook List - Response not a list")
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Guestbook List - Wrong status code: {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Guestbook List - Exception: {str(e)}")


def test_mongodb_persistence(token, rsvp_ids, guestbook_id):
    """Test 10: Verify data persists across create/list operations"""
    print_test("MongoDB Persistence Verification")
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    try:
        # Re-fetch RSVPs
        rsvp_response = requests.get(f"{API_BASE}/rsvp", headers=headers, timeout=10)
        
        # Re-fetch guestbook
        guestbook_response = requests.get(f"{API_BASE}/guestbook", timeout=10)
        
        if rsvp_response.status_code == 200 and guestbook_response.status_code == 200:
            rsvp_data = rsvp_response.json()
            guestbook_data = guestbook_response.json()
            
            # Check RSVPs still exist
            rsvp_ids_found = [item.get("id") for item in rsvp_data]
            rsvps_persist = all(rid in rsvp_ids_found for rid in rsvp_ids)
            
            # Check guestbook entry still exists
            guestbook_ids_found = [item.get("id") for item in guestbook_data]
            guestbook_persists = guestbook_id in guestbook_ids_found
            
            if rsvps_persist and guestbook_persists:
                print_success("All data persists in MongoDB")
                print_success(f"RSVPs: {len(rsvp_ids)} entries verified")
                print_success(f"Guestbook: 1 entry verified")
                results.add_pass()
            else:
                if not rsvps_persist:
                    print_error("Some RSVPs not persisting")
                if not guestbook_persists:
                    print_error("Guestbook entry not persisting")
                results.add_fail("MongoDB Persistence - Data not persisting")
        else:
            print_error("Failed to fetch data for persistence check")
            results.add_fail("MongoDB Persistence - Failed to fetch data")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"MongoDB Persistence - Exception: {str(e)}")


def main():
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}DIGITAL WEDDING INVITATION - BACKEND API TESTS{RESET}")
    print(f"{BLUE}{'='*60}{RESET}")
    print(f"Base URL: {BASE_URL}")
    print(f"API Base: {API_BASE}")
    print(f"{BLUE}{'='*60}{RESET}\n")
    
    # Store created IDs for verification
    rsvp_ids = []
    guestbook_id = None
    token = None
    
    # Test 1: Create RSVP with attending=yes
    rsvp_id_1 = test_rsvp_create_attending_yes()
    if rsvp_id_1:
        rsvp_ids.append(rsvp_id_1)
    
    # Test 2: Create RSVP with attending=no
    rsvp_id_2 = test_rsvp_create_attending_no()
    if rsvp_id_2:
        rsvp_ids.append(rsvp_id_2)
    
    # Test 3: Invalid email
    test_rsvp_invalid_email()
    
    # Test 4: Admin login success
    token = test_admin_login_success()
    
    # Test 5: Admin login wrong password
    test_admin_login_wrong_password()
    
    # Test 6: GET RSVPs without auth
    test_get_rsvp_no_auth()
    
    # Test 7: GET RSVPs with auth
    if token and rsvp_ids:
        test_get_rsvp_with_auth(token, rsvp_ids)
    else:
        print_error("Skipping GET RSVPs with auth - missing token or RSVP IDs")
        results.add_fail("GET RSVPs With Auth - Skipped due to missing prerequisites")
    
    # Test 8: Create guestbook entry
    guestbook_id = test_guestbook_create()
    
    # Test 9: List guestbook entries
    if guestbook_id:
        test_guestbook_list(guestbook_id)
    else:
        print_error("Skipping guestbook list - missing guestbook ID")
        results.add_fail("Guestbook List - Skipped due to missing guestbook ID")
    
    # Test 10: Verify persistence
    if token and rsvp_ids and guestbook_id:
        test_mongodb_persistence(token, rsvp_ids, guestbook_id)
    else:
        print_error("Skipping persistence check - missing prerequisites")
        results.add_fail("MongoDB Persistence - Skipped due to missing prerequisites")
    
    # Print summary
    success = results.summary()
    
    if success:
        print(f"\n{GREEN}{'='*60}{RESET}")
        print(f"{GREEN}ALL TESTS PASSED! ✓{RESET}")
        print(f"{GREEN}{'='*60}{RESET}\n")
        return 0
    else:
        print(f"\n{RED}{'='*60}{RESET}")
        print(f"{RED}SOME TESTS FAILED! ✗{RESET}")
        print(f"{RED}{'='*60}{RESET}\n")
        return 1


if __name__ == "__main__":
    exit(main())
