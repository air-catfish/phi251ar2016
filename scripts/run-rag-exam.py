"""Ask an exam-style question set with the local RAG index and write rag/exam-raw.md."""

from __future__ import annotations

import json
import sys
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

QUESTIONS = [
    ("Short answer", "What did Thales name as the arche, and what did Anaximander put in its place?"),
    ("Short answer", "State the Euthyphro dilemma and explain what it implies for divine command theory."),
    ("Short answer", "How does Plato's divided line order the four levels of knowledge?"),
    ("Short answer", "List Aristotle's four causes and give one example of each."),
    ("Short answer", "What is Aristotle's doctrine of the mean? Use courage as the example."),
    ("Short answer", "What are the three kinds of friendship in Nicomachean Ethics VIII-IX?"),
    ("Short answer", "How does Epicurus argue that death is nothing to fear?"),
    ("Short answer", "What is the Stoic distinction between what is up to us and what is not? Use Epictetus."),
    ("Short answer", "What is Pyrrhonian epoché, and how does it aim at equanimity?"),
    ("Essay", "Compare Parmenides and Heraclitus on change. How does Plato try to move beyond their opposition?"),
    ("Essay", "How do Plato and Aristotle differ on the nature of the soul?"),
    ("Essay", "How does Plotinus derive the hierarchy of being from the One?"),
]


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


def ask(collection, question: str, ollama_url: str, model: str, embed_model: str, k: int) -> tuple[str, list[str]]:
    hits = collection.query(
        query_embeddings=[embed(ollama_url, embed_model, question)],
        n_results=k,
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
    return chat(ollama_url, model, messages).strip(), sources


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    ollama_url = "http://127.0.0.1:11435"
    model = "qwen3:8b"
    embed_model = "qwen3-embedding:0.6b"
    k = 6

    client = chromadb.PersistentClient(path=str(root / "rag" / "chroma"))
    collection = client.get_collection("lectures")
    total = collection.count()

    lines = [
        "# RAG exam",
        "",
        f"Twelve exam-style questions asked with `rag/ask.py` after the index was rebuilt for",
        f"all 25 lectures ({total} blocks). Retrieval is the top {k} cosine matches. The model",
        "is `qwen3:8b` at temperature 0.2. Answers are verbatim. The sources are the blocks",
        "the model received, not a separate fact check.",
        "",
        "| # | Type | Question | Grade |",
        "| ---: | --- | --- | --- |",
    ]
    for index, (kind, question) in enumerate(QUESTIONS, 1):
        lines.append(f"| {index} | {kind} | {question} |  |")
    lines.append("")

    for index, (kind, question) in enumerate(QUESTIONS, 1):
        print(f"[{index}/{len(QUESTIONS)}] {question}", flush=True)
        answer, sources = ask(collection, question, ollama_url, model, embed_model, k)
        lines += [
            f"## {index}. {kind}",
            "",
            f"**Question:** {question}",
            "",
            "**Answer:**",
            "",
            answer,
            "",
            "**Sources:**",
            "",
        ]
        lines += [f"- {source}" for source in sources]
        lines.append("")
        (root / "rag" / "exam-raw.md").write_text("\n".join(lines), encoding="utf-8")
        print(f"  {len(answer)} chars", flush=True)

    print(f"wrote rag/exam-raw.md with {len(QUESTIONS)} questions")


if __name__ == "__main__":
    main()
