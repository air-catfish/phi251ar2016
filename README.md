# phi251ar2016

Four lectures from a history-of-philosophy playlist, processed entirely on one
machine. `beesum-min` downloads and cleans the subtitles, local models write the
notes, and a ChromaDB index turns the cleaned transcripts into something you can
ask questions about.

Nothing was sent to a cloud provider. yt-dlp talks to YouTube, everything else
stays on the box.

## Machine

| | |
| --- | --- |
| CPU | Intel Core i3-10100F, 4 cores / 8 threads |
| RAM | 23.8 GB |
| GPU | NVIDIA GeForce RTX 3060 Ti, 8 GB |
| OS | Windows 11 Pro, 10.0.28000 |
| .NET | 10.0.403 |
| Ollama | 0.40.21 |

Models were served from a separate store at `C:\featured-models` on
`127.0.0.1:11435`, so the desktop Ollama install on `E:` stayed untouched:

| Model | Size | Role |
| --- | ---: | --- |
| `qwen3:8b` | 5.2 GB | baseline notes |
| `qwen3-8b-16k` | 5.2 GB | same weights, 16k context |
| `llama3.1:8b` | 4.9 GB | fast notes |
| `qwen3-embedding:0.6b` | 639 MB | RAG embeddings |

All three surviving note models ran at 100% GPU. `qwen3:8b` runs at 54 tok/s
warm. A cold load takes about 12 s.

## Pipeline

```
yt-dlp ──> .vtt ──> beesum-min cleanup ──> notes (markdown)
                              └─────────> timestamped transcript ──> ChromaDB ──> chat
```

| Step | Script | What it does |
| --- | --- | --- |
| 1 | `scripts/run-pipeline.ps1` | downloads VTT, measures cleanup, runs the model, writes notes, logs, `metrics/runs.jsonl` |
| 1b | `scripts/run-comparison.ps1` | runs the comparison models with fixed flags and appends to `metrics/runs.jsonl` |
| 2 | `scripts/make-transcripts.ps1` | writes `data/<slug>.timestamps.txt`, the text the index reads |
| 3 | `scripts/make-gifs.py` | renders one accelerated GIF per run from its log |
| 4 | `scripts/summarize-metrics.py` | prints the tables below from the metrics files |
| 5 | `rag/build_index.py` | 238 blocks embedded into ChromaDB |
| 6 | `rag/ask.py` | retrieval plus `qwen3:8b` |

Raw subtitles (`data/*.vtt`, 0.6 MB per lecture) are committed next to the
cleaned transcripts, so the whole pilot can be replayed offline. The index reads
`data/*.timestamps.txt`; the VTT files are what `beesum-min` turns into them.

## Cleanup

Auto-captions are mostly repetition, so four 72-minute lectures lose about 90% of
their characters before a model sees them.

| # | Lecture | Raw chars | Clean chars | Saved | Tokens (est.) |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | The Pre-Socratics: Milesians and Pythagoreans | 589,451 | 61,609 | 89.5% | 196,484 -> 20,537 |
| 2 | The Pre-Socratics: Xenophanes and Heraclitus | 667,256 | 60,843 | 90.9% | 222,419 -> 20,281 |
| 3 | The Eleatic Monists: Parmenides and Zeno | 596,738 | 59,161 | 90.1% | 198,913 -> 19,721 |
| 4 | The Pluralists and the Sophists | 629,739 | 57,101 | 90.9% | 209,913 -> 19,034 |

Each cleaned lecture still needs about 20k tokens, which is why chunking runs
(four chunks at 6000 tokens by default).

## Lectures

| # | Lecture | Time (best model) | Page |
| --- | --- | ---: | --- |
| 1 | Milesians and Pythagoreans | 151.3 s | [open](lectures/01-milesians-pythagoreans.md) |
| 2 | Xenophanes and Heraclitus | 129.9 s | [open](lectures/02-xenophanes-heraclitus.md) |
| 3 | Parmenides and Zeno | 138.8 s | [open](lectures/03-eleatics-parmenides-zeno.md) |
| 4 | The Pluralists and the Sophists | 119.8 s | [open](lectures/04-pluralists-sophists.md) |

