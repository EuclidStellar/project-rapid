#!/usr/bin/env python3
"""Build screen-recording style draft videos: slides + narration audio.

Slides are rendered as images, narration is synthesized per slide so
timing syncs, then ffmpeg assembles each video. Draft only: record your
own voice over these visuals for the final submission.
"""
from __future__ import annotations

import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "video"
VOICE = "avocado_v2:vd2_r8_rep5k_3220_v068_28k_g5k"  # masculine, Indian, resolute
W, H = 1920, 1080
BG = (8, 32, 24)
PANEL = (13, 51, 38)
ACCENT = (64, 224, 160)
TEXT = (240, 248, 244)
MUTED = (170, 200, 186)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def slide(title: str, bullets: list[str], footer: str, mono: bool = False) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 14], fill=ACCENT)
    d.text((90, 70), "RAPIDFLARE  ·  NVIDIA MARKETPLACE DEMO", font=font(BOLD, 30), fill=ACCENT)
    y = 140
    for line in textwrap.wrap(title, 42):
        d.text((90, y), line, font=font(BOLD, 64), fill=TEXT)
        y += 78
    y += 30
    d.rounded_rectangle([80, y - 20, W - 80, H - 130], radius=24, fill=PANEL)
    body_font = font(MONO if mono else REG, 36 if mono else 40)
    wrap = 72 if mono else 62
    for b in bullets:
        lines = textwrap.wrap(b, wrap)
        for i, line in enumerate(lines):
            prefix = "•  " if i == 0 and not mono else "   "
            d.text((130, y), prefix + line, font=body_font, fill=TEXT)
            y += 52
        y += 18
    d.text((90, H - 80), footer + "  ·  Narration: my cloned voice, synthetic", font=font(REG, 28), fill=MUTED)
    return img


VIDEOS = {
    "loom1_voice": [
        ("Pre-sales demo for NVIDIA Marketplace",
         ["Prospect sells Jetson modules and partner systems",
          "Pain: repeat spec, comparison and lookup questions",
          "Build: 20 datasheets to a cited, filterable catalogue"],
         "Walkthrough: how it was built"),
        ("First principles schema",
         ["Typed numbers where customers filter",
          "Base vs Super mode: separate columns",
          "INT8 TOPS vs FP4 TFLOPS: separate columns",
          "Device temp vs module temp: separate columns",
          "Blank = not stated. Never zero, never a guess"],
         "Catalogue sheet, 20 products"),
        ("Deterministic pipeline, no LLM calls",
         ["$ python src/pipeline.py",
          "Products: 20  Spec rows: 466  Warnings: 0",
          "Extraction: 0.25s (81 PDFs/s, parallel)",
          "1,000 datasheets: about 15s end to end",
          "Every value: source datasheet + page"],
         "Sources sheet = provenance layer", True),
        ("Filter query, with the traps flagged",
         ["Need: 2+ MIPI cameras, PoE, 60 C or more",
          "Aetina AIB-MN33-S1: fits, temp depends on power mode",
          "Seeed reComputer J2012: fits, but EOL, needs airflow",
          "Agent flags both before anyone quotes"],
         "Demo query 3 of 5"),
        ("The refusal is the product",
         ["Price, lead time, warranty: in no datasheet",
          "Agent refuses plainly, routes to sales",
          "Offers a spec shortlist instead",
          "Fluent is easy. Verified is the wedge"],
         "Demo query 5 of 5"),
        ("Shortcomings and automation plan",
         ["Layout profiles per manufacturer",
          "Schema mapping with a human approval gate",
          "Coverage and drift checks every run",
          "5 queries as regression evals, refusal cases included",
          "One workflow end to end, honest about its edges"],
         "Thank you"),
    ],
    "loom2_voice": [
        ("Your agent, on your products",
         ["Built from your own datasheets",
          "Every answer carries its source",
          "Repeat questions answered in seconds"],
         "Simulated demo call, NVIDIA Marketplace"),
        ("Lookup, with citation",
         ["Jetson AGX Orin 64GB",
          "64 GB LPDDR5, 204.8 GB/s bandwidth",
          "Power envelope 15 to 60 W",
          "275 TOPS base, no Super value stated",
          "Source: datasheet p.1, every value"],
         "Demo query 1: lookup"),
        ("Compare, honestly",
         ["Orin NX 16GB vs Orin Nano 8GB",
          "TOPS base 100 vs 40, Super 157 vs 67",
          "Bandwidth 102 vs 68 GB/s",
          "Power base 10-25 W vs 7-15 W",
          "Clear pick for each constraint"],
         "Demo query 2: compare"),
        ("Filter, traps flagged",
         ["2+ MIPI cameras, PoE, 60 C or more",
          "Aetina fits, temp depends on power mode",
          "Seeed fits, but EOL and needs airflow",
          "Flagged before your team quotes"],
         "Demo query 3: filter"),
        ("Recommend, basis stated",
         ["Humanoid: Jetson AGX Thor T5000",
          "128 GB LPDDR5X, 273 GB/s",
          "2070 FP4 TFLOPS and 1035 TOPS, stated separately",
          "Asks power, thermal, module vs system"],
         "Demo query 4: recommend"),
        ("Refusal, then handoff",
         ["Price and lead time: not in datasheets",
          "Agent refuses, routes to sales with shortlist",
          "Verified answers engineers can stand behind",
          "Thousands of datasheets, not twenty"],
         "Demo query 5: cannot answer"),
    ],
}


