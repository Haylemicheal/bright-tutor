from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

# Create a single client to reuse in your app
client = genai.Client(
    api_key=os.environ.get("GEMINI_API_KEY")
)

def generate_with_gemini(prompt: str, model: str = "gemini-2.5-pro") -> str:
    """
    Generate text from Gemini given a prompt.
    """
    if not prompt:
        raise ValueError("prompt is required")

    response = client.models.generate_content(
        model=model,
        contents=prompt,
    )

    # .text gives you the combined text output
    return response.text