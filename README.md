# phi251ar2016

Twenty-five lectures from a history-of-philosophy playlist, processed entirely on
one machine. `beesum-min` downloads and cleans the subtitles, `qwen3:8b` writes
the notes, and every lecture has a page with its GIF, full note, run stats and
process notes. The first four lectures also have a three-model comparison.

Nothing was sent to a cloud provider. yt-dlp talks to YouTube, everything else
stays on the box.

## Lectures

| # | Lecture | Time (qwen3:8b) | Page |
| --- | --- | ---: | --- |
| 1 | The Pre-Socratics: Milesians and Pythagoreans | 151.3 s | [open](lectures/01-milesians-pythagoreans.md) |
| 2 | The Pre-Socratics: Xenophanes and Heraclitus | 129.9 s | [open](lectures/02-xenophanes-heraclitus.md) |
| 3 | The Eleatic Monists: Parmenides and Zeno | 130.3 s | [open](lectures/03-eleatics-parmenides-zeno.md) |
| 4 | The Pluralists and the Sophists | 119.8 s | [open](lectures/04-pluralists-sophists.md) |
| 5 | Plato's Euthyphro, Part I | 139.4 s | [open](lectures/05-plato-euthyphro-part-i.md) |
| 6 | Plato's Euthyphro, Part II | 111.4 s | [open](lectures/06-plato-euthyphro-part-ii.md) |
| 7 | Plato's Meno, Part I | 123.7 s | [open](lectures/07-plato-meno-part-i.md) |
| 8 | Plato's Meno, Part II | 122.0 s | [open](lectures/08-plato-meno-part-ii.md) |
| 9 | Plato's Republic, Books I and II | 100.3 s | [open](lectures/09-plato-republic-books-i-ii.md) |
| 10 | Plato's Republic II, Apology, and Crito | 112.9 s | [open](lectures/10-plato-republic-ii-apology-crito.md) |
| 11 | Plato's Phaedo, Part I | 112.0 s | [open](lectures/11-plato-phaedo-part-i.md) |
| 12 | Plato's Phaedo, Part II | 123.4 s | [open](lectures/12-plato-phaedo-part-ii.md) |
| 13 | Plato's Republic, Books VI and VII | 106.1 s | [open](lectures/13-plato-republic-books-vi-vii.md) |
| 14 | Plato's Parmenides | 93.8 s | [open](lectures/14-plato-parmenides.md) |
| 15 | Aristotle: Introduction, Physics II and Metaphysics I | 123.0 s | [open](lectures/15-aristotle-introduction-physics-ii-metaphysics-i.md) |
| 16 | Aristotle: On the Soul | 112.3 s | [open](lectures/16-aristotle-on-the-soul.md) |
| 17 | Aristotle: Nicomachean Ethics, Books I and II | 115.0 s | [open](lectures/17-aristotle-nicomachean-ethics-books-i-ii.md) |
| 18 | Aristotle: Nicomachean Ethics, Books II and III | 105.4 s | [open](lectures/18-aristotle-nicomachean-ethics-books-ii-iii.md) |
| 19 | Aristotle: Nicomachean Ethics, Book III | 105.4 s | [open](lectures/19-aristotle-nicomachean-ethics-book-iii.md) |
| 20 | Aristotle: Nicomachean Ethics, Books VIII and IX, Friendship | 108.9 s | [open](lectures/20-aristotle-nicomachean-ethics-books-viii-ix-friendship.md) |
| 21 | Epicurus | 102.1 s | [open](lectures/21-epicurus.md) |
| 22 | Stoicism: Epictetus's Enchiridion | 121.9 s | [open](lectures/22-stoicism-epictetus-enchiridion.md) |
| 23 | Stoicism: Marcus Aurelius's Meditations | 118.1 s | [open](lectures/23-stoicism-marcus-aurelius-meditations.md) |
| 24 | Pyrrhonic Skepticism | 125.3 s | [open](lectures/24-pyrrhonic-skepticism.md) |
| 25 | Plotinus and Neo-Platonism | 97.3 s | [open](lectures/25-plotinus-neo-platonism.md) |

