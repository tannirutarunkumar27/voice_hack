"""Build the demo video from the presenter's own recorded voice.

  python video/cut_user_voice.py my_recording.mp3     # once: cut the clips into video/voice/
  python video/make_user_video.py                     # -> video/build/MaalCheck_demo_voice.mp4

The recorder drives the real app (the ten-second round, Hold or tap to speak) paced to the presenter's clips.
A scripted stand-in plays the browser speech engine, and the video says so on screen. No synthetic voice is used.
Needs ffmpeg, node + playwright (chromium).
"""
import json, os, subprocess, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = HERE / "build"
VOX = HERE / "voice"
PORT = 8025
IDS = ["h1", "o0", "o1", "r0", "d2", "p4", "s5", "f1", "r1", "v1"]


def duration(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))


def main():
    BUILD.mkdir(exist_ok=True)
    missing = [i for i in IDS if not (VOX / f"{i}.wav").exists()]
    if missing:
        sys.exit("missing voice clips " + ", ".join(missing) + ": run cut_user_voice.py first")
    durs = {i: duration(VOX / f"{i}.wav") for i in IDS}
    json.dump(durs, open(BUILD / "durations_user.json", "w"))
    for p in BUILD.glob("demo_user.db*"):
        p.unlink()
    env = dict(os.environ, MAALCHECK_DB=str(BUILD / "demo_user.db"))
    env.pop("MAALCHECK_PIN", None)
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(PORT)], cwd=ROOT, env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/health", timeout=1); break
            except Exception:
                time.sleep(0.5)
        for p in BUILD.glob("*.webm"):
            p.unlink()
        r = subprocess.run(["node", str(HERE / "record_user.js")], cwd=ROOT,
                           env=dict(os.environ, BASE=f"http://127.0.0.1:{PORT}", OUT=str(BUILD), DURS=str(BUILD / "durations_user.json")))
        if r.returncode:
            sys.exit("recording failed")
    finally:
        srv.terminate()
    tl = json.load(open(BUILD / "timeline.json"))
    total = tl["total"]
    print(f"video length {total:.1f}s")
    if total > 180:
        sys.exit(f"over 3:00 ({total:.1f}s)")
    inputs, filt, labels = [], [], []
    for i, c in enumerate(tl["timeline"]):
        inputs += ["-i", str(VOX / f"{c['id']}.wav")]
        ms = int(c["start"] * 1000) + 100
        filt.append(f"[{i+1}:a]adelay={ms}|{ms}[a{i}]")
        labels.append(f"[a{i}]")
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.95,apad=whole_dur={total:.2f}[aout]")
    out = BUILD / "MaalCheck_demo_voice.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", tl["video"], *inputs, "-filter_complex", ";".join(filt),
                           "-map", "0:v", "-map", "[aout]", "-t", f"{total:.2f}", "-r", "25", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)])
    print("wrote", out, f"{out.stat().st_size/1e6:.1f} MB", f"{duration(out):.1f}s")


if __name__ == "__main__":
    main()
