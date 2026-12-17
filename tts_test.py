import os
from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs

# Load API key from .env
load_dotenv()

client = ElevenLabs(
    api_key=os.getenv("ELEVENLABS_API_KEY")
)

# Text that MediVoice AI will speak
text = """
Hello! Welcome to MediVoice AI.
नमस्ते! MediVoice AI में आपका स्वागत है।
How can I help you book a doctor's appointment?
"""

try:
    audio = client.text_to_speech.convert(
        text=text,
        voice_id="JBFqnCBsd6RMkjVDRZzb",
        model_id="eleven_multilingual_v2",
        output_format="mp3_44100_128"
    )

    # Save generated speech
    with open("medivoice_response.mp3", "wb") as file:
        for chunk in audio:
            file.write(chunk)

    print("ElevenLabs TTS generated successfully!")
    print("Audio saved as medivoice_response.mp3")

except Exception as error:
    print("TTS error:", error)