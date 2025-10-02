from PIL import Image
import io
import logging as logging_library
import requests 
import base64
from dotenv import load_dotenv
import os
# Load environment variables
load_dotenv()

logging=logging_library.getLogger(__name__)



YOLO_FACE_API = os.getenv("YOLO_FACE_API")
API_URL = os.getenv("GENDER_API_URL")
API_BATCH_URL = os.getenv("GENDER_API_BATCH_URL")


# Your deployed API URL
#YOLO_FACE_API = "https://benstaf-yolo-face.hf.space"
#API_URL = "https://benstaf-gender-api-fastapi.hf.space/classify/"
#API_BATCH_URL = "https://benstaf-gender-api-fastapi.hf.space/classify_batch/"
GENDER_CONFIDENCE_THRESHOLD = 0.9




def extract_faces_from_image_pil(image: Image.Image):
    logging.info(f"entering extract faces")

    # Convert PIL image to bytes
    img_bytes = io.BytesIO()
    image.save(img_bytes, format='JPEG')
    img_bytes.seek(0)

    files = {'image': ('screenshot.jpg', img_bytes, 'image/jpeg')}
    data = {
        'box_margin': 10,
        'min_confidence': 50.0,
        'return_format': 'base64'
    }

    response = requests.post(f"{YOLO_FACE_API}/extract-faces/", files=files, data=data)

    if response.status_code != 200:
        logging.error(f"[ERROR] Failed to extract faces: {response.status_code}")
        return []

    result = response.json()
    faces = []
    for face_data in result.get('extracted_faces', []):
        image_data = base64.b64decode(face_data['image'])
        face_image = Image.open(io.BytesIO(image_data)).convert("RGB")
        faces.append(face_image)
    return faces


def contains_male_face(image: Image.Image) -> bool:
    logging.info(f"entering gender recognition")

    try:
        logging.debug(f"entering the try loop")
        faces = extract_faces_from_image_pil(image)
        logging.debug(f"face extraction done")

        for face in faces:
            # Convert face to bytes
            img_bytes = io.BytesIO()
            face.save(img_bytes, format='PNG')
            img_bytes.seek(0)

            files = {"image": ("face.png", img_bytes, "image/png")}
            response = requests.post(API_URL, files=files)

            if response.status_code == 200:
                data = response.json()
                label = data.get("most_likely", "unknown").lower()
                confidence = float(data.get("confidence", 0))

                logging.debug(f"Face classification: {label} ({confidence:.2f})")

                if "male" in label and "female" not in label and confidence >= GENDER_CONFIDENCE_THRESHOLD:
                    return True
            else:
                logging.error(f"API error: {response.status_code} - {response.text}")

        return False
    except Exception as e:
        logging.error(f"Gender detection failed: {str(e)}")
        return False




def classify_batch_faces(faces: list[Image.Image]):
    """
    Send a batch of faces to the API and get back gender predictions.

    Args:
        faces (list[Image.Image]): list of cropped face images (PIL).

    Returns:
        list[dict]: Each dict has 'predictions', 'most_likely', 'confidence'.
    """
    files = []
    for i, face in enumerate(faces):
        img_bytes = io.BytesIO()
        face.save(img_bytes, format="PNG")
        img_bytes.seek(0)
        files.append(("images", (f"face_{i}.png", img_bytes, "image/png")))

    response = requests.post(API_BATCH_URL, files=files)

    if response.status_code == 200:
        data = response.json()
        return data.get("results", [])
    else:
        raise RuntimeError(f"API error: {response.status_code} - {response.text}")




def contains_male_face_batch(image: Image.Image) -> bool:
    logging.info("entering gender recognition (batch)")

    try:
        faces = extract_faces_from_image_pil(image)
        logging.debug(f"face extraction done, {len(faces)} faces found")

        if not faces:
            return False

        results = classify_batch_faces(faces)

        for result in results:
            label = result.get("most_likely", "unknown").lower()
            confidence = float(result.get("confidence", 0))
            logging.debug(f"Face classification: {label} ({confidence:.2f})")

            if "male" in label and "female" not in label and confidence >= GENDER_CONFIDENCE_THRESHOLD:
                return True

        return False

    except Exception as e:
        logging.error(f"Gender detection failed (batch): {str(e)}")
        return False
