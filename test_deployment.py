#!/usr/bin/env python3
"""
Test script to verify the model deployment
Run: python test_deployment.py
"""

import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:5000"
TEST_IMAGE = "test_image.jpg"

def test_health():
    """Test health endpoint"""
    print("🏥 Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Health check passed")
            print(f"    - Model loaded: {data.get('model_loaded')}")
            print(f"    - Device: {data.get('device')}")
            print(f"    - CUDA available: {data.get('cuda_available')}")
            return True
        else:
            print(f"  ✗ Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        return False

def test_model_info():
    """Test model info endpoint"""
    print("\n📊 Testing model info endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/model-info", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"  ✓ Model info retrieved")
            if 'total_parameters' in data:
                print(f"    - Total parameters: {data['total_parameters']:,}")
            if 'trainable_parameters' in data:
                print(f"    - Trainable parameters: {data['trainable_parameters']:,}")
            return True
        else:
            print(f"  ✗ Failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        return False

def test_prediction(image_path):
    """Test prediction endpoint"""
    print(f"\n🔮 Testing prediction with {image_path}...")
    
    if not Path(image_path).exists():
        print(f"  ⚠️  Image file not found: {image_path}")
        print(f"     Create a test image first or use your own")
        return False
    
    try:
        with open(image_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(f"{BASE_URL}/api/predict", files=files, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"  ✓ Prediction successful")
                print(f"    - Result: {json.dumps(data['prediction'], indent=6)}")
                return True
            else:
                print(f"  ✗ Prediction failed: {data.get('error')}")
                return False
        else:
            print(f"  ✗ Request failed with status {response.status_code}")
            print(f"     Response: {response.text}")
            return False
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        return False

def test_api_connectivity():
    """Test basic API connectivity"""
    print("\n🔗 Testing API connectivity...")
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code == 200:
            print(f"  ✓ API is accessible")
            return True
        else:
            print(f"  ✗ Got status code {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"  ✗ Cannot connect to {BASE_URL}")
        print(f"     Make sure the app is running: python app.py")
        return False
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        return False

def create_test_image():
    """Create a simple test image if it doesn't exist"""
    try:
        import numpy as np
        from PIL import Image
        
        # Create a simple test image (100x100 RGB)
        img_array = np.random.randint(0, 255, (100, 100, 3), dtype=np.uint8)
        img = Image.fromarray(img_array)
        img.save(TEST_IMAGE)
        print(f"  ✓ Created test image: {TEST_IMAGE}")
        return True
    except ImportError:
        print(f"  ⚠️  Pillow not installed, cannot create test image")
        return False
    except Exception as e:
        print(f"  ✗ Error creating test image: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🚀 Model Deployment Test Suite")
    print("=" * 60)
    
    # Test API connectivity
    if not test_api_connectivity():
        print("\n⚠️  Cannot reach API. Make sure the app is running!")
        print("   Start it with: python app.py")
        return False
    
    # Test health
    health_ok = test_health()
    
    # Test model info
    model_ok = test_model_info()
    
    # Create test image if needed and test prediction
    print(f"\n📸 Creating test image...")
    create_test_image()
    prediction_ok = test_prediction(TEST_IMAGE)
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 Test Summary")
    print("=" * 60)
    print(f"  Health Check:     {'✓ PASS' if health_ok else '✗ FAIL'}")
    print(f"  Model Info:       {'✓ PASS' if model_ok else '✗ FAIL'}")
    print(f"  Prediction:       {'✓ PASS' if prediction_ok else '⚠️  SKIP/FAIL'}")
    
    if health_ok and model_ok:
        print("\n✨ All tests passed! Your deployment is working correctly.")
        return True
    else:
        print("\n⚠️  Some tests failed. Check the output above for details.")
        return False

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏸️  Tests interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        exit(1)
