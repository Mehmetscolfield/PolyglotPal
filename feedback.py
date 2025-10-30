# feedback.py
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

def correct_sentence(sentence, language="English"):
    prompt = f"""
    You are a grammar correction assistant for learners of {language}.
    Correct the following sentence and briefly explain the correction in one short sentence.

    Sentence: "{sentence}"
    """

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    result = response.text.strip()

    parts = result.split("\n", 1)
    corrected = parts[0].strip()
    feedback = parts[1].strip() if len(parts) > 1 else "Correction provided above."
    return corrected, feedback
