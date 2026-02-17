import threading, sys, time, wave

try:
    import pyaudio, numpy as np, matplotlib.pyplot as plt, speech_recognition as sr
    from speech_recognition import AudioData
except ImportError as e:
    print(f"missing library {e.name}")
    print(".         for mac: brew install portaudio && pip install SpeechRecognition pyaudio numpy matplotlib")
    sys.exit(1)
    stop_event=threading.Event()

def wait_for_enter():
    input()
    stop_event.set()

def spinner():
    chars="|/-\\"
    i=0
    while not stop_event.is_set():
        sys.stdout.write(f"\r-------recording... {chars[i %4]}")
        sys.stdout.flush()
        i+=1
        time.sleep(0.1)
    print("\r recording complete")

def record_audio():
    stop_event.clear()
    p=pyaudio.PyAudio()
    stream=p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=1024)
    frames=[]
    threading.Thread(target=wait_for_enter, daemon=True).start()
    threading.Thread(target=spinner, daemon=True).start()

    while not stop_event.is_set():
        frames.append(stream.read(1024, exception_on_overflow=False))

    stream.stop_stream()
    stream.close()
    width=p.get_sample_size(pyaudio.paInt16)
    p.terminate()
    return b"".join(frames), 16000, width

def save_audio(data, rate, width, filename="recording.wav"):
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(width)
        wf.setframerate(rate)
        wf.writeframes(data)
    print(f"\n--------saved as '{filename}'")