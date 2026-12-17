# import os
# from dotenv import load_dotenv
# from google import genai
#
# # Load API keys from .env
# load_dotenv()
#
# gemini_key = os.getenv("GEMINI_API_KEY")
#
# if not gemini_key:
#     print("Gemini API key is missing.")
# else:
#     try:
#         client = genai.Client(api_key=gemini_key)
#         response = client.interactions.create(
#             model="gemini-3.8-flash",
#             input="Introduce yourself as a friendly medical appointment assistant."
#         )
#         print("Gemini API connected successfully!")
#         print("AI Response:", response.output_text)
#
#     except Exception as error:
#         print("Gemini API error:", error)
# All above code are used for the test of gemini connection and introduction


# elevenlabs_key = os.getenv("ELEVENLABS_API_KEY")
#
# if gemini_key and elevenlabs_key:
#     print("Gemini API key: found")
#     print("Elevenlabs API key: found")
# else:
#     print("API keys missing.Please check your.env file.")


import os
import pyaudio
import wave
from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs

# from openai.types.audio import transcription

load_dotenv()

client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY")
                    )
# Change this filename to match your recording
# AUDIO_FILE = "microphone_test.wav"
#
# try:
#     with (open(AUDIO_FILE, "rb") as audio_file):
#         transcription = client.speech_to_text.convert(
#             file=audio_file, model_id="scribe_v3")
#
#     print("\nSpeech recognized successfully!")
#     print("Detected language", transcription.language_code)
#     print("Your words:", transcription.text)
#
# except FileNotFoundError:
#     print("Audio file not found. Check its filename and location")
# except Exception as error:
#     print("Speech recognition error:", error)

audio = pyaudio.PyAudio()

MIC_INDEX = 1
CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000
RECORD_SECONDS = 5

stream = audio.open(
    format=FORMAT,
    channels=CHANNELS,
    rate=RATE,
    input=True,
    input_device_index=MIC_INDEX,
    frames_per_buffer=CHUNK
)

print("Speak now! Recording for 5 seconds...")

frames = []

for _ in range(0, int(RATE / CHUNK * RECORD_SECONDS)):
    data = stream.read(CHUNK, exception_on_overflow=False)
    frames.append(data)

print("Recording completed!")

stream.stop_stream()
stream.close()
audio.terminate()

with wave.open("microphone_test.wav", "wb") as wav:
    wav.setnchannels(CHANNELS)
    wav.setsampwidth(audio.get_sample_size(FORMAT))
    wav.setframerate(RATE)
    wav.writeframes(b"".join(frames))

print("Audio saved as microphone_test.wav")

try:
    with open("microphone_test.wav", "rb") as audio_file:
        transcription_result = client.speech_to_text.convert(file=audio_file, model_id="scribe_v3")
        print("\nSpeech recognised successfully!")
        print("Detected language:",
              transcription_result.language_code)
        print("Your words:", transcription_result.text)
except Exception as error:
    print("Speech reconginition error:", error)

# api_key = os.getenv("ELEVENLABS_API_KEY")
#
# client = ElevenLabs(api_key=api_key)
#
# text = """
# Hello! Welcome to MediVoice AI.
# नमस्ते! MediVoice AI में आपका स्वागत है।
# How can I help you book a doctor's appointment?
# """
#
# audio = client.text_to_speech.convert(
#     text=text,
#     voice_id="JBFqnCBsd6RMkjVDRZzb",
#     model_id="eleven_multilingual_v2",
#     output_format="mp3_44100_128"
# )
#
# with open("output.mp3", "wb") as file:
#     for chunk in audio:
#         file.write(chunk)
#
# print("ElevenLabs speech generated successfully!")
# print("Open output.mp3 to listen.")