def narration_sections() -> dict[str, list[str]]:
    text = (ROOT / "docs" / "NARRATION.md").read_text()
    parts = text.split("## Video 2")[0], "## Video 2" + text.split("## Video 2")[1]
    out = {}
    for name, part in zip(["loom1_voice", "loom2_voice"], parts):
        sections = []
        for chunk in part.split("### Slide")[1:]:
            body = chunk.split("\n", 1)[1].strip()
            sections.append(" ".join(body.split()))
        out[name] = sections
    return out


def tts(text: str, out: Path) -> None:
    # Gaurav's own cloned voice: euclidstellar/gaurav-voice on Hugging Face,
    # served by his storyteller endpoint as 24 kHz 16-bit PCM.
    import json as _json
    import urllib.request
    req = urllib.request.Request(
        "https://gaurav.bar/api/speak",
        data=_json.dumps({"text": text}).encode(),
        headers={"Content-Type": "application/json"})
    pcm = urllib.request.urlopen(req, timeout=300).read()
    raw = out.with_suffix(".pcm")
    raw.write_bytes(pcm)
    subprocess.run(
        ["ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1",
         "-i", str(raw), str(out)], check=True, capture_output=True)


def duration(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def build(name: str, slides: list, narrations: list[str]) -> Path:
    work = OUT / name
    work.mkdir(parents=True, exist_ok=True)
    segments = []
    for i, ((title, bullets, footer, *rest), narration) in enumerate(zip(slides, narrations)):
        img_path = work / f"slide{i}.png"
        slide(title, bullets, footer, mono=bool(rest)).save(img_path)
        audio = work / f"audio{i}.mp3"
        if not audio.exists():
            tts(narration, audio)
        seg = work / f"seg{i}.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-loop", "1", "-i", str(img_path), "-i", str(audio),
             "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac",
             "-pix_fmt", "yuv420p", "-r", "30", "-shortest", str(seg)],
            check=True, capture_output=True)
        segments.append(seg)
        print(name, i, f"{duration(audio):.1f}s")
    listing = work / "concat.txt"
    listing.write_text("".join(f"file '{s.name}'\n" for s in segments))
    final = OUT / f"{name}.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
         "-c", "copy", str(final)], check=True, capture_output=True, cwd=work)
    print("Wrote", final, f"{duration(final):.1f}s")
    return final


if __name__ == "__main__":
    narrations = narration_sections()
    for name, slides in VIDEOS.items():
        build(name, slides, narrations[name])
