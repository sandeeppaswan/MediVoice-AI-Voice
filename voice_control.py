from fastapi import FastAPI
from fastapi.responses import JSONResponse
import subprocess
import os
import sys

app = FastAPI()

voice_process = None

PROJECT_FOLDER = os.path.dirname(os.path.abspath(__file__))
VOICE_SCRIPT = os.path.join(PROJECT_FOLDER, "voice_assistant.py")


@app.post("/start")
def start_voice():
    global voice_process

    if voice_process is not None and voice_process.poll() is None:
        return {"message": "Voice assistant is already running."}

    voice_process = subprocess.Popen(
        [sys.executable, "-u", VOICE_SCRIPT],
        cwd=PROJECT_FOLDER
    )

    return {"message": "Voice assistant started successfully."}


@app.post("/stop")
def stop_voice():
    global voice_process

    if voice_process is not None and voice_process.poll() is None:
        voice_process.terminate()
        voice_process = None
        return {"message": "Voice assistant stopped."}

    return {"message": "Voice assistant is not running."}


@app.get("/status")
def voice_status():
    running = (
            voice_process is not None
            and voice_process.poll() is None
    )

    return {"running": running}