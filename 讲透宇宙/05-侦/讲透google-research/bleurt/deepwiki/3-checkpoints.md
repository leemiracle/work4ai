<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bleurt · page 3 Checkpoints · fetched 2026-11-24 -->

# Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/checkpoint.py](bleurt/checkpoint.py)
- [checkpoints.md](checkpoints.md)

</details>



This page explains what a BLEURT checkpoint is, why checkpoint versions are not interchangeable, and which checkpoint families are available. For a detailed listing of every downloadable checkpoint with accuracy/speed trade-offs, see [Available Checkpoints](#3.1). For the on-disk file layout and `bleurt_config.json` schema, see [Checkpoint File Format](#3.2). For how checkpoints are read and written programmatically, see [Checkpoint Management](#5.4).

---

## What Is a Checkpoint?

A BLEURT checkpoint is a self-contained directory that bundles together everything needed to run (or continue training) a BLEURT scoring model:

- A **TensorFlow SavedModel** — the trained regression model weights and computation graph.
- A **`bleurt_config.json`** — metadata describing tokenizer choice, sequence length, and pointers to auxiliary files.
- A **BERT configuration** (`bert_config.json`) — transformer architecture hyperparameters.
- A **tokenizer vocabulary** — either `vocab.txt` (WordPiece) or a SentencePiece model/vocab pair.

The `read_bleurt_config` function in [bleurt/checkpoint.py:82-130]() is responsible for loading and validating this directory at runtime. It resolves all relative paths in `bleurt_config.json` to absolute paths and asserts that every referenced file exists.

Sources: [bleurt/checkpoint.py:1-130](), [checkpoints.md:9-12]()

---

## Scores Are Not Comparable Across Checkpoints

Each checkpoint is a distinct model trained with different data and architecture choices. A score of `0.8` from `BLEURT-20` has no defined relationship to a score of `0.8` from `BLEURT-Base-128`. Comparisons are only meaningful when made within a single checkpoint.

This is called out explicitly in the repository documentation:

> *"Each checkpoint is a different model. Thus the results produced by different checkpoints are not directly comparable with each other."*

Sources: [checkpoints.md:5]()

---

## Checkpoint Families

Three distinct generations of checkpoints exist.

**Checkpoint generation overview:**

```mermaid
graph TD
    subgraph "Generation 3 (Current)"
        B20["BLEURT-20\n(RemBERT-32, 579M params)"]
        D12["BLEURT-20-D12\n(12 layers, 167M params)"]
        D6["BLEURT-20-D6\n(6 layers, 45M params)"]
        D3["BLEURT-20-D3\n(3 layers, 30M params)"]
        B20 --> |"distilled"| D12
        B20 --> |"distilled"| D6
        B20 --> |"distilled"| D3
    end

    subgraph "Generation 2 (Historical, English)"
        BL["BLEURT-Large\n(24 layers, 1024 hidden)"]
        BB["BLEURT-Base\n(12 layers, 768 hidden)"]
        BT["BLEURT-Tiny\n(2 layers, 128 hidden)"]
    end

    subgraph "Generation 1 (Pre-training only)"
        WL["BERT-large midtrained"]
        WB["BERT-base midtrained"]
        WT["BERT-tiny midtrained"]
    end

    subgraph "Training Data"
        WMT1519["WMT Metrics Shared Task\n2015-2019 (~430K pairs)"]
        SYN["Synthetic data\n(~160K pairs)"]
        WMT1518["WMT Metrics\n2015-2018"]
        SYNTH2["Synthetic ratings\n(warmup)"]
    end

    WMT1519 --> B20
    SYN --> B20
    WMT1518 --> BB
    WMT1518 --> BL
    WMT1518 --> BT
    SYNTH2 --> WL
    SYNTH2 --> WB
    SYNTH2 --> WT
```

Sources: [checkpoints.md:15-116]()

---

### BLEURT-20 (Recommended)

`BLEURT-20` is the current recommended checkpoint. It is based on [RemBERT](https://arxiv.org/pdf/2010.12821.pdf) (32 transformer layers) with a 512-token input sequence length. It was fine-tuned on:

1. ~430K sentence pairs from WMT Metrics Shared Task, years 2015–2019.
2. ~160K synthetic sentence pairs (perfect copies and randomly-sampled tokens).

Sources: [checkpoints.md:15-21]()

---

### Distilled Variants (BLEURT-20-D3/D6/D12)

Three compressed variants of `BLEURT-20` are available for use cases where speed matters more than maximum accuracy. Compression is lossy.

| Model | Agreement (to-En) | Agreement (from-En) | Parameters | Runtime 1K (no GPU) | Runtime 1K (GPU) |
|:---|:---:|:---:|:---:|:---:|:---:|
| BLEURT-20 | 0.228 | 0.520 | 579M | 80.4 min | 3.8 min |
| BLEURT-20-D12 | 0.219 | 0.467 | 167M | 24.4 min | 1.2 min |
| BLEURT-20-D6 | 0.211 | 0.429 | 45M | 5.4 min | 0.4 min |
| BLEURT-20-D3 | 0.191 | 0.385 | 30M | 2.7 min | 0.2 min |

Agreement is segment-level Kendall Tau on WMT Metrics 2020. Runtimes are without length-based batching; see [Performance Optimization](#2.4) for details on achieving a 2–10× speedup.

Sources: [checkpoints.md:24-35]()

---

### Historical English Checkpoints (BERT-based)

Older checkpoints based on English BERT, fine-tuned on WMT Metrics 2015–2018. These use WordPiece tokenization (`vocab.txt`). They are retained for archival purposes.

| Name | Max Tokens | Architecture |
|:---|:---:|:---:|
| BLEURT-Tiny | 128 | 2 layers, 128 hidden |
| BLEURT-Tiny | 512 | 2 layers, 128 hidden |
| BLEURT-Base *(previously recommended)* | 128 | 12 layers, 768 hidden |
| BLEURT-Base | 512 | 12 layers, 768 hidden |
| BLEURT-Large | 128 | 24 layers, 1024 hidden |
| BLEURT-Large | 512 | 24 layers, 1024 hidden |

The `max tokens` value refers to the total WordPiece token count after concatenating reference and candidate with three special tokens (`[CLS]`, `[SEP]`, `[SEP]`). Inputs exceeding this limit are truncated.

Sources: [checkpoints.md:37-51]()

---

### Warmup-Only Checkpoints (BERT + Synthetic Pre-training)

These are BERT checkpoints that have been "warmed up" with synthetic ratings but **not** fine-tuned on human WMT ratings. They are intended as starting points for custom fine-tuning pipelines. Three sizes are available: `BERT-tiny`, `BERT-base`, and `BERT-large`.

See [Fine-tuning](#4) for how to use these as a starting point.

Sources: [checkpoints.md:109-116]()

---

## Checkpoint Runtime Role

The diagram below maps the checkpoint directory contents to the code entities that consume them at scoring time.

```mermaid
graph LR
    subgraph "Checkpoint Directory"
        cfg["bleurt_config.json"]
        bcfg["bert_config.json"]
        vocab["vocab.txt\nor sent_piece.model/.vocab"]
        sm["variables/variables\n(SavedModel weights)"]
    end

    subgraph "bleurt/checkpoint.py"
        rc["read_bleurt_config()"]
        fc["finalize_bleurt_checkpoint()"]
    end

    subgraph "bleurt/score.py"
        bs["BleurtScorer.__init__()"]
        ep["EagerPredictor / LazyPredictor"]
    end

    subgraph "bleurt/lib/tokenizers.py"
        wpt["WordPieceTokenizer"]
        spt["SentencePieceTokenizer"]
    end

    cfg --> rc
    rc --> bs
    bcfg --> rc
    vocab --> wpt
    vocab --> spt
    sm --> ep
    bs --> ep
    bs --> wpt
    bs --> spt
```

- `read_bleurt_config` ([bleurt/checkpoint.py:82-130]()) validates the directory and resolves all paths.
- `BleurtScorer` ([bleurt/score.py]()) calls `read_bleurt_config` during initialization and selects the appropriate tokenizer based on whether `vocab_file` or `sp_model` is set in the config.
- `finalize_bleurt_checkpoint` ([bleurt/checkpoint.py:133-177]()) is called at the end of fine-tuning to assemble a new self-contained checkpoint directory from a TF Estimator export.

Sources: [bleurt/checkpoint.py:82-130](), [bleurt/checkpoint.py:133-177]()

---

