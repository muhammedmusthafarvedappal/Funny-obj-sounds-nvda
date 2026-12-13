"""Generate the Funny Sound Schemes NVDA comedy cues (44.1 kHz, 16-bit, mono WAV).

Run:  python tools/generateSounds.py      (requires numpy and scipy)
Output: addon/globalPlugins/funnySoundSchemesNVDA/sounds/*.wav
Every sound is synthesized here (cartoon springs, slide whistles, kazoo, duck, clown horn, trombone...).
"""
import sys
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, lfilter

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "addon" / "globalPlugins" / "funnySoundSchemesNVDA"
sys.path.insert(0, str(PKG))
from rolemap import allSoundNames  # noqa: E402

SR = 44100
OUT = PKG / "sounds"
rng = np.random.default_rng(42)


def t(d):
	return np.arange(int(SR * d)) / SR


def phase(freq):
	return 2 * np.pi * np.cumsum(freq) / SR


def env(x, a=0.005, decay=None, release=0.03):
	e = np.minimum(1, x / a)
	if decay:
		e = e * np.exp(-decay * x)
	r = int(release * SR)
	if r and len(e) > r:
		e[-r:] *= np.linspace(1, 0, r)
	return e


def saw(ph, n=24):
	return sum(np.sin(k * ph) / k for k in range(1, n + 1))


def square(ph, n=12):
	return sum(np.sin(k * ph) / k for k in range(1, 2 * n, 2))


def bp(sig, lo, hi, order=2):
	b, a = butter(order, [lo / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], "band")
	return lfilter(b, a, sig)


def lp(sig, f, order=2):
	b, a = butter(order, f / (SR / 2), "low")
	return lfilter(b, a, sig)


def noise(n):
	return rng.standard_normal(n)


def formant(sig, centers, q=6):
	return sum(g * bp(sig, c * (1 - 1 / q), c * (1 + 1 / q)) for c, g in centers)


def mix(*parts):
	n = max(int(s * SR) + len(x) for s, x in parts)
	buf = np.zeros(n)
	for s, x in parts:
		i = int(s * SR)
		buf[i:i + len(x)] += x
	return buf


TARGET_RMS = 0.17


def save(name, sig, peak=0.85):
	sig = np.asarray(sig, float)
	f = min(len(sig) // 5, int(0.01 * SR))
	sig[-f:] *= np.linspace(1, 0, f)
	# Level every sound to a similar loudness (RMS), keeping peaks under the ceiling.
	sig = sig * (TARGET_RMS / (np.sqrt(np.mean(sig ** 2)) + 1e-9))
	if np.max(np.abs(sig)) > peak:
		sig = sig * (peak / np.max(np.abs(sig)))
	OUT.mkdir(parents=True, exist_ok=True)
	with wave.open(str(OUT / (name + ".wav")), "wb") as w:
		w.setnchannels(1)
		w.setsampwidth(2)
		w.setframerate(SR)
		w.writeframes((sig * 32767).astype("<i2").tobytes())


# ---------- building blocks ----------

def boing(f0=180, d=0.45, direction=1.0):
	x = t(d)
	glide = f0 * (1 + direction * 0.9 * np.exp(-10 * x)) if direction > 0 else f0 * (1.8 - 0.8 * (1 - np.exp(-6 * x)))
	wob = 1 + 0.18 * np.sin(2 * np.pi * 14 * x) * np.exp(-5 * x)
	ph = phase(glide * wob)
	s = np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
	return s * env(x, 0.003, 5)


def slide_whistle(fstart, fend, d, curve="exp"):
	x = t(d)
	k = x / d
	f = fstart * (fend / fstart) ** k
	f = f * (1 + 0.012 * np.sin(2 * np.pi * 6 * x))
	s = np.sin(phase(f)) + 0.08 * np.sin(2 * phase(f))
	s += 0.06 * bp(noise(len(x)), 1500, 6000)
	return s * env(x, 0.02, None, 0.04)


def quack(f0=230, d=0.17):
	x = t(d)
	f = f0 * (1.15 - 0.3 * x / d)
	src = saw(phase(f), 30)
	s = formant(src, [(950, 1.0), (1650, 0.7), (2900, 0.3)], q=4)
	s += 0.15 * bp(noise(len(x)), 1000, 3000)
	return s * env(x, 0.01, 6, 0.03) * (0.6 + 0.4 * np.sin(np.pi * x / d))


def squeak(f0=1500, d=0.22, wobble=1.0):
	x = t(d)
	k = x / d
	f = f0 * (1 + 0.5 * np.sin(np.pi * k)) * (1 + 0.03 * wobble * np.sin(2 * np.pi * 25 * x))
	ph = phase(f)
	s = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)
	s += 0.2 * bp(noise(len(x)), 2000, 8000)
	return s * env(x, 0.01, None, 0.04)


