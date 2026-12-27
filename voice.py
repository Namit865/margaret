"""Margaret's ears and her voice."""
import json
import os

import requests
from dotenv import load_dotenv

load_dotenv()
assembly_key = os.environ.get("ASSEMBLY_API_KEY", "").strip()
cartesia_key = os.environ.get("CARTESIA_API_KEY", "").strip()

web = requests.Session()  # keeps the connection open, so the next line is faster

MARGARET = "8634bd27-0acf-4056-b014-4fea0385ed9e"  # Suzanne, an older Australian woman
GUIDE = "49743b08-0f5d-4741-839c-b12933853780"  # Cooper, a man, so the stop message never sounds like Margaret

# Who speaks, with which feeling, and how fast (1 is normal)
VOICES = {
    "upset" : (MARGARET, "sad", 0.85),
    "careful" : (MARGARET, "hesitant", 0.85),
    "relaxed" : (MARGARET, "content", 0.85),
    "guide" : (GUIDE, "calm", 0.95),
}

def listen(sound, kind):
    """A recording goes in, the student's words come out."""
    settings = {"language_codes" : ["en"], "keyterms_prompt" : ["Margaret", "Frank", "Biscuit"]}
    response = web.post(
        "https://sync.eu.assemblyai.com/v1/transcribe",
        headers = {"Authorization" : assembly_key, "X-AAI-Model" : "universal-3-6-pro"},
        files = [
            ("config", (None, json.dumps(settings), "application/json")),
            ("audio", ("line", sound, kind)),
        ],
        timeout = 10,
    )
    response.raise_for_status()  # makes a Python error if the service says no
    return response.json()["text"].strip()

def speak(text, feeling):
    """Words go in, her voice comes out."""
    voice, emotion, speed = VOICES[feeling]
    order = {
        "model_id" : "sonic-3.6",
        "transcript" : text,
        "voice" : voice,
        "language" : "en-AU",
        "generation_config" : {"emotion" : emotion, "speed" : speed},
        "output_format" : {"container" : "mp3", "sample_rate" : 44100, "bit_rate" : 128000},
    }
    headers = {"Authorization" : "Bearer " + cartesia_key, "Cartesia-Version" : "2026-08-14"}
    response = web.post("https://api.cartesia.ai/tts/bytes", json = order, headers = headers, timeout = 10)
    response.raise_for_status()
    return response.content
