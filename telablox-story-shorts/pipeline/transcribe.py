"""Word-level timings for the recorded narration (faster-whisper, CPU). Every cut, subtitle and SFX is timed from this.
usage: python transcribe.py path/to/recording.mp3   -> audio/narration.mp3, audio/narr16k.wav, audio/words.json
needs: pip install faster-whisper ; narration.txt (the script) is used as a prompt so the words come out right."""
import sys, os, wave, json, shutil, subprocess
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D); os.makedirs("audio", exist_ok=True)
src = sys.argv[1]
if os.path.abspath(src) != os.path.abspath("audio/narration.mp3"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ar", "44100", "audio/narration.mp3"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "audio/narration.mp3", "-ac", "1", "-ar", "16000", "audio/narr16k.wav"], check=True)
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
w = wave.open("audio/narr16k.wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
prompt = open("narration.txt", encoding="utf-8").read().replace("[long pause]", "").replace("[pause]", "")
segs, _ = m.transcribe(a, word_timestamps=True, initial_prompt=prompt)
words = [dict(w=x.word.strip(), s=round(x.start, 2), e=round(x.end, 2)) for s in segs for x in s.words]
json.dump(words, open("audio/words.json", "w"), indent=0)
for x in words: print(f"{x['s']:6.2f} {x['e']:6.2f} {x['w']}")
print("duration", round(len(a) / 16000, 2), "s")
