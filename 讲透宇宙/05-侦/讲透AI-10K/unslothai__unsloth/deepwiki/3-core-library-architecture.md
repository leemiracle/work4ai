<!-- source: DeepWiki mcp.deepwiki.com · repo unslothai/unsloth · page 3 Core Library Architecture · fetched 2026-11-19 -->

# Core Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/version-compat-ci.yml](.github/workflows/version-compat-ci.yml)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [tests/python/test_construct_chat_template_validation.py](tests/python/test_construct_chat_template_validation.py)
- [tests/test_grpo_is_metrics_mask.py](tests/test_grpo_is_metrics_mask.py)
- [tests/test_trl_cap_sites.py](tests/test_trl_cap_sites.py)
- [tests/version_compat/test_orpo_cpo_long_rows.py](tests/version_compat/test_orpo_cpo_long_rows.py)
- [tests/version_compat/test_trl_grpo_fake_run.py](tests/version_compat/test_trl_grpo_fake_run.py)
- [unsloth/__init__.py](unsloth/__init__.py)
- [unsloth/chat_templates.py](unsloth/chat_templates.py)
- [unsloth/models/_utils.py](unsloth/models/_utils.py)
- [unsloth/models/cohere.py](unsloth/models/cohere.py)
- [unsloth/models/falcon_h1.py](unsloth/models/falcon_h1.py)
- [unsloth/models/gemma.py](unsloth/models/gemma.py)
- [unsloth/models/gemma2.py](unsloth/models/gemma2.py)
- [unsloth/models/granite.py](unsloth/models/granite.py)
- [unsloth/models/llama.py](unsloth/models/llama.py)
- [unsloth/models/loader.py](unsloth/models/loader.py)
- [unsloth/models/loader_utils.py](unsloth/models/loader_utils.py)
- [unsloth/models/mapper.py](unsloth/models/mapper.py)
- [unsloth/models/mistral.py](unsloth/models/mistral.py)
- [unsloth/models/qwen2.py](unsloth/models/qwen2.py)
- [unsloth/models/qwen3.py](unsloth/models/qwen3.py)
- [unsloth/models/qwen3_moe.py](unsloth/models/qwen3_moe.py)
- [unsloth/models/rl.py](unsloth/models/rl.py)
- [unsloth/models/rl_replacements.py](unsloth/models/rl_replacements.py)
- [unsloth/models/vision.py](unsloth/models/vision.py)
- [unsloth/save.py](unsloth/save.py)
- [unsloth/tokenizer_utils.py](unsloth/tokenizer_utils.py)

</details>



This page documents the internal architecture of Unsloth's core library (Apache 2.0 licensed), focusing on the patching system, initialization mechanisms, model loading pipeline, and runtime optimization strategies. This is a parent page; for deep technical details, see the child pages linked throughout. For model-specific implementation details, see [Model Architecture Support](#4). For custom kernel implementations and speed optimizations, see [Performance Optimizations](#5).

## Architecture Overview

Unsloth’s core library employs a layered runtime patching architecture that enables high-performance and flexible support for diverse model families while maintaining compatibility with HuggingFace Transformers and PEFT adapters. The core system coordinates across import initialization, model loading, dynamic patching, and specialized model execution layers.

```mermaid
graph TB
    subgraph "Layer 1: Import-Time System"
        A1["unsloth/__init__.py<br/>Import context setup"]
        A2["unsloth/import_fixes.py<br/>Pre-import environment patches"]
        A3["unsloth/device_type.py<br/>Device detection & config"]
    end
    
    subgraph "Layer 2: Model Loading"
        B1["unsloth/models/loader.py<br/>FastLanguageModel entry point"]
        B2["unsloth/models/vision.py<br/>FastBaseModel for VLMs"]
        B3["unsloth/models/mapper.py<br/>INT_TO_FLOAT_MAPPER & registry"]
        B4["unsloth/models/loader_utils.py<br/>Auxiliary loading helpers"]
    end
    
    subgraph "Layer 3: Patching Engine"
        C1["unsloth/models/_utils.py<br/>Core patching & utility functions"]
        C2["pre_patch() & post_patch()<br/>Forward method replacements & fixes"]
        C3["unsloth/utils/attention_dispatch.py<br/>Attention backend selection"]
    end
    
    subgraph "Layer 4: Model Implementations"
        D1["unsloth/models/llama.py<br/>FastLlamaModel & optimized layers"]
        D2["unsloth/models/gemma.py<br/>FastGemmaModel family"]
        D3["unsloth/models/qwen3.py<br/>FastQwen3Model"]
        D4["Other model files<br/>(mistral.py, cohere.py, falcon_h1.py, etc.)"]
    end
    
    A1 --> A2
    A2 --> A3
    A3 --> B1

    B1 --> B3
    B1 --> B4
    B1 --> C1

    C1 --> C2
    C2 --> C3

    B1 --> D1
    B1 --> D2
    B1 --> D3
    B1 --> D4
```

