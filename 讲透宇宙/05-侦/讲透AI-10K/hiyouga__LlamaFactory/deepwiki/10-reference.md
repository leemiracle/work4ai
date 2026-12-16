<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LlamaFactory · page 10 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [data/README.md](data/README.md)
- [data/README_zh.md](data/README_zh.md)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)

</details>



## Purpose and Scope

This section provides quick-lookup reference material for LlamaFactory's supported models, dataset formats, and configuration parameters. Use this documentation to:

- Find which models are supported and their corresponding templates.
- Understand dataset format specifications and the `dataset_info.json` schema.
- Look up all available configuration parameters with their types, defaults, and valid values.

For detailed information about specific subsystems:
- For model loading and configuration details, see [Model Loading and Configuration](#5).
- For data pipeline implementation, see [Data Pipeline](#4).
- For training configuration in practice, see [Training System](#6).

The reference material is organized into three main sections:
- [Supported Models](#10.1): Complete registry of 100+ supported models with templates and capabilities.
- [Dataset Format Reference](#10.2): Specification of dataset formats and `dataset_info.json` structure.
- [Configuration Parameter Reference](#10.3): Exhaustive parameter listing for all argument types.

---

## Model Registry System

LlamaFactory maintains a centralized registry system for supported models, templates, and multimodal capabilities. The system uses dictionaries and enums defined in `constants.py` to map model names to download sources, templates, and special handling requirements.

### Model Registration Architecture

```mermaid
graph TB
    subgraph "Model Registration (constants.py)"
        RegFunc["register_model_group()"]
        Models["models: dict"]
        Template["template: str"]
        MM["multimodal: bool"]
    end
    
    subgraph "Global Registries"
        SUPPORTED["SUPPORTED_MODELS<br/>OrderedDict"]
        DEFAULT["DEFAULT_TEMPLATE<br/>defaultdict"]
        MULTIMODAL["MULTIMODAL_SUPPORTED_MODELS<br/>set"]
    end
    
    subgraph "Download Sources"
        HF["DownloadSource.DEFAULT<br/>(hf)"]
        MS["DownloadSource.MODELSCOPE<br/>(ms)"]
        OM["DownloadSource.OPENMIND<br/>(om)"]
    end
    
    RegFunc --> Models
    RegFunc --> Template
    RegFunc --> MM
    
    Models --> SUPPORTED
    Template --> DEFAULT
    MM --> MULTIMODAL
    
    SUPPORTED --> HF
    SUPPORTED --> MS
    SUPPORTED --> OM
    
    DEFAULT -.-> TemplateSystem["Template System<br/>(template.py)"]
    MULTIMODAL -.-> MMPlugin["MM Plugin System<br/>(mm_plugin.py)"]
    
    style RegFunc fill:#f9f9f9
    style SUPPORTED fill:#f9f9f9
    style DEFAULT fill:#f9f9f9
    style MULTIMODAL fill:#f9f9f9
```

**Sources:** [src/llamafactory/extras/constants.py:172-186]()

The `register_model_group()` function is the entry point for registering new models. It populates three global registries:

| Registry | Type | Purpose |
|----------|------|---------|
| `SUPPORTED_MODELS` | `OrderedDict[str, dict[DownloadSource, str]]` | Maps model names to download paths for each source [src/llamafactory/extras/constants.py:102-178](). |
| `DEFAULT_TEMPLATE` | `defaultdict[str, str]` | Maps model names to their default chat templates [src/llamafactory/extras/constants.py:39-182](). |
| `MULTIMODAL_SUPPORTED_MODELS` | `set[str]` | Tracks which models support multimodal inputs [src/llamafactory/extras/constants.py:94-185](). |

### Model Name Conventions

Models in the registry follow naming patterns that indicate their type:

- **Base models**: e.g., `BLOOM-560M`, `ChatGLM3-6B-Base` [src/llamafactory/extras/constants.py:203-252]().
- **Chat/Instruct models**: Suffix with `-Chat`, `-Instruct`, `-Distill`, or `-Thinking` (automatically assigned templates if registered with a template) [src/llamafactory/extras/constants.py:179-182]().
- **Multimodal models**: Include vision/audio capabilities (e.g., `Qwen2-VL`, `PaliGemma2`) [src/llamafactory/extras/constants.py:58-92]().

**Sources:** [src/llamafactory/extras/constants.py:172-274]()

---

## Template and Plugin System

Templates define how conversations are formatted for different models, while plugins handle multimodal inputs.

### Template and MMPlugin Integration

```mermaid
graph TD
    subgraph "Data Preparation (template.py)"
        TClass["Template Class"]
        Encode["_encode()"]
        ConvIds["_convert_elements_to_ids()"]
    end

    subgraph "Multimodal Bridge (mm_plugin.py)"
        Plugin["BasePlugin / MMPlugin"]
        MMProc["process_messages()"]
    end

    subgraph "Registry (constants.py)"
        DefTemp["DEFAULT_TEMPLATE"]
        MMModels["MULTIMODAL_SUPPORTED_MODELS"]
    end

    DefTemp --> TClass
    MMModels --> Plugin
    Plugin --> TClass
    TClass --> Encode
    Encode --> MMProc
    MMProc --> ConvIds
```

**Sources:** [src/llamafactory/data/template.py:41-58](), [src/llamafactory/extras/constants.py:172-186]()

### Template Configuration

The `Template` dataclass stores formatting logic for different roles and special tokens:

| Field | Purpose |
|-------|---------|
| `format_user` | Formatter for user messages [src/llamafactory/data/template.py:42](). |
| `format_assistant` | Formatter for assistant responses [src/llamafactory/data/template.py:43](). |
| `thought_words` | Markers for reasoning/thinking content [src/llamafactory/data/template.py:51](). |
| `mm_plugin` | Plugin for handling multimodal data [src/llamafactory/data/template.py:58](). |

**Sources:** [src/llamafactory/data/template.py:41-58]()

---

## Dataset Format Reference

LlamaFactory supports two primary conversation formats, configured via `dataset_info.json`.

### Dataset Registration Schema

The `dataset_info.json` file uses a specific schema to map local or remote data to the internal pipeline.

| Key | Description | Default |
|-----|-------------|---------|
| `file_name` | Local file path [data/README.md:13](). | Required if no URL |
| `formatting` | `alpaca` or `sharegpt` [data/README.md:14](). | `alpaca` |
| `columns` | Mapping for `prompt`, `response`, `images`, etc. [data/README.md:20-34](). | - |
| `ranking` | Boolean for preference datasets (DPO/RM) [data/README.md:15](). | `False` |

**Sources:** [data/README.md:8-44](), [data/README_zh.md:8-44]()

### Supported File Types

The system automatically detects types based on extensions:
- `json`, `jsonl` -> `json`
- `csv` -> `csv`
- `parquet` -> `parquet`
- `arrow` -> `arrow`
- `txt` -> `text`

**Sources:** [src/llamafactory/extras/constants.py:41-48]()

---

## Configuration Parameter Reference

Configuration is managed through typed argument classes.

### Argument Class Architecture

```mermaid
graph TB
    subgraph "Configuration Entities (hparams/)"
        MA["ModelArguments<br/>(model_args.py)"]
        DA["DataArguments<br/>(data_args.py)"]
        FA["FinetuningArguments<br/>(finetuning_args.py)"]
        GA["GeneratingArguments<br/>(generating_args.py)"]
    end

    subgraph "Logic Controllers"
        Parser["HfArgumentParser"]
        Consts["constants.py"]
    end

    Parser --> MA
    Parser --> DA
    Parser --> FA
    Parser --> GA
    
    Consts --> AF["AttentionFunction"]
    Consts --> QM["QuantizationMethod"]
    Consts --> TS["TRAINING_STAGES"]
```

**Sources:** [src/llamafactory/extras/constants.py:108-164](), [src/llamafactory/data/template.py:31-34]()

### Key Constants and Enums

- **Training Stages**: `pt`, `sft`, `rm`, `ppo`, `dpo`, `kto` [src/llamafactory/extras/constants.py:108-115]().
- **Quantization**: `bnb`, `gptq`, `awq`, `aqlm`, `quanto`, `eetq`, `hqq`, `mxfp4`, `fp8` [src/llamafactory/extras/constants.py:151-164]().
- **Attention**: `auto`, `disabled`, `sdpa`, `fa2`, `fa3` [src/llamafactory/extras/constants.py:130-136]().

---

## Navigation

For detailed reference material:
- **[Supported Models](#10.1)**: Comprehensive list of 100+ supported models with their capabilities and templates.
- **[Dataset Format Reference](#10.2)**: Complete specification of `dataset_info.json` format and column mappings.
- **[Configuration Parameter Reference](#10.3)**: Exhaustive listing of all configuration parameters for both v0 and v1 systems.

**Sources:** [README.md:68-82](), [data/README.md:1-5]()

---

