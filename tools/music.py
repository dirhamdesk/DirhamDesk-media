"""Procedural royalty-free lo-fi bed: soft chord pad, sub bass, kick, hat. 90 bpm."""
import numpy as np, wave, sys
SR = 44100
dur = float(sys.argv[1]); out = sys.argv[2]
n = int(SR * dur); t = np.arange(n) / SR
bpm = 88; beat = 60 / bpm; bar = 4 * beat
# Am7 - Fmaj7 - Cmaj7 - G6 (MIDI)
chords = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 55, 59, 64], [55, 59, 62, 64]]
bass = [45, 41, 48, 43]
f = lambda m: 440 * 2 ** ((m - 69) / 12)
mix = np.zeros(n)
for i in range(int(dur / bar) + 1):
    s = int(i * bar * SR); e = min(n, int((i + 1) * bar * SR))
    if s >= n: break
    tt = t[s:e] - t[s]
    env = np.minimum(1, tt / 0.4) * np.exp(-tt * 0.25)
    for m in chords[i % 4]:
        fr = f(m)
        mix[s:e] += 0.05 * env * (np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * fr * 2.003 * tt))
    fb = f(bass[i % 4] - 12)
    mix[s:e] += 0.12 * np.exp(-tt * 0.8) * np.sin(2 * np.pi * fb * tt)
rng = np.random.default_rng(7)
for k in range(int(dur / beat * 2) + 1):
    s = int(k * beat / 2 * SR)
    if s >= n: break
    L = min(int(0.05 * SR), n - s); tt = np.arange(L) / SR
    mix[s:s + L] += 0.03 * rng.standard_normal(L) * np.exp(-tt * 90)  # hat
    if k % 4 in (0, 3):  # kick
        L2 = min(int(0.25 * SR), n - s); t2 = np.arange(L2) / SR
        mix[s:s + L2] += 0.35 * np.sin(2 * np.pi * (50 + 80 * np.exp(-t2 * 30)) * t2) * np.exp(-t2 * 12)
fade = np.minimum(1, np.minimum(t / 0.3, (dur - t) / 1.2))
mix *= fade
mix = mix / np.max(np.abs(mix)) * 0.6
pcm = (mix * 32767).astype(np.int16)
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
