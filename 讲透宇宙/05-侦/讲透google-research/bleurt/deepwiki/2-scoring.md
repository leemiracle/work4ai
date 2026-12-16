<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bleurt · page 2 Scoring · fetched 2026-11-24 -->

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

