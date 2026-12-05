"""Summarize metrics/runs*.jsonl and metrics/*.stats.json into markdown tables."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_runs(root: Path) -> list[dict]:
    runs: dict[tuple[str, str], dict] = {}
    for path in sorted((root / "metrics").glob("runs*.jsonl")):
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if not line:
                continue
            run = json.loads(line)
            runs[(run["slug"], run["model"])] = run
    return sorted(runs.values(), key=lambda run: (run["lecture"], run["model"]))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--json", action="store_true", help="write metrics/metrics.json instead of the tables")
    args = parser.parse_args()
    root = args.root

    lectures = json.loads((root / "data" / "lectures.json").read_text(encoding="utf-8-sig"))
    stats = {}
    for lecture in lectures:
        path = root / "metrics" / f"{lecture['slug']}.stats.json"
        if path.exists():
            stats[lecture["slug"]] = json.loads(path.read_text(encoding="utf-8-sig"))

    runs = load_runs(root)

    if args.json:
        system_path = root / "metrics" / "system.json"
        combined = {
            "system": json.loads(system_path.read_text(encoding="utf-8-sig")) if system_path.exists() else None,
            "lectures": [
                {
                    "index": lecture["index"],
                    "slug": lecture["slug"],
                    "title": lecture["title"],
                    "durationSeconds": lecture.get("durationSeconds"),
                    "cleanup": stats.get(lecture["slug"]),
                }
                for lecture in lectures
            ],
            "runs": runs,
        }
        out = root / "metrics" / "metrics.json"
        out.write_text(json.dumps(combined, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"wrote {out}")
        return

    print("### Cleanup\n")
    print("| # | Lecture | Raw chars | Clean chars | Saved | Tokens (est.) |")
    print("| --- | --- | ---: | ---: | ---: | ---: |")
    for lecture in lectures:
        item = stats.get(lecture["slug"])
        if not item:
            continue
        print(f"| {lecture['index']} | {lecture['title']} | {item['rawCharacters']:,} | "
              f"{item['cleanCharacters']:,} | {item['savedPercent']}% | "
              f"{item['estimatedRawTokens']:,} -> {item['estimatedCleanTokens']:,} |")

    print("\n### Runs\n")
    print("| # | Model | Seconds | Words | Chars | Exit |")
    print("| --- | --- | ---: | ---: | ---: | ---: |")
    for run in runs:
        print(f"| {run['lecture']} | `{run['model']}` | {run['seconds']:.1f} | "
              f"{run['noteWords']} | {run['noteChars']} | {run['exitCode']} |")

    print("\n### Per model\n")
    print("| Model | Runs | Total s | Avg s | Avg words |")
    print("| --- | ---: | ---: | ---: | ---: |")
    models = sorted({run["model"] for run in runs})
    for model in models:
        subset = [run for run in runs if run["model"] == model]
        total = sum(run["seconds"] for run in subset)
        words = sum(run["noteWords"] for run in subset) / len(subset)
        print(f"| `{model}` | {len(subset)} | {total:.0f} | {total / len(subset):.0f} | {words:.0f} |")


if __name__ == "__main__":
    main()


