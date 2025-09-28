import logging
from PIL import Image, ImageDraw, ImageFont
import time
import io
from ocr_debug import query_ocr_debug

# Set up the same logging as your debug function
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s | %(levelname)8s | %(message)s',
    datefmt='%H:%M:%S'
)

logger = logging.getLogger(__name__)

def create_realistic_mobile_screenshots():
    """Create test images that simulate real mobile screenshots."""
    
    test_cases = {}
    
    print("Creating realistic mobile screenshot test cases...")
    
    # 1. Standard mobile screenshot (your actual dimensions)
    print("- Creating standard mobile screenshot (1080x2176)...")
    mobile_screen = Image.new('RGB', (1080, 2176), (245, 245, 245))  # Light gray background
    draw = ImageDraw.Draw(mobile_screen)
    
    # Simulate Instagram interface elements
    # Header
    draw.rectangle([0, 0, 1080, 120], fill=(255, 255, 255))
    draw.text((50, 50), "Instagram", fill=(0, 0, 0))
    
    # Comment section (where error might appear)
    draw.rectangle([0, 1800, 1080, 2000], fill=(255, 255, 255))
    draw.text((50, 1830), "Add a comment...", fill=(150, 150, 150))
    
    # Simulate the red error message
    draw.rectangle([0, 2000, 1080, 2100], fill=(255, 240, 240))  # Light red background
    draw.text((50, 2030), "We couldn't post your comment right now", fill=(200, 50, 50))
    draw.text((50, 2060), "Please try again.", fill=(200, 50, 50))
    
    test_cases['mobile_with_error'] = mobile_screen
    
    # 2. Clean mobile screenshot (no error)
    print("- Creating clean mobile screenshot (1080x2176)...")
    clean_screen = Image.new('RGB', (1080, 2176), (245, 245, 245))
    draw = ImageDraw.Draw(clean_screen)
    
    # Header
    draw.rectangle([0, 0, 1080, 120], fill=(255, 255, 255))
    draw.text((50, 50), "Instagram", fill=(0, 0, 0))
    
    # Normal content
    draw.rectangle([0, 200, 1080, 1800], fill=(255, 255, 255))
    draw.text((50, 300), "Normal post content here", fill=(0, 0, 0))
    draw.text((50, 400), "Some user comments", fill=(0, 0, 0))
    draw.text((50, 500), "More comments and interactions", fill=(0, 0, 0))
    
    # Comment box
    draw.rectangle([0, 1900, 1080, 2000], fill=(255, 255, 255))
    draw.text((50, 1930), "Add a comment...", fill=(150, 150, 150))
    
    test_cases['mobile_clean'] = clean_screen
    
    # 3. High-DPI mobile screenshot (some phones have higher resolution)
    print("- Creating high-DPI mobile screenshot (1440x2960)...")
    hires_mobile = Image.new('RGB', (1440, 2960), (245, 245, 245))
    draw = ImageDraw.Draw(hires_mobile)
    
    # Scale up the interface elements
    draw.rectangle([0, 0, 1440, 160], fill=(255, 255, 255))
    draw.text((70, 70), "Instagram", fill=(0, 0, 0))
    
    # Error message area
    draw.rectangle([0, 2600, 1440, 2800], fill=(255, 240, 240))
    draw.text((70, 2650), "We couldn't post your comment right now", fill=(200, 50, 50))
    draw.text((70, 2700), "Please try again.", fill=(200, 50, 50))
    
    test_cases['mobile_hires'] = hires_mobile
    
    # 4. Screenshot with lots of text (complex OCR case)
    print("- Creating text-heavy mobile screenshot (1080x2176)...")
    text_heavy = Image.new('RGB', (1080, 2176), (245, 245, 245))
    draw = ImageDraw.Draw(text_heavy)
    
    # Fill with lots of text content (simulating busy Instagram feed)
    y_pos = 50
    for i in range(40):
        text_content = f"User{i}: This is a long comment with lots of text that Instagram users typically post on photos and stories"
        draw.text((50, y_pos), text_content[:80], fill=(0, 0, 0))  # Wrap text
        y_pos += 50
        if y_pos > 2100:
            break
    
    # Add the error message among all this text
    draw.rectangle([0, 1900, 1080, 2000], fill=(255, 240, 240))
    draw.text((50, 1930), "We couldn't post your comment right now", fill=(200, 50, 50))
    
    test_cases['mobile_text_heavy'] = text_heavy
    
    return test_cases

