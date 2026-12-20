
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
    "Mystery",
    "Akcni",
    "Komedie",
    "Postapokalypticky",
    "Cyberpunk",
    "Drama",
    "Thriller",
    "Survival",
    "Steampunk",
    "Superhrdinsky",
    "Vesmirne dobrodruzstvi"
]

styles = [
    "Cinematic realistic 3D",
    "Stylized 3D animation",
    "Dark cinematic animation",
    "Comic book 3D animation",
    "Anime inspired 3D",
    "Photorealistic CGI",
    "Stop motion inspired 3D",
    "Cel shaded animation",
    "Unreal Engine cinematic",
    "Hand painted 3D animation"
]

genre = random.choice(genres)
style = random.choice(styles)

character = (
    "Alex, messy black hair, blue eyes, "
    "dark blue jacket with glowing blue elements, "
    "black gloves and futuristic sword. "
    "Maintain identical character appearance."
)

url = "https://api.groq.com/openai/v1/chat/completions"

prompt = f"""
Jsi profesionalni filmovy scenarista a reziser.

Vytvor originalni animovany kratky film.

Zanr: {genre}
Vizualni styl: {style}
Hlavni postava: {character}

PRAVIDLA:

- Celkova delka filmu 30 az 60 sekund.
- Vytvor 6 az 10 filmovych scen.
- Kazda scena musi mit delku 4 az 8 sekund.
- Pribeh musi mit poutavy zacatek.
- Vytvor napeti, originalni zapletku a konec.
- Dabing musi byt v cestine.
- Text dabingu musi odpovidat delce sceny.
- Obrazove a animacni prompty pis anglicky.
- Format obrazu vertikalni 9:16.
- Zachovej stejny vzhled Alexe ve vsech scenach.
- Zachovej kontinuitu prostredi a predmetu.
- Popisuj pohyb postav a kamery.
- Nevkladej titulky do obrazovych promptu.

Vrat pouze platny JSON v teto strukture:

{{
    "title": "Nazev filmu",
    "genre": "{genre}",
    "style": "{style}",
    "character": "{character}",
    "aspect_ratio": "9:16",
    "duration": 40,
    "narration": "Kompletni cesky dabing",
    "action": "Celkovy popis deje",
    "music_prompt": "English music description",
    "scenes": [
        {{
            "id": 1,
            "duration": 5,
            "narration": "Cesky dabing sceny",
            "image_prompt": "Detailed English image prompt",
            "negative_prompt": "blurry, distorted, watermark, text",
            "animation_prompt": "Detailed English motion prompt",
            "camera": "English camera movement",
            "lighting": "English lighting description",
            "sound_effects": "English sound effects",
            "transition": "cut"
        }}
    ]
}}

Vytvor vsechny sceny.
Kazda scena musi navazovat na predchozi.
"""

payload = {
    "model": MODEL,
    "messages": [
        {
            "role": "system",
            "content": (
                "Jsi profesionalni reziser animovanych filmu. "
                "Vracej pouze platny JSON."
            )
        },
        {
            "role": "user",
            "content": prompt
        }
    ],
    "response_format": {
        "type": "json_object"
    },
    "max_completion_tokens": 8192
}

req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}",
        "User-Agent": "ai-3d-stories/1.0"
    },
    method="POST"
)

for attempt in range(1, MAX_ATTEMPTS + 1):
    try:
        print(f"Pokus {attempt}/{MAX_ATTEMPTS}")
        print(f"Model: {MODEL}")
        print(f"Zanr: {genre}")
        print(f"Styl: {style}")

        with urllib.request.urlopen(
            req, timeout=TIMEOUT
        ) as response:
            result = json.loads(response.read())

        text = result["choices"][0]["message"]["content"]
        story = json.loads(text)

        if not isinstance(story, dict):
            raise ValueError("Neplatny format pribehu.")

        for key in ["title", "narration", "action"]:
            if not isinstance(story.get(key), str) or not story[key].strip():
                raise ValueError(f"Chybi hodnota: {key}")

        scenes = story.get("scenes")

        if not isinstance(scenes, list):
            raise ValueError("Chybi filmove sceny.")

        if not 6 <= len(scenes) <= 10:
            raise ValueError("Nespravny pocet scen.")

        total_duration = 0

        for index, scene in enumerate(scenes, start=1):
            scene["id"] = index

            duration = scene.get("duration")

            if type(duration) is not int or not 4 <= duration <= 8:
                raise ValueError("Neplatna delka sceny.")

            total_duration += duration

            for key in [
                "narration",
                "image_prompt",
                "negative_prompt",
                "animation_prompt",
                "camera",
                "lighting",
                "sound_effects",
                "transition"
            ]:
                if not isinstance(scene.get(key), str) or not scene[key].strip():
                    raise ValueError(f"Scene chybi: {key}")

        if not 30 <= total_duration <= 60:
            raise ValueError("Neplatna celkova delka filmu.")

        story["duration"] = total_duration
        story["genre"] = genre
        story["style"] = style
        story["character"] = character
        story["aspect_ratio"] = "9:16"
        story["narration"] = " ".join(
            scene["narration"] for scene in scenes
        )

        with open("story.json", "w", encoding="utf-8") as file:
            json.dump(story, file, ensure_ascii=False, indent=2)

        print("Film uspesne pripraven!")
        print("Nazev:", story["title"])
        print("Pocet scen:", len(scenes))
        print("Delka filmu:", total_duration, "sekund")
        break

    except urllib.error.HTTPError as error:
        print(f"HTTP chyba: {error.code}")
        print(
            error.read().decode(
                "utf-8", errors="replace"
            ).replace(API_KEY, "***")
        )

        if error.code not in (400, 408, 429, 500, 502, 503, 504):
            raise

        if attempt == MAX_ATTEMPTS:
            raise

    except (
        TimeoutError,
        urllib.error.URLError,
        ValueError,
        KeyError,
        IndexError,
        TypeError
    ) as error:
        print(f"Chyba: {type(error).__name__}: {error}")

        if attempt == MAX_ATTEMPTS:
            raise

    delay = 30 * attempt
    print(f"Dalsi pokus za {delay} sekund.")
    time.sleep(delay)
