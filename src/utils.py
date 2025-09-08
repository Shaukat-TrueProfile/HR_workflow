import fitz  # PyMuPDF
import docx
import base64
import requests
import tempfile
import re
from pdf2image import convert_from_path, convert_from_bytes
from dotenv import load_dotenv  # For loading environment variables
import os  # For accessing environment variables
from io import BytesIO

# import logging
# logger = logging.getLogger()
load_dotenv()
moon_shot_api_key  = os.environ['moon_shot_api_key']

# Encode image to base64
def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

# Extract text from image-based PDF using MoonshotAI
def extract_pdf_image_text(pdf_path):
    try:
        # Convert first page of PDF to image (assumes image-based PDF)
        # images = convert_from_path(pdf_path, first_page=1, last_page=1)
        images = convert_from_bytes(pdf_path, first_page=1, last_page=1)
        if not images:
            return "Could not convert PDF to image."

        # Save image temporarily
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as temp:
            images[0].save(temp.name, format='JPEG')
            image_path = temp.name

        encoded_image = encode_image(image_path)

        headers = {
            "Authorization": f"Bearer {moon_shot_api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "model": "moonshotai/kimi-vl-a3b-thinking:free",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "You are a Resume parsing machine. Extract and return only the exact readable text from this resume image."
                        },
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{encoded_image}"}
                        }
                    ]
                }
            ]
        }

        response = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=data)

        if response.status_code != 200:
            return f"Error: {response.status_code}, {response.text}"

        raw_text = response.json()["choices"][0]["message"]["content"]
        cleaned_text = re.sub(r"◁think▷.*?◁/think▷", "", raw_text, flags=re.DOTALL).strip()
        return cleaned_text

    except Exception as e:
        return f"Exception occurred: {str(e)}"





def extract_pdf_text(contents: bytes):
    # logger.debug("Starting PDF text extraction from bytes.")
    doc = fitz.open(stream=contents, filetype="pdf")
    full_text = ""
    for page in doc:
        full_text += page.get_text()
    # logger.debug(f"Extracted text length: {len(full_text)} characters.")
    return full_text.strip() if full_text.strip() else None

def extract_word_text(file_path):
    file_path = BytesIO(file_path)

    doc = docx.Document(file_path)
    full_text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return full_text.strip() if full_text.strip() else None


