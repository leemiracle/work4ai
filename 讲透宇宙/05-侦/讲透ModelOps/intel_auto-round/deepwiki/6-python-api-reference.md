<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 6 Python API Reference · fetched 2026-11-28 -->

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [auto_round/autoround.py](auto_round/autoround.py)
- [auto_round/compressors/__init__.py](auto_round/compressors/__init__.py)
- [auto_round/version.py](auto_round/version.py)
- [auto_round_extension/ark/auto_round_kernel/version.py](auto_round_extension/ark/auto_round_kernel/version.py)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides an overview of AutoRound's Python API architecture and organization. It describes the core classes, factory pattern, and configuration system that enable programmatic quantization of models.

**Scope**: This page covers the high-level API structure and design patterns. For detailed documentation of specific classes, methods, and parameters, see:
- [AutoRound Class](#6.1) — Main entry point and factory pattern.
- [Configuration Classes](#6.2) — Specialized configuration objects for tuning, schemes, and model types.
- [Compressor Classes](#6.3) — Specialized quantization implementations.

For command-line usage, see [Command Line Interface](#5).

---

## API Architecture

The AutoRound Python API is built on a **factory pattern** that dynamically dispatches to specialized compressor implementations based on model type. The primary entry point is the `AutoRound` class, which inspects the model and returns the appropriate compressor instance.

### Factory Pattern and Dynamic Dispatch

The `AutoRound` class uses the `__new__` method to intercept instantiation and return a specialized compressor subclass. In the new architecture, it utilizes a model-type registry and mixin system to wire the correct behavior.

**System Mapping: Natural Language to Code Entities**

```mermaid
graph TB
    User["User Code"]
    Factory["AutoRound.__new__()<br/>[auto_round/autoround.py:207]"]
    
    subgraph "Model Type Detection"
        ResolveType["detect_model_type()<br/>[auto_round/utils/model.py:141]"]
        CheckAdam["enable_adam flag<br/>[auto_round/autoround.py:228]"]
    end
    
    subgraph "Class Resolution"
        GetCompClass["_get_compressor_class()<br/>[auto_round/autoround.py:50]"]
        MixinRegistry["_COMPRESSOR_REGISTRY<br/>[auto_round/autoround.py:47]"]
    end
    
    subgraph "Compressor Components"
        BaseComp["BaseOrchestrator<br/>[auto_round/compressors/base.py:165]"]
        MLLMMixin["MLLMMixin<br/>[auto_round/compressors/mllm_mixin.py]"]
        DiffMixin["DiffusionMixin<br/>[auto_round/compressors/diffusion_mixin.py]"]
    end
    
    User --> Factory
    Factory --> ResolveType
    ResolveType --> GetCompClass
    GetCompClass --> MixinRegistry
    
    MixinRegistry -->|"mllm"| MLLMMixin
    MixinRegistry -->|"diffusion"| DiffMixin
    MLLMMixin --> BaseComp
    DiffMixin --> BaseComp
    
    BaseComp -->|"Instance"| User
```

**Sources**: [auto_round/autoround.py:47-75](), [auto_round/autoround.py:139-285](), [auto_round/utils/model.py:141-163]()

The factory method `AutoRound.__new__` performs the following steps:
1. **Model Type Detection**: Uses `detect_model_type` to determine if the model is multimodal (MLLM), diffusion, or text-only (LLM) [auto_round/utils/model.py:141-163]().
2. **Compressor Selection**: Selects a base class (e.g., `CompressionOrchestrator` or `AdamCompressor`) based on the `enable_adam` flag [auto_round/autoround.py:228-241]().
3. **Mixin Application**: Calls `_get_compressor_class` to prepend the correct model-type Mixin (like `MLLMMixin`) to the base class [auto_round/autoround.py:50-75]().
4. **Validation**: Eagerly validates the quantization scheme before instantiation [auto_round/autoround.py:78-100]().

### Class Hierarchy

AutoRound leverages multiple inheritance to combine core logic with specialized model handlers.

**Code Entity Space: Inheritance Diagram**

```mermaid
graph BT
    subgraph "Mixins"
        MLLMMixin["MLLMMixin<br/>[auto_round/compressors/mllm_mixin.py]"]
        DiffMixin["DiffusionMixin<br/>[auto_round/compressors/diffusion_mixin.py]"]
    end

    subgraph "Core Orchestrators"
        BaseOrch["BaseOrchestrator<br/>[auto_round/compressors/base.py:165]"]
        AdamComp["AdamCompressor<br/>[auto_round/compressors/adam.py]"]
    end

    BaseOrch -.-> AdamComp
    
    DynamicLLM["LLMOrchestrator<br/>(Standard LLM)"]
    DynamicMLLM["MLLMOrchestrator<br/>(VLM/Audio)"]
    DynamicDiff["DiffusionOrchestrator<br/>(Stable Diffusion)"]

    DynamicLLM --> BaseOrch
    DynamicMLLM --> MLLMMixin
    DynamicMLLM --> BaseOrch
    DynamicDiff --> DiffMixin
    DynamicDiff --> BaseOrch
```

**Sources**: [auto_round/autoround.py:50-75](), [auto_round/compressors/base.py:165-185]()

**Key Components**:
- `BaseOrchestrator`: The primary engine for the quantization workflow, handling calibration, block-wise tuning, and device management [auto_round/compressors/base.py:165]().
- `MLLMMixin`: Injected for vision-language models like LLaVA or Qwen2-VL [auto_round/compressors/mllm_mixin.py]().
- `DiffusionMixin`: Injected for image/video generation models [auto_round/compressors/diffusion_mixin.py]().
- `AdamCompressor`: A variant of the orchestrator that uses the Adam optimizer instead of SignSGD [auto_round/autoround.py:228-232]().

---

## Configuration System

AutoRound uses a structured configuration system centered around the `QuantizationScheme` and specialized dataclasses for serialization.

### Configuration Classes

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `QuantizationScheme` | Defines the quantization parameters for weights and activations [auto_round/schemes.py:48](). | `bits`, `group_size`, `sym`, `data_type`, `act_bits`, `act_dynamic` |
| `AutoScheme` | API for mixed-precision quantization and adaptive bit allocation [auto_round/auto_scheme/gen_auto_scheme.py](). | `options`, `delta_loss_scoring` |
| `SerializedCompressorConfig` | Dataclass used for serializing compressor state to disk [auto_round/compressors/base.py:85](). | `bits`, `iters`, `lr`, `quant_block_list`, `rotation_configs` |

**Sources**: [auto_round/compressors/base.py:84-121](), [auto_round/schemes.py:48-61](), [auto_round/autoround.py:144-157]()

---

## Core API Workflow

The typical quantization workflow orchestrated by the compressor instance follows a block-by-block processing strategy.

```mermaid
graph TB
    Init["ar = AutoRound(model, ...)<br/>Initialization"]
    
    subgraph "Quantization Loop"
        LoadData["Load calibration dataset"]
        Calib["calib()<br/>Cache block inputs"]
        
        subgraph "Per-Block Processing"
            WrapLayers["WrapperLinear conversion"]
            Tune["Tuning loop<br/>Sign-gradient descent"]
            Unwrap["Apply best parameters"]
        end
    end
    
    subgraph "Export Workflow"
        ResolveFormat["resolve_formats()<br/>[auto_round/export/formats.py]"]
        Pack["Pack layers<br/>QuantLinear conversion"]
        Serialize["Save to disk<br/>safetensors + config"]
    end
    
    Init --> LoadData
    LoadData --> Calib
    Calib --> WrapLayers
    WrapLayers --> Tune
    Tune --> Unwrap
    Unwrap --> WrapLayers
    Unwrap --> ResolveFormat
    ResolveFormat --> Pack
    Pack --> Serialize
```

**Sources**: [auto_round/compressors/base.py:165-200](), [auto_round/autoround.py:139-285]()

---

## Quick Start Examples

### Basic Quantization

```python
from auto_round import AutoRound

# Minimal example - factory pattern selects the correct Orchestrator
ar = AutoRound(
    model="facebook/opt-125m",
    scheme="W4A16",
    nsamples=128,
    iters=200
)

ar.quantize_and_save(output_dir="./quantized_model", format="auto_round")
```

**Sources**: [auto_round/autoround.py:139-250](), [README.md:27-31]()

### Advanced Configuration

```python
from auto_round import AutoRound
from auto_round.schemes import QuantizationScheme

# Use explicit scheme object for fine-grained control
scheme = QuantizationScheme(bits=4, group_size=128, sym=True, data_type="int")

ar = AutoRound(
    model="meta-llama/Llama-2-7b-hf",
    scheme=scheme,
    iters=1000,
    enable_alg_ext=True # Enable SignRoundV2 features
)
```

**Sources**: [auto_round/schemes.py:48-61](), [auto_round/autoround.py:220-245]()

---

## Method Overview

### Primary Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `AutoRound.__new__()` | Factory method - creates appropriate compressor subclass [auto_round/autoround.py:207](). | Compressor instance |
| `quantize()` | Performs the quantization and tuning process. | None |
| `quantize_and_save()` | Helper to quantize and immediately export to disk. | `(model, folders)` tuple |
| `save_quantized()` | Saves an already-quantized model to specified formats. | Packed model |

**Sources**: [auto_round/autoround.py:207-285](), [auto_round/compressors/base.py:165-200]()

---

## Relationship to Subcomponents

The API documentation is organized as follows:

| Page | Content |
|------|---------|
| [AutoRound Class](#6.1) | Detailed `AutoRound.__new__()` factory pattern, `quantize_and_save()` method, and parameter reference. |
| [Configuration Classes](#6.2) | `QuantizationScheme`, `AutoScheme`, and serialization config details. |
| [Compressor Classes](#6.3) | `BaseOrchestrator`, Mixins, and specialized handlers for MLLM/Diffusion. |

---

## Deprecated Symbols

The following symbols are deprecated in favor of the unified `AutoRound` entry point:

- `AutoRoundLLM`: Use `AutoRound()` instead.
- `AutoRoundAdam`: Use `AutoRound(enable_adam=True)` instead.
- `AutoRoundMLLM`: Use `AutoRound()` (type detection is automatic).
- `AutoRoundDiffusion`: Use `AutoRound()` (type detection is automatic).

**Sources**: [auto_round/autoround.py:21-21]()

---

