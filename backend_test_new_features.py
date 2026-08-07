#!/usr/bin/env python3
"""
Backend API Testing for NEW Wedding App Features
Tests: RSVP song fields, Guest list management, Photos with admin approval
"""

import requests
import os
from dotenv import load_dotenv
from pathlib import Path
from io import BytesIO
from PIL import Image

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
    print(f"\n{BLUE}{'='*70}{RESET}")
    print(f"{BLUE}TEST: {name}{RESET}")
    print(f"{BLUE}{'='*70}{RESET}")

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
        print(f"\n{BLUE}{'='*70}{RESET}")
        print(f"{BLUE}TEST SUMMARY{RESET}")
        print(f"{BLUE}{'='*70}{RESET}")
        print(f"Total Tests: {total}")
        print(f"{GREEN}Passed: {self.passed}{RESET}")
        print(f"{RED}Failed: {self.failed}{RESET}")
        if self.errors:
            print(f"\n{RED}FAILED TESTS:{RESET}")
            for i, error in enumerate(self.errors, 1):
                print(f"{RED}{i}. {error}{RESET}")
        return self.failed == 0


results = TestResults()


def get_admin_token():
    """Get JWT token for admin authentication"""
    print_test("Admin Login - Get JWT Token")
    
    payload = {
        "username": ADMIN_USERNAME,
        "password": ADMIN_PASSWORD
    }
    
    try:
        response = requests.post(f"{API_BASE}/admin/login", json=payload, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if "token" in data and data["token"]:
                print_success(f"JWT token obtained (length: {len(data['token'])})")
                return data["token"]
            else:
                print_error("Response missing 'token' field")
                return None
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            return None
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        return None


def test_rsvp_with_song_fields():
    """Test 1: POST /api/rsvp with song_request and song_artist fields"""
    print_test("RSVP Create - With Song Request Fields")
    
    payload = {
        "full_name": "Sarah Williams",
        "email": "sarah.williams@example.com",
        "attending": "yes",
        "guests": "1",
        "meal": "Vegan",
        "notes": "Looking forward to it!",
        "song_request": "Dancing Queen",
        "song_artist": "ABBA"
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
                
                # Verify song fields are echoed back
                if data.get("song_request") == "Dancing Queen":
                    print_success("song_request field echoed correctly: 'Dancing Queen'")
                else:
                    print_error(f"song_request mismatch: expected 'Dancing Queen', got '{data.get('song_request')}'")
                    results.add_fail("RSVP Song Fields - song_request not echoed correctly")
                    return None
                
                if data.get("song_artist") == "ABBA":
                    print_success("song_artist field echoed correctly: 'ABBA'")
                else:
                    print_error(f"song_artist mismatch: expected 'ABBA', got '{data.get('song_artist')}'")
                    results.add_fail("RSVP Song Fields - song_artist not echoed correctly")
                    return None
                
                results.add_pass()
                return data["id"]
            else:
                print_error("Response missing 'id' or 'created_at'")
                results.add_fail("RSVP Song Fields - Missing required fields")
                return None
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"RSVP Song Fields - Wrong status code: {response.status_code}")
            return None
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"RSVP Song Fields - Exception: {str(e)}")
        return None


