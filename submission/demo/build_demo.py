"""Build the narrated dashboard demo from narration.json.

Run from the repo root:
    uv run --no-project --python 3.12 --with pillow python submission/demo/build_demo.py

Needs ffmpeg and curl on PATH, and ELEVENLABS_API_KEY in .env. Narration audio is
cached by a hash of its text and voice, so a rerun calls ElevenLabs only for lines
that changed.
"""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
WORK = HERE / "build"
AUDIO = HERE / "audio"
OUT = HERE / "dashboard-demo.mp4"
W, H, FPS = 1920, 1080, 30
BG = "#141414"
LEAD_IN, TAIL = 0.4, 0.8
MIN_SPEED, MAX_SPEED = 0.6, 1.6


def load_env() -> None:
    for line in (REPO / ".env").read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


def run(args: list[str]) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def duration(path: Path) -> float:
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]))


def speech(text: str, voice: str, model: str) -> Path:
    key = hashlib.sha256(f"{voice}|{model}|{text}".encode()).hexdigest()[:16]
    path = AUDIO / f"{key}.mp3"
    if path.exists():
        return path
    body = json.dumps({
        "text": text,
        "model_id": model,
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.25, "use_speaker_boost": True},
    })
    tmp = path.with_suffix(".part")
    code = run([
        "curl", "-sS", "-o", str(tmp), "-w", "%{http_code}",
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128",
        "-H", f"xi-api-key: {os.environ['ELEVENLABS_API_KEY']}",
        "-H", "Content-Type: application/json",
        "--data-binary", body,
    ])
    if code != "200":
        sys.exit(f"ElevenLabs returned {code}: {tmp.read_text(errors='replace')[:300]}")
    tmp.rename(path)
    return path


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    for name in ("/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Helvetica.ttc"):
        if Path(name).exists():
            return ImageFont.truetype(name, size, index=1 if bold else 0)
    return ImageFont.load_default(size)


def card(lines: list[str], path: Path) -> Path:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    styles = [(font(84, True), "#f2f2f2"), (font(44), "#b8b8b8"), (font(38), "#8a8a8a")]
    heights = [110, 70, 60]
    y = H // 2 - sum(heights[: len(lines)]) // 2
    for i, line in enumerate(lines):
        face, color = styles[min(i, 2)]
        width = draw.textlength(line, font=face)
        draw.text(((W - width) / 2, y), line, font=face, fill=color)
        y += heights[min(i, 2)]
    draw.rectangle([W // 2 - 60, y + 30, W // 2 + 60, y + 34], fill="#4f8cff")
    img.save(path)
    return path


# The recording is HDR (PQ, BT.2020, 10-bit). pq_to_sdr_lut.py writes the LUT that maps it to SDR.
LUT = HERE / "pq_to_sdr.cube"
TONEMAP = f"scale=in_color_matrix=bt2020:in_range=tv,format=rgb48le,lut3d={LUT}:interp=tetrahedral,scale=out_color_matrix=bt709:out_range=tv"
SCALE = f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color={BG},fps={FPS},format=yuv420p"


def segment(seg: dict, source: str, voice: str, model: str, index: int) -> Path:
    narration = speech(seg["text"], voice, model)
    target = LEAD_IN + duration(narration) + TAIL
    out = WORK / f"{index:02d}-{seg['id']}.mp4"
    audio = f"[1:a]adelay={int(LEAD_IN * 1000)}:all=1,apad,atrim=0:{target:.3f},aresample=48000[a]"
    if "card" in seg:
        image = card(seg["card"], WORK / f"{seg['id']}.png")
        video_in = ["-loop", "1", "-framerate", str(FPS), "-t", f"{target:.3f}", "-i", str(image)]
        video = f"[0:v]{SCALE},fade=t=in:st=0:d=0.5,fade=t=out:st={target - 0.5:.3f}:d=0.5[v]"
    else:
        clips = seg["clips"]
        total = sum(b - a for a, b in clips)
        speed = min(MAX_SPEED, max(MIN_SPEED, total / target))
        parts, labels = [], []
        for n, (a, b) in enumerate(clips):
            parts.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[c{n}]")
            labels.append(f"[c{n}]")
        joined = "".join(labels) + f"concat=n={len(clips)}:v=1:a=0[j]"
        video = ";".join(parts + [joined]) + (
            f";[j]setpts=PTS/{speed:.4f},{TONEMAP},{SCALE},tpad=stop_mode=clone:stop_duration={target:.3f},"
            f"trim=0:{target:.3f},setpts=PTS-STARTPTS[v]"
        )
        video_in = ["-i", source]
    run([
        "ffmpeg", "-v", "error", "-y", *video_in, "-i", str(narration),
        "-filter_complex", f"{video};{audio}", "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2", "-t", f"{target:.3f}", str(out),
    ])
    return out


def main() -> None:
    load_env()
    spec = json.loads((HERE / "narration.json").read_text())
    voice = os.environ.get("ELEVENLABS_VOICE_OVERRIDE") or spec["voice_id"]
    WORK.mkdir(exist_ok=True)
    AUDIO.mkdir(exist_ok=True)
    pieces = [segment(seg, spec["source"], voice, spec["model_id"], i) for i, seg in enumerate(spec["segments"])]
    listing = WORK / "concat.txt"
    listing.write_text("".join(f"file '{p}'\n" for p in pieces))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
         "-c", "copy", "-movflags", "+faststart", str(OUT)])
    for p in pieces:
        print(f"{p.name}: {duration(p):.1f}s")
    print(f"{OUT}: {duration(OUT):.1f}s, {OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
