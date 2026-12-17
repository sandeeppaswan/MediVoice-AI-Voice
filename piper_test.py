from piper import PiperVoice
import wave

# Load English voice
english_voice = PiperVoice.load("en_US-lessac-medium.onnx")

# Load Hindi voice
hindi_voice = PiperVoice.load("hi_IN-pratham-medium.onnx")

# Generate English speech
with wave.open("english_test.wav", "wb") as wav_file:
    english_voice.synthesize_wav(
        "Hello! Welcome to MediVoice AI. How can I help you?",
        wav_file
    )

# Generate Hindi speech
with wave.open("hindi_test.wav", "wb") as wav_file:
    hindi_voice.synthesize_wav(
        "नमस्ते! मेडिवॉइस एआई में आपका स्वागत है। मैं आपकी क्या मदद कर सकता हूँ?",
        wav_file
    )

print("English and Hindi audio files created successfully!")