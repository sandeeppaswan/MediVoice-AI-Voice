import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

gemini_key = os.getenv("GEMINI_API_KEY")

if not gemini_key:
    print("Gemini API key is missing.")
else:
    try:
        client = genai.Client(api_key=gemini_key)

        response = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input="Introduce yourself as a friendly medical appointment assistant."
        )

        print("Gemini API connected successfully!")
        print("AI Response:", response.output_text)

    except Exception as error:
        print("Gemini API error:", error)
