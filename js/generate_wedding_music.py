#!/usr/bin/env python3
"""Render a subtle Indian wedding instrumental loop: sitar, bansuri, tanpura, soft tabla."""

import math
import os
import random
import struct
import wave

SR = 22050
BPM = 64
BEAT = 60.0 / BPM
DURATION = 80.0
N = int(SR * DURATION)

# Raga Yaman, C tonic — evening wedding raga
NOTE = {
    "S": 261.63,
    "R": 293.66,
    "G": 329.63,
    "M": 369.99,
    "P": 392.00,
    "D": 440.00,
    "N": 493.88,
    "S2": 523.25,
    "R2": 587.33,
    "G2": 659.25,
    "M2": 739.99,
    "P2": 783.99,
    "S0": 130.81,
    "P0": 196.00,
}


def env_adsr(i, n, a, d, s, r):
    t = i / SR
    total = n / SR
    if t < a:
        return t / a if a else 1.0
    if t < a + d:
        return 1.0 - (1.0 - s) * ((t - a) / d if d else 1.0)
    if t < total - r:
        return s
    if r <= 0:
        return 0.0
    return s * max(0.0, (total - t) / r)


def add(buf, start, samples):
    i0 = int(start * SR)
    for i, v in enumerate(samples):
        j = i0 + i
        if 0 <= j < len(buf):
            buf[j] += v


def karplus(freq, dur, decay=0.996, brightness=0.55, amp=0.22):
    n = int(dur * SR)
    period = max(2, int(SR / freq))
    buf = [random.uniform(-1, 1) * brightness + random.uniform(-0.3, 0.3) for _ in range(period)]
    out = [0.0] * n
    idx = 0
    for i in range(n):
        out[i] = buf[idx] * amp
        nxt = (idx + 1) % period
        avg = 0.5 * (buf[idx] + buf[nxt]) * decay
        # light jawari buzz
        buf[idx] = math.tanh(avg * 1.15)
        idx = nxt
        amp_env = env_adsr(i, n, 0.004, 0.08, 0.72, min(0.35, dur * 0.45))
        out[i] *= amp_env
    return out


def bansuri(freq, dur, amp=0.11):
    n = int(dur * SR)
    out = [0.0] * n
    phase = 0.0
    for i in range(n):
        t = i / SR
        vib = 1.0 + 0.006 * math.sin(2 * math.pi * 5.1 * t) * min(1.0, t / 0.18)
        # gentle meend into the note
        f = freq * (0.992 + 0.008 * min(1.0, t / 0.09)) * vib
        phase += 2 * math.pi * f / SR
        breath = (random.random() * 2 - 1) * 0.035
        tone = math.sin(phase) + 0.18 * math.sin(2 * phase) + 0.05 * math.sin(3 * phase)
        e = env_adsr(i, n, 0.09, 0.12, 0.82, min(0.22, dur * 0.35))
        out[i] = (tone + breath) * e * amp
    return out


def santoor(freq, dur, amp=0.07):
    n = int(dur * SR)
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        e = math.exp(-t * 3.4)
        tone = (
            math.sin(2 * math.pi * freq * t)
            + 0.35 * math.sin(2 * math.pi * freq * 2.01 * t)
            + 0.12 * math.sin(2 * math.pi * freq * 3.02 * t)
        )
        out[i] = tone * e * amp
    return out


def tanpura_pluck(freq, dur, amp=0.09):
    return karplus(freq, dur, decay=0.9985, brightness=0.35, amp=amp)


def tabla_bayan(amp=0.16):
    n = int(0.28 * SR)
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        f = 92 * math.exp(-t * 8)
        e = math.exp(-t * 9)
        out[i] = math.sin(2 * math.pi * f * t) * e * amp
    return out


def tabla_dayan(amp=0.09):
    n = int(0.16 * SR)
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        e = math.exp(-t * 22)
        tone = math.sin(2 * math.pi * 320 * t) + 0.4 * math.sin(2 * math.pi * 640 * t)
        noise = (random.random() * 2 - 1) * 0.15
        out[i] = (tone + noise) * e * amp
    return out


def ghungroo(amp=0.025):
    n = int(0.08 * SR)
    out = [0.0] * n
    for i in range(n):
        t = i / SR
        e = math.exp(-t * 40)
        out[i] = (
            math.sin(2 * math.pi * 2400 * t) + math.sin(2 * math.pi * 3150 * t)
        ) * e * amp
    return out


def reverb(buf, delays=(0.029, 0.047, 0.071), decays=(0.28, 0.22, 0.16)):
    out = buf[:]
    for delay, decay in zip(delays, decays):
        d = int(delay * SR)
        for i in range(d, len(buf)):
            out[i] += out[i - d] * decay
    return out


