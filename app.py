# app.py
import streamlit as st
import os
import google.generativeai as genai
from dotenv import load_dotenv
from feedback import correct_sentence
from translator import translate_text
import speech_recognition as sr
from gtts import gTTS
import tempfile

# ======================================================
# 🌍 Load Environment and Configure Gemini
# ======================================================
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# ======================================================
# 🧩 Safe Gemini text extractor
# ======================================================
def get_gemini_text(response):
    """Safely extract text from Gemini response even if empty or truncated."""
    if not response:
        return "⚠️ No response received."
    try:
        if hasattr(response, "candidates") and response.candidates:
            parts = response.candidates[0].content.parts
            if parts and hasattr(parts[0], "text"):
                return parts[0].text.strip()
        if hasattr(response, "text") and response.text:
            return response.text.strip()
    except Exception:
        pass
    return "⚠️ PolyglotPal could not generate a reply this time."

# ======================================================
# 🎨 Page Config
# ======================================================
st.set_page_config(page_title="PolyglotPal", page_icon="🗣️", layout="wide")

# ======================================================
# ⚙️ Sidebar Settings
# ======================================================
st.sidebar.header("⚙️ Settings")
target_language = st.sidebar.selectbox("🌍 Target Language", ["English", "French", "Spanish", "Kazakh"])
show_translation = st.sidebar.checkbox("Show English translation", True)
theme = st.sidebar.radio("Theme 🌗", ["Light", "Dark"], index=1)
use_voice = st.sidebar.checkbox("🎤 Enable Voice Input", False)

# 🌍 Flags + Accent Colors
lang_flags = {"English": "🇬🇧", "French": "🇫🇷", "Spanish": "🇪🇸", "Kazakh": "🇰🇿"}
accent_colors = {"English": "#2b7de9", "French": "#0055a4", "Spanish": "#c60b1e", "Kazakh": "#0099cc"}
flag = lang_flags.get(target_language, "🌍")
accent = accent_colors.get(target_language, "#2b7de9")

# Map target language to TTS code (Kazakh uses Russian voice)
tts_lang = {"English": "en", "French": "fr", "Spanish": "es", "Kazakh": "ru"}.get(target_language, "en")

# ======================================================
# 💅 Custom Styling
# ======================================================
base_css = f"""
<style>
body {{
    background: linear-gradient(120deg, #f8f9fa 0%, #eef2f3 100%);
    font-family: 'Segoe UI', sans-serif;
}}
.main-title {{
    text-align: center;
    color: {accent};
    font-size: 38px;
    font-weight: 700;
    margin-bottom: -10px;
}}
.subtitle {{
    text-align: center;
    color: #666;
    font-size: 18px;
    margin-bottom: 40px;
}}
.chat-bubble-user {{
    background-color: #e0f7fa;
    border-radius: 10px;
    padding: 10px 15px;
    margin: 5px 0;
}}
.chat-bubble-ai {{
    background-color: #f1f3f4;
    border-radius: 10px;
    padding: 10px 15px;
    margin: 5px 0;
    color: #333;
}}
.feedback-box {{
    background-color: #fff;
    border-left: 5px solid {accent};
    padding: 15px;
    border-radius: 8px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.05);
}}
</style>
"""
st.markdown(base_css, unsafe_allow_html=True)

# 🌗 Dark Theme Styling
if theme == "Dark":
    st.markdown(
        f"""
        <style>
        body {{ background-color: #121212; color: #f1f1f1; }}
        .chat-bubble-user {{ background-color: #004d4d; color: #e0ffff; }}
        .chat-bubble-ai {{ background-color: #1e1e1e; color: #e8e8e8; border: 1px solid #444; }}
        .feedback-box {{ background-color:#1e1e1e; color:#eaeaea; border-left:5px solid {accent}; }}
        </style>
        """,
        unsafe_allow_html=True,
    )

# ======================================================
# 🧭 Header with Logo
# ======================================================
col_logo, col_title = st.columns([1, 4])
with col_logo:
    if os.path.exists("assets/logo.png"):
        st.image("assets/logo.png", width=80)
