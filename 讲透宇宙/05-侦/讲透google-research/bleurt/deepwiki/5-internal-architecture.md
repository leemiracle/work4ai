<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bleurt · page 5 Internal Architecture · fetched 2026-11-24 -->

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

