"""Backend server 1 of Mini Project 4: Digi Vincent, running on the laptop.

The Flutter app (same Wi-Fi) sends requests to http://<laptop-ip>:5000

    POST /api/chat            {"messages": [{"role": "user", "content": "..."}]} -> {"reply": "..."}
    POST /api/generate-image  {"prompt": "..."} -> {"image": "data:image/png;base64,...", ...}
    GET  /api/health          -> models and device
    GET  /                    the Mini Project 3 web page (still works in the browser)

    python app.py
"""

import os
import socket
import time

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from models import DEVICE, ChatBot, ImageGenerator, SpeechToText

PORT = int(os.environ.get("PORT", "5000"))
LOAD_WHISPER = os.environ.get("LOAD_WHISPER", "0") == "1"  # the phone does speech-to-text

app = Flask(__name__)

print(f"Loading models on {DEVICE} ...")
start = time.time()
chatbot = ChatBot()
image_generator = ImageGenerator()
speech_to_text = SpeechToText() if LOAD_WHISPER else None
print(f"Models loaded in {time.time() - start:.0f} s")


@app.errorhandler(ValueError)
def handle_value_error(e):
    return jsonify({"error": str(e)}), 400


@app.errorhandler(HTTPException)
def handle_http_error(e):
    return jsonify({"error": e.description}), e.code


@app.after_request
def log_request(response):
    print(f"{request.remote_addr} {request.method} {request.path} -> {response.status_code}")
    return response


def read_json():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object")
    return data


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "device": DEVICE, "chat": ChatBot.MODEL,
                    "image": ImageGenerator.MODEL, "whisper": LOAD_WHISPER})  # fmt: skip


@app.post("/api/transcribe")
def transcribe():
    """Only for the Mini Project 3 web page (LOAD_WHISPER=1)."""
    if speech_to_text is None:
        raise ValueError("Whisper is not loaded; start with LOAD_WHISPER=1")
    audio = request.files.get("audio")
    if audio is None:
        raise ValueError("No audio file in the request")
    return jsonify({"text": speech_to_text.transcribe(audio.read())})


@app.post("/api/chat")
def chat():
    """Chat history -> Digi Vincent's reply."""
    messages = read_json().get("messages")
    if not messages or not all(
        isinstance(m, dict)
        and m.get("role") in ("user", "assistant")
        and isinstance(m.get("content"), str)
        for m in messages
    ):
        raise ValueError("'messages' must be a list of {role, content} objects")
    started = time.time()
    reply = chatbot.reply(messages)
    seconds = time.time() - started
    print(f"  chat: {messages[-1]['content'][:60]!r} -> {reply[:60]!r} ({seconds:.1f} s)")
    return jsonify({"reply": reply})


@app.post("/api/generate-image")
def generate_image():
    """Text prompt -> generated 512x512 image."""
    prompt = str(read_json().get("prompt", "")).strip()
    if not prompt:
        raise ValueError("Please write a prompt first")
    started = time.time()
    image = image_generator.generate(prompt)
    seconds = round(time.time() - started, 2)
    print(f"  paint: {prompt[:60]!r} ({seconds} s)")
    return jsonify({"image": image, "seconds": seconds, "width": 512, "height": 512})


def lan_ip() -> str:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


if __name__ == "__main__":
    print("=" * 60)
    print(f" Write this address into the phone app:  http://{lan_ip()}:{PORT}")
    print("=" * 60)
    # 0.0.0.0: reachable from the phone on the same Wi-Fi; no reloader (models load once)
    app.run(host="0.0.0.0", port=PORT, debug=False, use_reloader=False, threaded=True)
