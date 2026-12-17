import os
import re
from datetime import date

import pyaudio
import wave

import pyttsx3
import requests
from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs
from google import genai
from piper_tts import PiperVoice

# ---------------------------------
# 1. Load API keys
# ---------------------------------

load_dotenv()


def format_phone_number_for_speech(phone_number, language="en"):
    digits = "".join(
        char for char in str(phone_number) if char.isdigit()
    )

    hindi_digits = {
        "0": "शून्य", "1": "एक", "2": "दो",
        "3": "तीन", "4": "चार", "5": "पाँच",
        "6": "छह", "7": "सात", "8": "आठ",
        "9": "नौ"
    }

    english_digits = {
        "0": "zero", "1": "one", "2": "two",
        "3": "three", "4": "four", "5": "five",
        "6": "six", "7": "seven", "8": "eight",
        "9": "nine"
    }

    digit_words = hindi_digits if language == "hi" else english_digits

    return " ".join(digit_words[digit] for digit in digits)


elevenlabs_key = os.getenv("ELEVENLABS_API_KEY")
gemini_key = os.getenv("GEMINI_API_KEY")

if not elevenlabs_key or not gemini_key:
    raise ValueError("API key missing. Check your .env file.")

# Initialize clients
elevenlabs_client = ElevenLabs(api_key=elevenlabs_key)
gemini_client = genai.Client(api_key=gemini_key)

# ---------------------------------
# Faster-Whisper Model
# ---------------------------------

from faster_whisper import WhisperModel

print("\nLoading Faster-Whisper model...")

whisper_model = WhisperModel(
    "small",
    device="cpu",
    compute_type="int8"
)

print("Faster-Whisper model loaded successfully!")

# Load offline English and Hindi voices
english_voice = PiperVoice.load("en_US-lessac-medium.onnx")
hindi_voice = PiperVoice.load("hi_IN-pratham-medium.onnx")

print("English and Hindi Piper voices loaded successfully!")


def hindi_number(minute):
    pass


def convert_hindi_times(text):
    hindi_hours = {
        1: "एक", 2: "दो", 3: "तीन",
        4: "चार", 5: "पाँच", 6: "छह",
        7: "सात", 8: "आठ", 9: "नौ",
        10: "दस", 11: "ग्यारह", 12: "बारह"
    }

    def replace_time(match):
        hour = int(match.group(1))
        minute = int(match.group(2))
        period = (match.group(3) or "").upper()

        # Convert AM/PM time to 12-hour format
        if period == "PM" and hour < 12:
            hour += 12
        elif period == "AM" and hour == 12:
            hour = 0

        hour = hour % 12
        if hour == 0:
            hour = 12

        if minute == 0:
            return hindi_hours[hour] + " बजे"

        if minute == 30:
            if hour == 1:
                return "डेढ़ बजे"
            elif hour == 2:
                return "ढाई बजे"
            else:
                return "साढ़े " + hindi_hours[hour] + " बजे"

        return (
                hindi_hours[hour]
                + " बजकर " + hindi_number(minute)
                + " मिनट"
        )

    return re.sub(
        r'(?<!\d)(\d{1,2}):([0-5]\d)(?::[0-5]\d)?\s*(AM|PM)?\s*(?:बजे)?',
        replace_time,
        text,
        flags=re.IGNORECASE
    )


def speak_text(text, language="en"):
    try:
        text = str(text)

        is_hindi = bool(re.search(r'[\u0900-\u097F]', text))
        speech_language = "hi" if is_hindi else "en"

        # 1. Protect and convert phone numbers digit by digit
        def replace_phone(match):
            return format_phone_number_for_speech(
                match.group(0), speech_language
            )

        text = re.sub(
            r'(?<!\d)\d{10,15}(?!\d)',
            replace_phone,
            text
        )

        # 2. Convert appointment times in Hindi
        if is_hindi:
            text = convert_hindi_times(text)

        # 3. Remove Markdown formatting
        text = re.sub(r"\*{1,3}", "", text)
        text = re.sub(r"_{1,2}", "", text)

        # 4. Expand Dr.
        if is_hindi:
            text = re.sub(r'\bDr\.?\s*', 'डॉक्टर ', text,
                          flags=re.IGNORECASE)
        else:
            text = re.sub(r'\bDr\.?\s*', 'Doctor ', text,
                          flags=re.IGNORECASE)

        text = re.sub(r'\s+', ' ', text).strip()

        print("TEXT BEFORE PIPER:", text)
        print("HINDI DETECTED:", is_hindi)

        voice = hindi_voice if is_hindi else english_voice

        with wave.open("ai_response.wav", "wb") as wav_file:
            voice.synthesize_wav(text, wav_file)

        import winsound
        winsound.PlaySound("ai_response.wav", winsound.SND_FILENAME)

    except Exception as e:
        print("Piper speech error:", e)


