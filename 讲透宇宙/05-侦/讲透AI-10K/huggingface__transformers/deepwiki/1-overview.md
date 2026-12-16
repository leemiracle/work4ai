<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/transformers · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



## Purpose and scope

Transformers is a model-definition framework for machine learning across text, computer vision, audio, video, and multimodal tasks. It supports both inference and training, and is designed to provide model definitions that can be agreed upon and reused across the broader machine-learning ecosystem [README.md:70-80](). This page introduces the library’s purpose and major subsystems; use the linked child pages for installation, design details, and documentation conventions.

Sources: [README.md:70-80]()

## Design Philosophy

Transformers centralizes model definitions so they can be seamlessly integrated into training frameworks, inference engines, and adjacent modeling libraries [README.md:73-80](). Its public namespace exposes subsystem APIs—including generation, pipelines, preprocessing, and training utilities—through a deferred import structure [src/transformers/__init__.py:15-19](), [src/transformers/__init__.py:61-99](), [src/transformers/__init__.py:117-179]().

The repository organizes model implementations under `src/transformers/models/`, with model modules included through generated package exports [src/transformers/models/__init__.py:1-5](), [src/transformers/models/__init__.py:20-43](). For details on the single-file-per-model approach, composition, and v5 migration, see [Design Philosophy & V5 Migration Guide](#1.2).

Sources: [README.md:73-80](), [src/transformers/__init__.py:15-19](), [src/transformers/__init__.py:61-99](), [src/transformers/__init__.py:117-179](), [src/transformers/models/__init__.py:1-5](), [src/transformers/models/__init__.py:20-43]()

## Key Subsystems Overview

The library combines model architectures and configuration with automatic class resolution, input processing, generation, pipelines, and training-related APIs. The package import structure lists public names for these areas, while model and tokenizer auto mappings connect model types to concrete implementations [src/transformers/__init__.py:61-99](), [src/transformers/__init__.py:117-185](), [src/transformers/models/auto/modeling_auto.py:41-50](), [src/transformers/models/auto/tokenization_auto.py:63-78]().

| Subsystem | Role at a glance |
|---|---|
| Model architectures | Model families are organized in `src/transformers/models/`; the generated model package exports their modules [src/transformers/models/__init__.py:1-5](), [src/transformers/models/__init__.py:20-43](). |
| Auto factories | Mappings associate model types with model, configuration, and tokenizer classes [src/transformers/models/auto/modeling_auto.py:41-50](), [src/transformers/models/auto/configuration_auto.py:34-48](), [src/transformers/models/auto/tokenization_auto.py:63-78](). |
| Input processing | The public API includes tokenizer, feature-extraction, and processor-related names [src/transformers/__init__.py:86-88](), [src/transformers/__init__.py:150-170](). |
| Generation and pipelines | Generation configuration and streamers, plus task-oriented pipeline APIs, are part of the public import structure [src/transformers/__init__.py:89-98](), [src/transformers/__init__.py:117-149](). |
| Training | The public API includes callback and training utility names [src/transformers/__init__.py:171-185](). |

Sources: [src/transformers/__init__.py:61-99](), [src/transformers/__init__.py:117-185](), [src/transformers/models/__init__.py:1-5](), [src/transformers/models/__init__.py:20-43](), [src/transformers/models/auto/modeling_auto.py:41-50](), [src/transformers/models/auto/configuration_auto.py:34-48](), [src/transformers/models/auto/tokenization_auto.py:63-78]()

## System Architecture: Bridging Concepts with Code Entities

### Model selection and input-processing map

This high-level map connects common library concepts to named mapping structures and package APIs. Auto mappings associate model types with implementation names; the top-level package exposes pipeline, processor, and generation APIs [src/transformers/models/auto/modeling_auto.py:41-50](), [src/transformers/models/auto/tokenization_auto.py:63-78](), [src/transformers/__init__.py:89-98](), [src/transformers/__init__.py:117-157]().

**Diagram: From model type to public APIs**

```mermaid
graph TD
    Concept["Select model and prepare inputs"] --> Config["CONFIG_MAPPING_NAMES"]
    Concept --> Model["MODEL_MAPPING_NAMES"]
    Concept --> Tokenizer["TOKENIZER_MAPPING_NAMES"]
    Model --> Architecture["src/transformers/models/"]
    Tokenizer --> Input["PreTrainedTokenizerBase and BatchEncoding"]
    Input --> Processor["ProcessorMixin"]
    Architecture --> Pipeline["pipeline and Pipeline"]
    Processor --> Pipeline
    Pipeline --> Generation["GenerationConfig and streamers"]
```

Sources: [src/transformers/models/auto/modeling_auto.py:41-50](), [src/transformers/models/auto/tokenization_auto.py:63-78](), [src/transformers/models/auto/configuration_auto.py:34-48](), [src/transformers/__init__.py:89-98](), [src/transformers/__init__.py:117-157](), [src/transformers/__init__.py:160-168]()

### Natural language concepts and repository entities

This second map provides repository search terms for major concepts. For example, model-family names appear in auto mappings, while `pipeline`, `GenerationConfig`, and `TrainerCallback` are among the public package exports [src/transformers/models/auto/modeling_auto.py:41-50](), [src/transformers/__init__.py:89-98](), [src/transformers/__init__.py:117-149](), [src/transformers/__init__.py:171-179]().

**Diagram: Concepts mapped to code names**

```mermaid
graph LR
    Models["Model architectures"] --> Mapping["MODEL_MAPPING_NAMES"]
    Mapping --> Example["albert to AlbertModel"]
    Example --> ModelPackage["src/transformers/models/"]
    Input["Text input"] --> TokenMap["TOKENIZER_MAPPING_NAMES"]
    TokenMap --> TokenBase["PreTrainedTokenizerBase"]
    Multimodal["Multimodal input"] --> ProcessorMixin["ProcessorMixin"]
    Inference["Task inference"] --> Pipeline["pipeline and Pipeline"]
    Generation["Text generation"] --> GenerationConfig["GenerationConfig"]
    Training["Training utilities"] --> Callback["TrainerCallback"]
```

Sources: [src/transformers/models/auto/modeling_auto.py:41-50](), [src/transformers/models/auto/tokenization_auto.py:63-78](), [src/transformers/__init__.py:89-98](), [src/transformers/__init__.py:117-157](), [src/transformers/__init__.py:160-168](), [src/transformers/__init__.py:171-179]()

## Exploration Guide to Child Pages

Use these child pages for practical entry points and background:

- **[Getting Started & Installation](#1.1)**: Installation, dependency extras, and a first inference using a pipeline. Covers `setup.py`, `pyproject.toml`, and `dependency_versions_table`.
- **[Design Philosophy & V5 Migration Guide](#1.2)**: Single-file-per-model philosophy, composition over abstraction, TensorFlow/JAX removal in v5, and the new weight-loading API.
- **[Documentation Structure & Translations](#1.3)**: Documentation organization, per-language `_toctree.yml` files, model documentation conventions, translations, and documentation build workflows.

The English documentation tree groups material into areas such as getting started, base classes, inference, and training [docs/source/en/_toctree.yml:1-8](), [docs/source/en/_toctree.yml:76-102](), [docs/source/en/_toctree.yml:179-202](). The repository README also links translated README files [README.md:37-59]().

Sources: [docs/source/en/_toctree.yml:1-8](), [docs/source/en/_toctree.yml:76-102](), [docs/source/en/_toctree.yml:179-202](), [README.md:37-59]()

---