def analyze_screenshot_file_sizes(test_images):
    """Analyze the file sizes of different screenshot formats."""
    
    print(f"\n{'='*60}")
    print("SCREENSHOT FILE SIZE ANALYSIS")
    print(f"{'='*60}")
    
    formats = ['PNG', 'JPEG']
    jpeg_qualities = [95, 85, 70, 50]
    
    for name, image in test_images.items():
        print(f"\n📱 {name.upper()}:")
        print(f"   Dimensions: {image.size[0]}x{image.size[1]} ({image.size[0] * image.size[1]:,} pixels)")
        
        # PNG size
        png_bytes = io.BytesIO()
        image.save(png_bytes, format="PNG", optimize=True)
        png_size = len(png_bytes.getvalue())
        print(f"   PNG size: {png_size:,} bytes ({png_size/1024/1024:.2f} MB)")
        
        # JPEG sizes at different qualities
        for quality in jpeg_qualities:
            jpeg_bytes = io.BytesIO()
            rgb_image = image.convert('RGB')
            rgb_image.save(jpeg_bytes, format="JPEG", quality=quality, optimize=True)
            jpeg_size = len(jpeg_bytes.getvalue())
            compression_ratio = png_size / jpeg_size
            print(f"   JPEG Q{quality}: {jpeg_size:,} bytes ({jpeg_size/1024/1024:.2f} MB) - {compression_ratio:.1f}x smaller")

def test_mobile_screenshots_ocr():
    """Test OCR performance with realistic mobile screenshots."""
    
    # Import your debug function
    
    test_images = create_realistic_mobile_screenshots()
    
    # First, analyze file sizes
    analyze_screenshot_file_sizes(test_images)
    
    print(f"\n{'='*60}")
    print("OCR PERFORMANCE TESTING")
    print(f"{'='*60}")
    
    results = []
    
    for test_name, image in test_images.items():
        print(f"\n🧪 TESTING: {test_name.upper()}")
        print("-" * 40)
        
        # Pre-calculate size info
        png_bytes = io.BytesIO()
        image.save(png_bytes, format="PNG", optimize=True)
        png_size_mb = len(png_bytes.getvalue()) / 1024 / 1024
        total_pixels = image.size[0] * image.size[1]
        
        print(f"Dimensions: {image.size[0]}x{image.size[1]}")
        print(f"PNG size: {png_size_mb:.2f} MB")
        print(f"Total pixels: {total_pixels:,}")
        
        # Based on your successful test: 480K pixels = 1.2s
        predicted_time = total_pixels / 400000
        print(f"Predicted time: {predicted_time:.1f} seconds")
        
        if predicted_time > 45:
            print("⚠️  HIGH TIMEOUT RISK!")
        elif predicted_time > 20:
            print("⚠️  Moderate risk")
        else:
            print("✅ Should be fast")
        
        print("\nRunning OCR test...")
        
        # Run the actual OCR test
        start_time = time.time()
        try:
            result = query_ocr_debug(image, "eng")
            success = True
            elapsed = time.time() - start_time
            
            # Check if our test error message was detected
            error_detected = "couldn't post your comment" in result.lower() if result else False
            
            print(f"\n✅ OCR completed in {elapsed:.2f} seconds")
            print(f"Text length: {len(result)} characters")
            print(f"Error message detected: {'✅ YES' if error_detected else '❌ NO'}")
            
            if len(result) < 200:
                print(f"Full text: '{result}'")
            else:
                print(f"Text preview: '{result[:200]}...'")
            
            results.append({
                'name': test_name,
                'success': True,
                'elapsed': elapsed,
                'size_mb': png_size_mb,
                'pixels': total_pixels,
                'text_length': len(result),
                'error_detected': error_detected,
                'predicted_time': predicted_time
            })
            
        except Exception as e:
            elapsed = time.time() - start_time
            print(f"❌ FAILED in {elapsed:.2f} seconds: {e}")
            
            results.append({
                'name': test_name,
                'success': False,
                'elapsed': elapsed,
                'size_mb': png_size_mb,
                'pixels': total_pixels,
                'error': str(e),
                'predicted_time': predicted_time
            })
        
        # Small delay between tests
        time.sleep(2)
    
    # Final summary
    print(f"\n{'='*80}")
    print("MOBILE SCREENSHOT OCR SUMMARY")
    print(f"{'='*80}")
    
    print(f"{'Test Name':<20} {'Size(MB)':<10} {'Pixels':<10} {'Pred(s)':<8} {'Act(s)':<8} {'Status':<12} {'Error Det':<10}")
    print("-" * 80)
    
    for r in results:
        status = "✅ SUCCESS" if r['success'] else "❌ FAILED"
        error_det = "✅ YES" if r.get('error_detected', False) else "❌ NO"
        print(f"{r['name']:<20} {r['size_mb']:<10.2f} {r['pixels']:<10,} "
              f"{r['predicted_time']:<8.1f} {r['elapsed']:<8.2f} {status:<12} {error_det:<10}")
    
    # Performance analysis for mobile screenshots
    successful_results = [r for r in results if r['success']]
    if successful_results:
        avg_time = sum(r['elapsed'] for r in successful_results) / len(successful_results)
        max_time = max(r['elapsed'] for r in successful_results)
        
        print(f"\n📊 PERFORMANCE STATS:")
        print(f"   Average time: {avg_time:.2f}s")
        print(f"   Maximum time: {max_time:.2f}s")
        print(f"   All within timeout limit: {'✅ YES' if max_time < 50 else '❌ NO'}")
        
        # Check if error detection is working
        error_tests = [r for r in successful_results if 'error' in r['name']]
        if error_tests:
            detected_count = sum(1 for r in error_tests if r.get('error_detected', False))
            print(f"   Error detection accuracy: {detected_count}/{len(error_tests)} tests")

