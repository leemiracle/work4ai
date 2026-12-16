<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bleurt · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page introduces BLEURT, explains its purpose, describes the underlying model architecture, and provides a map of the three main subsystems in the codebase. For installation steps, see [Installation and Setup](#1.1). For definitions of terms used throughout the codebase, see [Key Concepts](#1.2).

---

## What is BLEURT?

BLEURT is a **learned evaluation metric** for Natural Language Generation (NLG). Given a *reference* sentence and a *candidate* sentence, BLEURT returns a scalar score indicating how well the candidate conveys the meaning of the reference. It is comparable in use to sentence-BLEU, BERTScore, and COMET.

BLEURT is a **regression model** fine-tuned on human ratings data (primarily collected by the WMT Metrics Shared Task). The model is built on top of pre-trained language models — specifically BERT and RemBERT — and adds a regression head to produce a single score per sentence pair.

The recommended checkpoint, `BLEURT-20`, produces scores roughly in the range `[0, 1]`:

| Score | Interpretation |
|-------|---------------|
| ~1.0 | Candidate closely matches the reference |
| ~0.0 | Candidate is essentially random output |
| <0 or >1 | Possible; the range is approximate |

Scores are **not comparable across checkpoints** — each checkpoint produces its own score distribution.

Sources: [README.md:1-8](), [README.md:157-163]()

---

## Model Architecture

BLEURT is structured as a two-stage system:

1. **Pre-trained language model backbone** — either BERT or RemBERT, loaded from a BLEURT checkpoint directory.
2. **Regression head** — one or more dense layers with dropout, followed by a single linear output unit, producing the scalar score.

During scoring, a `(reference, candidate)` string pair is tokenized and assembled into a single input sequence using the `[CLS] reference [SEP] candidate [SEP]` format. The pooled `[CLS]` token output is passed through the regression head.

**Figure: BLEURT Model Data Flow**

```mermaid
flowchart LR
    input["(reference, candidate)\nstring pair"]
    tokenizer["Tokenizer\nWordPiece or SentencePiece"]
    encoding["Input Encoding\ninput_ids / input_mask / segment_ids"]
    bert["BERT or RemBERT\nTransformer Encoder"]
    pooler["Pooler\n[CLS] token output"]
    reghead["Regression Head\ndense layers + dropout"]
    score["scalar score\nfloat"]

    input --> tokenizer --> encoding --> bert --> pooler --> reghead --> score
```

Sources: [README.md:1-7](), [README.md:137-163]()

---

## Codebase Subsystems

The repository is organized into three main subsystems:

| Subsystem | Primary Entry Points | Purpose |
|-----------|---------------------|---------|
| **Scoring** | `bleurt/score.py`, `bleurt/score_files.py` | Run inference on sentence pairs |
| **Fine-tuning** | `bleurt/finetune.py` | Train or adapt a BLEURT model on custom ratings data |
| **WMT Experiments** | `bleurt/wmt/` | Reproduce benchmark results from the ACL/EMNLP papers |

**Figure: Subsystem Map — Modules and Entry Points**

```mermaid
graph TD
    subgraph Scoring["Scoring Subsystem"]
        score_files["bleurt/score_files.py\nCLI entry point"]
        score_py["bleurt/score.py\nBleurtScorer\nLengthBatchingBleurtScorer\ncreate_bleurt_ops()"]
        encoding_py["bleurt/encoding.py\nencode_batch()\nencode_example()"]
        tokenizers_py["bleurt/lib/tokenizers.py\nWordPieceTokenizer\nSentencePieceTokenizer"]
        checkpoint_py["bleurt/checkpoint.py\nread_bleurt_config()\nfinalize_bleurt_checkpoint()"]
    end

    subgraph Finetuning["Fine-tuning Subsystem"]
        finetune_py["bleurt/finetune.py\nrun_finetuning_pipeline()"]
        model_py["bleurt/model.py\ncreate_model()\nBertConfig / BertModel"]
        trainer_py["bleurt/trainer.py\ntraining loop + TFRecord serialization"]
    end

    subgraph WMT["WMT Experiments Subsystem"]
        db_builder["bleurt/wmt/db_builder.py\nWMTImporter hierarchy"]
        benchmark["bleurt/wmt/benchmark.py\nbenchmark runner"]
        evaluator["bleurt/wmt/evaluator.py\neval_checkpoint()\neval_prediction_file()"]
    end

    subgraph Assets["Checkpoint Assets"]
        ckpt_dir["Checkpoint Directory\nbleurt_config.json\nbert_config.json\nvocab.txt or .model\nvariables/"]
    end

    score_files --> score_py
    score_py --> encoding_py
    score_py --> checkpoint_py
    encoding_py --> tokenizers_py
    checkpoint_py --> ckpt_dir

    finetune_py --> trainer_py
    finetune_py --> model_py
    finetune_py --> checkpoint_py
    checkpoint_py --> ckpt_dir

    benchmark --> finetune_py
    benchmark --> evaluator
    db_builder --> benchmark
```

Sources: [README.md:54-134](), [setup.py:25-27]()

---

## Three Scoring Interfaces

BLEURT exposes three interfaces for running inference, all backed by the same core model in `bleurt/score.py`:

| Interface | Entry Point | Best For |
|-----------|------------|----------|
| Command-line | `bleurt/score_files.py` | One-off scoring of text files |
| Python API | `BleurtScorer` in `bleurt/score.py` | Integration into Python workflows |
| TensorFlow Graph API | `create_bleurt_ops()` in `bleurt/score.py` | Embedding scoring inside a TF computation graph |

For full details on each interface, see [Scoring](#2).

---

## Checkpoints

A **BLEURT checkpoint** is a self-contained directory containing the model weights, configuration, and tokenizer artifacts. The recommended checkpoint is `BLEURT-20`, which is based on RemBERT and supports 100+ languages. Distilled variants (`BLEURT-20-D3`, `BLEURT-20-D6`, `BLEURT-20-D12`) provide speed/accuracy trade-offs.

For a full list of available checkpoints and their file format, see [Checkpoints](#3).

---

## Fine-tuning

BLEURT checkpoints can be further fine-tuned on custom human ratings data via `run_finetuning_pipeline()` in `bleurt/finetune.py`. Fine-tuning accepts a JSONL file with `reference`, `candidate`, and `score` fields and produces a new, self-contained BLEURT checkpoint.

For details, see [Fine-tuning](#4).

---

## WMT Experiments

The `bleurt/wmt/` package provides tooling to download WMT Metrics Shared Task data, fine-tune BLEURT, and evaluate correlation with human judgments. This is the pipeline used to produce the results in the ACL and EMNLP papers.

For details, see [WMT Experiments](#6).

---

## Runtime Dependencies

The package requires Python 3. Key dependencies declared in [setup.py:25-27]():

| Package | Role |
|---------|------|
| `tensorflow` (>=1.15) | Model execution and training |
| `tf-slim` (>=1.1) | Model building utilities |
| `sentencepiece` | SentencePiece tokenization (used by RemBERT/BLEURT-20) |
| `pandas` | Data handling in WMT pipeline |
| `numpy` | Numerical operations |
| `scipy` | Correlation metric computation |

Sources: [setup.py:25-27](), [README.md:10-14]()

---

