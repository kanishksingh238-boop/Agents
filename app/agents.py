from google import genai
from openai import OpenAI
from .config import settings

def _gemini_client():
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured")
    return genai.Client(api_key=settings.gemini_api_key)

def gemini_text(prompt: str) -> str:
    response = _gemini_client().models.generate_content(
        model=settings.gemini_model, contents=prompt
    )
    return response.text or ""

def grok_text(prompt: str) -> str:
    if not settings.grok_api_key:
        raise RuntimeError("GROK_API_KEY is not configured")
    client = OpenAI(api_key=settings.grok_api_key, base_url="https://api.x.ai/v1")
    response = client.chat.completions.create(
        model=settings.grok_model,
        messages=[{"role":"user","content":prompt}]
    )
    return response.choices[0].message.content or ""
