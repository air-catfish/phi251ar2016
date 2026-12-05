# phi251ar2016

Four lectures from a history-of-philosophy playlist, processed entirely on one
machine. `beesum-min` downloads and cleans the subtitles, two local models write
the notes, and a ChromaDB index turns the cleaned transcripts into something you
can ask questions about.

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
| `qwen3:8b` | 5.2 GB | notes, chat |
| `qwen3-embedding:0.6b` | 639 MB | RAG embeddings |

`qwen3:8b` runs at 100% GPU and 54 tok/s warm. A cold load takes about 12 s.

## Pipeline

```
yt-dlp ──> .vtt ──> beesum-min cleanup ──> notes (markdown)
                              └─────────> timestamped transcript ──> ChromaDB ──> chat
```

| Step | Script | What it does |
| --- | --- | --- |
| 1 | `scripts/run-pipeline.ps1` | downloads VTT, measures cleanup, runs the model, writes notes, logs, `metrics/runs.jsonl` |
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

## Runs

All four runs used the same style (`historian`), format (`markdown`), and
chunking defaults.

| # | Model | Seconds | Words | Chars | Exit |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | `qwen3:8b` | 151.3 | 658 | 5,241 | 0 |
| 2 | `qwen3:8b` | 129.9 | 808 | 6,093 | 0 |
| 3 | `qwen3:8b` | 130.3 | 519 | 4,054 | 0 |
| 4 | `qwen3:8b` | 119.8 | 558 | 4,384 | 0 |

Average: 133 s per 72-minute lecture, 636 words of notes, roughly 4.5 s of
compute per minute of video.

## Dropped model

`command-r7b` was dropped. All four notes describe the transcript instead of
writing notes: "The excerpt delves", "This text provides", "The transcript
highlights". Lecture 1 renamed Thales and Anaximander as "Thēs" and "Phes" and
called the arche "ARK". Lecture 3 never mentions Zeno. Its notes, logs and GIFs
are gone from the tree; commit `8a89370` keeps them.

## Why not a 4B model

The pilot originally ran `gemma3:4b` as a second opinion. It is fast, about 62 s
per lecture, but unreliable: on the first lecture it ignored the task and
answered with praise for a summary it thought it had received ("Okay, that's a
fantastic and comprehensive summary... Excellent work!"). An explicit
`--instructions "Return only the finished summary..."` fixes it, at which point
it needed 57.6 s and produced 593 words.

That experiment is in the git history (commit `27c39c5`). The files were removed
from the tree once `qwen3:8b` became the only model in use.

## GIFs

`gifs/qwen3-8b/<lecture>.gif`, four files, 200 to 270 KB each. They are redrawn
timelines of the recorded runs at roughly 20x speed, built from the timestamps in
`logs/qwen3-8b/<lecture>.log`, not screen recordings. The last frame holds the
numbers.

Lecture 1, Milesians and Pythagoreans:

<p align="center">
  <img src="gifs/qwen3-8b/01-milesians-pythagoreans.gif" alt="Lecture 1 summarization, accelerated" width="760">
</p>

| | |
| --- | --- |
| ![lecture 2](gifs/qwen3-8b/02-xenophanes-heraclitus.gif) | ![lecture 3](gifs/qwen3-8b/03-eleatics-parmenides-zeno.gif) |
| Xenophanes and Heraclitus | Parmenides and Zeno |
| ![lecture 4](gifs/qwen3-8b/04-pluralists-sophists.gif) | |
| The Pluralists and the Sophists | |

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

# notes and metrics
powershell -ExecutionPolicy Bypass -File scripts/run-pipeline.ps1 `
  -BeesumMin "$env:USERPROFILE\.dotnet\tools\beesum-min.exe" `
  -YtDlp "$env:USERPROFILE\.dotnet\tools\yt-dlp.exe" -Limit 4

powershell -ExecutionPolicy Bypass -File scripts/make-transcripts.ps1 `
  -BeesumMin "$env:USERPROFILE\.dotnet\tools\beesum-min.exe"

python rag/build_index.py --reset
```

YouTube rate limits subtitle downloads after a few runs. The script passes
`--cookies-from-browser firefox`; drop that flag to run without cookies.

## Not done

- Four lectures out of twenty-five. The remaining twenty-one are the same
  pipeline with `-Limit 25`.
- No reranker. Retrieval is plain cosine over blocks; a cross-encoder or a wider
  `--k` would help with questions that span lectures.
- No speaker labels and no chapter metadata.
- GIFs are generated timelines, not screen recordings.

