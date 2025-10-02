import io
import logging
import requests
from PIL import Image
import sys
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


logger = logging.getLogger(__name__)

HF_SPACE_URL = os.getenv("HF_SPACE_URL")
OCR_SPACE_URL = os.getenv("OCR_SPACE_URL")
OCR_SPACE_API_KEY = os.getenv("OCR_SPACE_API_KEY")



def query_ocr_hf(image: Image.Image, language: str = "eng") -> str:
    """
    Send an image to your Hugging Face FastAPI OCR Space and return extracted text.
    """
    logger.info("Starting OCR request to Hugging Face Space")

#    HF_SPACE_URL = "https://staphbam-tesseract-ocr.hf.space/ocr/"

    try:
        # Convert PIL image to bytes
        logger.debug("Encoding image to PNG bytes")
        img_bytes = io.BytesIO()
        image.save(img_bytes, format="PNG")
        img_bytes.seek(0)

        # Must match FastAPI parameter: UploadFile = File(...)
        files = {"image": ("image.png", img_bytes, "image/png")}

        logger.debug(f"Sending POST request to {HF_SPACE_URL}")
        response = requests.post(HF_SPACE_URL, files=files, timeout=10)
        response.raise_for_status()

        api_response = response.json()

        if not api_response.get("success", False):
            error_msg = api_response.get("error", "Unknown OCR error")
            logger.error(f"OCR API returned failure: {error_msg}")
            return ""

        extracted_text = api_response.get("text", "")
        confidence = api_response.get("confidence", 0)

        logger.info(f"OCR completed successfully. Confidence={confidence}")
        return extracted_text

    except requests.exceptions.Timeout:
        logger.error("HF OCR API request timed out")
        return ""
    except requests.exceptions.RequestException as e:
        logger.error(f"HF OCR API request failed: {e}")
        return ""
    except Exception as e:
        logger.error(f"OCR query failed: {e}")
        return ""





def query_ocr(image: Image.Image) -> str:
    """
    Send an image to OCR.Space API (English only) and return extracted text.
    """
    logger.info("Starting OCR request to OCR.Space")

 #   OCR_SPACE_URL = "https://api.ocr.space/parse/image"
  #  API_KEY = "K89572908888957"  # Your OCR.Space API key

    try:
        # Convert PIL image to bytes
        logger.debug("Encoding image to PNG bytes")
        img_bytes = io.BytesIO()
        image.save(img_bytes, format="PNG")
        img_bytes.seek(0)

        # Must match OCR.Space API parameters
        files = {"file": ("image.png", img_bytes, "image/png")}
        data = {"apikey": OCR_SPACE_API_KEY, "language": "eng"}

        logger.debug(f"Sending POST request to {OCR_SPACE_URL}")
        response = requests.post(OCR_SPACE_URL, files=files, data=data, timeout=6)
        response.raise_for_status()

        api_response = response.json()

        if "ParsedResults" not in api_response:
            error_msg = api_response.get("ErrorMessage", "Unknown OCR error")
            logger.error(f"OCR API returned failure: {error_msg}")
            return ""

        extracted_text = api_response["ParsedResults"][0].get("ParsedText", "")

        logger.info("OCR completed successfully.")
        return extracted_text.strip()

    except requests.exceptions.Timeout:
        logger.error("OCR.Space API request timed out")
        return ""
    except requests.exceptions.RequestException as e:
        logger.error(f"OCR.Space API request failed: {e}")
        return ""
    except Exception as e:
        logger.error(f"OCR query failed: {e}")
        return ""





def _check_red_flagged_comment(device) -> bool:
    logger.info("Checking screenshot for Instagram red-flag errors...")

    # Take screenshot in-memory (same as face detection flow)
    image_screenshot = device.screenshot().convert("RGB")

    # Ask pix2struct directly
    extracted_text = query_ocr(image_screenshot)

    logger.debug(f"OCR text result: {extracted_text}")


    if extracted_text and "couldn't post your comment" in extracted_text.lower():
        logger.error("🚨 Red error message detected: 'Couldn't Post Your Comment' — stopping bot.")
        sys.exit(1)


    logger.info("No red error message detected.")
    return False

9
