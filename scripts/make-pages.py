"""Build one lecture page per lecture from the qwen3:8b run artifacts."""

from __future__ import annotations

import json
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    lectures = json.loads((root / "data" / "lectures.json").read_text(encoding="utf-8-sig"))
    metrics = json.loads((root / "metrics" / "metrics.json").read_text(encoding="utf-8"))
    system = json.loads((root / "metrics" / "system.json").read_text(encoding="utf-8-sig"))
    arguments = json.loads((root / "data" / "lecture-arguments.json").read_text(encoding="utf-8-sig"))

    runs = {(run["slug"], run["model"]): run for run in metrics["runs"]}
    cleanup = {item["slug"]: item["cleanup"] for item in metrics["lectures"]}

    out = root / "lectures"
    out.mkdir(exist_ok=True)

    machine = [
        ("CPU", "Intel Core i3-10100F, 4 cores / 8 threads"),
        ("RAM", f"{system['ramGb']} GB"),
        ("GPU", f"{system['gpu']}, {system['vramGb']} GB"),
        ("OS", f"{system['os']}, {system['osVersion']}"),
        ("Ollama", system["ollama"].replace("ollama version is ", "")),
    ]

    for lecture in lectures:
        slug = lecture["slug"]
        run = runs[(slug, "qwen3:8b")]
        stats = cleanup[slug]
        note = (root / "notes" / "qwen3-8b" / f"{slug}.md").read_text(encoding="utf-8-sig")
        minutes = lecture["durationSeconds"] // 60
        seconds = lecture["durationSeconds"] % 60

        lines = [
            f"# {lecture['index']}. {lecture['title']}",
            "",
            '<p align="center">',
            f'  <img src="../gifs/qwen3-8b/{slug}.gif" alt="Lecture {lecture["index"]} run by qwen3:8b, accelerated" width="720">',
            "</p>",
            "",
        ]

        if lecture["index"] <= 4:
            lines += [
                f"Compared with the other models: [comparison on pre-socratics/{slug}.md](<../comparison on pre-socratics/{slug}.md>).",
                "",
            ]

        lines += [
            "## Run",
            "",
            "| | |",
            "| --- | --- |",
            "| Model | `qwen3:8b` |",
            f"| Wall time | {run['seconds']:.1f} s |",
            f"| Note | {run['noteWords']:,} words, {run['noteChars']:,} chars |",
            f"| GPU | {run['processor']} |",
            f"| Lecture length | {minutes}:{seconds:02d} |",
            f"| Cleanup | {stats['rawCharacters']:,} -> {stats['cleanCharacters']:,} chars, "
            f"{stats['savedPercent']}% saved, {stats['estimatedRawTokens']:,} -> {stats['estimatedCleanTokens']:,} tokens (estimated) |",
            "",
            "## Machine",
            "",
            "| | |",
            "| --- | --- |",
        ]
        lines += [f"| {key} | {value} |" for key, value in machine]
        lines += [
            "",
            "## How this page was made",
            "",
            "The VTT was cleaned and split into chunks of about 6000 tokens. Each chunk went to",
            "`qwen3:8b` on Ollama at `127.0.0.1:11435`, with a 2048-token output cap. The model",
            "wrote the markdown note. The GIF is a timeline drawn from the stage log at about 20x",
            "speed, not a screen recording. The run used the RTX 3060 Ti at 100% GPU. The numbers",
            f"come from `metrics/runs.jsonl` and `metrics/{slug}.stats.json`.",
            "",
            "## What the lecture argues",
            "",
            arguments[slug],
            "",
            "## Model notes",
            "",
        ]

        for line in note.replace("\r\n", "\n").split("\n"):
            if line.startswith("#"):
                line = "##" + line
            lines.append(line)
        lines.append("")

        (out / f"{slug}.md").write_text("\n".join(lines), encoding="utf-8")
        print(f"page lectures/{slug}.md")


if __name__ == "__main__":
    main()
