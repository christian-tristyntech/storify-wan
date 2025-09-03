#!/usr/bin/env python3
"""
Test script for WAN 2.2 Image to Video application
Run this to test the API endpoints locally
"""

import requests
import base64
import json
import time
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:8000"
TEST_IMAGE_PATH = "test_image.jpg"  # Create a test image or use your own

def create_test_image():
    """Create a simple test image if none exists"""
    try:
        from PIL import Image, ImageDraw
        
        # Create a 256x256 test image
        img = Image.new('RGB', (256, 256), color='red')
        draw = ImageDraw.Draw(img)
        draw.rectangle([50, 50, 200, 200], fill='blue')
        draw.text((100, 120), "TEST", fill='white')
        
        img.save(TEST_IMAGE_PATH)
        print(f"Created test image: {TEST_IMAGE_PATH}")
        return True
        
    except ImportError:
        print("PIL not available, please create a test image manually")
        return False

def test_health_endpoints():
    """Test health check endpoints"""
    print("\n=== Testing Health Endpoints ===")
    
    try:
        # Test root endpoint
        response = requests.get(f"{BASE_URL}/")
        print(f"Root endpoint: {response.status_code} - {response.json()}")
        
        # Test health endpoint
        response = requests.get(f"{BASE_URL}/health")
        print(f"Health endpoint: {response.status_code} - {response.json()}")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Make sure the app is running on localhost:8000")
        return False
    except Exception as e:
        print(f"❌ Error testing health endpoints: {e}")
        return False

def test_image_to_video_form():
    """Test image to video conversion using form data"""
    print("\n=== Testing Form-based Image Upload ===")
    
    if not Path(TEST_IMAGE_PATH).exists():
        print(f"❌ Test image not found: {TEST_IMAGE_PATH}")
        return False
    
    try:
        # Prepare form data
        with open(TEST_IMAGE_PATH, 'rb') as f:
            files = {'image': f}
            data = {
                'prompt': 'A beautiful test video with moving elements',
                'negative_prompt': 'low quality, bad quality, sketches',
                'num_frames': 16,
                'fps': 8,
                'guidance_scale': 7.5,
                'num_inference_steps': 20
            }
            
            print("Sending request...")
            response = requests.post(f"{BASE_URL}/predict", files=files, data=data)
            
            print(f"Response status: {response.status_code}")
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)}")
            
            if result.get('success'):
                print("✅ Form-based conversion successful!")
                return True
            else:
                print(f"❌ Form-based conversion failed: {result.get('error')}")
                return False
                
    except Exception as e:
        print(f"❌ Error testing form-based conversion: {e}")
        return False

def test_image_to_video_json():
    """Test image to video conversion using JSON payload"""
    print("\n=== Testing JSON-based Image Upload ===")
    
    if not Path(TEST_IMAGE_PATH).exists():
        print(f"❌ Test image not found: {TEST_IMAGE_PATH}")
        return False
    
    try:
        # Read and encode image
        with open(TEST_IMAGE_PATH, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode()
        
        # Prepare JSON payload
        payload = {
            "image": image_data,
            "prompt": "A beautiful test video with moving elements",
            "negative_prompt": "low quality, bad quality, sketches",
            "num_frames": 16,
            "fps": 8,
            "guidance_scale": 7.5,
            "num_inference_steps": 20
        }
        
        print("Sending JSON request...")
        response = requests.post(
            f"{BASE_URL}/predict_json",
            json=payload,
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"Response status: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2)}")
        
        if result.get('success'):
            print("✅ JSON-based conversion successful!")
            return True
        else:
            print(f"❌ JSON-based conversion failed: {result.get('error')}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing JSON-based conversion: {e}")
        return False

def test_parameter_validation():
    """Test parameter validation"""
    print("\n=== Testing Parameter Validation ===")
    
    if not Path(TEST_IMAGE_PATH).exists():
        print(f"❌ Test image not found: {TEST_IMAGE_PATH}")
        return False
    
    try:
        # Test invalid parameters
        with open(TEST_IMAGE_PATH, 'rb') as f:
            files = {'image': f}
            data = {
                'prompt': 'Test video',
                'num_frames': 100,  # Invalid: too high
                'fps': 50,          # Invalid: too high
                'guidance_scale': 25.0,  # Invalid: too high
                'num_inference_steps': 5  # Invalid: too low
            }
            
            response = requests.post(f"{BASE_URL}/predict", files=files, data=data)
            print(f"Invalid params response: {response.status_code}")
            
            if response.status_code == 400:
                print("✅ Parameter validation working correctly")
                return True
            else:
                print("❌ Parameter validation not working as expected")
                return False
                
    except Exception as e:
        print(f"❌ Error testing parameter validation: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 WAN 2.2 Image to Video Application Test Suite")
    print("=" * 50)
    
    # Create test image if needed
    if not Path(TEST_IMAGE_PATH).exists():
        create_test_image()
    
    # Run tests
    tests = [
        test_health_endpoints,
        test_parameter_validation,
        test_image_to_video_form,
        test_image_to_video_json
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
            results.append(False)
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary")
    print("=" * 50)
    
    passed = sum(results)
    total = len(results)
    
    for i, (test, result) in enumerate(zip(tests, results)):
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{i+1}. {test.__name__}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The application is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
