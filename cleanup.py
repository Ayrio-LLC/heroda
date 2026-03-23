import google.generativeai as genai
import os

def cleanup_ocr_text(text):
    """Clean up noisy OCR text using Gemini API."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Warning: GEMINI_API_KEY not found. Skipping LLM cleanup.")
        return text
    
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")
    
    prompt = f"""
    The following text is the output of an OCR scan of a legal document. 
    It contains artifacts such as misrecognized characters (e.g., '1' for 'l'), 
    incorrect line breaks, and formatting noise.

    Please perform the following:
    1. Fix spelling and character recognition errors.
    2. Reconstruct proper paragraphs and headings.
    3. Strictly preserve the original legal meaning and wording.
    4. Output the result in clean Markdown format.

    RAW OCR TEXT:
    {text}
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error during LLM cleanup: {e}")
        return text