def kazoo_note(f0, d, vib=5.5):
	x = t(d)
	f = f0 * (1 + 0.025 * np.sin(2 * np.pi * vib * x))
	src = saw(phase(f), 28)
	buzz = 1 + 0.35 * np.sin(2 * np.pi * f0 * 0.5 * x) ** 2
	s = formant(src * buzz, [(700, 1.0), (1200, 0.9), (2500, 0.5)], q=3)
	s += 0.12 * bp(noise(len(x)), 1500, 5000)
	return s * env(x, 0.015, None, 0.03)


def flute_note(f0, d):
	x = t(d)
	s = np.sin(phase(f0 * (1 + 0.006 * np.sin(2 * np.pi * 5 * x)))) + 0.15 * bp(noise(len(x)), f0 * 0.8, f0 * 3)
	return s * env(x, 0.02, 4, 0.04)


def horn(f0=330, d=0.2):
	x = t(d)
	f = f0 * (1 + 0.08 * np.exp(-20 * x)) * (1 - 0.06 * x / d)
	src = square(phase(f), 14) + 0.5 * saw(phase(f * 1.005), 14)
	s = formant(src, [(600, 1.0), (1100, 0.8), (2300, 0.4)], q=3)
	return np.tanh(2.5 * s / (np.max(np.abs(s)) + 1e-9)) * env(x, 0.006, None, 0.04)


def trombone_note(f0, d, droop=0.0):
	x = t(d)
	f = f0 * (1 + 0.03 * np.sin(2 * np.pi * 5 * x) * np.minimum(1, x / 0.1)) * (1 - droop * (x / d) ** 2)
	src = saw(phase(f), 30)
	# "wah" mute: low-pass that opens then closes
	cut = 500 + 1800 * np.sin(np.pi * np.minimum(1, x / d)) ** 2
	out = np.zeros_like(src)
	y = 0.0
	for i in range(len(src)):
		a = 1 - np.exp(-2 * np.pi * cut[i] / SR)
		y += a * (src[i] - y)
		out[i] = y
	return out * env(x, 0.02, None, 0.05)


def whoosh(d=0.25, lo=300, hi=5000, up=True):
	x = t(d)
	n = noise(len(x))
	segs = 12
	out = np.zeros_like(n)
	edges = np.linspace(0, len(n), segs + 1).astype(int)
	for i in range(segs):
		k = i / (segs - 1)
		if not up:
			k = 1 - k
		c = lo * (hi / lo) ** k
		seg = bp(n, c * 0.7, c * 1.4)[edges[i]:edges[i + 1]]
		out[edges[i]:edges[i + 1]] = seg
	return out * np.sin(np.pi * x / d) ** 1.5


def bubble(f0=350, f1=1500, d=0.06):
	x = t(d)
	f = f0 * (f1 / f0) ** (x / d)
	return np.sin(phase(f)) * env(x, 0.002, 30, 0.01)


def wood(f0=900, d=0.05):
	x = t(d)
	s = np.sin(2 * np.pi * f0 * x) + 0.5 * np.sin(2 * np.pi * f0 * 2.3 * x)
	return s * env(x, 0.0008, 70, 0.005) + 0.3 * bp(noise(len(x)), f0, f0 * 4) * env(x, 0.0005, 300, 0.005)


def bonk(d=0.22):
	x = t(d)
	f = 60 + 220 * np.exp(-25 * x)
	s = np.sin(phase(f)) * env(x, 0.002, 14)
	return mix((0, s), (0, 0.7 * wood(480, 0.07)))


# ---------- the scheme ----------

