<!-- source: DeepWiki mcp.deepwiki.com · repo datajuicer/data-juicer · page 4 Operator System · fetched 2026-11-28 -->

# Operator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_juicer/ops/__init__.py](data_juicer/ops/__init__.py)
- [data_juicer/ops/filter/__init__.py](data_juicer/ops/filter/__init__.py)
- [data_juicer/ops/mapper/__init__.py](data_juicer/ops/mapper/__init__.py)
- [data_juicer/utils/constant.py](data_juicer/utils/constant.py)
- [data_juicer/utils/mm_utils.py](data_juicer/utils/mm_utils.py)
- [data_juicer/utils/model_utils.py](data_juicer/utils/model_utils.py)
- [docs/OperatorPlugins.md](docs/OperatorPlugins.md)
- [docs/OperatorPlugins_ZH.md](docs/OperatorPlugins_ZH.md)
- [docs/Operators.md](docs/Operators.md)
- [tests/ops/test_load_op_plugins.py](tests/ops/test_load_op_plugins.py)

</details>



## Purpose and Scope

The Operator System is the core processing framework in Data-Juicer that enables modular, extensible data transformation and quality control. This document covers operator architecture, registration, classification, lifecycle, and integration with the model management system. For details on specific operator implementations, see [Built-in Operators Reference](#4.3). For information on developing custom operators, see [Developing Custom Operators](#4.4). For operator execution orchestration, see [Executor Architecture](#5.2).

---

## Operator Categories and Registry

Data-Juicer organizes operators into 8 functional categories, each serving a distinct purpose in the data processing pipeline.

### Operator Type Summary

| Type | Count | Module Path | Description |
|------|-------|-------------|-------------|
| **Aggregator** | 4 | `data_juicer/ops/aggregator/` | Aggregates batched samples into summaries |
| **Deduplicator** | 10 | `data_juicer/ops/deduplicator/` | Detects and removes duplicate samples |
| **Filter** | 58 | `data_juicer/ops/filter/` | Filters out low-quality samples |
| **Formatter** | 8 | `data_juicer/format/` | Discovers, loads, and canonicalizes source data |
| **Grouper** | 3 | `data_juicer/ops/grouper/` | Groups samples into batched samples |
| **Mapper** | 138 | `data_juicer/ops/mapper/` | Edits and transforms samples |
| **Pipeline** | 3 | `data_juicer/ops/pipeline/` | Applies dataset-level processing (dataset in/out) |
| **Selector** | 6 | `data_juicer/ops/selector/` | Selects top samples based on ranking |

**Sources:** [docs/Operators.md:39-52](), [data_juicer/ops/aggregator/__init__.py:1-4](), [data_juicer/ops/deduplicator/__init__.py:1-10](), [data_juicer/ops/filter/__init__.py:1-60](), [data_juicer/ops/formatter/__init__.py:1-8](), [data_juicer/ops/grouper/__init__.py:1-3](), [data_juicer/ops/mapper/__init__.py:1-122](), [data_juicer/ops/pipeline/__init__.py:1-3](), [data_juicer/ops/selector/__init__.py:1-6]()

### Operator Registry Architecture

```mermaid
graph TB
    subgraph "Operator Implementation"
        OpClass["Operator Class<br/>(e.g., OptimizeQAMapper)"]
        BaseClass["Base Class<br/>(Mapper/Filter/etc.)"]
        Decorator["@OPERATORS.register_module<br/>(OP_NAME)"]
    end
    
    subgraph "Registry System"
        OPERATORS["OPERATORS Registry<br/>data_juicer.ops.base_op"]
        ModulesDict["modules: Dict[str, Type]<br/>{'optimize_qa_mapper': OptimizeQAMapper}"]
    end
    
    subgraph "Operator Loading"
        LoadOps["load_ops()<br/>data_juicer/ops/__init__.py"]
        OpList["List of operator configs"]
        InstantiatedOps["Instantiated operator objects"]
    end
    
    OpClass --> BaseClass
    Decorator --> OpClass
    Decorator --> OPERATORS
    OPERATORS --> ModulesDict
    
    OpList --> LoadOps
    LoadOps --> OPERATORS
    OPERATORS --> InstantiatedOps
```

**Operator Registration Pattern**

Operators register themselves using the `@OPERATORS.register_module()` decorator:

```python
from data_juicer.ops.base_op import OPERATORS, Mapper

@OPERATORS.register_module('optimize_qa_mapper')
class OptimizeQAMapper(Mapper):
    """Mapper to optimize question-answer pairs."""
    
    _accelerator = "cuda"  # Resource requirement
    
    def __init__(self, api_or_hf_model: str, **kwargs):
        super().__init__(**kwargs)
        # Initialization logic
        
    def process_single(self, sample, rank=None):
        # Processing logic
        return sample
```

**Sources:** [data_juicer/ops/mapper/optimize_qa_mapper.py:22-38](), [docs/OperatorPlugins.md:45-58]()

For a detailed overview of operator types and their purposes, see [Operator Overview and Categories](#4.1).

---

## Multi-Dimensional Tag System

Operators are classified using a multi-dimensional tag system that enables intelligent discovery and automatic documentation generation. Tags are automatically inferred by analyzing operator source code.

### Tag Categories

| Category | Tags | Description |
|----------|------|-------------|
| **Modality** | 🔤Text, 🏞Image, 📣Audio, 🎬Video, 🔮Multimodal | Data types processed by the operator |
| **Resource** | 💻CPU, 🚀GPU | Hardware requirements |
| **Usability** | 🔴Alpha, 🟡Beta, 🟢Stable | Maturity level and optimization status |
| **Model** | 🔗API, 🌊vLLM, 🧩HF | Backend engine used for model inference |

**Sources:** [docs/Operators.md:53-71]()

For more information on the tagging system and how tags are inferred, see [Operator Tags and Metadata](#4.2).

---

## Operator Lifecycle and Execution

### Lifecycle Phases

```mermaid
stateDiagram-v2
    [*] --> Registration: @OPERATORS.register_module
    Registration --> Configuration: load_ops(cfg.process)
    Configuration --> Initialization: __init__(**params)
    
    Initialization --> ModelPreparation: prepare_model()
    ModelPreparation --> ModelKeyStorage: Returns model_key
    
    state Execution {
        [*] --> ModelRetrieval: get_model(model_key)
        ModelRetrieval --> Processing: process_single()/process()
        Processing --> ResultReturn: Return modified sample
        ResultReturn --> [*]
    }
    
    ModelKeyStorage --> Execution: Per-sample execution
    Execution --> Execution: Repeated for all samples
    Execution --> [*]: Pipeline complete
```

### Model Integration Lifecycle

The operator system uses a two-phase model management pattern to optimize memory usage and enable model sharing:

**Phase 1: Model Registration** (During `__init__`)
The `prepare_model()` function stores configuration in the `MODEL_ZOO` registry and returns a string key. It does **not** load the model immediately.
**Sources:** [data_juicer/utils/model_utils.py:276-351]()

**Phase 2: Model Retrieval** (During `process_single`)
The `get_model()` function performs lazy-loading. It loads the model on first invocation, caches it in `MODEL_ZOO`, and manages device placement based on the process `rank`.
**Sources:** [data_juicer/utils/model_utils.py:663-751]()

### Model Backend Support

Data-Juicer supports four primary backends for model-powered operators:

1.  **API**: OpenAI-compatible endpoints, DashScope, etc.
2.  **vLLM**: High-performance inference engine for LLMs.
3.  **HuggingFace (HF)**: Transformers-based models and pipelines.
4.  **Specialized**: Dedicated libraries like `fasttext` (Language ID), `kenlm` (Perplexity), `ultralytics` (YOLO/SAM), and `diffusers`.

**Sources:** [data_juicer/utils/model_utils.py:32-51, 276-751]()

For a deep dive into operator lifecycle, base classes, and execution patterns, see [Operator Lifecycle and Base Classes](#4.5).

---

## Statistics and Metadata Management

Operators store computed results in specific fields within the sample dictionary to maintain a clean separation between data and metadata.

### Field Hierarchy

```mermaid
graph TB
    subgraph "Sample Structure"
        Sample["sample: Dict"]
        
        subgraph "Data Fields"
            Text["text: str"]
            Images["images: List[str]"]
        end
        
        subgraph "Metadata Fields"
            Stats["Fields.stats: Dict<br/>__dj__stats__"]
            Meta["Fields.meta: Dict<br/>__dj__meta__"]
            Context["Fields.context: Dict<br/>__dj__context__"]
        end
        
        subgraph "Stats Keys (Examples)"
            TextLen["StatsKeys.text_len"]
            LangScore["StatsKeys.lang_score"]
        end
        
        subgraph "Meta Keys (Examples)"
            ImgTags["MetaKeys.image_tags"]
            BBox["MetaKeys.bbox_tag"]
        end
    end
    
    Sample --> Data Fields
    Sample --> Metadata Fields
    Stats --> TextLen
    Stats --> LangScore
    Meta --> ImgTags
    Meta --> BBox
```

**Core Metadata Fields**:
- `__dj__stats__` (`Fields.stats`): Stores numeric scores used by Filters (e.g., `text_len`, `perplexity`).
- `__dj__meta__` (`Fields.meta`): Stores non-numeric metadata generated by Mappers (e.g., `image_tags`, `entities`).
- `__dj__context__` (`Fields.context`): Used for intermediate object caching (e.g., decoded images) to avoid redundant I/O.

**Sources:** [data_juicer/utils/constant.py:19-37, 44-117, 212-286](), [data_juicer/utils/mm_utils.py:15-16]()

---

## Operator Configuration

Operators are configured via YAML recipes. Each operator entry in the `process` list maps to a registered operator name and its initialization parameters.

**Example Configuration**:
```yaml
process:
  - whitespace_normalization_mapper: {}
  - language_id_score_filter:
      lang: 'zh'
      min_score: 0.8
  - optimize_qa_mapper:
      api_or_hf_model: 'qwen3.7-max'
      enable_vllm: true
```

Data-Juicer injects global settings (like `text_keys`, `accelerator`, and `num_proc`) into every operator instance during the loading phase via `update_op_attr`.

**Sources:** [data_juicer/config/config_all.yaml:83-383](), [data_juicer/utils/constant.py:15]()

---

## Operator Plugins and Registry

Data-Juicer supports extending its operator system through a plugin mechanism. This allows external Python packages to register new operators, which are then automatically discovered and integrated into the global `OPERATORS` registry.

### Plugin Mechanism Overview

```mermaid
graph TD
    A[External Operator Package] --> B{pyproject.toml<br/>[project.entry-points."data_juicer.ops"]};
    B --> C[my_dj_ops = "my_dj_ops"];
    C --> D[pip install my-dj-ops];
    D --> E[import data_juicer.ops];
    E --> F[load_op_plugins()<br/>data_juicer/ops/__init__.py];
    F --> G[Scan entry_points(group="data_juicer.ops")];
    G --> H[Import plugin module<br/>(e.g., my_dj_ops/__init__.py)];
    H --> I[@OPERATORS.register_module<br/>("my_upper_mapper")];
    I --> J[OPERATORS Registry<br/>(Global)];
    J --> K[Operator available in recipes];
```
**Sources:** [docs/OperatorPlugins.md:6-11, 60-72](), [data_juicer/ops/__init__.py:44-94]()

### Plugins vs. `custom_operator_paths`

Data-Juicer provides two complementary ways to use out-of-tree operators:

| | Operator Plugins (entry points) | `custom_operator_paths` |
|---|---|---|
| **Distribution** | Installable package (PyPI / private index) | Local `.py` file or package directory |
| **Discovery** | Automatic on `pip install` | Explicit path in CLI / YAML |
| **Best for** | Reusable, versioned, shared operators | Quick local or one-off operators |
| **Configuration** | None required | `--custom-operator-paths` or `custom_operator_paths:` in YAML |

**Sources:** [docs/OperatorPlugins.md:19-27]()

For more details on the operator registry, dynamic loading, and developing external operator plugins, see [Operator Plugins and Registry](#4.6).

---

## Summary

The Operator System provides:
1.  **Modularity**: 200+ building blocks for text, image, audio, and video.
2.  **Extensibility**: Simple inheritance from `Mapper`, `Filter`, etc., for custom OPs.
3.  **Efficiency**: Two-phase model management and context-based data loading.
4.  **Reproducibility**: Recipe-first configuration via YAML.

For details on each sub-topic, see:
- [Operator Overview and Categories](#4.1)
- [Operator Tags and Metadata](#4.2)
- [Built-in Operators Reference](#4.3)
- [Developing Custom Operators](#4.4)
- [Operator Lifecycle and Base Classes](#4.5)
- [Operator Plugins and Registry](#4.6)

---

