<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LLaMA-Factory · page 5 Data Processing · fetched 2026-11-26 -->

# Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)
- [data/README_zh.md](data/README_zh.md)
- [src/llamafactory/data/data_utils.py](src/llamafactory/data/data_utils.py)
- [src/llamafactory/data/loader.py](src/llamafactory/data/loader.py)
- [src/llamafactory/data/parser.py](src/llamafactory/data/parser.py)
- [src/llamafactory/hparams/data_args.py](src/llamafactory/hparams/data_args.py)

</details>



This page describes the full data pipeline in LLaMA Factory, from raw dataset files through loading, format alignment, tokenization, and batching. It covers the entry point `get_dataset`, the configuration structures that drive it, and how different training stages select different processing strategies.

For details on specific sub-systems, see:
- [Dataset Configuration](#5.1) — full `dataset_info.json` schema
- [Data Loading Pipeline](#5.2) — internals of `get_dataset` and `_load_single_dataset`
- [Template System](#5.3) — how chat templates are applied during tokenization
- [Multimodal Data Processing](#5.4) — mm_plugin system for images, video, audio
- [Data Formatters and Converters](#5.5) — Formatter class hierarchy and converter plugins
- [Data Collators](#5.6) — padding, label masking, 4D attention masks

---

## Purpose and Scope

The data layer is responsible for:

1. Reading `dataset_info.json` to resolve dataset identifiers to load sources and column mappings.
2. Loading raw data from local files, Hugging Face Hub, ModelScope, OpenMind Hub, or cloud storage.
3. Aligning raw rows to a canonical internal format.
4. Merging multiple datasets (by concatenation or interleaving).
5. Splitting into train and evaluation sets.
6. Tokenizing and encoding samples according to the training stage and chat template.
7. Optionally caching the tokenized result to disk or streaming on the fly.

The output is a `DatasetModule` dict (keys `train_dataset` and `eval_dataset`) consumed by the training stage runners in `src/llamafactory/train/`.

Sources: [src/llamafactory/data/loader.py:1-50](), [src/llamafactory/data/data_utils.py:1-50]()

---

## Pipeline Overview

**End-to-end data flow from configuration to training-ready dataset.**

```mermaid
flowchart TD
    YAML["YAML / CLI args"]
    DA["DataArguments"]
    DI["dataset_info.json"]
    GDL["get_dataset_list()"]
    DSA["DatasetAttr"]
    LSD["_load_single_dataset()"]
    AD["align_dataset()"]
    GMD["_get_merged_dataset()"]
    MD["merge_dataset()"]
    SD["split_dataset()"]
    GDP["_get_preprocessed_dataset()"]
    GDPC["_get_dataset_processor()"]
    PROC["DatasetProcessor.preprocess_dataset()"]
    DM["DatasetModule"]
    CACHE["tokenized_path cache\n(load_from_disk / save_to_disk)"]

    YAML --> DA
    DA --> GDL
    DI --> GDL
    GDL --> DSA
    DSA --> LSD
    LSD --> AD
    AD --> GMD
    GMD --> MD
    MD --> SD
    SD --> GDP
    DA --> GDPC
    GDPC --> PROC
    GDP --> PROC
    PROC --> DM
    DA -->|"tokenized_path set"| CACHE
    CACHE -->|"cache hit"| DM
```

Sources: [src/llamafactory/data/loader.py:276-337](), [src/llamafactory/data/data_utils.py:51-155]()

---

## Configuration: DataArguments

All data pipeline behaviour is controlled by the `DataArguments` dataclass at [src/llamafactory/hparams/data_args.py:22-189]().

| Field | Type | Default | Purpose |
|---|---|---|---|
| `template` | `str \| None` | `None` | Chat template name used for encoding |
| `dataset` | `str \| None` | `None` | Comma-separated list of training dataset names |
| `eval_dataset` | `str \| None` | `None` | Comma-separated list of evaluation dataset names |
| `dataset_dir` | `str` | `"data"` | Directory containing `dataset_info.json` and data files |
| `media_dir` | `str \| None` | `None` | Override path for images/videos/audios (defaults to `dataset_dir`) |
| `cutoff_len` | `int` | `2048` | Maximum tokenized sequence length |
| `train_on_prompt` | `bool` | `False` | If `True`, prompt tokens are included in loss computation |
| `mask_history` | `bool` | `False` | If `True`, only the last turn is learned; history is masked |
| `streaming` | `bool` | `False` | Enable iterable (streaming) dataset mode |
| `buffer_size` | `int` | `16384` | Shuffle buffer size in streaming mode |
| `mix_strategy` | `Literal` | `"concat"` | How to merge multiple datasets: `concat`, `interleave_under`, `interleave_over`, `interleave_once` |
| `interleave_probs` | `str \| None` | `None` | Sampling probabilities for interleave strategies |
| `overwrite_cache` | `bool` | `False` | Re-run tokenization even if cache exists |
| `preprocessing_batch_size` | `int` | `1000` | Batch size passed to `dataset.map()` |
| `preprocessing_num_workers` | `int \| None` | `None` | Parallel workers for `dataset.map()` |
| `max_samples` | `int \| None` | `None` | Truncate each dataset to this many rows (debug) |
| `val_size` | `float` | `0.0` | Fraction or count for auto-splitting a validation set |
| `eval_on_each_dataset` | `bool` | `False` | Evaluate on each eval dataset separately |
| `packing` | `bool \| None` | `None` | Pack multiple short sequences into one (`cutoff_len` window) |
| `neat_packing` | `bool` | `False` | Packing without cross-attention between packed sequences |
| `tool_format` | `str \| None` | `None` | Format for function-calling tool descriptions |
| `default_system` | `str \| None` | `None` | Override default system message from template |
| `enable_thinking` | `bool \| None` | `True` | Enable slow-thinking mode for reasoning models (e.g., Qwen3) |
| `tokenized_path` | `str \| None` | `None` | Path to save or load a pre-tokenized dataset |
| `data_shared_file_system` | `bool` | `False` | Set `local=False` in `main_process_first` for shared NFS |

Sources: [src/llamafactory/hparams/data_args.py:22-189]()

---

## Dataset Registry: dataset_info.json

Every named dataset must have an entry in `dataset_info.json` (located in `dataset_dir`). The `get_dataset_list()` function at [src/llamafactory/data/parser.py:93-149]() reads this file and produces a list of `DatasetAttr` objects.

**How dataset_info.json entries map to DatasetAttr fields.**

```mermaid
flowchart LR
    JSON["dataset_info.json entry"]

    subgraph "load source (mutually exclusive)"
        HF["hf_hub_url"]
        MS["ms_hub_url"]
        OM["om_hub_url"]
        SC["script_url"]
        CF["cloud_file_name"]
        FI["file_name"]
    end

    subgraph "DatasetAttr"
        LA["load_from"]
        DN["dataset_name"]
        FMT["formatting"]
        RNK["ranking"]
        SUB["subset / split / folder"]
        COL["columns\n(prompt, query, response,\nhistory, messages,\nimages, videos, audios,\nchosen, rejected, kto_tag,\nsystem, tools)"]
        TAG["tags\n(role_tag, content_tag,\nuser_tag, assistant_tag,\nobservation_tag, function_tag,\nsystem_tag)"]
    end

    JSON --> HF & MS & OM & SC & CF & FI
    HF --> LA & DN
    MS --> LA & DN
    OM --> LA & DN
    SC --> LA & DN
    CF --> LA & DN
    FI --> LA & DN
    JSON --> FMT & RNK & SUB & COL & TAG
```

Sources: [src/llamafactory/data/parser.py:26-149]()

### Supported Dataset Formats

| `formatting` value | Use case | Key columns |
|---|---|---|
| `alpaca` | Instruction tuning, pre-training, preference | `prompt`, `query`, `response`, `history` |
| `sharegpt` | Multi-turn chat, tool calling | `messages` (list of role/content dicts) |
| `openai` | OpenAI-compatible messages array | `messages` with `role`/`content` keys |

For preference datasets (DPO, RM, ORPO, SimPO), set `"ranking": true` and supply `chosen` and `rejected` columns. For KTO, supply a `kto_tag` (boolean) column. Multimodal datasets add `images`, `videos`, or `audios` columns with file paths.

Sources: [data/README.md:1-475](), [src/llamafactory/data/parser.py:26-64]()

---

## Load Sources

`_load_single_dataset()` at [src/llamafactory/data/loader.py:51-161]() resolves the `load_from` field on each `DatasetAttr` to a concrete loading mechanism.

| `load_from` value | Mechanism | Library |
|---|---|---|
| `hf_hub` | `datasets.load_dataset(path=repo_id)` | Hugging Face `datasets` |
| `ms_hub` | `MsDataset.load(...)` → `.to_hf_dataset()` | ModelScope |
| `om_hub` | `OmDataset.load_dataset(...)` | OpenMind |
| `script` | `datasets.load_dataset(path=local_script_dir)` | Hugging Face `datasets` |
| `cloud_file` | `read_cloud_json(s3:// or gs://)` → `Dataset.from_list()` | fsspec + `datasets` |
| `file` | `datasets.load_dataset(path=file_type, data_files=[...])` | Hugging Face `datasets` |

Supported local file types are `json`, `jsonl`, `csv`, `parquet`, and `arrow`. File type detection is handled through `FILEEXT2TYPE` from `src/llamafactory/extras/constants.py`.

After loading, when `num_samples` is set, rows are sampled (with replacement if needed to reach the target count). When `max_samples` is set, the dataset is truncated. Finally, `align_dataset()` converts the raw rows to the canonical internal format.

Sources: [src/llamafactory/data/loader.py:51-161]()

---

## Dataset Merging

When multiple dataset names are listed in `dataset` or `eval_dataset`, `_get_merged_dataset()` loads each one individually and then calls `merge_dataset()`.

**mix_strategy options and their underlying dataset operations.**

```mermaid
flowchart TD
    MDS["merge_dataset(all_datasets, data_args, seed)"]

    MDS --> C{"mix_strategy"}
    C -->|"concat"| CON["concatenate_datasets(all_datasets)"]
    C -->|"interleave_under"| IU["interleave_datasets(...,\nstopping_strategy='first_exhausted')"]
    C -->|"interleave_over"| IO["interleave_datasets(...,\nstopping_strategy='all_exhausted')"]
    C -->|"interleave_once"| ION["interleave_datasets(...,\nstopping_strategy=\n'all_exhausted_without_replacement')"]
```

- `concat` (default): datasets are concatenated end-to-end. Simple and reliable for non-streaming mode.
- `interleave_*`: datasets are sampled alternately, optionally weighted by `interleave_probs`. Recommended for streaming mode.

Sources: [src/llamafactory/data/data_utils.py:51-83]()

---

## Train/Eval Split

`split_dataset()` at [src/llamafactory/data/data_utils.py:85-131]() handles three cases:

1. **`val_size > 0` and no `eval_dataset`**: uses `dataset.train_test_split()` (or `take`/`skip` in streaming mode).
2. **`eval_dataset` provided**: uses it directly; `val_size` must be zero.
3. **`eval_on_each_dataset=True`**: each eval dataset is kept separate under key `validation_{name}`.

The return value is a `(train_dict, eval_dict)` tuple. Keys in `train_dict` are `"train"` and keys in `eval_dict` are `"validation"` or `"validation_{name}"`.

Sources: [src/llamafactory/data/data_utils.py:85-131]()

---

## Preprocessing by Training Stage

`_get_dataset_processor()` at [src/llamafactory/data/loader.py:189-226]() selects the appropriate processor class based on the `stage` parameter.

**Mapping from training stage to processor class.**

```mermaid
flowchart LR
    STAGE["stage argument"]

    STAGE -->|"pt"| PPP["PretrainDatasetProcessor"]
    STAGE -->|"sft + packing=False"| SDP["SupervisedDatasetProcessor"]
    STAGE -->|"sft + packing=True\n+ neat_packing=False"| PSDP["PackedSupervisedDatasetProcessor"]
    STAGE -->|"sft + neat_packing=True"| NPSDP["PackedSupervisedDatasetProcessor\n(int32 attention mask hack)"]
    STAGE -->|"rm"| PDP["PairwiseDatasetProcessor"]
    STAGE -->|"kto"| FDP["FeedbackDatasetProcessor"]
    STAGE -->|"ppo / generate eval"| UDP["UnsupervisedDatasetProcessor"]
```

Each processor implements `preprocess_dataset()`, which is passed to `dataset.map()` in batched mode. The `print_data_example()` method logs a single processed example for inspection.

Sources: [src/llamafactory/data/loader.py:189-226]()

---

## Tokenized Dataset Cache

When `tokenized_path` is set in `DataArguments`:

- **Cache miss**: the full pipeline runs, and the resulting `DatasetDict` is saved with `save_to_disk(tokenized_path)`. The process then exits with a message to relaunch with the `tokenized_path` pointing to the saved data.
- **Cache hit**: `load_from_disk(tokenized_path)` is called immediately, skipping all other data arguments. In streaming mode, the loaded dataset is converted with `.to_iterable_dataset()`.

This is controlled in `get_dataset()` at [src/llamafactory/data/loader.py:276-337]().

> **Note:** `streaming=True` is incompatible with saving to `tokenized_path`.

Sources: [src/llamafactory/data/loader.py:286-336]()

---

## DatasetModule: Final Output

The output of `get_dataset()` is a `DatasetModule` TypedDict defined at [src/llamafactory/data/data_utils.py:46-48]():

```
DatasetModule = TypedDict with:
    train_dataset: Dataset | IterableDataset | None
    eval_dataset:  Dataset | IterableDataset | dict[str, Dataset] | None
```

`get_dataset_module()` at [src/llamafactory/data/data_utils.py:134-155]() constructs this from a `DatasetDict` by checking for `"train"` and `"validation"` / `"validation_*"` keys.

Sources: [src/llamafactory/data/data_utils.py:46-155]()

---

## Role Enumeration

The `Role` StrEnum at [src/llamafactory/data/data_utils.py:38-43]() defines the canonical role names used throughout the data pipeline:

| Enum Member | String Value | Meaning |
|---|---|---|
| `Role.USER` | `"user"` | Human/user turn |
| `Role.ASSISTANT` | `"assistant"` | Model response turn |
| `Role.SYSTEM` | `"system"` | System prompt |
| `Role.FUNCTION` | `"function"` | Tool/function call output |
| `Role.OBSERVATION` | `"observation"` | Tool result returned to model |

These values are used after format alignment (by `align_dataset`) to normalize the varying role names from Alpaca and ShareGPT formats into a single representation that the template and processor layers can work with.

Sources: [src/llamafactory/data/data_utils.py:38-43]()

---

## Sub-page Reference

| Sub-page | What it covers |
|---|---|
| [Dataset Configuration](#5.1) | Full `dataset_info.json` schema, all column/tag fields, KTO and multimodal conventions |
| [Data Loading Pipeline](#5.2) | Detailed internals of `get_dataset`, streaming mode, `mix_strategy`, `tokenized_path` cache |
| [Template System](#5.3) | `Template` class, `encode_oneturn`, `encode_multiturn`, Jinja templates, stop tokens |
| [Multimodal Data Processing](#5.4) | `mm_plugin` system, `BasePlugin`, per-model plugins for LLaVA, Gemma3, Qwen2-Omni, etc. |
| [Data Formatters and Converters](#5.5) | `Formatter` hierarchy, `SLOTS`, `DataConverterPlugin`, alpaca/sharegpt converters |
| [Data Collators](#5.6) | `SFTDataCollatorWith4DAttentionMask`, `PairwiseDataCollatorWithPadding`, `IGNORE_INDEX` masking |

---