with col_title:
    st.markdown(
        f"<h1 class='main-title'>🗣️ PolyglotPal {flag}</h1>"
        f"<p class='subtitle'>Practice Languages with AI – powered by Gemini 2.5 Flash</p>",
        unsafe_allow_html=True,
    )
st.divider()

# ======================================================
# 🎙️ Voice Input (Speech-to-Text)
# ======================================================
user_input = ""
if use_voice:
    if st.button("🎤 Record Voice"):
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            st.info("🎙️ Speak now (you have 5 seconds)...")
            try:
                audio = recognizer.listen(source, timeout=5)
                user_input = recognizer.recognize_google(audio)
                st.success(f"🗣️ You said: {user_input}")
            except Exception as e:
                st.error(f"Voice input error: {e}")

# ======================================================
# 💬 Text Input
# ======================================================
text_input = st.text_area("💬 Or type your sentence:", placeholder="e.g., I am go to market yesterday.")
if not user_input:
    user_input = text_input

col1, col2 = st.columns([2, 1])

# ======================================================
# 🚀 Main Chat Logic
# ======================================================
with col1:
    if st.button("✨ Chat with PolyglotPal"):
        if not user_input.strip():
            st.warning("Please type or record something first!")
        else:
            try:
                # 1️⃣ Grammar correction
                corrected_text, feedback = correct_sentence(user_input, target_language)

                # 2️⃣ Generate AI reply
                model = genai.GenerativeModel("gemini-2.5-flash")
                prompt = (
                    f"You are a friendly {target_language} language partner. "
                    f"Reply naturally in {target_language} to this corrected sentence:\n{corrected_text}\n"
                    f"Give only one short text paragraph reply."
                )

                with st.spinner("🤖 PolyglotPal is thinking..."):
                    response = model.generate_content(
                        prompt,
                        generation_config=genai.types.GenerationConfig(
                            temperature=0.5,
                            max_output_tokens=150,
                        ),
                    )

                ai_reply = get_gemini_text(response)

                # If Gemini fails, fall back to corrected sentence
                if "could not generate" in ai_reply or "No response" in ai_reply:
                    ai_reply = f"The correct form is: {corrected_text}"

                # 3️⃣ Translation
                translation = None
                if show_translation and target_language != "English":
                    translation = translate_text(ai_reply, "English")

                # 4️⃣ Display Chat
                st.markdown("##### 👩‍🎓 You:")
                st.markdown(f"<div class='chat-bubble-user'>{user_input}</div>", unsafe_allow_html=True)
                st.markdown("##### 🤖 PolyglotPal:")
                st.markdown(f"<div class='chat-bubble-ai'>{ai_reply}</div>", unsafe_allow_html=True)
                if translation:
                    st.caption(f"💬 English translation: {translation}")

                # 5️⃣ AI Voice Output (in target language)
                try:
                    tts_text = ai_reply if ai_reply else corrected_text
                    tts = gTTS(tts_text, lang=tts_lang)
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
                        tts.save(fp.name)
                        st.audio(fp.name, format="audio/mp3")
                except Exception as e:
                    st.warning(f"Voice output unavailable: {e}")

                # 6️⃣ Cultural Tip
                tip_prompt = (
                    f"Give one short cultural communication tip for speaking politely in {target_language}."
                )
                tip_response = model.generate_content(
                    tip_prompt,
                    generation_config=genai.types.GenerationConfig(
                        temperature=0.6,
                        max_output_tokens=60,
                    ),
                )

                tip = get_gemini_text(tip_response)

                with col2:
                    st.subheader("✏️ Feedback & Tips")
                    st.markdown(
                        f"<div class='feedback-box'><b>Grammar Feedback:</b><br>{feedback}</div>",
                        unsafe_allow_html=True,
                    )
                    st.markdown(
                        f"<div class='feedback-box'><b>Cultural Tip:</b><br>{tip}</div>",
                        unsafe_allow_html=True,
                    )

            except Exception as e:
                st.error(f"An error occurred: {e}")
