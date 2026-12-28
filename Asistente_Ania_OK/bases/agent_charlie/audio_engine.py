# audio_engine.py
import speech_recognition as sr
import pyaudio
import threading
import queue
import sys
from pathlib import Path

def get_model_path():
    if getattr(sys, 'frozen', False):
        # Estamos en el ejecutable
        return Path(sys._MEIPASS) / "modelo_vosk"
    else:
        # Modo desarrollo
        return Path(__file__).parent.parent.parent / "modelo_vosk"

class AudioEngine:
    def __init__(self, energy_threshold=300, device_index=None):
        model_path = get_model_path()
        self.model = vosk.Model(str(model_path))
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = energy_threshold
        self.mic_device_index = device_index
        self.audio_queue = queue.Queue()
        self._stop_listening = False
        self._listener_thread = None

    def start_listening(self, callback):
        """Comienza a escuchar en un hilo separado."""
        def _listen_loop():
            with sr.Microphone(device_index=self.mic_device_index) as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                while not self._stop_listening:
                    try:
                        audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)
                        self.audio_queue.put(audio)
                    except sr.WaitTimeoutError:
                        pass
                    except Exception as e:
                        print(f"Error en micrófono: {e}")

        self._listener_thread = threading.Thread(target=_listen_loop, daemon=True)
        self._listener_thread.start()

        def _process_queue():
            while not self._stop_listening:
                try:
                    audio = self.audio_queue.get(timeout=0.5)
                    try:
                        text = self.recognizer.recognize_google(audio, language="es-ES")
                        callback(text.lower())
                    except sr.UnknownValueError:
                        pass
                    except sr.RequestError as e:
                        print(f"Error de red: {e}")
                except queue.Empty:
                    pass
        threading.Thread(target=_process_queue, daemon=True).start()

    def stop_listening(self):
        self._stop_listening = True
        if self._listener_thread:
            self._listener_thread.join(timeout=1)