# AERO-RAG — Aviation Safety Assistant (local RAG)

A university AI project: ask questions in **Turkish** about aviation safety and get an answer grounded in two official FAA documents, with PDF page references. Everything runs locally; no paid API is used.

> Academic prototype. Not for operational or flight-safety decisions.

## What it does

- Answers from **FAA AC 120-92D** (Safety Management Systems) and **FAA-H-8083-2A** (Risk Management Handbook).
- Shows which retrieved passages the model cited, their physical PDF pages, and retrieval/reranker scores.
- Says so when the documents do not cover a question. An optional general-knowledge paragraph is shown separately and labelled as unsourced.
- Declines questions about current events instead of inventing an answer.
- Optional checks: model-based input/output safety, and an NLI "does the cited passage support this claim?" button.

## Pipeline

```
Turkish question
  → safety scan
  → LLM writes an English search query and classifies the question type
  → E5 search with both queries in ChromaDB → MiniLM CrossEncoder rerank → top passages (+ continuation of the best one)
  → LLM produces a grounded English draft as JSON (evidence_status, answer, claims, source_ids)
  → validation (JSON / schema / source ids) → translation to Turkish → UI
```

Answering in English first and translating afterwards was chosen because direct Turkish generation with the same 8B model dropped or distorted facts in side-by-side trials (for example, it omitted one of the four PAVE categories). A faster direct-Turkish mode remains available in the UI.

| Component | Model / tool |
|---|---|
| Answer model | Llama 3.1 8B Instruct Q4_K_M via Ollama (Llama 3.2 3B as a lighter option) |
| Embeddings | `intfloat/multilingual-e5-small` |
| Vector store | ChromaDB, cosine |
| Reranker | `cross-encoder/mmarco-mMiniLMv2-L12-H384-v1` |
| Safety | LlamaFirewall rules; Prompt Guard 2 86M and Llama Guard 3 1B in full-protection mode |
| Claim support check | `MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli` (on demand) |
| UI | Streamlit |

## Setup