Best is the surviving note that covers the lecture's check facts most fully and
accurately. Times are wall-clock seconds from `metrics/runs.jsonl`.

## Models compared

| Model | Runs | Avg seconds | Avg words | Verdict | Reason |
| --- | ---: | ---: | ---: | --- | --- |
| `qwen3:8b` | 4 | 132.8 | 636 | ok | baseline |
| `qwen3-8b-16k` | 4 | 144.0 | 575 | ok | same weights, 16k context |
| `llama3.1:8b` | 4 | 44.2 | 448 | ok | fastest, shorter notes |
| `command-r7b` | 4 | 51.0 | 401 | dropped | meta-commentary on all four lectures |

`command-r7b` was dropped. All four notes describe the transcript instead of
writing notes: "The excerpt delves", "This text provides", "The transcript
highlights". Lecture 1 renamed Thales and Anaximander as "Thēs" and "Phes" and
called the arche "ARK". Lecture 3 never mentions Zeno. Its notes, logs and GIFs
are gone from the tree; commit `8a89370` keeps them.

`llama3.1:8b` returned no note on its first lecture 1 attempt. The retry is the
run in `metrics/runs.jsonl`.

Full note texts, best first, are in
[comparison on pre-socratics/](<comparison on pre-socratics/README.md>).

## GIFs

`gifs/<model>/<lecture>.gif`, four files per surviving model, 190 to 330 KB
each. They are redrawn timelines of the recorded runs at roughly 20x speed,
built from the timestamps in `logs/<model>/<lecture>.log`, not screen recordings.
The last frame holds the numbers.

Each lecture page shows the best model's GIF. The other runs stay next to it.

## RAG

```powershell
python rag/build_index.py --reset     # 238 blocks -> rag/chroma
python rag/ask.py "How does Heraclitus' flux differ from Parmenides' being?"
python rag/ask.py                     # interactive loop
```

Answers take 14 to 19 seconds and cite `[L02 00:40:37-00:41:48]`. A few real
ones are in [rag/demo.md](rag/demo.md). Retrieval is cosine similarity over 1000
character blocks, six blocks per question.

If the index or the model is not up: start Ollama with
`OLLAMA_MODELS=C:\featured-models` and `OLLAMA_HOST=127.0.0.1:11435`, then
`ollama serve`.

## Reproduce

```powershell
git clone https://github.com/air-catfish/phi251ar2016
cd phi251ar2016
python -m venv .venv
.venv\Scripts\pip install -r rag/requirements.txt pillow

# rerun the three comparison models; the VTTs are committed
powershell -ExecutionPolicy Bypass -File scripts/run-comparison.ps1 -Force `
  -BeesumMin "C:\src\beesum-min\src\Beesum.Min.Cli\bin\Release\net10.0\beesum-min.exe"

# timestamped transcripts and index
powershell -ExecutionPolicy Bypass -File scripts/make-transcripts.ps1 `
  -BeesumMin "C:\src\beesum-min\src\Beesum.Min.Cli\bin\Release\net10.0\beesum-min.exe"

python rag/build_index.py --reset
```

The baseline `qwen3:8b` runs were made once with `scripts/run-pipeline.ps1` and
are committed. The VTTs are committed too. If a VTT is missing, the pipeline
script can fetch it with `--cookies-from-browser firefox`. YouTube rate limits
subtitle downloads after a few runs.

## Not done

- Four lectures out of twenty-five. The remaining twenty-one are the same
  pipeline with `-Limit 25`.
- No reranker. Retrieval is plain cosine over blocks; a cross-encoder or a wider
  `--k` would help with questions that span lectures.
- No speaker labels and no chapter metadata.
- GIFs are generated timelines, not screen recordings.
- One run per model per lecture. Reruns can move the numbers by a few seconds.