def test_guest_list_create_with_plus_one(token):
    """Test 2: POST /api/admin/guests with plus_one"""
    print_test("Guest List - Create Guest with Plus One")
    
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "name": "Charlotte Bennett",
        "plus_one": True,
        "plus_one_name": "James Bennett"
    }
    
    try:
        response = requests.post(f"{API_BASE}/admin/guests", json=payload, headers=headers, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {data}")
            
            if "id" in data:
                print_success(f"Guest created successfully with id: {data['id']}")
                
                # Verify fields
                if data.get("name") == "Charlotte Bennett":
                    print_success("name field correct")
                else:
                    print_error(f"name mismatch: {data.get('name')}")
                
                if data.get("plus_one") == True:
                    print_success("plus_one field correct")
                else:
                    print_error(f"plus_one mismatch: {data.get('plus_one')}")
                
                if data.get("plus_one_name") == "James Bennett":
                    print_success("plus_one_name field correct")
                else:
                    print_error(f"plus_one_name mismatch: {data.get('plus_one_name')}")
                
                results.add_pass()
                return data["id"]
            else:
                print_error("Response missing 'id'")
                results.add_fail("Guest Create Plus One - Missing id")
                return None
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Guest Create Plus One - Wrong status code: {response.status_code}")
            return None
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Guest Create Plus One - Exception: {str(e)}")
        return None


def test_guest_list_create_without_plus_one(token):
    """Test 3: POST /api/admin/guests without plus_one"""
    print_test("Guest List - Create Guest without Plus One")
    
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "name": "Oliver Reed",
        "plus_one": False
    }
    
    try:
        response = requests.post(f"{API_BASE}/admin/guests", json=payload, headers=headers, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {data}")
            
            if "id" in data:
                print_success(f"Guest created successfully with id: {data['id']}")
                
                if data.get("name") == "Oliver Reed" and data.get("plus_one") == False:
                    print_success("Fields correct")
                    results.add_pass()
                    return data["id"]
                else:
                    print_error("Field mismatch")
                    results.add_fail("Guest Create No Plus One - Field mismatch")
                    return None
            else:
                print_error("Response missing 'id'")
                results.add_fail("Guest Create No Plus One - Missing id")
                return None
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Guest Create No Plus One - Wrong status code: {response.status_code}")
            return None
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Guest Create No Plus One - Exception: {str(e)}")
        return None


def test_guest_list_get_with_auth(token, expected_ids):
    """Test 4: GET /api/admin/guests with Bearer token"""
    print_test("Guest List - GET with Auth")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{API_BASE}/admin/guests", headers=headers, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Number of guests returned: {len(data)}")
            
            if isinstance(data, list):
                print_success("Response is a list")
                
                # Check if our created guests are in the list
                returned_ids = [item.get("id") for item in data]
                
                found_count = 0
                for expected_id in expected_ids:
                    if expected_id in returned_ids:
                        found_count += 1
                        print_success(f"Found guest with id: {expected_id}")
                    else:
                        print_error(f"Guest with id {expected_id} not found")
                
                if found_count == len(expected_ids):
                    print_success("All created guests found in list")
                    results.add_pass()
                else:
                    print_error(f"Only {found_count}/{len(expected_ids)} guests found")
                    results.add_fail("Guest List GET - Missing guests")
            else:
                print_error("Response is not a list")
                results.add_fail("Guest List GET - Response not a list")
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Guest List GET - Wrong status code: {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Guest List GET - Exception: {str(e)}")


def test_guest_list_post_no_auth():
    """Test 5: POST /api/admin/guests without token - should return 401/403"""
    print_test("Guest List - POST without Auth")
    
    payload = {"name": "Test Guest", "plus_one": False}
    
    try:
        response = requests.post(f"{API_BASE}/admin/guests", json=payload, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code in [401, 403]:
            print_success(f"Correctly rejected with {response.status_code}")
            results.add_pass()
        else:
            print_error(f"Expected 401/403, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Guest POST No Auth - Expected 401/403, got {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Guest POST No Auth - Exception: {str(e)}")


def test_guest_list_get_no_auth():
    """Test 6: GET /api/admin/guests without token - should return 401/403"""
    print_test("Guest List - GET without Auth")
    
    try:
        response = requests.get(f"{API_BASE}/admin/guests", timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code in [401, 403]:
            print_success(f"Correctly rejected with {response.status_code}")
            results.add_pass()
        else:
            print_error(f"Expected 401/403, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Guest GET No Auth - Expected 401/403, got {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Guest GET No Auth - Exception: {str(e)}")


def test_guest_lookup_partial_match():
    """Test 7: GET /api/guests/lookup?name=charl (partial, case-insensitive)"""
    print_test("Guest Lookup - Partial Match (charl)")
    
    try:
        response = requests.get(f"{API_BASE}/guests/lookup?name=charl", timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {data}")
            
            if "matches" in data:
                matches = data["matches"]
                print_info(f"Number of matches: {len(matches)}")
                
                # Look for Charlotte Bennett
                charlotte_found = False
                for match in matches:
                    if "Charlotte Bennett" in match.get("name", ""):
                        charlotte_found = True
                        print_success(f"Found Charlotte Bennett in matches")
                        
                        # Verify plus_one fields
                        if match.get("plus_one") == True:
                            print_success("plus_one is True")
                        else:
                            print_error(f"plus_one incorrect: {match.get('plus_one')}")
                        
                        if match.get("plus_one_name") == "James Bennett":
                            print_success("plus_one_name is 'James Bennett'")
                        else:
                            print_error(f"plus_one_name incorrect: {match.get('plus_one_name')}")
                        
                        break
                
                if charlotte_found:
                    results.add_pass()
                else:
                    print_error("Charlotte Bennett not found in matches")
                    results.add_fail("Guest Lookup Partial - Charlotte Bennett not found")
            else:
                print_error("Response missing 'matches' field")
                results.add_fail("Guest Lookup Partial - Missing matches field")
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Guest Lookup Partial - Wrong status code: {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Guest Lookup Partial - Exception: {str(e)}")


def test_guest_lookup_single_char():
    """Test 8: GET /api/guests/lookup?name=z (1 char) - should return empty matches"""
    print_test("Guest Lookup - Single Character (z)")
    
    try:
        response = requests.get(f"{API_BASE}/guests/lookup?name=z", timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {data}")
            
            if "matches" in data:
                matches = data["matches"]
                if len(matches) == 0:
                    print_success("Empty matches array returned for single character")
                    results.add_pass()
                else:
                    print_error(f"Expected empty matches, got {len(matches)} matches")
                    results.add_fail("Guest Lookup Single Char - Should return empty")
            else:
                print_error("Response missing 'matches' field")
                results.add_fail("Guest Lookup Single Char - Missing matches field")
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Guest Lookup Single Char - Wrong status code: {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Guest Lookup Single Char - Exception: {str(e)}")


def test_guest_delete_no_auth(guest_id):
    """Test 9: DELETE /api/admin/guests/{id} without token - should return 401/403"""
    print_test("Guest Delete - Without Auth")
    
    try:
        response = requests.delete(f"{API_BASE}/admin/guests/{guest_id}", timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code in [401, 403]:
            print_success(f"Correctly rejected with {response.status_code}")
            results.add_pass()
        else:
            print_error(f"Expected 401/403, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Guest DELETE No Auth - Expected 401/403, got {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Guest DELETE No Auth - Exception: {str(e)}")


def test_guest_delete_with_auth(token, guest_id):
    """Test 10: DELETE /api/admin/guests/{id} with token"""
    print_test("Guest Delete - With Auth (Oliver Reed)")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.delete(f"{API_BASE}/admin/guests/{guest_id}", headers=headers, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {data}")
            print_success("Guest deleted successfully")
            
            # Verify deletion by fetching guest list
            get_response = requests.get(f"{API_BASE}/admin/guests", headers=headers, timeout=10)
            if get_response.status_code == 200:
                guests = get_response.json()
                guest_ids = [g.get("id") for g in guests]
                
                if guest_id not in guest_ids:
                    print_success("Confirmed: Guest removed from list")
                    results.add_pass()
                else:
                    print_error("Guest still in list after deletion")
                    results.add_fail("Guest DELETE - Guest still exists")
            else:
                print_error("Failed to verify deletion")
                results.add_fail("Guest DELETE - Verification failed")
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Guest DELETE - Wrong status code: {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Guest DELETE - Exception: {str(e)}")


def create_test_image():
    """Create a small test PNG image"""
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes


def test_photo_upload():
    """Test 11: POST /api/photos with multipart form"""
    print_test("Photo Upload - Create Unapproved Photo")
    
    try:
        img_bytes = create_test_image()
        files = {'file': ('test_photo.png', img_bytes, 'image/png')}
        data = {'uploader_name': 'Test Guest'}
        
        response = requests.post(f"{API_BASE}/photos", files=files, data=data, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            resp_data = response.json()
            print_info(f"Response: {resp_data}")
            
            if "id" in resp_data:
                print_success(f"Photo uploaded with id: {resp_data['id']}")
                
                if resp_data.get("approved") == False:
                    print_success("Photo marked as unapproved (approved: false)")
                    results.add_pass()
                    return resp_data["id"]
                else:
                    print_error(f"Expected approved=false, got {resp_data.get('approved')}")
                    results.add_fail("Photo Upload - Should be unapproved")
                    return resp_data.get("id")
            else:
                print_error("Response missing 'id'")
                results.add_fail("Photo Upload - Missing id")
                return None
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Photo Upload - Wrong status code: {response.status_code}")
            return None
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Photo Upload - Exception: {str(e)}")
        return None


def test_photo_list_public_before_approval(photo_id):
    """Test 12: GET /api/photos (public) - should NOT include unapproved photo"""
    print_test("Photo List Public - Before Approval")
    
    try:
        response = requests.get(f"{API_BASE}/photos", timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Number of photos: {len(data)}")
            
            if isinstance(data, list):
                photo_ids = [p.get("id") for p in data]
                
                if photo_id not in photo_ids:
                    print_success("Unapproved photo NOT in public list (correct)")
                    results.add_pass()
                else:
                    print_error("Unapproved photo found in public list (should be hidden)")
                    results.add_fail("Photo List Public Before - Unapproved photo visible")
            else:
                print_error("Response is not a list")
                results.add_fail("Photo List Public Before - Response not a list")
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Photo List Public Before - Wrong status code: {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Photo List Public Before - Exception: {str(e)}")


def test_photo_list_admin_no_auth():
    """Test 13: GET /api/admin/photos without token - should return 401/403"""
    print_test("Photo List Admin - Without Auth")
    
    try:
        response = requests.get(f"{API_BASE}/admin/photos", timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code in [401, 403]:
            print_success(f"Correctly rejected with {response.status_code}")
            results.add_pass()
        else:
            print_error(f"Expected 401/403, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Photo List Admin No Auth - Expected 401/403, got {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Photo List Admin No Auth - Exception: {str(e)}")


def test_photo_list_admin_with_auth(token, photo_id):
    """Test 14: GET /api/admin/photos with token - should include unapproved photo"""
    print_test("Photo List Admin - With Auth")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{API_BASE}/admin/photos", headers=headers, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Number of photos: {len(data)}")
            
            if isinstance(data, list):
                photo_ids = [p.get("id") for p in data]
                
                if photo_id in photo_ids:
                    print_success(f"Found photo with id: {photo_id}")
                    
                    # Find the photo and check approved status
                    for photo in data:
                        if photo.get("id") == photo_id:
                            if photo.get("approved") == False:
                                print_success("Photo has approved=false")
                                results.add_pass()
                            else:
                                print_error(f"Expected approved=false, got {photo.get('approved')}")
                                results.add_fail("Photo List Admin - Wrong approved status")
                            break
                else:
                    print_error(f"Photo {photo_id} not found in admin list")
                    results.add_fail("Photo List Admin - Photo not found")
            else:
                print_error("Response is not a list")
                results.add_fail("Photo List Admin - Response not a list")
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Photo List Admin - Wrong status code: {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Photo List Admin - Exception: {str(e)}")


def test_photo_approve(token, photo_id):
    """Test 15: PUT /api/admin/photos/{id}/approve with token"""
    print_test("Photo Approve - With Auth")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.put(f"{API_BASE}/admin/photos/{photo_id}/approve", headers=headers, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {data}")
            print_success("Photo approved successfully")
            results.add_pass()
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Photo Approve - Wrong status code: {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Photo Approve - Exception: {str(e)}")


def test_photo_list_public_after_approval(photo_id):
    """Test 16: GET /api/photos (public) - should NOW include approved photo"""
    print_test("Photo List Public - After Approval")
    
    try:
        response = requests.get(f"{API_BASE}/photos", timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Number of photos: {len(data)}")
            
            if isinstance(data, list):
                photo_ids = [p.get("id") for p in data]
                
                if photo_id in photo_ids:
                    print_success("Approved photo NOW in public list (correct)")
                    
                    # Find the photo and check url
                    for photo in data:
                        if photo.get("id") == photo_id:
                            if "url" in photo:
                                print_success(f"Photo has url: {photo['url']}")
                                results.add_pass()
                                return photo["url"]
                            else:
                                print_error("Photo missing 'url' field")
                                results.add_fail("Photo List Public After - Missing url")
                                return None
                else:
                    print_error("Approved photo NOT in public list (should be visible)")
                    results.add_fail("Photo List Public After - Approved photo not visible")
                    return None
            else:
                print_error("Response is not a list")
                results.add_fail("Photo List Public After - Response not a list")
                return None
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Photo List Public After - Wrong status code: {response.status_code}")
            return None
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Photo List Public After - Exception: {str(e)}")
        return None


def test_photo_file_access(photo_url):
    """Test 17: GET /api/photos/file/{filename} - should return image"""
    print_test("Photo File Access - GET Image File")
    
    try:
        # Extract filename from url
        full_url = f"{BASE_URL}{photo_url}"
        print_info(f"Accessing: {full_url}")
        
        response = requests.get(full_url, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            content_type = response.headers.get('content-type', '')
            print_info(f"Content-Type: {content_type}")
            
            if 'image' in content_type.lower():
                print_success("Image returned with correct content-type")
                print_info(f"Image size: {len(response.content)} bytes")
                results.add_pass()
            else:
                print_error(f"Expected image content-type, got {content_type}")
                results.add_fail("Photo File Access - Wrong content-type")
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Photo File Access - Wrong status code: {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Photo File Access - Exception: {str(e)}")


def test_photo_delete(token, photo_id):
    """Test 18: DELETE /api/admin/photos/{id} with token"""
    print_test("Photo Delete - With Auth")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.delete(f"{API_BASE}/admin/photos/{photo_id}", headers=headers, timeout=10)
        print_info(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print_info(f"Response: {data}")
            print_success("Photo deleted successfully")
            
            # Verify deletion
            get_response = requests.get(f"{API_BASE}/admin/photos", headers=headers, timeout=10)
            if get_response.status_code == 200:
                photos = get_response.json()
                photo_ids = [p.get("id") for p in photos]
                
                if photo_id not in photo_ids:
                    print_success("Confirmed: Photo removed from list")
                    results.add_pass()
                else:
                    print_error("Photo still in list after deletion")
                    results.add_fail("Photo DELETE - Photo still exists")
            else:
                print_error("Failed to verify deletion")
                results.add_fail("Photo DELETE - Verification failed")
        else:
            print_error(f"Expected 200, got {response.status_code}")
            print_error(f"Response: {response.text}")
            results.add_fail(f"Photo DELETE - Wrong status code: {response.status_code}")
    except Exception as e:
        print_error(f"Exception: {str(e)}")
        results.add_fail(f"Photo DELETE - Exception: {str(e)}")


def main():
    print(f"\n{BLUE}{'='*70}{RESET}")
    print(f"{BLUE}WEDDING APP - NEW FEATURES BACKEND API TESTS{RESET}")
    print(f"{BLUE}{'='*70}{RESET}")
    print(f"Base URL: {BASE_URL}")
    print(f"API Base: {API_BASE}")
    print(f"{BLUE}{'='*70}{RESET}\n")
    
    # Get admin token
    token = get_admin_token()
    if not token:
        print_error("Failed to get admin token. Cannot proceed with auth-required tests.")
        results.add_fail("Admin Token - Failed to obtain")
        results.summary()
        return 1
    
    # Test 1: RSVP with song fields
    test_rsvp_with_song_fields()
    
    # Test 2-3: Create guests
    guest_ids = []
    charlotte_id = test_guest_list_create_with_plus_one(token)
    if charlotte_id:
        guest_ids.append(charlotte_id)
    
    oliver_id = test_guest_list_create_without_plus_one(token)
    if oliver_id:
        guest_ids.append(oliver_id)
    
    # Test 4: Get guest list with auth
    if guest_ids:
        test_guest_list_get_with_auth(token, guest_ids)
    
    # Test 5-6: Auth protection on guest endpoints
    test_guest_list_post_no_auth()
    test_guest_list_get_no_auth()
    
    # Test 7-8: Guest lookup
    test_guest_lookup_partial_match()
    test_guest_lookup_single_char()
    
    # Test 9-10: Delete guest
    if oliver_id:
        test_guest_delete_no_auth(oliver_id)
        test_guest_delete_with_auth(token, oliver_id)
    
    # Test 11: Upload photo
    photo_id = test_photo_upload()
    
    # Test 12: Public list before approval
    if photo_id:
        test_photo_list_public_before_approval(photo_id)
    
    # Test 13-14: Admin photo list
    test_photo_list_admin_no_auth()
    if photo_id:
        test_photo_list_admin_with_auth(token, photo_id)
    
    # Test 15: Approve photo
    if photo_id:
        test_photo_approve(token, photo_id)
    
    # Test 16-17: Public list after approval and file access
    if photo_id:
        photo_url = test_photo_list_public_after_approval(photo_id)
        if photo_url:
            test_photo_file_access(photo_url)
    
    # Test 18: Delete photo
    if photo_id:
        test_photo_delete(token, photo_id)
    
    # Print summary
    success = results.summary()
    
    if success:
        print(f"\n{GREEN}{'='*70}{RESET}")
        print(f"{GREEN}ALL NEW FEATURE TESTS PASSED! ✓{RESET}")
        print(f"{GREEN}{'='*70}{RESET}\n")
        return 0
    else:
        print(f"\n{RED}{'='*70}{RESET}")
        print(f"{RED}SOME TESTS FAILED! ✗{RESET}")
        print(f"{RED}{'='*70}{RESET}\n")
        return 1


if __name__ == "__main__":
    exit(main())