Sources: [unsloth/__init__.py:15-186](), [unsloth/models/_utils.py:1-205](), [unsloth/models/loader.py:1-171](), [unsloth/models/vision.py:1-156](), [unsloth/models/mapper.py:1-207]()

---

## 3.1. System Initialization and Patching

Unsloth enforces a carefully controlled import sequence to guarantee early environment setup, patching, and compatibility fixes **before** core ML libraries such as `transformers` and `peft` are loaded. This subsystem handles device detection (`_gpu_init`), import-time patching (`import_fixes.py`), drift shims, environment variable overrides (disabling TensorFlow and Flax), warnings filters, and platform-specific console adjustments (such as Windows UTF-8 safety and Apple Silicon Metal timeout configuration).

For comprehensive technical details, see [System Initialization and Patching](#3.1).

Sources: [unsloth/__init__.py:15-186](), [unsloth/import_fixes.py:1-117]()

---

## 3.2. Model Loading Pipeline

The core API for loading language models is `FastLanguageModel.from_pretrained()`, which orchestrates the complete instantiation pipeline. This pipeline handles model class resolution, quantization routing (such as BitsAndBytes 4-bit, unsloth-bnb-4bit, FP8, and TorchAO), device map construction, and the sequential execution of pre-load and post-load patching mechanisms that replace forward passes and prepare tokenizers.

For comprehensive technical details, see [Model Loading Pipeline](#3.2).

Sources: [unsloth/models/loader.py:70-173](), [unsloth/models/_utils.py:50-130]()

---

## 3.3. Model Registry and Name Resolution

Unsloth maintains centralized mappings and registries to canonicalize model names, route pre-quantized model identifiers back to their original float baselines via `INT_TO_FLOAT_MAPPER` [unsloth/models/mapper.py:13-207](), and manage metadata structures (`ModelMeta`/`ModelInfo`). This ensures that user-supplied HuggingFace repository names correctly map to optimized internal model classes and supported quantization configs.

For comprehensive technical details, see [Model Registry and Name Resolution](#3.3).

Sources: [unsloth/models/mapper.py:1-207](), [unsloth/models/loader.py:1-100]()

---

## 3.4. Transformers Version Management

To support rapid evolution in the HuggingFace ecosystem, Unsloth dynamically detects installed library versions (`transformers` 4.x vs 5.x) and routes execution paths accordingly. This subsystem manages feature gates (`SUPPORTS_FOURBIT`, `SUPPORTS_GEMMA4`, etc.) [unsloth/models/loader.py:113-124](), handles version-specific rope inverse frequency fixes [unsloth/models/loader.py:172-173](), configures subprocess environments, and powers version-compatibility test suites.

For comprehensive technical details, see [Transformers Version Management](#3.4).

Sources: [unsloth/models/loader.py:34-124]()

---

## Core Components Summary

| Component               | Location                           | Purpose                                           |
|-------------------------|----------------------------------|--------------------------------------------------|
| **FastLanguageModel**   | `unsloth/models/loader.py`        | Main API for loading and managing LLM models     |
| **FastVisionModel**     | `unsloth/models/vision.py`        | Visual Language Models (VLMs) support             |
| **Patching System**     | `unsloth/models/_utils.py`        | Runtime transformers and PEFT patching engine     |
| **Model Registry**      | `unsloth/models/mapper.py`        | Model name canonicalization & quantized mappings |
| **Attention Dispatch**  | `unsloth/utils/attention_dispatch.py` | Dynamic attention backend selection             |
| **Device Abstraction**  | `unsloth/device_type.py`           | Multi-backend device detection & management      |

Sources: [unsloth/__init__.py:15-186](), [unsloth/models/_utils.py:1-205](), [unsloth/models/loader.py:1-171](), [unsloth/models/vision.py:1-156](), [unsloth/models/mapper.py:1-207]()

---

## Related Child Pages

- [System Initialization and Patching](#3.1) — Import-time patching, `_gpu_init`, import fixes drift shims, device_type detection, environment setup and warnings filters.
- [Model Loading Pipeline](#3.2) — `FastLanguageModel.from_pretrained` flow, quantization routing, device maps, pre/post-patch mechanisms.
- [Model Registry and Name Resolution](#3.3) — `INT_TO_FLOAT_MAPPER`, model name canonicalization, pre-quantized model management, ModelMeta/ModelInfo registry.
- [Transformers Version Management](#3.4) — transformers 4.x vs 5.x switching, model detection, subprocess environment activation, version-compat tests.

Sources: [unsloth/__init__.py:1-166](), [unsloth/import_fixes.py:1-117](), [unsloth/models/_utils.py:1-205](), [unsloth/models/loader.py:1-171](), [unsloth/models/mapper.py:1-207]()

---

