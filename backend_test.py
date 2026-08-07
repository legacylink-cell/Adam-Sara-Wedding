#!/usr/bin/env python3
"""
Backend regression test for photo caption feature
Tests photo upload with/without caption, admin approval flow, and caption persistence
"""
import requests
import io
from PIL import Image

# Base URL from environment
BASE_URL = "https://nuptial-preview-3.preview.emergentagent.com/api"

# Admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "lovewins"

def create_test_image():
    """Create a small test PNG image in memory"""
    img = Image.new('RGB', (100, 100), color='blue')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    return img_bytes

def get_admin_token():
    """Get JWT token for admin"""
    response = requests.post(
        f"{BASE_URL}/admin/login",
        json={"username": ADMIN_USERNAME, "password": ADMIN_PASSWORD}
    )
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    return response.json()["token"]

def test_photo_caption_feature():
    """Test photo caption feature end-to-end"""
    print("\n" + "="*80)
    print("PHOTO CAPTION REGRESSION TEST")
    print("="*80)
    
    # Get admin token
    print("\n[1] Getting admin JWT token...")
    token = get_admin_token()
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ Admin token obtained")
    
    photo_ids = []
    
    try:
        # Test 1: Upload photo WITH caption
        print("\n[2] TEST: Upload photo WITH caption...")
        img_bytes = create_test_image()
        files = {'file': ('test_caption.png', img_bytes, 'image/png')}
        data = {
            'uploader_name': 'Caption Tester',
            'caption': 'Such a beautiful day by the lake!'
        }
        response = requests.post(f"{BASE_URL}/photos", files=files, data=data)
        print(f"   Response: {response.status_code} {response.text}")
        assert response.status_code == 200, f"Upload failed: {response.status_code} {response.text}"
        result = response.json()
        assert result["approved"] == False, "Photo should not be approved initially"
        photo_id_1 = result["id"]
        photo_ids.append(photo_id_1)
        print(f"✅ Photo uploaded with caption, ID: {photo_id_1}, approved=false")
        
        # Test 2: Verify caption in admin list
        print("\n[3] TEST: Verify caption appears in admin photo list...")
        response = requests.get(f"{BASE_URL}/admin/photos", headers=headers)
        print(f"   Response: {response.status_code}")
        assert response.status_code == 200, f"Admin list failed: {response.status_code} {response.text}"
        photos = response.json()
        uploaded_photo = next((p for p in photos if p["id"] == photo_id_1), None)
        assert uploaded_photo is not None, f"Uploaded photo {photo_id_1} not found in admin list"
        assert uploaded_photo["caption"] == "Such a beautiful day by the lake!", \
            f"Caption mismatch: expected 'Such a beautiful day by the lake!', got '{uploaded_photo['caption']}'"
        assert uploaded_photo["uploader_name"] == "Caption Tester", \
            f"Uploader name mismatch: expected 'Caption Tester', got '{uploaded_photo['uploader_name']}'"
        print(f"✅ Caption found in admin list: '{uploaded_photo['caption']}'")
        
        # Test 3: Approve the photo
        print("\n[4] TEST: Approve photo...")
        response = requests.put(f"{BASE_URL}/admin/photos/{photo_id_1}/approve", headers=headers)
        print(f"   Response: {response.status_code} {response.text}")
        assert response.status_code == 200, f"Approval failed: {response.status_code} {response.text}"
        print("✅ Photo approved")
        
        # Test 4: Verify caption in public list
        print("\n[5] TEST: Verify caption appears in public photo list...")
        response = requests.get(f"{BASE_URL}/photos")
        print(f"   Response: {response.status_code}")
        assert response.status_code == 200, f"Public list failed: {response.status_code} {response.text}"
        public_photos = response.json()
        approved_photo = next((p for p in public_photos if p["id"] == photo_id_1), None)
        assert approved_photo is not None, f"Approved photo {photo_id_1} not found in public list"
        assert approved_photo["caption"] == "Such a beautiful day by the lake!", \
            f"Caption mismatch in public list: expected 'Such a beautiful day by the lake!', got '{approved_photo['caption']}'"
        assert "url" in approved_photo, "Photo should have 'url' field"
        print(f"✅ Caption found in public list: '{approved_photo['caption']}'")
        print(f"   Photo URL: {approved_photo['url']}")
        
        # Test 5: Upload photo WITHOUT caption
        print("\n[6] TEST: Upload photo WITHOUT caption (omit caption field)...")
        img_bytes = create_test_image()
        files = {'file': ('test_no_caption.png', img_bytes, 'image/png')}
        data = {
            'uploader_name': 'No Caption Tester'
            # Intentionally omit 'caption' field
        }
        response = requests.post(f"{BASE_URL}/photos", files=files, data=data)
        print(f"   Response: {response.status_code} {response.text}")
        assert response.status_code == 200, f"Upload without caption failed: {response.status_code} {response.text}"
        result = response.json()
        photo_id_2 = result["id"]
        photo_ids.append(photo_id_2)
        print(f"✅ Photo uploaded without caption, ID: {photo_id_2}")
        
        # Test 6: Verify empty caption in admin list
        print("\n[7] TEST: Verify photo without caption shows empty string in admin list...")
        response = requests.get(f"{BASE_URL}/admin/photos", headers=headers)
        assert response.status_code == 200, f"Admin list failed: {response.status_code} {response.text}"
        photos = response.json()
        no_caption_photo = next((p for p in photos if p["id"] == photo_id_2), None)
        assert no_caption_photo is not None, f"Photo {photo_id_2} not found in admin list"
        assert no_caption_photo["caption"] == "", \
            f"Caption should be empty string, got '{no_caption_photo['caption']}'"
        print(f"✅ Photo without caption correctly shows empty string: '{no_caption_photo['caption']}'")
        
        # Test 7: Approve second photo and verify in public list
        print("\n[8] TEST: Approve second photo and verify empty caption in public list...")
        response = requests.put(f"{BASE_URL}/admin/photos/{photo_id_2}/approve", headers=headers)
        assert response.status_code == 200, f"Approval failed: {response.status_code} {response.text}"
        
        response = requests.get(f"{BASE_URL}/photos")
        assert response.status_code == 200, f"Public list failed: {response.status_code} {response.text}"
        public_photos = response.json()
        no_caption_public = next((p for p in public_photos if p["id"] == photo_id_2), None)
        assert no_caption_public is not None, f"Photo {photo_id_2} not found in public list"
        assert no_caption_public["caption"] == "", \
            f"Caption should be empty string in public list, got '{no_caption_public['caption']}'"
        print(f"✅ Photo without caption correctly shows empty string in public list")
        
        print("\n" + "="*80)
        print("✅ ALL PHOTO CAPTION TESTS PASSED")
        print("="*80)
        
    finally:
        # Cleanup: Delete test photos
        print("\n[CLEANUP] Deleting test photos...")
        for photo_id in photo_ids:
            try:
                response = requests.delete(f"{BASE_URL}/admin/photos/{photo_id}", headers=headers)
                if response.status_code == 200:
                    print(f"✅ Deleted photo {photo_id}")
                else:
                    print(f"⚠️  Failed to delete photo {photo_id}: {response.status_code}")
            except Exception as e:
                print(f"⚠️  Error deleting photo {photo_id}: {e}")

if __name__ == "__main__":
    try:
        test_photo_caption_feature()
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        exit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        exit(1)
