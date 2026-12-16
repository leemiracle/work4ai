<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/FunASR · page 9 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ask_questions.md](.github/ISSUE_TEMPLATE/ask_questions.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/deployment_help.md](.github/ISSUE_TEMPLATE/deployment_help.md)
- [.github/ISSUE_TEMPLATE/error_docs.md](.github/ISSUE_TEMPLATE/error_docs.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Contribution.md](Contribution.md)
- [docs/blog_whisper_vs_funasr_zh.md](docs/blog_whisper_vs_funasr_zh.md)
- [docs/repository_roles.md](docs/repository_roles.md)
- [docs/repository_roles_zh.md](docs/repository_roles_zh.md)
- [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml](examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml)
- [funasr/register.py](funasr/register.py)

</details>



This guide provides technical documentation for developers who want to extend FunASR by adding custom models, datasets, training strategies, or other components. It covers the internal architecture, registration system, and extension points.

For basic usage and training existing models, see [Getting Started](#2). For fine-tuning pre-trained models, see [Training and Fine-tuning](#8). This guide focuses on architectural patterns and extension mechanisms.

## Registration System Architecture

FunASR uses a centralized registration system to manage all pluggable components. The `tables` registry in [funasr/register.py:92]() maintains dictionaries of classes indexed by string identifiers, enabling dynamic component instantiation through configuration files.

### Component Registration Pattern

All extensible components use the `@tables.register()` decorator pattern [funasr/register.py:49-89](). This decorator automatically populates internal dictionaries like `model_classes`, `frontend_classes`, and `dataset_classes` [funasr/register.py:11-24]().

```python
from funasr.register import tables

@tables.register("model_classes", "MyCustomModel")
class CustomModel(nn.Module):
    pass
```

**Registry Categories:**

| Registry Name | Purpose | Example |
|--------------|---------|---------|
| `model_classes` | ASR model architectures | `SenseVoiceSmall`, `Paraformer`, `LLMASR` |
| `frontend_classes` | Feature extractors | `WavFrontend`, `WhisperFrontend` |
| `dataset_classes` | Dataset implementations | `AudioDataset`, `AudioLLMQwenAudioDataset` |
| `tokenizer_classes` | Text processing | `HuggingfaceTokenizer`, `CharTokenizer` |
| `batch_sampler_classes` | Batch sampling strategies | `CustomDistributedBatchSampler` |
| `index_ds_classes` | Index dataset loaders | `IndexDSJsonl` |

For details on the registration internals, see [Model Registration System](#9.1).

**Sources:** [funasr/register.py:7-92](), [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml:9-90]()

## Model Building Pipeline

The following diagram shows how components flow through the registration system to create a model instance, specifically illustrating how `AutoModel` bridges the configuration to the code entities.

**Model Instantiation Flow**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserReq["User Request: 'SenseVoiceSmall'"]
        ConfigYAML["whisper_qwen_linear.yaml: 'model: LLMASR'"]
    end

    subgraph "Code Entity Space"
        AutoModel["AutoModel.__init__()<br/>funasr/auto/auto_model.py"]
        Tables["tables (RegisterTables)<br/>funasr/register.py"]
        BuildModel["AutoModel.build_model()<br/>funasr/auto/auto_model.py"]
        
        subgraph "Registry Tables"
            MClasses["tables.model_classes"]
            EClasses["tables.encoder_classes"]
            FClasses["tables.frontend_classes"]
            DClasses["tables.dataset_classes"]
        end

        LoadWeights["load_pretrained_model()<br/>funasr/train_utils/load_pretrained_model.py"]
    end

    UserReq --> AutoModel
    ConfigYAML --> BuildModel
    AutoModel --> BuildModel
    BuildModel --> Tables
    Tables --> MClasses
    Tables --> EClasses
    Tables --> FClasses
    Tables --> DClasses
    
    MClasses -.-> ModelInstance["Model Instance"]
    LoadWeights --> ModelInstance
```

**Key Steps:**
1. **Resolution**: `AutoModel.build_model()` looks up the class in `tables.model_classes` using the string key from the configuration file [funasr/register.py:49-89]().
2. **Component Mapping**: The configuration file (e.g., `.yaml`) defines which registered classes to use for sub-components like the `audio_encoder`, `frontend`, and `tokenizer` [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml:9-90]().
3. **Weight Loading**: The system uses hub mappings (ModelScope/HuggingFace) to fetch and load weights into the instantiated model [docs/repository_roles.md:23-26]().

**Sources:** [funasr/register.py:49-89](), [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml:9-90](), [docs/repository_roles.md:23-26]()

## Adding Custom Models

To add a new architecture, you must register the class and implement the required interface.

### Model Interface Contract
All models must follow this interface to be compatible with the `Trainer` and `AutoModel` pipelines:

*   **Registration**: Use `@tables.register("model_classes", "ModelName")` [funasr/register.py:49]().
*   **Forward Pass**: The `forward()` method must handle keyword arguments and return training metrics.
*   **Configuration**: Models are driven by a `.yaml` that specifies sub-components (e.g., `encoder`, `decoder`, `llm`) that are also registered in `tables` [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml:9-38]().

### Example: LLMASR Configuration
The `LLMASR` model configuration demonstrates how components like `WhisperFrontend`, `HuggingfaceTokenizer`, and `AudioLLMQwenAudioDataset` are linked via the registry [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml:9-90]().

For a step-by-step guide, see [Adding Custom Models](#9.2).

**Sources:** [funasr/register.py:49-89](), [examples/industrial_data_pretraining/llm_asr/conf/whisper_qwen_linear.yaml:9-90]()

## Storage and File Utilities

FunASR provides an abstraction layer for file access, allowing the toolkit to read from local paths, HTTP URLs, or OSS (Object Storage Service). This abstraction ensures that models can be loaded seamlessly from different hubs like ModelScope or HuggingFace [docs/repository_roles.md:23-26]().

For details on the storage backend, see [Storage and File Utilities](#9.3).

**Sources:** [docs/repository_roles.md:23-26]()

## Testing Infrastructure

FunASR includes infrastructure for verifying model integrity and pipeline performance. Developers can use `tables.print()` to debug the registry state and ensure their custom components are correctly loaded [funasr/register.py:26-47]().

Before submitting contributions, developers should run `python -m compileall` to check for syntax errors across the toolkit [CONTRIBUTING.md:50-52]().

For details on running tests, see [Testing Infrastructure](#9.4).

**Sources:** [funasr/register.py:26-47](), [CONTRIBUTING.md:50-52]()

## Text Processing (ITN/TN)

FunASR integrates the `FunTextProcessing` sub-library to provide multilingual Inverse Text Normalization (ITN) and Text Normalization (TN). This is a critical part of the post-processing pipeline for production-ready ASR [docs/repository_roles.md:23]().

For details, see [FunTextProcessing (ITN/TN)](#9.5).

**Sources:** [docs/repository_roles.md:23]()

## Developer Utilities

### Registry Inspection
Developers can inspect all registered components and their source code locations using the `tables.print()` method. This is useful for identifying naming conflicts or verifying registration [funasr/register.py:26-47]().

```python
from funasr.register import tables
tables.print("model") # Prints all registered model classes and their file paths
```

**Registry Debugging Flow**
```mermaid
graph LR
    subgraph "Registry System"
        Reg["RegisterTables<br/>funasr/register.py"]
        Meta["registry_meta<br/>(key, class, location)"]
        Print["tables.print()"]
    end

    subgraph "Developer Tools"
        Inspect["inspect.getfile()"]
        Source["inspect.getsourcelines()"]
    end

    Reg --> Meta
    Meta --> Print
    Inspect --> Meta
    Source --> Meta
```

**Sources:** [funasr/register.py:26-87]()

---