# segments, info = whisper_model.transcribe(
#     "microphone_test.wav",
#     beam_size=5
# )
#
# print("\nRecognized speech:")
#
# for segment in segments:
#     print(segment.text)

# ----------------------------------
# Check doctor availability
# ----------------------------------

API_BASE_URL = "http://localhost:8080/api"


def check_doctor_availability(doctor_id, appointment_date):
    try:
        response = requests.get(
            f"{API_BASE_URL}/doctors/{doctor_id}/slots",
            params={"date": appointment_date},
            timeout=10
        )
        response.raise_for_status()

        available_slots = response.json()

        return {
            "success": True,
            "doctor_id": doctor_id,
            "date": appointment_date,
            "available_slots": available_slots
        }

    except requests.exceptions.RequestException as error:

        return {
            "success": False,
            "message": str(error)
        }


def book_appointment(
        doctor_id,
        patient_name,
        phone_number,
        appointment_date,
        appointment_time,
        phone_number_confirmed
):
    try:
        # Prepare booking details
        booking_data = {
            "doctorId": doctor_id,
            "patientName": patient_name,
            "phoneNumber": phone_number,
            "appointmentDate": appointment_date,
            "appointmentTime": appointment_time,
            "phoneNumberConfirmed": phone_number_confirmed
        }

        # Send booking request to Spring Boot
        response = requests.post(
            f"{API_BASE_URL}/appointments",
            json=booking_data,
            timeout=10
        )

        response.raise_for_status()

        return {
            "success": True,
            "appointment": response.json()
        }

    except requests.exceptions.RequestException as error:
        return {
            "success": False,
            "message": str(error)
        }


def cancel_appointment(
        appointment_id,
        phone_number,
        cancellation_confirmed
):
    if not cancellation_confirmed:
        return {
            "success": False,
            "message": "Patient confirmation is required."
        }

    try:
        # Prepare cancellation details
        cancellation_data = {
            "phoneNumber": phone_number,
            "cancellationConfirmed": cancellation_confirmed
        }

        # Send cancellation request to Spring Boot
        response = requests.post(
            f"{API_BASE_URL}/appointments/{appointment_id}/cancel",
            json=cancellation_data,
            timeout=10
        )

        response.raise_for_status()

        return {
            "success": True,
            "appointment": response.json()
        }

    except requests.exceptions.RequestException as error:
        return {
            "success": False,
            "message": str(error)
        }


def reschedule_appointment(
        appointment_id,
        phone_number,
        appointment_date,
        appointment_time,
        reschedule_confirmed
):
    if not reschedule_confirmed:
        return {
            "success": False,
            "message": "Patient confirmation is required."
        }

    url = f"{API_BASE_URL}/appointments/{appointment_id}/reschedule"

    payload = {
        "phoneNumber": phone_number,
        "appointmentDate": appointment_date,
        "appointmentTime": appointment_time,
        "rescheduleConfirmed": True
    }

    try:
        response = requests.put(
            url,
            json=payload,
            timeout=10
        )

        if response.status_code == 200:
            return {
                "success": True,
                "appointment": response.json(),
                "message": "Appointment rescheduled successfully."
            }

        return {
            "success": False,
            "message": response.json().get(
                "message", "Rescheduling failed."
            )
        }

    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "message": f"Server connection error: {str(e)}"
        }


def get_patient_appointments(phone_number):
    try:
        response = requests.get(
            f"{API_BASE_URL}/appointments",
            params={"phoneNumber": phone_number},
            timeout=10
        )

        response.raise_for_status()

        return {
            "success": True,
            "appointments": response.json()
        }

    except requests.exceptions.RequestException as error:
        return {
            "success": False,
            "message": str(error)
        }