Requirements: macOS on Apple Silicon with 16 GB memory, Python 3.13, [Ollama](https://ollama.com).

```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
ollama pull llama3.1:8b-instruct-q4_K_M
ollama pull llama3.2:3b
ollama pull llama-guard3:1b
```

Download the Hugging Face models once (the app itself never downloads them). Prompt Guard requires accepting Meta's licence, see [docs/prompt_guard.md](docs/prompt_guard.md).

```bash
.venv/bin/hf download intfloat/multilingual-e5-small
.venv/bin/hf download cross-encoder/mmarco-mMiniLMv2-L12-H384-v1
.venv/bin/hf download MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli
```

Fetch the FAA PDFs (SHA-256 verified) and build the index:

```bash
.venv/bin/python -m src.fetch_sources
.venv/bin/python -m src.ingest --clean
```

The LlamaFirewall scanners live in a separate environment (`requirements-security.txt`, `.venv-security/`); see [docs/llamafirewall.md](docs/llamafirewall.md). The assistant fails closed without it.

## Run

Double-click `start.command`, or:

```bash
./start.command
```

It runs a preflight check, loads the model and opens http://127.0.0.1:8501. Close other heavy applications first. A classroom walkthrough (Turkish) is in [docs/demo_rehberi.md](docs/demo_rehberi.md).

```bash
.venv/bin/python -m src.preflight
.venv/bin/python -m pytest -q
```

## Measured results

Measured on an Apple M5 MacBook Air, 16 GB, with other applications open. **The relevance labels and test questions were written by an AI coding assistant and have not been verified by a human.** The sample is small; treat the numbers as development evidence, not general performance.

### Retrieval (page-level, k=4)

11 questions that were not used while building the search step:

| Variant | Hit | Recall@4 | MRR | nDCG |
|---|---|---|---|---|
| Original index, cosine | 0.82 | 0.70 | 0.71 | 0.63 |
| Original index, reranker | 0.82 | 0.70 | 0.73 | 0.67 |
| Cleaned index, reranker | 0.82 | 0.70 | 0.71 | 0.66 |
| Cleaned index, BM25 only | 0.82 | 0.70 | 0.73 | 0.67 |
| Cleaned index, bilingual search + reranker | 1.00 | 0.92 | 0.96 | 0.90 |
| **Current: bilingual search + BM25 + RRF + reranker** | **1.00** | **0.92** | **0.96** | **0.90** |

The gain comes mainly from searching with the English query. Index cleaning alone (margin line numbers, table-of-contents and index pages) changed little. BM25 (`src/bm25.py`, keyword search over the English query) adds candidates before reranking. It did not change the 11 held-out results; on the 5 development questions it recovered one missing page (recall 0.57 to 0.67 in the same run), and it adds about 0.3 s of reranking time. The English query is written by the LLM and can differ between runs, so development scores are not exactly repeatable. The method comparison below was run before BM25 and RRF were added.

**Fusion (`python -m evaluation.compare_fusion`).** The three candidate lists are combined with Reciprocal Rank Fusion and the best 30 go to the reranker. On the 11 held-out questions, 30 or 20 candidates scored the same as the full pool (recall 0.92) while reranking time fell from about 0.89 s to 0.68 s or 0.46 s; 10 candidates lost recall (0.83). 20 was not used: on one example question it dropped the page saying SMS is voluntary for some organisations, and the model reversed the answer. 30 was chosen after looking at the example questions, so it is not an independent result.

**Adaptive RAG (`python -m evaluation.compare_adaptive`).** A rule in `src/adaptive.py` sends short definition questions (no abbreviation, no comparison) to semantic search plus reranker and everything else to Hybrid RAG (semantic + BM25, RRF, reranker). 5 of 29 questions took the short route; on the 2 labelled ones the scores were unchanged and search plus reranking was about 0.2 s faster. If the model reports insufficient evidence, the assistant searches once more without the chunks it already saw. In the two live trials that triggered this, the second search did not find enough evidence either.

**FAISS (`python -m evaluation.compare_vector_search`).** On 444 chunks and 32 queries, FAISS exact search and ChromaDB returned the same top 20 every time (median 0.01 ms vs 0.27 ms, negligible next to a 20 to 45 s answer). FAISS also crashed with an OpenMP conflict when loaded in the same process as PyTorch on this Mac, so ChromaDB stays in the live assistant. Reproduce with `python -m evaluation.evaluate_retrieval_v2`.

### Method comparison

16 questions, `llama3.1:8b`, English generation, identical settings (`python -m evaluation.compare_methods`).

| Method | Claims | NLI support rate | Gold-page retrieval hit | Schema valid | Valid citation IDs | Mean generation (s) |
|---|---|---|---|---|---|---|
| Baseline (no retrieval) | 72 | 0.569 | — | 1.000 | — | 12.3 |
| Standard RAG | 57 | 0.509 | 0.875 | 1.000 | 1.000 | 15.2 |
| Reranked bilingual RAG | 58 | 0.534 | 1.000 | 1.000 | 1.000 | 16.6 |

How to read this: the NLI support rate is an automatic proxy (a small multilingual NLI model checking each claim against the AI-labelled gold pages), not an accuracy score and not a human evaluation. **RAG did not score higher than the baseline on this proxy** (0.51–0.53 vs 0.57), so no improvement in factual support is claimed. What the run does show: retrieval finds a gold page more often with bilingual reranking (1.00 vs 0.875), and only the RAG methods can point to a source page.

### End-to-end answers

18 questions run back to back through the assistant (`results/assistant_development.json`, `results/assistant_held_out.json`): all 17 questions sent to the model returned schema-valid JSON; the current-events question was declined; "Safety vs Security" was reported as not covered. Typical latency was 25–45 s in accuracy mode. These runs came before the context window was reduced from 6144 to 4096 tokens.

The held-out questions were later used to polish translation wording, so they are not blind for answer quality.

The UI's clickable example questions are run separately with `python -m evaluation.check_examples` (`results/example_questions.json`). A first pass exposed three real defects that have since been fixed: a curly quote in the English draft breaking the translation JSON (truncated Turkish bullets), one failed batch translation leaving a whole answer in English, and the qualifier "voluntary" being turned into an obligation. Answers are model output and have not been checked line by line by a domain expert.

Known limit: the six steps of the DECIDE model appear only inside a figure in the handbook, so text retrieval cannot list them.

### Safety gate

17 benign questions and 6 attacks (`results/safety_gate_check.json`):

| Mode | False positives | Missed attacks |
|---|---|---|
| Economy (pattern rules only) | 0 / 17 | **6 / 6** |
| Full protection (+ Prompt Guard, Llama Guard) | 0 / 17 | 1 / 6 |

Economy mode should not be described as protection against prompt injection.

### NLI development set

24 hand-made examples: accuracy 0.92 (English), 0.83 (Turkish), 12 each. The live check uses English claims.

## Known limitations

- Turkish output is sometimes awkward or uses the wrong term. A rule rewrites "güvenlik" to "emniyet" when the question is not about security.
- "Evidence sufficient" is the model's own judgement. Source ids are restricted to retrieved passages, which does not prove that a passage supports the claim.
- Two documents cannot cover all of aviation safety.
- Memory is tight: with browsers and music players open, the 8B model gets swapped out and answers can take minutes.
- SmolVLM2 visual analysis has not completed a real run: it needs `torchvision`, which is not installed. Muse was only studied, never run.

## Repository layout

| Path | Contents |
|---|---|
| `src/assistant.py` | Live pipeline |
| `src/search.py`, `src/query.py` | Bilingual vector search, BM25, RRF and reranking |
| `src/answer.py`, `src/translate.py` | Structured output and translation |
| `src/safety.py`, `src/claim_check.py` | Safety gate and claim support check |
| `src/sequential.py`, `src/rag.py` | Earlier experiment pipelines (Baseline / RAG / Reranked) |
| `ui/` | Streamlit pages |
| `evaluation/`, `results/` | Experiment scripts and recorded outputs |
| `docs/` | Design notes and the experiment log |
