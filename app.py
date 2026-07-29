import io
import os
import random
import tempfile

import streamlit as st
import speech_recognition as sr
from gtts import gTTS
from huggingface_hub import InferenceClient
from PIL import Image

st.set_page_config(page_title="AI Multi-Tool Chatbot", page_icon="🤖", layout="centered")

st.title("🤖 AI Multi-Tool Chatbot")
st.caption("Text-to-speech • Speech-to-text • Image generation • Text prediction • Chatbot")

# ---------- Text to Speech ----------
st.header("🔊 Text to Speech")
tts_text = st.text_area("Enter text to convert to speech", key="tts_text")

if st.button("Generate Speech", key="tts_button"):
    if not tts_text.strip():
        st.warning("Please enter some text.")
    else:
        try:
            audio_buffer = io.BytesIO()
            gTTS(text=tts_text.strip(), lang="en").write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            st.audio(audio_buffer, format="audio/mp3")
            st.success("Speech generated successfully!")
        except Exception as e:
            st.error(f"Text-to-speech failed: {e}")

st.divider()

# ---------- Speech to Text ----------
st.header("🎤 Speech to Text")
st.write("Record your voice using the microphone button below.")

audio_value = st.audio_input("Record your voice", key="speech_input")

if audio_value is not None:
    if st.button("Convert Speech to Text", key="stt_button"):
        try:
            recognizer = sr.Recognizer()
            with sr.AudioFile(io.BytesIO(audio_value.getvalue())) as source:
                audio = recognizer.record(source)
            text = recognizer.recognize_google(audio)
            st.success("Speech recognized!")
            st.write("**You said:**", text)
        except sr.UnknownValueError:
            st.error("Sorry, I could not understand your speech.")
        except sr.RequestError:
            st.error("Speech recognition service is unavailable.")
        except Exception as e:
            st.error(f"Speech-to-text failed: {e}")

st.divider()

# ---------- Image Generation ----------
st.header("🎨 AI Image Generation")
prompt = st.text_input("Describe the image you want", placeholder="A futuristic city in space")

hf_token = st.text_input(
    "Hugging Face API token",
    type="password",
    help="You can also store this as HF_TOKEN in Streamlit Secrets."
)

if st.button("Generate Image", key="image_button"):
    if not prompt.strip():
        st.warning("Please describe the image first.")
    else:
        token = hf_token.strip() or os.getenv("HF_TOKEN")
        if not token:
            try:
                token = st.secrets["HF_TOKEN"]
            except Exception:
                token = None

        if not token:
            st.error("Please enter a Hugging Face API token or add HF_TOKEN to Streamlit Secrets.")
        else:
            try:
                with st.spinner("Generating image... Please wait."):
                    client = InferenceClient(
                        provider="fal-ai",
                        api_key=token
                    )
                    image = client.text_to_image(
                        prompt=prompt.strip(),
                        model="krea/Krea-2-Turbo"
                    )
                st.image(image, caption="Generated Image", use_container_width=True)
                buf = io.BytesIO()
                image.save(buf, format="PNG")
                st.download_button(
                    "Download Image",
                    data=buf.getvalue(),
                    file_name="generated_image.png",
                    mime="image/png"
                )
            except Exception as e:
                st.error(f"Image generation failed: {e}")

st.divider()

# ---------- Text Prediction ----------
st.header("✍️ Text Prediction")
prediction_text = st.text_input(
    "Enter a sentence",
    placeholder="Machine learning..."
)

predictions = {
    "machine learning": [
        "is an important part of artificial intelligence.",
        "helps computers learn from data.",
        "is used in many real-world applications."
    ],
    "artificial intelligence": [
        "is changing the world.",
        "is used in many industries.",
        "allows computers to perform intelligent tasks."
    ],
    "python is": [
        "a popular programming language.",
        "easy to learn.",
        "widely used in artificial intelligence."
    ],
    "data science": [
        "is useful for analyzing large datasets.",
        "combines statistics and programming.",
        "helps organizations make better decisions."
    ],
    "chatbot": [
        "can communicate with users.",
        "can answer questions.",
        "is an example of artificial intelligence."
    ]
}

if st.button("Predict Text", key="prediction_button"):
    text = prediction_text.lower().strip()
    if not text:
        st.warning("Please enter some text.")
    else:
        matches = []
        for phrase, options in predictions.items():
            if phrase in text:
                matches.append(f"{text} {random.choice(options)}")
        if matches:
            st.success("Predicted text:")
            st.write(matches[0])
        else:
            st.info("No matching prediction rule was found.")

st.divider()

# ---------- Chatbot ----------
st.header("💬 Chat with Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

user_input = st.chat_input("Type your message...")

def chatbot_reply(text):
    text = text.lower().strip()

    if "hello" in text or "hi" in text:
        return "Hello! How can I help you?"
    elif "your name" in text:
        return "I am your AI Multi-Tool Chatbot."
    elif "how are you" in text:
        return "I am doing great! Thanks for asking."
    elif "python" in text:
        return "Python is a popular programming language used in AI and data science."
    elif "machine learning" in text:
        return "Machine learning allows computers to learn patterns from data."
    elif "artificial intelligence" in text or text == "ai":
        return "Artificial Intelligence enables computers to perform intelligent tasks."
    elif "thank" in text:
        return "You're welcome!"
    elif "help" in text:
        return "I can help you with Python, AI, machine learning and more."
    elif text == "bye":
        return "Goodbye! 👋"
    return "That's interesting! Tell me more."

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    reply = chatbot_reply(user_input)
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()

if st.button("Clear Chat", key="clear_chat"):
    st.session_state.messages = []
    st.rerun()