# Get all doctors from backend
def get_doctors():
    try:
        response = requests.get(
            f"{API_BASE_URL}/doctors",
            timeout=10
        )
        response.raise_for_status()

        return {
            "success": True,
            "doctors": response.json()
        }

    except requests.exceptions.HTTPError as error:
        return {
            "success": False,
            "status_code": response.status_code,
            "message": response.text
        }


    except requests.exceptions.RequestException as error:
        return {
            "success": False,
            "message": str(error)
        }


# Gemini Tool Definition
availability_tool = {
    "type": "function",
    "name": "check_doctor_availability",
    "description": (
        "Checks available appointment slots for a doctor "
        "on a specific date using the hospital backend."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "doctor_id": {
                "type": "integer",
                "description": "The ID of the doctor."
            },
            "appointment_date": {
                "type": "string",
                "description": "Appointment date in YYYY-MM-DD format."
            }
        },
        "required": ["doctor_id", "appointment_date"]
    }
}

booking_tool = {
    "type": "function",
    "name": "book_appointment",
    "description": (
        "Books an appointment after the patient explicitly confirms "
        "the doctor, date, time, name, and phone number. "
        "The phone number must be verbally confirmed."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "doctor_id": {
                "type": "integer"
            },
            "patient_name": {
                "type": "string"
            },
            "phone_number": {
                "type": "string"
            },
            "appointment_date": {
                "type": "string",
                "description": "Date in YYYY-MM-DD format."
            },
            "appointment_time": {
                "type": "string",
                "description": "Time in HH:MM:SS format."
            },
            "phone_number_confirmed": {
                "type": "boolean"
            }
        },
        "required": [
            "doctor_id",
            "patient_name",
            "phone_number",
            "appointment_date",
            "appointment_time",
            "phone_number_confirmed"
        ]
    }
}

appointments_tool = {
    "type": "function",
    "name": "get_patient_appointments",
    "description": (
        "Retrieves appointments belonging to a patient "
        "using their phone number."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "phone_number": {
                "type": "string",
                "description": "The patient's phone number."
            }
        },
        "required": ["phone_number"]
    }
}

cancellation_tool = {
    "type": "function",
    "name": "cancel_appointment",
    "description": (
        "Cancels a patient's appointment after identifying "
        "the correct appointment and receiving explicit "
        "cancellation confirmation from the patient."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "appointment_id": {
                "type": "integer"
            },
            "phone_number": {
                "type": "string"
            },
            "cancellation_confirmed": {
                "type": "boolean"
            }
        },
        "required": [
            "appointment_id",
            "phone_number",
            "cancellation_confirmed"
        ]
    }
}

reschedule_tool = {
    "type": "function",
    "name": "reschedule_appointment",
    "description": (
        "Reschedules a patient's existing booked appointment "
        "after identifying the correct appointment, checking "
        "available slots, and receiving explicit confirmation "
        "from the patient."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "appointment_id": {
                "type": "integer"
            },
            "phone_number": {
                "type": "string"
            },
            "appointment_date": {
                "type": "string",
                "description": "New date in YYYY-MM-DD format"
            },
            "appointment_time": {
                "type": "string",
                "description": "New time in HH:MM:SS format"
            },
            "reschedule_confirmed": {
                "type": "boolean"
            }
        },
        "required": [
            "appointment_id",
            "phone_number",
            "appointment_date",
            "appointment_time",
            "reschedule_confirmed"
        ]
    }
}

# Gemini Doctor List Tool

doctors_tool = {
    "type": "function",
    "name": "get_doctors",
    "description": ("Retrieves all doctors from the hospital backend,"
                    "including their names,specialties and working hours."
                    ),
    "parameters": {
        "type": "object",
        "properties": {},
        "required": []
    }

}

gemini_tools = [
    doctors_tool, availability_tool, booking_tool, appointments_tool, cancellation_tool, reschedule_tool,
]

