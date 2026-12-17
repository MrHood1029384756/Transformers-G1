import math
import os
import random
import struct
import subprocess
import wave

from PIL import Image, ImageDraw

BASE = os.path.join("src", "main", "resources", "assets", "transformers_g1")
BLOCK_TEX = os.path.join(BASE, "textures", "block")
SOUND_DIR = os.path.join(BASE, "sounds", "music")
TMP = "build/tmp_sounds"

os.makedirs(BLOCK_TEX, exist_ok=True)
os.makedirs(SOUND_DIR, exist_ok=True)
os.makedirs(TMP, exist_ok=True)


def gradient(draw, x0, y0, x1, y1, top, bottom):
    for y in range(y0, y1):
        t = (y - y0) / max(1, (y1 - y0 - 1))
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,)
        draw.line([(x0, y), (x1 - 1, y)], fill=c)


def make_energon_cube(path):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    gradient(d, 1, 1, 15, 15, (172, 92, 240), (86, 22, 160))
    d.rectangle([0, 0, 15, 15], outline=(38, 8, 72, 255), width=1)
    d.rectangle([4, 4, 11, 11], fill=(226, 168, 255, 255))
    d.rectangle([6, 6, 9, 9], fill=(255, 236, 255, 255))
    d.point([(3, 3), (12, 3), (3, 12), (12, 12)], fill=(255, 224, 255, 255))
    img.save(path)


def make_soundwave_player(path):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    gradient(d, 1, 1, 15, 15, (54, 64, 82), (18, 24, 34))
    d.rectangle([0, 0, 15, 15], outline=(8, 10, 16, 255), width=1)
    d.rectangle([2, 4, 13, 7], fill=(64, 220, 255, 255))
    d.rectangle([4, 5, 8, 6], fill=(210, 250, 255, 255))
    for i, x in enumerate(range(3, 13, 2)):
        h = [3, 5, 2, 4, 6][i]
        d.rectangle([x, 13 - h, x, 12], fill=(120, 160, 200, 255))
    img.save(path)


make_energon_cube(os.path.join(BLOCK_TEX, "energon_cube.png"))
make_soundwave_player(os.path.join(BLOCK_TEX, "soundwave_player.png"))
print("Текстуры блоков созданы.")


SR = 22050


