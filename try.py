import base64
import requests
import json
import time
from PIL import Image
from io import BytesIO
import os
from dotenv import load_dotenv
load_dotenv(override=True)
ENDPOINT_ID = os.getenv("ENDPOINT_ID")
RUNPOD_API_KEY = os.getenv("RUNPOD_API_KEY")
# IMAGE_PATH = r"C:\Users\HP\Downloads\Vehicle_Insurance_Certificate_in_India.pdf.jpg" # path to any image you want to OCR
IMAGE_PATH = r"C:\Users\HP\Downloads\example_pan.jpg"
# 🎯 Image size preset
# Options: 800 (small/fast), 1400 (medium), 2000 (large), None (original/slow)
MAX_IMAGE_SIZE = 1400


def resize_image_for_ocr(image_path, max_size=1400):
    """
    Resize image while maintaining aspect ratio.
    Returns resized PIL Image and size info.
    """
    img = Image.open(image_path).convert("RGB")
    original_size = img.size
    
    # Get current dimensions
    width, height = img.size
    
    # Calculate scaling factor if image is too large
    if max_size and (width > max_size or height > max_size):
        if width > height:
            new_width = max_size
            new_height = int(height * (max_size / width))
        else:
            new_height = max_size
            new_width = int(width * (max_size / height))
        
        # Resize with high-quality resampling
        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        print(f"📐 Resized: {original_size} → {img.size}")
    else:
        print(f"📐 Original size: {original_size}")
    
    return img


def encode_image(image_path, max_size=1400):
    """Reads an image, optionally resizes it, and returns base64 string."""
    img = resize_image_for_ocr(image_path, max_size)
    
    buffered = BytesIO()
    img.save(buffered, format="JPEG", quality=95)
    img_bytes = buffered.getvalue()
    
    return base64.b64encode(img_bytes).decode("utf-8")


def run_ocr(image_path):
    image_b64 = encode_image(image_path, MAX_IMAGE_SIZE)

    url = f"https://api.runpod.ai/v2/{ENDPOINT_ID}/run"

    prompt = "<image>\nFree OCR."
    # prompt = "<image>\n<|grounding|>Convert the document to markdown."
    payload = {
        "input": {
            "model": "deepseek-ai/DeepSeek-OCR",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_b64}"
                            },
                        },
                    ],
                }
            ],
            "temperature": 0.0,
            "max_tokens": 8192,
        }
    }

    headers = {
        "Authorization": f"Bearer {RUNPOD_API_KEY}",
        "Content-Type": "application/json",
    }

    r = requests.post(url, headers=headers, json=payload)
    return r.json()


# OPTIONAL: Polling function to fetch output
def get_result(task_id):
    url = f"https://api.runpod.ai/v2/{ENDPOINT_ID}/status/{task_id}"
    headers = {"Authorization": f"Bearer {RUNPOD_API_KEY}"}

    while True:
        r = requests.get(url, headers=headers)
        data = r.json()
        print("Status:", data.get("status"))

        if data.get("status") == "COMPLETED":
            return data
        if data.get("status") == "FAILED":
            return data

        time.sleep(2)


if __name__ == "__main__":
    # Step 1: Run OCR
    job = run_ocr(IMAGE_PATH)
    print("Submitted job:")
    print(json.dumps(job, indent=2))

    # Step 2: Optional polling
    if "id" in job:
        print("\nPolling for result...")
        result = get_result(job["id"])
        print("\nFinal result:")
        print(json.dumps(result, indent=2))