#
# # ---------------------------------
# # Test Gemini Doctor List Tool
# # ---------------------------------
#
# print("\nTesting Gemini doctor list function...")
#
# interaction = gemini_client.interactions.create(
#     model="gemini-3.5-flash-lite",
#     input="Find all doctors and show their names and specialties. Use the get_doctors function.",
#     tools=[doctors_tool]
# )
#
# function_results = []
#
# for step in interaction.steps:
#
#     if step.type == "function_call" and step.name == "get_doctors":
#
#         print("\nGemini requested the doctor list.")
#
#         result = get_doctors()
#
#         function_results.append({
#             "type": "function_result",
#             "name": step.name,
#             "call_id": step.id,
#             "result": result
#         })
#
# if function_results:
#
#     final_interaction = gemini_client.interactions.create(
#         model="gemini-3.5-flash-lite",
#         previous_interaction_id=interaction.id,
#         tools=[doctors_tool],
#         input=function_results
#     )
#
#     print("\nGemini's response:")
#     print(final_interaction.output_text)
#
# else:
#     print("Gemini did not request the doctor list.")
#     print(interaction.output_text)
#
# raise SystemExit


# ---------------------------------
# Test Gemini Function Calling
# ---------------------------------
#
# print("\nTesting Gemini function calling...")
#
# interaction = gemini_client.interactions.create(
#     model="gemini-3.5-flash-lite",
#     input=(
#         "Check available appointment slots for doctor ID 1 "
#         "on 2026-12-09. You must use the "
#         "check_doctor_availability function."
#     ),
#     tools=[availability_tool]
# )
#
# function_results = []
#
# for step in interaction.steps:
#
#     if (
#             step.type == "function_call"
#             and step.name == "check_doctor_availability"
#     ):
#
#         print("\nGemini requested the availability function.")
#         print("Arguments:", step.arguments)
#
#         result = check_doctor_availability(
#             doctor_id=step.arguments["doctor_id"],
#             appointment_date=step.arguments["appointment_date"]
#         )
#
#         function_results.append({
#             "type": "function_result",
#             "name": step.name,
#             "call_id": step.id,
#             "result": result
#         })
#
# if function_results:
#
#     final_interaction = gemini_client.interactions.create(
#         model="gemini-3.5-flash-lite",
#         previous_interaction_id=interaction.id,
#         tools=[availability_tool],
#         input=function_results
#     )
#
#     print("\nGemini's final response:")
#     print(final_interaction.output_text)
#
# else:
#     print("Gemini did not request the function.")
#     print(interaction.output_text)
#
# raise SystemExit

# # temporary availability test
# result = check_doctor_availability(1,
#                                    "2026-12-09")
# print("\nAvailability function test:")
# print(result)
# raise SystemExit


# ---------------------------------
# 2. Microphone recording
# ---------------------------------

MIC_INDEX = 1
CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000
RECORD_SECONDS = 10


def record_audio():
    print("\nMediVoice AI is listening...")

    frames = []

    stream = audio.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=RATE,
        input=True,
        input_device_index=MIC_INDEX,
        frames_per_buffer=CHUNK
    )

    for _ in range(int(RATE / CHUNK * RECORD_SECONDS)):
        data = stream.read(CHUNK, exception_on_overflow=False)
        frames.append(data)

    stream.stop_stream()
    stream.close()

    with wave.open("microphone_test.wav", "wb") as wav:
        wav.setnchannels(CHANNELS)
        wav.setsampwidth(audio.get_sample_size(FORMAT))
        wav.setframerate(RATE)
        wav.writeframes(b"".join(frames))

    print("Recording completed!")


audio = pyaudio.PyAudio()

# stream = audio.open(
#     format=FORMAT,
#     channels=CHANNELS,
#     rate=RATE,
#     input=True,
#     input_device_index=MIC_INDEX,
#     frames_per_buffer=CHUNK
# )
#
# print("\nMediVoice AI is listening...")
# frames = []
#
# for _ in range(int(RATE / CHUNK * RECORD_SECONDS)):
#     data = stream.read(CHUNK, exception_on_overflow=False)
#     frames.append(data)
#
# stream.stop_stream()
# stream.close()
#
# with wave.open("microphone_test.wav", "wb") as wav:
#     wav.setnchannels(CHANNELS)
#     wav.setsampwidth(audio.get_sample_size(FORMAT))
#     wav.setframerate(RATE)
#     wav.writeframes(b"".join(frames))
#
# print("Recording completed!")

# ---------------------------------
# 3. Speech-to-Text using ElevenLabs
# ---------------------------------
conversation_history = []
has_greeted = False