def write_wav(path, samples):
    with wave.open(path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        frames = bytearray()
        for s in samples:
            s = max(-1.0, min(1.0, s))
            frames += struct.pack("<h", int(s * 32000))
        w.writeframes(bytes(frames))


def tone(freq, dur, vol=0.5, kind="sine"):
    out = []
    n = int(SR * dur)
    for i in range(n):
        t = i / SR
        if kind == "sine":
            v = math.sin(2 * math.pi * freq * t)
        elif kind == "square":
            v = 1.0 if math.sin(2 * math.pi * freq * t) > 0 else -1.0
        else:
            v = math.sin(2 * math.pi * freq * t) + 0.4 * math.sin(4 * math.pi * freq * t)
        env = min(1.0, i / (SR * 0.01), (n - i) / (SR * 0.03))
        out.append(v * vol * env)
    return out


def mix(*tracks):
    n = max(len(t) for t in tracks)
    out = [0.0] * n
    for tr in tracks:
        for i, s in enumerate(tr):
            out[i] += s
    return out


def concat(*tracks):
    out = []
    for t in tracks:
        out += list(t)
    return out


def silence(dur):
    return [0.0] * int(SR * dur)


def note_seq(notes, step, kind="square", vol=0.35):
    out = []
    for f in notes:
        if f is None:
            out += silence(step)
        else:
            out += tone(f, step, vol, kind)
    return out


def kick(dur=0.12, vol=0.8):
    out = []
    n = int(SR * dur)
    for i in range(n):
        t = i / SR
        f = 110 * math.exp(-t * 22)
        out.append(math.sin(2 * math.pi * f * t) * vol * math.exp(-t * 9))
    return out


def hat(dur=0.05, vol=0.25, seed=1):
    rng = random.Random(seed)
    n = int(SR * dur)
    return [rng.uniform(-1, 1) * vol * math.exp(-i / SR * 60) for i in range(n)]


def drums(bars, bpm, seed=7):
    beat = 60.0 / bpm
    out = []
    for b in range(bars):
        for beat_i in range(4):
            seg = silence(beat)
            if beat_i % 2 == 0:
                k = kick(vol=0.7)
                seg = mix(seg, k + silence(beat - len(k) / SR))
            if beat_i % 2 == 1:
                h = hat(seed=seed + beat_i)
                seg = mix(seg, h + silence(beat - len(h) / SR))
            out += seg
    return out


def render_track(name, bars, bpm, melody, bass, seed):
    beat = 60.0 / bpm
    melody = note_seq(melody, beat / 2, "square", 0.3)
    bass = note_seq(bass, beat, "saw", 0.4)
    dr = drums(bars, bpm, seed)
    n = max(len(melody), len(bass), len(dr))
    track = mix(melody + [0.0] * (n - len(melody)),
                bass + [0.0] * (n - len(bass)),
                dr + [0.0] * (n - len(dr)))
    gain = 0.9 / max(1e-6, max(abs(s) for s in track))
    track = [s * gain for s in track]
    wav = os.path.join(TMP, name + ".wav")
    write_wav(wav, track)
    ogg = os.path.join(SOUND_DIR, name + ".ogg")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", ogg], check=True)
    os.remove(wav)
    print("  ", ogg)


A = 220.0


def n(semi, base=A):
    return base * (2 ** (semi / 12.0))


print("Синтез музыки (Saundwave player):")
render_track(
    "soundwave_theme", 4, 112,
    [n(0), n(3), n(7), n(10), n(7), n(3), n(0), None,
     n(-2), n(1), n(5), n(8), n(5), n(1), n(-2), None],
    [n(-12), n(-12), n(-5), n(-5), n(-10), n(-10), n(-3), n(-3)],
    11)
render_track(
    "decepticon_march", 4, 96,
    [n(-5), n(-5), n(2), n(-5), n(3), n(2), n(-1), None,
     n(-7), n(-7), n(0), n(-7), n(2), n(0), n(-3), None],
    [n(-17), n(-17), n(-10), n(-10), n(-19), n(-19), n(-12), n(-12)],
    23)
render_track(
    "autobot_harmony", 4, 120,
    [n(5), n(9), n(12), n(16), n(12), n(9), n(5), None,
     n(7), n(10), n(14), n(17), n(14), n(10), n(7), None],
    [n(-7), n(-7), n(0), n(0), n(-5), n(-5), n(2), n(2)],
    31)


def whoosh(path):
    rng = random.Random(42)
    out = []
    dur = 1.1
    n = int(SR * dur)
    for i in range(n):
        t = i / SR
        f = 300 + 1400 * math.sin(t / dur * math.pi)
        v = math.sin(2 * math.pi * f * t) * 0.4 + rng.uniform(-1, 1) * 0.25
        env = math.sin(t / dur * math.pi) ** 1.5
        out.append(v * env * 0.8)
    wav = os.path.join(TMP, "ratchet_transform.wav")
    write_wav(wav, out)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "3",
                    os.path.join(BASE, "sounds", "ratchet_transform.ogg")], check=True)
    os.remove(wav)


def chime(path):
    out = mix(tone(n(24), 0.5, 0.35, "saw"), tone(n(31), 0.5, 0.25, "saw"),
              tone(n(36), 0.6, 0.2, "sine"))
    out = [s * (math.exp(-i / SR * 3.2)) for i, s in enumerate(out)]
    wav = os.path.join(TMP, "energon_pickup.wav")
    write_wav(wav, out)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "3",
                    os.path.join(BASE, "sounds", "energon_pickup.ogg")], check=True)
    os.remove(wav)


print("Синтез эффектов:")
whoosh("ratchet_transform")
chime("energon_pickup")
print("ГОТОВО: звуки сгенерированы.")
