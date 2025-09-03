import requests
import base64
import io
from PIL import Image
import logging

# Your deployed API URL
YOLO_FACE_API = "https://benstaf-yolo-face.hf.space"
API_URL = "https://benstaf-gender-api-fastapi.hf.space/classify/"
GENDER_CONFIDENCE_THRESHOLD = 0.9

def extract_faces_from_image(img_path):
    with open(img_path, 'rb') as f:
        files = {'image': f}
        data = {
            'box_margin': 10,
            'min_confidence': 50.0,
            'return_format': 'base64'
        }
        response = requests.post(f"{YOLO_FACE_API}/extract-faces/", files=files, data=data)

    if response.status_code != 200:
        print(f"[ERROR] Failed to extract faces: {response.status_code}")
        return []

    result = response.json()
    faces = []
    for face_data in result.get('extracted_faces', []):
        image_data = base64.b64decode(face_data['image'])
        face_image = Image.open(io.BytesIO(image_data)).convert("RGB")
        faces.append(face_image)
    return faces

def contains_male_face(img_path):
    try:
        faces = extract_faces_from_image(img_path)
        for face in faces:
            # Convert PIL image to bytes for API
            img_bytes = io.BytesIO()
            face.save(img_bytes, format='PNG')
            img_bytes.seek(0)

            # Send to API
            files = {"image": ("face.png", img_bytes, "image/png")}
            response = requests.post(API_URL, files=files)

            if response.status_code == 200:
                data = response.json()
                label = data.get("most_likely", "unknown").lower()
                confidence = float(data.get("confidence", 0))

                # Debugging logs
                logging.debug(f"Face classification: {label} ({confidence:.2f})")

                if "male" in label and confidence >= GENDER_CONFIDENCE_THRESHOLD:
                    return True
            else:
                logging.error(f"API error: {response.status_code} - {response.text}")

        return False
    except Exception as e:
        logging.error(f"Gender detection failed: {str(e)}")
        return False
     
