<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/ms-swift · page 6 Data Handling · fetched 2026-11-19 -->

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [swift/arguments/base_args/data_args.py](swift/arguments/base_args/data_args.py)
- [swift/arguments/base_args/model_args.py](swift/arguments/base_args/model_args.py)
- [swift/dataset/__init__.py](swift/dataset/__init__.py)
- [swift/dataset/loader.py](swift/dataset/loader.py)
- [swift/dataset/preprocessor/core.py](swift/dataset/preprocessor/core.py)
- [tests/general/test_data_preprocess.py](tests/general/test_data_preprocess.py)
- [tests/general/test_dataset_cache_safety.py](tests/general/test_dataset_cache_safety.py)
- [tests/general/test_dataset_routing_tag.py](tests/general/test_dataset_routing_tag.py)
- [tests/general/test_dataset_source.py](tests/general/test_dataset_source.py)
- [tests/general/test_serialized_messages.py](tests/general/test_serialized_messages.py)
- [tests/utils/test_tool_response_name.py](tests/utils/test_tool_response_name.py)

</details>



This page provides a high-level overview of dataset loading, preprocessing, packing, and the standard dataset format used throughout `ms-swift`. The data handling subsystem bridges raw datasets from HuggingFace, ModelScope, or local storage into tokenized tensors consumable by training loops, evaluation engines, and inference pipelines.

For detailed technical documentation, please refer to the child pages:
- [Dataset Loading and Preprocessing](#6.1) — Covers `load_dataset`, `DATASET_MAPPING` registry, `AutoPreprocessor`, streaming, retries, and caching.
- [Custom Datasets and Formats](#6.2) — Covers integration methods (`--dataset`, `dataset_info.json`, `register_dataset`), standard formats, and `DatasetMeta`/`SubsetDataset`.
- [Packing, Padding-Free, and Cached Datasets](#6.3) — Covers `swift/dataset/packing.py`, multiprocessing packing, padding-free encoding, streaming packing, and cached datasets.

---

## System Architecture and Big Picture

The data pipeline transforms raw inputs through discrete stages handled by core code components: the dataset loader (`DatasetLoader`), the row preprocessor hierarchy (`AutoPreprocessor`), and the encoder (`EncodePreprocessor`).

### Pipeline Component Mapping

The following diagram maps high-level data processing concepts to their concrete code entities (`swift/dataset/loader.py`, `swift/dataset/preprocessor/core.py`, and `swift/dataset/utils.py`).

```mermaid
flowchart TB
    subgraph "NaturalLanguageSpace"
        A["RawDatasetSources"]
        B["DatasetRegistry"]
        C["FormatPreprocessing"]
        D["TokenizationAndEncoding"]
    end

    subgraph "CodeEntitySpace"
        E["load_dataset() in swift/dataset/loader.py"]
        F["DATASET_MAPPING and register_dataset() in swift/dataset/register.py"]
        G["AutoPreprocessor and RowPreprocessor in swift/dataset/preprocessor/core.py"]
        H["EncodePreprocessor in swift/dataset/utils.py"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [swift/dataset/loader.py:8-18](), [swift/dataset/preprocessor/core.py:27-58](), [swift/dataset/utils.py:13-14]()

---

## 6.1 Dataset Loading and Preprocessing

The dataset loading and preprocessing subsystem handles the ingestion of diverse datasets from remote hubs or local paths, robust retry logic under distributed training environments (`safe_ddp_context`), format auto-detection, and parallel map caching. 

`DatasetLoader` processes dataset subsets, applies schema column mapping via `RowPreprocessor.safe_rename_columns`, and manages multi-process execution (`dataset_num_proc`). For detailed documentation on `load_dataset`, `DATASET_MAPPING`, `AutoPreprocessor`, streaming datasets, error handling, and caching mechanisms, see [Dataset Loading and Preprocessing](#6.1).

Sources: [swift/dataset/loader.py:23-142](), [swift/dataset/preprocessor/core.py:27-75]()

---

## 6.2 Custom Datasets and Formats

`ms-swift` supports flexible integration of custom datasets via three primary methods: CLI arguments (`--dataset`), static registration dictionaries (`dataset_info.json`), and programmatic registration via `register_dataset()`. 

The subsystem normalizes diverse input structures into a unified standard schema containing keys such as `messages`, `rejected_response`, `label`, `images`, `videos`, `audios`, `tools`, and `objects`. For comprehensive specifications of supported data formats (Alpaca, messages, RLHF pairs, GRPO prompt-only, multimodal, grounding, tool-call agent tasks) and metadata classes like `DatasetMeta` and `SubsetDataset`, see [Custom Datasets and Formats](#6.2).

Sources: [swift/dataset/preprocessor/core.py:27-51](), [swift/arguments/base_args/data_args.py:12-85](), [swift/dataset/register.py:11-12]()

---

## 6.3 Packing, Padding-Free, and Cached Datasets

To maximize training efficiency and GPU utilization, `ms-swift` provides advanced dataset optimization tools located in `swift/dataset/packing.py`. These modules concatenate multiple short sequences into fixed-length blocks up to `max_length`, implement padding-free encoding schemas, support streaming packing, and allow exporting tokenized datasets to disk (`cached_dataset`) to bypass redundant runtime tokenization overhead.

For detailed mechanics on packing strategies, multiprocessing contexts, padding-free attention layouts, and cached dataset export/reuse workflows, see [Packing, Padding-Free, and Cached Datasets](#6.3).

Sources: [swift/dataset/packing.py:1-10](), [swift/arguments/base_args/data_args.py:28-34]()

---

