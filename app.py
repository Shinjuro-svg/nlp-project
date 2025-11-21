from fastapi import FastAPI, Request
import httpx
import os
from dotenv import load_dotenv

from processor import clean_text, classify_spam, generate_reply
from logger import log_to_csv

load_dotenv()

app = FastAPI()

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
META_TOKEN = os.getenv("META_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")


@app.get("/webhook")
async def verify(token: str = None, challenge: str = None, mode: str = None):
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return int(challenge)
    return "Verification failed"


@app.post("/webhook")
async def receive_message(request: Request):
    data = await request.json()

    try:
        entry = data["entry"][0]["changes"][0]["value"]
        messages = entry.get("messages")

        if messages:
            msg = messages[0]
            from_number = msg["from"]
            text = msg["text"]["body"]

            cleaned = clean_text(text)

            spam = classify_spam(cleaned)
            if spam:
                log_to_csv(text, "Skipped (spam)", True)
                return {"status": "spam_skipped"}

            reply = generate_reply(cleaned)

            await send_whatsapp_message(from_number, reply)

            log_to_csv(text, reply, False)

    except Exception as e:
        print("Error:", e)

    return {"status": "success"}


async def send_whatsapp_message(to, text):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {META_TOKEN}"}
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "text": {"body": text}
    }
    async with httpx.AsyncClient() as client:
        await client.post(url, json=payload, headers=headers)