# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [checkpoints.md](checkpoints.md)
- [setup.py](setup.py)

</details>



This page covers how to install the BLEURT package, its runtime dependencies, and how to verify the installation by running unit tests and scoring with a downloaded checkpoint. For an explanation of what BLEURT is and how its subsystems relate to each other, see the Overview ([1](#1)). For information about available checkpoints and their trade-offs, see Checkpoints ([3](#3)) and Available Checkpoints ([3.1](#3.1)).

---

## Prerequisites

BLEURT requires **Python 3** and a working `pip`. It is built on TensorFlow and will run on CPU, but benefits significantly from a GPU.

| Requirement | Minimum Version |
|---|---|
| Python | 3.x |
| TensorFlow | ≥ 1.15 |
| tf-slim | ≥ 1.1 |

Sources: [README.md:12-13](), [setup.py:25-27]()

---

## Runtime Dependencies

The full set of dependencies declared in `setup.py` is:

| Package | Purpose |
|---|---|
| `tensorflow` | Model execution (eager and graph modes) |
| `tf-slim` | Slim model utilities used in the training pipeline |
| `sentencepiece` | SentencePiece tokenizer (used by RemBERT-based checkpoints) |
| `pandas` | Data manipulation in fine-tuning and WMT pipelines |
| `numpy` | Numerical operations |
| `scipy` | Correlation metrics in evaluation |

All of these are installed automatically when you run `pip install .`.

Sources: [setup.py:25-27]()

---

## Installation Steps

**Install flow: from source via `pip`**

```
pip install --upgrade pip
git clone https://github.com/google-research/bleurt.git
cd bleurt
pip install .
```

The `setup.py` file declares `find_packages()`, so all subpackages under `bleurt/` are installed, including the bundled `test_checkpoint` data files needed for unit tests.

Sources: [README.md:10-21](), [setup.py:29-55]()

---

## Verifying the Installation

Run the four unit test modules after installation to confirm everything is working:

```
python -m unittest bleurt.score_test
python -m unittest bleurt.score_not_eager_test
python -m unittest bleurt.finetune_test
python -m unittest bleurt.score_files_test
```

These tests exercise the core scoring path (`bleurt/score.py`), both TF2 eager and TF1 session modes, the fine-tuning pipeline, and the command-line interface (`bleurt/score_files.py`). They use the bundled `bleurt/test_checkpoint`, which is a BERT-Tiny model included with the package and is accurate enough for testing but **not** recommended for production use.

Sources: [README.md:22-30](), [setup.py:38-40]()

---

## Downloading a Checkpoint and Running a Quick Verification

The recommended checkpoint is **BLEURT-20**, a 32-layer RemBERT model. The following sequence downloads it and runs BLEURT against the included test sentences.

```
wget https://storage.googleapis.com/bleurt-oss-21/BLEURT-20.zip .
unzip BLEURT-20.zip

python -m bleurt.score_files \
  -candidate_file=bleurt/test_data/candidates \
  -reference_file=bleurt/test_data/references \
  -bleurt_checkpoint=BLEURT-20
```

- `bleurt/test_data/candidates` and `bleurt/test_data/references` are plain-text files (one sentence per line) bundled with the repository.
- The command writes one BLEURT score per line to standard output.
- The `bleurt_checkpoint` flag points to the unzipped checkpoint directory.

If the command runs without error and produces a list of floating-point scores, the installation is complete.

Sources: [README.md:34-49]()

---

## Dependency and Installation Flow Diagram

**How `pip install .` resolves to a runnable BLEURT environment**

```mermaid
flowchart TD
    A["git clone / pip install ."] --> B["setup.py\nsetuptools.setup()"]
    B --> C["install_requires resolved"]
    C --> D["tensorflow"]
    C --> E["tf-slim>=1.1"]
    C --> F["sentencepiece"]
    C --> G["pandas"]
    C --> H["numpy"]
    C --> I["scipy"]
    B --> J["package_data included\nbleurt/test_checkpoint/*\nbleurt/test_checkpoint/variables/*"]
    J --> K["BleurtScorer\nbleurt/score.py"]
    D --> K
    E --> K
    F --> L["WordPieceTokenizer /\nSentencePieceTokenizer\nbleurt/lib/tokenizers.py"]
    L --> K
```

Sources: [setup.py:25-55]()

---

## Checkpoint Download and Verification Flow

**From installation to a verified score**

```mermaid
sequenceDiagram
    participant U as "User"
    participant pip as "pip install ."
    participant test as "bleurt.score_test\n(unittest)"
    participant cli as "bleurt.score_files\n(CLI)"
    participant scorer as "BleurtScorer\nbleurt/score.py"
    participant ckpt as "BLEURT-20\ncheckpoint dir"

    U->>pip: "pip install ."
    pip-->>U: "installs deps + test_checkpoint"
    U->>test: "python -m unittest bleurt.score_test"
    test->>scorer: "BleurtScorer(test_checkpoint)"
    scorer-->>test: "scores list"
    test-->>U: "OK"
    U->>ckpt: "wget BLEURT-20.zip && unzip"
    U->>cli: "python -m bleurt.score_files -bleurt_checkpoint=BLEURT-20"
    cli->>scorer: "BleurtScorer(BLEURT-20)"
    scorer->>ckpt: "read_bleurt_config()"
    ckpt-->>scorer: "bleurt_config.json + SavedModel"
    scorer-->>cli: "scores list"
    cli-->>U: "scores printed to stdout"
```

Sources: [README.md:22-49](), [README.md:136-155]()

---

## Installed Package Structure (Relevant Paths)

| Path | Contents |
|---|---|
| `bleurt/score.py` | `BleurtScorer`, `LengthBatchingBleurtScorer`, `create_bleurt_ops` |
| `bleurt/score_files.py` | Command-line scoring entry point |
| `bleurt/checkpoint.py` | `read_bleurt_config`, checkpoint utilities |
| `bleurt/lib/tokenizers.py` | `WordPieceTokenizer`, `SentencePieceTokenizer` |
| `bleurt/test_checkpoint/` | Bundled BERT-Tiny checkpoint for tests |
| `bleurt/test_data/` | Sample `candidates`, `references`, and JSONL files |

Sources: [setup.py:37-40](), [README.md:46-48](), [README.md:96-105]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [checkpoints.md](checkpoints.md)

</details>



This page defines the core terminology and mental models used throughout the BLEURT codebase. Understanding these concepts is necessary before working with any of the three subsystems: scoring, fine-tuning, and WMT experiments. For details on how to install the package, see [Installation and Setup](#1.1). For details on the scoring interfaces themselves, see [Scoring](#2).

---

## What BLEURT Computes

BLEURT is a **regression model** that maps a pair of natural language sentences to a single floating-point score. The two input sentences have distinct roles:

| Term | Role | Example |
|---|---|---|
| **reference** | The ground-truth or human-written sentence | `"The cat sat on the mat."` |
| **candidate** | The system-generated sentence being evaluated | `"A cat was sitting on a mat."` |
| **score** | A real-valued output indicating quality of the candidate relative to the reference | `0.87` |

The inputs are always provided as parallel lists: the i-th candidate is evaluated against the i-th reference, producing the i-th score. There is no notion of document-level context; each sentence pair is scored independently.

**Diagram: Data Flow Through a Score Call**

```mermaid
flowchart LR
    R["references\n(list of strings)"] --> S["BleurtScorer.score()"]
    C["candidates\n(list of strings)"] --> S
    S --> O["scores\n(list of floats)"]
```

Sources: [README.md:98-103]()

---

## Score Interpretation

Scores produced by BLEURT-20 (the recommended checkpoint) are **roughly between 0 and 1**, but are not strictly bounded:

- A score near **1** indicates the candidate closely matches the meaning and quality of the reference.
- A score near **0** indicates a low-quality or semantically divergent candidate (comparable to random output).
- Scores **below 0** or **above 1** are possible.

> **Important:** scores are only meaningful when compared within outputs from the same checkpoint. Outputs from different checkpoints use different scales and cannot be directly compared.

Because scores are noisy at the sentence level, BLEURT is best used by **averaging scores across a corpus** for system-level comparisons.

Sources: [README.md:158-162](), [checkpoints.md:5-6]()

---

## Adequacy vs. Fluency

BLEURT is designed to measure **adequacy**: how well the candidate conveys the meaning of the reference. This is operationalized via its training data, which comes primarily from WMT human annotation tasks that asked raters *"How much do you agree that the system output adequately expresses the meaning of the reference?"*

In practice, adequacy and fluency scores are highly correlated in human ratings. BLEURT's training set also includes **synthetic noise** (e.g., "perfect" pairs where reference is copied as hypothesis, and "catastrophic" pairs with randomly sampled tokens), which blurs the distinction further.

| Concept | Definition | Primary Signal in BLEURT |
|---|---|---|
| **Adequacy** | Does the candidate express the same meaning as the reference? | Primary training objective |
| **Fluency** | Is the candidate grammatically well-formed? | Correlated with adequacy in training data |

Sources: [README.md:158-162](), [checkpoints.md:17-21]()

---

## Checkpoints

A **BLEURT checkpoint** is a self-contained directory on disk that contains everything needed to run or fine-tune BLEURT. It is the central unit of model identity in the codebase.

**Diagram: Checkpoint Directory Structure**

```mermaid
graph TD
    dir["Checkpoint Directory\ne.g. BLEURT-20/"] --> cfg["bleurt_config.json\n(BLEURT parameters)"]
    dir --> bcfg["bert_config.json\n(BERT/RemBERT architecture)"]
    dir --> vocab["vocab.txt or\nsentencepiece.model\n(tokenizer resources)"]
    dir --> sm["saved_model/\n(TF SavedModel)"]
    sm --> vars["variables/\n(weight shards)"]
    sm --> pb["saved_model.pb\n(computation graph)"]
```

Key properties of checkpoints:

- **Self-contained**: can be downloaded, moved, and stored anywhere on disk.
- **Not cross-comparable**: scores from different checkpoints cannot be directly compared. Each checkpoint is a distinct model.
- **Fine-tunable**: existing checkpoints can be used as starting points for further training on custom ratings data (see [Fine-tuning](#4)).
- **Identified by directory path**: the `bleurt_checkpoint` flag and the `checkpoint` constructor argument in `BleurtScorer` both accept a filesystem path to the checkpoint directory.

The `bleurt_config.json` file inside a checkpoint is read by `read_bleurt_config` in `bleurt/checkpoint.py` to resolve model parameters.

Sources: [README.md:138-155](), [checkpoints.md:1-13]()

---

## Batch Size

BLEURT processes sentence pairs in **batches**. The batch size controls how many sentence pairs are fed to the model in a single forward pass.

| Setting | Default | Relevant Flag | Relevant Class |
|---|---|---|---|
| `bleurt_batch_size` | 16 | `-bleurt_batch_size` (CLI) | `BleurtScorer(batch_size=...)` |

**Choosing a batch size:**

- **No GPU, laptop**: 16 (default) is a safe starting point.
- **With GPU, workstation**: 100 is a typical value.
- Larger batches reduce per-pair overhead but require more memory. If the batch is too large, the process will OOM.

The batch size is not a model parameter — it does not affect score values, only throughput and memory usage.

Sources: [README.md:176-183]()

---

## Length-Based Batching

Standard batching pads all sequences in a batch to the length of the longest sequence. This wastes computation when sequence lengths vary widely.

**Length-based batching** groups sentence pairs of similar token length together before batching, then trims padding for each group. This can yield a **2–10× speedup** with no change to output scores.

**Diagram: Standard vs. Length-Based Batching**

```mermaid
graph TD
    subgraph Standard["Standard Batching"]
        sp1["pair 1: 10 tokens"] --> b1["Batch\n(padded to 90 tokens)"]
        sp2["pair 2: 45 tokens"] --> b1
        sp3["pair 3: 90 tokens"] --> b1
    end
    subgraph LengthBased["Length-Based Batching (LengthBatchingBleurtScorer)"]
        lp1["pair 1: 10 tokens"] --> lb1["Batch A\n(padded to 15 tokens)"]
        lp2["pair 3: 90 tokens"] --> lb2["Batch B\n(padded to 90 tokens)"]
        lp3["pair 2: 45 tokens"] --> lb3["Batch C\n(padded to 45 tokens)"]
    end
```

Two ways to enable it:

| Interface | How to Enable |
|---|---|
| CLI (`score_files`) | `-batch_same_length=True` |
| Python API | Use `LengthBatchingBleurtScorer` instead of `BleurtScorer` |

Both classes are defined in `bleurt/score.py`. The `LengthBatchingBleurtScorer` wraps the same underlying model but sorts and re-batches inputs before scoring.

Sources: [README.md:179-182](), [README.md:193-203]()

---

## Tokenization and Sequence Length

Before being fed to the model, each sentence pair is **tokenized** into subword tokens. BLEURT supports two tokenizer types depending on the checkpoint:

| Tokenizer | Class | Checkpoint Type | Vocabulary File |
|---|---|---|---|
| WordPiece | `WordPieceTokenizer` (`bleurt/lib/tokenizers.py`) | BERT-based (English) | `vocab.txt` |
| SentencePiece | `SentencePieceTokenizer` (`bleurt/lib/tokenizers.py`) | RemBERT-based (multilingual) | `sentencepiece.model` |

The two tokenized sequences (reference tokens + candidate tokens) are concatenated with special tokens `[CLS]`, `[SEP]`, `[SEP]` and padded or truncated to `max_seq_length`. If the combined token count exceeds `max_seq_length`, `_truncate_seq_pair` in `bleurt/encoding.py` trims the longer of the two sequences.

The `max_seq_length` is stored in `bleurt_config.json` inside the checkpoint directory and is loaded at runtime.

For full detail on the encoding pipeline, see [Text Encoding](#5.2).

Sources: [checkpoints.md:50-52](), [README.md:12-13]()

---

## Summary of Key Terms

```mermaid
graph LR
    ref["reference\n(ground-truth string)"] --> scorer["BleurtScorer.score()\nin bleurt/score.py"]
    cand["candidate\n(system output string)"] --> scorer
    ckpt["checkpoint\n(directory path)"] --> scorer
    scorer --> score["score\n(float, ~0 to 1)"]
    bs["batch_size\n(int, default 16)"] --> scorer
    lb["LengthBatchingBleurtScorer\n(optional, for speed)"] -.->|"replaces"| scorer
```

| Term | Code Representation | Location |
|---|---|---|
| reference | `references` list argument | `BleurtScorer.score()` in `bleurt/score.py` |
| candidate | `candidates` list argument | `BleurtScorer.score()` in `bleurt/score.py` |
| score | returned `list` of `float` | `BleurtScorer.score()` in `bleurt/score.py` |
| checkpoint | `checkpoint` constructor arg or `-bleurt_checkpoint` flag | `BleurtScorer.__init__()` / `bleurt/score_files.py` |
| batch size | `batch_size` arg or `-bleurt_batch_size` flag | `BleurtScorer.score()` / `bleurt/score_files.py` |
| length-based batching | `LengthBatchingBleurtScorer` class | `bleurt/score.py` |
| tokenizer config | `vocab.txt` or `sentencepiece.model` | inside checkpoint directory |
| max sequence length | `max_seq_length` in `bleurt_config.json` | inside checkpoint directory |

Sources: [README.md:32-106](), [checkpoints.md:1-13]()

---

# Page: Scoring

# Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bleurt/score.py](bleurt/score.py)
- [bleurt/score_files.py](bleurt/score_files.py)

</details>



This page describes the BLEURT scoring subsystem: the three interfaces available for computing scores, their trade-offs, and how they relate to each other. All three interfaces ultimately call the same underlying model; the choice between them is an integration concern.

For details on individual interfaces, see [Command-Line Interface](#2.1), [Python API](#2.2), and [TensorFlow Graph API](#2.3). For performance tuning strategies, see [Performance Optimization](#2.4). For information on the checkpoint format and which model to use, see [Checkpoints](#3).

---

## What Scoring Does

Given a list of `(reference, candidate)` sentence pairs, BLEURT produces a floating-point score per pair. A score near 1.0 indicates high adequacy and fluency; a score near 0 indicates a poor match. Scores are **not comparable across checkpoints**.

All three interfaces share the same processing pipeline:

1. Read a `bleurt_config.json` from the checkpoint directory.
2. Tokenize each `(reference, candidate)` pair.
3. Encode the token sequences into `input_ids`, `input_mask`, and `segment_ids` tensors.
4. Run the saved BERT-based regression model.
5. Return one score per pair.

---

## The Three Interfaces

**Interface overview diagram:**

```mermaid
graph TD
    CLI["bleurt/score_files.py\nCLI: score_files"]
    PyAPI["bleurt/score.py\nBleurtScorer"]
    TFAPI["bleurt/score.py\ncreate_bleurt_ops()"]

    CLI -->|"instantiates"| PyAPI
    TFAPI -->|"reads config via"| ckpt["checkpoint_lib.read_bleurt_config()"]
    PyAPI -->|"reads config via"| ckpt
    TFAPI -->|"loads"| sm2["tf.saved_model.load()"]
    PyAPI -->|"delegates to"| pred["Predictor\n(EagerPredictor / LazyPredictor)"]
    pred -->|"loads"| sm2
```

Sources: [bleurt/score.py:1-488](), [bleurt/score_files.py:1-174]()

---

The table below summarizes when to use each interface:

| Interface | Entry Point | Best For |
|---|---|---|
| Command-Line | `python -m bleurt.score_files` | One-off scoring of text files, scripting, no Python required |
| Python API | `BleurtScorer` / `LengthBatchingBleurtScorer` | Programmatic use, integration into a Python codebase |
| TensorFlow Graph API | `create_bleurt_ops()` | Embedding scoring inside a TF computation graph (e.g., training-time monitoring on TensorBoard) |

---

## Command-Line Interface

Implemented in [bleurt/score_files.py]().

```
python -m bleurt.score_files \
  -candidate_file=bleurt/test_data/candidates \
  -reference_file=bleurt/test_data/references \
  -bleurt_checkpoint=BLEURT-20
```

Two input formats are accepted:

- **Two plain-text files** (`-candidate_file` / `-reference_file`): one sentence per line, files must have the same line count.
- **JSONL file** (`-sentence_pairs_file`): each line is a JSON object with `"reference"` and `"candidate"` fields. This format overrides the two-file format if both are specified.

Output is written to `-scores_file` (one score per line) or to stdout if the flag is omitted.

Key flags:

| Flag | Default | Description |
|---|---|---|
| `-bleurt_checkpoint` | test checkpoint | Path to the BLEURT checkpoint directory |
| `-bleurt_batch_size` | `16` | Sentence pairs per batch |
| `-read_buffer_size` | `100000` | Lines held in memory before flushing scores |
| `-batch_same_length` | `False` | Enable `LengthBatchingBleurtScorer` (experimental) |
| `-scores_file` | *(stdout)* | Output file path |

Internally, `check_flags_and_score()` picks the appropriate generator (`_json_generator` or `_text_generator`) and calls `score_files()`, which instantiates either `BleurtScorer` or `LengthBatchingBleurtScorer` depending on the `batch_same_length` flag [bleurt/score_files.py:100-150]().

For full flag documentation, run `python -m bleurt.score_files -helpshort`.

Sources: [bleurt/score_files.py:26-174]()

---

## Python API

Implemented in [bleurt/score.py]().

```python
from bleurt import score

scorer = score.BleurtScorer("BLEURT-20")
scores = scorer.score(references=["This is a test."],
                      candidates=["This is the test."])
# scores is a list of floats
scorer.close()
```

### `BleurtScorer`

[bleurt/score.py:142-224]()

| Argument | Type | Description |
|---|---|---|
| `checkpoint` | `str` or `None` | Path to a BLEURT checkpoint directory. Defaults to the bundled `test_checkpoint` if `None`. |
| `predict_fn` | callable or `None` | Overrides the checkpoint-based predictor. Used for testing. |

**`score(references, candidates, batch_size=None)`**

- `references` and `candidates` must be equal-length lists of strings.
- `batch_size` defaults to `DEFAULT_BLEURT_BATCH_SIZE` (16) [bleurt/score.py:27]().
- Returns a `list` of `float`.
- Positional arguments are not accepted; keyword arguments are required.

**`close()`**

Closes the underlying TF session when running in TF1 / non-eager mode. Safe to call (no-op) in TF2 eager mode.

### `LengthBatchingBleurtScorer`

[bleurt/score.py:227-319]()

A subclass of `BleurtScorer`. Overrides `score()` to sort all pairs by token sequence length before batching, then trims each batch's padding to the length of its longest sequence. This typically yields a 2–10× speedup.

**Constraint:** Requires a checkpoint with `dynamic_seq_length: true` in its `bleurt_config.json`. BLEURT-20 and its distilled variants support this; the older BERT-based checkpoints may not.

### `SavedModelBleurtScorer`

[bleurt/score.py:322-389]()

An alternative class that loads a SavedModel directly (rather than through the `bleurt_config.json` path). It handles tokenization inside the model graph rather than in Python. Not the standard path for most users.

---

## TensorFlow Graph API

Implemented in [bleurt/score.py:419-487]().

```python
import tensorflow as tf
from bleurt import score

references = tf.constant(["This is a test."])
candidates = tf.constant(["This is the test."])

bleurt_ops = score.create_bleurt_ops(checkpoint="BLEURT-20")
bleurt_out = bleurt_ops(references=references, candidates=candidates)

# bleurt_out["predictions"] is a tf.Tensor of shape (N,)
print(bleurt_out["predictions"])
```

`create_bleurt_ops(checkpoint)` is a **factory function** that returns a callable `bleurt_ops`. Calling `bleurt_ops` constructs TF graph nodes for tokenization (`create_bleurt_preprocessing_ops`) and model inference (`tf.saved_model.load`).

Input tensors must be of type `tf.string`. The output dict contains a `"predictions"` key holding a 1-D float tensor.

`create_bleurt_preprocessing_ops(tokenizer, max_seq_length)` [bleurt/score.py:393-416]() can also be used independently to build only the tokenization subgraph, returning `(input_ids, input_mask, segment_ids)` int64 tensors.

Sources: [bleurt/score.py:393-487]()

---

## Internal Data Flow

The following diagram maps the data flow from input strings to output scores across all three interfaces.

```mermaid
flowchart LR
    refs["references\nlist[str]"]
    cands["candidates\nlist[str]"]

    refs --> enc["encoding.encode_batch()\nbatch_ref, batch_cand,\ntokenizer, max_seq_length"]
    cands --> enc

    enc --> ids["input_ids\ninput_mask\nsegment_ids\n(int64 arrays)"]

    ids --> pred["Predictor.predict(input_dict)\nEagerPredictor / LazyPredictor"]

    pred --> sm["tf.saved_model.load(checkpoint)\nsignature: serving_default"]

    sm --> out["predictions\nlist[float]"]
```

Sources: [bleurt/score.py:175-221](), [bleurt/score.py:52-138]()

---

## Scorer Class Hierarchy

```mermaid
classDiagram
    class BleurtScorer {
        +checkpoint: str
        +config: dict
        +tokenizer: Tokenizer
        +max_seq_length: int
        +_predictor: Predictor
        +score(references, candidates, batch_size) list
        +close()
    }

    class LengthBatchingBleurtScorer {
        +DEFAULT_SCORE: float
        +score(references, candidates, batch_size) list
    }

    class SavedModelBleurtScorer {
        +saved_model_path: str
        +bleurt_model_ops: callable
        +score(references, candidates, batch_size) list
        +close()
    }

    class Predictor {
        +initialize()
        +predict(input_dict) ndarray
        +close()
    }

    class EagerPredictor {
        +_bleurt_model_ops: callable
        +initialize()
        +predict(input_dict) ndarray
    }

    class LazyPredictor {
        +session: tf.Session
        +_bleurt_graph: tf.Graph
        +initialize()
        +predict(input_dict) ndarray
        +close()
    }

    class PythonPredictor {
        +predict_fn: callable
        +predict(input_dict) ndarray
    }

    BleurtScorer <|-- LengthBatchingBleurtScorer
    Predictor <|-- EagerPredictor
    Predictor <|-- LazyPredictor
    Predictor <|-- PythonPredictor
    BleurtScorer --> Predictor
```

Sources: [bleurt/score.py:39-138](), [bleurt/score.py:142-389]()

---

## Default Checkpoint

When no checkpoint is specified, all interfaces fall back to the `test_checkpoint` bundled with the package [bleurt/score.py:30-36](). This checkpoint is based on BERT-Tiny and is intentionally inaccurate — it exists only to verify installation. For any real use, specify a checkpoint explicitly (see [Available Checkpoints](#3.1)).

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bleurt/score_files.py](bleurt/score_files.py)

</details>



This page documents `bleurt/score_files.py`, which is the command-line entry point for running BLEURT scoring on text files. It covers all supported flags, both input formats, and output behavior. For programmatic usage, see the Python API ([2.2](#2.2)) or TensorFlow Graph API ([2.3](#2.3)). For performance tuning options including batch size and length-based batching, see [2.4](#2.4).

---

## Invocation

The CLI is invoked as a Python module:

```
python -m bleurt.score_files [flags]
```

The entry point is `main()` in [bleurt/score_files.py:167-169](), which delegates to `check_flags_and_score()`.

---

## Input Formats

Two input formats are supported: **paired plain-text files** and a **JSONL file**. If `sentence_pairs_file` is provided, it takes precedence over `candidate_file` and `reference_file`.

**Flow: flag resolution to generator**

```mermaid
flowchart TD
    start["check_flags_and_score()"]
    check{"sentence_pairs_file\nspecified?"}
    json["_json_generator(sentence_pairs_file)"]
    text["_text_generator(reference_file, candidate_file)"]
    score["score_files(generator, bleurt_checkpoint)"]

    start --> check
    check -->|"Yes"| json
    check -->|"No"| text
    json --> score
    text --> score
```

Sources: [bleurt/score_files.py:153-164]()

---

### Format 1: Paired Plain-Text Files

Two files are provided — one sentence per line, matched by line number. The files must have the same number of lines.

```
python -m bleurt.score_files \
  -candidate_file=bleurt/test_data/candidates \
  -reference_file=bleurt/test_data/references \
  -bleurt_checkpoint=BLEURT-20
```

Implemented by `_text_generator()` [bleurt/score_files.py:81-97](), which opens both files simultaneously and zips them with `itertools.zip_longest`. An assertion error is raised if one file runs out of lines before the other.

---

### Format 2: JSONL File

A single [JSONL](https://jsonlines.org/) file where each line is a JSON object with `reference` and `candidate` fields.

```
python -m bleurt.score_files \
  -sentence_pairs_file=bleurt/test_data/sentence_pairs.jsonl \
  -bleurt_checkpoint=BLEURT-20
```

Example record:
```json
{"reference": "This is a test.", "candidate": "This is the test."}
```

Implemented by `_json_generator()` [bleurt/score_files.py:64-78](), which reads the entire JSONL file into a Pandas DataFrame via `pd.read_json(..., lines=True)` and iterates over rows. Assertion errors are raised if either `reference` or `candidate` fields are missing from any record.

Sources: [bleurt/score_files.py:64-97]()

---

## All Flags

| Flag | Type | Default | Required | Description |
|------|------|---------|----------|-------------|
| `candidate_file` | string | `None` | Conditionally | Path to plain-text file of candidate sentences, one per line |
| `reference_file` | string | `None` | Conditionally | Path to plain-text file of reference sentences, one per line |
| `sentence_pairs_file` | string | `None` | Conditionally | Path to JSONL file; overrides `candidate_file` and `reference_file` |
| `scores_file` | string | `None` | No | Output file path. If omitted, scores are written to stdout |
| `bleurt_checkpoint` | string | `None` | No | Path to a BLEURT checkpoint directory. Defaults to the built-in test checkpoint (BERT-Tiny — not recommended) |
| `bleurt_batch_size` | integer | `16` | No | Number of sentence pairs processed per scoring batch |
| `read_buffer_size` | integer | `100000` | No | Number of sentence pairs accumulated in memory before calling the scorer |
| `batch_same_length` | bool | `False` | No | Enables `LengthBatchingBleurtScorer` for dynamic padding reduction (experimental) |

At least one of `sentence_pairs_file` or the pair (`reference_file` + `candidate_file`) must be provided. This is validated in `check_flags_and_score()` [bleurt/score_files.py:153-164]().

Sources: [bleurt/score_files.py:26-61]()

---

## Scoring Pipeline

**Internal data flow inside `score_files()`**

```mermaid
flowchart TD
    gen["generator\nyields (ref, cand) tuples"]
    buf["ref_buffer / cand_buffer\n(list, up to read_buffer_size items)"]
    consume["_consume_buffer()\ncalls scorer.score()"]
    scorer_choice{"batch_same_length\nflag?"}
    bleurt["BleurtScorer(bleurt_checkpoint)"]
    lbbleurt["LengthBatchingBleurtScorer(bleurt_checkpoint)"]
    scores_buf["scores_buffer\n(accumulated list of floats)"]
    out_check{"scores_file\nspecified?"}
    file_out["write to scores_file\none score per line"]
    stdout["print to stdout\none score per line"]

    gen --> buf
    buf -->|"len >= read_buffer_size"| consume
    scorer_choice -->|"False"| bleurt
    scorer_choice -->|"True"| lbbleurt
    bleurt --> consume
    lbbleurt --> consume
    consume --> scores_buf
    scores_buf --> out_check
    out_check -->|"Yes"| file_out
    out_check -->|"No"| stdout
```

Sources: [bleurt/score_files.py:100-150]()

### Buffer Processing

The `score_files()` function [bleurt/score_files.py:100-150]() accumulates sentence pairs into `ref_buffer` and `cand_buffer`. When the buffer reaches `read_buffer_size` entries, `_consume_buffer()` is called, which passes the buffered sentences to `scorer.score()` with `batch_size=bleurt_batch_size`. Scores are appended to `scores_buffer`. Any remaining entries after the loop finishes are flushed with a final `_consume_buffer()` call.

This two-level buffering separates **I/O batching** (`read_buffer_size`) from **model inference batching** (`bleurt_batch_size`).

| Parameter | Controls | Default |
|-----------|----------|---------|
| `read_buffer_size` | How many lines are held in memory at once | 100,000 |
| `bleurt_batch_size` | How many pairs are fed to the model per forward pass | 16 |

Sources: [bleurt/score_files.py:111-140]()

---

## Output

Each score is a floating-point number. For `BLEURT-20`, scores are roughly in the range `[0, 1]`, where `0` indicates a poor match and `1` indicates a near-perfect match. Values outside this range are possible.

- **With `scores_file`**: one score per line is written to the specified path using `tf.io.gfile.GFile` [bleurt/score_files.py:143-146]().
- **Without `scores_file`**: scores are printed to stdout, one per line [bleurt/score_files.py:147-149]().

Output order matches input order exactly.

---

## Scorer Selection

`score_files()` instantiates either `BleurtScorer` or `LengthBatchingBleurtScorer` from `bleurt/score.py` based on the `batch_same_length` flag. Both classes expose the same `score(references, candidates, batch_size)` interface.

```mermaid
flowchart LR
    flag["batch_same_length=False\n(default)"]
    flag2["batch_same_length=True"]
    bs["BleurtScorer\nfrom bleurt.score"]
    lbs["LengthBatchingBleurtScorer\nfrom bleurt.score"]
    method["scorer.score(references, candidates, batch_size)"]

    flag --> bs
    flag2 --> lbs
    bs --> method
    lbs --> method
```

Sources: [bleurt/score_files.py:115-121]()

For a full description of these classes and their internal behavior, see [2.2](#2.2). For guidance on when to use length-based batching and how much speedup to expect, see [2.4](#2.4).

---

## Getting All Options

To see the full set of flags at runtime:

```
python -m bleurt.score_files -helpshort
```

Sources: [README.md:83-87]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bleurt/finetune_test.py](bleurt/finetune_test.py)
- [bleurt/lib/modeling.py](bleurt/lib/modeling.py)
- [bleurt/score.py](bleurt/score.py)
- [bleurt/score_not_eager_test.py](bleurt/score_not_eager_test.py)
- [bleurt/score_test.py](bleurt/score_test.py)

</details>



This page documents the Python API for computing BLEURT scores from within Python programs. It covers the `BleurtScorer` and `LengthBatchingBleurtScorer` classes defined in [bleurt/score.py](), their constructor arguments, the `score()` method, batch size control, and the `close()` lifecycle method.

For scoring from the command line, see [2.1](#2.1). For embedding BLEURT inside a TensorFlow computation graph, see [2.3](#2.3). For performance tuning advice including when to prefer `LengthBatchingBleurtScorer`, see [2.4](#2.4).

---

## Overview

The Python API exposes two public scorer classes, both defined in [bleurt/score.py]():

| Class | Purpose |
|---|---|
| `BleurtScorer` | Standard scorer. Processes batches in input order. |
| `LengthBatchingBleurtScorer` | Sorts inputs by token length before batching to reduce wasted padding computation. |

Both classes share the same constructor signature and `score()` / `close()` interface.

---

## Class Instantiation

**Class diagram: scorer classes and their predictor backends**

```mermaid
classDiagram
    class BleurtScorer {
        +__init__(checkpoint, predict_fn)
        +score(references, candidates, batch_size)
        +close()
        -config
        -tokenizer
        -max_seq_length
        -_predictor
    }
    class LengthBatchingBleurtScorer {
        +__init__(checkpoint, predict_fn)
        +score(references, candidates, batch_size)
        -DEFAULT_SCORE
    }
    class Predictor {
        +initialize()
        +predict(input_dict)
        +close()
    }
    class EagerPredictor {
        +initialize()
        +predict(input_dict)
    }
    class LazyPredictor {
        +initialize()
        +predict(input_dict)
        +close()
        -session
        -_bleurt_graph
    }
    class PythonPredictor {
        +predict(input_dict)
    }
    BleurtScorer <|-- LengthBatchingBleurtScorer
    Predictor <|-- EagerPredictor
    Predictor <|-- LazyPredictor
    Predictor <|-- PythonPredictor
    BleurtScorer --> Predictor : "_predictor"
```

Sources: [bleurt/score.py:39-138](), [bleurt/score.py:142-224](), [bleurt/score.py:227-319]()

---

### `BleurtScorer.__init__`

[bleurt/score.py:145-173]()

```
BleurtScorer(checkpoint=None, predict_fn=None)
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `checkpoint` | `str` or `None` | `None` | Path to a BLEURT checkpoint directory. If `None`, falls back to the bundled `test_checkpoint` (BERT-Tiny, very inaccurate). |
| `predict_fn` | callable or `None` | `None` | Overrides the checkpoint-based predictor with a custom callable. Intended for testing only. |

On initialization, the constructor:
1. Reads `bleurt_config.json` from the checkpoint directory via `checkpoint_lib.read_bleurt_config`.
2. Constructs a tokenizer (WordPiece or SentencePiece depending on the checkpoint config).
3. Selects and initializes a predictor backend: `EagerPredictor` in TF2 eager mode, `LazyPredictor` in TF1 session mode.

For checkpoint directory structure and config schema, see [3.2](#3.2).

---

### `LengthBatchingBleurtScorer.__init__`

[bleurt/score.py:239-243]()

```
LengthBatchingBleurtScorer(checkpoint=None, predict_fn=None)
```

Same signature as `BleurtScorer`. Additionally asserts that the checkpoint's config has `dynamic_seq_length` set to `True`. If it does not, initialization raises an `AssertionError` with a descriptive message. Use `BleurtScorer` if your checkpoint does not support dynamic sequence lengths, or upgrade to a checkpoint that does (e.g., BLEURT-20).

---

## The `score()` Method

[bleurt/score.py:175-221]()

```
scorer.score(references=[], candidates=[], batch_size=None)
```

All arguments are **keyword-only**. Passing positional arguments raises an `AssertionError`.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `references` | `list[str]` | `[]` | Reference sentences. |
| `candidates` | `list[str]` | `[]` | Candidate sentences. Must be the same length as `references`. |
| `batch_size` | `int` or `None` | `None` | Number of sentence pairs per inference call. Defaults to `DEFAULT_BLEURT_BATCH_SIZE` (16) if `None`. |

**Returns:** A `list` of `float` values, one per input pair. The list length always equals `len(candidates)`.

**Edge cases:**
- If both lists are empty, returns `[]` immediately.
- If `len(candidates) != len(references)`, raises `AssertionError`.

---

### Scoring flow diagram

**Data flow through `BleurtScorer.score()`**

```mermaid
flowchart TD
    A["score(references, candidates, batch_size)"]
    B["Split into batches\n(step: batch_size)"]
    C["encoding.encode_batch()\nbatch_ref, batch_cand,\ntokenizer, max_seq_length"]
    D["input_ids\ninput_mask\nsegment_ids"]
    E["_predictor.predict(tf_input)"]
    F["Accumulate all_results"]
    G["Return list of floats"]

    A --> B --> C --> D --> E --> F --> G
```

Sources: [bleurt/score.py:175-221]()

---

### Length-batching variant

`LengthBatchingBleurtScorer.score()` [bleurt/score.py:245-319]() uses a different internal strategy:

1. Encodes **all** input pairs up front using `encoding.encode_batch`.
2. Computes actual token lengths from `input_mask` (sum per row).
3. Sorts examples by ascending length via `np.argsort`.
4. Processes sorted batches, cropping each batch's tensor to its actual max length (eliminating trailing padding tokens).
5. Scatters results back to the original order before returning.

This means each batch's sequence dimension is determined by the longest sentence in that batch, not the global maximum. The result is a reduction in wasted padding computation, typically 2–10× faster for heterogeneous-length inputs.

**Length-batching flow diagram**

```mermaid
flowchart TD
    A["LengthBatchingBleurtScorer.score()"]
    B["encoding.encode_batch()\nAll inputs at once"]
    C["np.sum(input_mask, axis=1)\nCompute seq_lengths"]
    D["np.argsort(seq_lengths)\nSort by length"]
    E["For each batch\nof sorted_indices"]
    F["Crop to batch_max_len\nRemove excess padding"]
    G["_predictor.predict(tf_input)"]
    H["Scatter results to\noriginal positions\nall_results[batch_indices]"]
    I["Return list in\noriginal order"]

    A --> B --> C --> D --> E --> F --> G --> H --> I
    H --> E
```

Sources: [bleurt/score.py:245-319]()

---

## TF2 Eager vs TF1 Session Mode

The predictor backend is selected automatically at `BleurtScorer` init time by `_create_predictor` [bleurt/score.py:131-138]() based on whether TensorFlow is running eagerly.

| Mode | Predictor class | How selected | Notes |
|---|---|---|---|
| TF2 eager (default) | `EagerPredictor` | `tf.executing_eagerly()` is `True` | Loads the SavedModel and calls `serving_default` signature directly. No session management needed. |
| TF1 / `tf.disable_eager_execution()` | `LazyPredictor` | `tf.executing_eagerly()` is `False` | Creates a `tf.Graph` and a `tf.compat.v1.Session`. **Requires calling `close()` when done.** |

`LazyPredictor` logs a warning at construction time reminding users to call `.close()` [bleurt/score.py:79]().

---

## The `close()` Method

[bleurt/score.py:223-224]()

```python
scorer.close()
```

Delegates to `self._predictor.close()`. In eager mode (`EagerPredictor`), this is a no-op. In TF1 session mode (`LazyPredictor`), it closes the underlying `tf.compat.v1.Session` [bleurt/score.py:116-117](), releasing GPU/CPU resources.

**Always call `close()` when using TF1 session mode** to avoid resource leaks.

Example pattern for TF1:

```
bleurt = score.BleurtScorer(checkpoint)
scores = bleurt.score(references=references, candidates=candidates)
bleurt.close()
```

This is demonstrated in the non-eager test suite at [bleurt/score_not_eager_test.py:44-49]().

---

## Batch Size

The constant `DEFAULT_BLEURT_BATCH_SIZE = 16` is defined at [bleurt/score.py:27](). It applies when `batch_size=None` is passed to `score()`.

Increasing `batch_size` raises throughput at the cost of higher memory usage. A value of 16 is suitable for CPU-only inference; values of 64–100 are typical when a GPU is available.

For a full discussion of batch size tuning and hardware trade-offs, see [2.4](#2.4).

---

## Quick Reference

```python
from bleurt import score

# Instantiate (eager mode, TF2)
scorer = score.BleurtScorer("BLEURT-20")

# Score sentence pairs (keyword args required)
scores = scorer.score(
    references=["This is a test."],
    candidates=["This is the test."]
)
# scores is a list of float

# With explicit batch size
scores = scorer.score(
    references=references,
    candidates=candidates,
    batch_size=64
)

# Length-batching variant (requires checkpoint with dynamic_seq_length)
scorer = score.LengthBatchingBleurtScorer("BLEURT-20")
scores = scorer.score(references=references, candidates=candidates)

# TF1 mode: must close session
scorer.close()
```

Sources: [bleurt/score.py:142-319](), [README.md:92-109](), [bleurt/score_test.py:42-88](), [bleurt/score_not_eager_test.py:44-67]()

---

# Page: TensorFlow Graph API

# TensorFlow Graph API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bleurt/score.py](bleurt/score.py)

</details>



This page documents the TensorFlow Graph API for BLEURT: the `create_bleurt_ops()` and `create_bleurt_preprocessing_ops()` functions in [bleurt/score.py](). These functions are used when you need to embed BLEURT scoring directly inside a TensorFlow computation graph — for example, to monitor quality metrics on the TensorBoard while training another model. For the simpler Python-based scoring interface, see [Python API](#2.2). For command-line usage, see [Command-Line Interface](#2.1).

---

## Overview

The TF Graph API exposes two factory functions. Each factory function, when called, builds and returns a callable that adds ops to the current TF graph.

| Factory Function | Returns | Purpose |
|---|---|---|
| `create_bleurt_ops()` | `bleurt_ops(references, candidates)` | End-to-end BLEURT scoring: string tensors in, score tensor out |
| `create_bleurt_preprocessing_ops()` | `bleurt_preprocessing_ops(references, candidates)` | Tokenization and encoding only; output is the `input_ids`/`input_mask`/`segment_ids` triple |

Both functions reside at [bleurt/score.py:393-487]().

---

## `create_bleurt_ops()`

`create_bleurt_ops` is the primary entry point for graph-mode scoring. It reads a checkpoint, instantiates a tokenizer, wires up preprocessing, loads the SavedModel, and returns a single callable that accepts raw string tensors.

### Signature

[bleurt/score.py:419-429]()

```
create_bleurt_ops(checkpoint=None, bleurt_model_fn=None)
```

| Parameter | Type | Description |
|---|---|---|
| `checkpoint` | `str` or `None` | Path to a BLEURT checkpoint directory. Defaults to the built-in `test_checkpoint` (BERT-Tiny) if `None`. |
| `bleurt_model_fn` | callable or `None` | Overrides the SavedModel with a custom function. Intended for testing only. |

**Returns:** A callable `bleurt_ops`.

### The returned `bleurt_ops` callable

[bleurt/score.py:437-485]()

```
bleurt_ops(references=<tf.string tensor>, candidates=<tf.string tensor>)
```

| Argument | Type | Description |
|---|---|---|
| `references` | `tf.Tensor` of dtype `tf.string`, shape `[N]` | Reference sentences |
| `candidates` | `tf.Tensor` of dtype `tf.string`, shape `[N]` | Candidate sentences to score |

Positional arguments are **not** accepted; both must be passed as keyword arguments.

**Returns:** A `dict` with key `"predictions"` mapping to a `tf.Tensor` of shape `[N]` containing the float BLEURT scores.

### Internal steps when `bleurt_ops` is called

When the returned `bleurt_ops` function is invoked, it performs the following steps in order:

**Data Flow through `create_bleurt_ops`**

```mermaid
flowchart TD
    A["references\n<tf.string>[N]"] --> PP["bleurt_preprocessing_ops\n(tf.numpy_function wrapping encode_batch)"]
    B["candidates\n<tf.string>[N]"] --> PP
    PP --> C["input_ids\n<tf.int64>[N, seq_len]"]
    PP --> D["input_mask\n<tf.int64>[N, seq_len]"]
    PP --> E["segment_ids\n<tf.int64>[N, seq_len]"]
    C --> SM["bleurt_model_ops\n(SavedModel serving_default signature)"]
    D --> SM
    E --> SM
    SM --> F["out dict\npredictions: <tf.float>[N]"]
```

Sources: [bleurt/score.py:456-485]()

1. Reads `max_seq_length`, `vocab_file`, `do_lower_case`, and `sp_model` from the checkpoint's config via `checkpoint_lib.read_bleurt_config`.
2. Creates a tokenizer using `tokenizers.create_tokenizer`.
3. Calls `create_bleurt_preprocessing_ops(tokenizer, max_seq_length)` to get the preprocessing callable.
4. Loads the SavedModel with `tf.saved_model.load(checkpoint)` and retrieves the `"serving_default"` signature as `bleurt_model_ops`.
5. Calls the preprocessing ops on the input tensors to produce `input_ids`, `input_mask`, `segment_ids`.
6. Feeds those tensors into `bleurt_model_ops` and returns the output dict.

---

## `create_bleurt_preprocessing_ops()`

This lower-level factory is used internally by `create_bleurt_ops`, but it can also be used independently if you want to separate tokenization from model inference.

### Signature

[bleurt/score.py:393-416]()

```
create_bleurt_preprocessing_ops(tokenizer, max_seq_length)
```

| Parameter | Type | Description |
|---|---|---|
| `tokenizer` | `lib.tokenizers.Tokenizer` | A WordPiece or SentencePiece tokenizer instance |
| `max_seq_length` | `int` | Maximum token sequence length for the BERT model |

**Returns:** A callable `bleurt_preprocessing_ops`.

### The returned `bleurt_preprocessing_ops` callable

```
bleurt_preprocessing_ops(references, candidates)
```

| Argument | Type | Description |
|---|---|---|
| `references` | `tf.Tensor` of dtype `tf.string` | Reference sentences |
| `candidates` | `tf.Tensor` of dtype `tf.string` | Candidate sentences |

**Returns:** A tuple `(input_ids, input_mask, segment_ids)`, each a `tf.Tensor` of dtype `tf.int64`.

The callable wraps `encoding.encode_batch` inside a `tf.numpy_function`, which means Python-side tokenization is called transparently as part of the graph execution.

For the full details of what `encode_batch` does internally (truncation, `[CLS]`/`[SEP]` assembly, padding), see [Text Encoding](#5.2).

---

## Module Relationship Diagram

This diagram maps the public API surface to the underlying code entities.

**Code Entity Relationships for TF Graph API**

```mermaid
graph TD
    subgraph "bleurt/score.py"
        CBP["create_bleurt_preprocessing_ops(tokenizer, max_seq_length)"]
        CBO["create_bleurt_ops(checkpoint, bleurt_model_fn)"]
        BO["bleurt_ops(references, candidates)"]
        BPO["bleurt_preprocessing_ops(references, candidates)"]
        PYE["_py_encode(references, candidates)"]
    end

    subgraph "bleurt/encoding.py"
        EB["encode_batch(refs, cands, tokenizer, max_seq_length)"]
    end

    subgraph "bleurt/checkpoint.py"
        RBC["read_bleurt_config(checkpoint)"]
    end

    subgraph "bleurt/lib/tokenizers.py"
        CT["create_tokenizer(vocab_file, do_lower_case, sp_model)"]
    end

    subgraph "TensorFlow SavedModel"
        SM["saved_model.load(checkpoint)\n.signatures['serving_default']"]
    end

    CBO -->|"calls"| RBC
    CBO -->|"calls"| CT
    CBO -->|"calls"| CBP
    CBO -->|"returns"| BO
    CBP -->|"returns"| BPO
    BPO -->|"tf.numpy_function wraps"| PYE
    PYE -->|"calls"| EB
    BO -->|"calls"| BPO
    BO -->|"calls"| SM
```

Sources: [bleurt/score.py:419-487](), [bleurt/score.py:393-416]()

---

## TF1 vs TF2 Compatibility

The README notes: [README.md:120-121]()

> Set `tf.enable_eager_execution()` if using TF 1.x.

| TF Version | Behavior |
|---|---|
| TF 2.x (eager by default) | `bleurt_ops` executes eagerly; the returned dict contains `EagerTensor` objects. |
| TF 1.x (with `enable_eager_execution()`) | Same as TF 2.x eager. |
| TF 1.x (graph mode, no eager) | `bleurt_ops` adds symbolic ops to the default graph; tensors must be evaluated inside a `tf.Session`. |

The preprocessing step uses `tf.numpy_function` [bleurt/score.py:411-414](), which is compatible with both eager and graph execution.

---

## Worked Example

The following example, drawn from the README [README.md:118-133](), embeds BLEURT scoring in a TF graph:

```python
import tensorflow as tf
# For TF 1.x: tf.enable_eager_execution()

from bleurt import score

references = tf.constant(["This is a test."])
candidates = tf.constant(["This is the test."])

bleurt_ops = score.create_bleurt_ops()          # factory call; reads checkpoint
bleurt_out = bleurt_ops(references=references,  # builds/executes graph ops
                        candidates=candidates)

assert bleurt_out["predictions"].shape == (1,)
print(bleurt_out["predictions"])
```

**Step-by-step breakdown:**

1. `tf.constant(...)` creates `tf.string` tensors of shape `[1]`.
2. `score.create_bleurt_ops()` is called **once**. It reads the checkpoint config, instantiates the tokenizer, and returns the `bleurt_ops` closure. The SavedModel is loaded at this point.
3. `bleurt_ops(references=..., candidates=...)` is called to execute the graph. Internally it runs `bleurt_preprocessing_ops` (which calls `encode_batch` via `tf.numpy_function`), then passes the encoded tensors to the SavedModel's `serving_default` signature.
4. The return value is a dict; `bleurt_out["predictions"]` is a float tensor of shape `[N]`.

> **Note:** `create_bleurt_ops()` is a factory — call it once to obtain the `bleurt_ops` function, then call `bleurt_ops` repeatedly with different input tensors. Calling `create_bleurt_ops()` on every scoring call would reload the checkpoint each time.

---

## Output Structure

The dict returned by `bleurt_ops` mirrors the `"serving_default"` signature of the underlying SavedModel.

| Key | Dtype | Shape | Description |
|---|---|---|---|
| `"predictions"` | `tf.float32` | `[N]` | One BLEURT score per input pair |

Score interpretation is the same as for the Python API: roughly 0 = random output, 1 = perfect match for the BLEURT-20 checkpoint. See [Key Concepts](#1.2) for details on score ranges and comparability across checkpoints.

Sources: [bleurt/score.py:480-485](), [README.md:112-135]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bleurt/length_batching_test.py](bleurt/length_batching_test.py)
- [bleurt/lib/tokenizers.py](bleurt/lib/tokenizers.py)
- [bleurt/score.py](bleurt/score.py)
- [bleurt/score_files.py](bleurt/score_files.py)

</details>



This page explains the techniques available to improve BLEURT inference throughput: batch size tuning, length-based batching, GPU utilization, and use of distilled checkpoints. It covers both the Python API and the CLI entry points.

For general API usage (constructor arguments, `score()` signatures, etc.), see [Python API](#2.2). For available checkpoints and their accuracy/speed trade-offs, see [Available Checkpoints](#3.1).

---

## Overview of Optimization Axes

There are three independent axes of optimization that can be combined:

| Axis | Mechanism | Speedup type | Trade-off |
|---|---|---|---|
| Batch size | `bleurt_batch_size` flag / `batch_size` arg | GPU/CPU utilization | Memory usage |
| Length batching | `LengthBatchingBleurtScorer` / `batch_same_length` flag | Reduces wasted padding compute | Requires `dynamic_seq_length` checkpoint |
| Distilled checkpoint | `BLEURT-20-D{3,6,12}` | Smaller model, fewer layers | Minor accuracy loss |

These three are fully composable. The README shows a combined example that achieves up to ~20× speedup on large files.

---

## Batch Size Tuning

**How it works:** BLEURT processes sentence pairs in fixed-size batches. Each batch is encoded into a padded tensor of shape `[batch_size, max_seq_length]` and passed to the model in a single forward pass.

The default batch size is defined as a module-level constant:

[bleurt/score.py:27-27]()

```
DEFAULT_BLEURT_BATCH_SIZE = 16
```

This default is applied whenever `batch_size=None` is passed to `score()`:

[bleurt/score.py:200-202]()

In the CLI, the flag is:

[bleurt/score_files.py:50-51]()

```
-bleurt_batch_size=16
```

**Guidance:**

| Environment | Suggested `bleurt_batch_size` |
|---|---|
| CPU only (laptop) | 16 (default) |
| GPU workstation | 100 or higher |
| Low-memory device | 8 or lower |

Increasing `bleurt_batch_size` reduces the number of separate model calls and makes better use of GPU parallelism, but increases peak memory. Decrease it if you see out-of-memory errors.

Sources: [bleurt/score.py:27-27](), [bleurt/score.py:200-214](), [bleurt/score_files.py:50-51]()

---

## Length-Based Batching

### Why It Matters

Standard batching pads all sequences in a batch to the length of the longest sequence. If sentence lengths vary widely, most of the tensor is padding, and the transformer wastes compute on those tokens.

**Length-based batching** sorts the input by sequence length before batching, so sequences within the same batch have similar lengths. The resulting tensor can then be truncated to the actual maximum length of that batch, eliminating most padding.

Typical speedup: **2–10×** on real-world corpora.

### Implementation

**Diagram: Standard Batching vs. Length-Based Batching**

```mermaid
graph TD
    subgraph "Standard BleurtScorer"
        A["score()"]
        B["encode_batch() → fixed shape [N, max_seq_length]"]
        C["Split into chunks of batch_size"]
        D["predictor.predict() — each tensor padded to max_seq_length"]
        A --> B --> C --> D
    end

    subgraph "LengthBatchingBleurtScorer"
        E["score()"]
        F["encode_batch() → full tensor [N, max_seq_length]"]
        G["argsort by input_mask sum (seq_lengths)"]
        H["Slice batch_indices from sorted order"]
        I["Truncate to batch_max_len"]
        J["predictor.predict() — tensor padded only to batch_max_len"]
        E --> F --> G --> H --> I --> J
    end
```

The `LengthBatchingBleurtScorer.score()` method:

1. Encodes the entire input at once with `encoding.encode_batch()`.
2. Computes per-example sequence lengths as `np.sum(input_mask, axis=1)`.
3. Sorts examples by length using `np.argsort(seq_lengths)`.
4. For each batch, finds the maximum length (`batch_max_len`) and slices the padded tensors to `[:, :batch_max_len]`.
5. Runs inference on the trimmed tensor.
6. Scatters results back to the original order.

[bleurt/score.py:245-319]()

### Prerequisite: `dynamic_seq_length`

Length batching requires a checkpoint that was exported with variable sequence length support. The constructor asserts this:

[bleurt/score.py:241-243]()

```python
assert self.config["dynamic_seq_length"] or predict_fn
```

Standard BERT-based checkpoints may not have this flag set. BLEURT-20 and checkpoints produced by `run_finetuning_pipeline` with `FLAGS.dynamic_seq_length = True` support it.

### Enabling Length Batching

**Python API:**

```python
from bleurt import score

scorer = score.LengthBatchingBleurtScorer("BLEURT-20")
scores = scorer.score(references=refs, candidates=cands, batch_size=100)
```

**CLI:**

```
python -m bleurt.score_files \
  -candidate_file=candidates \
  -reference_file=references \
  -bleurt_checkpoint=BLEURT-20 \
  -batch_same_length=True \
  -bleurt_batch_size=100
```

The `score_files` function checks `FLAGS.batch_same_length` to select the scorer class:

[bleurt/score_files.py:115-121]()

Sources: [bleurt/score.py:227-319](), [bleurt/score_files.py:59-61](), [bleurt/score_files.py:115-121](), [bleurt/length_batching_test.py:79-109]()

---

## GPU Acceleration

BLEURT's model inference runs through TensorFlow's `SavedModel` serving signature. TensorFlow automatically places operations on a GPU if one is available and the appropriate CUDA libraries are installed. No code changes are required.

The text encoding step (tokenization and assembly of `input_ids` / `input_mask` / `segment_ids`) runs in Python/NumPy and stays on the CPU:

[bleurt/score.py:207-208]()

Only the `predictor.predict()` call involves tensor operations that TensorFlow may dispatch to the GPU:

[bleurt/score.py:65-71]()

**To maximize GPU utilization:**
- Use a larger `bleurt_batch_size` (e.g., 100) so each forward pass is large enough to saturate GPU cores.
- Combine with length-based batching to avoid wasting GPU memory on padding.

Sources: [bleurt/score.py:52-71](), [bleurt/score.py:207-214](), [README.md:5-5]()

---

## Distilled Checkpoints

Distillation produces smaller models that are faster but slightly less accurate. BLEURT provides three distilled variants of BLEURT-20:

| Checkpoint | Layers | Relative size | Notes |
|---|---|---|---|
| `BLEURT-20` | 32 (RemBERT) | 1× (baseline) | Recommended for accuracy |
| `BLEURT-20-D12` | 12 | ~3.5× smaller | Good accuracy/speed balance |
| `BLEURT-20-D6` | 6 | Smaller still | Faster, more accuracy loss |
| `BLEURT-20-D3` | 3 | Smallest | Fastest, most accuracy loss |

**Important:** Scores from distilled models are **not numerically comparable** to scores from `BLEURT-20`. They are strongly correlated but calibrated differently. Do not mix checkpoints within an evaluation.

Download example:

```
wget https://storage.googleapis.com/bleurt-oss-21/BLEURT-20-D12.zip
unzip BLEURT-20-D12.zip
```

Sources: [README.md:183-203]()

---

## Combining All Three Techniques

**Diagram: Data Flow with All Optimizations Enabled**

```mermaid
flowchart TD
    input["Input files\ncandidates / references"]
    scorer["LengthBatchingBleurtScorer\n(checkpoint=BLEURT-20-D12)"]
    encode["encoding.encode_batch()\nfull corpus encoding"]
    sort["argsort by seq_lengths\nnp.argsort"]
    batch["Batch loop\nbatch_size=100"]
    trim["Trim to batch_max_len\ninput_ids[:, :batch_max_len]"]
    predict["EagerPredictor.predict()\nSavedModel forward pass (GPU)"]
    scatter["Scatter to all_results[batch_indices]"]
    output["Score list\noriginal order"]

    input --> scorer
    scorer --> encode
    encode --> sort
    sort --> batch
    batch --> trim
    trim --> predict
    predict --> scatter
    scatter --> output
```

CLI command combining all optimizations:

```
python -m bleurt.score_files \
  -candidate_file=candidates \
  -reference_file=references \
  -bleurt_batch_size=100 \
  -batch_same_length=True \
  -bleurt_checkpoint=BLEURT-20-D12
```

[README.md:189-203]()

---

## Summary: Flag and Class Reference

**Diagram: Optimization Controls and Their Code Locations**

```mermaid
graph LR
    subgraph "CLI Flags (bleurt/score_files.py)"
        F1["-bleurt_batch_size"]
        F2["-batch_same_length"]
        F3["-bleurt_checkpoint"]
    end

    subgraph "Python API (bleurt/score.py)"
        C1["BleurtScorer"]
        C2["LengthBatchingBleurtScorer"]
        M1["score(batch_size=...)"]
    end

    subgraph "Constants"
        K1["DEFAULT_BLEURT_BATCH_SIZE=16"]
    end

    F1 --> M1
    F2 --> C2
    F3 --> C1
    F3 --> C2
    K1 --> M1
    C2 --> |"requires dynamic_seq_length"| F3
```

| Control | Location | Default | Effect |
|---|---|---|---|
| `batch_size` arg | `BleurtScorer.score()` | `DEFAULT_BLEURT_BATCH_SIZE` (16) | Pairs per model call |
| `-bleurt_batch_size` | `bleurt/score_files.py:50` | 16 | CLI equivalent of above |
| `LengthBatchingBleurtScorer` | `bleurt/score.py:227` | N/A | Enables length-sorted batching |
| `-batch_same_length` | `bleurt/score_files.py:59` | False | CLI equivalent of above |
| Distilled checkpoint | checkpoint directory | — | Reduces model size/layers |

Sources: [bleurt/score.py:27-27](), [bleurt/score.py:175-221](), [bleurt/score.py:227-319](), [bleurt/score_files.py:50-61]()

---

# Page: Checkpoints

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

# Page: Available Checkpoints

# Available Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bleurt/lib/bert_tokenization.py](bleurt/lib/bert_tokenization.py)
- [checkpoints.md](checkpoints.md)
- [wmt_experiments.md](wmt_experiments.md)

</details>



This page lists all publicly downloadable BLEURT checkpoints, their download URLs, architecture details, and accuracy/speed trade-offs. It covers which checkpoint to use for a given scenario and describes the families of models that have been released.

> **Note:** Scores produced by different checkpoints are not directly comparable. Each checkpoint is a distinct model. Switching checkpoints mid-evaluation invalidates cross-run comparisons. For details on the on-disk structure of a checkpoint directory, see [Checkpoint File Format](#3.2). For fine-tuning an existing checkpoint, see [Fine-tuning](#4).

---

## Checkpoint Families

Three distinct families of checkpoints have been released, reflecting the evolution of the BLEURT models.

**Checkpoint family overview:**

```mermaid
graph TD
    subgraph "BLEURT-20 Family (RemBERT-based, multilingual)"
        B20["BLEURT-20\n(579M params, 32 layers)"]
        D12["BLEURT-20-D12\n(167M params, 12 layers)"]
        D6["BLEURT-20-D6\n(45M params, 6 layers)"]
        D3["BLEURT-20-D3\n(30M params, 3 layers)"]
        B20 -->|"distillation"| D12
        B20 -->|"distillation"| D6
        B20 -->|"distillation"| D3
    end

    subgraph "Historical BERT-English Family"
        BL["BLEURT-Large\n(24 layers, 1024 hidden)"]
        BB["BLEURT-Base\n(12 layers, 768 hidden)"]
        BT["BLEURT-Tiny\n(2 layers, 128 hidden)"]
    end

    subgraph "Mid-trained BERT Checkpoints"
        MT_L["bert-large-midtrained"]
        MT_B["bert-base-midtrained"]
        MT_T["bert-tiny-midtrained"]
    end

    MT_L -->|"WMT fine-tuning"| BL
    MT_B -->|"WMT fine-tuning"| BB
    MT_T -->|"WMT fine-tuning"| BT
```

Sources: [checkpoints.md:1-117](), [README.md:137-203]()

---

## Recommended Checkpoint: BLEURT-20

**BLEURT-20** is the currently recommended checkpoint for all production use and results reporting.

| Property | Value |
|---|---|
| Base model | [RemBERT](https://arxiv.org/pdf/2010.12821.pdf) (32 layers) |
| Parameters | 579M |
| Max sequence length | 512 tokens |
| Tokenizer | SentencePiece |
| Language support | Tested on 13 languages; theoretically 100+ (multilingual C4) |
| Download | `https://storage.googleapis.com/bleurt-oss-21/BLEURT-20.zip` |

**Training data:**
- ~430K human-rated sentence pairs from WMT Metrics Shared Task, years 2015–2019
- ~160K synthetic sentence pairs (perfect copies and randomly-sampled catastrophic outputs)

**Score interpretation:** BLEURT-20 scores are roughly in the range [0, 1], where 0 indicates a random output and 1 indicates a perfect match. Values slightly below 0 or above 1 are possible.

**Usage example:**
```bash
wget https://storage.googleapis.com/bleurt-oss-21/BLEURT-20.zip .
unzip BLEURT-20.zip
python -m bleurt.score_files \
  -candidate_file=bleurt/test_data/candidates \
  -reference_file=bleurt/test_data/references \
  -bleurt_checkpoint=BLEURT-20
```

Sources: [checkpoints.md:15-21](), [README.md:34-51](), [README.md:157-168]()

---

## Distilled Variants of BLEURT-20

Three compressed versions of BLEURT-20 are available. They are produced by model distillation, which is a **lossy** process. Outputs from distilled models are not directly comparable to BLEURT-20 outputs, though they are strongly correlated.

| Model | Layers | Parameters | Kendall τ (to-En) | Kendall τ (from-En) | Runtime (no GPU) | Runtime (GPU) | Download |
|---|---|---|---|---|---|---|---|
| BLEURT-20 | 32 | 579M | 0.228 | 0.520 | 80.4 min/1K | 3.8 min/1K | [BLEURT-20.zip](https://storage.googleapis.com/bleurt-oss-21/BLEURT-20.zip) |
| BLEURT-20-D12 | 12 | 167M | 0.219 | 0.467 | 24.4 min/1K | 1.2 min/1K | [BLEURT-20-D12.zip](https://storage.googleapis.com/bleurt-oss-21/BLEURT-20-D12.zip) |
| BLEURT-20-D6 | 6 | 45M | 0.211 | 0.429 | 5.4 min/1K | 0.4 min/1K | [BLEURT-20-D6.zip](https://storage.googleapis.com/bleurt-oss-21/BLEURT-20-D6.zip) |
| BLEURT-20-D3 | 3 | 30M | 0.191 | 0.385 | 2.7 min/1K | 0.2 min/1K | [BLEURT-20-D3.zip](https://storage.googleapis.com/bleurt-oss-21/BLEURT-20-D3.zip) |

- Kendall τ scores are segment-level correlation with human ratings on WMT Metrics'20.
- Runtime figures assume no additional optimizations. Length-based batching (see [Performance Optimization](#2.4)) yields a further 2–10× speedup.
- Parameter counts exclude the terminal fully-connected regression head.

**Accuracy vs. speed trade-off diagram:**

```mermaid
graph LR
    subgraph "Accuracy (Kendall τ, from-En)"
        A_D3["BLEURT-20-D3\n0.385"]
        A_D6["BLEURT-20-D6\n0.429"]
        A_D12["BLEURT-20-D12\n0.467"]
        A_B20["BLEURT-20\n0.520"]
    end
    subgraph "GPU Runtime per 1K inputs (mins)"
        R_D3["D3: 0.2 min"]
        R_D6["D6: 0.4 min"]
        R_D12["D12: 1.2 min"]
        R_B20["BLEURT-20: 3.8 min"]
    end
    A_D3 --- R_D3
    A_D6 --- R_D6
    A_D12 --- R_D12
    A_B20 --- R_B20
```

**Recommended distilled model for most speed-sensitive use cases:** `BLEURT-20-D12`. It reduces parameter count by ~3.5× at a modest accuracy cost, and is referenced in `README.md` as the example for combining all three speed optimizations.

**Quick-start for BLEURT-20-D12 with all optimizations:**
```bash
wget https://storage.googleapis.com/bleurt-oss-21/BLEURT-20-D12.zip .
unzip BLEURT-20-D12.zip
python -m bleurt.score_files \
  -candidate_file=bleurt/test_data/candidates \
  -reference_file=bleurt/test_data/references \
  -bleurt_batch_size=100 \
  -batch_same_length=True \
  -bleurt_checkpoint=BLEURT-20-D12
```

Sources: [checkpoints.md:24-35](), [README.md:185-203]()

---

## Historical BERT-English Checkpoints

These checkpoints are provided for archival purposes. They are **English-only** and based on BERT (not RemBERT). They were trained in three steps:
1. Standard BERT pre-training ([Devlin et al.](https://arxiv.org/abs/1810.04805), [Turc et al.](https://arxiv.org/abs/1908.08962))
2. Pre-training on synthetic ratings data
3. Fine-tuning on WMT Metrics human ratings (years 2015–2018)

Training used 20K steps, batch size 16, exporting every 250 steps.

| Name | Max Tokens | Layers | Hidden Units | Download |
|---|---|---|---|---|
| BLEURT-Tiny (test checkpoint) | 128 | 2 | 128 | [bleurt-tiny-128.zip](https://storage.googleapis.com/bleurt-oss/bleurt-tiny-128.zip) |
| BLEURT-Tiny | 512 | 2 | 128 | [bleurt-tiny-512.zip](https://storage.googleapis.com/bleurt-oss/bleurt-tiny-512.zip) |
| BLEURT-Base *(previously recommended)* | 128 | 12 | 768 | [bleurt-base-128.zip](https://storage.googleapis.com/bleurt-oss/bleurt-base-128.zip) |
| BLEURT-Base | 512 | 12 | 768 | [bleurt-base-512.zip](https://storage.googleapis.com/bleurt-oss/bleurt-base-512.zip) |
| BLEURT-Large | 128 | 24 | 1024 | [bleurt-large-128.zip](https://storage.googleapis.com/bleurt-oss/bleurt-large-128.zip) |
| BLEURT-Large | 512 | 24 | 1024 | [bleurt-large-512.zip](https://storage.googleapis.com/bleurt-oss/bleurt-large-512.zip) |

**Max tokens** refers to the total number of WordPiece tokens after concatenating reference and candidate (plus 3 special tokens: `[CLS]` and two `[SEP]`). Inputs that exceed this limit are truncated. See [Text Encoding](#5.2) for the truncation behavior.

> The 128-token BLEURT-Tiny variant is the default `test_checkpoint` bundled with the BLEURT source tree at `bleurt/test_checkpoint`. It is intentionally inaccurate and intended for unit tests only. Do not use it for evaluation.

These checkpoints use WordPiece tokenization (`vocab.txt`), unlike BLEURT-20 which uses SentencePiece. This affects which `bleurt_config.json` fields are populated (see [Checkpoint File Format](#3.2)).

Fine-tuning these checkpoints is supported via `bleurt.finetune`. Fine-tuning BLEURT-20 (RemBERT-based) is not currently supported by the fine-tuning pipeline. See [Fine-tuning](#4) for more detail.

Sources: [checkpoints.md:37-52](), [README.md:80]()

---

## Mid-trained BERT Checkpoints

These are BERT checkpoints that have undergone the synthetic pre-training step (step 2 above) but have **not** been fine-tuned on human ratings. They serve as starting points for training a new BLEURT metric from scratch, without starting from a fully trained BLEURT checkpoint.

| Pre-trained Model | Download |
|---|---|
| BERT-tiny (mid-trained) | [bert-tiny-midtrained.zip](https://storage.googleapis.com/bleurt-oss/bert-tiny-midtrained.zip) |
| BERT-base (mid-trained) | [bert-base-midtrained.zip](https://storage.googleapis.com/bleurt-oss/bert-base-midtrained.zip) |
| BERT-large (mid-trained) | [bert-large-midtrained.zip](https://storage.googleapis.com/bleurt-oss/bert-large-midtrained.zip) |

To fine-tune one of these via `bleurt.finetune`, pass the checkpoint path as `-init_checkpoint` (rather than `-init_bleurt_checkpoint`) and provide `bert_config.json` and `vocab.txt` explicitly. See [Fine-tuning Pipeline](#4.1) for the full invocation.

Sources: [checkpoints.md:92-116]()

---

## Score Comparability Warning

Scores produced by different checkpoints are **not directly comparable**. Each checkpoint is a separately trained regression model with its own output scale and calibration. This applies even to checkpoints within the same family (e.g., comparing BLEURT-20-D3 scores against BLEURT-20 scores on the same inputs is not meaningful for absolute comparison).

For system-level evaluation, always use the same checkpoint throughout a benchmark run, and report which checkpoint was used when publishing results. See [Interpreting Scores](#1.2) for guidance on score semantics per checkpoint.

Sources: [checkpoints.md:5-5](), [README.md:158-162]()

---

## Language Coverage

| Checkpoint Family | Languages |
|---|---|
| BLEURT-20 / D3 / D6 / D12 | Tested: Chinese, Czech, English, French, German, Japanese, Korean, Polish, Portuguese, Russian, Spanish, Tamil, Vietnamese. Theoretically supports 100+ languages from multilingual C4. |
| Historical BERT-English | English only |
| Mid-trained BERT | English only |

Sources: [README.md:165-169]()

---

# Page: Checkpoint File Format

# Checkpoint File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/checkpoint.py](bleurt/checkpoint.py)
- [bleurt/test_checkpoint/bert_config.json](bleurt/test_checkpoint/bert_config.json)
- [bleurt/test_checkpoint/bleurt_config.json](bleurt/test_checkpoint/bleurt_config.json)
- [bleurt/test_checkpoint/variables/variables.index](bleurt/test_checkpoint/variables/variables.index)

</details>



This page describes the on-disk layout of a BLEURT checkpoint directory: the files it contains, the schema of each configuration file, and how the runtime resolves paths from the config. For information on which checkpoints are available for download, see [Available Checkpoints](#3.1). For the code that creates and reads checkpoint directories, see [Checkpoint Management](#5.4).

---

## Purpose and Scope

A BLEURT checkpoint is a self-contained directory. It bundles a BERT-family model's weight variables, its architecture definition, its tokenizer vocabulary, and a BLEURT-specific configuration file. The scoring runtime requires only this directory path — no other external files are needed at inference time.

---

## Directory Layout

**Checkpoint Directory Tree**

```mermaid
graph TD
    root["<checkpoint_dir>/"]
    root --> cfg["bleurt_config.json"]
    root --> bcfg["bert_config.json"]
    root --> vocab["vocab.txt\n(WordPiece models only)"]
    root --> sp_model["sent_piece.model\n(SentencePiece models only)"]
    root --> sp_vocab["sent_piece.vocab\n(SentencePiece models only)"]
    root --> vardir["variables/"]
    vardir --> varidx["variables.index"]
    vardir --> vardata["variables.data-?????-of-?????"]
```

Sources: [bleurt/checkpoint.py:26-27](), [bleurt/checkpoint.py:133-177](), [bleurt/test_checkpoint/bleurt_config.json:1]()

The two tokenizer vocabulary slots (`vocab.txt` vs. `sent_piece.*`) are mutually exclusive. WordPiece models (BERT-based) use `vocab.txt`; SentencePiece models (RemBERT-based, e.g. BLEURT-20) use `sent_piece.model` and `sent_piece.vocab`.

---

## `bleurt_config.json`

This file is the entry point for the runtime. Its path is assembled in `read_bleurt_config` as `os.path.join(path, CONFIG_FILE)`, where `CONFIG_FILE = "bleurt_config.json"` [bleurt/checkpoint.py:26]().

All file-valued fields are stored as **relative paths** inside the config. At load time, `read_bleurt_config` joins them with the checkpoint directory to produce absolute paths [bleurt/checkpoint.py:98-115]().

### Schema

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | yes | Human-readable name for the checkpoint |
| `bert_config_file` | string (path) | yes | Relative path to `bert_config.json` |
| `max_seq_length` | integer | yes | Maximum token sequence length fed to the model |
| `vocab_file` | string (path) or `null` | yes | Relative path to `vocab.txt`; `null` for SentencePiece models |
| `do_lower_case` | boolean or `null` | yes | Whether to lowercase text before WordPiece tokenization; `null` for SentencePiece models |
| `sp_model` | string (path stem) or `null` | yes | Relative path **stem** (no extension) for SentencePiece files; `null` for WordPiece models |
| `dynamic_seq_length` | boolean | no | Enables variable-length batching; defaults to `false` for backward compatibility |

Sources: [bleurt/checkpoint.py:82-130](), [bleurt/checkpoint.py:164-176](), [bleurt/test_checkpoint/bleurt_config.json:1]()

### Example (WordPiece / BERT)

```json
{
  "name": "dbleurt_tiny",
  "vocab_file": "vocab.txt",
  "bert_config_file": "bert_config.json",
  "do_lower_case": true,
  "max_seq_length": 512
}
```

Sources: [bleurt/test_checkpoint/bleurt_config.json:1]()

### Example (SentencePiece / RemBERT)

```json
{
  "name": "BLEURT-20",
  "bert_config_file": "bert_config.json",
  "max_seq_length": 512,
  "vocab_file": null,
  "do_lower_case": null,
  "sp_model": "sent_piece",
  "dynamic_seq_length": false
}
```

Sources: [bleurt/checkpoint.py:164-176]()

---

## `bert_config.json`

This file defines the BERT/RemBERT model architecture. It is a standard BERT configuration file. The runtime reads it via the path stored in `bleurt_config["bert_config_file"]`.

### Schema

| Field | Type | Description |
|---|---|---|
| `hidden_size` | integer | Dimensionality of the encoder layers and pooler |
| `num_hidden_layers` | integer | Number of transformer blocks |
| `num_attention_heads` | integer | Number of attention heads per transformer block |
| `intermediate_size` | integer | Dimensionality of the feed-forward "intermediate" layer |
| `hidden_act` | string | Activation function (e.g. `"gelu"`) |
| `hidden_dropout_prob` | float | Dropout probability for hidden layers |
| `attention_probs_dropout_prob` | float | Dropout probability for attention weights |
| `max_position_embeddings` | integer | Maximum sequence length the position embeddings support |
| `type_vocab_size` | integer | Vocabulary size for segment (token type) embeddings |
| `vocab_size` | integer | Total vocabulary size |
| `initializer_range` | float | Standard deviation of truncated normal weight initializer |

Sources: [bleurt/test_checkpoint/bert_config.json:1]()

### Example (small test checkpoint)

```json
{
  "hidden_size": 128,
  "hidden_act": "gelu",
  "initializer_range": 0.02,
  "vocab_size": 30522,
  "hidden_dropout_prob": 0.1,
  "num_attention_heads": 2,
  "type_vocab_size": 2,
  "max_position_embeddings": 512,
  "num_hidden_layers": 2,
  "intermediate_size": 512,
  "attention_probs_dropout_prob": 0.1
}
```

Sources: [bleurt/test_checkpoint/bert_config.json:1]()

---

## Vocabulary Files

### WordPiece (`vocab.txt`)

Used by BERT-based checkpoints. A plain text file where each line is one WordPiece token. Referenced by `bleurt_config["vocab_file"]`. The `do_lower_case` field in `bleurt_config.json` controls casing behavior during tokenization.

### SentencePiece (`sent_piece.model` / `sent_piece.vocab`)

Used by RemBERT-based checkpoints (BLEURT-20 family). The `sp_model` field in `bleurt_config.json` stores the path **stem** (e.g. `"sent_piece"`). At load time, `read_bleurt_config` appends `.model` and `.vocab` to resolve and validate both files individually [bleurt/checkpoint.py:110-115]().

`finalize_bleurt_checkpoint` copies the source SentencePiece files into the checkpoint directory under the fixed names `sent_piece.model` and `sent_piece.vocab` [bleurt/checkpoint.py:153-162]().

Sources: [bleurt/checkpoint.py:110-115](), [bleurt/checkpoint.py:145-162]()

---

## `variables/` — Model Weights

The `variables/` subdirectory holds TensorFlow checkpoint shards in the standard format:

- `variables.index` — shard index file
- `variables.data-?????-of-?????` — one or more binary data shards containing the actual weight tensors

The constant `WEIGHTS_FILE = os.path.join("variables", "variables")` [bleurt/checkpoint.py:27]() is the stem passed to TensorFlow's checkpoint-reading APIs. After `read_bleurt_config` runs, the resolved path is stored in the returned dict as `bleurt_config["tf_checkpoint_variables"]` [bleurt/checkpoint.py:118]().

Sources: [bleurt/checkpoint.py:27](), [bleurt/checkpoint.py:118](), [bleurt/test_checkpoint/variables/variables.index:1]()

---

## How `read_bleurt_config` Resolves Paths

**Path Resolution Flow in `read_bleurt_config`**

```mermaid
flowchart TD
    A["read_bleurt_config(path)"]
    B["assert path exists"]
    C["load bleurt_config.json\nas JSON"]
    D["iterate over all keys"]
    E{"key ends with\n_file or _dir?"}
    F["join(path, value)\ncheck file exists\nreplace value with abs path"]
    G{"key == sp_model?"}
    H["check .model exists\ncheck .vocab exists\nreplace with join(path, stem)"]
    I["set chkpt_dir = path"]
    J["set tf_checkpoint_variables\n= join(path, variables/variables)"]
    K["handle missing sp_model\n(default None)"]
    L["handle missing dynamic_seq_length\n(default False)"]
    M["return resolved config dict"]

    A --> B --> C --> D
    D --> E
    E -- yes --> F --> D
    E -- no --> G
    G -- yes --> H --> D
    G -- no --> D
    D --> I --> J --> K --> L --> M
```

Sources: [bleurt/checkpoint.py:82-130]()

The returned dictionary contains all the original JSON fields (with path values replaced by absolute paths), plus two synthetic keys added at runtime:

| Synthetic Key | Value |
|---|---|
| `chkpt_dir` | The `path` argument passed to `read_bleurt_config` |
| `tf_checkpoint_variables` | `os.path.join(path, "variables", "variables")` |

---

## How `finalize_bleurt_checkpoint` Assembles a Checkpoint

This function is called at the end of fine-tuning to package a TF Estimator export directory into a valid BLEURT checkpoint [bleurt/checkpoint.py:133-177]().

**Checkpoint Assembly by `finalize_bleurt_checkpoint`**

```mermaid
flowchart LR
    flags["FLAGS / init_bleurt_checkpoint"]
    params["get_bleurt_params_from_flags_or_ckpt()"]
    flags --> params
    params -->|"bert_config_file"| copy_bert["copy → bert_config.json"]
    params -->|"vocab_file (if set)"| copy_vocab["copy → vocab.txt"]
    params -->|"sp_model (if set)"| copy_sp1["copy → sent_piece.model"]
    params -->|"sp_model (if set)"| copy_sp2["copy → sent_piece.vocab"]
    copy_bert --> write_cfg["write bleurt_config.json"]
    copy_vocab --> write_cfg
    copy_sp1 --> write_cfg
    copy_sp2 --> write_cfg
    write_cfg --> done["valid BLEURT checkpoint"]
```

Sources: [bleurt/checkpoint.py:133-177]()

After this function runs, the export directory contains all required files and is ready to be used as a `bleurt_checkpoint` argument to `BleurtScorer` or the CLI.

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/finetune.py](bleurt/finetune.py)
- [checkpoints.md](checkpoints.md)

</details>



This page covers when and how to fine-tune a BLEURT or BERT checkpoint on a custom set of human ratings, including the two supported starting points and a quick-start example. For the internal details of `run_finetuning_pipeline()`, see [Fine-tuning Pipeline](#4.1). For the full list of training flags (learning rate, optimizer, batch size, etc.), see [Training Configuration](#4.2). For information on the checkpoint file format produced after fine-tuning, see [Checkpoint File Format](#3.2).

---

## When to Fine-tune

Fine-tuning adapts a pre-trained model to a domain-specific or language-specific set of human ratings. It is appropriate when:

- The available checkpoints (see [Available Checkpoints](#3.1)) underperform on your target language pair or domain.
- You have a labeled dataset of `(reference, candidate, score)` triples to train on.
- You want to create a metric tailored to a specific evaluation task (e.g., summarization, dialogue).

> **Note:** Scores produced by different checkpoints are not directly comparable. A fine-tuned checkpoint is a new model and its outputs should not be compared to those of the base checkpoint.

---

## Two Starting Points

BLEURT fine-tuning supports two distinct initialization strategies:

**Fine-tuning diagram: starting points**

```mermaid
graph TD
    A["Existing BLEURT checkpoint\n(bleurt_config.json present)"] -->|"-init_bleurt_checkpoint"| FT["bleurt.finetune\nrun_finetuning_pipeline()"]
    B["Raw BERT checkpoint\n(variables/variables)"] -->|"-init_checkpoint\n-bert_config_file\n-vocab_file"| FT
    FT --> C["New BLEURT checkpoint\n(exported to model_dir/export/bleurt_best/)"]
```

| Starting point | Key flag | When to use |
|---|---|---|
| Existing BLEURT checkpoint | `-init_bleurt_checkpoint` | Adapting an already fine-tuned metric to new data |
| Raw BERT/RemBERT checkpoint | `-init_checkpoint` + `-bert_config_file` + `-vocab_file` | Training a new metric from scratch |

Sources: [checkpoints.md:56-116](), [bleurt/finetune.py:48-106]()

---

## Quick-Start Examples

### From an Existing BLEURT Checkpoint

```
python -m bleurt.finetune \
  -init_bleurt_checkpoint=bleurt/test_checkpoint \
  -model_dir=my_new_bleurt_checkpoint \
  -train_set=bleurt/test_data/ratings_train.jsonl \
  -dev_set=bleurt/test_data/ratings_dev.jsonl \
  -num_train_steps=500
```

The flags `-train_set` and `-dev_set` point to JSONL files where each line encodes one rated sentence pair. See [Fine-tuning Pipeline](#4.1) for the expected schema.

### From a Raw BERT Checkpoint

```
BERT_DIR=bleurt/test_checkpoint
BERT_CKPT=variables/variables
python -m bleurt.finetune \
  -init_checkpoint=${BERT_DIR}/${BERT_CKPT} \
  -bert_config_file=${BERT_DIR}/bert_config.json \
  -vocab_file=${BERT_DIR}/vocab.txt \
  -model_dir=my_new_bleurt_checkpoint \
  -train_set=bleurt/test_data/ratings_train.jsonl \
  -dev_set=bleurt/test_data/ratings_dev.jsonl \
  -num_train_steps=500
```

For RemBERT-based models, replace `-vocab_file` with `-sentence_piece_model` pointing to the `.model` file.

Sources: [checkpoints.md:56-116]()

---

## Pipeline Overview

The entry point is `run_finetuning_pipeline()` in [bleurt/finetune.py:48-106](). The `main()` function at [bleurt/finetune.py:109-115]() parses flags and delegates to it.

**Fine-tuning pipeline stages**

```mermaid
flowchart LR
    IN1["train_set\n(.jsonl)"] --> ENC1["encoding.encode_and_serialize()\n→ train .tfrecord"]
    IN2["dev_set\n(.jsonl)"] --> ENC2["encoding.encode_and_serialize()\n→ dev .tfrecord"]
    ENC1 --> TRAIN["model.run_finetuning()\nvia experiment_utils.run_experiment()"]
    ENC2 --> TRAIN
    TRAIN --> EXPORT["model_dir/export/bleurt_best/\n(TF Estimator SavedModel)"]
    EXPORT --> FINAL["checkpoint_lib.finalize_bleurt_checkpoint()\n→ self-contained BLEURT checkpoint"]
```

The pipeline performs four steps in sequence:

1. **Serialization** — `encoding.encode_and_serialize()` tokenizes the JSONL ratings files and writes them to TFRecord format. Temporary TFRecord files are deleted after training unless `serialized_train_set` / `serialized_dev_set` flags are set.
2. **Training** — `model.run_finetuning()` runs a train/eval loop using the `experiment_utils.run_experiment` function.
3. **Export** — The best checkpoint (by dev-set metric) is exported to `model_dir/export/bleurt_best/<timestamp>/`.
4. **Finalization** — `checkpoint_lib.finalize_bleurt_checkpoint()` packages the TF Estimator export into a self-contained BLEURT checkpoint directory (adds `bleurt_config.json`, vocabulary files, etc.).

Sources: [bleurt/finetune.py:48-106]()

---

## Input Data Format

Training and dev files must be JSONL (one JSON object per line). Each object must contain three fields:

| Field | Type | Description |
|---|---|---|
| `reference` | string | The reference (ground-truth) text |
| `candidate` | string | The candidate (system output) text |
| `score` | float | Human rating for the candidate |

Example line:
```json
{"reference": "The cat sat on the mat.", "candidate": "A cat was on the mat.", "score": 0.8}
```

Sample files are available at `bleurt/test_data/ratings_train.jsonl` and `bleurt/test_data/ratings_dev.jsonl`.

Sources: [checkpoints.md:70-72]()

---

## Monitoring Training

If TensorBoard is installed, training progress can be visualized by pointing it at the model output directory:

```
tensorboard --logdir my_new_bleurt_checkpoint
```

The directory will contain event files written by the TF Estimator training loop.

Sources: [checkpoints.md:74-78]()

---

## Hardware Notes

- A GPU is strongly recommended for fine-tuning. Fine-tuning without a GPU on BERT-Base or larger is prohibitively slow.
- Most commodity GPUs do not have sufficient memory to fine-tune BERT-Large. Refer to the upstream BERT documentation on out-of-memory issues.
- The `batch_size` flag (see [Training Configuration](#4.2)) is the primary lever for fitting within GPU memory.

Sources: [checkpoints.md:86-88]()

---

## Pre-trained "Warmed-Up" Checkpoints

For English-only use cases, BERT checkpoints pre-trained on synthetic ratings (before fine-tuning on human ratings) are available. These can be used as the `-init_checkpoint` starting point:

| Model |
|---|
| BERT-tiny (mid-trained) |
| BERT-base (mid-trained) |
| BERT-large (mid-trained) |

The mid-training procedure is described in the ACL 2020 paper. These checkpoints save fine-tuning steps by starting from a model already exposed to rating-like signals.

Sources: [checkpoints.md:109-116]()

---

# Page: Fine-tuning Pipeline

# Fine-tuning Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/checkpoint.py](bleurt/checkpoint.py)
- [bleurt/encoding.py](bleurt/encoding.py)
- [bleurt/finetune.py](bleurt/finetune.py)

</details>



This page covers the end-to-end fine-tuning pipeline for BLEURT, specifically the `run_finetuning_pipeline()` function in [bleurt/finetune.py]() and the data preprocessing step in [bleurt/encoding.py](). It explains the input data format, how it is serialized to TFRecord, how training is triggered, and how the trained model is exported as a BLEURT checkpoint.

For details on the configuration flags that control learning rate, optimizer, batch size, and loss functions, see [Training Configuration](#4.2). For the checkpoint file format produced at the end of the pipeline, see [Checkpoint File Format](#3.2).

---

## Pipeline Overview

The fine-tuning pipeline has four sequential stages:

**Pipeline: `run_finetuning_pipeline()` in `bleurt/finetune.py`**

```mermaid
flowchart TD
    A["JSONL rating file\n(train_set)"] --> B["encode_and_serialize()\nbleurt/encoding.py"]
    C["JSONL rating file\n(dev_set)"] --> D["encode_and_serialize()\nbleurt/encoding.py"]
    B --> E["train.tfrecord\n(TFRecord file)"]
    D --> F["dev.tfrecord\n(TFRecord file)"]
    E --> G["model.run_finetuning()\nbleurt/model.py"]
    F --> G
    G --> H["TF Estimator export\nmodel_dir/export/bleurt_best/*"]
    H --> I["finalize_bleurt_checkpoint()\nbleurt/checkpoint.py"]
    I --> J["BLEURT checkpoint\n(bleurt_config.json + SavedModel)"]
    E -->|"deleted if temp"| K["cleanup"]
    F -->|"deleted if temp"| K
```

Sources: [bleurt/finetune.py:48-106]()

---

## Input Data Format

Both the training set and dev set must be **JSONL files** — one JSON object per line. Each line must contain exactly three fields:

| Field | Type | Description |
|---|---|---|
| `reference` | string | The reference (human) translation or text |
| `candidate` | string | The candidate (system) translation to score |
| `score` | float | The human rating to learn from |

Example line:
```json
{"reference": "The cat sat on the mat.", "candidate": "A cat was sitting on a mat.", "score": 0.85}
```

The `encode_and_serialize()` function in [bleurt/encoding.py:205-234]() validates that all three columns are present before processing:

```
assert col in examples_df.columns, "field {} not found in input file!"
```

Missing any of `reference`, `candidate`, or `score` will raise an `AssertionError` at the start of preprocessing.

Sources: [bleurt/encoding.py:205-234]()

---

## Stage 1: Parameter Resolution

At the start of `run_finetuning_pipeline()`, BLEURT loads tokenization and model parameters by calling `get_bleurt_params_from_flags_or_ckpt()` from [bleurt/checkpoint.py:30-79]().

This function has two code paths:

**Parameter resolution: `get_bleurt_params_from_flags_or_ckpt()` in `bleurt/checkpoint.py`**

```mermaid
flowchart TD
    A["get_bleurt_params_from_flags_or_ckpt()"] --> B{"FLAGS.init_bleurt_checkpoint\nset?"}
    B -->|"Yes"| C["read_bleurt_config()\nLoad from bleurt_config.json"]
    B -->|"No"| D["Read from flags:\nvocab_file, do_lower_case,\nsentence_piece_model,\nmax_seq_length, bert_config_file,\ninit_checkpoint"]
    C --> E["Override max_seq_length\nif FLAGS.max_seq_length set"]
    E --> F["Return bleurt_params dict"]
    D --> F
```

The returned `bleurt_params` dictionary contains the keys `vocab_file`, `do_lower_case`, `sp_model`, `max_seq_length`, `bert_config_file`, `init_checkpoint`, and `dynamic_seq_length`. These are passed directly into the preprocessing step.

Sources: [bleurt/checkpoint.py:30-79](), [bleurt/finetune.py:54-68]()

---

## Stage 2: Serialization to TFRecord

Each JSONL file is converted to a TFRecord file via `encode_and_serialize()` in [bleurt/encoding.py:205-234](). This step tokenizes every `(reference, candidate)` pair and stores the result as a `tf.train.Example`.

**Serialization: `encode_and_serialize()` → `serialize_example()` in `bleurt/encoding.py`**

```mermaid
flowchart LR
    A["encode_and_serialize()\ninput_file, output_file,\nvocab_file, do_lower_case,\nsp_model, max_seq_length"] --> B["pd.read_json()\nlines=True"]
    B --> C["tokenizers.create_tokenizer()\nvocab_file or sp_model"]
    C --> D["serialize_example()\nper record"]
    D --> E["encode_example()\ntokenize + truncate + pad"]
    E --> F["tf.train.Example\ninput_ids, input_mask, segment_ids, score"]
    F --> G["TFRecordWriter\n.tfrecord file"]
```

The `serialize_example()` function at [bleurt/encoding.py:109-149]() stores four fields in each `tf.train.Example`:

| TFRecord Feature | Type | Description |
|---|---|---|
| `input_ids` | `int64_list` | Token IDs for `[CLS] ref [SEP] cand [SEP]`, padded to `max_seq_length` |
| `input_mask` | `int64_list` | `1` for real tokens, `0` for padding |
| `segment_ids` | `int64_list` | `0` for reference segment, `1` for candidate segment |
| `score` | `float_list` | The human rating (single float) |

The tokenization itself happens in `encode_example()` at [bleurt/encoding.py:57-106](). Sequences are truncated using `_truncate_seq_pair()` which iterates, popping from the longer sequence, until the combined length fits within `max_seq_length - 3` (reserving 3 tokens for `[CLS]`, `[SEP]`, `[SEP]`).

### TFRecord File Location

By default, the serialized files are written to `{train_set}.tfrecord` and `{dev_set}.tfrecord` alongside the input JSONL files. Custom paths can be specified via flags:

| Flag | Default | Description |
|---|---|---|
| `--serialized_train_set` | `{train_set}.tfrecord` | Path for the serialized training TFRecord |
| `--serialized_dev_set` | `{dev_set}.tfrecord` | Path for the serialized dev TFRecord |

Sources: [bleurt/encoding.py:57-149](), [bleurt/finetune.py:56-81]()

---

## Stage 3: Fine-tuning

After serialization, training is triggered by:

```
train_eval_fun = experiment_utils.run_experiment
model.run_finetuning(train_tfrecord, dev_tfrecord, train_eval_fun)
```

[bleurt/finetune.py:85-86]()

The function `model.run_finetuning()` uses TensorFlow's Estimator API, reading the TFRecord files produced in Stage 2. All training hyperparameters (learning rate, batch size, optimizer, number of steps, loss type, etc.) are controlled by flags. See [Training Configuration](#4.2) for the full list.

Training operates in **TF1 graph mode** (lazy mode). By default, `run_finetuning_pipeline()` calls `tf.disable_eager_execution()` before training begins [bleurt/finetune.py:51-52](). This can be overridden by passing `run_in_lazy_mode=False`, though the `dynamic_seq_length` feature also forces lazy mode when enabled [bleurt/finetune.py:110-112]().

The best checkpoint during training is exported to:
```
{FLAGS.model_dir}/export/bleurt_best/{timestamp}/
```

Sources: [bleurt/finetune.py:48-104]()

---

## Stage 4: Checkpoint Finalization

After training, `finalize_bleurt_checkpoint()` at [bleurt/checkpoint.py:133-177]() transforms the raw TF Estimator export into a self-contained BLEURT checkpoint.

**Checkpoint finalization: `finalize_bleurt_checkpoint()` in `bleurt/checkpoint.py`**

```mermaid
flowchart TD
    A["finalize_bleurt_checkpoint(tf_export_path)"] --> B["get_bleurt_params_from_flags_or_ckpt()"]
    B --> C["Copy bert_config.json\ninto export directory"]
    C --> D{"vocab_file\nor sp_model?"}
    D -->|"vocab_file"| E["Copy vocab.txt\nset vocab_val, do_lower_case_val"]
    D -->|"sp_model"| F["Copy sent_piece.model\nand sent_piece.vocab\nset sp_model_val"]
    E --> G["Write bleurt_config.json\nto export directory"]
    F --> G
    G --> H["BLEURT checkpoint ready"]
```

The generated `bleurt_config.json` contains:

| Key | Value |
|---|---|
| `name` | Value of `FLAGS.bleurt_checkpoint_name` |
| `bert_config_file` | `"bert_config.json"` (relative path) |
| `max_seq_length` | Integer, from resolved params |
| `vocab_file` | `"vocab.txt"` or `null` |
| `do_lower_case` | Boolean or `null` |
| `sp_model` | `"sent_piece"` or `null` |
| `dynamic_seq_length` | Boolean |

Sources: [bleurt/checkpoint.py:133-177]()

---

## Temporary File Cleanup

If `--serialized_train_set` or `--serialized_dev_set` were not explicitly set, the TFRecord files created during serialization are deleted after training completes:

[bleurt/finetune.py:88-94]()

If you specified custom paths for the serialized files, those files are retained after the pipeline finishes.

---

## Entry Points

### Python API

```python
from bleurt.finetune import run_finetuning_pipeline

export_dir = run_finetuning_pipeline(
    train_set="path/to/train.jsonl",
    dev_set="path/to/dev.jsonl"
)
```

`run_finetuning_pipeline()` returns the path to the finalized BLEURT checkpoint directory.

### Command Line

```
python -m bleurt.finetune \
  --train_set=path/to/train.jsonl \
  --dev_set=path/to/dev.jsonl \
  --init_bleurt_checkpoint=path/to/existing/checkpoint \
  --model_dir=path/to/output_dir
```

The `--train_set` and `--dev_set` flags are required [bleurt/finetune.py:30-33](). All other flags have defaults or are read from the starting checkpoint.

Sources: [bleurt/finetune.py:109-119]()

---

## Starting Point: BLEURT vs. Raw BERT Checkpoint

The pipeline supports two starting points, controlled by mutually exclusive flag groups:

| Starting Point | Required Flags |
|---|---|
| Existing BLEURT checkpoint | `--init_bleurt_checkpoint` |
| Raw BERT/RemBERT checkpoint | `--vocab_file` (or `--sentence_piece_model`), `--do_lower_case`, `--bert_config_file`, `--init_checkpoint`, `--max_seq_length` |

When `--init_bleurt_checkpoint` is provided, all tokenization and model configuration is read automatically from that checkpoint's `bleurt_config.json`. The `--max_seq_length` flag can still override the value from the checkpoint, but this is flagged as a warning because it can have unintended effects [bleurt/checkpoint.py:47-52]().

Sources: [bleurt/checkpoint.py:30-79]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/lib/__init__.py](bleurt/lib/__init__.py)
- [bleurt/lib/experiment_utils.py](bleurt/lib/experiment_utils.py)
- [bleurt/lib/optimization.py](bleurt/lib/optimization.py)
- [bleurt/model.py](bleurt/model.py)

</details>



This page documents every `tf.flags` flag that controls BLEURT's fine-tuning behavior. It covers optimizer settings, learning rate scheduling, batch size, training duration, model architecture options (hidden layers, dropout), loss function selection, and checkpoint export criteria.

For details on *how* fine-tuning is invoked end-to-end (input file format, the serialization step, etc.), see the [Fine-tuning Pipeline](#4.1). For the model architecture that consumes these flags, see [Model Architecture](#5.3).

---

## Where Flags Are Defined

Training flags are split across two files:

| File | Responsibility |
|---|---|
| `bleurt/model.py` | BLEURT-specific flags: optimizer, learning rate, loss, architecture, export metric |
| `bleurt/lib/experiment_utils.py` | Generic experiment flags: batch sizes, step counts, save frequency, model directory |

Both sets of flags are available at the same time during any training run. The `run_finetuning` function in `bleurt/model.py` reads from both.

Sources: [bleurt/model.py:32-89](), [bleurt/lib/experiment_utils.py:28-53]()

---

## Flag Reference

### Initialization and Checkpoint Flags

These flags control where the model weights come from at the start of training.

| Flag | Type | Default | Description |
|---|---|---|---|
| `init_bleurt_checkpoint` | string | `None` | Path to an existing BLEURT checkpoint directory to fine-tune from |
| `init_checkpoint` | string | `None` | Path to a raw BERT/RemBERT checkpoint (used when not starting from a BLEURT checkpoint) |
| `bert_config_file` | string | `None` | Path to `bert_config.json` describing model architecture |
| `bleurt_checkpoint_name` | string | `"bert_custom"` | Name assigned to the exported BLEURT checkpoint |

When `init_bleurt_checkpoint` is set, the values for `bert_config_file`, `init_checkpoint`, and `max_seq_length` are read from the existing checkpoint's `bleurt_config.json` instead of from flags. This is handled by `get_bleurt_params_from_flags_or_ckpt` in `bleurt/checkpoint.py`. See [Checkpoint Management](#5.4) for details.

Sources: [bleurt/model.py:32-53](), [bleurt/model.py:442-445]()

---

### Sequence Length Flags

| Flag | Type | Default | Description |
|---|---|---|---|
| `max_seq_length` | integer | `None` | Maximum token sequence length after tokenization. Sequences are truncated or padded to this length. |
| `dynamic_seq_length` | bool | `True` | When `True`, the exported `SavedModel` accepts sequences of any length. When `False`, sequence length is fixed to `max_seq_length` in the serving signature. |

Setting `dynamic_seq_length=True` is incompatible with TF2 eager mode during export. See `_serving_input_fn_builder` in `bleurt/model.py`.

Sources: [bleurt/model.py:48-56](), [bleurt/model.py:401-429]()

---

### Optimization Flags

| Flag | Type | Default | Description |
|---|---|---|---|
| `optimizer` | enum | `"adam"` | Optimizer to use. Choices: `adam`, `sgd`, `adagrad`. |
| `learning_rate` | float | `1e-5` | Initial learning rate. |
| `warmup_proportion` | float | `0.1` | Fraction of `num_train_steps` used for linear learning rate warmup. |

**Learning rate schedule:** The actual learning rate follows a linear warmup from 0 to `learning_rate` over the first `warmup_proportion * num_train_steps` steps, then linearly decays back to 0 by the end of training.

The number of warmup steps is computed as:

```
num_warmup_steps = int(num_train_steps * warmup_proportion)
```

This is computed in `run_finetuning` [bleurt/model.py:498-499]() and passed to `model_fn_builder` and then to `create_optimizer` in `bleurt/lib/optimization.py`.

> **Note:** Regardless of which `optimizer` enum value is set, the actual optimizer used in `create_optimizer` is always `AdamWeightDecayOptimizer` (a custom Adam variant with decoupled weight decay). The `optimizer` flag is defined but the enum value is not used to switch optimizer implementations in the current code. The weight decay rate is fixed at `0.01`, and weight decay is excluded from `LayerNorm`, `layer_norm`, and `bias` parameters.

Sources: [bleurt/model.py:65-73](), [bleurt/model.py:498-499](), [bleurt/lib/optimization.py:28-87]()

---

### Training Schedule Flags

| Flag | Type | Default | Description |
|---|---|---|---|
| `num_train_steps` | integer | `25000` | Total number of training gradient steps. |
| `batch_size` | integer | `16` | Number of examples per training batch. |
| `eval_batch_size` | integer | `16` | Number of examples per evaluation batch. |
| `save_checkpoints_steps` | integer | `1000` | Save a checkpoint every N training steps. |
| `keep_checkpoint_max` | integer | `5` | Maximum number of checkpoints to retain on disk. |
| `num_eval_steps` | integer | `None` | Number of steps per evaluation run. `None` means evaluate the full dev set. |
| `eval_throttle_secs` | integer | `0` | Minimum seconds between evaluation runs. |
| `eval_start_delay_secs` | integer | `0` | Seconds to wait before running the first evaluation. |
| `model_dir` | string | `None` | Directory for storing training checkpoints and event files. |
| `tf_random_seed` | integer | `None` | Random seed for the TF `RunConfig`. |
| `shuffle_buffer_size` | integer | `500` | Number of examples pre-loaded for shuffling in the training data pipeline. |

Sources: [bleurt/lib/experiment_utils.py:28-53](), [bleurt/model.py:61-62]()

---

### Loss Function Flags

BLEURT supports two loss functions, selected by a single boolean flag:

| Flag | Type | Default | Description |
|---|---|---|---|
| `use_ranking_loss` | bool | `False` | Use pairwise ranking loss instead of L2 regression loss. |

**L2 regression loss (default):** Per-example loss is `(prediction - label)²`. Batch loss is the mean over examples.

**Ranking loss:** Defined in `ranking_loss()` [bleurt/model.py:250-275](). For every pair of examples `(i, j)` in the batch where `i < j`, the loss is `−log(sigmoid((s_i − s_j) * sign(label_i − label_j)))`. Predictions are clipped to `[0, 1]` before computing the loss. This formulation encourages the model to rank translations correctly relative to each other, rather than predict absolute scores. It is described in the [BLEURT ACL paper](https://arxiv.org/pdf/2009.01325.pdf).

**Loss selection in `create_model`:**

```
bleurt/model.py:146-151
```

[bleurt/model.py:146-153]()

Sources: [bleurt/model.py:75-77](), [bleurt/model.py:146-153](), [bleurt/model.py:250-275]()

---

### Model Architecture Flags

These flags add optional layers on top of BERT's pooled `[CLS]` representation before the final regression output.

| Flag | Type | Default | Description |
|---|---|---|---|
| `n_hidden_layers` | integer | `0` | Number of fully connected ReLU layers inserted between the BERT pooled output and the regression head. `0` means the BERT pooled output feeds directly into the linear output layer. |
| `hidden_layers_width` | integer | `128` | Number of units in each hidden layer. Only used when `n_hidden_layers > 0`. |
| `dropout_rate` | float | `0` | Dropout probability applied to BERT's pooled output during training. `0` disables dropout. |

The architecture, from pooled BERT output to prediction, is:

**Architecture: `create_model` in `bleurt/model.py`**

```mermaid
graph TD
    A["BertModel\n(pooled output)"] --> B["Dropout\n(if dropout_rate > 0, training only)"]
    B --> C["FC ReLU Layer 1\n(hidden_layers_width units)\n(if n_hidden_layers >= 1)"]
    C --> D["... (n_hidden_layers total)"]
    D --> E["Linear Output Layer\n(1 unit, bias init=0.15)"]
    E --> F["squeeze → predictions\n(batch_size,)"]
    F --> G{"use_ranking_loss?"}
    G -- "False" --> H["L2 loss\n(prediction - label)²"]
    G -- "True" --> I["ranking_loss()\npairwise sigmoid CE"]
```

Sources: [bleurt/model.py:80-87](), [bleurt/model.py:92-153]()

---

### Evaluation and Export Flags

| Flag | Type | Default | Description |
|---|---|---|---|
| `export_metric` | enum | `"kendalltau"` | Metric used by `BestExporter` to select which checkpoint to export. Choices: `"correlation"` (Pearson), `"kendalltau"`. |
| `random_seed` | float | `55555` | Random seed passed to `tf.set_random_seed` inside `model_fn`. |

The `export_metric` flag controls `_model_comparator` [bleurt/model.py:396-398](), which is passed to `tf_estimator.BestExporter`. The exporter compares evaluation runs and saves the checkpoint with the highest value of the chosen metric.

Available metrics computed during evaluation (by `metric_fn` [bleurt/model.py:319-346]()):

| Metric Key | Description |
|---|---|
| `eval_loss` | Mean per-example loss |
| `eval_mean_err` | Mean absolute error |
| `eval_mean_pred` | Mean of predictions |
| `eval_pred_sd` | Standard deviation of predictions |
| `correlation` | Pearson correlation with reference scores |
| `kendalltau` | Kendall Tau correlation with reference scores |

Sources: [bleurt/model.py:58-59](), [bleurt/model.py:89](), [bleurt/model.py:319-346](), [bleurt/model.py:396-398](), [bleurt/model.py:512-520]()

---

## Flag-to-Code Flow

The following diagram shows how each flag group flows from definition through to the TF Estimator.

**Flag flow: definition → consumption**

```mermaid
graph TD
    subgraph "bleurt/lib/experiment_utils.py"
        F_batch["batch_size\neval_batch_size"]
        F_steps["num_train_steps\nsave_checkpoints_steps\nkeep_checkpoint_max\nnum_eval_steps"]
        F_dir["model_dir\ntf_random_seed"]
    end

    subgraph "bleurt/model.py"
        F_opt["optimizer\nlearning_rate\nwarmup_proportion"]
        F_arch["n_hidden_layers\nhidden_layers_width\ndropout_rate"]
        F_loss["use_ranking_loss"]
        F_export["export_metric"]
        F_ckpt["init_bleurt_checkpoint\ninit_checkpoint\nbert_config_file"]
    end

    subgraph "bleurt/lib/optimization.py"
        OPT["create_optimizer()\nAdamWeightDecayOptimizer"]
    end

    F_opt --> OPT
    F_steps --> OPT

    F_arch --> MFB["model_fn_builder()"]
    F_loss --> MFB
    OPT --> MFB

    F_batch --> IFB["input_fn_builder()"]
    F_steps --> IFB

    F_ckpt --> RF["run_finetuning()"]
    F_dir --> RC["RunConfig"]
    F_steps --> RC
    F_export --> EXP["BestExporter\n_model_comparator()"]

    MFB --> EST["tf_estimator.Estimator"]
    IFB --> EST
    RC --> EST
    EXP --> EST
```

Sources: [bleurt/model.py:432-532](), [bleurt/lib/experiment_utils.py:57-84](), [bleurt/lib/optimization.py:28-87]()

---

## Complete Flag Summary

| Flag | File | Default | Type |
|---|---|---|---|
| `init_bleurt_checkpoint` | `model.py` | `None` | string |
| `init_checkpoint` | `model.py` | `None` | string |
| `bert_config_file` | `model.py` | `None` | string |
| `bleurt_checkpoint_name` | `model.py` | `"bert_custom"` | string |
| `max_seq_length` | `model.py` | `None` | integer |
| `dynamic_seq_length` | `model.py` | `True` | bool |
| `optimizer` | `model.py` | `"adam"` | enum |
| `learning_rate` | `model.py` | `1e-5` | float |
| `warmup_proportion` | `model.py` | `0.1` | float |
| `use_ranking_loss` | `model.py` | `False` | bool |
| `n_hidden_layers` | `model.py` | `0` | integer |
| `hidden_layers_width` | `model.py` | `128` | integer |
| `dropout_rate` | `model.py` | `0` | float |
| `export_metric` | `model.py` | `"kendalltau"` | enum |
| `shuffle_buffer_size` | `model.py` | `500` | integer |
| `random_seed` | `model.py` | `55555` | float |
| `batch_size` | `experiment_utils.py` | `16` | integer |
| `eval_batch_size` | `experiment_utils.py` | `16` | integer |
| `num_train_steps` | `experiment_utils.py` | `25000` | integer |
| `save_checkpoints_steps` | `experiment_utils.py` | `1000` | integer |
| `keep_checkpoint_max` | `experiment_utils.py` | `5` | integer |
| `num_eval_steps` | `experiment_utils.py` | `None` | integer |
| `eval_throttle_secs` | `experiment_utils.py` | `0` | integer |
| `eval_start_delay_secs` | `experiment_utils.py` | `0` | integer |
| `model_dir` | `experiment_utils.py` | `None` | string |
| `tf_random_seed` | `experiment_utils.py` | `None` | integer |

Sources: [bleurt/model.py:32-89](), [bleurt/lib/experiment_utils.py:28-53]()

---

# Page: Internal Architecture

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/checkpoint.py](bleurt/checkpoint.py)
- [bleurt/encoding.py](bleurt/encoding.py)
- [bleurt/model.py](bleurt/model.py)
- [bleurt/score.py](bleurt/score.py)

</details>



This page provides a narrative overview of how BLEURT's internal modules connect across the two major code paths: **scoring** (inference) and **fine-tuning** (training). It is intended as a map for engineers reading or modifying the source code.

- For user-facing scoring interfaces (CLI, Python API, TF graph API), see [Scoring](#2).
- For fine-tuning configuration flags and the training pipeline, see [Fine-tuning](#4).
- For on-disk checkpoint structure, see [Checkpoint File Format](#3.2).

---

## Module Map

The codebase is organized into four core modules. Every scoring or training operation is composed of calls across these modules.

| Module | File | Primary Responsibility |
|---|---|---|
| `score` | `bleurt/score.py` | Public scoring API; predictor dispatch; TF graph ops |
| `encoding` | `bleurt/encoding.py` | Text tokenization, truncation, padding, serialization |
| `checkpoint` | `bleurt/checkpoint.py` | Config I/O; checkpoint packaging |
| `model` | `bleurt/model.py` | BERT+regression model graph; training estimator; loss functions |

Supporting libraries live under `bleurt/lib/`:

| Module | File | Primary Responsibility |
|---|---|---|
| `tokenizers` | `bleurt/lib/tokenizers.py` | WordPiece and SentencePiece tokenizer wrappers |
| `modeling` | `bleurt/lib/modeling.py` | `BertConfig`, `BertModel` transformer implementation |
| `optimization` | `bleurt/lib/optimization.py` | Optimizer construction with warmup |

**Sources:** [bleurt/score.py:1-25](), [bleurt/encoding.py:1-25](), [bleurt/checkpoint.py:1-25](), [bleurt/model.py:1-30]()

---

## Scoring Code Path

The diagram below traces a call to `BleurtScorer.score()` from construction through inference.

**Diagram: Scoring Data Flow (code entities)**

```mermaid
flowchart TD
    A["BleurtScorer.__init__()"] --> B["checkpoint_lib.read_bleurt_config()"]
    B --> C["bleurt_config.json\n(max_seq_length, vocab_file, sp_model, ...)"]
    A --> D["tokenizers.create_tokenizer()"]
    D --> E{"WordPiece or\nSentencePiece?"}
    E -->|"vocab_file set"| F["WordPieceTokenizer"]
    E -->|"sp_model set"| G["SentencePieceTokenizer"]
    A --> H["_create_predictor()"]
    H --> I{"tf.executing_eagerly()?"}
    I -->|"True"| J["EagerPredictor"]
    I -->|"False"| K["LazyPredictor"]
    H -->|"predict_fn supplied"| L["PythonPredictor"]

    M["BleurtScorer.score()"] --> N["encoding.encode_batch()"]
    N --> O["encode_example() x N"]
    O --> P["_truncate_seq_pair()"]
    O --> Q["tokenizer.convert_tokens_to_ids()"]
    O --> R["input_ids / input_mask / segment_ids\nnp.int64 arrays"]
    R --> S["Predictor.predict(input_dict)"]
    J --> S
    K --> S
    L --> S
    S --> T["predictions: List[float]"]
```

**Sources:** [bleurt/score.py:131-225](), [bleurt/encoding.py:57-106](), [bleurt/checkpoint.py:82-130]()

### Predictor Selection

`_create_predictor()` [bleurt/score.py:131-138]() applies this logic at construction time:

| Condition | Predictor chosen |
|---|---|
| `predict_fn` argument supplied | `PythonPredictor` |
| `tf.executing_eagerly()` is `True` (TF2 default) | `EagerPredictor` |
| `tf.executing_eagerly()` is `False` (TF1 compat) | `LazyPredictor` |

`EagerPredictor` [bleurt/score.py:52-71]() calls `tf.saved_model.load()` and invokes the `serving_default` signature directly. `LazyPredictor` [bleurt/score.py:74-117]() builds a `tf.Graph` with `tf.compat.v1.placeholder` nodes and runs a persistent `tf.compat.v1.Session`. `PythonPredictor` [bleurt/score.py:120-128]() delegates directly to an arbitrary callable.

### `SavedModelBleurtScorer` Variant

`SavedModelBleurtScorer` [bleurt/score.py:322-389]() skips Python-side tokenization entirely. It feeds raw string pairs directly to the `serving_default` signature, either as serialized `tf.Example` proto bytes via `encoding.serialize_raw_example()`, or as raw string tensors. This requires a SavedModel that includes in-graph preprocessing ops.

---

## Encoding Pipeline

`encode_example()` [bleurt/encoding.py:57-106]() converts one `(reference, candidate)` string pair into the three integer arrays that BERT expects:

1. **Tokenize** both strings using the tokenizer.
2. **Truncate** the pair with `_truncate_seq_pair()` [bleurt/encoding.py:45-54]() so that `len(ref_tokens) + len(cand_tokens) <= max_seq_length - 3` (leaving room for `[CLS]` and two `[SEP]` tokens).
3. **Assemble** the sequence: `[CLS] ref_tokens [SEP] cand_tokens [SEP]`.
4. **Assign segment IDs**: `0` for the reference segment, `1` for the candidate segment.
5. **Pad** with zeros to `max_seq_length`; `input_mask` is `1` for real tokens and `0` for padding.

`encode_batch()` [bleurt/encoding.py:181-202]() calls `encode_example()` for each pair and stacks the results into `np.int64` arrays of shape `(batch_size, max_seq_length)`.

**Diagram: Token Layout Produced by `encode_example`**

```mermaid
block-beta
  columns 9
  A["[CLS]"]:1
  B["ref\ntokens..."]:3
  C["[SEP]"]:1
  D["cand\ntokens..."]:3
  E["[SEP]"]:1

  F["segment_id=0"]:5
  G["segment_id=1"]:4
```

**Sources:** [bleurt/encoding.py:45-106](), [bleurt/encoding.py:181-202]()

---

## Training Code Path

Fine-tuning goes through `bleurt/model.py` and uses `bleurt/encoding.py` for data preparation.

**Diagram: Fine-tuning Code Path**

```mermaid
flowchart TD
    A["JSONL ratings file\n(reference, candidate, score)"] --> B["encoding.encode_and_serialize()"]
    B --> C["serialize_example() per record"]
    C --> D["TFRecord file\n(input_ids, input_mask, segment_ids, score)"]
    D --> E["input_fn_builder()"]
    E --> F["tf.data.TFRecordDataset\nwith shuffle/batch"]

    G["checkpoint_lib.get_bleurt_params_from_flags_or_ckpt()"] --> H["bert_config_file\ninit_checkpoint\nmax_seq_length\nvocab_file / sp_model"]
    H --> I["modeling.BertConfig.from_json_file()"]
    I --> J["model_fn_builder()"]
    J --> K["create_model()"]
    K --> L["modeling.BertModel\n(embeddings + transformer + pooler)"]
    L --> M["get_pooled_output()\nshape: batch_size x hidden_size"]
    M --> N["optional: tf.layers.dense hidden layers"]
    N --> O["tf.layers.dense output\nshape: batch_size x 1"]
    O --> P{"use_ranking_loss?"}
    P -->|"False"| Q["L2 loss: (pred - label)^2"]
    P -->|"True"| R["ranking_loss()\npairwise sigmoid cross-entropy"]

    F --> S["run_finetuning()\ntf_estimator.train_and_evaluate"]
    J --> S
    S --> T["BestExporter\n(export_metric: kendalltau or correlation)"]
    T --> U["_serving_input_fn_builder()\nSavedModel export"]
    U --> V["finalize_bleurt_checkpoint()\nwrites bleurt_config.json\ncopies vocab/bert_config"]
```

**Sources:** [bleurt/model.py:92-154](), [bleurt/model.py:432-533](), [bleurt/encoding.py:205-234](), [bleurt/checkpoint.py:133-177]()

### `create_model()` in Detail

`create_model()` [bleurt/model.py:92-153]() constructs the regression head on top of BERT:

1. Instantiates `modeling.BertModel` with the provided `input_ids`, `input_mask`, and `segment_ids`.
2. Retrieves the pooled `[CLS]` representation via `model.get_pooled_output()` — shape `[batch_size, hidden_size]`.
3. Applies optional dropout during training (`dropout_rate` flag).
4. Passes through `n_hidden_layers` dense ReLU layers of width `hidden_layers_width`.
5. Projects to a scalar with a final `tf.layers.dense(..., 1)`.
6. Computes loss using either element-wise L2 (`(pred - label)^2`) or `ranking_loss()`.

`ranking_loss()` [bleurt/model.py:250-275]() generates all pairwise combinations within the batch and applies sigmoid cross-entropy on the score differences, as described in the BLEURT paper.

---

## Checkpoint Management

`checkpoint.py` bridges the training and scoring code paths by handling config I/O.

| Function | Called From | Purpose |
|---|---|---|
| `read_bleurt_config()` | `BleurtScorer.__init__`, `create_bleurt_ops()` | Reads and validates `bleurt_config.json`; resolves all relative paths to absolute paths |
| `get_bleurt_params_from_flags_or_ckpt()` | `run_finetuning()`, `finalize_bleurt_checkpoint()` | Returns a parameter dict from either `FLAGS` or an existing BLEURT checkpoint (if `init_bleurt_checkpoint` flag is set) |
| `finalize_bleurt_checkpoint()` | Fine-tuning pipeline | Copies `bert_config.json`, vocab files, and writes a fresh `bleurt_config.json` into the TF Estimator export directory |

`read_bleurt_config()` [bleurt/checkpoint.py:82-130]() also applies backward-compatibility defaults: `sp_model` defaults to `None` for older checkpoints, and `dynamic_seq_length` defaults to `False`.

**Sources:** [bleurt/checkpoint.py:30-177]()

---

## Cross-Path Module Interaction Summary

**Diagram: Module Dependencies Across Both Code Paths**

```mermaid
graph LR
    subgraph "Scoring Path"
        BleurtScorer["BleurtScorer\nscore.py"]
        LengthBatching["LengthBatchingBleurtScorer\nscore.py"]
        SavedModel["SavedModelBleurtScorer\nscore.py"]
        Predictors["EagerPredictor /\nLazyPredictor /\nPythonPredictor\nscore.py"]
    end

    subgraph "Training Path"
        RunFinetuning["run_finetuning()\nmodel.py"]
        CreateModel["create_model()\nmodel.py"]
        InputFn["input_fn_builder()\nmodel.py"]
        ModelFn["model_fn_builder()\nmodel.py"]
    end

    subgraph "Shared Modules"
        Encoding["encode_batch()\nencode_example()\nencoding.py"]
        Serialize["encode_and_serialize()\nserialize_example()\nencoding.py"]
        ReadConfig["read_bleurt_config()\ncheckpoint.py"]
        GetParams["get_bleurt_params_from_flags_or_ckpt()\ncheckpoint.py"]
        Finalize["finalize_bleurt_checkpoint()\ncheckpoint.py"]
        Tokenizers["create_tokenizer()\ntokenizers.py"]
        BertModel["BertModel\nmodeling.py"]
    end

    BleurtScorer --> ReadConfig
    BleurtScorer --> Encoding
    BleurtScorer --> Tokenizers
    BleurtScorer --> Predictors

    LengthBatching --> Encoding
    SavedModel --> Serialize

    RunFinetuning --> GetParams
    RunFinetuning --> InputFn
    RunFinetuning --> ModelFn
    RunFinetuning --> Finalize

    Serialize --> Encoding
    ModelFn --> CreateModel
    CreateModel --> BertModel

    GetParams --> ReadConfig
    Finalize --> GetParams
```

**Sources:** [bleurt/score.py:142-224](), [bleurt/model.py:432-533](), [bleurt/checkpoint.py:30-177](), [bleurt/encoding.py:57-234]()

---

# Page: Scoring Internals

# Scoring Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/finetune_test.py](bleurt/finetune_test.py)
- [bleurt/lib/modeling.py](bleurt/lib/modeling.py)
- [bleurt/score.py](bleurt/score.py)
- [bleurt/score_not_eager_test.py](bleurt/score_not_eager_test.py)
- [bleurt/score_test.py](bleurt/score_test.py)

</details>



This page describes the internal implementation of the scoring subsystem in `bleurt/score.py`: the `Predictor` class hierarchy, how a predictor is selected at initialization time, the batch processing loop inside `BleurtScorer.score()`, and how `SavedModelBleurtScorer` differs from the standard path. For user-facing documentation of the public API, see [Python API](#2.2) and [TensorFlow Graph API](#2.3). For the text encoding pipeline that feeds into the predictor, see [Text Encoding](#5.2). For checkpoint loading and configuration, see [Checkpoint Management](#5.4).

---

## The Predictor Class Hierarchy

All inference is routed through a `Predictor` subclass. The base class defines three lifecycle methods:

| Method | Description |
|---|---|
| `initialize()` | Load the model (no-op in base) |
| `predict(input_dict)` | Run one batch; raises `NotImplementedError` in base |
| `close()` | Release resources (no-op in base) |

**Predictor class hierarchy:**

```mermaid
classDiagram
    class Predictor {
        +initialize()
        +predict(input_dict)
        +close()
    }
    class EagerPredictor {
        -checkpoint
        -_bleurt_model_ops
        +initialize()
        +predict(input_dict)
    }
    class LazyPredictor {
        -checkpoint
        -_bleurt_graph
        -_bleurt_ops
        -session
        +initialize()
        +predict(input_dict)
        +close()
    }
    class PythonPredictor {
        -predict_fn
        +predict(input_dict)
    }
    Predictor <|-- EagerPredictor
    Predictor <|-- LazyPredictor
    Predictor <|-- PythonPredictor
```

Sources: [bleurt/score.py:39-138]()

### EagerPredictor

Used when TF2 eager execution is active (`tf.executing_eagerly()` returns `True`).

- `initialize()` calls `tf.saved_model.load(self.checkpoint)` and stores the `"serving_default"` signature as `_bleurt_model_ops`.
- `predict(input_dict)` calls `_bleurt_model_ops` with `tf.constant` wrappers around the three integer arrays (`input_ids`, `input_mask`, `segment_ids`) and returns `.numpy()` on the `"predictions"` key.

Sources: [bleurt/score.py:52-71]()

### LazyPredictor

Used when eager execution is disabled (TF1-style sessions).

- `initialize()` creates a dedicated `tf.Graph`, loads the SavedModel inside it, builds `tf.compat.v1.placeholder` ops for each of the three inputs, and opens a `tf.compat.v1.Session`.
- `predict(input_dict)` calls `session.run()` with a feed dict keyed by placeholder names (`"input_ids:0"`, etc.).
- `close()` closes the session. Callers must invoke `BleurtScorer.close()` to avoid resource leaks.

Sources: [bleurt/score.py:74-117]()

### PythonPredictor

A thin wrapper around a plain Python callable. Used in unit tests to substitute the neural model with a mock function. Does not call `initialize()`.

Sources: [bleurt/score.py:120-128]()

---

## Predictor Selection at Init Time

The factory function `_create_predictor` encapsulates the selection logic:

**Predictor selection flow:**

```mermaid
flowchart TD
    A["_create_predictor(checkpoint, predict_fn)"]
    B{"predict_fn\nprovided?"}
    C["PythonPredictor(predict_fn)"]
    D{"tf.executing_eagerly()"}
    E["EagerPredictor(checkpoint)"]
    F["LazyPredictor(checkpoint)"]

    A --> B
    B -- "yes" --> C
    B -- "no" --> D
    D -- "yes" --> E
    D -- "no" --> F
```

Sources: [bleurt/score.py:131-138]()

`BleurtScorer.__init__` calls `_create_predictor` and immediately calls `.initialize()` on the returned object before returning to the caller [bleurt/score.py:145-173]().

---

## BleurtScorer Initialization Sequence

The full initialization sequence for `BleurtScorer`:

```mermaid
sequenceDiagram
    participant Caller
    participant BleurtScorer
    participant checkpoint_lib
    participant tokenizers
    participant _create_predictor
    participant Predictor

    Caller->>BleurtScorer: "__init__(checkpoint)"
    BleurtScorer->>checkpoint_lib: "read_bleurt_config(checkpoint)"
    checkpoint_lib-->>BleurtScorer: "config dict"
    BleurtScorer->>tokenizers: "create_tokenizer(vocab_file, do_lower_case, sp_model)"
    tokenizers-->>BleurtScorer: "tokenizer"
    BleurtScorer->>_create_predictor: "_create_predictor(checkpoint, predict_fn)"
    _create_predictor-->>BleurtScorer: "predictor instance"
    BleurtScorer->>Predictor: "predictor.initialize()"
    Predictor-->>BleurtScorer: "model loaded"
    BleurtScorer-->>Caller: "ready"
```

Sources: [bleurt/score.py:145-173]()

The config fields consumed from `read_bleurt_config` are: `max_seq_length`, `vocab_file`, `do_lower_case`, and `sp_model`. These directly govern how text is tokenized before being passed to the predictor.

---

## The BleurtScorer.score() Batch Loop

`score()` accepts keyword-only arguments `references`, `candidates`, and an optional `batch_size`. Positional arguments are explicitly rejected.

**score() batch processing loop:**

```mermaid
flowchart TD
    A["score(references, candidates, batch_size)"]
    B["default batch_size = DEFAULT_BLEURT_BATCH_SIZE (16)"]
    C["slice batch_ref, batch_cand"]
    D["encoding.encode_batch(batch_ref, batch_cand, tokenizer, max_seq_length)"]
    E["build tf_input dict\n{input_ids, input_mask, segment_ids}"]
    F["predictor.predict(tf_input)"]
    G["predict_out.tolist()"]
    H["all_results.extend(...)"]
    I{"more batches?"}
    J["return all_results"]

    A --> B --> C --> D --> E --> F --> G --> H --> I
    I -- "yes" --> C
    I -- "no" --> J
```

Sources: [bleurt/score.py:175-221]()

The constant `DEFAULT_BLEURT_BATCH_SIZE = 16` is defined at [bleurt/score.py:27]().

`encoding.encode_batch` returns three NumPy arrays of shape `[batch_size, max_seq_length]`. These are fed directly to the predictor. Output from `predict()` is a NumPy array that is converted to a Python list via `.tolist()` before being accumulated.

---

## LengthBatchingBleurtScorer

`LengthBatchingBleurtScorer` extends `BleurtScorer` and overrides `score()` with a length-sorting strategy that reduces padding within each batch.

**Key differences from BleurtScorer.score():**

| Aspect | `BleurtScorer` | `LengthBatchingBleurtScorer` |
|---|---|---|
| Encoding | Per-batch, on the fly | All sentences encoded upfront |
| Batch order | Sequential (input order) | Sorted by sequence length (`np.argsort`) |
| Sequence length per batch | Fixed `max_seq_length` | Trimmed to max actual length in batch |
| Output order | Sequential | Scattered back via `sorted_indices` |
| Checkpoint requirement | Any | `config["dynamic_seq_length"]` must be `True` |

**Length batching flow:**

```mermaid
flowchart TD
    A["score(references, candidates, batch_size)"]
    B["encoding.encode_batch(all refs, all cands, tokenizer, max_seq_length)"]
    C["seq_lengths = np.sum(input_mask, axis=1)"]
    D["sorted_indices = np.argsort(seq_lengths)"]
    E["all_results = np.repeat(DEFAULT_SCORE, n_items)"]
    F["batch_indices = sorted_indices[i : i+batch_size]"]
    G["batch_max_len = max(seq_lengths[batch_indices])"]
    H["slice input arrays to [:, :batch_max_len]"]
    I["predictor.predict(tf_input)"]
    J["all_results[batch_indices] = predict_out"]
    K{"more batches?"}
    L["return list(all_results)"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K
    K -- "yes" --> F
    K -- "no" --> L
```

Sources: [bleurt/score.py:227-319]()

A sentinel value of `DEFAULT_SCORE = -10000.0` is pre-filled into `all_results` [bleurt/score.py:237](). After the loop, an assertion verifies that all positions have been overwritten, catching any indexing bugs.

---

## SavedModelBleurtScorer

`SavedModelBleurtScorer` is an independent class (it does not extend `BleurtScorer` or use the `Predictor` hierarchy). It is designed for SavedModels that include text preprocessing inside the TF graph itself, eliminating Python-side tokenization.

**Structural comparison:**

```mermaid
flowchart LR
    subgraph "BleurtScorer path"
        A1["raw strings"]
        A2["encoding.encode_batch (Python)"]
        A3["predictor.predict (SavedModel serving_default)"]
        A4["float scores"]
        A1 --> A2 --> A3 --> A4
    end
    subgraph "SavedModelBleurtScorer path"
        B1["raw strings"]
        B2a["encoding.serialize_raw_example (if serialize_input=True)"]
        B2b["tf.constant strings (if serialize_input=False)"]
        B3["bleurt_model_ops (SavedModel with in-graph preprocessing)"]
        B4["float scores"]
        B1 --> B2a --> B3 --> B4
        B1 --> B2b --> B3
    end
```

Sources: [bleurt/score.py:322-389]()

The `serialize_input` constructor flag controls the input format passed to the model:

- `True` (default): calls `encoding.serialize_raw_example(r, c)` to build TFRecord byte strings, then passes them under the `"examples"` key.
- `False`: passes `references` and `candidates` as `tf.constant` string tensors directly to the model.

`SavedModelBleurtScorer.close()` is a no-op because there is no session to clean up — the model is loaded directly via `tf.saved_model.load` in `__init__` [bleurt/score.py:325-333]().

---

## Input Dictionary Contract

All `Predictor.predict()` implementations share the same input dictionary schema:

| Key | Type | Shape | dtype |
|---|---|---|---|
| `input_ids` | NumPy array / Tensor | `[batch_size, seq_length]` | `int64` |
| `input_mask` | NumPy array / Tensor | `[batch_size, seq_length]` | `int64` |
| `segment_ids` | NumPy array / Tensor | `[batch_size, seq_length]` | `int64` |

The output dictionary returned by the SavedModel's `"serving_default"` signature contains a `"predictions"` key holding a 1-D float array of length `batch_size`.

Sources: [bleurt/score.py:65-70](), [bleurt/score.py:106-114](), [bleurt/score.py:207-214]()

---

# Page: Text Encoding

# Text Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/encoding.py](bleurt/encoding.py)
- [bleurt/length_batching_test.py](bleurt/length_batching_test.py)
- [bleurt/lib/bert_tokenization.py](bleurt/lib/bert_tokenization.py)
- [bleurt/lib/tokenizers.py](bleurt/lib/tokenizers.py)
- [wmt_experiments.md](wmt_experiments.md)

</details>



This page describes how BLEURT converts a raw `(reference, candidate)` string pair into the numeric tensor triple `(input_ids, input_mask, segment_ids)` that the underlying BERT/RemBERT model consumes. The encoding logic lives in [bleurt/encoding.py]() and the tokenizer implementations live in [bleurt/lib/tokenizers.py]() and [bleurt/lib/bert_tokenization.py]().

For details on how scores are computed once the tensors are ready, see the Scoring Internals page ([5.1](#5.1)). For the model that receives these tensors, see Model Architecture ([5.3](#5.3)).

---

## Overview

Every scoring request ultimately passes through a two-stage pipeline:

1. **Tokenization** — raw strings are split into sub-word tokens using either WordPiece or SentencePiece.
2. **Encoding** — the token sequences are assembled into fixed-length integer arrays that match the BERT input format.

**Pipeline diagram: raw strings → model inputs**

```mermaid
flowchart LR
    A["(reference, candidate)\nraw strings"] --> B["tokenize()\nWordPieceTokenizer\nor SentencePieceTokenizer"]
    B --> C["tokens_ref, tokens_cand\ntoken lists"]
    C --> D["_truncate_seq_pair()\nmax_seq_length - 3"]
    D --> E["assemble\n[CLS] ref [SEP] cand [SEP]"]
    E --> F["convert_tokens_to_ids()"]
    F --> G["pad to max_seq_length"]
    G --> H["(input_ids, input_mask, segment_ids)\nnp.int64 arrays"]
```

Sources: [bleurt/encoding.py:57-106](), [bleurt/lib/tokenizers.py:26-84]()

---

## Tokenizer Layer

`bleurt/lib/tokenizers.py` defines a small class hierarchy that abstracts over two tokenization backends.

### Class hierarchy

```mermaid
classDiagram
    class Tokenizer {
        +tokenize(text)
        +tokens_to_id()
    }
    class WordPieceTokenizer {
        -vocab_file
        -do_lower_case
        -_tokenizer: FullTokenizer
        +tokenize(text)
        +convert_tokens_to_ids(tokens)
    }
    class SentencePieceTokenizer {
        -_sp_model_path
        -_sp_model: SentencePieceProcessor
        +tokenize(text)
        +convert_tokens_to_ids(tokens)
    }
    Tokenizer <|-- WordPieceTokenizer
    Tokenizer <|-- SentencePieceTokenizer
```

Sources: [bleurt/lib/tokenizers.py:26-84]()

### `create_tokenizer` factory

The factory function `create_tokenizer` ([bleurt/lib/tokenizers.py:73-84]()) selects the backend at runtime based on which parameters are provided:

| Parameter supplied | Tokenizer created |
|---|---|
| `vocab_file` + `do_lower_case` | `WordPieceTokenizer` |
| `sp_model` (SentencePiece path) | `SentencePieceTokenizer` |
| Neither | Raises `ValueError` |

The corresponding flags in `bleurt/encoding.py` are `--vocab_file`, `--do_lower_case`, and `--sentence_piece_model` ([bleurt/encoding.py:29-43]()).

### WordPiece tokenizer

`WordPieceTokenizer` wraps `bert_tokenization.FullTokenizer` ([bleurt/lib/bert_tokenization.py:130-155]()). `FullTokenizer` applies two stages internally:

1. `BasicTokenizer` — Unicode normalization, whitespace splitting, optional lower-casing, accent stripping, CJK character spacing, punctuation splitting.
2. `WordpieceTokenizer` — greedy longest-match sub-word segmentation against the vocabulary. Words longer than 200 characters, or words not decomposable into known sub-words, are replaced with `[UNK]`.

Sub-word tokens that continue a word (not word-initial) are prefixed with `##`, e.g. `"unaffable"` → `["un", "##aff", "##able"]`.

### SentencePiece tokenizer

`SentencePieceTokenizer` wraps the `sentencepiece.SentencePieceProcessor`. The model file is loaded from `sp_model + ".model"` ([bleurt/lib/tokenizers.py:58-63]()). Tokenization delegates to `EncodeAsPieces` and ID conversion delegates to `PieceToId`. No `do_lower_case` flag applies; case handling is baked into the SentencePiece model.

Sources: [bleurt/lib/tokenizers.py:36-84](), [bleurt/lib/bert_tokenization.py:130-337]()

---

## Encoding a Single Pair: `encode_example`

`encode_example` ([bleurt/encoding.py:57-106]()) is the core function. Its signature is:

```
encode_example(reference, candidate, tokenizer, max_seq_length)
  -> (input_ids, input_mask, segment_ids)
```

### Step-by-step breakdown

**Step 1 — Tokenize**

```
tokens_ref  = tokenizer.tokenize(reference)
tokens_cand = tokenizer.tokenize(candidate)
```

**Step 2 — Truncate**

`_truncate_seq_pair` ([bleurt/encoding.py:45-54]()) iteratively removes tokens from the *longer* of the two sequences until the combined length fits within `max_seq_length - 3`. The subtracted 3 accounts for the three special tokens: `[CLS]`, `[SEP]`, `[SEP]`.

```
_truncate_seq_pair(tokens_ref, tokens_cand, max_seq_length - 3)
```

Truncation is symmetric: it always shrinks whichever list is currently longer, so neither sequence is disproportionately cut.

**Step 3 — Assemble with special tokens**

The two token lists are concatenated in BERT sentence-pair format:

```
[CLS]  ref_tok_1  ref_tok_2  ...  [SEP]  cand_tok_1  cand_tok_2  ...  [SEP]
```

`segment_ids` labels each position with `0` (reference side, including `[CLS]` and the first `[SEP]`) or `1` (candidate side, including the second `[SEP]`) ([bleurt/encoding.py:78-92]()).

**Step 4 — Convert to IDs**

`tokenizer.convert_tokens_to_ids(tokens)` maps the assembled token list to integer IDs from the vocabulary.

**Step 5 — Pad to `max_seq_length`**

Positions beyond the actual sequence length are filled with zeros for all three arrays. `input_mask` is `1` at real token positions and `0` at padding positions ([bleurt/encoding.py:95-104]()).

### Resulting arrays

| Array | Dtype | Length | Meaning |
|---|---|---|---|
| `input_ids` | `int` | `max_seq_length` | Vocabulary IDs of all tokens, zero-padded |
| `input_mask` | `int` | `max_seq_length` | `1` for real tokens, `0` for padding |
| `segment_ids` | `int` | `max_seq_length` | `0` for reference segment, `1` for candidate segment |

**Diagram: layout of a single encoded example**

```mermaid
block-beta
    columns 12
    A["[CLS]\nseg=0\nmask=1"]:1
    B["ref\ntokens\nseg=0\nmask=1"]:3
    C["[SEP]\nseg=0\nmask=1"]:1
    D["cand\ntokens\nseg=1\nmask=1"]:3
    E["[SEP]\nseg=1\nmask=1"]:1
    F["padding\nseg=0\nmask=0"]:3
```

Sources: [bleurt/encoding.py:45-106]()

---

## Encoding a Batch: `encode_batch`

`encode_batch` ([bleurt/encoding.py:181-202]()) loops over parallel lists of references and candidates, calls `encode_example` for each pair, stacks the results with `np.stack`, and returns three 2-D NumPy arrays:

```
encode_batch(references, candidates, tokenizer, max_seq_length)
  -> (input_ids, input_mask, segment_ids)
     each shape: (n_sentences, max_seq_length), dtype np.int64
```

This is the function called by the predictor layer during live scoring (see [5.1](#5.1)).

Sources: [bleurt/encoding.py:181-202]()

---

## Serialization Functions

Two serialization functions write encoded data to disk for training.

### `serialize_example`

[bleurt/encoding.py:109-149]() calls `encode_example` and wraps the result as a `tf.train.Example` proto with four optional fields:

| Field | Type | Notes |
|---|---|---|
| `input_ids` | `int64_list` | Always present |
| `input_mask` | `int64_list` | Always present |
| `segment_ids` | `int64_list` | Always present |
| `score` | `float_list` | Present only when a label is supplied |

### `serialize_raw_example`

[bleurt/encoding.py:152-178]() skips tokenization entirely and stores the raw UTF-8 bytes of `reference` and `candidate` under the keys `"references"` and `"candidates"`. This is used by the TensorFlow Graph API path (see [2.3](#2.3)) where tokenization happens inside the TF graph rather than in Python.

### `encode_and_serialize`

[bleurt/encoding.py:205-234]() is a batch serialization utility used during fine-tuning data preparation. It reads a JSONL file with `reference`, `candidate`, and `score` columns, constructs a tokenizer via `create_tokenizer`, and writes all examples as a TFRecord file using `serialize_example`.

**Diagram: code entities involved in the full encoding pipeline**

```mermaid
flowchart TD
    A["encode_and_serialize()\nbleurt/encoding.py:205"] --> B["create_tokenizer()\nbleurt/lib/tokenizers.py:73"]
    B --> C{"sp_model\nsupplied?"}
    C -- "Yes" --> D["SentencePieceTokenizer\nbleurt/lib/tokenizers.py:54"]
    C -- "No" --> E["WordPieceTokenizer\nbleurt/lib/tokenizers.py:36"]
    E --> F["bert_tokenization.FullTokenizer\nbleurt/lib/bert_tokenization.py:130"]
    A --> G["serialize_example()\nbleurt/encoding.py:109"]
    G --> H["encode_example()\nbleurt/encoding.py:57"]
    H --> I["_truncate_seq_pair()\nbleurt/encoding.py:45"]
    H --> J["tokenizer.convert_tokens_to_ids()"]
    G --> K["tf.train.Example\nTFRecord file"]
    L["encode_batch()\nbleurt/encoding.py:181"] --> H
```

Sources: [bleurt/encoding.py:57-234](), [bleurt/lib/tokenizers.py:73-84]()

---

## Configuration Parameters

| Parameter | Flag | Default | Description |
|---|---|---|---|
| `vocab_file` | `--vocab_file` | `None` | Path to WordPiece vocabulary file |
| `do_lower_case` | `--do_lower_case` | `None` | Whether to lowercase input before tokenization |
| `sentence_piece_model` | `--sentence_piece_model` | `None` | Path to SentencePiece model (without `.model` extension); overrides WordPiece flags |
| `max_seq_length` | (caller-supplied) | checkpoint-dependent | Maximum total token length including special tokens; typically 512 |

When a BLEURT checkpoint is loaded, the tokenizer type and `max_seq_length` are read from `bleurt_config.json` inside the checkpoint directory. See Checkpoint Management ([5.4](#5.4)) and Checkpoint File Format ([3.2](#3.2)) for details on how these values are determined.

Sources: [bleurt/encoding.py:29-43](), [bleurt/lib/tokenizers.py:73-84]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/finetune_test.py](bleurt/finetune_test.py)
- [bleurt/lib/modeling.py](bleurt/lib/modeling.py)
- [bleurt/model.py](bleurt/model.py)
- [bleurt/score_not_eager_test.py](bleurt/score_not_eager_test.py)
- [bleurt/score_test.py](bleurt/score_test.py)
- [bleurt/test_checkpoint/bert_config.json](bleurt/test_checkpoint/bert_config.json)

</details>



This page describes the neural network architecture used by BLEURT for scoring translation quality. It covers the `BertConfig` and `BertModel` classes in `bleurt/lib/modeling.py`, the regression head constructed by `create_model()` in `bleurt/model.py`, the optional hidden layer stack, dropout application, and the two available loss functions used during fine-tuning.

For how encoded text inputs are prepared before being fed to the model, see [Text Encoding](#5.2). For how training flags control model hyperparameters, see [Training Configuration](#4.2). For checkpoint packaging after training, see [Checkpoint Management](#5.4).

---

## Overview

BLEURT is a regression model. Given a (reference, candidate) text pair encoded as token IDs, the model produces a single scalar score. The architecture has three stages:

1. **BERT encoder** — a stacked transformer that converts token IDs into contextualized representations.
2. **Pooler** — extracts a fixed-size sentence embedding from the `[CLS]` token.
3. **Regression head** — one or more fully-connected layers that map the pooled embedding to a scalar prediction.

**Diagram: BLEURT Model Data Flow**

```mermaid
flowchart TD
    IN["input_ids / input_mask / segment_ids\n[batch_size, seq_length]"]
    EMBED["embedding_lookup + embedding_postprocessor\nword + position + token_type embeddings"]
    ENC["transformer_model\nN stacked attention + FFN layers"]
    POOL["pooler dense layer (tanh)\n[batch_size, hidden_size]"]
    DROP["tf.nn.dropout (training only)\n[batch_size, hidden_size]"]
    HIDDEN["n_hidden_layers x dense(ReLU)\n[batch_size, hidden_layers_width]"]
    OUT["dense(1) → squeeze\n[batch_size]  predictions"]
    LOSS["ranking_loss or L2 loss\n[batch_size]  per_example_loss"]

    IN --> EMBED
    EMBED --> ENC
    ENC --> POOL
    POOL --> DROP
    DROP --> HIDDEN
    HIDDEN --> OUT
    OUT --> LOSS
```

Sources: [bleurt/model.py:92-153](), [bleurt/lib/modeling.py:112-238]()

---

## BertConfig

`BertConfig` ([bleurt/lib/modeling.py:36-109]()) is a plain Python class that holds every architectural hyperparameter for the BERT encoder. Instances are typically loaded from a `bert_config.json` file via `BertConfig.from_json_file()`.

| Field | Default | Description |
|---|---|---|
| `vocab_size` | — | Size of the token vocabulary |
| `hidden_size` | 768 | Width of encoder layers and pooler |
| `num_hidden_layers` | 12 | Number of transformer blocks |
| `num_attention_heads` | 12 | Attention heads per block |
| `intermediate_size` | 3072 | Feed-forward layer width inside each block |
| `hidden_act` | `"gelu"` | Activation in encoder and pooler (`"gelu"`, `"relu"`, `"tanh"`) |
| `hidden_dropout_prob` | 0.1 | Dropout on all FC layers in encoder/pooler |
| `attention_probs_dropout_prob` | 0.1 | Dropout on attention weights |
| `max_position_embeddings` | 512 | Maximum supported sequence length |
| `type_vocab_size` | 16 | Vocabulary size for token-type (segment) embeddings |
| `initializer_range` | 0.02 | Stddev for truncated-normal weight initializers |

The test checkpoint uses `hidden_size=128`, `num_hidden_layers=2`, `num_attention_heads=2`, `intermediate_size=512` ([bleurt/test_checkpoint/bert_config.json:1]()).

At inference and evaluation time, `BertModel.__init__` sets `hidden_dropout_prob` and `attention_probs_dropout_prob` both to `0.0` when `is_training=False` ([bleurt/lib/modeling.py:162-164]()).

Sources: [bleurt/lib/modeling.py:36-110](), [bleurt/test_checkpoint/bert_config.json:1]()

---

## BertModel

`BertModel` ([bleurt/lib/modeling.py:112-277]()) is instantiated inside `create_model()` and executes three sub-graphs in sequence.

**Diagram: BertModel Internal Structure**

```mermaid
flowchart LR
    subgraph "bert/embeddings"
        EL["embedding_lookup\nword_embeddings table\n[vocab_size, hidden_size]"]
        EP["embedding_postprocessor\n+ token_type_embeddings\n+ position_embeddings\n→ layer_norm + dropout"]
    end
    subgraph "bert/encoder"
        TM["transformer_model\nlayer_0 … layer_N-1\neach: attention_layer + FFN + residuals"]
    end
    subgraph "bert/pooler"
        PL["dense(hidden_size, tanh)\non sequence_output[:, 0, :]\n([CLS] token)"]
    end

    EL --> EP --> TM --> PL
```

### Embedding Sub-graph

`embedding_lookup` ([bleurt/lib/modeling.py:397-442]()) looks up a learned `word_embeddings` table of shape `[vocab_size, hidden_size]`.

`embedding_postprocessor` ([bleurt/lib/modeling.py:445-538]()) adds three components and returns a single tensor:

- **Token-type embeddings** — learned table of shape `[type_vocab_size, hidden_size]`, indexed by `segment_ids` (0 for reference tokens, 1 for candidate tokens).
- **Position embeddings** — learned table of shape `[max_position_embeddings, hidden_size]`, sliced to the actual sequence length.
- **Layer norm + dropout** — applied to the combined sum.

### Transformer Encoder

`transformer_model` ([bleurt/lib/modeling.py:832-941]()) stacks `num_hidden_layers` identical transformer blocks. Each block ([bleurt/lib/modeling.py:897-936]()) contains:

1. Multi-headed self-attention via `attention_layer()`, producing a context tensor of shape `[batch_size, seq_length, num_attention_heads, size_per_head]`.
2. A linear projection + residual + layer norm (`bert/encoder/layer_N/attention/output`).
3. An intermediate feed-forward dense layer with `hidden_act` activation (`bert/encoder/layer_N/intermediate`).
4. A down-projection dense layer + residual + layer norm (`bert/encoder/layer_N/output`).

The final output is `sequence_output` of shape `[batch_size, seq_length, hidden_size]`.

### Pooler

The pooler ([bleurt/lib/modeling.py:229-237]()) extracts the hidden state at position 0 (the `[CLS]` token), applies a `dense(hidden_size, activation=tanh)` layer, and returns `pooled_output` of shape `[batch_size, hidden_size]`. This is the fixed-size representation of the full input pair.

`create_model()` retrieves this via `model.get_pooled_output()` ([bleurt/model.py:124]()).

Sources: [bleurt/lib/modeling.py:112-277](), [bleurt/model.py:115-126]()

---

## Regression Head

`create_model()` ([bleurt/model.py:92-153]()) builds the regression head on top of the pooled output.

**Diagram: create_model() Graph Construction**

```mermaid
flowchart TD
    BM["BertModel(bert_config, is_training,\ninput_ids, input_mask, segment_ids)"]
    PO["model.get_pooled_output()\n→ output_layer [batch_size, hidden_size]"]
    DO["tf.nn.dropout(output_layer, rate=dropout_rate)\nonly when is_training and dropout_rate > 0"]
    HL["for i in range(n_hidden_layers):\n  tf.layers.dense(hidden_layers_width, relu)"]
    LIN["tf.layers.dense(1, bias_init=0.15)\n→ [batch_size, 1]"]
    SQ["tf.squeeze(predictions, 1)\n→ predictions [batch_size]"]
    LOSS["ranking_loss(predictions, labels)\nOR\ntf.pow(predictions - labels, 2)\n→ per_example_loss [batch_size]"]
    MEAN["tf.reduce_mean(per_example_loss)\n→ loss scalar"]

    BM --> PO --> DO --> HL --> LIN --> SQ --> LOSS --> MEAN
```

### Dropout on Pooled Output

When `is_training=True` and `dropout_rate > 0`, `tf.nn.dropout` is applied directly to the `[batch_size, hidden_size]` pooled representation before any subsequent layers ([bleurt/model.py:127-130]()). This is distinct from the BERT-internal dropout controlled by `BertConfig`.

The `dropout_rate` flag defaults to `0` ([bleurt/model.py:85-86]()).

### Optional Hidden Layers

Zero or more fully-connected layers can be inserted between the pooled output and the final scalar prediction. Each layer is `tf.layers.dense(hidden_layers_width, activation=tf.nn.relu)` ([bleurt/model.py:133-137]()).

| Flag | Default | Description |
|---|---|---|
| `n_hidden_layers` | `0` | Number of intermediate FC layers |
| `hidden_layers_width` | `128` | Width of each intermediate FC layer |

When `n_hidden_layers=0` (the default), the pooled output flows directly to the linear output layer.

### Linear Output Layer

A single `tf.layers.dense(1)` layer with `bias_initializer=tf.constant_initializer(0.15)` produces a `[batch_size, 1]` tensor, which is then squeezed to `[batch_size]` ([bleurt/model.py:141-144]()). The non-zero bias initializer biases predictions toward a positive baseline score.

Sources: [bleurt/model.py:92-153]()

---

## Loss Functions

Two loss functions are available, selected by the `use_ranking_loss` flag ([bleurt/model.py:75-77]()).

### L2 Regression Loss (default)

```
per_example_loss = (prediction - label)²
```

Implemented as `tf.pow(predictions - labels, 2)` ([bleurt/model.py:149]()). The batch loss is `tf.reduce_mean(per_example_loss)`.

### Pairwise Ranking Loss

`ranking_loss()` ([bleurt/model.py:250-275]()) implements the loss described in the BLEURT paper (https://arxiv.org/pdf/2009.01325.pdf).

The algorithm:

1. **Clip** predictions to `[0.0, 1.0]` to stabilize training ([bleurt/model.py:255]()).
2. **Generate all pairs** `(i, j)` with `i < j` using `tf.meshgrid` ([bleurt/model.py:257-264]()).
3. For each pair, compute the **signed score difference**: `(pred_i - pred_j) * sign(label_i - label_j)`. This is positive when the model ranks the pair in the same order as the labels ([bleurt/model.py:271-272]()).
4. Apply **sigmoid cross-entropy** with target `1`, i.e., `-log(sigmoid(signed_diff))` ([bleurt/model.py:273-274]()).

The returned `per_example_loss` has length equal to the number of pairs in the batch, not `batch_size`.

| Flag | Default | Description |
|---|---|---|
| `use_ranking_loss` | `False` | Use pairwise ranking loss instead of L2 |

Sources: [bleurt/model.py:146-151](), [bleurt/model.py:250-275]()

---

## model_fn_builder and the Estimator Interface

`model_fn_builder()` ([bleurt/model.py:156-247]()) wraps `create_model()` into a TF Estimator `model_fn`. Key behaviors:

- **TRAIN mode**: loads pre-trained weights from `init_checkpoint` via `modeling.get_assignment_map_from_checkpoint()` ([bleurt/model.py:196-204]()), then constructs an optimizer via `optimization.create_optimizer()`.
- **EVAL mode**: runs `metric_fn()` which computes mean loss, mean absolute error, Pearson correlation, and Kendall Tau ([bleurt/model.py:319-346]()).
- **PREDICT mode**: returns `{"predictions": pred}` — the raw scalar scores.

The model comparator `_model_comparator()` ([bleurt/model.py:396-398]()) selects the best checkpoint during export based on the `export_metric` flag (`"kendalltau"` or `"correlation"`).

**Diagram: model_fn_builder Mode Dispatch**

```mermaid
flowchart TD
    MFB["model_fn_builder(\nbert_config, init_checkpoint,\nn_hidden_layers, hidden_layers_width,\ndropout_rate, ...)"]
    CM["create_model()\n→ total_loss, per_example_loss, pred"]
    TRAIN["ModeKeys.TRAIN\nget_assignment_map_from_checkpoint()\ntf.train.init_from_checkpoint()\ncreate_optimizer()\nEstimatorSpec(loss, train_op)"]
    EVAL["ModeKeys.EVAL\nmetric_fn(per_example_loss, pred, scores)\nEstimatorSpec(loss, eval_metric_ops)"]
    PRED["ModeKeys.PREDICT\nEstimatorSpec(predictions={'predictions': pred})"]

    MFB --> CM
    CM --> TRAIN
    CM --> EVAL
    CM --> PRED
```

Sources: [bleurt/model.py:156-247]()

---

## Configuration Summary

All model architecture flags are registered in `bleurt/model.py` and can be overridden at training time:

| Flag | Default | Scope |
|---|---|---|
| `bert_config_file` | `None` | Path to `bert_config.json` |
| `init_checkpoint` | `None` | Pre-trained BERT checkpoint to initialize from |
| `max_seq_length` | `None` | Input sequence length |
| `dynamic_seq_length` | `True` | Export model with dynamic sequence length |
| `n_hidden_layers` | `0` | Regression head hidden layers |
| `hidden_layers_width` | `128` | Width of regression head hidden layers |
| `dropout_rate` | `0` | Dropout applied to pooled BERT output |
| `use_ranking_loss` | `False` | Use pairwise ranking loss instead of L2 |
| `optimizer` | `"adam"` | Optimizer (`"adam"`, `"sgd"`, `"adagrad"`) |
| `learning_rate` | `1e-5` | Initial learning rate |
| `warmup_proportion` | `0.1` | Fraction of steps used for LR warmup |
| `export_metric` | `"kendalltau"` | Metric for best-checkpoint selection |

Sources: [bleurt/model.py:31-89]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/checkpoint.py](bleurt/checkpoint.py)
- [bleurt/test_checkpoint/bleurt_config.json](bleurt/test_checkpoint/bleurt_config.json)

</details>



This page describes the internals of [bleurt/checkpoint.py](), which provides the three functions responsible for reading, validating, and writing BLEURT checkpoint directories. It is primarily used by the fine-tuning pipeline and the scoring system.

For a description of the on-disk format and the downloadable checkpoint families, see [Checkpoint File Format](#3.2) and [Available Checkpoints](#3.1). For how `BleurtScorer` consumes a checkpoint during inference, see [Scoring Internals](#5.1).

---

## Role of `checkpoint.py` in the System

**Checkpoint Management** diagram — how `checkpoint.py` sits between callers and the filesystem:

```mermaid
graph TD
    subgraph Callers["Callers"]
        FT["fine-tuning pipeline\n(run_finetuning_pipeline)"]
        SC["scoring system\n(BleurtScorer.__init__)"]
    end

    subgraph checkpoint_py["bleurt/checkpoint.py"]
        GBP["get_bleurt_params_from_flags_or_ckpt()"]
        RBC["read_bleurt_config(path)"]
        FBC["finalize_bleurt_checkpoint(tf_export_path)"]
    end

    subgraph Filesystem["Checkpoint Directory"]
        CFG["bleurt_config.json"]
        BCFG["bert_config.json"]
        VOCAB["vocab.txt OR sent_piece.model+.vocab"]
        VARS["variables/variables.*"]
        SM["SavedModel assets"]
    end

    SC -->|"reads config"| RBC
    FT -->|"reads config"| GBP
    FT -->|"writes checkpoint"| FBC
    GBP --> RBC
    RBC --> CFG
    RBC --> BCFG
    RBC --> VOCAB
    RBC --> VARS
    FBC --> CFG
    FBC --> BCFG
    FBC --> VOCAB
    FBC --> SM
```

Sources: [bleurt/checkpoint.py:1-178]()

---

## Module-Level Constants

| Constant | Value | Purpose |
|---|---|---|
| `CONFIG_FILE` | `"bleurt_config.json"` | Name of the metadata file inside every checkpoint directory |
| `WEIGHTS_FILE` | `"variables/variables"` | Relative path prefix used to locate TF variable shards |

Sources: [bleurt/checkpoint.py:26-28]()

---

## `read_bleurt_config(path)`

[bleurt/checkpoint.py:82-130]()

This is the lowest-level function. It reads `bleurt_config.json` from a checkpoint directory, resolves all relative file references to absolute paths, and validates that every referenced file exists on disk.

### Steps performed

```mermaid
flowchart TD
    A["assert path exists"] --> B["locate bleurt_config.json\n(os.path.join(path, CONFIG_FILE))"]
    B --> C["json.loads raw content"]
    C --> D["for each string field:\nif key ends with _file or _dir\n→ join with path, assert exists,\n→ replace with absolute path"]
    D --> E["if key == sp_model\n→ assert .model and .vocab both exist\n→ replace with absolute prefix"]
    E --> F["inject chkpt_dir = path"]
    F --> G["inject tf_checkpoint_variables =\nos.path.join(path, WEIGHTS_FILE)"]
    G --> H["back-compat: add sp_model=None if absent"]
    H --> I["back-compat: add dynamic_seq_length=False if absent"]
    I --> J["return bleurt_config dict"]
```

### Returned dictionary keys

| Key | Type | Source | Notes |
|---|---|---|---|
| `name` | `str` | `bleurt_config.json` | Human-readable checkpoint name |
| `bert_config_file` | `str` (abs path) | `bleurt_config.json` → resolved | Path to `bert_config.json` |
| `vocab_file` | `str` (abs path) or `None` | `bleurt_config.json` → resolved | WordPiece vocabulary; `None` for SentencePiece models |
| `do_lower_case` | `bool` | `bleurt_config.json` | WordPiece lowercasing flag |
| `sp_model` | `str` (abs path prefix) or `None` | `bleurt_config.json` → resolved | SentencePiece prefix (no extension); `None` for WordPiece models |
| `max_seq_length` | `int` | `bleurt_config.json` | Maximum token sequence length |
| `dynamic_seq_length` | `bool` | `bleurt_config.json` (with default `False`) | Whether uniform-length batching is enabled |
| `chkpt_dir` | `str` | Injected by function | Absolute path to the checkpoint directory itself |
| `tf_checkpoint_variables` | `str` | Injected by function | Absolute path to `variables/variables` weight shards |

**Back-compatibility notes:**

- `sp_model` defaults to `None` for checkpoints trained before SentencePiece support was added.
- `dynamic_seq_length` defaults to `False` for checkpoints trained before `LengthBatchingBleurtScorer` was introduced.

Sources: [bleurt/checkpoint.py:82-130]()

### Example config file

From the test fixture at [bleurt/test_checkpoint/bleurt_config.json:1-1]():

```json
{
  "name": "dbleurt_tiny",
  "vocab_file": "vocab.txt",
  "bert_config_file": "bert_config.json",
  "do_lower_case": true,
  "max_seq_length": 512
}
```

All path values are stored as *relative paths* in the JSON file. `read_bleurt_config` joins them with the checkpoint directory root before returning.

---

## `get_bleurt_params_from_flags_or_ckpt()`

[bleurt/checkpoint.py:30-79]()

This function provides a unified parameter-resolution interface for the fine-tuning pipeline. It resolves model parameters from one of two sources, depending on whether the `init_bleurt_checkpoint` flag is set.

### Parameter resolution logic

```mermaid
flowchart TD
    START["get_bleurt_params_from_flags_or_ckpt()"] --> CHECK{"FLAGS.init_bleurt_checkpoint\nis set?"}

    CHECK -- "Yes" --> RBC["call read_bleurt_config(\n  FLAGS.init_bleurt_checkpoint)"]
    RBC --> OVERRIDE{"FLAGS.max_seq_length\nalso set?"}
    OVERRIDE -- "Yes (fine-tuning override)" --> OVR["override max_seq_length\nwith FLAGS.max_seq_length\n(logs warning)"]
    OVERRIDE -- "No" --> ASSEMBLE

    CHECK -- "No" --> VALIDATE["assert vocab+do_lower_case OR\nsentence_piece_model present\nassert max_seq_length present\nassert bert_config_file present\nassert init_checkpoint present"]
    VALIDATE --> READFLAGS["read all params from\nFLAGS directly"]
    READFLAGS --> ASSEMBLE

    OVR --> ASSEMBLE["return dict with 7 keys"]
```

### Returned keys

| Key | Description |
|---|---|
| `vocab_file` | WordPiece vocabulary path |
| `do_lower_case` | WordPiece lowercasing flag |
| `sp_model` | SentencePiece model prefix path |
| `max_seq_length` | Max token sequence length |
| `bert_config_file` | BERT model configuration path |
| `init_checkpoint` | Path to TF variable shards (`variables/variables`) |
| `dynamic_seq_length` | Whether dynamic-length batching is active |

Note that when reading from a checkpoint, `init_checkpoint` is populated from `config["tf_checkpoint_variables"]`, which is the injected `variables/variables` path (not the checkpoint directory itself).

The `max_seq_length` override exists exclusively for fine-tuning scenarios where a user wants to continue training a checkpoint at a different sequence length. Using it during inference has undefined consequences and triggers a log warning.

Sources: [bleurt/checkpoint.py:30-79]()

---

## `finalize_bleurt_checkpoint(tf_export_path)`

[bleurt/checkpoint.py:133-177]()

This function is called at the end of fine-tuning to convert a raw TensorFlow Estimator `SavedModel` export directory into a self-contained BLEURT checkpoint directory that can be consumed by `read_bleurt_config`.

### Steps performed

```mermaid
flowchart TD
    A["assert tf_export_path exists"] --> B["call get_bleurt_params_from_flags_or_ckpt()"]
    B --> C["copy bert_config.json\ninto tf_export_path/bert_config.json"]
    C --> D{"bleurt_params vocab_file\nor sp_model?"}

    D -- "vocab_file" --> E["copy vocab.txt\ninto tf_export_path/vocab.txt\nset vocab_val, do_lower_case_val\nset sp_model_val=None"]
    D -- "sp_model" --> F["copy sent_piece.model\ncopy sent_piece.vocab\ninto tf_export_path/\nset sp_model_val=sent_piece\nset vocab_val=None, do_lower_case_val=None"]

    E --> G["build bleurt_config dict"]
    F --> G
    G --> H["json.dumps → write\ntf_export_path/bleurt_config.json"]
```

### bleurt_config.json fields written

| Field | Value |
|---|---|
| `name` | `FLAGS.bleurt_checkpoint_name` |
| `bert_config_file` | `"bert_config.json"` (relative) |
| `max_seq_length` | from `bleurt_params` |
| `vocab_file` | `"vocab.txt"` or `null` |
| `do_lower_case` | bool or `null` |
| `sp_model` | `"sent_piece"` (relative prefix) or `null` |
| `dynamic_seq_length` | from `bleurt_params` |

All file paths in the generated `bleurt_config.json` are written as **relative paths**. This is what makes the checkpoint directory portable: `read_bleurt_config` joins them against the directory root at load time.

After this function completes, `tf_export_path` is a valid BLEURT checkpoint directory that can be passed directly to `BleurtScorer` or used as `--init_bleurt_checkpoint` in a subsequent fine-tuning run.

Sources: [bleurt/checkpoint.py:133-177]()

---

## Function Dependency Summary

```mermaid
graph LR
    FBC["finalize_bleurt_checkpoint()"] --> GBP["get_bleurt_params_from_flags_or_ckpt()"]
    GBP --> RBC["read_bleurt_config()"]
    BleurtScorer["BleurtScorer.__init__\n(bleurt/score.py)"] --> RBC
    FineTuning["run_finetuning_pipeline\n(bleurt/finetune.py)"] --> GBP
    FineTuning --> FBC
```

Sources: [bleurt/checkpoint.py:30-178]()

---

# Page: WMT Experiments

# WMT Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/lib/bert_tokenization.py](bleurt/lib/bert_tokenization.py)
- [bleurt/wmt/benchmark.py](bleurt/wmt/benchmark.py)
- [wmt_experiments.md](wmt_experiments.md)

</details>



This page covers the WMT Metrics Shared Task benchmark suite included in the `bleurt/wmt/` package. Its purpose is to reproduce results from the BLEURT ACL 2020 and EMNLP 2021 papers by downloading human judgment ratings from the WMT datasets, fine-tuning BLEURT on them, and computing correlation scores against human ratings.

This page gives a structural overview. For detailed sub-topics, see:
- Data download and JSONL construction: [WMT Data Pipeline](#6.1)
- CLI flags and step-by-step execution: [Running the Benchmark](#6.2)
- Correlation metrics and evaluation logic: [Evaluation Metrics](#6.3)

For general fine-tuning documentation (which the benchmark internally invokes), see [Fine-tuning](#4) and [Fine-tuning Pipeline](#4.1).

---

## Purpose

The `bleurt/wmt/` package serves two goals:

1. **Data aggregation.** WMT human judgment data is spread across multiple archives and formats across years (2015–2019). `db_builder.py` fetches, normalises, and merges them into a single JSONL file that is directly consumable by BLEURT's fine-tuning pipeline.

2. **End-to-end benchmarking.** `benchmark.py` chains data download → fine-tuning → evaluation into a single command, allowing reproducible comparison with published paper results.

---

## Three-Stage Pipeline

**Pipeline overview — `run_benchmark()` in `bleurt/wmt/benchmark.py`**

```mermaid
flowchart TD
    A["Stage 1: Data preparation\ndb_builder.create_wmt_dataset()"] --> B["db_builder.postprocess()"]
    B --> C["db_builder.shuffle_split()\n(train / dev split)"]
    C --> D["Stage 2: Fine-tuning\nfinetune.run_finetuning_pipeline()"]
    D --> E["Stage 3: Evaluation\nevaluator.eval_checkpoint()"]
    E --> F["results.json"]
```

Sources: [bleurt/wmt/benchmark.py:48-98]()

The three stages map to three modules:

| Stage | Module | Key entry point |
|-------|--------|----------------|
| Data preparation | `bleurt/wmt/db_builder.py` | `create_wmt_dataset()`, `postprocess()`, `shuffle_split()` |
| Fine-tuning | `bleurt/finetune.py` | `run_finetuning_pipeline()` |
| Evaluation | `bleurt/wmt/evaluator.py` | `eval_checkpoint()` |

Sources: [bleurt/wmt/benchmark.py:19-22](), [bleurt/wmt/benchmark.py:67-96]()

---

## Module Relationships

**Code-level module dependency graph**

```mermaid
graph TD
    bench["bleurt/wmt/benchmark.py\nrun_benchmark()"] --> db["bleurt/wmt/db_builder.py\ncreate_wmt_dataset()\npostprocess()\nshuffle_split()"]
    bench --> ft["bleurt/finetune.py\nrun_finetuning_pipeline()"]
    bench --> ev["bleurt/wmt/evaluator.py\neval_checkpoint()\neval_prediction_file()"]
    db --> dl["bleurt/wmt/downloaders.py\nWMTImporter\nImporter1516 / Importer17\nImporter18 / Importer19"]
    dl --> arch["WMT archive URLs\n(fetched at runtime)"]
    ft --> ckpt["BLEURT checkpoint\n(SavedModel export)"]
    ckpt --> ev
```

Sources: [bleurt/wmt/benchmark.py:19-22](), [bleurt/wmt/benchmark.py:67-96]()

---

## Data Flow

The intermediate files produced during a benchmark run are placed under the directory specified by `--data_dir` (default: `/tmp/wmt_data`).

```mermaid
flowchart LR
    wmt_archives["WMT archives\n(remote)"] -->|"download"| raw["raw ratings"]
    raw -->|"create_wmt_dataset()"| train_jsonl["train_ratings.json\n(JSONL)"]
    raw -->|"create_wmt_dataset()"| test_jsonl["test_ratings.json\n(JSONL)"]
    train_jsonl -->|"postprocess()"| ptrain["postprocessed train"]
    ptrain -->|"shuffle_split()"| train_split["train_ratings.json\n(train portion)"]
    ptrain -->|"shuffle_split()"| dev_split["dev_ratings.json"]
    test_jsonl -->|"postprocess()"| ptest["postprocessed test"]
    train_split --> finetuning["run_finetuning_pipeline()"]
    dev_split --> finetuning
    finetuning --> export["export_dir\n(BLEURT checkpoint)"]
    ptest --> eval["eval_checkpoint()"]
    export --> eval
    eval --> results["results.json"]
```

Sources: [bleurt/wmt/benchmark.py:57-96]()

---

## Supported Year Range

Data from years 2015 through 2019 is supported. The `train_years` and `test_years` flags accept space-separated lists of years.

| Flag | Default | Description |
|------|---------|-------------|
| `train_years` | `"2015 2016"` | Years used to build train and dev sets |
| `test_years` | `"2017"` | Years used to build the test set |
| `dev_ratio` | *(from finetune flags)* | Fraction of training data held out as dev |
| `average_duplicates_on_test` | `True` | Average multiple ratings per candidate; set to `False` for WMT18/WMT19 paper comparisons |
| `data_dir` | `/tmp/wmt_data` | Output directory for intermediate and final files |

> **Note on `average_duplicates_on_test`:** For years 2018 and 2019, the WMT shared task organisers began averaging duplicate ratings. To replicate paper results exactly for those years, set `--average_duplicates_on_test=False`. [wmt_experiments.md:60-67]()

Sources: [bleurt/wmt/benchmark.py:30-46](), [wmt_experiments.md:60-67]()

---

## Pre-trained Distilled Models (EMNLP 2021)

The EMNLP 2021 paper ([arxiv 2110.06341](wmt_experiments.md)) released a set of distilled models trained on WMT and Wikipedia data. These can be used directly with `BleurtScorer` (see [Python API](#2.2)) without running the benchmark from scratch.

| Model | Architecture | Language scope |
|-------|-------------|---------------|
| Teacher | RemBERT-32 | All |
| RemBERT-3 | 3-layer distilled | All |
| RemBERT-6 | 6-layer distilled | All |
| RemBERT-12 | 12-layer distilled | All |
| RemBERT-12 (cluster 1) | 12-layer distilled | Germanic |
| RemBERT-12 (cluster 2) | 12-layer distilled | Romance |
| RemBERT-12 (cluster 3) | 12-layer distilled | Indo-Iranian-Tamil |
| RemBERT-12 (cluster 4) | 12-layer distilled | Slavic-Finno-Ugric-Kazakh-Turkish |
| RemBERT-12 (cluster 5) | 12-layer distilled | Sino-Tibetan-Japanese |

For a full comparison of available checkpoints including BLEURT-20 and historical BERT-based ones, see [Available Checkpoints](#3.1).

Sources: [wmt_experiments.md:21-33]()

---

## ACL 2020 Paper Reproduction

The ACL 2020 results (English only, Table 2) can be reproduced using `benchmark.py`. The script downloads the data, trains from a raw BERT checkpoint, and reports correlations. The required BERT checkpoint files (`bert_config.json`, `vocab.txt`, initial variables) must be provided via flags.

Key flags needed:

| Flag | Example value | Purpose |
|------|--------------|---------|
| `init_checkpoint` | `bleurt/test_checkpoint/variables/variables` | Initial BERT weights |
| `bert_config_file` | `bleurt/test_checkpoint/bert_config.json` | BERT architecture config |
| `vocab_file` | `bleurt/test_checkpoint/vocab.txt` | WordPiece vocabulary |
| `num_train_steps` | `20000` | Training duration |

> Exact correlations will differ slightly from published values due to initialisation randomness; expect differences of 0.001–0.1. [wmt_experiments.md:65-67]()

Sources: [wmt_experiments.md:43-67]()

---

## Child Pages

| Page | Content |
|------|---------|
| [WMT Data Pipeline](#6.1) | `WMTImporter` class hierarchy, archive fetching, JSONL format, `postprocess()`, train/dev split logic |
| [Running the Benchmark](#6.2) | All CLI flags, step-by-step instructions, output file descriptions |
| [Evaluation Metrics](#6.3) | `eval_checkpoint()`, `eval_prediction_file()`, Kendall/Pearson/Spearman/WMT-DA-RR metrics, segment vs. system level |

---

# Page: WMT Data Pipeline

# WMT Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/wmt/db_builder.py](bleurt/wmt/db_builder.py)
- [bleurt/wmt/downloaders.py](bleurt/wmt/downloaders.py)

</details>



This page documents the data acquisition and preparation pipeline used to build BLEURT training and evaluation datasets from the WMT Metrics Shared Task. It covers `bleurt/wmt/downloaders.py` and `bleurt/wmt/db_builder.py`: the importer class hierarchy, archive fetching and caching, per-year record parsing, postprocessing, and the train/dev split logic.

For information on how to run the full benchmark pipeline end-to-end using CLI flags, see [Running the Benchmark](#6.2). For details on the evaluation metrics computed after fine-tuning, see [Evaluation Metrics](#6.3).

---

## Overview

The pipeline converts raw WMT human evaluation archives into a JSONL file whose records can be fed directly into the BLEURT fine-tuning pipeline (see [Fine-tuning Pipeline](#4.1)). Three sequential operations are performed:

1. **Download & parse** — fetch year-specific archives, extract them, join human ratings with source/reference/candidate segments, and append records to a shared JSONL file.
2. **Postprocess** — remove records with null references, optionally average duplicate ratings for the same (candidate, reference) pair.
3. **Split** — optionally divide the JSONL into train and dev files, preventing reference sentence leakage across the split.

**Pipeline Overview**

```mermaid
flowchart TD
    A["CLI flags\n(rating_years, target_language,\naverage_duplicates, dev_ratio)"]
    B["create_wmt_dataset()"]
    C["WMTImporter.fetch_files()"]
    D["WMTImporter.list_lang_pairs()"]
    E["WMTImporter.generate_records_for_lang()"]
    F["Raw JSONL file\n(tmp_ratings.json)"]
    G["postprocess()"]
    H["Clean JSONL file\n(target_file)"]
    I["shuffle_split()"]
    J["target_file_train\ntarget_file_dev"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -- "dev_ratio set" --> I
    I --> J
```

Sources: [bleurt/wmt/db_builder.py:75-272]()

---

## Importer Class Hierarchy

Each WMT year has a different archive layout and rating file format. A dedicated importer class handles the differences for each year. The mapping is declared in `WMT_IMPORTERS` in `db_builder.py`.

**Importer class relationships**

```mermaid
classDiagram
    class WMTImporter {
        +year int
        +location_info dict
        +temp_directory str
        +target_file str
        +fetch_files()
        +list_lang_pairs()
        +generate_records_for_lang(lang)
        +cleanup()
    }
    class Importer1516 {
        +to_json(year, lang, source, reference, candidate, rating, seg_id, system)$
        +parse_file_name(fname)$
        +list_files_for_lang(lang)
        +list_lang_pairs()
        +generate_records_for_lang(lang)
    }
    class Importer17 {
        +lang_pairs list
        +agg_ratings_path()
        +segments_path(subset)
        +get_ref_segments(lang)
        +get_sys_segments(lang)
        +get_raw_rating_scores(lang)
        +parse_rating(line)
        +list_lang_pairs()
        +generate_records_for_lang(lang)
    }
    class Importer18 {
        +to_json(year, lang, ...)$
        +parse_submission_file_name(fname)
        +parse_eval_file_name(fname)
        +get_ref_segments(lang)
        +get_sys_segments(lang)
        +get_ratings_path(lang)
        +parse_rating(rating_line)
        +list_lang_pairs()
        +generate_records_for_lang(lang)
    }
    class Importer19 {
        +parse_rating(rating_line)
        +parse_submission_file_name(fname)
        +list_lang_pairs()
        +get_ratings_path(lang)
        +get_ref_segments(lang)
        +get_sys_segments(lang)
    }

    WMTImporter <|-- Importer1516
    WMTImporter <|-- Importer17
    WMTImporter <|-- Importer18
    Importer18 <|-- Importer19
```

Sources: [bleurt/wmt/downloaders.py:96-773]()

**Year-to-class mapping** (declared in `db_builder.py`):

| Year flag value | Importer class | Notes |
|---|---|---|
| `"2015"` | `Importer1516` | Single eval archive |
| `"2016"` | `Importer1516` | Single eval archive |
| `"2017"` | `Importer17` | Submissions + eval archives; nested `.tgz` |
| `"2018"` | `Importer18` | Submissions + eval archives |
| `"2019"` | `Importer19` | Subclass of `Importer18`; handles `zh-en` edge cases |

Sources: [bleurt/wmt/db_builder.py:66-72]()

---

## Archive Sources

`WMT_LOCATIONS` in `downloaders.py` holds the authoritative URL table. Each year entry maps one or two file types (`"eval_data"`, `"submissions"`) to a tuple of `(folder_name, archive_name, url_prefix)`.

| Year | File type | Archive name |
|---|---|---|
| 2015 | `eval_data` | `DAseg-wmt-newstest2015.tar.gz` |
| 2016 | `eval_data` | `DAseg-wmt-newstest2016.tar.gz` |
| 2017 | `submissions` | `wmt17-metrics-task-package.tgz` |
| 2017 | `eval_data` | `newstest2017-segment-level-human.tar.gz` |
| 2018 | `submissions` | `wmt18-metrics-task-nohybrids.tgz` |
| 2018 | `eval_data` | `newstest2018-humaneval.tar.gz` |
| 2019 | `submissions` | `wmt19-submitted-data-v3-txt-minimal.tgz` |
| 2019 | `eval_data` | `newstest2019-humaneval.tar.gz` |

Sources: [bleurt/wmt/downloaders.py:43-74]()

---

## Fetching and Caching Archives

`WMTImporter.fetch_files()` handles download, optional disk caching, and extraction. The optional `wmt_cache_dir` flag (set via `--wmt_cache_dir`) controls whether a local cache is used.

**fetch_files() control flow**

```mermaid
flowchart TD
    Start["fetch_files() called"]
    CacheFlag{"wmt_cache_dir\nset?"}
    CacheExists{"archive in\ncache?"}
    CopyCacheToTmp["copy from cache\nto temp_directory"]
    DownloadFresh["tf.keras.utils.get_file()\ndownload from URL"]
    Extract["tarfile.open().extractall()"]
    WriteCache["copy downloaded archive\nto cache"]
    Done["archive extracted\nin temp_directory"]

    Start --> CacheFlag
    CacheFlag -- "yes" --> CacheExists
    CacheFlag -- "no" --> DownloadFresh
    CacheExists -- "yes" --> CopyCacheToTmp
    CacheExists -- "no" --> DownloadFresh
    CopyCacheToTmp --> Extract
    DownloadFresh --> Extract
    DownloadFresh --> WriteCache
    Extract --> Done
    WriteCache --> Done
```

Sources: [bleurt/wmt/downloaders.py:112-145]()

`Importer17.fetch_files()` overrides this to perform a second extraction step after the outer archive is unpacked: it opens the nested `wmt17-metrics-task-no-hybrids.tgz` found inside `input/` and extracts it to `segments_path("root")` [bleurt/wmt/downloaders.py:301-323]().

---

## Record Parsing Per Importer

Each importer implements `generate_records_for_lang(lang)`, which reads the raw per-year files and writes newline-delimited JSON to `self.target_file`.

### Importer1516

Reads four parallel plain-text files for a given language pair: `source`, `reference`, `candidate` (MT output), and `rating` (human DA score). These are zipped line-by-line using `itertools.zip_longest`. Each record is serialized with `Importer1516.to_json()`.

File naming convention: `DAseg.newstest{year}.{role}.{lang_pair}`

Sources: [bleurt/wmt/downloaders.py:177-257]()

### Importer17

Requires three data sources loaded independently before the join:
- `get_ref_segments(lang)` — reads source and reference from the unpacked submissions archive.
- `get_sys_segments(lang)` — builds a `dict[system_name → list[segment]]` from per-system submission files.
- `get_raw_rating_scores(lang)` — reads a `.csv.gz` file; averages multiple ratings per segment.

The join is performed while streaming `DA-seglevel.csv` (the aggregated ratings file). Each row of that file is parsed by `parse_rating()`, which yields `(lang, sys_name, seg_id, z_score)` tuples. The `seg_id - 1` offset is applied when indexing into the segment lists (WMT segment IDs start at 1). Records use `Importer18.to_json()` (reused static method).

Sources: [bleurt/wmt/downloaders.py:260-458]()

### Importer18

Structurally similar to `Importer17` but uses `ad-seg-scores-{lang}.csv` as the ratings file. `parse_rating()` extracts `(sys_name, seg_id, raw_score, z_score, n_ratings)` from space-separated fields.

Several system name rewrites are hardcoded in `generate_records_for_lang()` to align names that differ between the ratings file and the submission filenames (e.g. `Helsinki-NLP.6889` → `Helsinki_NLP.6889`).

Sources: [bleurt/wmt/downloaders.py:461-656]()

### Importer19

Inherits `generate_records_for_lang()` from `Importer18`, but overrides:
- `parse_rating()` — strips the `zh-en` suffix appended to system names in that language pair.
- `parse_submission_file_name()` — uses a broader regex to handle underscores and plus signs in 2019 submission names; two hard-coded de-cs edge cases.
- `list_lang_pairs()` — uses `glob.glob` to find rating CSVs across multiple subdirectories.
- `get_ratings_path()` — routes `zh-en` to a special sub-folder (`turkle-sntlevel-humaneval-newstest2019`).

Sources: [bleurt/wmt/downloaders.py:659-773]()

---

## JSONL Record Schema

All importers write records using one of two static `to_json()` methods. The resulting fields are:

| Field | Type | Description |
|---|---|---|
| `year` | int | WMT shared task year |
| `lang` | str | Language pair, e.g. `"de-en"` |
| `source` | str \| null | Source-language segment |
| `reference` | str \| null | Human reference translation |
| `candidate` | str | MT system output |
| `raw_rating` | float \| null | Unnormalized human DA score |
| `rating` | float | Z-normalized human DA score |
| `segment_id` | int | Segment index within the test set |
| `system` | str \| null | MT system name |
| `n_ratings` | int \| null | Number of human annotators (2018/2019 only) |

`postprocess()` renames `rating` → `score` to match the field name expected by the fine-tuning pipeline.

Sources: [bleurt/wmt/downloaders.py:181-195](), [bleurt/wmt/downloaders.py:559-583](), [bleurt/wmt/db_builder.py:122-158]()

---

## Postprocessing

`postprocess()` in `db_builder.py` performs two transformations on the raw JSONL file:

1. **Null reference removal** (`remove_null_refs=True`): drops rows where `reference` is `None` or empty. The string `"NO REFERENCE AVAILABLE\n"` is converted to `None` by `postprocess_segment()` during parsing.

2. **Duplicate averaging** (`average_duplicates=True`, controlled by the `--average_duplicates` flag): groups by `(lang, candidate, reference)` and averages `raw_rating` and `score`. Other fields (`source`, `year`, `n_ratings`, `system`, `segment_id`) retain the value of the first occurrence. The warning in the code notes this collapses system names non-deterministically, which is intentional for training data but should be disabled for test sets (WMT 2018/2019).

The function renames the original file with a `_raw` suffix and writes the cleaned version back to the original path.

Sources: [bleurt/wmt/db_builder.py:122-158](), [bleurt/wmt/downloaders.py:86-93]()

---

## Train/Dev Split

`shuffle_split()` divides the postprocessed JSONL file into `target_file_train` and `target_file_dev` (or paths specified by `train_file`/`dev_file` arguments). The split ratio is controlled by `--dev_ratio`.

Two split strategies are available, selected by `--prevent_leaks`:

### Leak-preventing split (`_shuffle_no_leak`)

The concern: if the same reference sentence appears in both train and dev, a model trained on train has already seen the reference at training time, invalidating the dev evaluation.

Algorithm:
1. Assign each unique reference sentence a random index (seeded at 555).
2. Sort all rows by that index, so rows with the same reference are contiguous.
3. Place the split point at `n_train`. If the row at `n_train` shares its reference with the row at `n_train - 1`, advance the split point until the boundary falls between two different references.
4. Shuffle train and dev independently (also seeded at 555).
5. Assert that `set(train_sentences) ∩ set(dev_sentences) == ∅`.

Sources: [bleurt/wmt/db_builder.py:161-206]()

### Simple split (`_shuffle_leaky`)

Shuffles the full dataset (seed 555) and slices at `n_train`. Reference sentences may overlap between train and dev. Used when `--prevent_leaks=False`.

Sources: [bleurt/wmt/db_builder.py:209-216]()

**Split control flow**

```mermaid
flowchart TD
    A["shuffle_split(ratings_file, dev_ratio, prevent_leaks)"]
    B["pd.read_json(lines=True)"]
    C["compute n_train = int((1-dev_ratio) * len(df))"]
    D{"prevent_leaks?"}
    E["_shuffle_no_leak(df, n_train)"]
    F["_shuffle_leaky(df, n_train)"]
    G["write train_file\n(JSONL)"]
    H["write dev_file\n(JSONL)"]
    I["remove _raw backup"]

    A --> B --> C --> D
    D -- "True" --> E
    D -- "False" --> F
    E --> G
    F --> G
    G --> H --> I
```

Sources: [bleurt/wmt/db_builder.py:219-257]()

---

## CLI Flags Reference

All flags are defined at module level in `db_builder.py` and `downloaders.py`.

| Flag | Default | Description |
|---|---|---|
| `--rating_years` | `"2015 2016"` | Space-separated list of years (`2015`–`2019`) |
| `--target_language` | `"en"` | Two-letter target language code; `"*"` for all |
| `--target_file` | `"/tmp/wmt_eval.jsonl"` | Output JSONL path |
| `--average_duplicates` | `True` | Average ratings for identical (candidate, reference) pairs |
| `--wmt_ratings_file` | `None` | Path to store raw ratings; temp file used if unset |
| `--temp_directory` | `None` | Directory for downloaded archives; `tempfile.TemporaryDirectory` if unset |
| `--dev_ratio` | `None` | Fraction for dev set; no split performed if unset |
| `--prevent_leaks` | `True` | Use `_shuffle_no_leak` when splitting |
| `--wmt_cache_dir` | `None` | Directory for caching downloaded archives across runs |

Sources: [bleurt/wmt/db_builder.py:30-65](), [bleurt/wmt/downloaders.py:38-41]()

---

# Page: Running the Benchmark

# Running the Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/lib/bert_tokenization.py](bleurt/lib/bert_tokenization.py)
- [bleurt/wmt/benchmark.py](bleurt/wmt/benchmark.py)
- [bleurt/wmt/db_builder.py](bleurt/wmt/db_builder.py)
- [wmt_experiments.md](wmt_experiments.md)

</details>



This page covers the two CLI entry points used to reproduce WMT Metrics Shared Task experiments: `bleurt.wmt.db_builder` (data download and aggregation only) and `bleurt.wmt.benchmark` (full end-to-end pipeline: download → fine-tune → evaluate). For details on what the importers do internally when fetching archives, see [WMT Data Pipeline](#6.1). For the correlation metrics computed at the end of the pipeline, see [Evaluation Metrics](#6.3). For the fine-tuning flags available when running the benchmark, see [Training Configuration](#4.2).

---

## Two Entry Points

There are two independent scripts in `bleurt/wmt/`:

| Script | Module | Purpose |
|---|---|---|
| `db_builder.py` | `bleurt.wmt.db_builder` | Download and aggregate WMT ratings into a JSONL file |
| `benchmark.py` | `bleurt.wmt.benchmark` | Run the full pipeline: data download → fine-tune BLEURT → evaluate |

**Pipeline: `bleurt.wmt.benchmark` end-to-end**

```mermaid
flowchart TD
    A["bleurt.wmt.benchmark\nrun_benchmark()"] --> B["db_builder.create_wmt_dataset()\ntrain_ratings_file"]
    B --> C["db_builder.postprocess()\ntrain_ratings_file"]
    C --> D["db_builder.shuffle_split()\n→ train_ratings_file + dev_ratings_file"]
    A --> E["db_builder.create_wmt_dataset()\ntest_ratings_file"]
    E --> F["db_builder.postprocess()\ntest_ratings_file\n(average_duplicates_on_test)"]
    D --> G["finetune.run_finetuning_pipeline()\ntrain + dev → export_dir"]
    F --> H["evaluator.eval_checkpoint()\nexport_dir + test_ratings_file → results_json"]
    G --> H
```

Sources: [bleurt/wmt/benchmark.py:48-98]()

---

## Downloading WMT Ratings Standalone (`bleurt.wmt.db_builder`)

Use this script when you only need the JSONL ratings file and do not want to run fine-tuning.

```
python -m bleurt.wmt.db_builder \
  -target_language="en" \
  -rating_years="2015 2016" \
  -target_file=wmt.jsonl
```

Valid years are `2015` through `2019`. The two-letter `target_language` code filters language pairs by their target side. Use `*` to include all languages.

The `main()` function in `db_builder.py` runs three steps in sequence:

1. `create_wmt_dataset()` — fetches archives via importers and writes raw records to `target_file`
2. `postprocess()` — renames the file to `*_raw`, cleans it (removes null references, optionally averages duplicates), and writes back to `target_file`
3. `shuffle_split()` _(only if `dev_ratio` is set)_ — splits the data into train and dev files

### `db_builder` Flags

| Flag | Default | Description |
|---|---|---|
| `rating_years` | `"2015 2016"` | Space-separated list of years to download (2015–2019) |
| `target_language` | `"en"` | Two-letter target language code, or `*` for all |
| `target_file` | `"/tmp/wmt_eval.jsonl"` | Output JSONL file path |
| `average_duplicates` | `True` | Average ratings for identical `(candidate, reference)` pairs |
| `wmt_ratings_file` | `None` | Optional explicit path for raw WMT ratings intermediate file |
| `temp_directory` | `None` | Optional directory for downloaded archives; uses `tempfile` if unset |
| `dev_ratio` | `None` | If set, fraction of data allocated to dev; no split performed if `None` |
| `prevent_leaks` | `True` | When splitting, ensures no reference sentence appears in both train and dev |

Sources: [bleurt/wmt/db_builder.py:30-65](), [wmt_experiments.md:8-18]()

---

## Running the Full Benchmark (`bleurt.wmt.benchmark`)

This script reproduces the ACL paper experiments. It calls `db_builder`, `finetune`, and `evaluator` internally without requiring the user to run them separately.

```
BERT_DIR=bleurt/test_checkpoint
BERT_CKPT=variables/variables
python -m bleurt.wmt.benchmark \
  -train_years="2015 2016" \
  -test_years="2017" \
  -dev_ratio=0.1 \
  -model_dir=bleurt_model \
  -results_json=results.json \
  -init_checkpoint=${BERT_DIR}/${BERT_CKPT} \
  -bert_config_file=${BERT_DIR}/bert_config.json \
  -vocab_file=${BERT_DIR}/vocab.txt \
  -do_lower_case=True \
  -num_train_steps=20000
```

### How the Data Directory Is Used

The `run_benchmark()` function creates three fixed file paths under `data_dir`:

| Variable | Path |
|---|---|
| `train_ratings_file` | `<data_dir>/train_ratings.json` |
| `dev_ratings_file` | `<data_dir>/dev_ratings.json` |
| `test_ratings_file` | `<data_dir>/test_ratings.json` |

If any of these exist before the run starts, they are deleted and recreated. See [bleurt/wmt/benchmark.py:57-66]().

### `benchmark` Flags

These flags are defined directly in `benchmark.py`:

| Flag | Default | Description |
|---|---|---|
| `train_years` | `"2015 2016"` | Space-separated years used for train and dev sets |
| `test_years` | `"2017"` | Space-separated years used for the test set |
| `data_dir` | `"/tmp/wmt_data"` | Directory for all intermediate and output data files |
| `average_duplicates_on_test` | `True` | Whether to average multiple ratings per `(candidate, reference)` pair on the test set |

The following flags are inherited from `db_builder.py` (registered globally via `tf.flags`):

| Flag | Default | Description |
|---|---|---|
| `target_language` | `"en"` | Two-letter language code for the target side |
| `dev_ratio` | `None` | Fraction of training data allocated to dev |
| `prevent_leaks` | `True` | Prevents reference sentence overlap between train and dev |

Training and model flags (e.g., `init_checkpoint`, `bert_config_file`, `vocab_file`, `do_lower_case`, `num_train_steps`, `model_dir`) are defined in `bleurt/finetune.py` and are picked up automatically because all `tf.flags` are global. See [Training Configuration](#4.2) for the full list.

Sources: [bleurt/wmt/benchmark.py:30-46](), [bleurt/wmt/db_builder.py:30-65](), [wmt_experiments.md:43-67]()

---

## Year-Dependent Behavior

**`average_duplicates_on_test`:** The WMT shared task changed how ratings were collected starting in 2018. When testing on 2018 or 2019 data for direct comparison with published paper results, set this flag to `False`.

```
-average_duplicates_on_test=False
```

This prevents collapsing multiple ratings per `(candidate, reference)` pair, which is what the WMT 2018/2019 organizers did. See [bleurt/wmt/benchmark.py:43-45]().

> Note from the codebase: exact correlations may differ from those reported in the ACL paper by 0.001–0.1 due to differences in initialization and setup. See [wmt_experiments.md:65-67]().

---

## Data Flow and File Relationships

**Data flow through `benchmark.py`**

```mermaid
flowchart LR
    subgraph "train_years"
        TY["e.g. 2015 2016"]
    end
    subgraph "test_years"
        TSY["e.g. 2017"]
    end

    TY --> CWT1["create_wmt_dataset()\ntrain_ratings_file"]
    CWT1 --> PP1["postprocess()\ntrain_ratings_file"]
    PP1 --> SS["shuffle_split()\ntrain_ratings_file\ndev_ratings_file"]

    TSY --> CWT2["create_wmt_dataset()\ntest_ratings_file"]
    CWT2 --> PP2["postprocess()\ntest_ratings_file"]

    SS --> FT["run_finetuning_pipeline()\nexport_dir"]
    PP2 --> EV["eval_checkpoint()\nresults_json"]
    FT --> EV
```

Sources: [bleurt/wmt/benchmark.py:48-98](), [bleurt/wmt/db_builder.py:75-120](), [bleurt/wmt/db_builder.py:219-257]()

---

## Output Files

| File | Location | Content |
|---|---|---|
| `train_ratings.json` | `data_dir` | JSONL of training ratings after postprocessing and split |
| `dev_ratings.json` | `data_dir` | JSONL of dev ratings (held out from `train_years`) |
| `test_ratings.json` | `data_dir` | JSONL of test ratings from `test_years` |
| BLEURT checkpoint | `model_dir` (finetune flag) | Exported BLEURT checkpoint produced by `run_finetuning_pipeline()` |
| `results.json` | `results_json` flag (default: `data_dir/results.json`) | JSON file with correlation results on the test set |

Sources: [bleurt/wmt/benchmark.py:57-59](), [bleurt/wmt/benchmark.py:90-96]()

---

## Module Interaction Map

```mermaid
graph TD
    BM["benchmark.py\nrun_benchmark()"] -->|"calls"| DBC["db_builder.py\ncreate_wmt_dataset()\npostprocess()\nshuffle_split()"]
    DBC -->|"uses"| DL["downloaders.py\nImporter1516 / Importer17\nImporter18 / Importer19"]
    BM -->|"calls"| FT["finetune.py\nrun_finetuning_pipeline()"]
    BM -->|"calls"| EV["evaluator.py\neval_checkpoint()"]
    DBC -->|"writes"| JSONL["JSONL ratings files\n(train / dev / test)"]
    JSONL -->|"input to"| FT
    JSONL -->|"input to"| EV
    FT -->|"exports"| CKPT["BLEURT checkpoint\nexport_dir"]
    CKPT -->|"input to"| EV
    EV -->|"writes"| RJ["results_json"]
```

Sources: [bleurt/wmt/benchmark.py:1-106](), [bleurt/wmt/db_builder.py:1-272]()

---

# Page: Evaluation Metrics

# Evaluation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bleurt/lib/bert_tokenization.py](bleurt/lib/bert_tokenization.py)
- [bleurt/wmt/evaluator.py](bleurt/wmt/evaluator.py)
- [wmt_experiments.md](wmt_experiments.md)

</details>



This page documents `bleurt/wmt/evaluator.py`, which measures how well BLEURT scores correlate with human judgments on WMT test data. It covers the entry-point functions, the four supported correlation metrics, segment-level and system-level aggregation, outlier exclusion, and the WMT-specific Kendall variant including its ties matrices and year-dependent thresholds.

For information on how test data is downloaded and formatted, see [WMT Data Pipeline](#6.1). For how to run the full benchmark pipeline end-to-end, see [Running the Benchmark](#6.2).

---

## Entry Points

The module exposes three public entry-point functions, all of which delegate to a shared `run_eval()` function.

**Evaluation entry points in `bleurt/wmt/evaluator.py`:**

| Function | Purpose | Score source |
|---|---|---|
| `eval_checkpoint(export_dir, test_file, results_json)` | Evaluate a BLEURT checkpoint directory | Calls `BleurtScorer.score()` live |
| `eval_tf_export(export_dir, test_file, results_json)` | Evaluate a SavedModel with in-graph tokenization | Calls `SavedModelBleurtScorer.score()` live |
| `eval_prediction_file(prediction_file, test_file, results_json, wmt_format, exclude_sys)` | Evaluate a pre-computed prediction file (WMT TSV or free TSV) | Reads predictions from disk |

All three accept `test_file`, a path to a JSONL file with the schema produced by the WMT data pipeline (fields: `year`, `lang`, `reference`, `candidate`, `score`, `system`, `segment_id`, `raw_rating`).

Sources: [bleurt/wmt/evaluator.py:235-312]()

---

## Evaluation Flow

The following diagram shows the call graph from entry points through the shared pipeline.

**Diagram: `run_eval` call graph**

```mermaid
flowchart TD
    EC["eval_checkpoint()"] --> RE["run_eval(scoring_fun, test_file, ...)"]
    ETE["eval_tf_export()"] --> RE
    EPF["eval_prediction_file()"] --> RE
    RE --> RF["Read test_file as pandas DataFrame"]
    RF --> SF["scoring_fun(test_df) → bleurt_scores"]
    SF --> GBL["groupby('lang')"]
    GBL --> SLC["Segment-level correlations\n(kendall, pearson, spearman, wmt_da_rr_kendall)"]
    GBL --> SYC["System-level correlations\n(kendall, pearson, spearman per system mean)"]
    SYC --> OUL["System-level, outliers excluded\n(WMT_OUTLIERS lookup)"]
    SYC --> TOP10["System-level, top-10 systems only"]
    SLC --> OUT["results dict keyed by lang"]
    SYC --> OUT
    OUL --> OUT
    TOP10 --> OUT
    OUT --> JSON["Optional: write results_json"]
```

Sources: [bleurt/wmt/evaluator.py:315-426]()

---

## CLI Flags

When invoked as a script (`python -m bleurt.wmt.evaluator`), the module reads the following `tf.flags`:

| Flag | Type | Description |
|---|---|---|
| `--candidate_checkpoint` | string | Path to a BLEURT checkpoint directory |
| `--candidate_predictions_file` | string | Path to a WMT-format predictions TSV |
| `--test_file` | string | Path to the JSONL ratings test file |
| `--results_json` | string | Output path for the JSON results file |
| `--sample_size` | integer | If set, randomly samples N items from the test set before evaluating |
| `--to_english` | boolean | If `True`, retains only language pairs ending in `en` |

Sources: [bleurt/wmt/evaluator.py:30-49]()

---

## Correlation Metrics

Four metrics are registered in the `METRICS` dict [bleurt/wmt/evaluator.py:200-205]():

```
METRICS = {
    "kendall":          kendall,
    "pearson":          pearson,
    "spearman":         spearman,
    "wmt_da_rr_kendall": grouped_wmt_kendall
}
```

| Key | Underlying function | Library call |
|---|---|---|
| `kendall` | `kendall(pred, ref)` | `scipy.stats.kendalltau` |
| `pearson` | `pearson(pred, ref)` | `scipy.stats.pearsonr` |
| `spearman` | `spearman(pred, ref)` | `scipy.stats.spearmanr` |
| `wmt_da_rr_kendall` | `grouped_wmt_kendall(df, year, threshold)` | Custom pairwise loop |

The first three operate on flat arrays of segment-level scores. `wmt_da_rr_kendall` requires the full DataFrame because it groups by `reference` string before computing pairwise agreement.

Sources: [bleurt/wmt/evaluator.py:52-63](), [bleurt/wmt/evaluator.py:200-205]()

---

## Segment-Level vs System-Level Aggregation

Within `run_eval()`, after scores are obtained, the test DataFrame is grouped by `lang`. For each language pair:

1. **Segment-level**: All four metrics in `METRICS` are computed directly over `(bleurt, score)` arrays, one row per segment. Non-finite human scores are dropped.

2. **System-level**: Scores are averaged per system (`groupby("system").agg({"bleurt": "mean", "score": "mean"})`), then Kendall, Pearson, and Spearman are computed over these system means. Result keys are prefixed with `sys-`.

3. **System-level, no outliers**: The same system-mean data with known low-quality systems removed. Result keys are prefixed with `sys-nooutl-`.

4. **System-level, top 10**: Only the 10 systems with the highest mean human score (`nlargest(10, "score")`). Result keys are prefixed with `sys-top10-`.

The final `results` dict has the structure:

```
{
  "de-en": {
    "kendall": ...,
    "pearson": ...,
    "spearman": ...,
    "wmt_da_rr_kendall": ...,
    "sys-kendall": ...,
    "sys-pearson": ...,
    "sys-spearman": ...,
    "sys-nooutl-kendall": ...,
    ...
    "sys-top10-kendall": ...,
    ...
  },
  ...
}
```

Sources: [bleurt/wmt/evaluator.py:354-417]()

---

## Outlier Exclusion

The `WMT_OUTLIERS` dict [bleurt/wmt/evaluator.py:213-232]() encodes system names that should be excluded from system-level evaluation for specific year/language-pair combinations. Currently only 2020 data is covered, drawn from Appendix A of the WMT20 metrics paper.

Structure:
```
WMT_OUTLIERS = {
    2020: {
        "cs-en": ["zlabs-nlp.1149", "CUNI-DocTransformer.1457"],
        "de-en": ["yolo.1052", ...],
        ...
    }
}
```

If the test year is not in `WMT_OUTLIERS`, the outlier-excluded evaluation is simply skipped. The lookup is done by `(year, group_name)` inside `run_eval()` [bleurt/wmt/evaluator.py:394-408]().

Sources: [bleurt/wmt/evaluator.py:209-232](), [bleurt/wmt/evaluator.py:394-408]()

---

## WMT DA RR Kendall

This is a custom Kendall variant used as the official WMT Direct Assessment / Relative Ranking metric. It differs from standard Kendall tau in three ways:

1. Scores are compared **within groups of translations of the same source sentence** (grouped by the `reference` field).
2. Pairs where the human ratings are too close together (within `threshold`) are **skipped** rather than counted as ties.
3. Ties in predictions are handled differently depending on the year (2017 vs 2018+).

### Year-Dependent Thresholds

[bleurt/wmt/evaluator.py:207]():

| Year | Threshold |
|---|---|
| 2015 | 0 |
| 2016 | 0 |
| 2017 | 0 |
| 2018 | 25 |
| 2019 | 25 |
| 2020 | 25 |

A threshold of 0 means all pairs with distinct raw ratings are counted. Thresholds of 25 mean pairs within 25 rating points of each other are discarded as too-close-to-call.

### Ties Matrices

The weighting of prediction outcomes differs between 2017 and 2018+. Each matrix maps `(human_rank, pred_rank)` pairs to an agreement increment.

**`WMT17_TIES_MATRIX`** [bleurt/wmt/evaluator.py:176-186]():

| Human \ Pred | `<` | `=` | `>` |
|---|---|---|---|
| `<` | +1 | 0 | -1 |
| `=` | (skipped by threshold) | (skipped) | (skipped) |
| `>` | -1 | 0 | +1 |

**`WMT18_TIES_MATRIX`** [bleurt/wmt/evaluator.py:188-198]():

| Human \ Pred | `<` | `=` | `>` |
|---|---|---|---|
| `<` | +1 | **-1** | -1 |
| `=` | (skipped by threshold) | (skipped) | (skipped) |
| `>` | -1 | **-1** | +1 |

The key difference: in 2018+, a predicted tie (`=`) when the human made a clear distinction is penalized (-1) instead of being neutral (0).

Note: `("=", *)` rows are marked `None` in the matrices. In practice, these rows are never reached because equal human ratings are skipped by the threshold condition before the matrix is consulted [bleurt/wmt/evaluator.py:136-139]().

### Call Chain

**Diagram: `grouped_wmt_kendall` call chain**

```mermaid
flowchart TD
    GWK["grouped_wmt_kendall(df, year, threshold)"]
    GWK --> GBR["df.groupby('reference')"]
    GBR --> WK["wmt_kendall(group_df, year, threshold, return_counts=True)"]
    WK --> FM["Filter non-finite raw_ratings"]
    FM --> TM["Select ties_matrix:\nWMT17_TIES_MATRIX (year < 2018)\nor WMT18_TIES_MATRIX (year >= 2018)"]
    TM --> PL["Pairwise loop over segments i, j"]
    PL --> SK["Skip if |raw_ratings[i] - raw_ratings[j]| < threshold"]
    PL --> INC["Lookup increment = ties_matrix[(human_rank, pred_rank)]"]
    INC --> AGG["agreement += increment; n_pairs += 1"]
    AGG --> RET["return agreement / n_pairs"]
    WK --> SUM["Sum agreement, n_pairs across groups"]
    SUM --> FINAL["return total_agreement / total_n_pairs"]
```

Sources: [bleurt/wmt/evaluator.py:64-172]()

---

## Prediction File Format

`eval_prediction_file()` can read two formats, selected via the `wmt_format` parameter:

**WMT format** (`wmt_format=True`): Tab-separated file with no header, columns:
`metric`, `lang`, `corpus`, `system`, `segment_id`, `prediction`, `ens`, `url`

Only rows where `corpus` starts with `newstest` are retained by default.

**Free TSV format** (`wmt_format=False`): Tab-separated file with a header row. Must contain at least the columns `lang`, `system`, and `segment_id`. Any additional columns are accepted.

In both cases, the predictions are joined to the test DataFrame on `(system, segment_id, lang)` before evaluation. Null predictions after the join are logged as warnings.

Sources: [bleurt/wmt/evaluator.py:259-312]()

---

## Data Flow: `run_eval` in Detail

**Diagram: Data flow inside `run_eval`**

```mermaid
flowchart LR
    TF["test_file\n(JSONL)"] --> TDF["test_df\n(pandas DataFrame)"]
    TDF --> SF["scoring_fun(test_df)\n→ list of floats"]
    SF --> BLC["test_df['bleurt'] column"]
    BLC --> EXSYS["Filter rows by exclude_sys\n(optional regex match)"]
    EXSYS --> GBL["test_df.groupby('lang')"]
    GBL --> SEG["Segment arrays:\ntest_df['bleurt'].to_numpy()\ntest_df['score'].to_numpy()"]
    GBL --> SYS["System aggregation:\ngroupby('system').agg({'bleurt':'mean','score':'mean'})"]
    SEG --> M1["kendall(predictions, reference)"]
    SEG --> M2["pearson(predictions, reference)"]
    SEG --> M3["spearman(predictions, reference)"]
    SEG --> M4["grouped_wmt_kendall(group_df, year, THRESHOLDS[year])"]
    SYS --> SM1["kendall on system means"]
    SYS --> SM2["pearson on system means"]
    SYS --> SM3["spearman on system means"]
    SYS --> NO["Drop WMT_OUTLIERS[year][lang]"]
    NO --> NOM["kendall/pearson/spearman\nno-outlier system means"]
    SYS --> TK["nlargest(10, 'score')"]
    TK --> TKM["kendall/pearson/spearman\ntop-10 system means"]
```

Sources: [bleurt/wmt/evaluator.py:315-426]()