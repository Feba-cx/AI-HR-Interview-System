import os
import sounddevice as sd
import soundfile as sf
import whisper
import numpy as np

recording = []
stream = None
samplerate = 16000

model = whisper.load_model("base")

current_audio_path = None


def get_audio_folder():

    project_root = os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )

    audio_folder = os.path.join(
        project_root,
        "uploads",
        "audio"
    )

    os.makedirs(audio_folder, exist_ok=True)

    return audio_folder


def transcribe_audio(audio_path):

    print("Audio Path:", audio_path)
    print("File Exists:", os.path.exists(audio_path))

    result = model.transcribe(audio_path)

    return result["text"]


def start_recording():

    global recording
    global stream

    recording = []

    def callback(indata, frames, time, status):

        if status:
            print(status)

        recording.append(indata.copy())

    stream = sd.InputStream(
        samplerate=samplerate,
        channels=1,
        callback=callback
    )

    stream.start()

    print("Recording Started")


def stop_recording():

    global stream
    global recording
    global current_audio_path

    if stream is None:
        return None

    stream.stop()
    stream.close()
    stream = None

    if len(recording) == 0:
        print("No audio recorded.")
        return None

    audio = np.concatenate(recording, axis=0)

    audio_folder = get_audio_folder()

    existing = [
        f for f in os.listdir(audio_folder)
        if f.startswith("answer_") and f.endswith(".wav")
    ]

    next_number = len(existing) + 1

    filename = f"answer_{next_number}.wav"

    audio_path = os.path.join(
        audio_folder,
        filename
    )

    sf.write(
        audio_path,
        audio,
        samplerate
    )

    current_audio_path = audio_path

    print("Recording Saved:", audio_path)

    return audio_path


def get_current_audio_path():

    return current_audio_path

