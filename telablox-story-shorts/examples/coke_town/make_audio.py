"""Synth SFX + SFX mix + subtitles. Output: sfx/mix.wav, subs.ass"""
import os, json, wave, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__)); SR = 44100
W = os.path.join(D, "sfx", "wav")

def save(name, a):
    a = np.clip(a, -1, 1); w = wave.open(os.path.join(W, name + ".wav"), "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes()); w.close()

rng = np.random.default_rng(1)
def click(dur=0.025, f=2500, decay=180):
    t = np.arange(int(SR * dur)) / SR
    return (np.sin(2 * np.pi * f * t) * 0.6 + rng.normal(0, 0.4, t.size)) * np.exp(-t * decay)

# clock: tick-tock, 1 per second, 30 s
clock = np.zeros(SR * 30)
for s in range(30):
    c = click(0.03, 3200 if s % 2 else 2600, 220) * 0.5; i = s * SR; clock[i:i + c.size] += c
save("clock", clock)
# teeth chatter: 9 clacks/s for 1.4 s
ch = np.zeros(int(SR * 1.4))
for k in range(13):
    c = click(0.02, 4200, 300) * rng.uniform(0.6, 1.0); i = int(k / 9 * SR) + rng.integers(0, 300); ch[i:i + c.size] += c
save("chatter", ch)
# freezer hum + hiss 3.6 s
t = np.arange(int(SR * 3.6)) / SR
hum = (0.25 * np.sin(2 * np.pi * 60 * t) + 0.12 * np.sin(2 * np.pi * 120 * t) + 0.05 * rng.normal(0, 1, t.size))
hum *= np.minimum(1, t / 0.4) * np.minimum(1, (3.6 - t) / 0.6)
save("hum", hum)
# sub-bass hit 2.5 s (pitch drop)
t = np.arange(int(SR * 2.5)) / SR
f = 55 * np.exp(-t * 0.6); ph = 2 * np.pi * np.cumsum(f) / SR
save("subhit", np.sin(ph) * np.exp(-t * 1.4) * 0.9 + rng.normal(0, 1, t.size) * np.exp(-t * 25) * 0.3)

# ---------------------------------------------------------------- mix plan: (file, start, volume, extra filter)
# stomach growl (synth): low wobbling rumble 0.9 s
t = np.arange(int(SR * 0.9)) / SR
f = 70 + 25 * np.sin(2 * np.pi * 7 * t) + 30 * t
st = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * t)) + rng.normal(0, 0.15, t.size)
save("stomach", st * np.minimum(1, t / 0.08) * np.minimum(1, (0.9 - t) / 0.25) * 0.8)

PLAN = [   # Coke Town: one meme SFX per punchline, starts = word time - clip onset
    ("can-open", 2.51, 0.6, "atrim=0:1.3,afade=t=out:st=1.0:d=0.3"),
    ("explosion-meme", 7.33, 0.55, "atrim=0:1.6,afade=t=out:st=1.2:d=0.4"),
    ("squish", 10.15, 2.5, ""),
    ("ding", 15.18, 0.45, "atrim=0:0.7"),
    ("gulp", 20.85, 0.9, ""),
    ("burp", 26.86, 0.6, ""),
    ("metal-pipe-clang", 32.45, 0.55, "afade=t=out:st=1.8:d=0.9"),
    ("ka-ching", 35.66, 0.5, "atrim=0:1.4,afade=t=out:st=1.0:d=0.4"),
    ("toilet-flush", 40.93, 0.5, "atrim=0:2.4,afade=t=out:st=1.6:d=0.8"),
    ("hallelujah", 49.10, 0.45, ""),
    ("ghost", 51.95, 0.4, "atrim=0:0.9,afade=t=out:st=0.6:d=0.3"),
    ("record-scratch", 53.10, 0.5, "atrim=0:0.5"),
    ("stomach", 57.80, 0.8, ""),
    ("vine-boom", 61.92, 0.85, ""),
    ("noooo", 65.36, 0.5, ""),
    ("dun-dun-dun", 68.86, 0.45, "atrim=0:2.6,afade=t=out:st=1.8:d=0.8"),
    ("windows-xp-error", 72.83, 0.9, ""),
    ("boowomp", 81.20, 0.75, ""),
    ("oh-yeah", 82.98, 0.6, "atrim=0:1.0,afade=t=out:st=0.85:d=0.15"),
    ("bruh-sound-effect", 85.42, 0.6, "atrim=0.58:1.6,asetpts=PTS-STARTPTS,afade=t=out:st=0.85:d=0.15"),
]

