"""Build the per-scene voice clips from the presenter's own continuous recording.

  python video/cut_user_voice.py "/path/to/recording.mp3"      # -> video/voice/*.wav + video/voice/round.json

The presenter read the run-of-show table in one take, including its stage directions. This keeps the words meant
for the audience (narration and the spoken Hindi lines) and drops the stage directions. Cut points were found with
Earshot (voice activity detection) and checked against an offline Whisper transcript. Nothing is generated or
altered except: highpass 90 Hz, RNNoise denoise (mix 0.7), loudness levelling, and 15 ms fades at each cut.
The pause between the spoken lines of the ten-second round is trimmed to one second.
"""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
OUT = HERE / "voice"

# seconds in the original recording (start, end) for each scene's clip
CUTS = {
    "h1": (6.38, 23.2),      # problem and what MaalCheck does
    "o0": (23.9, 25.75),     # "Let us see. Open."
    "o1": (30.35, 38.7),     # the screen repaints for the shop; challan quantities hidden
    "d2": (64.45, 75.6),     # clean lines saved; torn cartons ask; "I tap among"
    "p4": (79.15, 81.05),    # spoken: biscuit das carton (hold to speak)
    "s5": (87.18, 95.65),    # ordered 12, challan 10, supplier is short
    "f1": (103.75, 108.8),   # a mistake: fix on the keypad
    "r1": (110.05, 121.55),  # objection draft never sent; wholesale trader, no due date
    "v1": (121.9, 126.1),    # the supplier checks the code
}
# the ten-second round: three spoken Hindi lines with a one-second pause between them
ROUND_LINES = [(46.68, 48.8), (50.48, 52.25), (53.88, 56.5)]
ROUND_GAPS = [(48.9, 49.9), (52.4, 53.4)]


def sh(cmd):
    subprocess.check_call(cmd)


def main():
    src = sys.argv[1]
    BUILD.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
    norm = BUILD / "user_norm.wav"
    af = "highpass=f=90"
    if (BUILD / "bd.rnnn").exists():
        af += f",arnndn=m={BUILD / 'bd.rnnn'}:mix=0.7"
    af += ",loudnorm=I=-16:TP=-1.5:LRA=11"
    sh(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vn", "-ac", "1", "-ar", "48000", "-af", af, str(norm)])
    for cid, (a, b) in CUTS.items():
        d = b - a
        sh(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a}", "-to", f"{b}", "-i", str(norm),
            "-af", f"afade=t=in:d=0.015,afade=t=out:st={d-0.03:.3f}:d=0.03", str(OUT / f"{cid}.wav")])
    # the round: line, gap, line, gap, line
    pieces = []
    for i, (a, b) in enumerate(ROUND_LINES):
        pieces.append(("line", a, b))
        if i < len(ROUND_GAPS): pieces.append(("gap", *ROUND_GAPS[i]))
    inputs, parts, t, offsets = [], [], 0.0, []
    for i, (kind, a, b) in enumerate(pieces):
        inputs += ["-ss", f"{a}", "-to", f"{b}", "-i", str(norm)]
        parts.append(f"[{i}:a]afade=t=in:d=0.015,afade=t=out:st={max(b-a-0.03,0):.3f}:d=0.03[a{i}]")
        if kind == "line": offsets.append({"at": round(t, 3), "dur": round(b - a, 3)})
        t += b - a
    flt = ";".join(parts) + ";" + "".join(f"[a{i}]" for i in range(len(pieces))) + f"concat=n={len(pieces)}:v=0:a=1[o]"
    sh(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", flt, "-map", "[o]", str(OUT / "r0.wav")])
    json.dump({"total": round(t, 3), "lines": offsets}, open(OUT / "round.json", "w"))
    print("wrote", len(CUTS) + 1, "clips to", OUT, "round", round(t, 2), "s")


if __name__ == "__main__":
    main()
