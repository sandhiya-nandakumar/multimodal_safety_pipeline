import threading
import time
import numpy as np
import pyaudio
from pipeline.fusion_engine import MultimodalSafetyFusion

class AudioWorker(threading.Thread):
    def __init__(
        self,
        fusion_engine: MultimodalSafetyFusion,
        sample_rate: int = 16000,
        chunk_size: int = 1024,
    ):
        super().__init__(daemon=True)
        self.fusion_engine = fusion_engine
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.running = True

    def run(self):
        p = pyaudio.PyAudio()

        try:
            stream = p.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size,
            )
        except Exception as e:
            print(f"[AudioWorker] Microphone initialization failed: {e}")
            p.terminate()
            return

        while self.running:
            try:
                data = stream.read(
                    self.chunk_size,
                    exception_on_overflow=False
                )
                audio_data = np.frombuffer(
                    data, dtype=np.int16
                ).astype(np.float32)

                rms = np.sqrt(np.mean(audio_data ** 2))
                print(f"[Audio] RMS: {rms:.0f}")
                
                if rms > 3000.0:
                    fft_spectrum = np.abs(np.fft.rfft(audio_data))
                    freqs = np.fft.rfftfreq(
                        len(audio_data),
                        1.0 / self.sample_rate
                    )
                    peak_freq = freqs[np.argmax(fft_spectrum)]

                    if 1500 <= peak_freq <= 4000:
                        self.fusion_engine.push_signal(
                            "audio", "scream", 0.88
                        )
                    elif peak_freq > 5000:
                        self.fusion_engine.push_signal(
                            "audio", "glass_break", 0.82
                        )

            except Exception as e:
                print(f"[AudioWorker] Audio capture error: {e}")

            time.sleep(0.01)

        stream.stop_stream()
        stream.close()
        p.terminate()

    def stop(self):
        self.running = False
