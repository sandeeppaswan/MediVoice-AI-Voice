MediVoice AI – Voice-Based Doctor Appointment Assistant

MediVoice AI is an AI-powered voice assistant designed to simplify doctor appointment booking through natural voice conversations.

Patients can interact with the assistant using their voice to find doctors, check appointment availability, book appointments, view existing appointments, cancel bookings, and reschedule appointments.

The project combines Python, Google Gemini AI, Speech-to-Text, Text-to-Speech, and a Spring Boot REST API backend.

Features

- Voice Interaction: Communicate with the assistant using a microphone.
- AI-Powered Conversations: Uses Google Gemini AI to understand patient requests.
- Speech-to-Text: Converts spoken input into text.
- Text-to-Speech: Converts AI responses into spoken audio.
- Multilingual Support: Designed to support English and Hindi conversations.
- Doctor Search: Retrieve available doctors from the backend.
- Availability Checking: Check available appointment slots.
- Appointment Booking: Book appointments through voice commands.
- Appointment Management: View, cancel, and reschedule appointments.
- Backend Integration: Communicates with the Spring Boot REST API.

Technologies Used

Technology| Purpose
Python| Voice assistant development
Google Gemini AI| Natural language understanding and conversation
Faster-Whisper / Speech-to-Text| Speech recognition
Piper TTS| Text-to-speech
PyAudio| Microphone audio recording
Requests| REST API communication
Spring Boot| Backend REST API
MySQL| Database

Project Architecture

Patient
   |
   v
Microphone
   |
   v
Python Voice Assistant
   |
   v
Speech-to-Text
   |
   v
Google Gemini AI
   |
   v
Appointment Tools
   |
   v
Spring Boot REST API
   |
   v
MySQL Database
   |
   v
AI Response
   |
   v
Text-to-Speech
   |
   v
Patient hears the response

Voice Assistant Capabilities

The assistant uses AI tools to perform the following operations:

- "get_doctors" – Retrieve the doctor list.
- "check_doctor_availability" – Check available appointment slots.
- "book_appointment" – Book a doctor appointment.
- "get_patient_appointments" – Retrieve patient appointments.
- "cancel_appointment" – Cancel an existing appointment.
- "reschedule_appointment" – Reschedule an existing appointment.

Project Setup

1. Clone the Repository

git clone https://github.com/sandeeppaswan/MediVoice-AI-Voice.git

2. Open the Project

cd MediVoice-AI-Voice

3. Create a Virtual Environment

python -m venv venv313

Activate it on Windows:

venv313\Scripts\activate

4. Install Dependencies

Install the required Python packages used by the project:

pip install -r requirements.txt

If a "requirements.txt" file is not yet available, create one containing the project's required dependencies before using this command.

5. Configure Environment Variables

Create a ".env" file in the project root:

GEMINI_API_KEY=your_gemini_api_key
ELEVENLABS_API_KEY=your_elevenlabs_api_key

Use only the API keys required by your current implementation.

Important: Never upload your ".env" file or expose API keys publicly.

6. Configure the Backend URL

Make sure the Spring Boot backend is running and the Python assistant points to the correct API address.

Example:

API_BASE_URL = "http://localhost:8080/api"

7. Run the Voice Assistant

python voice_assistant.py

Follow the instructions in the terminal and allow microphone access.

Requirements

- Python 3.13 (the development environment used for this project)
- Microphone
- Internet connection for cloud AI services
- Google Gemini API key
- Running Spring Boot backend
- MySQL database configured through the backend

Related Project

MediVoice AI Backend

The backend is maintained in a separate Spring Boot project. It manages doctors, appointment slots, patient bookings, and appointment operations using REST APIs and MySQL.

Future Improvements

- Improve speech recognition accuracy.
- Enhance multilingual conversation handling.
- Add stronger appointment confirmation and patient verification.
- Improve error handling and voice response speed.
- Deploy the backend and voice assistant for remote access.

Developer

Sandeep Paswan

GitHub: https://github.com/sandeeppaswan

---

This project is developed as a learning and portfolio project to explore AI-powered voice applications, Python, REST API integration, and backend development.
