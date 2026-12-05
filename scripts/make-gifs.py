"""Render one accelerated GIF per generation from metrics/runs.jsonl and logs/.

The GIF is a redrawn timeline of the recorded run, not a screen recording: the
stage lines and the elapsed time come from the log the pipeline wrote.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 960, 540
BG = (16, 18, 24)
FG = (218, 222, 230)
DIM = (110, 118, 132)
ACCENT = (215, 25, 32)
BAR = (40, 44, 54)

LINE_RE = re.compile(r"^\s*([0-9.]+)s\s+(.*)$")


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in ("consola.ttf", "CascadiaMono.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def parse_log(path: Path) -> list[tuple[float, str]]:
    events: list[tuple[float, str]] = []
    if not path.exists():
        return events
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        match = LINE_RE.match(line)
        if match:
            events.append((float(match.group(1)), match.group(2).strip()))
    return events


def draw_frame(stage: str, elapsed: float, total: float, done: list[str],
               headline: str, sub: str, stats: str) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title_font = load_font(22)
    mono = load_font(20)
    small = load_font(15)

    d.rectangle([0, 0, W, 46], fill=(24, 27, 35))
    d.text((20, 12), "beesum-min", font=title_font, fill=FG)
    d.text((W - 20, 16), sub, font=small, fill=DIM, anchor="ra")

    d.text((24, 74), headline, font=mono, fill=FG)

    y = 128
    for line in done[-9:]:
        d.text((24, y), line, font=small, fill=DIM)
        y += 24
    if stage:
        d.text((24, y), stage, font=small, fill=FG)

    ratio = 0.0 if total <= 0 else min(1.0, elapsed / total)
    bar_y = H - 96
    d.rectangle([24, bar_y, W - 24, bar_y + 14], fill=BAR)
    d.rectangle([24, bar_y, 24 + int((W - 48) * ratio), bar_y + 14], fill=ACCENT)
    d.text((24, bar_y + 24), f"{elapsed:5.1f}s / {total:.1f}s", font=small, fill=DIM)
    d.text((W - 24, bar_y + 24), stats, font=small, fill=DIM, anchor="ra")
    return img


def build_gif(run: dict, log: Path, out: Path) -> None:
    total = float(run["seconds"])
    events = parse_log(log)
    gif_seconds = max(5.0, min(10.0, total / 20.0))
    fps = 10
    frames: list[Image.Image] = []
    stats = (f"{run['rawChars']:,} -> {run['cleanChars']:,} chars "
             f"({run['savedPct']}% saved)")
    headline = f"{run['slug']}  |  {run['model']}"

    for i in range(int(gif_seconds * fps)):
        elapsed = total * i / (gif_seconds * fps)
        done = [text for (t, text) in events if t <= elapsed]
        stage = done[-1] if done else "[Starting]"
        frames.append(draw_frame(stage, elapsed, total, done[:-1],
                                 headline, run["model"], stats))

    final = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(final)
    mono = load_font(20)
    big = load_font(30)
    small = load_font(16)
    d.rectangle([0, 0, W, 46], fill=(24, 27, 35))
    d.text((20, 12), "done", font=load_font(22), fill=FG)
    d.text((24, 80), run["slug"], font=big, fill=FG)
    d.text((24, 130), f"model    {run['model']}", font=mono, fill=FG)
    d.text((24, 162), f"wall     {total:.1f}s", font=mono, fill=FG)
    d.text((24, 194), f"notes    {run['noteWords']} words, {run['noteChars']:,} chars", font=mono, fill=FG)
    d.text((24, 226), f"cleanup  {stats}", font=mono, fill=FG)
    d.text((24, 300), "transcript downloaded, cleaned and chunked locally;",
           font=small, fill=DIM)
    d.text((24, 322), "no transcript left the machine.", font=small, fill=DIM)
    for _ in range(fps * 2):
        frames.append(final)

    out.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=int(1000 / fps),
                   loop=0, optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    root = args.root

    for runs_file in sorted((root / "metrics").glob("runs*.jsonl")):
        for line in runs_file.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if not line:
                continue
            run = json.loads(line)
            safe = run["model"].replace(":", "-")
            log = root / "logs" / safe / f"{run['slug']}.log"
            out = root / "gifs" / safe / f"{run['slug']}.gif"
            build_gif(run, log, out)
            print(f"gif {out.relative_to(root)} {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

