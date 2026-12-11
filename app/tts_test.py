
from dotenv import load_dotenv
from vakyamai import VakyamAI
import os

load_dotenv()

if not os.getenv("VAKYAM_API_KEY"):
    raise ValueError("Vakyam API key missing in .env")

client = VakyamAI()

response = client.tts.generate(
    text="வணக்கம்! வெலம்மாள் பொறியியல் கல்லூரிக்கு உங்களை அன்புடன் வரவேற்கிறோம். உங்களுக்கு அட்மிஷன் பற்றி என்ன தகவல் வேண்டும்?",
    model_id="raaga-v1",
    voice="Archana",
    language="ta-IN",
    output_format="mp3",
    sample_rate=24000,
    speed=1.0
)

response.save("audio/vakyam_test.mp3")

print("Audio generated successfully!")
print("Duration:", response.duration_seconds, "seconds")
print("Characters used:", response.characters_used)
