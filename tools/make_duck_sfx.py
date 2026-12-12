"""Generate the original short rubber-duck squeak used by I'm Fine!"""
from pathlib import Path
import math
import wave

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'sfx' / 'quack.wav'
OUT.parent.mkdir(parents=True, exist_ok=True)
SR = 48000
D = 0.38
n = int(SR * D)
t = np.arange(n) / SR
# Two short formant-like chirps, deliberately cartoony rather than a recorded animal.
y = np.zeros(n)
for start, length, f0, f1, gain in ((0.012,0.155,680,260,0.75),(0.155,0.19,540,210,0.60)):
    mask = (t >= start) & (t < start + length)
    q = t[mask] - start
    env = np.sin(np.pi * q / length) ** 1.7
    freq = f0 + (f1-f0) * (q/length) ** 1.3
    phase = 2*np.pi*np.cumsum(freq)/SR
    y[mask] += gain * env * (np.sin(phase) + 0.42*np.sin(2*phase+0.4) + 0.18*np.sin(3*phase+0.8))
y *= np.minimum(1, t / 0.008) * np.minimum(1, (D-t) / 0.035)
y = y / max(abs(y)) * 0.86
with wave.open(str(OUT),'wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((y*32767).astype('<i2').tobytes())
print(OUT, OUT.stat().st_size)
