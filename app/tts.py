
import os
from pathlib import Path
from dotenv import load_dotenv
from vakyamai import VakyamAI

load_dotenv()

api_key = os.getenv("VAKYAM_API_KEY")

if not api_key:
    raise ValueError("Vakyam API key missing in .env")

client = VakyamAI()


def generate_speech(text: str) -> str:
    output_dir = Path("audio")
    output_dir.mkdir(exist_ok=True)

    response = client.tts.generate(
        text=text,
        model_id="raaga-v1",
        voice="Archana",
        language="ta-IN",
        output_format="mp3",
        sample_rate=24000,
        speed=1.0
    )

    output_path = output_dir / "response.mp3"
    response.save(str(output_path))

    return str(output_path)