LOOP = float(os.environ.get("LOOP_LEN", "86.5"))   # loops: "Never heard of it." -> "In this town..."
MUSIC_VOL = float(os.environ.get("MUSIC_VOL", "0.6"))

def build_mix():
    args = ["ffmpeg", "-v", "error", "-y", "-i", os.path.join(D, "audio", "narration.mp3"), "-i", os.path.join(W, "music.wav")]
    fl = [f"[0:a]aresample=44100,pan=mono|c0=0.5*c0+0.5*c1,apad=whole_dur={LOOP},asplit=2[n][nsc]",
          # music bed ducks a few dB under the voice, like the reference shorts
          f"[1:a]volume={MUSIC_VOL}[mu]", "[mu][nsc]sidechaincompress=threshold=0.04:ratio=3:attack=30:release=450:makeup=1[m]"]
    labels = ["[n]", "[m]"]
    for i, (f, st, vol, extra) in enumerate(PLAN):
        args += ["-i", os.path.join(W, f + ".wav")]
        chain = (extra + "," if extra else "") + f"volume={vol},adelay={int(st * 1000)}|{int(st * 1000)}"
        fl.append(f"[{i + 2}:a]{chain}[s{i}]"); labels.append(f"[s{i}]")
    fl.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=first,atrim=0:{LOOP},alimiter=limit=0.95[out]")
    args += ["-filter_complex", ";".join(fl), "-map", "[out]", "-ac", "2", "-ar", "44100", os.path.join(D, "sfx", "mix.wav")]
    subprocess.run(args, check=True)

# ---------------------------------------------------------------- subtitles (one word at a time)
HOT = {"COKE", "WATER.", "BIGGER.", "STUCK", "TEN", "FLAVOR.", "ENOUGH.", "TWENTY-FIVE", "DEAL.", "BONES,", "DOWN.", "MILLIONAIRE.",
       "YACHT.", "TOILET.", "BROWN.", "GHOST", "DROPPED", "STOMACH,", "TEETH.", "PHONE.", "DRINK.", "COLORS.", "TOILETS.",
       "SPOON.", "SECOND", "WATER?"}

def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

def build_subs():
    words = json.load(open(os.path.join(D, "audio", "words.json")))
    for w in words:
        w["w"] = w["w"].lstrip("_").replace("25", "twenty-five")
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,Arial Black,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,0,0,1,7,4,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    out = []
    for i, w in enumerate(words):
        s = w["s"]; e = words[i + 1]["s"] if i + 1 < len(words) else w["e"] + 0.4
        if e - w["e"] > 0.35: e = w["e"] + 0.25
        txt = w["w"].strip().upper()
        col = r"\c&H00D7FF&" if txt in HOT else ""
        pop = r"{\an5\pos(540,1190)\fscx80\fscy80\t(0,80,\fscx108\fscy108)\t(80,140,\fscx100\fscy100)" + col + "}"
        out.append(f"Dialogue: 0,{ts(s)},{ts(e)},W,,0,0,0,,{pop}{txt}")
    open(os.path.join(D, "subs.ass"), "w", encoding="utf-8").write(hdr + "\n".join(out) + "\n")
    return len(out)

build_mix(); print("mix ok"); print("subs", build_subs())