while True:
    record_audio()

    print("\nConverting your speech into text using Faster-Whisper...")

    try:
        segments, info = whisper_model.transcribe(
            "microphone_test.wav",
            language=None,
            beam_size=5,
            vad_filter=True
        )

        user_text = " ".join(
            segment.text.strip() for segment in segments
        ).strip()

        if not user_text:
            print("MediVoice AI: Sorry, I could not hear you clearly.")
            continue

        print("You said:", user_text)

        # Detect the caller's latest language
        if re.search(r'[\u0900-\u097F]', user_text):
            caller_language = "Hindi"
        else:
            caller_language = "English"

        print("Detected caller language:", caller_language)

    except Exception as e:
        print("\nSpeech recognition failed:", e)
        print("Please try again.")
        continue

    # -------------------------------------------------------
    # This is used when the elevenLabs credite are available
    # -------------------------------------------------------

    # print("\nConverting your speech into text...")
    #
    # with open("microphone_test.wav", "rb") as audio_file:
    #     transcription = elevenlabs_client.speech_to_text.convert(
    #         file=audio_file,
    #         model_id="scribe_v3"
    #     )
    #
    # user_text = transcription.text
    # print("You said:", user_text)

    clean_text = re.sub(r"\[[^\]]*\]", "", user_text)
    clean_text = re.sub(r"[^\w\s]", "", clean_text).strip().lower()

    exit_words = {"bye", "goodbye", "exit", "quit", "stop"}
    words = clean_text.split()

    if words and all(word in exit_words for word in words):
        print("\nMediVoice AI: Goodbye! Thank you for calling.")
        break

    # Keep your Gemini & TTS response lines indented at this same 4-space level too!

    # ---------------------------------
    # 4. Gemini AI with Backend Tools
    # ---------------------------------

    print("\nGemini is thinking...")

    if not has_greeted:
        greeting_instruction = (
            "This is the first response. Greet the caller with Namaste. "
        )
    else:
        greeting_instruction = (
            "You have already greeted the caller. "
            "Do not say Namaste again. Continue naturally. "
        )

    interaction = gemini_client.interactions.create(
        model="gemini-3.5-flash-lite",
        input=(
                "You are MediVoice AI, a friendly medical appointment assistant.\n"
                f"{greeting_instruction}"
                f"The caller's latest language is {caller_language}.\n"
                "Reply in the same language as the caller.\n"
                "If Hindi, use natural Hindi in Devanagari script.\n"
                "If English, reply in English.\n"
                "Keep doctor names, dates and appointment times accurate.\n"
                "Never switch languages unnecessarily.\n"
                "Language rules:\n"
                "Conversation greeting rules:\n"
                "1. Greet the caller with Namaste only in the first response.\n"
                "2. Never repeat Namaste in subsequent responses.\n"
                "3. Continue the conversation naturally without restarting the greeting.\n"
                "4. Remember the conversation context throughout the call.\n"
                "1. Reply in the same language the caller uses: Hindi or English.\n"
                "2. If the caller speaks Hindi, reply in natural Hindi using Devanagari script.\n"
                "3. If the caller speaks English, reply in English.\n"
                "4. Keep doctor names, appointment dates and times accurate.\n"
                "Doctor speaking rules:\n"
                "1. Never speak Markdown symbols such as asterisks.\n"
                "2. Never say 'Dr' or 'Doc'. Say the complete word 'Doctor' in English.\n"
                "3. In Hindi, say 'डॉक्टर'.\n"
                "4. Introduce doctors naturally using their actual names and specialties.\n"
                "5. Never read formatting symbols aloud.\n"
                f"Today's date is {date.today().isoformat()}.\n"
                "Use this date to understand words like tomorrow and today.\n"
                "Never guess an incomplete or ambiguous date.\n"
                "If the caller says something unclear like '226' or '26', "
                "ask for clarification before checking availability.\n"
                "Never use a date in the past for a new appointment.\n"
                "Always use YYYY-MM-DD format when calling availability tools.\n"
                "Help callers find doctors and check appointment availability.\n"
                "Use get_doctors to retrieve real doctor information.\n"
                "Never invent doctor IDs or specialties.\n"
                "If the caller has not provided a date, ask for one.\n"
                "Use check_doctor_availability to check real available slots.\n"
                "Before booking, always check availability for the exact doctor, date, and time.\n"
                "Only book if the requested time is returned as available.\n"
                "Never book a time that is unavailable.\n"
                "Before booking, collect the patient's full name and phone number.\n"
                "Read the phone number back to the caller and ask them to confirm it.\n"
                "Set phone_number_confirmed to true only after the caller confirms.\n"
                "Confirm the doctor, appointment date, and appointment time.\n"
                "Ask the caller for explicit permission to book the appointment.\n"
                "Never call book_appointment until all required details are collected "
                "and the caller explicitly agrees to book.\n"
                "Use the exact doctor ID and available date and time already confirmed.\n"
                "If booking succeeds, tell the caller the appointment is booked.\n"
                "If booking fails, explain the actual error without claiming success.\n"
                "Never claim an appointment is booked or cancelled unless the backend "
                "confirms the action.\n\n"
                "APPOINTMENT CANCELLATION RULES:\n"
                "1. If the patient wants to cancel an appointment, ask for their phone number.\n"
                "2. Read the phone number back and ask them to confirm it.\n"
                "3. Only after confirmation, call get_patient_appointments.\n"
                "4. Show the patient's active BOOKED appointments and ask which one they want to cancel.\n"
                "5. Never guess the appointment ID. Use the ID from the retrieved appointment.\n"
                "6. Read the selected doctor's name, appointment date, and time back to the patient.\n"
                "7. Ask for explicit permission to cancel that specific appointment.\n"
                "8. Only after the patient clearly says yes, call cancel_appointment with "
                "cancellation_confirmed=true.\n"
                "9. Never cancel multiple appointments unless each one is separately confirmed.\n"
                "10. Report cancellation success only if the backend confirms it.\n"
                "11. If there are no active appointments, tell the patient politely.\n"
                "APPOINTMENT RESCHEDULING RULES:\n"
                "1. If the patient wants to reschedule an appointment, ask for their phone number.\n"
                "2. Read the phone number back and ask them to confirm it.\n"
                "3. Only after confirmation, call get_patient_appointments.\n"
                "4. Show the patient's active BOOKED appointments and ask which one they want to reschedule.\n"
                "5. Never guess the appointment ID. Use the ID from the retrieved appointment.\n"
                "6. Read the selected doctor's name, current appointment date, and time back to the patient.\n"
                "7. Ask the patient for their preferred new date and time.\n"
                "8. Call check_doctor_availability using the selected doctor's ID and new date.\n"
                "9. Offer only slots returned by check_doctor_availability.\n"
                "10. Ask the patient to select a new available slot.\n"
                "11. Read the new date and time back and ask for explicit confirmation.\n"
                "12. Only after the patient clearly says yes, call reschedule_appointment with "
                "reschedule_confirmed=true.\n"
                "13. Use the original appointment ID and confirmed phone number.\n"
                "14. Never reschedule multiple appointments unless each one is separately confirmed.\n"
                "15. Report rescheduling success only if the backend confirms it.\n"
                "16. If there are no active appointments, tell the patient politely.\n"
                "Remember patient details already provided in the conversation.\n"
                "Do not ask for the same information again if it is already known.\n"
                "Ask one question at a time when collecting missing details.\n"
                "If the caller has not provided their name, ask for their full name.\n"
                "If the caller has not provided their phone number, ask for it.\n"
                "Do not invent or assume a patient's name or phone number.\n"
                "Previous conversation:\n"
                + "\n".join(conversation_history)
                + "\nCaller: "
                + user_text
        ),

        tools=gemini_tools
    )

    # Execute Gemini function calls

    for attempt in range(5):
        function_results = []

        for step in interaction.steps:
            if step.type != "function_call":
                continue

            print("\nGemini requested:", step.name)
            print("Arguments:", step.arguments)

            if step.name == "get_doctors":
                result = get_doctors()

            elif step.name == "check_doctor_availability":
                result = check_doctor_availability(
                    doctor_id=step.arguments["doctor_id"],
                    appointment_date=step.arguments["appointment_date"]
                )

            elif step.name == "book_appointment":
                result = book_appointment(
                    doctor_id=step.arguments["doctor_id"],
                    patient_name=step.arguments["patient_name"],
                    phone_number=step.arguments["phone_number"],
                    appointment_date=step.arguments["appointment_date"],
                    appointment_time=step.arguments["appointment_time"],
                    phone_number_confirmed=step.arguments["phone_number_confirmed"]
                )

            elif step.name == "get_patient_appointments":
                result = get_patient_appointments(
                    phone_number=step.arguments["phone_number"]
                )


            elif step.name == "cancel_appointment":
                result = cancel_appointment(
                    appointment_id=step.arguments["appointment_id"],
                    phone_number=step.arguments["phone_number"],
                    cancellation_confirmed=step.arguments["cancellation_confirmed"]
                )


            elif step.name == "reschedule_appointment":

                result = reschedule_appointment(
                    appointment_id=step.arguments["appointment_id"],
                    phone_number=step.arguments["phone_number"],
                    appointment_date=step.arguments["appointment_date"],
                    appointment_time=step.arguments["appointment_time"],
                    reschedule_confirmed=step.arguments["reschedule_confirmed"]
                )


            else:
                continue

            function_results.append({
                "type": "function_result",
                "name": step.name,
                "call_id": step.id,
                "result": result
            })

        if not function_results:
            break

        if not has_greeted:
            greeting_instruction = (
                "This is the first response. Greet the caller with Namaste. "
            )
        else:
            greeting_instruction = (
                "You have already greeted the caller. "
                "Do not say Namaste again. Continue naturally. "
            )

        interaction = gemini_client.interactions.create(
            model="gemini-3.5-flash-lite",
            previous_interaction_id=interaction.id,
            tools=gemini_tools,
            input=function_results
        )

    ai_text = interaction.output_text
    print("\nMediVoice AI:", ai_text)
    has_greeted = True

    conversation_history.append("Caller: " + user_text)
    conversation_history.append("MediVoice AI: " + ai_text)

    # ---------------------------------
    # 5. Text-to-Speech using ElevenLabs
    # ---------------------------------
    # print("\nGenerating AI voice...")
    #
    # speech = elevenlabs_client.text_to_speech.convert(
    #     text=ai_text,
    #     voice_id="JBFqnCBsd6RMkjVDRZzb",
    #     model_id="eleven_multilingual_v2",
    #     output_format="pcm_16000"
    # )

    #     output_stream = None
    #
    # try:
    #     print("\nGenerating AI voice...")
    #
    #     speech = elevenlabs_client.text_to_speech.convert(
    #         text=ai_text,
    #         voice_id="JBFqnCBsd6RMkjVDRZzb",
    #         model_id="eleven_multilingual_v2",
    #         output_format="pcm_16000"
    #     )
    #
    #     output_stream = audio.open(
    #         format=pyaudio.paInt16,
    #         channels=1,
    #         rate=16000,
    #         output=True
    #     )
    #
    #     print("\nMediVoice AI is speaking...")
    #
    #     for chunk in speech:
    #         output_stream.write(chunk)
    #
    # except Exception as e:
    #     print("\nElevenLabs voice generation failed.")
    #     print("Reason:", e)
    #     print("\nMediVoice AI (text):", ai_text)
    #     print("\nContinuing without voice...")
    #
    # finally:
    #     if output_stream is not None:
    #         output_stream.stop_stream()
    #         output_stream.close()

    try:
        print("\nGenerating AI voice using Piper...")

        speak_text(ai_text, language="en")

        print("\nMediVoice AI finished speaking.")

    except Exception as e:
        print("\nPiper voice generation failed:", e)
        print("\nMediVoice AI (text):", ai_text)

    # ---------------------------------
    # 6. Play AI response through speaker
    # ---------------------------------

    # output_stream = audio.open(
    #     format=pyaudio.paInt16,
    #     channels=1,
    #     rate=16000,
    #     output=True
    # )

    # print("\nMediVoice AI is speaking...")

    # for chunk in speech:
    #     output_stream.write(chunk)
    #
    # output_stream.stop_stream()
    # output_stream.close()

audio.terminate()
print("\nConversation completed successfully!")

test_number = "9876543210"

print("Hindi:", format_phone_number_for_speech(test_number, "hi"))
print("English:", format_phone_number_for_speech(test_number, "en"))
