# translator.py
from deep_translator import GoogleTranslator

def translate_text(text, target_language="English"):
    try:
        # Map some full language names to their codes
        lang_map = {
            "English": "en",
            "French": "fr",
            "Spanish": "es",
            "Kazakh": "kk"
        }
        lang_code = lang_map.get(target_language, "en")
        translation = GoogleTranslator(source='auto', target=lang_code).translate(text)
        return translation
    except Exception:
        return "(Translation unavailable)"
