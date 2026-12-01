import json
import speech_recognition as sr

from vosk import Model, KaldiRecognizer


MODEL_PATH = r".\models\hindi\vosk-model-small-hi-0.22"


print("Loading Hindi model...")

model = Model(MODEL_PATH)

print("Hindi model ready.")

recognizer = sr.Recognizer()


with sr.Microphone() as source:

    print("Speak Hindi...")

    recognizer.adjust_for_ambient_noise(
        source,
        duration=1
    )

    audio = recognizer.listen(source)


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


print(
    "Recognized:",
    result.get("text", "")
)