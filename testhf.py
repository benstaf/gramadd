import requests
import time

def test_connectivity():
    base_url = "https://staphbam-tesseract-ocr.hf.space/"
    ocr_url = "https://staphbam-tesseract-ocr.hf.space/ocr/"
    
    # Test 1: Basic connectivity
    print("Testing basic connectivity...")
    try:
        response = requests.get(base_url, timeout=30)
        print(f"✅ Base URL accessible: {response.status_code}")
    except Exception as e:
        print(f"❌ Base URL failed: {e}")
        return False
    
    # Test 2: OCR endpoint with minimal payload
    print("Testing OCR endpoint...")
    try:
        from PIL import Image
        import io
        
        # Create minimal test image
        img = Image.new('RGB', (2100, 1050), 'white')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        files = {"image": ("test.png", img_bytes, "image/png")}
        response = requests.post(ocr_url, files=files, timeout=60)
        
        print(f"✅ OCR endpoint response: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ OCR working: {result}")
            return True
        else:
            print(f"❌ OCR endpoint error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ OCR test failed: {e}")
        return False

# Run the test
test_connectivity()