Every page has the GIF, the full model note, the run stats, and the machine and
process note. Times are wall-clock seconds from `metrics/runs.jsonl`. The first
four pages also link the three-model comparison.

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
| `qwen3:8b` | 5.2 GB | all 25 notes |
| `qwen3-8b-16k` | 5.2 GB | first-four comparison |
| `llama3.1:8b` | 4.9 GB | first-four comparison |
| `qwen3-embedding:0.6b` | 639 MB | RAG embeddings |

Every run reported `100% GPU`. The desktop Ollama on 11434 and other GPU apps
were closed for the 25-lecture pass. The GPU peaked at 84 C and 239 W. The full
temperature log is in `metrics/gpu-temperature.csv`.

## Process

The pipeline is the same for every lecture. `yt-dlp` downloads the auto captions
with the browser cookies. `beesum-min` parses the VTT, removes the repeated
caption lines, and reports raw and clean character counts. The clean text is
split into chunks of about 6000 tokens. Each chunk goes to `qwen3:8b` on the
local Ollama server at `127.0.0.1:11435` with a 2048-token output cap. The model
writes a markdown note. The stage log records each step, and `make-gifs.py`
redraws that log as an accelerated GIF. No transcript leaves the machine.

## Pipeline

```
yt-dlp ──> .vtt ──> beesum-min cleanup ──> notes (markdown)
                              └─────────> timestamped transcript ──> ChromaDB ──> chat
```

| Step | Script | What it does |
| --- | --- | --- |
| 1 | `scripts/run-pipeline.ps1` | downloads VTT, measures cleanup, runs a model, writes notes, logs, `metrics/runs.jsonl` |
| 1b | `scripts/run-comparison.ps1` | runs fixed-flag model passes and appends to `metrics/runs.jsonl` |
| 2 | `scripts/make-transcripts.ps1` | writes `data/<slug>.timestamps.txt`, the text the index reads |
| 3 | `scripts/make-gifs.py` | renders one accelerated GIF per run from its log |
| 3b | `scripts/make-pages.py` | renders one page per lecture from the note, GIF, run metrics and machine stats |
| 4 | `scripts/summarize-metrics.py` | builds `metrics/metrics.json` and prints the tables |
| 5 | `rag/build_index.py` | embeds cleaned transcript blocks into ChromaDB |
| 6 | `rag/ask.py` | retrieval plus `qwen3:8b` |

Raw subtitles (`data/*.vtt`, about 0.6 MB per lecture) are committed next to the
cleaned transcripts, so the whole run can be replayed offline. The index reads
`data/*.timestamps.txt`; the VTT files are what `beesum-min` turns into them.

## Cleanup

Auto-captions are mostly repetition, so the 25 lectures lose about 90% of their
characters before a model sees them.

