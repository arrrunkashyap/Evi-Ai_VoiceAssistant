import json
import os
import socket

import speech_recognition as sr
from vosk import Model, KaldiRecognizer
from src.automation.resolver import resolve_command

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

def choose_best_command(english_text, hindi_text):
    """
    Choose the STT result that produces a valid EVI intent.

    English is preferred when both results resolve successfully.
    Hindi/Hinglish is used when English recognition fails.
    """

    english_text = (english_text or "").strip()
    hindi_text = (hindi_text or "").strip()

    english_intent = None
    hindi_intent = None

    if english_text:
        english_intent = resolve_command(english_text)

    if hindi_text:
        hindi_intent = resolve_command(hindi_text)

    # Prefer English when it produces a valid intent.
    if english_intent:
        return english_text

    # Otherwise use Hindi/Hinglish.
    if hindi_intent:
        return hindi_text

    # Nothing was recognized as a local command.
    # Return English text if available so Ollama can handle it.
    if english_text:
        return english_text

    return hindi_text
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

    # Get both models
    english_model = get_english_model()
    hindi_model = get_hindi_model()

    # Recognize the SAME audio with both models
    english_text = recognize_vosk(
        audio,
        english_model
    )

    hindi_text = recognize_vosk(
        audio,
        hindi_model
    )

    print(f"[DEBUG] English STT: {english_text}")
    print(f"[DEBUG] Hindi STT: {hindi_text}")

    command = choose_best_command(
        english_text,
        hindi_text
    )

    if command:

        print(f"You: {command}")

        return command

    return ""