def simulate_your_actual_function():
    """Simulate your actual _check_red_flagged_comment function."""
    
    print(f"\n{'='*60}")
    print("SIMULATING YOUR ACTUAL FUNCTION")
    print(f"{'='*60}")
    
    
    # Create a screenshot with the error message
    error_screenshot = Image.new('RGB', (1080, 2176), (245, 245, 245))
    draw = ImageDraw.Draw(error_screenshot)
    
    # Add Instagram-like interface
    draw.rectangle([0, 0, 1080, 120], fill=(255, 255, 255))
    draw.text((50, 50), "Instagram", fill=(0, 0, 0))
    
    # Add the specific error message you're looking for
    draw.rectangle([0, 1900, 1080, 2100], fill=(255, 240, 240))
    draw.text((50, 1950), "We couldn't post your comment", fill=(200, 50, 50))
    draw.text((50, 2000), "Please try again later", fill=(200, 50, 50))
    
    print("Created test screenshot with error message...")
    print("Running your OCR function...")
    
    # Simulate your function logic
    start_time = time.time()
    extracted_text = query_ocr_debug(error_screenshot)
    elapsed = time.time() - start_time
    
    print(f"\nOCR completed in {elapsed:.2f} seconds")
    print(f"Extracted text: '{extracted_text}'")
    
    # Test your detection logic
    if extracted_text and "couldn't post your comment" in extracted_text.lower():
        print("✅ SUCCESS: Red error message detected correctly!")
        print("🚨 Your function would correctly exit with error code 1")
    else:
        print("❌ ISSUE: Error message not detected in OCR text")
        print("🔍 Your function would NOT catch the error")
    
    return extracted_text

if __name__ == "__main__":
    print("📱 Testing OCR with realistic mobile screenshot dimensions...")
    print("Screen dimension reference: 1080x2176")
    
    # Run all tests
    test_mobile_screenshots_ocr()
    
    # Test your specific use case
    simulate_your_actual_function()
    
    print("\n✅ Mobile screenshot testing complete!")
