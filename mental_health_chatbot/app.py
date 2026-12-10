import os
import re

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from google import genai
from google.genai import types

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
).strip()

app = Flask(__name__)

client = None

if API_KEY and API_KEY != "YOUR_API_KEY":
    client = genai.Client(
        api_key=API_KEY,
        http_options=types.HttpOptions(timeout=30000)
    )
    print("Gemini API connected successfully!")
else:
    print("WARNING: Gemini API key is missing.")


SYSTEM_PROMPT = """
You are MindCare, a supportive AI mental wellness chatbot.

Your personality:
- Friendly, caring and supportive.
- Speak in simple English.
- Keep responses short and meaningful.
- Never judge the user.
- Listen carefully and acknowledge feelings.
- Ask gentle follow-up questions.
- Suggest breathing exercises, journaling and relaxation.

Safety rules:
- You are an AI, not a doctor or therapist.
- Never diagnose mental health conditions.
- Never prescribe medicines.
- Never encourage self-harm or suicide.
- Never promise complete confidentiality.
- If someone expresses suicidal thoughts,
  encourage immediate human support.
- For users in India, share Tele-MANAS 14416
  and emergency number 112.
- Do not pretend to replace professional care.

For unrelated questions, gently redirect the conversation
towards emotional wellbeing.
"""


CRISIS_PATTERNS = [
    r"suicid",
    r"kill(ing)? myself",
    r"want to die",
    r"wanna die",
    r"end my life",
    r"no reason to live",
    r"self[ -]?harm",
    r"hurt myself",
    r"cut myself",
    r"overdose",
    r"saaganum",
]


CRISIS_REPLY = """
I'm really sorry you're going through this.
You deserve support, and you don't have to face this alone.

Please contact someone you trust and ask them to stay with you.

In India:
Tele-MANAS: 14416
Emergency: 112

If you are in immediate danger, contact emergency services now.

Are you somewhere safe right now?
"""


ERROR_REPLY = (
    "I'm having trouble connecting right now. "
    "Please try again in a moment."
)


def is_crisis(message):
    message = message.lower()

    return any(
        re.search(pattern, message)
        for pattern in CRISIS_PATTERNS
    )


def build_conversation(history, message):

    contents = []

    if isinstance(history, list):

        for item in history[-10:]:

            if not isinstance(item, dict):
                continue

            role = item.get("role")
            text = item.get("text")

            if role in ("user", "model") and isinstance(text, str):
                if text.strip():
                    contents.append({
                        "role": role,
                        "parts": [{"text": text[:2000]}]
                    })

    contents.append({
        "role": "user",
        "parts": [{"text": message}]
    })

    return contents


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({
            "reply": "Please type a message first."
        }), 400

    if len(message) > 2000:
        return jsonify({
            "reply": "Please send a shorter message."
        }), 400

    if is_crisis(message):
        return jsonify({
            "reply": CRISIS_REPLY
        })

    if client is None:
        return jsonify({
            "reply": ERROR_REPLY
        }), 500

    try:

        response = client.models.generate_content(

            model=MODEL_NAME,

            contents=build_conversation(
                data.get("history"),
                message
            ),

            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT
            )
        )

        reply = (response.text or "").strip()

        if not reply:
            reply = "I'm listening. Would you like to tell me more?"

        return jsonify({
            "reply": reply
        })

    except Exception as error:

        print(
            "GEMINI ERROR:",
            type(error).__name__,
            str(error)
        )

        return jsonify({
            "reply": ERROR_REPLY
        }), 500


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )