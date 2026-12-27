import subprocess
import sys
import tempfile
import os
import time
import wave

import numpy as np
from faster_whisper import WhisperModel

model_name = sys.argv[1] if len(sys.argv) > 1 else "small"
src = sys.argv[2]
# Unique temp wav per run: parallel transcriptions used to share one fixed
# path (/tmp/transcribe_16k.wav) and could read each other's audio.
_fd, wav = tempfile.mkstemp(suffix=".wav", prefix="transcribe_16k_")
os.close(_fd)

# Bypass PyAV entirely: decode with ffmpeg, feed raw samples to Whisper.
subprocess.run(
    ["ffmpeg", "-y", "-v", "error", "-i", src,
     "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", wav],
    check=True,
)
with wave.open(wav, "rb") as w:
    raw = w.readframes(w.getnframes())
audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

t0 = time.time()
model = WhisperModel(model_name, device="cpu", compute_type="int8")
print("model loaded in %.0fs" % (time.time() - t0), flush=True)
t1 = time.time()
segments, info = model.transcribe(audio, language="zh")
segs = list(segments)
print("transcribe took %.0fs" % (time.time() - t1), flush=True)
print("detected:", info.language, "duration:", round(info.duration, 1), flush=True)
for s in segs:
    print("[%06.1f-%06.1f] %s" % (s.start, s.end, s.text.strip()), flush=True)
print("TEXT:", "".join(s.text for s in segs), flush=True)
