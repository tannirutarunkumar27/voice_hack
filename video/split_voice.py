"""Cut ONE recording of you reading the script into the per-line voice clips the video needs.

  python video/split_voice.py my_reading.m4a          # writes video/voice/<id>.wav for every line

You read the lines in docs order (see video/VOICE_SCRIPT.md), leaving a clear pause (2 seconds) between lines.
Earshot (https://github.com/pykeio/earshot, `pip install earshot`) finds where you are speaking; the longest
pauses become the cuts. If the number of pieces is not the number of lines, it says so and stops: re-read the
lines that went wrong, or leave longer pauses. It never changes your voice: it only levels the volume and
rolls off rumble (highpass 90 Hz, loudnorm) before cutting.
Needs ffmpeg, numpy, earshot.
"""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FRAME = 256            # earshot wants exactly 256 samples at 16 kHz = 16 ms
SR = 16000


def run(cmd):
    subprocess.check_call(cmd)


def speech_frames(wav16):
    from earshot import Detector
    raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", str(wav16), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"])
    x = np.frombuffer(raw, dtype=np.int16)
    d = Detector()
    n = len(x) // FRAME
    return np.array([d.predict_i16(x[i * FRAME:(i + 1) * FRAME]) for i in range(n)], dtype=np.float32)


def segments(prob, gap_s, thr=0.5, min_s=0.35):
    fr = FRAME / SR
    on = prob > thr
    segs, start = [], None
    for i, v in enumerate(on):
        if v and start is None: start = i
        if not v and start is not None: segs.append([start, i]); start = None
    if start is not None: segs.append([start, len(on)])
    merged = []
    for s in segs:
        if merged and (s[0] - merged[-1][1]) * fr < gap_s: merged[-1][1] = s[1]
        else: merged.append(s)
    return [(a * fr, b * fr) for a, b in merged if (b - a) * fr >= min_s]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("recording")
    ap.add_argument("--out", default=str(HERE / "voice"))
    ap.add_argument("--script", default=str(HERE / "narration.json"))
    a = ap.parse_args()
    ids = [c["id"] for c in json.load(open(a.script, encoding="utf-8"))]
    out = Path(a.out); out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        norm = Path(td) / "norm.wav"
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.recording, "-vn", "-ac", "1", "-ar", "48000",
             "-af", "highpass=f=90,loudnorm=I=-16:TP=-1.5:LRA=11", str(norm)])
        prob = speech_frames(norm)
        found = None
        for gap in (1.6, 1.4, 1.2, 1.0, 0.85, 0.7, 0.55, 0.45):
            segs = segments(prob, gap)
            if len(segs) == len(ids):
                found = segs; break
        if not found:
            counts = {g: len(segments(prob, g)) for g in (1.6, 1.2, 0.85, 0.55)}
            sys.exit(f"found {counts} pieces for gaps {list(counts)} but the script has {len(ids)} lines. "
                     "Leave 2 seconds of silence between lines, keep background noise low, and read every line once, in order.")
        total = len(prob) * FRAME / SR
        for cid, (s, e) in zip(ids, found):
            s0, e0 = max(0.0, s - 0.15), min(total, e + 0.25)
            run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{s0:.3f}", "-to", f"{e0:.3f}", "-i", str(norm), str(out / f"{cid}.wav")])
    print(f"wrote {len(ids)} clips to {out}")


if __name__ == "__main__":
    main()
