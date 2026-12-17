# Digi Vincent – Backend server 1 (laptop)

Mini Project 4, EE 471. The Flask server that runs **on the laptop GPU** and answers the
Flutter app over the local Wi-Fi (`http://192.168.x.x:5000`). It grew out of the
Mini Project 3 web app (DreamCanvas); the web page still works at `/`.

| Part | Model | Class (`models.py`) |
|---|---|---|
| Text generation (chatbot "Digi Vincent", speaks as Vincent van Gogh) | `HuggingFaceTB/SmolLM2-360M-Instruct` | `ChatBot` |
| Text-to-image | `stabilityai/sd-turbo` (Stable Diffusion, 1 step, 512×512) | `ImageGenerator` |
| Speech-to-text (optional, `LOAD_WHISPER=1`; the phone does it itself) | `openai/whisper-large-v3` | `SpeechToText` |

## API

| Method | URL | Body | Answer |
|---|---|---|---|
| POST | `/api/chat` | `{"messages": [{"role": "user", "content": "..."}]}` | `{"reply": "..."}` |
| POST | `/api/generate-image` | `{"prompt": "..."}` | `{"image": "data:image/png;base64,...", "seconds": 0.4, "width": 512, "height": 512}` |
| GET | `/api/health` | – | device and model names |

## Run

```bat
baslat.bat          (Windows: finds a Python env with torch, installs the rest, starts the server)
```
or `python app.py`. The server listens on `0.0.0.0:5000` and prints the address to type
into the phone app. Phone and laptop must be on the **same network** (Eduroam may block
device-to-device traffic: use a phone hotspot). Allow Python in the Windows firewall
(private network) the first time.
