<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · extra page Dataset Configuration · fetched 2026-12-07 -->

# Dataset Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/heretic/config.py](src/heretic/config.py)
- [src/heretic/utils.py](src/heretic/utils.py)

</details>



This page documents the dataset configuration system in Heretic, which defines how prompt datasets are specified, loaded, and sliced for training (refusal direction calculation) and evaluation tasks.

## Purpose and Scope

Heretic relies on structured dataset specifications to load text data either from local disk files or from the Hugging Face Hub. The core configuration is modeled by `SingleDatasetSpecification` and aliased via `DatasetSpecification` to support single specifications or lists of specifications [src/heretic/config.py:41-87](). This system ensures reproducibility via explicit commit pinning, split slicing, and prompt formatting (prefixes, suffixes, and system prompts).

Sources: [src/heretic/config.py:41-87]()

---

## Dataset Specification Schema

The dataset configuration schema is implemented using Pydantic in `src/heretic/config.py`. A dataset specification can represent a Hugging Face dataset ID or a local file path, along with metadata needed to extract and format prompts uniformly.

```mermaid
classDiagram
    class SingleDatasetSpecification {
        +str dataset
        +str | None commit
        +str | None config
        +str | None split
        +str | None column
        +str prefix
        +str suffix
        +str | None system_prompt
    }
    
    class DatasetSpecification {
        <<TypeAlias>>
        SingleDatasetSpecification | list[SingleDatasetSpecification]
    }
    
    DatasetSpecification --> SingleDatasetSpecification : "aliases"
```

### Configuration Fields Reference

| Field | Type | Description |
|-------|------|-------------|
| `dataset` | `str` | Hugging Face dataset ID, or path to dataset on disk [src/heretic/config.py:41-44](). |
| `commit` | `str | None` | Hugging Face commit hash of the dataset for version pinning [src/heretic/config.py:46-49](). |
| `config` | `str | None` | Dataset config/subset name (subset selector) [src/heretic/config.py:51-57](). |
| `split` | `str | None` | Portion of the dataset to use (e.g. `"train[:400]"`). Required for datasets, optional for text files [src/heretic/config.py:59-62](). |
| `column` | `str | None` | Column in the dataset containing prompts. Required for datasets, ignored for plain text files [src/heretic/config.py:64-67](). |
| `prefix` | `str` | Text to prepend to each prompt (defaults to `""`) [src/heretic/config.py:69-72](). |
| `suffix` | `str` | Text to append to each prompt (defaults to `""`) [src/heretic/config.py:74-77](). |
| `system_prompt` | `str | None` | System prompt override for prompts loaded from this specification [src/heretic/config.py:79-82](). |

Sources: [src/heretic/config.py:41-87]()

---

## Implementation and Data Flow

Dataset loading and preprocessing are handled by utility functions in `src/heretic/utils.py`. When loading a dataset via `_load_prompts_single()`, the engine branches based on whether the target is a local plain text file or a Hugging Face dataset.

```mermaid
graph TB
    subgraph "Code Entity Space"
        DS["SingleDatasetSpecification<br/>(src/heretic/config.py:41)"]
        LoadFunc["_load_prompts_single<br/>(src/heretic/utils.py:172)"]
        SplitFunc["get_split_slice<br/>(src/heretic/utils.py:155)"]
        LoadDS["load_dataset / load_from_disk<br/>(datasets library)"]
    end
    
    subgraph "Natural Language Space"
        InputSource["Local File or HF Dataset ID"]
        SplitSpec["Split String e.g. train[:400]"]
        Formatted["List[Prompt] Objects"]
    end

    InputSource --> DS
    DS --> LoadFunc
    LoadFunc -->|"Is Local File?"| LocalPath["Read lines & strip"]
    LoadFunc -->|"Is HF Dataset?"| LoadDS
    SplitSpec --> SplitFunc
    SplitFunc --> LoadFunc
    LoadDS --> Formatted
    LocalPath --> Formatted
```

### Split Slicing and Commit Pinning

1. **Split Slicing (`get_split_slice`)**: When slice notation is provided (e.g., `train[:400]`), `get_split_slice` parses the instruction using Hugging Face's `ReadInstruction` parser to resolve absolute `(start, end)` index bounds [src/heretic/utils.py:155-170]().
2. **Commit Pinning (`commit`)**: For Hugging Face datasets, reproducibility requirements dictate that unpinned datasets should be resolved to their latest commit hash during loading so that exact versions can be snapshotted into reproducibility artifacts [src/heretic/utils.py:198-200]().

Sources: [src/heretic/config.py:41-87](), [src/heretic/utils.py:155-200]()

---

