"""Builds the demo video: synthetic narrator and shopkeeper voices + a scripted recording of the real app.

  python video/make_video.py            # writes video/build/MaalCheck_demo.mp4

Needs: ffmpeg, node + playwright (chromium), and `pip install kokoro-onnx soundfile`, plus the two
Kokoro model files (kokoro-v1.0.int8.onnx, voices-v1.0.bin from the kokoro-onnx GitHub release)
at KOKORO_DIR (default /tmp/tts as kokoro.onnx and voices.bin). Nothing here is part of the app.

The narration voice is synthetic. To use your own voice instead, record each clip in
narration.json to build/<id>.wav (same order and rough length) and run with --no-synth.
The recording TYPES the sample lines (a headless machine has no microphone) and says so on screen.
"""
import hashlib, json, os, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUILD = HERE / "build"
KDIR = Path(os.environ.get("KOKORO_DIR", "/tmp/tts"))
VOICES = {"narrator": ("af_heart", "en-us", 1.0), "shop": ("hm_omega", "hi", 0.95)}
PORT = 8023


def synth(clips):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(str(KDIR / "kokoro.onnx"), str(KDIR / "voices.bin"))
    for c in clips:
        wav = BUILD / f"{c['id']}.wav"
        stamp = BUILD / f"{c['id']}.txt"
        voice, lang, speed = VOICES[c.get("voice", "narrator")]
        key = hashlib.sha1((voice + lang + str(speed) + c["text"]).encode()).hexdigest()
        if wav.exists() and stamp.exists() and stamp.read_text() == key:
            continue
        s, sr = k.create(c["text"], voice=voice, speed=speed, lang=lang)
        sf.write(wav, s, sr)
        stamp.write_text(key)


def duration(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)])
    return float(out)


def main():
    BUILD.mkdir(exist_ok=True)
    clips = json.load(open(HERE / "narration.json", encoding="utf-8"))
    human = "--human" in sys.argv
    vox = HERE / "voice" if human else BUILD
    if human:
        missing = [c["id"] for c in clips if not (vox / f"{c['id']}.wav").exists()]
        if missing:
            sys.exit("missing voice clips: " + ", ".join(missing) + " (run split_voice.py on your recording first)")
    elif "--no-synth" not in sys.argv:
        synth(clips)
    durs = {c["id"]: duration(vox / f"{c['id']}.wav") for c in clips}
    json.dump(durs, open(BUILD / "durations.json", "w"))
    print(f"speech total {sum(durs.values()):.1f}s over {len(clips)} clips")

    db = BUILD / "demo.db"
    for p in BUILD.glob("demo.db*"):
        p.unlink()
    env = dict(os.environ, MAALCHECK_DB=str(db))
    rec_env = dict(os.environ, VOICE_MODE="human") if human else dict(os.environ)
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
        r = subprocess.run(["node", str(HERE / "record.js")], cwd=ROOT,
                           env=dict(rec_env, BASE=f"http://127.0.0.1:{PORT}", OUT=str(BUILD), DURS=str(BUILD / "durations.json")))
        if r.returncode:
            sys.exit("recording failed")
    finally:
        srv.terminate()

    tl = json.load(open(BUILD / "timeline.json"))
    total = tl["total"]
    print(f"video length {total:.1f}s")
    if total > 180:
        sys.exit(f"over 3:00 ({total:.1f}s): shorten narration.json")
    inputs, filt, labels = [], [], []
    for i, c in enumerate(tl["timeline"]):
        inputs += ["-i", str(vox / f"{c['id']}.wav")]
        ms = int(c["start"] * 1000) + 150
        filt.append(f"[{i+1}:a]adelay={ms}|{ms},volume=1.0[a{i}]")
        labels.append(f"[a{i}]")
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.95,apad=whole_dur={total:.2f}[aout]")
    out = BUILD / "MaalCheck_demo.mp4"
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", tl["video"], *inputs, "-filter_complex", ";".join(filt),
                           "-map", "0:v", "-map", "[aout]", "-t", f"{total:.2f}", "-r", "25", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out)])
    print("wrote", out, f"{out.stat().st_size/1e6:.1f} MB", f"{duration(out):.1f}s")


if __name__ == "__main__":
    main()