def main():
    random.seed(27)
    mix = [0.0] * N

    # Tanpura cycle: Sa Pa Sa
    t = 0.0
    tanpura_seq = ["S0", "P0", "S0", "S"]
    ti = 0
    while t < DURATION:
        add(mix, t, tanpura_pluck(NOTE[tanpura_seq[ti % 4]], 2.4, amp=0.075))
        t += BEAT * 1.5
        ti += 1

    # Sitar wedding theme in Yaman
    sitar_theme = [
        ("P", 1.0), ("D", 0.5), ("N", 0.5), ("S2", 1.5),
        ("N", 0.5), ("D", 0.5), ("P", 1.5),
        ("M", 1.0), ("G", 0.5), ("R", 0.5), ("S", 1.5),
        ("R", 0.5), ("G", 0.5), ("M", 1.0), ("P", 1.5),
        ("D", 0.75), ("P", 0.75), ("M", 1.0), ("G", 1.5),
        ("R", 0.5), ("G", 0.5), ("R", 0.5), ("S", 2.0),
        ("G", 1.0), ("M", 0.5), ("P", 0.5), ("D", 1.5),
        ("P", 1.0), ("M", 1.0), ("G", 1.0), ("R", 1.0),
        ("S", 2.5),
    ]

    # Bansuri answers, higher and softer
    bansuri_theme = [
        ("S2", 1.5), ("N", 0.5), ("D", 1.0), ("P", 1.5),
        ("D", 1.0), ("N", 1.0), ("S2", 2.0),
        ("R2", 1.0), ("S2", 0.5), ("N", 0.5), ("D", 1.5),
        ("P", 1.0), ("M", 1.0), ("G", 2.0),
        ("P", 1.5), ("D", 0.5), ("N", 1.0), ("S2", 2.0),
        ("N", 1.0), ("D", 1.0), ("P", 2.5),
    ]

    # Opening alap: sitar alone, very soft
    t = 1.2
    for name, beats in sitar_theme[:8]:
        add(mix, t, karplus(NOTE[name], beats * BEAT * 0.95, amp=0.16))
        t += beats * BEAT

    # Main section with sitar + santoor
    t = 10.0
    while t < 46:
        for name, beats in sitar_theme:
            if t >= 46:
                break
            add(mix, t, karplus(NOTE[name], beats * BEAT * 0.92, amp=0.18))
            if beats >= 1.0:
                add(mix, t + 0.02, santoor(NOTE[name] * 2, 0.9, amp=0.035))
            t += beats * BEAT

    # Bansuri enters for the romantic wedding colour
    t = 22.0
    while t < 70:
        for name, beats in bansuri_theme:
            if t >= 70:
                break
            add(mix, t, bansuri(NOTE[name], beats * BEAT * 0.96, amp=0.085))
            t += beats * BEAT

    # Soft sitar reprise
    t = 50.0
    for name, beats in sitar_theme:
        if t >= 76:
            break
        add(mix, t, karplus(NOTE[name], beats * BEAT * 0.92, amp=0.14))
        t += beats * BEAT

    # Soft keherwa from 18s, wedding pulse without being loud
    t = 18.0
    step = 0
    while t < 74:
        if step % 8 == 0:
            add(mix, t, tabla_bayan(0.11))
            add(mix, t, tabla_dayan(0.055))
        elif step % 8 == 2:
            add(mix, t, tabla_dayan(0.04))
        elif step % 8 == 4:
            add(mix, t, tabla_bayan(0.08))
            add(mix, t, tabla_dayan(0.05))
        elif step % 8 == 6:
            add(mix, t, tabla_dayan(0.038))
        if step % 4 == 0:
            add(mix, t, ghungroo(0.016))
        t += BEAT * 0.5
        step += 1

    wet = reverb(mix)

    # Gentle fade in/out and loop crossfade
    fade = int(2.4 * SR)
    for i in range(fade):
        wet[i] *= i / fade
        wet[-1 - i] *= i / fade

    # Normalize to a subtle level
    peak = max(abs(x) for x in wet) or 1.0
    gain = 0.62 / peak
    pcm = []
    for x in wet:
        v = max(-1.0, min(1.0, x * gain))
        pcm.append(int(v * 32767))

    out_path = os.path.join(os.path.dirname(__file__), "..", "assets", "wedding-music.wav")
    out_path = os.path.abspath(out_path)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with wave.open(out_path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(b"".join(struct.pack("<h", s) for s in pcm))

    rms = math.sqrt(sum(x * x for x in wet) / len(wet)) * gain
    print("wrote", out_path)
    print("seconds", DURATION, "peak", peak, "rms", round(rms, 4))


if __name__ == "__main__":
    main()
