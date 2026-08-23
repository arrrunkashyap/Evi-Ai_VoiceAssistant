import json
import os
import socket

import speech_recognition as sr
from vosk import Model, KaldiRecognizer


recognizer = sr.Recognizer()


# ---------------------------------------------------------
# Project paths
# ---------------------------------------------------------

PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        ".."
    )
)

ENGLISH_MODEL_PATH = os.path.join(
    PROJECT_ROOT,
    "models",
    "ind_english",
    "vosk-model-en-in-0.5"
)

HINDI_MODEL_PATH = os.path.join(
    PROJECT_ROOT,
    "models",
    "hindi",
    "vosk-model-small-hi-0.22"
)


# Models are loaded only when needed
_english_model = None
_hindi_model = None


# ---------------------------------------------------------
# Internet detection
# ---------------------------------------------------------

def is_online():

    try:
        socket.create_connection(
            ("8.8.8.8", 53),
            timeout=1
        )
        return True

    except OSError:
        return False


# ---------------------------------------------------------
# Load models
# ---------------------------------------------------------

def get_english_model():

    global _english_model

    if _english_model is None:

        print("[EVI] Loading Indian English model...")

        _english_model = Model(
            ENGLISH_MODEL_PATH
        )

        print("[EVI] Indian English model ready.")

    return _english_model


def get_hindi_model():

    global _hindi_model

    if _hindi_model is None:

        print("[EVI] Loading Hindi model...")

        _hindi_model = Model(
            HINDI_MODEL_PATH
        )

        print("[EVI] Hindi model ready.")

    return _hindi_model


# ---------------------------------------------------------
# Online Google STT
# ---------------------------------------------------------

def recognize_online(audio):

    try:

        command = recognizer.recognize_google(
            audio
        )

        return command.lower().strip()

    except sr.UnknownValueError:

        return ""

    except sr.RequestError as e:

        print(
            f"[EVI] Google STT unavailable: {e}"
        )

        return ""

    except Exception as e:

        print(
            f"[EVI] Online STT error: {e}"
        )

        return ""


# ---------------------------------------------------------
# Offline Vosk recognition
# ---------------------------------------------------------

def recognize_vosk(audio, model):

    vosk_recognizer = KaldiRecognizer(
        model,
        16000
    )

    raw_audio = audio.get_raw_data(
        convert_rate=16000,
        convert_width=2
    )

    vosk_recognizer.AcceptWaveform(
        raw_audio
    )

    result = json.loads(
        vosk_recognizer.FinalResult()
    )

    return result.get(
        "text",
        ""
    ).lower().strip()


# ---------------------------------------------------------
# Main listener
# ---------------------------------------------------------

def listen():

    with sr.Microphone() as source:

        print("Listening...")

        recognizer.adjust_for_ambient_noise(
            source,
            duration=1
        )

        audio = recognizer.listen(
            source
        )


    # =====================================================
    # ONLINE MODE
    # =====================================================

    if is_online():

        command = recognize_online(
            audio
        )

        if command:

            print(f"You: {command}")

            return command

        return ""


    # =====================================================
    # OFFLINE MODE
    # =====================================================

    print("[EVI] Offline mode")

    # Start with Indian English.
    # Hindi mode will be added after we verify
    # both models independently.

    model = get_english_model() 

    command = recognize_vosk(
        audio,
        model
    )

    if command:

        print(f"You: {command}")

        return command

    return ""