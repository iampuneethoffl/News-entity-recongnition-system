import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from config import MODEL_NAME


def ask_gemini(prompt):
    load_dotenv()
    key = os.getenv("GEMINI_API_KEY")
    if not key or key == "paste_your_key_here":
        raise ValueError("Add your Gemini API key to the .env file.")
    client = genai.Client(api_key=key)
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return response.text
