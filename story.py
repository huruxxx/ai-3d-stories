
import json
import os
import time
import urllib.request
import urllib.error

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

MAX_ATTEMPTS = 3
TIMEOUT = 300

if not API_KEY:
    raise RuntimeError("Chybi GEMINI_API_KEY.")

url = (
    "https://generativelanguage.googleapis.com/v1beta/"
    f"models/{MODEL}:generateContent"
)

payload = {
    "contents": [{
        "parts": [{
            "text": """
Vytvor kratky originalni pribeh v cestine pro 3D animaci.
Hlavni hrdina se jmenuje Alex.
Ma cerne vlasy, modre oci a tmavomodre obleceni
se sviticimi modrymi prvky.

Pribeh musi mit zacatek, napeti a konec.
Vrat pouze platny JSON s klici:
title, narration, action.
"""
        }]
    }],
    "generationConfig": {
        "responseMimeType": "application/json"
    }
}

req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "x-goog-api-key": API_KEY
    },
    method="POST"
)

for attempt in range(1, MAX_ATTEMPTS + 1):
    try:
        print(f"Pokus {attempt}/{MAX_ATTEMPTS}")

        with urllib.request.urlopen(
            req, timeout=TIMEOUT
        ) as response:
            result = json.loads(response.read())

        text = result["candidates"][0]["content"]["parts"][0]["text"]
        story = json.loads(text)

        if not isinstance(story, dict):
            raise ValueError("Neplatny format pribehu.")

        for key in ["title", "narration", "action"]:
            if not isinstance(story.get(key), str) or not story[key].strip():
                raise ValueError(f"Chybi platna hodnota: {key}")

        with open("story.json", "w", encoding="utf-8") as file:
            json.dump(story, file, ensure_ascii=False, indent=2)

        print("Pribeh uspesne vytvoren:", story["title"])
        break

    except urllib.error.HTTPError as error:
       
        print(error.read().decode("utf-8", errors="replace").replace(API_KEY, "***"))

        if error.code not in (408, 429, 500, 502, 503, 504):
            raise

        if attempt == MAX_ATTEMPTS:
            raise

    except (TimeoutError, urllib.error.URLError,
            ValueError, KeyError, IndexError, TypeError) as error:
        print(f"Chyba: {type(error).__name__}")

        if attempt == MAX_ATTEMPTS:
            raise

    delay = 30 * attempt
    print(f"Dalsi pokus za {delay} sekund.")
    time.sleep(delay)
