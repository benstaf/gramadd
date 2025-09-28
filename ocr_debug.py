import io
import time
import requests
import logging
from PIL import Image
import hashlib
import sys
import os


logger = logging.getLogger(__name__)


def query_ocr_debug(image: Image.Image, language: str = "eng") -> str:
    """
    Send an image to your Hugging Face FastAPI OCR Space and return extracted text.
    Enhanced with comprehensive debugging information.
    """
    
    # Create a unique request ID for tracking this specific request
    request_id = hashlib.md5(str(time.time()).encode()).hexdigest()[:8]
    
    logger.info(f"[{request_id}] ========== STARTING OCR REQUEST ==========")
    logger.info(f"[{request_id}] Request ID: {request_id}")
    logger.info(f"[{request_id}] Language: {language}")
    
    # Environment diagnostics
    logger.debug(f"[{request_id}] Python version: {sys.version}")
    logger.debug(f"[{request_id}] Requests version: {requests.__version__}")
    logger.debug(f"[{request_id}] PIL version: {Image.__version__ if hasattr(Image, '__version__') else 'unknown'}")
    logger.debug(f"[{request_id}] Working directory: {os.getcwd()}")
    
    HF_SPACE_URL = "https://staphbam-tesseract-ocr.hf.space/ocr/"
    logger.info(f"[{request_id}] Target URL: {HF_SPACE_URL}")

    try:
        # Image analysis
        logger.info(f"[{request_id}] ===== IMAGE ANALYSIS =====")
        logger.info(f"[{request_id}] Image dimensions: {image.size[0]}x{image.size[1]} pixels")
        logger.info(f"[{request_id}] Image mode: {image.mode}")
        logger.info(f"[{request_id}] Image format: {getattr(image, 'format', 'Unknown')}")
        
        # Calculate pixel count and estimated complexity
        total_pixels = image.size[0] * image.size[1]
        logger.info(f"[{request_id}] Total pixels: {total_pixels:,}")
        
        # Estimate processing complexity
        if total_pixels < 500_000:
            complexity = "LOW"
        elif total_pixels < 2_000_000:
            complexity = "MEDIUM" 
        elif total_pixels < 8_000_000:
            complexity = "HIGH"
        else:
            complexity = "VERY HIGH"
        logger.info(f"[{request_id}] Processing complexity: {complexity}")

        # Convert PIL image to bytes with timing
        logger.info(f"[{request_id}] ===== ENCODING TO PNG =====")
        encoding_start = time.time()
        
        img_bytes = io.BytesIO()
        
        # Try different PNG optimization strategies and measure
        logger.debug(f"[{request_id}] Saving as PNG...")
        image.save(img_bytes, format="PNG", optimize=True)
        
        encoding_time = time.time() - encoding_start
        logger.info(f"[{request_id}] PNG encoding took: {encoding_time:.3f} seconds")
        
        # Get file size info
        img_bytes.seek(0, 2)  # Seek to end
        file_size = img_bytes.tell()
        img_bytes.seek(0)  # Reset to beginning
        
        logger.info(f"[{request_id}] PNG file size: {file_size:,} bytes ({file_size/1024:.1f} KB, {file_size/1024/1024:.2f} MB)")
        
        # Calculate compression ratio
        uncompressed_size = total_pixels * len(image.mode)  # Rough estimate
        compression_ratio = uncompressed_size / file_size if file_size > 0 else 0
        logger.info(f"[{request_id}] Estimated compression ratio: {compression_ratio:.1f}:1")
        
        # File size warnings
        if file_size > 10 * 1024 * 1024:  # 10MB
            logger.warning(f"[{request_id}] ⚠️  Very large file size ({file_size/1024/1024:.1f}MB) - high timeout risk!")
        elif file_size > 5 * 1024 * 1024:  # 5MB
            logger.warning(f"[{request_id}] ⚠️  Large file size ({file_size/1024/1024:.1f}MB) - potential timeout risk")

        # Prepare request
        files = {"image": ("image.png", img_bytes, "image/png")}
        logger.debug(f"[{request_id}] Files payload prepared")

        # Pre-request network test (optional quick ping)
        logger.info(f"[{request_id}] ===== NETWORK DIAGNOSTICS =====")
        ping_start = time.time()
        try:
            ping_response = requests.get("https://staphbam-tesseract-ocr.hf.space/", timeout=10)
            ping_time = time.time() - ping_start
            logger.info(f"[{request_id}] Base URL ping: {ping_response.status_code} in {ping_time:.3f}s")
        except Exception as ping_error:
            ping_time = time.time() - ping_start
            logger.warning(f"[{request_id}] Base URL ping failed in {ping_time:.3f}s: {ping_error}")

        # Main OCR request with detailed timing
        logger.info(f"[{request_id}] ===== SENDING OCR REQUEST =====")
        logger.info(f"[{request_id}] Timeout set to: 60 seconds")
        
        request_start = time.time()
        logger.info(f"[{request_id}] Request started at: {time.strftime('%H:%M:%S', time.localtime(request_start))}")
        
        # Add progress logging for long requests
        def log_progress():
            elapsed = time.time() - request_start
            if elapsed > 10:
                logger.info(f"[{request_id}] Still processing... {elapsed:.1f}s elapsed")
        
        # Make the request with additional headers for debugging
        headers = {
            'User-Agent': f'OCR-Debug-Client/1.0 (Request-ID: {request_id})',
            'X-Request-ID': request_id
        }
        
        response = requests.post(
            HF_SPACE_URL, 
            files=files, 
            headers=headers,
            timeout=60
        )
        
        request_end = time.time()
        total_request_time = request_end - request_start
        
        logger.info(f"[{request_id}] ===== REQUEST COMPLETED =====")
        logger.info(f"[{request_id}] Request finished at: {time.strftime('%H:%M:%S', time.localtime(request_end))}")
        logger.info(f"[{request_id}] Total request time: {total_request_time:.3f} seconds")
        logger.info(f"[{request_id}] Response status: {response.status_code}")
        
        # Response headers analysis
        logger.debug(f"[{request_id}] Response headers:")
        for header, value in response.headers.items():
            logger.debug(f"[{request_id}]   {header}: {value}")
        
        # Content analysis
        response_size = len(response.content)
        logger.info(f"[{request_id}] Response size: {response_size} bytes")
        
        # Performance metrics
        if total_request_time > 45:
            logger.warning(f"[{request_id}] ⚠️  Very slow response ({total_request_time:.1f}s) - near timeout!")
        elif total_request_time > 30:
            logger.warning(f"[{request_id}] ⚠️  Slow response ({total_request_time:.1f}s)")
        else:
            logger.info(f"[{request_id}] ✅ Good response time ({total_request_time:.1f}s)")

        response.raise_for_status()

        # JSON parsing
        logger.info(f"[{request_id}] ===== PARSING RESPONSE =====")
        json_start = time.time()
        api_response = response.json()
        json_time = time.time() - json_start
        logger.debug(f"[{request_id}] JSON parsing took: {json_time:.3f}s")
        
        # Response structure analysis
        logger.debug(f"[{request_id}] Response keys: {list(api_response.keys())}")

        if not api_response.get("success", False):
            error_msg = api_response.get("error", "Unknown OCR error")
            logger.error(f"[{request_id}] ❌ OCR API returned failure: {error_msg}")
            logger.debug(f"[{request_id}] Full error response: {api_response}")
            return ""

        # Success analysis
        extracted_text = api_response.get("text", "")
        confidence = api_response.get("confidence", 0)
        word_count = api_response.get("word_count", 0)
        
        logger.info(f"[{request_id}] ===== OCR SUCCESS =====")
        logger.info(f"[{request_id}] ✅ OCR completed successfully!")
        logger.info(f"[{request_id}] Confidence: {confidence}")
        logger.info(f"[{request_id}] Word count: {word_count}")
        logger.info(f"[{request_id}] Text length: {len(extracted_text)} characters")
        logger.info(f"[{request_id}] Processing rate: {total_pixels/total_request_time:,.0f} pixels/second")
        
        # Text preview
        if len(extracted_text) > 100:
            preview = extracted_text[:100] + "..."
        else:
            preview = extracted_text
        logger.info(f"[{request_id}] Text preview: {repr(preview)}")
        
        # Performance summary
        logger.info(f"[{request_id}] ===== PERFORMANCE SUMMARY =====")
        logger.info(f"[{request_id}] Encoding time: {encoding_time:.3f}s")
        logger.info(f"[{request_id}] Network time: {total_request_time:.3f}s")
        logger.info(f"[{request_id}] Total time: {encoding_time + total_request_time:.3f}s")
        logger.info(f"[{request_id}] ========== REQUEST COMPLETE ==========")
        
        return extracted_text

    except requests.exceptions.Timeout:
        request_end = time.time()
        elapsed = request_end - request_start if 'request_start' in locals() else 0
        
        logger.error(f"[{request_id}] ❌❌❌ TIMEOUT OCCURRED ❌❌❌")
        logger.error(f"[{request_id}] Timeout after: {elapsed:.3f} seconds")
        logger.error(f"[{request_id}] Image size: {file_size/1024/1024:.2f}MB" if 'file_size' in locals() else "Unknown size")
        logger.error(f"[{request_id}] Image dimensions: {image.size}")
        logger.error(f"[{request_id}] Processing complexity: {complexity}" if 'complexity' in locals() else "Unknown complexity")
        
        # Timeout analysis
        if 'file_size' in locals():
            if file_size > 5 * 1024 * 1024:
                logger.error(f"[{request_id}] 💡 LIKELY CAUSE: File too large ({file_size/1024/1024:.1f}MB)")
            elif total_pixels > 5_000_000:
                logger.error(f"[{request_id}] 💡 LIKELY CAUSE: Too many pixels ({total_pixels:,})")
            else:
                logger.error(f"[{request_id}] 💡 LIKELY CAUSE: Network or server overload")
        
        logger.error(f"[{request_id}] 🔧 SUGGESTED FIX: Resize image or compress before sending")
        return ""
        
    except requests.exceptions.RequestException as e:
        logger.error(f"[{request_id}] ❌ HF OCR API request failed: {e}")
        logger.error(f"[{request_id}] Exception type: {type(e).__name__}")
        if hasattr(e, 'response') and e.response is not None:
            logger.error(f"[{request_id}] Response status: {e.response.status_code}")
            logger.error(f"[{request_id}] Response text: {e.response.text[:500]}")
        return ""
        
    except Exception as e:
        logger.error(f"[{request_id}] ❌ OCR query failed with unexpected error: {e}")
        logger.error(f"[{request_id}] Exception type: {type(e).__name__}")
        
        # Include stack trace for debugging
        import traceback
        logger.debug(f"[{request_id}] Full traceback:")
        for line in traceback.format_exc().splitlines():
            logger.debug(f"[{request_id}] {line}")
            
        return ""

# Alternative: Simple wrapper to replace your existing function
def query_ocr(image: Image.Image, language: str = "eng") -> str:
    """Drop-in replacement for your existing function with debugging."""
    return query_ocr_debug(image, language)

# Test function to verify debugging works
def test_debug_function():
    """Test the debug function with a sample image."""
    
    # Set up logging to see all debug info
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s | %(levelname)8s | %(message)s',
        datefmt='%H:%M:%S'
    )
    
    logger = logging.getLogger(__name__)
    
    print("Testing debug OCR function...")
    
    # Create a test image
    test_image = Image.new('RGB', (800, 600), 'white')
    from PIL import ImageDraw
    draw = ImageDraw.Draw(test_image)
    draw.text((50, 300), "This is a debug test image", fill='black')
    
    # Run OCR with full debugging
    result = query_ocr_debug(test_image, "eng")
    
    print(f"Result: {result}")

if __name__ == "__main__":
    test_debug_function()
