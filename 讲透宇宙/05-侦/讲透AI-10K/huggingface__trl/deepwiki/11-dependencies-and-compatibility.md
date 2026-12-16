<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 11 Dependencies and Compatibility · fetched 2026-11-19 -->

# Dependencies and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/vllm_integration.md](docs/source/vllm_integration.md)
- [pyproject.toml](pyproject.toml)
- [tests/testing_utils.py](tests/testing_utils.py)
- [trl/_compat.py](trl/_compat.py)
- [trl/import_utils.py](trl/import_utils.py)

</details>



This document describes TRL's dependency management system, including mandatory core requirements, Python version specifications, optional dependency groups, and the runtime compatibility patching system. 

For detailed information on optional feature flags, import guards, and `pyproject.toml` extras, see [Optional Dependencies and Feature Flags](#11.1). For details on version compatibility shims, module lazy loading, and ecosystem integrations, see [Compatibility Patches and Ecosystem Integration](#11.2).

## Dependency Architecture Overview

TRL employs a tiered dependency architecture consisting of a lightweight set of mandatory core packages, a collection of runtime feature availability checkers, and a set of compatibility patches applied at import time to resolve third-party version discrepancies.

```mermaid
graph TB
    subgraph "TRL Library"
        Core["Core TRL Trainers<br/>SFT, DPO, GRPO, RLOO"]
        ImportUtils["trl/import_utils.py<br/>Package Detection"]
        Compat["trl/_compat.py<br/>Compatibility Patches"]
    end
    
    subgraph "Mandatory Dependencies"
        Transformers["transformers>=4.56.2"]
        Torch["torch>=2.6.0"]
        Accelerate["accelerate>=1.11.0"]
        Datasets["datasets>=4.7.0"]
    end
    
    subgraph "Optional Ecosystem Extensions"
        VLLM["vllm>=0.22.0,<0.33.0"]
        DeepSpeed["deepspeed>=0.18.6"]
        PEFT["peft>=0.17.0"]
        Liger["liger-kernel>=0.8.2"]
    end
    
    Core --> Transformers
    Core --> Torch
    Core --> Accelerate
    Core --> Datasets
    
    Core --> ImportUtils
    ImportUtils -.checks.-> VLLM
    ImportUtils -.checks.-> DeepSpeed
    ImportUtils -.checks.-> PEFT
    ImportUtils -.checks.-> Liger
    
    Core --> Compat
    Compat -.patches.-> Transformers
    Compat -.patches.-> PEFT
    Compat -.patches.-> VLLM
```

**Sources:** [pyproject.toml:29-43](), [trl/import_utils.py:1-136](), [trl/_compat.py:1-138]()

## Core Dependencies and Python Requirements

TRL requires Python `&gt;=3.11` as defined in [pyproject.toml:29](). The core package dependencies required for basic functionality are specified in [pyproject.toml:30-43]():

| Package | Version Requirement | Purpose |
|---------|-------------------|---------|
| `torch` | `>=2.6.0` | PyTorch accelerator support and FSDP2 APIs |
| `transformers` | `>=4.56.2` | Model architectures, tokenizers, and configuration base classes |
| `accelerate` | `>=1.11.0` | Distributed training management |
| `datasets` | `>=4.7.0` | Data loading and on-mixed-types JSON processing |
| `huggingface_hub` | `>=0.34.0` | Model and dataset repository utilities |
| `packaging` | `>20.0` | Version constraint parsing |
| `pandas` | `>=2.1.1` | DataFrame data manipulation |
| `pyarrow` | `>=21.0.0` | Efficient table storage |
| `pyyaml` | `>=6.0.1` | Configuration parsing |
| `psutil` | `>=5.9.4` | System resource monitoring |

**Sources:** [pyproject.toml:29-43]()

## Optional Dependencies and Feature Flags

TRL provides modular optional dependency groups via `pyproject.toml` extras, which can be installed according to the specific features required (e.g., `pip install trl[vllm,peft,deepspeed]`). 

Runtime import guards and availability checkers in `trl/import_utils.py` detect these dependencies dynamically, allowing graceful feature degradation when optional libraries are missing.

For a comprehensive catalog of optional dependency groups (`vllm`, `peft`, `deepspeed`, `liger`, `quantization`, `vlm`, `math_verify`, `harbor`, `openreward`), package version thresholds, and implementation details of import guards like `is_vllm_available()` and `is_deepspeed_available()`, see [Optional Dependencies and Feature Flags](#11.1).

**Sources:** [pyproject.toml:52-130](), [trl/import_utils.py:60-120]()

## Compatibility Patching System

Due to rapid iteration cycles across the Hugging Face ecosystem (such as `transformers`, `peft`, and `vllm`), version mismatches can occasionally occur. TRL includes an automatic compatibility patching module (`trl/_compat.py`) that executes upon import to bridge these gaps.

Key tasks handled by the compatibility layer include:
- Normalizing vLLM logging verbosity (`_patch_vllm_logging()`) [trl/_compat.py:82-88]().
- Resolving `HybridCache` import structure issues between `transformers` v5 and earlier versions of `peft` (`_patch_transformers_hybrid_cache()`) [trl/_compat.py:90-132]().

For detailed mechanics on proxy patching, `_LazyModule` structure manipulation, and third-party integrations, see [Compatibility Patches and Ecosystem Integration](#11.2).

**Sources:** [trl/_compat.py:1-138]()

---

