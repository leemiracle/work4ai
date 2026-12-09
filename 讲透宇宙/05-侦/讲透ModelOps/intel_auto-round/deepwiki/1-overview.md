<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [auto_round/__init__.py](auto_round/__init__.py)
- [auto_round/autoround.py](auto_round/autoround.py)
- [auto_round/version.py](auto_round/version.py)
- [auto_round_extension/ark/auto_round_kernel/version.py](auto_round_extension/ark/auto_round_kernel/version.py)
- [docs/publication_list.md](docs/publication_list.md)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This wiki documents AutoRound, an advanced post-training quantization (PTQ) framework for Large Language Models (LLMs), Vision-Language Models (VLMs), and Diffusion Models [README.md:36-39](). AutoRound achieves high accuracy at ultra-low bit widths (2–4 bits) with minimal tuning overhead by leveraging **sign-gradient descent** optimization (SignRoundV1 and SignRoundV2) [README.md:36-39]().

For installation instructions, see [Installation and Setup](). For practical usage examples, see [Getting Started](). For detailed API documentation, see [Python API Reference]().

Sources: `[README.md:36-39]()`, `[auto_round/version.py:14-17]()`

## What is AutoRound?

AutoRound is a modular quantization toolkit designed to reduce memory footprints and computational requirements by converting high-precision weights (FP32/BF16) to lower bit-widths (2–8 bits) with minimal accuracy degradation [README.md:36-40](). It bridges the gap between fast post-training quantization and quantization-aware training (QAT) accuracy [README.md:10]().

The framework natively supports three primary model categories:
- **Text Models (LLMs)**: Standard language models, including Mixture-of-Experts (MoE) architectures like DeepSeek-R1 [README.md:73]().
- **Multimodal Models (VLMs)**: Vision-language models integrating text and image processors [README.md:97-98]().
- **Diffusion Models**: Generative image models utilizing `DiffusionMixin` [auto_round/autoround.py:67-70]().

**Key Framework Capabilities:**
- **Quantization Granularity & Bit-Widths**: Uniform and mixed-precision 2, 3, 4, and 8 bits [README.md:38]().
- **Supported Data Types**: Integer (`int`), Mixed-precision floating-point (`MXFP4`, `NVFP4`), and Block-wise `FP8` [README.md:38]().
- **Export Ecosystem**: Native AutoRound, AutoGPTQ, AutoAWQ, GGUF, and LLM-Compressor formats [README.md:85-86]().
- **Hardware Targets**: Intel CPUs (Xeon), NVIDIA GPUs, Intel XPUs, and Intel Gaudi (HPU) accelerators [README.md:39]().

Sources: `[README.md:36-103]()`, `[auto_round/autoround.py:63-75]()`

## System Architecture

AutoRound's architecture is structured around a factory pattern that routes incoming models and configurations to specialized compressor pipelines, wrapper modules, and format exporters.

### System Overview and Code Mapping
```mermaid
graph TB
    subgraph "UserInterfaceSpace"
        CLI["CLIEntryPoints<br/>'auto-round', 'auto-round-best'"]
        API["PythonAPI<br/>'AutoRound' class<br/>'auto_round/autoround.py'"]
    end
    
    subgraph "CoreEngineSpace"
        Factory["CompressorFactory<br/>'_get_compressor_class'<br/>'auto_round/autoround.py:50'"]
        BaseComp["BaseCompressor<br/>'CompressionOrchestrator'<br/>'auto_round/compressors/orchestrator.py'"]
        
        LLMComp["LLMCompressor<br/>'auto_round/compressors/llm.py'"]
        MLLMMixin["MLLMMixin<br/>'auto_round/compressors/mllm_mixin.py'"]
        DiffMixin["DiffusionMixin<br/>'auto_round/compressors/diffusion_mixin.py'"]
    end
    
    subgraph "ConfigurationSpace"
        Scheme["QuantizationScheme<br/>'auto_round/schemes.py'"]
        AutoScheme["AutoScheme<br/>'auto_round/auto_scheme/gen_auto_scheme.py'"]
        ConfigResolver["config_resolver<br/>'auto_round/algorithms/config_resolver.py'"]
    end
    
    subgraph "QuantizationProcessSpace"
        Calib["CalibDataset<br/>'auto_round/utils/dataset_utils.py'"]
        Wrapper["WrapperLinear<br/>'auto_round/wrapper.py'"]
        SignSGD["SignRound Optimizer<br/>'auto_round/algorithms/quantization/sign_round'"]
    end
    
    CLI --> API
    API --> Factory
    
    Factory --> BaseComp
    BaseComp --> LLMComp
    MLLMMixin -.-> Factory
    DiffMixin -.-> Factory
    
    Scheme --> ConfigResolver
    AutoScheme --> BaseComp
    ConfigResolver --> BaseComp
    
    BaseComp --> Calib
    BaseComp --> Wrapper
    Wrapper --> SignSGD
```

