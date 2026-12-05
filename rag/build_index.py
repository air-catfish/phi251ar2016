"""Build a local ChromaDB index from the cleaned, timestamped transcripts.

Embeddings come from Ollama (qwen3-embedding:0.6b by default), so the whole
pipeline stays on the machine.

    python rag/build_index.py --reset
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import urllib.request
from pathlib import Path

import chromadb

STAMP = re.compile(r"^\[(\d{1,2}):(\d{2}):(\d{2})\]\s*(.*)$")
COLLECTION = "lectures"


def post_json(url: str, payload: dict, timeout: int = 300) -> dict:
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def embed(ollama_url: str, model: str, texts: list[str]) -> list[list[float]]:
    result = post_json(f"{ollama_url}/api/embed", {"model": model, "input": texts})
    return result["embeddings"]


def parse_blocks(path: Path, target_chars: int = 1000) -> list[tuple[str, str, str]]:
    """Split a timestamped transcript into (start, end, text) blocks."""
    blocks: list[tuple[str, str, str]] = []
    current: list[str] = []
    start = end = "00:00:00"

    for raw in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        match = STAMP.match(raw.strip())
        if not match:
            continue
        hours, minutes, seconds, text = match.groups()
        stamp = f"{int(hours):02d}:{minutes}:{seconds}"
        text = text.strip()
        if not text:
            continue
        if not current:
            start = stamp
        current.append(text)
        end = stamp
        if sum(len(part) + 1 for part in current) >= target_chars:
            blocks.append((start, end, " ".join(current)))
            current = []
    if current:
        blocks.append((start, end, " ".join(current)))
    return blocks


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--ollama-url", default="http://127.0.0.1:11435")
    parser.add_argument("--embed-model", default="qwen3-embedding:0.6b")
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--reset", action="store_true", help="delete the existing index first")
    args = parser.parse_args()

    root = args.root
    store = root / "rag" / "chroma"
    if args.reset and store.exists():
        shutil.rmtree(store)

    lectures = {item["slug"]: item for item in
                json.loads((root / "data" / "lectures.json").read_text(encoding="utf-8-sig"))}

    client = chromadb.PersistentClient(path=str(store))
    collection = client.get_or_create_collection(name=COLLECTION, metadata={"hnsw:space": "cosine"})

    total = 0
    for slug, meta in lectures.items():
        path = root / "data" / f"{slug}.timestamps.txt"
        if not path.exists():
            print(f"skip {slug}: no {path.name}")
            continue

        blocks = parse_blocks(path)
        ids = [f"{slug}#{i}" for i in range(len(blocks))]
        documents = [text for _, _, text in blocks]
        metadatas = [
            {
                "slug": slug,
                "lecture": meta["index"],
                "title": meta["title"],
                "start": start,
                "end": end,
            }
            for start, end, _ in blocks
        ]

        for index in range(0, len(blocks), args.batch):
            chunk = slice(index, index + args.batch)
            collection.upsert(
                ids=ids[chunk],
                documents=documents[chunk],
                metadatas=metadatas[chunk],
                embeddings=embed(args.ollama_url, args.embed_model, documents[chunk]),
            )
            print(f"{slug}: {min(index + args.batch, len(blocks))}/{len(blocks)} blocks", end="\r")
        print(f"{slug}: {len(blocks)} blocks indexed")
        total += len(blocks)

    print(f"done: {total} blocks in {store}")


if __name__ == "__main__":
    main()

