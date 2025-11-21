import re
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("models/gemini-2.0-flash")


def clean_text(text: str):
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'\S+@\S+', '', text)
    return text.strip()


def classify_spam(text: str):
    prompt = f"""
    You are a strict classifier.
    Respond ONLY using pure JSON in lowercase:
    {{"spam": true}}
    or
    {{"spam": false}}

    Classify the following WhatsApp message:
    "{text}"

    Do not add explanations, notes, formatting, or additional text.
    """

    try:
        res = model.generate_content(prompt)
        import json
        
        cleaned = res.text.strip().replace("```json", "").replace("```", "")
        data = json.loads(cleaned)

        return data["spam"]

    except Exception as e:
        print("JSON Parse Error:", e)
        print("Raw LLM response:", res.text)
        return False


def generate_reply(text: str):
    prompt = f"""
    You are a helpful WhatsApp assistant. Reply naturally:

    User: {text}
    Assistant:
    """
    r = model.generate_content(prompt)
    return r.text
