
import json
import os
import time
import random
import urllib.request
import urllib.error

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = "openai/gpt-oss-120b"

MAX_ATTEMPTS = 3
TIMEOUT = 300

if not API_KEY:
    raise RuntimeError("Chybi GROQ_API_KEY.")

genres = [
    "Sci-fi",
    "Horor",
    "Fantasy",
    "Dobrodruzstvi",
    "Mysteriozni",
    "Akcni",
    "Komediální",
    "Postapokalypticky",
    "Cyberpunk"
]

genre = random.choice(genres)

url = "https://api.groq.com/openai/v1/chat/completions"

prompt = f"""
Vytvor originalni animovany pribeh v cestine.
Zanr: {genre}.
Delka videa: 30 az 60 sekund.

Hlavni hrdina se jmenuje Alex.
Ma cerne rozcuchane vlasy, modre oci,
tmavomodrou bundu se sviticimi modrymi prvky,
cerne rukavice a futuristicky mec.

Pribeh musi mit poutavy zacatek,
napeti, originalni zapletku a konec.

Vrat pouze JSON s klici:
title, narration, action.
Vsechny tri hodnoty musi byt text.
"""

payload = {
    "model": MODEL,
    "messages": [
        {
            "role": "system",
            "content": "Jsi profesionalni scenarista animovanych filmu. Vracej pouze platny JSON."
        },
        {
            "role": "user",
            "content": prompt
        }
    ],
    "response_format": {
        "type": "json_object"
    },
    "max_completion_tokens": 4096
}

req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}",
"User-Agent": "ai-3d-stories/1.0",
    },
    method="POST"
)

for attempt in range(1, MAX_ATTEMPTS + 1):
    try:
        print(f"Pokus {attempt}/{MAX_ATTEMPTS}")
        print(f"Model: {MODEL}")
        print(f"Zanr: {genre}")

        with urllib.request.urlopen(
            req, timeout=TIMEOUT
        ) as response:
            result = json.loads(response.read())

        text = result["choices"][0]["message"]["content"]
        story = json.loads(text)

        if not isinstance(story, dict):
            raise ValueError("Neplatny format.")

        for key in ["title", "narration", "action"]:
            if not isinstance(story.get(key), str) or not story[key].strip():
                raise ValueError(f"Chybi hodnota: {key}")

        with open("story.json", "w", encoding="utf-8") as file:
            json.dump(story, file, ensure_ascii=False, indent=2)

        print("Pribeh uspesne vytvoren:", story["title"])
        break

    except urllib.error.HTTPError as error:
        print(f"HTTP chyba: {error.code}")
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
