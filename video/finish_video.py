"""Finish YOUR recording of the demo: add a title card and an end card, level the sound, check the 3:00 limit.

  python video/finish_video.py my_recording.mp4                  # -> video/build/MaalCheck_demo_live.mp4
  python video/finish_video.py my_recording.mov --note "Recorded on a Redmi Note 12, Chrome"

It never generates speech or footage. The voice in the result is whatever is in your recording.
Needs ffmpeg and node with playwright (chromium). Cards come from video/cards.js.
"""
import argparse, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
TITLE_S, END_S, LIMIT_S = 3, 5, 180


def probe(path, entry):
    return subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", entry, "-of", "csv=p=0", str(path)], text=True).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("recording")
    ap.add_argument("--note", default="")
    ap.add_argument("--out", default=str(BUILD / "MaalCheck_demo_live.mp4"))
    a = ap.parse_args()
    rec = Path(a.recording)
    if not rec.exists():
        sys.exit(f"not found: {rec}")
    dur = float(probe(rec, "format=duration"))
    total = dur + TITLE_S + END_S
    if total > LIMIT_S:
        sys.exit(f"{total:.0f}s with the cards: over 3:00. Trim your recording to {LIMIT_S - TITLE_S - END_S}s or less first.")
    has_audio = bool(probe(rec, "stream=codec_type").count("audio"))
    if not has_audio:
        sys.exit("no audio track in the recording: record with the microphone on, or the demo has no voice")
    BUILD.mkdir(exist_ok=True)
    subprocess.check_call(["node", str(HERE / "cards.js"), str(BUILD), a.note])
    W, H, R = 1920, 1080, 30
    fit = f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0c1e2c,setsar=1,fps={R},format=yuv420p"
    filt = (f"[0:v]{fit}[t];[1:v]{fit}[m];[2:v]{fit}[e];"
            f"[3:a]atrim=0:{TITLE_S}[ta];[4:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[ma];[5:a]atrim=0:{END_S}[ea];"
            f"[t][ta][m][ma][e][ea]concat=n=3:v=1:a=1[v][a]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-loop", "1", "-t", str(TITLE_S), "-i", str(BUILD / "title.png"),
           "-i", str(rec),
           "-loop", "1", "-t", str(END_S), "-i", str(BUILD / "end.png"),
           "-f", "lavfi", "-t", str(TITLE_S), "-i", "anullsrc=r=48000:cl=stereo",
           "-i", str(rec),
           "-f", "lavfi", "-t", str(END_S), "-i", "anullsrc=r=48000:cl=stereo",
           "-filter_complex", filt, "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", a.out]
    subprocess.check_call(cmd)
    print("wrote", a.out, f"({total:.0f}s)")


if __name__ == "__main__":
    main()