| # | Lecture | Raw chars | Clean chars | Saved | Tokens (est.) |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | The Pre-Socratics: Milesians and Pythagoreans | 589,451 | 61,609 | 89.5% | 196,484 -> 20,537 |
| 2 | The Pre-Socratics: Xenophanes and Heraclitus | 667,256 | 60,843 | 90.9% | 222,419 -> 20,281 |
| 3 | The Eleatic Monists: Parmenides and Zeno | 596,738 | 59,161 | 90.1% | 198,913 -> 19,721 |
| 4 | The Pluralists and the Sophists | 629,739 | 57,101 | 90.9% | 209,913 -> 19,034 |
| 5 | Plato's Euthyphro, Part I | 602,903 | 64,720 | 89.3% | 200,968 -> 21,574 |
| 6 | Plato's Euthyphro, Part II | 562,003 | 59,772 | 89.4% | 187,335 -> 19,924 |
| 7 | Plato's Meno, Part I | 699,522 | 62,633 | 91% | 233,174 -> 20,878 |
| 8 | Plato's Meno, Part II | 631,236 | 64,754 | 89.7% | 210,412 -> 21,585 |
| 9 | Plato's Republic, Books I and II | 510,561 | 52,959 | 89.6% | 170,187 -> 17,653 |
| 10 | Plato's Republic II, Apology, and Crito | 665,790 | 69,213 | 89.6% | 221,930 -> 23,071 |
| 11 | Plato's Phaedo, Part I | 577,338 | 60,406 | 89.5% | 192,446 -> 20,136 |
| 12 | Plato's Phaedo, Part II | 724,820 | 64,393 | 91.1% | 241,607 -> 21,465 |
| 13 | Plato's Republic, Books VI and VII | 556,031 | 57,793 | 89.6% | 185,344 -> 19,265 |
| 14 | Plato's Parmenides | 608,394 | 63,793 | 89.5% | 202,798 -> 21,265 |
| 15 | Aristotle: Introduction, Physics II and Metaphysics I | 621,297 | 66,777 | 89.3% | 207,099 -> 22,259 |
| 16 | Aristotle: On the Soul | 567,261 | 60,232 | 89.4% | 189,087 -> 20,078 |
| 17 | Aristotle: Nicomachean Ethics, Books I and II | 605,057 | 64,896 | 89.3% | 201,686 -> 21,632 |
| 18 | Aristotle: Nicomachean Ethics, Books II and III | 662,817 | 68,950 | 89.6% | 220,939 -> 22,984 |
| 19 | Aristotle: Nicomachean Ethics, Book III | 619,037 | 64,657 | 89.6% | 206,346 -> 21,553 |
| 20 | Aristotle: Nicomachean Ethics, Books VIII and IX, Friendship | 698,986 | 61,945 | 91.1% | 232,996 -> 20,649 |
| 21 | Epicurus | 555,268 | 57,079 | 89.7% | 185,090 -> 19,027 |
| 22 | Stoicism: Epictetus's Enchiridion | 660,011 | 67,874 | 89.7% | 220,004 -> 22,625 |
| 23 | Stoicism: Marcus Aurelius's Meditations | 735,995 | 65,100 | 91.2% | 245,332 -> 21,700 |
| 24 | Pyrrhonic Skepticism | 741,700 | 64,632 | 91.3% | 247,234 -> 21,544 |
| 25 | Plotinus and Neo-Platonism | 558,630 | 59,757 | 89.3% | 186,210 -> 19,919 |

Each cleaned lecture still needs about 20k tokens, which is why chunking runs at
6000 tokens per chunk.

## Models compared (first four)

The first four lectures were used to compare three note models. Averages are over
those four runs. The 25-lecture roadmap uses `qwen3:8b` only.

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
are gone from `notes/`, `logs/` and `gifs/`; the evaluation folder keeps the
full texts, and commit `8a89370` keeps the originals.

`llama3.1:8b` returned no note on its first lecture 1 attempt. The retry is the
run in `metrics/runs.jsonl`.

Full note texts, best first, are in
[comparison on pre-socratics/](<comparison on pre-socratics/README.md>).

## GIFs

`gifs/qwen3-8b/<slug>.gif`, 25 files, 185 to 432 KB each. They are redrawn
timelines of the recorded runs at roughly 20x speed, built from the timestamps in
`logs/qwen3-8b/<slug>.log`, not screen recordings. The last frame holds the
numbers.

Every lecture page shows its GIF. The first-four comparison keeps the other
model GIFs in `gifs/qwen3-8b-16k/` and `gifs/llama3.1-8b/`.

## RAG

The current ChromaDB index covers the first four lectures: 238 blocks in
`rag/chroma`.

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

# 25 notes; the VTTs are committed
powershell -ExecutionPolicy Bypass -File scripts/run-comparison.ps1 -Force `
  -Models qwen3:8b -Limit 25 `
  -BeesumMin "C:\src\beesum-min\src\Beesum.Min.Cli\bin\Release\net10.0\beesum-min.exe"

# GIFs, pages and metrics
python scripts/make-gifs.py
python scripts/make-pages.py
python scripts/summarize-metrics.py --json

# first-four RAG index
python rag/build_index.py --reset
```

The first four baseline runs were made once with `scripts/run-pipeline.ps1` and
are committed. The VTTs are committed too. If a VTT is missing, the pipeline
script can fetch it with `--cookies-from-browser firefox`. YouTube rate limits
subtitle downloads after a few runs.

## Not done

- The RAG index still covers the first four lectures. The 25 timestamped
  transcripts are in `data/`, but the index has not been rebuilt.
- No reranker. Retrieval is plain cosine over blocks; a cross-encoder or a wider
  `--k` would help with questions that span lectures.
- No speaker labels and no chapter metadata.
- GIFs are generated timelines, not screen recordings.
- One run per lecture for the 25-lecture roadmap. The first four also have the
  three-model comparison.
