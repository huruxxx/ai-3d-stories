
import json
import os
import urllib.request

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

story = {
    "title": "Alex a ztracený klíč",
    "narration": "Alex našel záhadný klíč. Rozhodl se zjistit, komu patří. Za rohem objevil starou truhlu. Klíč do ní přesně zapadl a uvnitř se ukrývala mapa k dalšímu dobrodružství.",
    "action": "Alex jde dopředu a hledá klíč."
}

if API_KEY:
    url = (
        "https://generativelanguage.googleapis.com/v1beta/"
        f"models/{MODEL}:generateContent"
    )
    payload = {
        "contents": [{
            "parts": [{
                "text": """
Vytvoř krátký originální příběh v češtině pro 3D animaci.
Hrdina Alex má modré oblečení.
Vrať pouze JSON s klíči title, narration a action.
"""
            }]
        }],
        "generationConfig": {
            "responseMimeType": "application/json"
        }
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": API_KEY
        },
        method="POST"
    )

    with urllib.request.urlopen(req, timeout=300) as response:
        result = json.loads(response.read())

    text = result["candidates"][0]["content"]["parts"][0]["text"]
    story = json.loads(text)

with open("story.json", "w", encoding="utf-8") as file:
    json.dump(story, file, ensure_ascii=False, indent=2)

print("Příběh připraven:", story["title"])
