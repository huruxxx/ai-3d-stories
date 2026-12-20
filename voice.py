import asyncio
import json
from pathlib import Path
import edge_tts

VOICE = "cs-CZ-AntoninNeural"
RATE = "-5%"
PITCH = "-5Hz"

async def main():
    with open("story.json", "r", encoding="utf-8") as file:
        story = json.load(file)

    output = Path("audio")
    output.mkdir(exist_ok=True)

    narration = story.get("narration", "")

    if not narration.strip():
        raise ValueError("Chybi text vypraveni.")

    print("Generuji cesky dabing...")

    communicate = edge_tts.Communicate(
        narration,
        VOICE,
        rate=RATE,
        pitch=PITCH
    )

    await communicate.save(str(output / "narration.mp3"))

    for index, scene in enumerate(story.get("scenes", []), 1):
        text = scene.get("narration", "").strip()

        if not text:
            raise ValueError(f"Chybi vypraveni sceny {index}")

        print(f"Generuji dabing sceny {index}")

        communicate = edge_tts.Communicate(
            text,
            VOICE,
            rate=RATE,
            pitch=PITCH
        )

        await communicate.save(
            str(output / f"scene_{index:02d}.mp3")
        )

    print("Cesky dabing uspesne vytvoren.")

if __name__ == "__main__":
    asyncio.run(main())
