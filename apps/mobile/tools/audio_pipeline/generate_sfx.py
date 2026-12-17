#!/usr/bin/env python3
"""Genera efectos de sonido ORIGINALES (síntesis propia, sin muestras de terceros).

Timbre tipo marimba: senoidales con armónico 4x y envolvente exponencial suave.
Volumen máximo limitado a -12 dBFS y ataque de 8 ms para evitar sonidos bruscos.
Uso: python3 tools/audio_pipeline/generate_sfx.py
"""
import math
import struct
import wave
from pathlib import Path

RATE = 22050
PEAK = 0.25  # ≈ -12 dBFS
OUT = Path(__file__).resolve().parents[2] / "assets" / "audio" / "sfx"


def note(freq, dur, decay=6.0):
    n = int(RATE * dur)
    out = []
    for i in range(n):
        t = i / RATE
        attack = min(1.0, t / 0.008)
        env = attack * math.exp(-decay * t)
        s = math.sin(2 * math.pi * freq * t) + 0.25 * math.sin(2 * math.pi * freq * 4 * t) * math.exp(-decay * 3 * t)
        out.append(s * env)
    return out


def seq(notes, gap=0.0):
    data = []
    for f, d in notes:
        data += note(f, d)
        data += [0.0] * int(RATE * gap)
    return data


def write(name, samples):
    m = max(abs(x) for x in samples) or 1
    OUT.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT / name), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(x / m * PEAK * 32767)) for x in samples))


C5, D5, E5, G5, A5, C6 = 523.25, 587.33, 659.25, 783.99, 880.0, 1046.5
write("tap.wav", note(G5, 0.18, decay=14))
write("place_ok.wav", seq([(E5, 0.12), (G5, 0.22)]))
write("try_again.wav", seq([(A5, 0.14), (G5, 0.22)]))  # descendente suave, nunca disonante
write("complete.wav", seq([(C5, 0.12), (E5, 0.12), (G5, 0.12), (C6, 0.5)]))
write("stamp.wav", seq([(G5, 0.1), (C6, 0.35)]))
print("SFX generados en", OUT)
