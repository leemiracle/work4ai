<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bleurt · page 4 Fine-tuning · fetched 2026-11-24 -->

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

