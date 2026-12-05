"""Ask questions over the indexed lectures with a local model.

    python rag/ask.py "What did the Milesians think the arche was?"
    python rag/ask.py                 # interactive loop

Retrieval is ChromaDB, embeddings come from Ollama, answers come from
qwen3:8b. Nothing leaves the machine.
"""

from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request
from pathlib import Path

import chromadb

SYSTEM = (
    "You answer questions about a university lecture course on the history of "
    "philosophy. Use only the excerpts you are given. Cite the lecture and the "
    "timestamp of every claim in the form [L02 14:30]. If the excerpts do not "
    "contain the answer, say what is missing instead of guessing."
)


def post_json(url: str, payload: dict, timeout: int = 600) -> dict:
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def embed(ollama_url: str, model: str, text: str) -> list[float]:
    return post_json(f"{ollama_url}/api/embed", {"model": model, "input": text})["embeddings"][0]


def chat(ollama_url: str, model: str, messages: list[dict]) -> str:
    base = {"model": model, "messages": messages, "stream": False,
            "options": {"temperature": 0.2, "num_ctx": 8192}}
    try:
        return post_json(f"{ollama_url}/api/chat", {**base, "think": False})["message"]["content"]
    except (urllib.error.HTTPError, KeyError):
        return post_json(f"{ollama_url}/api/chat", base)["message"]["content"]


def ask(collection, args, question: str) -> str:
    hits = collection.query(
        query_embeddings=[embed(args.ollama_url, args.embed_model, question)],
        n_results=args.k,
    )

    blocks = []
    sources = []
    for meta, document in zip(hits["metadatas"][0], hits["documents"][0]):
        label = f"L{meta['lecture']:02d} {meta['start']}-{meta['end']} ({meta['title']})"
        blocks.append(f"[{label}]\n{document}")
        sources.append(label)

    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": "Excerpts:\n\n" + "\n\n".join(blocks) + f"\n\nQuestion: {question}"},
    ]
    answer = chat(args.ollama_url, args.model, messages)
    print(answer.strip())
    print("\nsources:")
    for label in sources:
        print(f"  {label}")
    return answer


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("question", nargs="*", help="one-shot question; omit for a loop")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--ollama-url", default="http://127.0.0.1:11435")
    parser.add_argument("--model", default="qwen3:8b")
    parser.add_argument("--embed-model", default="qwen3-embedding:0.6b")
    parser.add_argument("--k", type=int, default=6)
    args = parser.parse_args()

    client = chromadb.PersistentClient(path=str(args.root / "rag" / "chroma"))
    collection = client.get_collection("lectures")

    if args.question:
        ask(collection, args, " ".join(args.question))
        return

    print("ask about the lectures; empty line quits")
    while True:
        try:
            question = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not question:
            return
        ask(collection, args, question)


if __name__ == "__main__":
    main()