Sources: `[auto_round/autoround.py:50-76]()`, `[auto_round/__init__.py:14-25]()`

## Core Components

### Entry Points and Factory Pattern

AutoRound exposes a unified API via the `AutoRound` class [auto_round/autoround.py:182-183]() (and model-specific aliases `AutoRoundLLM`, `AutoRoundMLLM`, `AutoRoundDiffusion`, and `AutoRoundAdam` [auto_round/__init__.py:14]()). The entry point acts as a factory that inspects model types and configuration parameters to instantiate the appropriate compressor.

### Dynamic Compressor Routing
```mermaid
graph LR
    Input["AutoRoundModelInput<br/>'AutoRound(model, ...)'<br/>'auto_round/autoround.py'"]
    Detect["detect_model_type<br/>'auto_round/utils/model.py'"]
    Registry["_get_compressor_class<br/>'auto_round/autoround.py:50'"]
    
    SubMLLM["MLLMMixin<br/>'auto_round/compressors/mllm_mixin.py'"]
    SubDiff["DiffusionMixin<br/>'auto_round/compressors/diffusion_mixin.py'"]
    SubLLM["BaseCompressor<br/>'auto_round/compressors/base.py'"]
    
    Combined["CombinedCompressorClass<br/>via type()<br/>'auto_round/autoround.py:73'"]
    
    Input --> Detect
    Detect --> Registry
    Registry -->|model_type==mllm| SubMLLM
    Registry -->|model_type==diffusion| SubDiff
    Registry -->|model_type==llm| SubLLM
    SubMLLM --> Combined
    SubDiff --> Combined
    SubLLM --> Combined
```

Sources: `[auto_round/autoround.py:50-76]`, `[auto_round/__init__.py:14-20]()`

### Configuration and Routing System

Configuration resolution maps user inputs (CLI arguments or Python dictionaries) to concrete algorithm configurations (`SignRoundConfig`, `RTNConfig`, `AWQConfig`, `RotationConfig`) via `_resolve_quant_config_for_routing` [auto_round/autoround.py:78](). If model-free quantization is triggered (`model_free=True`), `_build_model_free_compressor` instantiates a lightweight path without loading full weight matrices into training memory [auto_round/autoround.py:102-137]().

Sources: `[auto_round/autoround.py:78-137]`, `[auto_round/__init__.py:15-23]()`

## Quantization Pipeline

The internal execution pipeline follows a strict modular workflow:
1. **Model Detection & Initialization**: `_build_model_type_ctor_kwargs` detects whether the target model is text-only, multimodal, or diffusion-based, binding the correct Mixin [auto_round/autoround.py:139-152]().
2. **Configuration Resolution**: Quantization parameters, data types, and group sizes are parsed using scheme resolvers.
3. **Calibration Data Preparation**: Calibration samples are normalized via `normalize_dataset_spec` and `CalibDataset` [auto_round/autoround.py:33]().
4. **Block-by-Block Optimization**: Linear layers are dynamically replaced with `WrapperLinear` blocks where sign-gradient descent or RTN optimization is executed.
5. **Serialization & Export**: Quantized tensors are packed according to target format specifications (e.g., GGUF, GPTQ, AWQ).

Sources: `[auto_round/autoround.py:33-152]`, `[README.md:76-103]()`

## Next Steps

- **Installation**: See [Installation and Setup]() for platform-specific instructions (CUDA, CPU, HPU, XPU).
- **Getting Started**: See [Getting Started]() for quick-start CLI and Python examples.
- **Core Concepts**: See [Core Concepts]() for deep dives into quantization schemes and the AutoScheme system.
- **Python API Reference**: See [Python API Reference]() for comprehensive class and method definitions.

Sources: `[README.md:29]`, `[setup.py:111-123]()`

---