def make():
	for old in OUT.glob("*.wav"):
		old.unlink()
	S = {}
	S["boing"] = boing(170, 0.45)
	S["double_boing"] = mix((0, boing(200, 0.25)), (0.17, boing(260, 0.32)))
	S["boing_down"] = boing(150, 0.45, direction=-1)
	S["slide_whistle_up"] = slide_whistle(500, 2000, 0.32)
	S["slide_whistle_up_down"] = np.concatenate([slide_whistle(600, 1800, 0.2), slide_whistle(1800, 600, 0.22)])
	S["quack"] = mix((0, quack(240, 0.16)), (0.2, quack(210, 0.2)))
	S["sneaky_shh"] = mix((0, 0.7 * bp(noise(int(0.25 * SR)), 2500, 7000) * env(t(0.25), 0.05, None, 0.08)),
		(0.24, 0.5 * wood(1400, 0.04)), (0.33, 0.5 * wood(1200, 0.04)))
	S["bonk"] = bonk()
	S["squeaky_toy"] = mix((0, squeak(1500, 0.14)), (0.16, squeak(1300, 0.18)))
	S["kazoo"] = kazoo_note(311, 0.28)
	S["spring_wobble"] = (lambda x: np.sin(phase(260 * (1 + 0.35 * np.sin(2 * np.pi * 9 * x) * np.exp(-4 * x)))) * env(x, 0.003, 4.5)
		+ 0.3 * np.sin(2 * phase(260 * (1 + 0.35 * np.sin(2 * np.pi * 9 * x) * np.exp(-4 * x)))) * env(x, 0.003, 6))(t(0.5))
	S["bubbles"] = mix((0, bubble(300, 1200)), (0.07, bubble(400, 1500)), (0.13, bubble(500, 1900)))
	S["bubble_pop"] = mix((0, bubble(420, 1700, 0.07)), (0.0, 0.2 * bp(noise(int(0.01 * SR)), 2000, 6000)))
	S["cuckoo"] = mix((0, flute_note(659, 0.16)), (0.2, flute_note(523, 0.24)))
	S["coo"] = flute_note(587, 0.16)
	S["honk"] = horn(330, 0.22)
	S["double_honk"] = mix((0, horn(350, 0.14)), (0.18, horn(300, 0.2)))
	S["sad_trombone"] = np.concatenate([trombone_note(233, 0.22), trombone_note(220, 0.22), trombone_note(208, 0.5, droop=0.08)])
	S["whoosh"] = whoosh(0.28)
	S["ta_da"] = mix((0, kazoo_note(392, 0.1)), (0.11, kazoo_note(523, 0.35)))
	S["bloop"] = bubble(900, 260, 0.11)
	S["tiptoe"] = mix((0, wood(1500, 0.04)), (0.09, wood(1250, 0.04)))
	S["camera_pop"] = mix((0, 0.6 * bp(noise(int(0.02 * SR)), 2000, 9000) * env(t(0.02), 0.0005, 150, 0.005)),
		(0.05, whoosh(0.12, 1000, 8000)), (0.15, bubble(500, 2000, 0.06)))
	x = t(0.35)
	S["raspberry"] = lp(saw(phase(95 * (1 + 0.1 * np.sin(2 * np.pi * 7 * x))), 30) * (0.6 + 0.4 * np.sin(2 * np.pi * 32 * x)), 1800) * env(x, 0.02, None, 0.06) \
		+ 0.2 * bp(noise(len(x)), 300, 2000) * env(x, 0.02, None, 0.06)
	S["sparkle_squeak"] = mix((0, squeak(2200, 0.12, 0.5)), (0.05, 0.4 * bubble(2000, 4000, 0.05)), (0.1, 0.3 * bubble(2500, 5000, 0.05)))
	x = t(0.3)
	S["rubber_band"] = np.sin(phase(150 + 120 * np.exp(-8 * x) * (1 + np.sin(2 * np.pi * 30 * x)))) * env(x, 0.002, 7)
	S["pop"] = bubble(500, 1400, 0.05)
	missing = set(allSoundNames()) - set(S)
	assert not missing, missing
	for name, sig in S.items():
		save(name, sig)
	print(len(S), "sounds written to", OUT)


if __name__ == "__main__":
	make()
