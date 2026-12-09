# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [auto_round/auto_scheme/delta_loss.py](auto_round/auto_scheme/delta_loss.py)
- [auto_round/auto_scheme/gen_auto_scheme.py](auto_round/auto_scheme/gen_auto_scheme.py)
- [auto_round/auto_scheme/utils.py](auto_round/auto_scheme/utils.py)
- [auto_round/autoround.py](auto_round/autoround.py)
- [auto_round/envs.py](auto_round/envs.py)
- [auto_round/utils/offload.py](auto_round/utils/offload.py)
- [auto_round/version.py](auto_round/version.py)
- [auto_round_extension/ark/.gitignore](auto_round_extension/ark/.gitignore)
- [auto_round_extension/ark/README.md](auto_round_extension/ark/README.md)
- [auto_round_extension/ark/auto_round_kernel/CMakeLists.txt](auto_round_extension/ark/auto_round_kernel/CMakeLists.txt)
- [auto_round_extension/ark/auto_round_kernel/version.py](auto_round_extension/ark/auto_round_kernel/version.py)
- [docs/environments.md](docs/environments.md)
- [docs/environments_CN.md](docs/environments_CN.md)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [test/unit/common/core/test_init.py](test/unit/common/core/test_init.py)
- [test/unit/common/utils/test_offload_helpers.py](test/unit/common/utils/test_offload_helpers.py)

</details>





This document provides comprehensive instructions for installing AutoRound across different platforms and hardware configurations. It covers package variants, dependency requirements, environment configuration, and platform-specific setup procedures for CPU, CUDA, HPU, and XPU environments.

---

## Prerequisites

AutoRound requires Python 3.10 or higher as specified in [auto_round/version.py:12-17]() and [setup.py:179](). The core installation process automatically detects available hardware and selects appropriate package configurations.

**Minimum Requirements:**
- **Python:** >= 3.10.0 [setup.py:179]()
- **PyTorch:** Must be installed before AutoRound [setup.py:88-93]().
- **Memory:** 8GB+ RAM for typical LLM quantization; `accelerate >= 1.10.0` is recommended to avoid high RAM usage [requirements.txt:1-2]().
- **Torch Compile:** Enabled by default except on Windows to accelerate quantization [README_CN.md:58]().

**Sources:** [setup.py:179](), [requirements.txt:1-9](), [setup.py:88-93](), [README_CN.md:58]()

---

## Installation Decision Flow

The following diagram illustrates how the installation system in `setup.py` determines which package variant and dependency set to use based on environment detection:

Title: Package Variant Selection Logic
```mermaid
graph TB
    Start["Installation Initiated"]
    
    CheckPyTorch["Check PyTorch Installation<br/>setup.py:is_cpu_env()"]
    
    DetectHPU["Detect HPU Environment<br/>setup.py:is_hpu_available()<br/>setup.py:is_habana_framework_installed()"]
    
    CheckFlag["Check BUILD_HPU_ONLY Flag<br/>setup.py:22"]
    
    CheckCUDA["Check CUDA Availability<br/>torch.cuda.is_available()"]
    
    InstallFull["Install auto-round<br/>Full Package"]
    InstallHPU["Install auto-round-hpu<br/>HPU-Only Package"]
    
    LoadCoreReqs["Load requirements.txt<br/>Core Dependencies"]
    LoadHPUReqs["Load requirements-hpu.txt<br/>HPU Dependencies"]
    
    Start --> CheckPyTorch
    CheckPyTorch -->|"No PyTorch"| Error["Error: Install PyTorch First"]
    CheckPyTorch -->|"PyTorch Found"| DetectHPU
    
    DetectHPU -->|"HPU Found"| CheckFlag
    DetectHPU -->|"No HPU"| CheckCUDA
    
    CheckFlag -->|"True"| InstallHPU
    CheckFlag -->|"False"| InstallFull
    
    CheckCUDA -->|"CUDA Available"| InstallFull
    CheckCUDA -->|"CPU Only"| InstallFull
    
    InstallFull --> LoadCoreReqs
    InstallHPU --> LoadHPUReqs
    
    LoadCoreReqs --> Complete["Installation Complete"]
    LoadHPUReqs --> Complete
```

**Sources:** [setup.py:60-101](), [setup.py:148-160]()

---

## Package Variants

AutoRound provides two main package distributions with distinct purposes:

| Package Name | Purpose | Target Platform | Installation Command |
|-------------|---------|-----------------|---------------------|
| `auto-round` | Full-featured package | CPU, CUDA, XPU | `pip install auto-round` |
| `auto-round-hpu` | HPU-optimized package | Intel Gaudi HPU | `pip install auto-round-hpu` |
| `auto-round-nightly` | Nightly builds | Development/Beta | `pip install auto-round-nightly` |

The package selection is controlled by the `should_build_hpu` logic in [setup.py:154-160](), which sets `package_name` and `INSTALL_CFG` accordingly.

**Sources:** [setup.py:111-123](), [setup.py:134-144](), [setup.py:153-165](), [README.md:14]()

---

## Core Dependencies

The following table details the core dependencies required by AutoRound as defined in [requirements.txt]():

| Dependency | Version Requirement | Purpose |
|-----------|-------------------|---------|
| `accelerate` | Latest (>=1.10.0 recommended) | Distributed training and device management [requirements.txt:2]() |
| `datasets` | No constraint | Calibration dataset loading [requirements.txt:3]() |
| `numpy` | No constraint | Numerical operations [requirements.txt:4]() |
| `py-cpuinfo` | No constraint | CPU capability detection [requirements.txt:5]() |
| `torch` | No constraint | Core PyTorch framework [requirements.txt:6]() |
| `transformers` | >=4.38 | Model loading and inference [requirements.txt:8]() |
| `pydantic` | No constraint | Data validation and settings [requirements.txt:9]() |

**Sources:** [requirements.txt:1-9]()

---

## Environment Configuration

AutoRound uses a centralized environment variable management system through the `auto_round.envs` module [auto_round/envs.py:52](). These provide lazy evaluation and programmatic configuration.

### Key Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `AR_LOG_LEVEL` | `"INFO"` | Controls logging verbosity [auto_round/envs.py:61]() |
| `AR_WORK_SPACE` | `"ar_work_space"` | Custom directory for temporary files [auto_round/envs.py:64]() |
| `AR_DISK_STREAM_MODEL` | `False` | Stream model from disk to save CPU RAM [auto_round/envs.py:35]() |
| `AR_RESUME_DIR` | `None` | Directory to save/resume block tuning progress [auto_round/envs.py:37]() |
| `AR_DYNAMO_CACHE_SIZE_LIMIT`| `16` | Minimum cache limit for `torch.compile` [auto_round/envs.py:96]() |
| `AR_MODEL_FREE_SHARD_PARALLELISM` | `None` | Parallel workers for model-free mode [auto_round/envs.py:25]() |
| `AR_ENABLE_AUTO_SCHEME_PARALLEL` | `True` | Parallel scoring for AutoScheme [auto_round/envs.py:122]() |
| `AR_AUTO_SCHEME_NSAMPLES` | `None` (falls back to 16) | Default number of calibration samples for AutoScheme [auto_round/envs.py:104]() |
| `AR_AUTO_SCHEME_BATCH_SIZE` | `None` (falls back to heuristic) | Default batch size for AutoScheme scoring [auto_round/envs.py:108]() |
| `AR_AUTO_SCHEME_SEQLEN` | `None` (falls back to heuristic) | Default calibration sequence length for AutoScheme scoring [auto_round/envs.py:112]() |
| `AR_AUTO_SCHEME_CACHE` | `None` | Persistent cache directory for AutoScheme scoring results [auto_round/envs.py:118]() |
| `AR_AUTO_SCHEME_NO_SERIAL_FALLBACK` | `False` | Disables fallback to serial scoring if parallel fails [auto_round/envs.py:120]() |
| `AR_DISABLE_OFFLOAD` | `False` | Forcibly disables weight offloading [auto_round/envs.py:68]() |
| `AR_DISABLE_DATASET_SUBPROCESS` | `False` | Disables subprocess for dataset preprocessing [auto_round/envs.py:69]() |
| `AR_DISABLE_GGUF_MTP_EXPORT` | `False` | Disables multi-token prediction (MTP) layers for GGUF export [auto_round/envs.py:28]() |
| `AR_ACT_SCALE` | `1.0` | Scaling factor for activation min/max values [auto_round/envs.py:80]() |
| `AR_ENABLE_ACT_MINMAX_TUNING` | `False` | Enables tuning of activation min/max scale parameters [auto_round/envs.py:82]() |
| `AR_SEARCH_SCALE_RATIO` | `None` (falls back to 0.5) | Controls search range ratio for symmetric INT scale search [auto_round/envs.py:87]() |
| `AR_NVFP4_FUSED_LAYER_GLOBAL_SCALE` | `True` | Makes fused NVFP4 weight projections use one shared global scale [auto_round/envs.py:41]() |
| `AR_QUANTIZE_BAGEL_MOE_GEN` | `False` | Enables quantization of BAGEL's `*_moe_gen` experts [auto_round/envs.py:39]() |

**Sources:** [auto_round/envs.py:22-123](), [docs/environments.md:13-143]()

---

## Platform-Specific Installation

### CPU and XPU (Intel GPU) Installation
Standard installation covers both CPU and Intel XPU. XPU support typically requires `intel-extension-for-pytorch`.

```bash
# Install the standard package
pip install auto-round
```
**Note:** The `auto-round[cpu]` extra is deprecated and will be removed in v1.0.0 [setup.py:121-122]().

### CUDA (NVIDIA GPU) Installation
Ensure a CUDA-enabled version of PyTorch is installed first. The standard `auto-round` package will utilize CUDA if `torch.cuda.is_available()` returns true [setup.py:94-95]().

### HPU (Intel Gaudi) Installation
For Intel Gaudi environments, the `auto-round-hpu` package provides specialized requirements defined in `requirements-hpu.txt` [setup.py:133-144]().

```bash
# Install HPU package in a Gaudi container
pip install auto-round-hpu
```
The installer detects HPUs by checking for the `habana_frameworks` package [setup.py:60-68]().

**Sources:** [setup.py:60-101](), [setup.py:111-160](), [README_CN.md:112-114]()

---

## Configuration and Build System Mapping

The `auto_round.envs` module provides lazy evaluation of settings, while `setup.py` manages the distribution targets.

Title: Configuration and Build System Mapping
```mermaid
graph LR
    subgraph "Environment Configuration Space"
        EV["Environment Variables"]
        ENV_DICT["environment_variables dict<br/>auto_round/envs.py:59"]
        LE["Lazy Evaluation"]
    end

    subgraph "Code Entity Space"
        ENV_PY["auto_round/envs.py"]
        SETUP_PY["setup.py"]
        VER_PY["auto_round/version.py"]
    end

    EV -- "Defined in" --> ENV_DICT
    ENV_DICT -- "Managed by" --> ENV_PY
    LE -- "Implemented in" --> ENV_PY
    SETUP_PY -- "Reads version from" --> VER_PY
    SETUP_PY -- "Selects Package" --> PKG["auto-round vs auto-round-hpu<br/>setup.py:154-160"]
```

**Sources:** [setup.py:133-160](), [auto_round/envs.py:52-133](), [auto_round/version.py:17]()

---

## Verifying Installation

### CLI Verification
Verify the installation by running the help command for the main entry points:
```bash
auto-round --help
auto-round-rtn --help
```

### Python Verification
```python
import auto_round
print(auto_round.__version__)

from auto_round import AutoRound
# Check environment config via the envs module
from auto_round import envs
print(envs.AR_LOG_LEVEL())
```

**Sources:** [auto_round/version.py:17](), [auto_round/envs.py:61](), [README.md:49]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [auto_round/autoround.py](auto_round/autoround.py)
- [auto_round/inference/backend.py](auto_round/inference/backend.py)
- [auto_round/inference/convert_model.py](auto_round/inference/convert_model.py)
- [auto_round/version.py](auto_round/version.py)
- [auto_round_extension/ark/auto_round_kernel/version.py](auto_round_extension/ark/auto_round_kernel/version.py)
- [docs/imgs/full_range_sym.png](docs/imgs/full_range_sym.png)
- [docs/step_by_step.md](docs/step_by_step.md)
- [docs/step_by_step_CN.md](docs/step_by_step_CN.md)
- [docs/tips_and_tricks.md](docs/tips_and_tricks.md)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide provides practical examples and recipes to help you quickly quantize models using AutoRound. It focuses on the most common quantization workflows and CLI/API usage patterns. For detailed installation instructions, see [Installation and Setup](#2). For in-depth configuration options, see [Core Concepts](#4) and [Python API Reference](#6).

## Quick Start Workflow

The typical AutoRound workflow consists of selecting a quantization scheme, running quantization with a recipe, and exporting the model.

```mermaid
flowchart LR
    Input["Input Model<br/>(HuggingFace/Local)"]
    SelectScheme["Select Scheme<br/>W4A16, W2A16, GGUF:Q4_K_M"]
    SelectRecipe["Select Recipe<br/>auto-round, auto-round-best, auto-round-light"]
    Quantize["Run Quantization<br/>CLI or API"]
    Export["Export Format<br/>auto_round, auto_gptq, auto_awq, gguf"]
    Inference["Inference<br/>Transformers, vLLM, SGLang"]
    
    Input --> SelectScheme
    SelectScheme --> SelectRecipe
    SelectRecipe --> Quantize
    Quantize --> Export
    Export --> Inference
```

Sources: [README.md:78-100](), [docs/step_by_step.md:120-157]()

## Basic Quantization Examples

### CLI: 4-Bit Quantization (Recommended)

The most common use case is 4-bit weight-only quantization with 16-bit activations (W4A16):

```bash
auto-round \
    --model Qwen/Qwen2.5-7B \
    --scheme "W4A16" \
    --format "auto_round" \
    --output_dir ./tmp_autoround
```

This command uses the default `auto-round` recipe. The `auto-round` CLI entry point is mapped to `auto_round.__main__:run` [setup.py:179]().

Sources: [README.md:129-134](), [docs/step_by_step.md:124-125](), [setup.py:179]()

### API: 4-Bit Quantization

The equivalent Python API usage:

```python
from auto_round import AutoRound

model_name_or_path = "Qwen/Qwen2.5-7B"
ar = AutoRound(model_name_or_path, scheme="W4A16")

# Quantize and save
ar.quantize_and_save(output_dir="./tmp_autoround", format="auto_round")
```

The `AutoRound` class [auto_round/autoround.py:192]() manages the quantization lifecycle. It uses `_get_compressor_class` to determine the appropriate compressor (LLM, MLLM, or Diffusion) based on the model type [auto_round/autoround.py:116-141]().

Sources: [README.md:172-190](), [auto_round/autoround.py:116-141](), [auto_round/autoround.py:192]()

## Quantization Recipes

AutoRound provides multiple recipes optimized for different accuracy/speed tradeoffs, accessible via CLI entry points defined in `setup.py` [setup.py:179]().

```mermaid
graph TB
    subgraph "Recipe Entry Points"
        CLI_Best["auto-round-best"]
        CLI_Default["auto-round"]
        CLI_Light["auto-round-light"]
        CLI_RTN["auto-round-rtn"]
    end
    
    subgraph "Internal Configuration"
        Best["AutoRound()<br/>nsamples=512<br/>iters=1000"]
        Default["AutoRound()<br/>nsamples=128<br/>iters=200"]
        Light["AutoRound()<br/>nsamples=128<br/>iters=50<br/>lr=5e-3"]
        RTN["AutoRound()<br/>iters=0<br/>disable_opt_rtn=True"]
    end
    
    subgraph "Compressor Logic"
        Factory["AutoRound Class<br/>auto_round/autoround.py:192"]
        Base["BaseCompressor"]
    end
    
    CLI_Best --> Best
    CLI_Default --> Default
    CLI_Light --> Light
    CLI_RTN --> RTN
    
    Best --> Factory
    Default --> Factory
    Light --> Factory
    RTN --> Factory
    
    Factory --> Base
```

Sources: [auto_round/autoround.py:192](), [setup.py:179](), [docs/step_by_step.md:18-24]()

### Default Recipe: `auto-round`
Balanced accuracy and speed.
- **Config:** `batch_size=8`, `iters=200`, `nsamples=128`.
- **Time:** ~10 minutes for 7B model [README.md:97]().

### Best Recipe: `auto-round-best`
Highest accuracy, recommended for 2-bit quantization.
- **Config:** Typically uses higher iterations (`iters=1000`) and more samples (`nsamples=512`).

### Light Recipe: `auto-round-light`
Fastest quantization for large models.
- **Config:** Reduced iterations (e.g., `iters=50`).

### RTN Recipe: `auto-round-rtn`
Pure Round-to-Nearest. This mode now defaults to a **model-free** approach [README.md:66]().
- **Config:** `iters=0`.
- **Usage:** `auto-round-rtn --scheme FP8_BLOCK` [README.md:68]().

Sources: [README.md:66](), [README.md:68]()

## Common Quantization Scenarios

### 2-Bit Quantization with Algorithm Extensions
For ultra-low bits, enable `enable_alg_ext` to improve accuracy (SignRoundV2) [README.md:64]():

```bash
auto-round-best \
    --model Qwen/Qwen2.5-7B \
    --scheme "W2A16" \
    --enable_alg_ext \
    --output_dir ./qwen-w2a16
```

Sources: [README.md:64](), [README.md:84]()

### GGUF Format Quantization
Optimized for CPU inference via `llama.cpp`. Supports various block types like `Q4_K_M` [docs/step_by_step.md:170]():

```bash
auto-round \
    --model Qwen/Qwen2.5-0.5B \
    --scheme "GGUF:Q4_K_M" \
    --format "gguf:q4_k_m" \
    --iters 0
```

Sources: [README.md:86](), [docs/step_by_step.md:170]()

### Mixed Precision Quantization
Assign different bit widths to specific layers via `layer_config` [auto_round/autoround.py:228](). This can be used to protect sensitive layers like the `lm_head` [docs/tips_and_tricks.md:90-91]().

```python
layer_config = {
    "model.layers.0.self_attn.q_proj": {"bits": 8, "data_type": "int"},
    "lm_head": {"bits": 8}
}
ar = AutoRound(model_name, scheme="W4A16", layer_config=layer_config)
```

Sources: [auto_round/autoround.py:228](), [docs/tips_and_tricks.md:90-91]()

### Block-wise FP8 Quantization
Available via the `FP8_BLOCK` scheme, recommended with RTN mode for speed [README.md:68]():

```bash
auto-round-rtn --model your_model --scheme FP8_BLOCK
```

Sources: [README.md:68]()

## Code Entity Mapping

The following diagram associates Natural Language concepts with specific code entities:

```mermaid
graph TB
    subgraph "User Interface"
        CLI_ENTRY["CLI Entry Points<br/>auto_round.__main__:run<br/>setup.py:179"]
        API_CLASS["AutoRound Class<br/>auto_round/autoround.py:192"]
    end
    
    subgraph "Scheme & Configuration"
        SCHEME_PARSE["resolve_entry_scheme<br/>auto_round/scheme_entry.py:31"]
        RESOLVE["preview_resolved_attrs<br/>auto_round/scheme_entry.py:29"]
        VALIDATE["eager_validate_scheme<br/>auto_round/scheme_entry.py:28"]
    end
    
    subgraph "Model Transformation"
        COMP_CLASS["_get_compressor_class<br/>auto_round/autoround.py:50"]
        MLLM_MIXIN["MLLMMixin<br/>auto_round/compressors/mllm_mixin.py"]
        DIFF_MIXIN["DiffusionMixin<br/>auto_round/compressors/diffusion_mixin.py"]
    end
    
    CLI_ENTRY --> API_CLASS
    API_CLASS --> RESOLVE
    RESOLVE --> SCHEME_PARSE
    API_CLASS --> VALIDATE
    API_CLASS --> COMP_CLASS
    COMP_CLASS --> MLLM_MIXIN
    COMP_CLASS --> DIFF_MIXIN
```

Sources: [auto_round/autoround.py:50-75](), [auto_round/autoround.py:192](), [auto_round/scheme_entry.py:28-31](), [setup.py:179]()

## Inference with Quantized Models

Load quantized models using standard Transformers APIs. AutoRound provides multiple export formats for different backends [README.md:102]().

```python
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(
    "./tmp_autoround", 
    device_map="auto"
)
```

Sources: [README.md:102](), [docs/step_by_step.md:39-44]()

## Calibration Dataset

AutoRound supports diverse calibration datasets. By default, it uses `NeelNanda/pile-10k` [docs/step_by_step.md:64](). You can combine datasets or apply chat templates [docs/step_by_step.md:109-112]().

```bash
# Combine datasets with specific sample counts
auto-round --model your_model \
    --dataset "NeelNanda/pile-10k:num=256,mbpp:num=128" \
    --dataset "HuggingFaceH4/ultrachat_200k:apply_chat_template=True"
```

Sources: [docs/step_by_step.md:64-74](), [docs/step_by_step.md:109-112]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/compressors/base.py](auto_round/compressors/base.py)
- [auto_round/compressors/shard_writer.py](auto_round/compressors/shard_writer.py)
- [auto_round/compressors/utils.py](auto_round/compressors/utils.py)
- [auto_round/experimental/qmodules/__init__.py](auto_round/experimental/qmodules/__init__.py)
- [auto_round/experimental/qmodules/mx.py](auto_round/experimental/qmodules/mx.py)
- [auto_round/formats.py](auto_round/formats.py)
- [auto_round/schemes.py](auto_round/schemes.py)
- [auto_round/special_model_handler.py](auto_round/special_model_handler.py)
- [auto_round/utils/common.py](auto_round/utils/common.py)
- [auto_round/utils/device.py](auto_round/utils/device.py)
- [auto_round/utils/model.py](auto_round/utils/model.py)
- [test/unit/common/utils/test_shard_writer.py](test/unit/common/utils/test_shard_writer.py)

</details>





This document explains the fundamental architecture and quantization mechanisms of AutoRound. It covers the core compressor abstraction, the factory pattern for model dispatch, the quantization pipeline, and the scheme system that defines quantization configurations.

For specific export format details, see [Export Formats](#9). For inference backend selection, see [Inference](#10). For command-line and API usage examples, see [Command Line Interface](#5) and [Python API Reference](#6).

---

## BaseCompressor Architecture

The `BaseOrchestrator` (aliased as `BaseCompressor`) class serves as the abstract foundation for all quantization operations in AutoRound. It defines the common interface and shared logic for quantizing different model types, including LLMs, MLLMs, and Diffusion models.

### Class Hierarchy

```mermaid
graph TB
    BC["BaseOrchestrator<br/>(auto_round/compressors/base.py)"]
    LLM["DataDrivenCompressor<br/>(auto_round/compressors/base.py)"]
    MLLM["MLLMMixin<br/>(auto_round/compressors/mllm_mixin.py)"]
    DIFF["DiffusionMixin<br/>(auto_round/compressors/diffusion_mixin.py)"]
    
    BC --> LLM
    BC --> MLLM_C["MLLMDataDrivenCompressor"]
    BC --> DIFF_C["DiffusionDataDrivenCompressor"]
    
    MLLM -.mixes into.-> MLLM_C
    DIFF -.mixes into.-> DIFF_C
    
    AR["AutoRound<br/>(auto_round/autoround.py)"]
    AR -.dispatches via _get_compressor_class.-> LLM
    AR -.dispatches via _get_compressor_class.-> MLLM_C
    AR -.dispatches via _get_compressor_class.-> DIFF_C
```

**Sources:** [auto_round/compressors/base.py:1-2218](), [auto_round/autoround.py:116-141]()

### Core Attributes and Methods

The `BaseOrchestrator` initializes with quantization configuration and provides methods for executing the quantization logic and exporting results. It manages the `CompressContext` and `ModelContext` to track state during the lifecycle.

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__()` | Initialize compressor with scheme and hyperparameters | Parse scheme, validate configs, set device mapping [auto_round/compressors/base.py:206-250]() |
| `quantize()` | Execute quantization on the model | Wrap layers, calibrate, optimize, unwrap [auto_round/compressors/base.py:560-580]() |
| `save_quantized()` | Save quantized model to disk | Export to specified format via `ShardWriter` [auto_round/compressors/base.py:734-750]() |

The compressor stores scheme attributes directly as instance variables derived from the `QuantizationScheme` [auto_round/schemes.py:198-211](). It uses a property factory `_make_compressor_scheme_property` to sync these fields with the underlying scheme context [auto_round/compressors/base.py:157-171]().

**Sources:** [auto_round/compressors/base.py:157-171](), [auto_round/schemes.py:198-211]()

---

## AutoRound Factory Pattern

The `AutoRound` class implements a factory pattern. The `__new__` method dispatches to specific compressor implementations based on model architecture and user flags by calling `_get_compressor_class`.

### Factory Dispatch Logic

```mermaid
graph TD
    AR_NEW["AutoRound.__new__<br/>(auto_round/autoround.py)"]
    
    RESOLVE["resolve_model_type()<br/>(auto_round/utils/model.py)"]
    GET_CLASS["_get_compressor_class()<br/>(auto_round/autoround.py)"]
    
    CHECK_TYPE{"model_type?"}
    
    LLM["BaseCompressor (LLM)"]
    MLLM["MLLMMixin + BaseCompressor"]
    DIFF["DiffusionMixin + BaseCompressor"]
    
    AR_NEW --> RESOLVE
    RESOLVE --> GET_CLASS
    GET_CLASS --> CHECK_TYPE
    CHECK_TYPE -->|llm| LLM
    CHECK_TYPE -->|mllm| MLLM
    CHECK_TYPE -->|diffusion| DIFF
```

**Key Decision Points:**
- **Model Detection:** `resolve_model_type` prioritizes architecture class names (e.g., `MiMoAudioModel` mapped to `mimo_audio`) over generic model types to handle specialized multimodal logic [auto_round/utils/model.py:45-74]().
- **Special Handlers:** Certain models require `prepare_special_model_block_inputs` to handle complex inputs like shared KV states in Gemma4 or rotary embeddings in WanTransformer [auto_round/special_model_handler.py:99-137]().

**Sources:** [auto_round/autoround.py:116-141](), [auto_round/utils/model.py:45-74](), [auto_round/special_model_handler.py:99-137]()

---

## Quantization Pipeline

The quantization process follows a block-by-block workflow designed to minimize memory usage while maintaining high accuracy through iterative tuning.

### Pipeline Stage Details

1.  **Initialization:** The model is loaded and the `QuantizationScheme` is parsed from presets or user input [auto_round/schemes.py:125-141]().
2.  **Preparation:** Layer-specific configurations are resolved using `resolve_layer_config` [auto_round/compressors/base.py:39]().
3.  **Calibration:** Forward passes are performed on blocks (e.g., Transformer layers) to collect input activations using `block_forward` [auto_round/compressors/utils.py:118-181]().
4.  **Optimization:** The core **SignRound** algorithm uses sign-gradient descent to tune weight rounding. This stage optimizes the `v` parameter in `WrapperLinear` layers [auto_round/wrapper.py:104-119]().
5.  **Finalization:** Layers are unwrapped, weights are quantized, and the model is exported to formats like GGUF, GPTQ, or AutoRound [auto_round/formats.py:54-70]().

For details, see [Quantization Pipeline](#4.4).

**Sources:** [auto_round/compressors/utils.py:118-181](), [auto_round/wrapper.py:104-119](), [auto_round/schemes.py:125-141](), [auto_round/compressors/base.py:39](), [auto_round/formats.py:54-70]()

---

## QuantizationScheme System

The `QuantizationScheme` dataclass defines the configuration for both weights and activations.

### Scheme Structure

```mermaid
graph TB
    subgraph "QuantizationScheme Dataclass"
        SCHEME["QuantizationScheme<br/>(auto_round/schemes.py)"]
        
        WEIGHT["Weight Parameters"]
        W_BITS["bits: int = 4"]
        W_GROUP["group_size: int = 128"]
        W_SYM["sym: bool = True"]
        W_DTYPE["data_type: str = 'int'"]
        
        ACT["Activation Parameters"]
        A_BITS["act_bits: Optional[int]"]
        A_GROUP["act_group_size: Optional[int]"]
        A_SYM["act_sym: Optional[bool]"]
        A_DTYPE["act_data_type: Optional[str]"]
        A_DYN["act_dynamic: Optional[bool]"]
    end
    
    SCHEME --> WEIGHT
    SCHEME --> ACT
```

### Supported Data Types
AutoRound supports a wide variety of data types beyond standard integers:
- **Integer:** Standard `int` quantization with symmetric/asymmetric support [auto_round/data_type/int.py:125-163]().
- **Microscaling (MX):** Support for `mx_fp4`, `mx_fp8`, and `mx_int` formats using shared exponents [auto_round/schemes.py:180-181](). These are implemented in `MXFP4QuantLinear`, `MXFP8QuantLinear`, and `MXINT4QuantLinear` [auto_round/experimental/qmodules/mx.py:25]().
- **NVIDIA FP4:** Optimized `nv_fp4` implementations [auto_round/schemes.py:184-185](). These are implemented in `NVFP4QuantLinear` and `CuteNVFP4E5M3QuantLinear` [auto_round/experimental/qmodules/nvfp4.py](), [auto_round/experimental/qmodules/nvfp4_e5m3.py]().
- **Floating Point:** Standard `fp8` (E4M3/E5M2) and block-wise FP8 [auto_round/schemes.py:168-169](). `WeightFP8ActFP8StaticQuantLinear` handles static FP8 quantization [auto_round/experimental/qmodules/fp8_static.py]().

For details, see [Quantization Schemes](#4.1).

**Sources:** [auto_round/schemes.py:198-211](), [auto_round/data_type/int.py:125-163](), [auto_round/schemes.py:180-181](), [auto_round/experimental/qmodules/mx.py:25](), [auto_round/schemes.py:184-185](), [auto_round/experimental/qmodules/nvfp4.py](), [auto_round/experimental/qmodules/nvfp4_e5m3.py](), [auto_round/schemes.py:168-169](), [auto_round/experimental/qmodules/fp8_static.py]()

---

## AutoScheme: Automatic Mixed-Precision

The `AutoScheme` system automatically generates mixed-precision quantization configurations to achieve a target average bit width while minimizing accuracy loss.

### Sensitivity-Based Allocation
AutoScheme performs sensitivity analysis on model layers to determine which components are most sensitive to quantization. It uses `delta-loss` scoring to allocate bits across layers.

**Key Features:**
- **Shared Constraints:** Ensures that shared layers (like tied word embeddings) use compatible schemes to prevent memory reallocation issues [auto_round/utils/model.py:82-107]().
- **Adaptive Allocation:** Automatically balances bits across layers based on the `avg_bits` target [auto_round/compressors/base.py:28]().

For details, see [AutoScheme System](#4.3).

**Sources:** [auto_round/utils/model.py:82-107](), [auto_round/compressors/base.py:28]()

---

## Layer Configuration System

AutoRound allows for granular control over quantization settings through the `layer_config` system. Users can specify settings for specific layers or groups of layers using names or regex patterns.

### Configuration Hierarchy
1.  **Global Scheme:** The default `scheme` applied to the entire model [auto_round/compressors/base.py:157-171]().
2.  **Layer Config:** Overrides specific layers (e.g., `lm_head`) or matches layers via regex [auto_round/compressors/base.py:115-116]().
3.  **Automatic Skipping:** Layers like `lm_head` or tied parameters are often kept in full precision for stability [test/unit/common/utils/test_shard_writer.py:103-119]().

For details, see [Layer Configuration](#4.2).

**Sources:** [auto_round/compressors/base.py:157-171](), [auto_round/compressors/base.py:115-116](), [test/unit/common/utils/test_shard_writer.py:103-119]()

---

# Page: Quantization Schemes

# Quantization Schemes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/compressors/utils.py](auto_round/compressors/utils.py)
- [auto_round/experimental/qmodules/__init__.py](auto_round/experimental/qmodules/__init__.py)
- [auto_round/experimental/qmodules/mx.py](auto_round/experimental/qmodules/mx.py)
- [auto_round/formats.py](auto_round/formats.py)
- [auto_round/scheme_entry.py](auto_round/scheme_entry.py)
- [auto_round/schemes.py](auto_round/schemes.py)
- [docs/auto_scheme_acc.md](docs/auto_scheme_acc.md)
- [test/unit/common/core/test_entry_scheme_unification.py](test/unit/common/core/test_entry_scheme_unification.py)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of quantization schemes in AutoRound, defining how model weights and activations are configured for precision reduction. A quantization scheme specifies bit-width, group size, symmetry, data type, super-bits for double quantization, and activation configurations. AutoRound provides preset schemes (such as `W4A16`, `MXFP4`, `NVFP4`, and `GGUF` variants) that can be applied directly or customized per-layer using the scheme resolution and configuration infrastructure.

Sources: [auto_round/schemes.py:198-211](), [auto_round/scheme_entry.py:15-24]()

---

## Core Concepts & Scheme Representation

### The `QuantizationScheme` Dataclass

The central data structure for all quantization configurations is the `QuantizationScheme` dataclass, defined in [auto_round/schemes.py:198-211](). It encapsulates parameters for both weights and activations.

```mermaid
classDiagram
    class QuantizationScheme {
        +int bits
        +int group_size
        +bool sym
        +str data_type
        +Optional~int~ act_bits
        +Optional~int~ act_group_size
        +Optional~bool~ act_sym
        +Optional~str~ act_data_type
        +Optional~bool~ act_dynamic
        +Optional~int~ super_bits
        +Optional~int~ super_group_size
        +Optional~dict~ rotation_config
        +from_dict(config: dict) QuantizationScheme
        +to_dict() dict
        +update_from_dict(config: dict)
        +copy() QuantizationScheme
    }
```

**Diagram: QuantizationScheme Dataclass Structure**

Sources: [auto_round/schemes.py:198-232]()

### Scheme Parameters Reference

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `bits` | `int` | Weight bit-width (2, 3, 4, 5, 6, 8, 16) | `4` |
| `group_size` | `int` | Quantization group size (`-1` = per-channel, `0` = per-tensor) | `128` |
| `sym` | `bool` | Symmetric (`True`) vs. asymmetric (`False`) weight quantization | `True` |
| `data_type` | `str` | Weight data type (`"int"`, `"mx_fp"`, `"nv_fp"`, `"fp8"`) | `"int"` |
| `act_bits` | `int\|None` | Activation bit-width (`None` or `16` = unquantized) | `None` |
| `act_group_size` | `int\|None` | Activation group size | `None` |
| `act_sym` | `bool\|None` | Symmetric activation quantization flag | `None` |
| `act_data_type` | `str\|None` | Activation data type | `None` |
| `act_dynamic` | `bool\|None` | Dynamic per-token activation quantization flag | `None` |
| `super_bits` | `int\|None` | Super quantization bits for double-quantization (e.g., GGUF K-quants) | `None` |
| `super_group_size` | `int\|None` | Super quantization group size | `None` |
| `rotation_config` | `dict\|None` | Hadamard rotation parameters (e.g., QuaRot) | `None` |

Sources: [auto_round/schemes.py:198-211]()

---

## Scheme Resolution and Entry Pipeline

User-facing scheme strings and configuration overrides are resolved through `scheme_entry.py` and `schemes.py`. The entry pipeline normalizes raw inputs, extracts config scheme overrides via `collect_config_scheme_overrides`, and previews resolved attributes using `preview_resolved_attrs`.

```mermaid
graph TD
    UserInput["User_Input_Schemes_And_Config"] --> ResolveEntry["resolve_entry_scheme()<br/>auto_round/scheme_entry.py"]
    ResolveEntry --> ParseScheme["parse_scheme()<br/>auto_round/schemes.py"]
    ParseScheme --> PreviewAttrs["preview_resolved_attrs()<br/>auto_round/scheme_entry.py"]
    PreviewAttrs --> SchemeObj["QuantizationScheme<br/>auto_round/schemes.py"]
    SchemeObj --> Orchestrator["CompressionOrchestrator<br/>auto_round/compressors/orchestrator.py"]
```

**Diagram: Scheme Resolution Data Flow to Code Entities**

Sources: [auto_round/scheme_entry.py:37-84](), [auto_round/scheme_entry.py:152-160]()

---

## Integer Weight-Only Quantization Schemes

Integer weight-only schemes (`WintA16`) compress weights to low-bit integers while preserving 16-bit activations.

### W4A16 & W2A16

- **W4A16**: 4-bit symmetric quantization with group size 128 using the integer data type. Provides the optimal trade-off between model perplexity and memory footprint.
- **W2A16**: 2-bit symmetric quantization. Requires advanced optimization algorithms like AutoRound's sign-gradient descent to recover accuracy from extreme precision loss.

Helper functions in `auto_round/compressors/utils.py` identify these schemes dynamically:

```python
# auto_round/compressors/utils.py
def is_wint_woq(ar):
    return _as_scheme(ar).is_wint_woq()

def is_wint4aint4(ar_or_scheme):
    if isinstance(ar_or_scheme, str):
        return "int4" in ar_or_format.lower()
    return _as_scheme(ar_or_scheme).is_wint4aint4()
```

Sources: [auto_round/compressors/utils.py:79-108](), [auto_round/schemes.py:328-356]()

---

## Floating-Point and Experimental Schemes

AutoRound supports non-integer numerical formats via experimental quantization modules (`auto_round/experimental/qmodules/`).

### MXFP4 and MXFP8 (Microscaling Formats)

- **Configuration**: Uses 4-bit or 8-bit microscaling floating-point formats with a shared exponent scale (`E8M0`) across blocks of 32 elements.
- **Implementation**: Managed by `MXQuantLinearBase` and `MXFP4QuantLinear` in [auto_round/experimental/qmodules/mx.py:48-115]().
- **Dequantization**: Online scaling is performed by multiplying the unpacked float data by the decoded exponent scale:

```python
# auto_round/experimental/qmodules/mx.py
def dequant_mx_tensor(self, packed_data: torch.Tensor, scale: torch.Tensor, target_dtype: torch.dtype = torch.float32):
    scale_float = self._get_float_scale(scale).to(target_dtype)
    unpacked_data = self.unpack_data(packed_data)
    ...
    return data_dequant
```

### NVFP4 (NVIDIA FP4)

- **Configuration**: 4-bit NVIDIA floating-point format (`E2M1`) with group size 16.
- **Implementation**: Provided via `NVFP4QuantLinear` in [auto_round/experimental/qmodules/nvfp4.py](). Often incorporates global scaling factors to optimize dynamic range utilization.

### FP8 Schemes (Static and Block)

- **Configuration**: 8-bit floating point (`E4M3` or `E5M2`).
- **Static**: Employs fixed quantization scales for activations.
- **Block**: Uses per-block scaling structures.

Sources: [auto_round/experimental/qmodules/mx.py:31-150](), [auto_round/experimental/qmodules/nvfp4.py]()

---

## GGUF Quantization Schemes

GGUF formats target `llama.cpp` deployment and implement **double quantization** (quantizing the scale parameters themselves) using `super_bits` and `super_group_size`.

### GGUF Scheme Facts Table

Preset GGUF schemes are registered in `GGUF_SCHEME_FACTS` [auto_round/schemes.py:22-122]():

| Preset Name | Bits | Group Size | Sym | Data Type | Super Bits | Super Group Size |
|-------------|------|------------|-----|-----------|------------|------------------|
| `gguf:q4_0` | 4 | 32 | `True` | `"int"` | `None` | `None` |
| `gguf:q4_1` | 4 | 32 | `False` | `"int_asym_float_zp"` | `None` | `None` |
| `gguf:q4_k` | 4 | 32 | `False` | `"int_asym_dq"` | 6 | 8 |
| `gguf:q6_k` | 6 | 16 | `True` | `"int_sym_dq"` | 8 | 16 |
| `gguf:q2_k` | 2 | 16 | `False` | `"int_asym_dq"` | 4 | 16 |

Sources: [auto_round/schemes.py:22-122](), [auto_round/schemes.py:125-141]()

---

## Function Dispatch and Code Execution Flow

The AutoRound runtime routes quantization tasks by querying the function registry with specific data type identifiers.

```mermaid
graph TD
    Dispatch["get_quant_func()<br/>auto_round/data_type/utils.py"] --> Registry["QUANT_FUNC_WITH_DTYPE<br/>auto_round/data_type/register.py"]
    Registry -->|int_sym| SymInt["quant_tensor_sym()<br/>auto_round/data_type/int.py"]
    Registry -->|mx_fp| MXFP["quant_mx()<br/>auto_round/data_type/mxfp.py"]
    Registry -->|nv_fp| NVFP["nv_fp4()<br/>auto_round/data_type/nvfp.py"]
    Registry -->|fp8_sym| FP8["quant_fp8_sym()<br/>auto_round/data_type/fp8.py"]
```

**Diagram: Quantization Function Dispatch Architecture**

Sources: [auto_round/data_type/utils.py](), [auto_round/data_type/register.py:17-20]()

---

# Page: Layer Configuration

# Layer Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/compressors/layer_config_resolver.py](auto_round/compressors/layer_config_resolver.py)
- [auto_round/export/formats/backends/llm_compressor.py](auto_round/export/formats/backends/llm_compressor.py)
- [test/unit/common/models/test_bagel.py](test/unit/common/models/test_bagel.py)
- [test/unit/common/models/test_omni_model.py](test/unit/common/models/test_omni_model.py)
- [test/unit/common/models/test_special_model_handler.py](test/unit/common/models/test_special_model_handler.py)
- [test/unit/common/utils/test_apply.py](test/unit/common/utils/test_apply.py)
- [test/unit/common/utils/test_layer_config_resolver.py](test/unit/common/utils/test_layer_config_resolver.py)
- [test/unit/common/utils/test_utils.py](test/unit/common/utils/test_utils.py)

</details>



This page details how AutoRound configures quantization on a per-layer basis, handles regex patterns, resolves conflicting overrides, and applies constraints via `auto_round/compressors/layer_config_resolver.py` [auto_round/compressors/layer_config_resolver.py:1-41]().

---

## Overview

Per-layer configuration allows fine-grained overrides of global quantization schemes for individual layers, submodules, or bulk groups. AutoRound manages this through the configuration resolution pipeline, ensuring that custom bit-widths, data types (`int`, `mx_fp`, `nv_fp`), and group sizes are properly validated and translated into model attributes.

Sources: [auto_round/compressors/layer_config_resolver.py:1-41]()

---

## Configuration Architecture & Resolution Flow

The core entry point for resolving layer configurations is `resolve_layer_config()` (and associated helpers in `auto_round/compressors/layer_config_resolver.py`), which takes user-supplied dictionaries or regex patterns and merges them with global schemes.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserConfig["User layer_config Dictionary"]
        GlobalScheme["Global Quantization Scheme"]
    end

    subgraph "Code Entity Space"
        RC["resolve_layer_config()"]
        ERC["extract_regex_config()"]
        ALCS["apply_layer_config_special_cases()"]
        APM["apply_plan_to_model()"]
    end

    UserConfig --> RC
    GlobalScheme --> RC
    RC --> ERC
    ERC --> ALCS
    ALCS --> APM

    subgraph "Model Modules"
        Model["torch.nn.Module hierarchy"]
    end

    APM --> Model
```

**Figure 1**: Natural language configuration mapped to code entities during resolution and application.

Sources: [auto_round/compressors/layer_config_resolver.py:42-115](), [test/unit/common/utils/test_layer_config_resolver.py:26-41]()

---

## Special Layer Handling and Constraints

The function `apply_layer_config_special_cases()` inspects models and applies model-specific rules such as `lm_head` inclusion/exclusion, tie-word-embedding checks, and hardware shape divisibility constraints [auto_round/compressors/layer_config_resolver.py:42-115]().

### Key Special Rules

1. **Language Model Head (`lm_head`)**: Discovered via `get_lm_head_name(model)` [auto_round/compressors/layer_config_resolver.py:54](). If `tie_word_embeddings` is enabled and GGUF export is not used, `quant_lm_head` is forced to `False` with a warning [auto_round/compressors/layer_config_resolver.py:57-64]().
2. **Shape Divisibility for MX/NV Floating Point**: Microscaling (`mx_fp`) and NVIDIA (`nv_fp`) formats require weight dimensions to be divisible by the `group_size` [auto_round/compressors/layer_config_resolver.py:85-89](). If dimensions fail this check, the layer is automatically forced to 16-bit floating point (`fixed_by_user=True`) [auto_round/compressors/layer_config_resolver.py:90-94]().
3. **AWQ Unservable Layers**: When exporting to AutoAWQ (`export_to_awq=True`), unservable layers are re-marked using `mark_awq_unservable_layers` [auto_round/compressors/layer_config_resolver.py:77-83]().

Sources: [auto_round/compressors/layer_config_resolver.py:42-115]()

---

## Regex Pattern Matching and Safetensor Discovery

AutoRound supports regex patterns in `layer_config` to match groups of layers (e.g., `model.layers.*\.self_attn\.q_proj`). 

### Safetensor Layer Name Fallback

Some tensors present in checkpoint files (such as Multi-Token Prediction / MTP layers) may exist on disk in safetensor files but are not instantiated directly in `transformers` model modules [auto_round/compressors/layer_config_resolver.py:117-127](). `_get_safetensor_layer_names_not_in_model()` inspects `model.config.name_or_path` and reads `model.safetensors.index.json` or `model.safetensors` to ensure regex patterns can still match uninstantiated checkpoint tensors [auto_round/compressors/layer_config_resolver.py:128-164]().

Sources: [auto_round/compressors/layer_config_resolver.py:117-164]()

---

## Explicit Validation and Asymmetric Constraints

Layer configuration enforces strict data-type and quantization parameter validation [auto_round/compressors/layer_config_resolver.py:42-164](), [test/unit/common/utils/test_layer_config_resolver.py:83-166]().

- **8-Bit Asymmetric Restriction**: Explicit 8-bit asymmetric entries (`sym=False`, `bits=8`) are generally prohibited for native formats unless explicitly allowed via backend support (such as `llm_compressor`) or the `AR_ALLOW_W8_ASYM` environment variable [test/unit/common/utils/test_layer_config_resolver.py:83-166]().
- **Attribute Write Boundary**: The resolved configuration plan is applied to modules exclusively through `apply_plan_to_model()`, ensuring non-target module attributes (such as a grouped RMSNorm's own `group_size` attribute) are never accidentally overwritten or deleted [test/unit/common/utils/test_apply.py:23-65]().

Sources: [auto_round/compressors/layer_config_resolver.py:26](), [test/unit/common/utils/test_layer_config_resolver.py:83-166](), [test/unit/common/utils/test_apply.py:23-65]()

---

# Page: AutoScheme System

# AutoScheme System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/auto_scheme/__init__.py](auto_round/auto_scheme/__init__.py)
- [auto_round/auto_scheme/delta_loss.py](auto_round/auto_scheme/delta_loss.py)
- [auto_round/auto_scheme/gen_auto_scheme.py](auto_round/auto_scheme/gen_auto_scheme.py)
- [auto_round/auto_scheme/utils.py](auto_round/auto_scheme/utils.py)
- [auto_round/envs.py](auto_round/envs.py)
- [auto_round/scheme_entry.py](auto_round/scheme_entry.py)
- [auto_round/utils/offload.py](auto_round/utils/offload.py)
- [docs/auto_scheme_acc.md](docs/auto_scheme_acc.md)
- [docs/environments.md](docs/environments.md)
- [docs/environments_CN.md](docs/environments_CN.md)
- [test/unit/common/core/test_entry_scheme_unification.py](test/unit/common/core/test_entry_scheme_unification.py)
- [test/unit/common/core/test_init.py](test/unit/common/core/test_init.py)
- [test/unit/common/utils/test_offload_helpers.py](test/unit/common/utils/test_offload_helpers.py)

</details>



## Purpose and Scope

The AutoScheme system provides automatic mixed-precision bit allocation for model quantization. It analyzes layer sensitivity and assigns different quantization schemes (e.g., W2A16, W4A16, W8A16) to different layers to achieve a target average bitwidth while maximizing model accuracy. This system is particularly effective for achieving high compression ratios (e.g., 3.5 bits) by preserving precision in sensitive layers while aggressively quantizing others.

For information about the base quantization schemes that AutoScheme selects from, see [Quantization Schemes](4.1). For manual per-layer configuration, see [Layer Configuration](4.2).

Sources: [auto_round/auto_scheme/gen_auto_scheme.py:29-138](), [auto_round/auto_scheme/delta_loss.py:78-78]()

---

## System Architecture

AutoScheme operates as a configuration layer between the user and the core quantization engine. It intercepts the standard quantization flow to perform sensitivity analysis and generate per-layer quantization configurations.

### AutoScheme in the Quantization Pipeline

```mermaid
graph TB
    subgraph "Natural Language & User Intent"
        USER["User Intent: Quantize to 3.5 bits using GGUF options"]
    end
    
    subgraph "Code Entity Space: Configuration"
        AS["class AutoScheme (auto_scheme/gen_auto_scheme.py)"]
        GS["class GenScheme (auto_scheme/gen_auto_scheme.py)"]
    end
    
    subgraph "Code Entity Space: Execution"
        DL["delta_loss.py: gen_layer_config()"]
        ALLOC["utils.py: compute_avg_bits_for_scheme()"]
        WRAP["class AutoSchemeWrapperLinear (delta_loss.py)"]
    end
    
    subgraph "Code Entity Space: Output"
        LC["dict: layer_config (Passed to AutoRound.quantize)"]
    end
    
    USER --> AS
    AS --> GS
    GS --> DL
    DL --> WRAP
    DL --> ALLOC
    ALLOC --> LC
    
    style AS fill:none
    style GS fill:none
    style LC fill:none
    style WRAP fill:none
```

**Diagram: AutoScheme Flow**

The system transforms a high-level target (average bits) into concrete per-layer quantization decisions through sensitivity analysis and constraint satisfaction.

Sources: [auto_round/auto_scheme/gen_auto_scheme.py:29-138](), [auto_round/auto_scheme/delta_loss.py:78-78]()

---

## Core Components

### AutoScheme Configuration Class

The `AutoScheme` class is a dataclass that encapsulates all configuration for automatic mixed-precision quantization. It supports deduplication of options to ensure identical schemes (like different GGUF variants with same bitwidths) aren't profiled twice [auto_round/auto_scheme/gen_auto_scheme.py:51-84]().

```mermaid
classDiagram
    class AutoScheme {
        +float avg_bits
        +Union options
        +Iterable shared_layers
        +str method
        +bool ignore_scale_zp_bits
        +int batch_size
        +int nsamples
        +int seqlen
        +str dataset
        +device_map
        +bool enable_torch_compile
        +bool low_gpu_mem_usage
        +bool low_cpu_mem_usage
        +__post_init__()
    }
    
    class GenScheme {
        +AutoScheme auto_scheme
        +Module model
        +Iterable quant_layer_names
        +dict fixed_layer_scheme
        +str dataset
        +device_map
        +tokenizer
        +bool enable_torch_compile
        +_check_configs()
        +compute_avg_bit_range()
        +get_layer_config()
    }
    
    AutoScheme --> GenScheme : configures
```

**Diagram: AutoScheme Class Structure**

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `avg_bits` | float | Target average bitwidth across all quantized layers. |
| `options` | str/list | Quantization schemes to choose from (e.g., "W2A16,W4A16,W8A16"). |
| `shared_layers` | Iterable | Groups of layers that must use the same scheme [auto_round/auto_scheme/utils.py:285-357](). |
| `method` | str | Sensitivity analysis method (default: "default" maps to delta-loss). |
| `nsamples` | int | Number of calibration samples. Overridable by `AR_AUTO_SCHEME_NSAMPLES` [auto_round/envs.py:95-95](). |
| `batch_size` | int | Batch size for profiling. Overridable by `AR_AUTO_SCHEME_BATCH_SIZE` [auto_round/envs.py:99-99](). |
| `low_cpu_mem_usage`| bool | Enables disk-streaming of model blocks to save CPU RAM [auto_round/auto_scheme/gen_auto_scheme.py:42-42](). |

Sources: [auto_round/auto_scheme/gen_auto_scheme.py:29-49](), [auto_round/envs.py:92-106]()

### GenScheme Generator Class

The `GenScheme` class orchestrates the scheme generation process. It validates configurations, performs sensitivity analysis, and produces the final layer-wise quantization configuration.

**Key Methods:**

- `_check_configs()` [auto_round/auto_scheme/gen_auto_scheme.py:126-163](): Validates that `avg_bits` target is achievable given the scheme options. It raises a `ValueError` if the target is outside the range defined by the minimum and maximum available options.
- `get_layer_config()` [auto_round/auto_scheme/gen_auto_scheme.py:165-174](): Dispatches to the sensitivity analysis method (registered in `AUTO_SCHEME_METHODS`) and returns layer configs.

Sources: [auto_round/auto_scheme/gen_auto_scheme.py:87-174]()

---

## Bit Allocation Algorithm

AutoScheme uses a sensitivity-based approach to allocate bits across layers, primarily utilizing gradient and activation scoring to determine importance.

### Sensitivity Scoring (Delta Loss)

AutoScheme employs specialized wrappers to track sensitivity during a calibration pass.
- `AutoSchemeWrapperLinear`: Tracks `weight_score` and `act_score` by registering backward hooks on the `qdq` functions [auto_round/auto_scheme/delta_loss.py:87-124]().
- `mix_score`: A combination of weight and activation sensitivity used to rank layers for bit allocation [auto_round/auto_scheme/delta_loss.py:116-116]().
- **Backward Hooks**: The system uses `save_grad` hooks to accumulate scores from `|grad * (x - qdq_x)|` for activations [auto_round/auto_scheme/delta_loss.py:141-161]() and weights [auto_round/auto_scheme/delta_loss.py:184-194]().

### Sensitivity Analysis Implementation

```mermaid
graph TB
    subgraph "Code Entity: auto_round/auto_scheme/delta_loss.py"
        WRAP["AutoSchemeWrapperLinear (Wraps torch.nn.Linear)"]
        HOOK["backward_hook: save_grad()"]
        SCORE["mix_score = weight_score + act_score"]
    end

    subgraph "Process Flow"
        FWD["Forward Pass: Compute qdq_x and x_diff"]
        BWD["Backward Pass: grad * x_diff"]
        ACC["Accumulate Scores"]
    end

    WRAP --> FWD
    FWD --> BWD
    BWD --> HOOK
    HOOK --> ACC
    ACC --> SCORE
    
    style WRAP fill:none
    style HOOK fill:none
    style SCORE fill:none
```

**Diagram: Sensitivity Analysis Code Path**

Sources: [auto_round/auto_scheme/delta_loss.py:87-194]()

### Bitwidth Calculation

AutoScheme computes the effective bitwidth for each layer considering weights, scales, and zero-points.

**Implementation:** [auto_round/auto_scheme/utils.py:168-212]()

**Formula Logic:**
For a layer with `n_param` parameters, `bits` bitwidth, and `group_size`:
- It calculates `weight_bits * n_param`.
- It adds overhead for scales and zero-points based on `group_size`, `data_type`, and `super_group_size` (for double quantization) [auto_round/auto_scheme/utils.py:186-204]().
- If `ignore_scale_zp_bits` is True, it only considers the base weight bits [auto_round/auto_scheme/utils.py:194-195]().

Sources: [auto_round/auto_scheme/utils.py:168-212]()

---

## Shared Layer Constraints

Some inference frameworks fuse certain layers (QKV attention, MoE experts) for performance. AutoScheme supports constraining these layers to use identical schemes.

### Shared Layer Resolution

The `parse_shared_layers` function processes user-defined constraints into groups of layers [auto_round/auto_scheme/utils.py:285-357]().

**Pattern matching rules:**
1. **Regex match**: Uses regex patterns (e.g., `.*\.self_attn\.q_proj`) to match layers across blocks [auto_round/auto_scheme/utils.py:313-314]().
2. **MoE Expert Grouping**: `build_expert_groups` automatically identifies expert layers in MoE models to ensure experts within the same block share quantization parameters [auto_round/auto_scheme/utils.py:239-282]().

Sources: [auto_round/auto_scheme/utils.py:239-357]()

---

## Memory Optimization: Disk Streaming

For very large models that exceed available CPU RAM, AutoScheme supports disk-streaming via the `AR_DISK_STREAM_MODEL` environment variable [auto_round/envs.py:121-121]().

When enabled, the model is built as a meta-device skeleton. AutoScheme uses `OffloadManager` to stream blocks from disk during the sensitivity scoring phase [auto_round/utils/offload.py:110-144]().
- `materialize_module`: Loads a block's weights from safetensors into memory only when needed for scoring.
- `free_module`: Replaces weights with empty tensors (meta-like) after the block is processed to reclaim memory [auto_round/utils/offload.py:145-181]().

Sources: [auto_round/envs.py:121-121](), [auto_round/utils/offload.py:17-44]()

---

## Code Entity Reference

### Key Files

| File | Purpose |
|------|---------|
| `auto_round/auto_scheme/gen_auto_scheme.py` | Core `AutoScheme` and `GenScheme` logic [auto_round/auto_scheme/gen_auto_scheme.py:1-174](). |
| `auto_round/auto_scheme/delta_loss.py` | Implementation of sensitivity analysis and scoring wrappers [auto_round/auto_scheme/delta_loss.py:1-194](). |
| `auto_round/auto_scheme/utils.py` | Utilities for bit calculation, scheme application, and shared layer parsing [auto_round/auto_scheme/utils.py:1-357](). |
| `auto_round/envs.py` | Environment variable management for AutoScheme (samples, batch size, cache) [auto_round/envs.py:92-110](). |
| `auto_round/utils/offload.py` | `OffloadManager` for CPU RAM optimization during profiling [auto_round/utils/offload.py:1-61](). |

### Key Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `compute_avg_bits_for_scheme` | [auto_round/auto_scheme/utils.py:90-136]() | Compute average bits for a specific scheme configuration. |
| `compute_layer_bits` | [auto_round/auto_scheme/utils.py:168-212]() | Calculate bits for a single layer including overhead. |
| `apply_quant_scheme` | [auto_round/auto_scheme/utils.py:43-65]() | Apply a scheme dictionary to specific layers in a model. |
| `parse_shared_layers` | [auto_round/auto_scheme/utils.py:285-357]() | Resolve shared layer constraints using patterns. |
| `build_expert_groups` | [auto_round/auto_scheme/utils.py:239-282]() | Group MoE experts to ensure uniform quantization within blocks. |

Sources: [auto_round/auto_scheme/gen_auto_scheme.py](), [auto_round/auto_scheme/delta_loss.py](), [auto_round/auto_scheme/utils.py](), [auto_round/envs.py](), [auto_round/utils/offload.py]()

---

# Page: Quantization Pipeline

# Quantization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/algorithms/block_runner.py](auto_round/algorithms/block_runner.py)
- [auto_round/algorithms/composer.py](auto_round/algorithms/composer.py)
- [auto_round/algorithms/quantization/base.py](auto_round/algorithms/quantization/base.py)
- [auto_round/algorithms/quantization/rtn/quantizer.py](auto_round/algorithms/quantization/rtn/quantizer.py)
- [auto_round/algorithms/quantization/sign_round/config.py](auto_round/algorithms/quantization/sign_round/config.py)
- [auto_round/algorithms/quantization/sign_round/quantizer.py](auto_round/algorithms/quantization/sign_round/quantizer.py)
- [auto_round/algorithms/quantization/sign_roundv2/quantizer.py](auto_round/algorithms/quantization/sign_roundv2/quantizer.py)
- [auto_round/algorithms/transforms/base.py](auto_round/algorithms/transforms/base.py)
- [auto_round/algorithms/transforms/hadamard/apply.py](auto_round/algorithms/transforms/hadamard/apply.py)
- [auto_round/algorithms/transforms/hadamard/config.py](auto_round/algorithms/transforms/hadamard/config.py)
- [auto_round/algorithms/transforms/member.py](auto_round/algorithms/transforms/member.py)
- [auto_round/algorithms/transforms/spinquant/apply.py](auto_round/algorithms/transforms/spinquant/apply.py)
- [auto_round/algorithms/transforms/spinquant/preprocessor.py](auto_round/algorithms/transforms/spinquant/preprocessor.py)
- [auto_round/algorithms/transforms/spinquant/training.py](auto_round/algorithms/transforms/spinquant/training.py)
- [auto_round/calibration/inputs.py](auto_round/calibration/inputs.py)
- [auto_round/compressors/orchestrator.py](auto_round/compressors/orchestrator.py)
- [auto_round/utils/device_manager.py](auto_round/utils/device_manager.py)
- [docs/rotation_details.md](docs/rotation_details.md)
- [test/unit/common/algorithms/test_autocast_context.py](test/unit/common/algorithms/test_autocast_context.py)
- [test/unit/common/algorithms/test_signroundv2_loss.py](test/unit/common/algorithms/test_signroundv2_loss.py)
- [test/unit/common/compressors/test_reference_output.py](test/unit/common/compressors/test_reference_output.py)
- [test/unit/common/core/test_pipeline_fast.py](test/unit/common/core/test_pipeline_fast.py)

</details>





The quantization pipeline is the core execution engine of AutoRound. It manages the end-to-end process of transforming a high-precision model into a quantized one, encompassing calibration, block-wise optimization, and weight packing. The pipeline is designed to be memory-efficient, supporting large-scale models through sequential block processing and sophisticated device offloading.

---

## Overview

The pipeline is managed by the `BaseOrchestrator` [auto_round/compressors/orchestrator.py:68-185]() (subclass of `BaseOrchestrator`) and its specialized subclasses (e.g., `BaseCompressor`). It follows a structured lifecycle that involves:

- Resolving the quantization scheme and algorithm configurations.
- Running the calibration phase to collect activation statistics.
- Performing block-by-block quantization and weight tuning.
- Exporting the final quantized model in the desired format.

**Key Components:**

- **QuantizationPipeline**: Orchestrates a composition of pre-processing transforms (e.g., rotations, AWQ smoothing) and a terminal block quantizer [auto_round/algorithms/composer.py:87-153]().
- **BaseQuantizer**: Abstract base class for quantization algorithms implementing lifecycle hooks around block tuning [auto_round/algorithms/quantization/base.py:37-146]().
- **Quantizer Implementations**: Concrete quantizers like `SignRoundQuantizer`, `RTNQuantizer`, and their optimized variants handle algorithm-specific weight tuning [auto_round/algorithms/quantization/sign_round/quantizer.py:46-160](), [auto_round/algorithms/quantization/rtn/quantizer.py:34-153]().
- **Wrapper System**: Dynamically wraps linear layers with `WrapperLinear` or `wrapper_block` to expose learnable rounding and quantization parameters during tuning [auto_round/wrapper.py:33-47](), [auto_round/algorithms/quantization/sign_round/quantizer.py:67-124]().
- **ShardWriter**: Supports immediate packing and saving of quantized blocks to minimize peak memory footprint during tuning [auto_round/compressors/shard_writer.py:34-40]().

The pipeline supports multi-algorithm composition, calibration data handling, and device-aware memory management to scale to large transformer models.

Sources: [auto_round/compressors/orchestrator.py:68-185](), [auto_round/algorithms/composer.py:87-153](), [auto_round/algorithms/quantization/base.py:37-146](), [auto_round/algorithms/quantization/sign_round/quantizer.py:46-160](), [auto_round/algorithms/quantization/rtn/quantizer.py:34-153](), [auto_round/wrapper.py:33-47](), [auto_round/compressors/shard_writer.py:34-40]()

---

## Pipeline Architecture

The quantization pipeline is structured to allow a configurable sequence of transformations and quantization algorithms to be applied per block. It separates calibration, tuning, and packing stages cleanly.

### Top-Level Workflow

```mermaid
graph TD
    subgraph "Orchestrator Lifecycle (BaseOrchestrator)"
        A["resolve_scheme()"] --> B["calib()"]
        B --> C["quantize()"]
        C --> D["finalize_run()"]
    end

    subgraph "Quantization Engine"
        C --> E["QuantizationPipeline.quantize()"]
        E --> F["apply_transforms()"]
        F --> G["BaseQuantizer.quantize_block()"]
    end

    subgraph "Tuning Mechanism (SignRound example)"
        G --> H["wrapper_block()"]
        H --> I["WrapperLinear (learnable params)"]
        I --> J["SignSGD / Adam optimizer"]
        J --> K["unwrapper_block()"]
    end

    subgraph "Storage"
        K --> L["ShardWriter.save_module()"]
    end

    style A fill:#f9f,stroke:#333,stroke-width:1px
    style B fill:#ff9,stroke:#333,stroke-width:1px
    style C fill:#9ff,stroke:#333,stroke-width:1px
    style D fill:#9ff,stroke:#333,stroke-width:1px
```

### Mapping System Names to Code Entities

```mermaid
flowchart TD
    Orchestrator["BaseOrchestrator / CompressionOrchestrator\n(auto_round/compressors/orchestrator.py)"]
    Pipeline["AlgorithmComposer / QuantizationPipeline\n(auto_round/algorithms/composer.py)"]
    Quantizer["BaseQuantizer & SignRoundQuantizer / RTNQuantizer\n(auto_round/algorithms/quantization/base.py)\n(auto_round/algorithms/quantization/sign_round/quantizer.py)\n(auto_round/algorithms/quantization/rtn/quantizer.py)"]
    Wrappers["wrapper_block() / WrapperLinear\n(auto_round/wrapper.py)\n(auto_round/algorithms/quantization/sign_round/quantizer.py)"]
    Optimizer["SignSGD / Adam Optimizer"]
    Sharding["ShardWriter\n(auto_round/compressors/shard_writer.py)"]

    Orchestrator --> Pipeline
    Pipeline --> Quantizer
    Quantizer --> Wrappers
    Wrappers --> Optimizer
    Quantizer --> Sharding
```

Sources: [auto_round/compressors/orchestrator.py:68-185](), [auto_round/algorithms/composer.py:87-153](), [auto_round/algorithms/quantization/base.py:37-146](), [auto_round/algorithms/quantization/sign_round/quantizer.py:46-160](), [auto_round/algorithms/quantization/rtn/quantizer.py:34-153](), [auto_round/wrapper.py:33-47](), [auto_round/compressors/shard_writer.py:34-40]()

---

## Calibration Phase

Calibration is a mandatory phase for data-driven quantization algorithms, such as SignRound and AWQ, to collect activation statistics needed for tuning quantization parameters.

### Steps:

1. **Hook Registration**:  
   Quantizers register forward hooks on layers to capture input activation ranges or intermediate statistics (e.g., imatrix) during the FP model forward pass [auto_round/algorithms/quantization/base.py:61-75](), [auto_round/algorithms/quantization/rtn/quantizer.py:88-113](). The hooks collect data needed to guide later quantization decisions.

2. **Preprocessing Calibration Inputs**:  
   Cached calibration inputs are preprocessed and moved onto the appropriate device with correct dtype adjustments based on AMP settings or model type (diffusion/non-diffusion) [auto_round/calibration/inputs.py:66-109](). This ensures consistency during repeated forward passes on blocks.

3. **Activation Statistics Aggregation**:  
   For advanced RTN quantization, the `imatrix` statistic (sum of squared activations) is collected and normalized to inform quantization grid placement across grouped experts or layers [auto_round/algorithms/quantization/rtn/quantizer.py:94-113](). This reduces quantization error by adapting scale search.

4. **Handling Specialized Models and Inputs**:  
   Models with MoE layers or multimodal inputs impose additional constraints on batch size, input shapes, or calibration data preparation. The orchestrator supports specialized input shaping and batch size reductions for such models [auto_round/compressors/orchestrator.py:124-163]().

5. **FP8 Static Calibration**:  
   If FP8 static quantization is used, specific calibration contexts for attention and kv-cache scaling might be employed to tune relevant parameters during the calibration phase.

Sources: [auto_round/algorithms/quantization/base.py:61-75](), [auto_round/algorithms/quantization/rtn/quantizer.py:88-113](), [auto_round/calibration/inputs.py:66-109](), [auto_round/compressors/orchestrator.py:124-163]()

---

## Algorithm Pipeline

The quantization pipeline supports multiple algorithms through the `AlgorithmComposer`, which combines pre-quantization transforms with a terminal quantizer.

| Algorithm        | Key Class                   | Description                                                 |
|------------------|-----------------------------|-------------------------------------------------------------|
| **RTN**          | `RTNQuantizer`              | Zero-shot Round-To-Nearest baseline quantization [auto_round/algorithms/quantization/rtn/quantizer.py:36-76]() |
| **Optimized RTN** | `OptimizedRTNQuantizer`     | RTN enhanced with imatrix-informed scale adjustment [auto_round/algorithms/quantization/rtn/quantizer.py:79-153]() |
| **SignRound**    | `SignRoundQuantizer`         | Gradient-based sign SGD optimizer for quantizing weights [auto_round/algorithms/quantization/sign_round/quantizer.py:46-160]() |
| **SignRoundV2**  | `SignRoundV2Quantizer`       | Improved SignRound supporting GGUF double quant and optimized init scales [auto_round/algorithms/quantization/sign_roundv2/quantizer.py:15-163]() |
| **AWQ**          | AWQ preprocessor + quantizer  | Weight smoothing and adaptive quantization preprocessor, combined in pipeline [auto_round/algorithms/composer.py:87-153]() |
| **Rotation (SpinQuant/QuaRot)** | SpinQuantConfig / RotationPreprocessor | Orthogonal rotations to reduce quantization error for weights and activations [auto_round/algorithms/transforms/spinquant/preprocessor.py] |

### AlgorithmComposer and Preprocessors

The `AlgorithmComposer` builds an ordered list of preprocessors and exactly one quantizer from a list of configs. It manages the composition and scheduling of these algorithms, handling any rotations or weight transforms before the quantizer runs [auto_round/algorithms/composer.py:87-153]().

### Tuning Loop (for SignRound-like algorithms)

If tuning iterations (`iters > 0`) are configured, the pipeline runs a per-block tuning loop:

- **Block Forward Pass**: Executes forward on blocks using cached calibration inputs, optionally with AMP autocasting [auto_round/compressors/utils.py:109-172]().

- **Loss Computation**: Uses loss functions such as MSE or KL between quantized and FP outputs, optionally masked by valid tokens to focus training [auto_round/algorithms/quantization/sign_round/quantizer.py:133-158]().

- **Sign-Based Optimizer**: Applies sign SGD or Adam optimization steps on learnable rounding parameters exposed via `WrapperLinear` [auto_round/algorithms/quantization/sign_round/quantizer.py:47-73]().

This loop refines quantization parameters to minimize output fidelity loss before final block packing.

Sources: [auto_round/algorithms/quantization/rtn/quantizer.py:36-153](), [auto_round/algorithms/quantization/sign_round/quantizer.py:46-160](), [auto_round/algorithms/quantization/sign_roundv2/quantizer.py:15-163](), [auto_round/algorithms/composer.py:87-153](), [auto_round/compressors/utils.py:109-172]()

---

## RTN Mode

Round-To-Nearest (RTN) quantization is a rapid quantization approach with minimal or no tuning iterations (`iters=0`).

- **Zero-Shot RTNQuantizer**: Quantizes weights by simple rounding rules without gradient-based tuning. It iterates over all layers marked for quantization and applies RTN rounding [auto_round/algorithms/quantization/rtn/quantizer.py:36-76]().

- **Optimized RTNQuantizer**: Enhances RTN with imatrix statistics for sensitivity-aware scale selection. It collects activation squares during calibration, normalizes them, and batches similar expert projections to optimize runtime efficiency [auto_round/algorithms/quantization/rtn/quantizer.py:79-153]().

- **Embedding Quantization**: Handled by `BaseQuantizer.quantize_embedding_layer()`, primarily for GGUF format support. Most schemes skip embeddings [auto_round/algorithms/quantization/base.py:78-145]().

RTN mode provides a fast fallback or baseline quantization scheme that requires no calibration optimization loop.

Sources: [auto_round/algorithms/quantization/rtn/quantizer.py:36-153](), [auto_round/algorithms/quantization/base.py:78-145]()

---

## Data Flow and Module Lifecycle

During tuning, each transformer block is quantized sequentially. The pipeline replaces heavy FP layers with wrapped modules exposing learnable quantization parameters, executes tuning, then unwraps and packs weights to reduce memory consumption.

### Module Transformation Flow

```mermaid
graph LR
    FP_LAYER["torch.nn.Linear / Conv1D / Conv1DTransposed"]
    TRANSFORMS["Pre-Quantization Transforms\n(e.g. AWQ Smooth, Rotation)"]
    WRAPPER["WrapperLinear / wrapper_block\n(learnable quant params)"]
    QUANTIZER["Quantization Algorithm\n(SignRound, RTN)"]
    PACKED_LAYER["QuantLinear / Packed weights"]
    
    FP_LAYER --> TRANSFORMS
    TRANSFORMS --> WRAPPER
    WRAPPER --> QUANTIZER
    QUANTIZER --> PACKED_LAYER
```

After tuning, the quantized weight and associated scale and zero-point parameters are stored in a memory-efficient format by replacing wrapped layers with `QuantLinear` modules or equivalents.

### Immediate Saving (ShardWriter)

Large models require minimizing memory usage. The pipeline can immediately save quantized blocks to disk upon tuning completion using the `ShardWriter`. This enables eviction of full FP weights from GPU memory and keeps only the currently tuned block resident, enabling very large model quantization with modest VRAM [auto_round/compressors/shard_writer.py:34-40]().

Sources: [auto_round/wrapper.py:33-47](), [auto_round/algorithms/pipeline.py:22-24](), [auto_round/compressors/shard_writer.py:34-40]()

---

## Specialized Model Handling

### Multimodal Model Support

Some multimodal large language models (MLLMs) such as `llava`, `qwen2_vl`, and `phi3_v` impose batch size limits or special input constraints that the orchestrator respects during calibration and tuning [auto_round/special_model_handler.py:24-34](). This affects input preprocessing and block input management.

### Model-Type Resolution

The pipeline includes logic to resolve ambiguous model types dynamically. For example, a `MiMoAudioModel` may masquerade as `qwen2`, requiring resolution to `mimo_audio` for accurate calibration and quantization [auto_round/utils/model.py:48-70]().

Sources: [auto_round/special_model_handler.py:24-34](), [auto_round/utils/model.py:48-70]()

---

# Summary Table of Core Classes and Files

| Component              | Purpose                                              | Location in Codebase                          |
|------------------------|------------------------------------------------------|----------------------------------------------|
| `CompressionOrchestrator` | High-level control and lifecycle of quantization       | `auto_round/compressors/orchestrator.py`    |
| `AlgorithmComposer`       | Composes preprocessing + quantizer modules            | `auto_round/algorithms/composer.py`          |
| `BaseQuantizer`           | Abstract terminal quantization algorithm base class   | `auto_round/algorithms/quantization/base.py` |
| `SignRoundQuantizer`      | Sign gradient descent tuning quantizer                 | `auto_round/algorithms/quantization/sign_round/quantizer.py` |
| `RTNQuantizer`            | Zero-shot RTN quantizer                                | `auto_round/algorithms/quantization/rtn/quantizer.py`          |
| `WrapperLinear` & `wrapper_block` | Layer wrappers enabling learnable quant params           | `auto_round/wrapper.py`                        |
| `ShardWriter`             | Saving quantized tensors immediately to reduce memory | `auto_round/compressors/shard_writer.py`     |

---

This completes the detailed technical overview of the AutoRound Quantization Pipeline, covering the algorithm lifecycle, calibration, tuning, block handling, and RTN mode.

Sources:  
[auto_round/compressors/orchestrator.py:68-185](),  
[auto_round/algorithms/composer.py:87-153](),  
[auto_round/algorithms/quantization/base.py:37-146](),  
[auto_round/algorithms/quantization/sign_round/quantizer.py:46-160](),  
[auto_round/algorithms/quantization/rtn/quantizer.py:34-153](),  
[auto_round/calibration/inputs.py:66-109](),  
[auto_round/compressors/shard_writer.py:34-40](),  
[auto_round/wrapper.py:33-47](),  
[auto_round/special_model_handler.py:24-34](),  
[auto_round/utils/model.py:48-70]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/__main__.py](auto_round/__main__.py)
- [auto_round/cli/main.py](auto_round/cli/main.py)
- [auto_round/cli/parser.py](auto_round/cli/parser.py)
- [auto_round/compressors/diffusion/eval.py](auto_round/compressors/diffusion/eval.py)
- [auto_round/eval/eval_cli.py](auto_round/eval/eval_cli.py)
- [auto_round/eval/evaluation.py](auto_round/eval/evaluation.py)
- [test/e2e/test_cuda/conftest.py](test/e2e/test_cuda/conftest.py)
- [test/e2e/test_cuda/test_sglang_throughput.py](test/e2e/test_cuda/test_sglang_throughput.py)
- [test/e2e/test_cuda/test_vllm_throughput.py](test/e2e/test_cuda/test_vllm_throughput.py)
- [test/unit/common/advanced/test_evaluation_functions.py](test/unit/common/advanced/test_evaluation_functions.py)
- [test/unit/common/models/test_audio_model.py](test/unit/common/models/test_audio_model.py)
- [test/unit/common/utils/test_cli_usage.py](test/unit/common/utils/test_cli_usage.py)
- [test/unit/test_cuda/algorithms/test_alg_ext.py](test/unit/test_cuda/algorithms/test_alg_ext.py)

</details>



This page provides a high-level overview of the AutoRound Command Line Interface (CLI). The CLI serves as the primary entry point for users to quantize, export, and evaluate models directly from the terminal without writing custom Python scripts. 

For deep technical details, see the child pages:
- **[CLI Architecture](#5.1)** — Detailed breakdown of subcommand routing, argument parsing, and entry point registration.
- **[CLI Argument Reference](#5.2)** — Comprehensive reference for all CLI flags, scheme/format settings, and environment variables.

---

## Overview of CLI Entry Points

AutoRound exposes several console script entry points defined in package configuration (`__main__.py` and `setup.py`), which all route through the central runner logic in `auto_round/cli/main.py` [auto_round/__main__.py:15-20](). These entry points map directly to different quantization recipes and trade-offs between accuracy, speed, and memory consumption.

```mermaid
flowchart TD
    subgraph "Console Scripts [auto_round/__main__.py]"
        AR["auto-round"]
        ARB["auto-round-best"]
        ARL["auto-round-light"]
        ARR["auto-round-rtn"]
        ARE["auto-round-eval"]
    end

    subgraph "CLI Main Dispatch [auto_round/cli/main.py]"
        Run["run()"]
        RunBest["run_best()"]
        RunLight["run_light()"]
        RunRTN["run_rtn()"]
        RunEval["run_eval()"]
    end

    AR --> Run
    ARB --> RunBest
    ARL --> RunLight
    ARR --> RunRTN
    ARE --> RunEval
```
Sources: [auto_round/__main__.py:15-20](), [auto_round/cli/main.py:1-20]()

---

## Command Variants and Recipes

The CLI utilizes preset "recipes" that automatically configure optimization parameters such as the number of calibration samples (`nsamples`), training iterations (`iters`), and sequence lengths (`seqlen`) [auto_round/cli/main.py:132-156]().

| Command | Entry Function | Default Iterations | Default Samples | Purpose / Target Scenario |
| :--- | :--- | :--- | :--- | :--- |
| `auto-round` | `run()` [auto_round/__main__.py:17]() | 200 [auto_round/cli/main.py:135]() | 128 [auto_round/cli/main.py:137]() | Standard balanced quantization for most LLMs. |
| `auto-round-best` | `run_best()` [auto_round/__main__.py:17]() | 1000 [auto_round/cli/main.py:142]() | 512 [auto_round/cli/main.py:144]() | Maximized accuracy at the cost of longer tuning time. |
| `auto-round-light` | `run_light()` [auto_round/__main__.py:17]() | 50 [auto_round/cli/main.py:149]() | 128 [auto_round/cli/main.py:151]() | Fast exploratory tuning using SignSGD. |
| `auto-round-rtn` | `run_rtn()` [auto_round/__main__.py:17]() | 0 [auto_round/cli/main.py:154]() | 1 [auto_round/cli/main.py:154]() | Zero-shot Round-to-Nearest (fast baseline). |

Sources: [auto_round/__main__.py:15-20](), [auto_round/cli/main.py:132-156]()

---

## CLI Architecture & Internals

The CLI internals manage command parsing via `argparse`, subcommand dispatching, and dynamic algorithm flag resolution [auto_round/cli/main.py:4-11](). Parsed arguments are mapped into standard AutoRound configuration structures (`QuantizationConfig`, `TuningExtraConfig`, etc.).

For a complete breakdown of subcommand routing, parser groups in `auto_round/cli/parser.py`, and how setup scripts register console scripts, see **[CLI Architecture](#5.1)**.

Sources: [auto_round/cli/main.py:1-20](), [auto_round/cli/parser.py:1-15]()

---

## CLI Argument Reference

AutoRound supports a broad range of configuration options covering runtime hardware targets, quantization schemes (such as `W4A16`, `MXFP4`, `GGUF`), mixed-precision AutoScheme allocations, and evaluation harnesses.

For a full parameter dictionary, default values, and environment variable overrides (e.g., `AR_AUTO_SCHEME_NSAMPLES`), see **[CLI Argument Reference](#5.2)**.

Sources: [auto_round/cli/parser.py:56-123](), [auto_round/eval/eval_cli.py:33-128]()

---

# Page: CLI Architecture

# CLI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/algorithms/registry.py](auto_round/algorithms/registry.py)
- [auto_round/algorithms/transforms/awq/base.py](auto_round/algorithms/transforms/awq/base.py)
- [auto_round/algorithms/transforms/awq/config.py](auto_round/algorithms/transforms/awq/config.py)
- [auto_round/algorithms/transforms/awq/mappings.py](auto_round/algorithms/transforms/awq/mappings.py)
- [auto_round/algorithms/transforms/awq/qdq.py](auto_round/algorithms/transforms/awq/qdq.py)
- [auto_round/cli/algorithms.py](auto_round/cli/algorithms.py)
- [auto_round/cli/main.py](auto_round/cli/main.py)
- [auto_round/cli/parser.py](auto_round/cli/parser.py)
- [test/unit/common/models/test_audio_model.py](test/unit/common/models/test_audio_model.py)
- [test/unit/common/utils/test_cli_usage.py](test/unit/common/utils/test_cli_usage.py)
- [test/unit/test_cpu/algorithms/test_awq.py](test/unit/test_cpu/algorithms/test_awq.py)
- [test/unit/test_cpu/core/test_autoround.py](test/unit/test_cpu/core/test_autoround.py)
- [test/unit/test_cuda/algorithms/test_alg_ext.py](test/unit/test_cuda/algorithms/test_alg_ext.py)

</details>



## Purpose and Scope

This page details the Command Line Interface (CLI) architecture of AutoRound. It covers how entry points are routed in `auto_round/cli/main.py` [auto_round/cli/main.py:4-11](), how argument parsers are structured in `auto_round/cli/parser.py` [auto_round/cli/parser.py:4-15](), how dynamic algorithm parameters are reflected and registered via `auto_round/cli/algorithms.py` [auto_round/cli/algorithms.py:15-30](), and how console scripts are registered.

Sources: `auto_round/cli/main.py`, `auto_round/cli/parser.py`, `auto_round/cli/algorithms.py`

---

## Command Dispatch and Entry Points

AutoRound provides multiple console script entry points (`auto_round`, `auto-round-best`, `auto-round-light`, `auto-round-rtn`) that all point to routing functions defined in `auto_round/cli/main.py`. The routing system parses `sys.argv`, handles recipe configurations (`RECIPES`), and dispatches subcommands such as `list`, `eval`, or quantization (`tune`).

```mermaid
graph TD
    subcode["Natural Language / Console Invocation"]
    cli_ar["auto_round"] -->|invokes| run_func["run() / main.py:10"]
    cli_best["auto-round-best"] -->|invokes| run_best["run_best()"]
    cli_light["auto-round-light"] -->|invokes| run_light["run_light()"]
    cli_rtn["auto-round-rtn"] -->|invokes| run_rtn["run_rtn()"]

    run_func --> root_parser["build_root_parser() / parser.py:14"]
    root_parser -->|subcommand| sub_list["list_item() / main.py:163"]
    root_parser -->|subcommand| sub_eval["eval_cli / eval_cli.py"]
    root_parser -->|default/quantize| tune_func["tune() / main.py"]

    style run_func fill:#fff,stroke:#000,stroke-width:1px
    style root_parser fill:#fff,stroke:#000,stroke-width:1px
    style tune_func fill:#fff,stroke:#000,stroke-width:1px
```

*Figure 1: CLI invocation routing from user commands to internal functions.*

The `RECIPES` dictionary in `auto_round/cli/main.py` defines preset optimization parameters for different execution modes:
- `"default"`: 200 iterations, 2048 sequence length, 128 samples [auto_round/cli/main.py:132-139]()
- `"best"`: 1000 iterations, 2048 sequence length, 512 samples [auto_round/cli/main.py:140-146]()
- `"light"`: 50 iterations, 2048 sequence length, 128 samples, learning rate `5e-3` [auto_round/cli/main.py:147-153]()
- `"rtn"` / `"opt_rtn"`: 0 iterations, 1 or 128 samples, disabling optimization rounds [auto_round/cli/main.py:154-155]()

Sources: `auto_round/cli/main.py:4-179`, `auto_round/cli/parser.py:10-15`

---

## Argparse Construction and Flag Management

Argument parsers are constructed in `auto_round/cli/parser.py` without intermediate dataclass wrappers [auto_round/cli/parser.py:4-9](). Static flags are registered explicitly via `add_argument()` across distinct parser groups.

Key parser builders and action classes include:
- `_LegacyAliasAction`: Handles deprecated flags (e.g., `--avg_bits` mapping to `--bits`, `--options` mapping to `--schemes`) while keeping them hidden from `--help` [auto_round/cli/parser.py:26-47]().
- `_parse_group_size`: Parses group sizes as integers or comma-separated tuples for block-wise float formats [auto_round/cli/parser.py:49-54]().
- `add_common_quantization_arguments`: Registers shared arguments like `--scheme`, `--bits`, `--group_size`, `--asym`, `--data_type`, and scaling data types [auto_round/cli/parser.py:56-123]().
- `build_quantize_parser`: Constructs the primary quantization argument parser, incorporating runtime arguments, model parameters, and algorithm groups [auto_round/cli/parser.py:124-162]().

Sources: `auto_round/cli/parser.py:4-399`

---

## Algorithm Flag Parsing

Algorithm-specific parameters are dynamically reflected from algorithm configuration classes (`AlgorithmConfig`) using `AlgorithmHandler` in `auto_round/cli/algorithms.py` [auto_round/cli/algorithms.py:15-30]().

```mermaid
graph TD
    subgraph "Algorithm Configuration Space"
    alg_config["AlgorithmConfig subclasses (AWQConfig, SignRoundConfig, etc.)"]
    end

    subgraph "Code Entity Space"
    param_reg["_parameter_registry() / algorithms.py:33"]
    fallback_reg["_fallback_parameter_registry() / algorithms.py:50"]
    add_args["_add_registered_arguments() / algorithms.py:149"]
    end

    alg_config -->|inspected by| param_reg
    param_reg -->|has custom register_args?| fallback_reg
    fallback_reg -->|extracts type hints & defaults| add_args
    add_args -->|adds to argparse group| cli_parser["argparse.ArgumentParser"]

    style param_reg fill:#fff,stroke:#000,stroke-width:1px
    style fallback_reg fill:#fff,stroke:#000,stroke-width:1px
    style add_args fill:#fff,stroke:#000,stroke-width:1px
```

*Figure 2: Dynamic algorithm parameter reflection and registration flow.*

When an algorithm config defines a custom `register_args()` method, it registers custom argument definitions [auto_round/cli/algorithms.py:33-47](). Otherwise, `_fallback_parameter_registry()` inspects the `__init__` signature and type hints of the configuration class to automatically generate corresponding CLI flags (e.g., `--awq_n_grid`, `--awq_duo_scaling`) [auto_round/cli/algorithms.py:50-78](). Boolean parameters automatically utilize `argparse.BooleanOptionalAction` [auto_round/cli/algorithms.py:69-71]().

Sources: `auto_round/cli/algorithms.py:15-177`

---

## Entry Script Registration

Console scripts are exposed through package entry points in `setup.py` (or `pyproject.toml`), mapping user-facing executable commands to functions in `auto_round/cli/main.py`:

| Console Script | Target Function | Description |
| :--- | :--- | :--- |
| `auto_round` | `auto_round.cli.main:run` | Standard quantization entry point |
| `auto_round-best` | `auto_round.cli.main:run_best` | High-accuracy preset entry point |
| `auto_round-light` | `auto_round.cli.main:run_light` | Lightweight/fast tuning entry point |
| `auto_round-rtn` | `auto_round.cli.main:run_rtn` | Round-To-Nearest baseline entry point |

Sources: `auto_round/cli/main.py:10-15`, `test/unit/common/utils/test_cli_usage.py:10-120`

---

# Page: CLI Argument Reference

# CLI Argument Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/auto_scheme/delta_loss.py](auto_round/auto_scheme/delta_loss.py)
- [auto_round/auto_scheme/gen_auto_scheme.py](auto_round/auto_scheme/gen_auto_scheme.py)
- [auto_round/auto_scheme/utils.py](auto_round/auto_scheme/utils.py)
- [auto_round/cli/main.py](auto_round/cli/main.py)
- [auto_round/cli/parser.py](auto_round/cli/parser.py)
- [auto_round/envs.py](auto_round/envs.py)
- [auto_round/inference/backend.py](auto_round/inference/backend.py)
- [auto_round/inference/convert_model.py](auto_round/inference/convert_model.py)
- [auto_round/utils/offload.py](auto_round/utils/offload.py)
- [docs/environments.md](docs/environments.md)
- [docs/environments_CN.md](docs/environments_CN.md)
- [docs/step_by_step.md](docs/step_by_step.md)
- [docs/step_by_step_CN.md](docs/step_by_step_CN.md)
- [test/unit/common/core/test_init.py](test/unit/common/core/test_init.py)
- [test/unit/common/models/test_audio_model.py](test/unit/common/models/test_audio_model.py)
- [test/unit/common/utils/test_cli_usage.py](test/unit/common/utils/test_cli_usage.py)
- [test/unit/common/utils/test_offload_helpers.py](test/unit/common/utils/test_offload_helpers.py)
- [test/unit/test_cuda/algorithms/test_alg_ext.py](test/unit/test_cuda/algorithms/test_alg_ext.py)

</details>



This page provides a comprehensive technical reference for all command-line interface (CLI) arguments used in the AutoRound project. It covers the supported flags controlling quantization schemes, device options, format/output specifications, and environment variable overrides. Implementation details, key functions, and data flow through the CLI parsing logic are explained, facilitating accurate usage and extension by developers and advanced users.

---

## 5.2 Purpose and Scope

The CLI serves as a primary interface for performing quantization of large language models (LLMs) and related models using AutoRound. This document details every recognized argument, their semantics, how they map to internal data structures and API calls, and environment variables influencing runtime behavior.

Arguments covered include:

- Scheme and quantization parameter flags such as bit-width, asymmetry, group size, data-types, activation quantization options.
- Model loading and device mapping flags.
- Format and export output options for quantized models.
- Modifiers controlling calibration dataset, batch size, tuning iterations.
- Environment variables which may override or supplement CLI flags.

The underlying parsing and dispatching are implemented primarily in `auto_round/cli/parser.py` and `auto_round/cli/main.py`, with environment-variable handling centralized in `auto_round/envs.py`.

Sources:  
`auto_round/cli/parser.py:56-162`  
`auto_round/cli/main.py:15-190`  
`auto_round/envs.py:14-123`


---

## 1. CLI Parsing Architecture

AutoRound CLI is structured with several subcommands: notably `quantize`, `list`, and `eval`. The core entry script delegates argument parsing to helper functions in `cli/parser.py`, which declare all argument flags. These parsed arguments are then processed and shaped into configuration dictionaries that control quantization workflows.

Key parsing functions are:

- `add_common_quantization_arguments(group)` — Declares common flags related to quantization schemes.
- `build_quantize_parser(prog="auto_round quantize")` — Builds the parser for the `quantize` subcommand.
- `_extract_common_quantization_kwargs(args)` — Converts parsed CLI arguments to a standardized dictionary for constructing quantizer configs.
- `_to_autoround_kwargs(args, ...)` — Collects all accepted CLI args, normalized, for creation of the main AutoRound quantizer instance.

### Diagram: CLI Subcommands and Parsing to Internal API

```mermaid
flowchart TD
    A["User executes CLI command: auto_round quantize ..."] --> B["cli/main.py"]
    B --> C["build_quantize_parser() in cli/parser.py"]
    C --> D["Parse flags, construct argparse.Namespace"]
    D --> E["_extract_common_quantization_kwargs(args)"]
    D --> F["_to_autoround_kwargs(args)"]
    E --> G["QuantizationConfig kwargs dict"]
    F --> H["AutoRound constructor kwargs dict"]
    H --> I["AutoRound.quantize_and_save() invocation"]
```

This overview illustrates how raw CLI input flows into parsed argument structures, transformation into config dicts, and finally triggers quantization execution.

Sources: `auto_round/cli/main.py:15-130`  
`auto_round/cli/parser.py:56-162`  


---

## 2. Quantization Scheme and Format Flags

These flags define the quantization parameters applied to model weights and activations. They are predominantly declared in `add_common_quantization_arguments()` in `cli/parser.py`:

| Flag                    | Type           | Description                                                                    |
|-------------------------|----------------|--------------------------------------------------------------------------------|
| `--scheme`              | `str`          | Preset quantization scheme name, e.g. `W4A16`, `W8A16` default: `"W4A16"`.    |
| `--bits`                | `float`        | Weight quantization bits. When combined with `--schemes`, this sets target average bits for AutoScheme. |
| `--group_size`          | `int` or `tuple`| Weight group size, e.g. 128. Allows `-1` and `0` for special modes (per-channel, per-tensor). |
| `--asym`                | `bool` (flag)  | Use asymmetric weight quantization instead of symmetric (default off).        |
| `--data_type`           | `str`          | Data type of quantized weights, e.g. `int`, `fp8`.                            |
| `--act_bits`            | `int`          | Activation quantization bits (e.g. 16).                                        |
| `--act_group_size`      | `int`          | Activation quantization group size.                                           |
| `--act_asym`            | `bool` (flag)  | Use asymmetric activation quantization instead of symmetric.                  |
| `--act_data_type`       | `str`          | Activation quantization data type.                                            |
| `--disable_act_dynamic` | `bool` (flag)  | Use static activation quantization instead of dynamic.                        |
| `--super_bits`          | `int`          | Bit width for metadata double quantization.                                  |
| `--super_group_size`    | `int`          | Group size for metadata double quantization.                                 |

These flags map directly to `QuantizationScheme` parameters used internally to control compression behavior, bit width allocation, and group size for tensor quantization.

The helper `_extract_common_quantization_kwargs(args)` processes these flags into a dictionary, applying inversions for asymmetry flags and normalizing `None` to defer to scheme defaults.

Example usage on CLI:

```bash
auto_round quantize --model my-model --bits 4 --group_size 128 --asym --act_bits 16
```

This configures 4-bit asymmetric weight quantization with group size 128 and 16-bit activation quantization.

Sources:  
`auto_round/cli/parser.py:56-120`  
`auto_round/cli/main.py:31-51`  


---

## 3. Model and Runtime Arguments

These flags control which model to load, on what platform/format, and runtime parameters:

| Flag                          | Type         | Description                                                       |
|-------------------------------|--------------|-------------------------------------------------------------------|
| `model` / `--model` / `--model_name_or_path` | `str`        | Model identifier or path (HF model ID or local checkpoint).      |
| `--model_dtype`                | `str`        | Data type used for loading model parameters (e.g. fp16).         |
| `--platform`                  | `str`        | Platform for loading model: `"hf"` (Hugging Face) or `"model_scope"`. Default: `"hf"`. |
| `--num_hidden_layers`          | `int`        | Debug mode: load only first N layers for partial model loading.   |
| `--batch_size`                 | `int`        | Batch size for calibration and tuning.                            |
| `--seqlen`                    | `int`        | Sequence length of calibration samples.                           |
| `--nsamples`                  | `int`        | Number of calibration samples.                                    |
| `--device_map`                | `str`        | Device mapping string for distributed device allocation (e.g., `"0"`, `"auto"`, or composite). |
| `--dataset`                   | `str`        | Calibration dataset path or name, supporting local JSON or HF datasets with syntax extensions. |
| `--seed`                     | `int`        | Random seed for reproducibility.                                  |
| `--format`                   | `str`        | Output model quantization format: `"auto_round"`, `"gguf"`, `"gptq"`, `"awq"`, `"llm_compressor"`, etc. Default: `"auto_round"`. |

These arguments drive the model loading and calibration phases and affect backend compatibility as well as output serialization.

The function `_build_entry_base_kwargs(args, ...)` in `cli/main.py` composes these into keyword arguments for `AutoRound` initialization, supporting flags affecting CPU/GPU memory usage, compilation options, random seeds, and device mapping.

Sources:  
`auto_round/cli/parser.py:128-160`  
`auto_round/cli/main.py:65-86`  


---

## 4. Special and Model-Type-Specific Flags

Several arguments customize the quantization workflow and algorithm tuning specifics, often experimental or advanced:

| Flag                         | Type          | Description                                                     |
|------------------------------|---------------|-----------------------------------------------------------------|
| `--ignore_layers`             | `str`         | Comma-separated list of layers to exclude from quantization.   |
| `--quant_lm_head`             | Boolean Flag  | Whether to quantize the language model head (lm_head).         |
| `--to_quant_block_names`      | `str`         | Comma-separated subset of block names to perform quantization on. |
| `--model_free`                | Boolean Flag  | Enables model-free quantization mode (quantize weights w/o model structure). |
| `--disable_model_free`        | Boolean Flag  | Disables model-free mode.                                       |
| `--scale_dtype`               | `str`         | Data type for quantization scale tensors.                      |
| `--extra_data_dir`            | `str`         | Path for additional data related to model loading/inference.  |
| `--template`                  | `str`         | Template for dataset chat-like formatting (in multi-modal models). |
| `--guidance_scale`            | `float`       | Guidance scale for diffusion-based model quantization.        |
| `--num_inference_steps`       | `int`         | Number of diffusion inference steps during quantization.      |
| `--calib_num_inference_steps`| `int`         | Calibration steps specific to diffusion workflows.             |
| `--generator_seed`            | `int`         | RNG seed for generation workflows related to diffusion.       |
| `--diffusion_tuning_cache_size`| `int`       | Cache size for diffusion model tuning.                         |

These arguments are grouped internally by `_build_entry_compressor_kwargs` and `_build_entry_model_type_kwargs` for clarity and modular composability.

Sources:  
`auto_round/cli/main.py:96-115`  
`auto_round/cli/parser.py:110-121`  


---

## 5. Environment Variable Overrides

AutoRound supports various environment variables that can override or supplement CLI flags, enable debugging or performance settings, and configure runtime behavior without changing command-line invocation.

These variables are declared lazily in `auto_round/envs.py`, mapping variable names to their parsing logic. Common env vars include:

| Environment Variable          | Type         | Default                     | Purpose / Effect                                             |
|------------------------------|--------------|-----------------------------|--------------------------------------------------------------|
| `AR_LOG_LEVEL`                | `str`        | `"INFO"`                    | Controls global logging verbosity.                           |
| `AR_ENABLE_COMPILE_PACKING`  | `bool`       | `False`                     | Enables FP4 compile packing optimization.                   |
| `AR_USE_MODELSCOPE`           | `bool`       | `False`                     | Use ModelScope instead of Hugging Face Hub for models.      |
| `AR_WORK_SPACE`               | `str`        | `"ar_work_space"`            | Workspace directory for temporary files.                    |
| `AR_DISABLE_OFFLOAD`          | `bool`       | `False`                     | Disable weight offload feature for development purposes.     |
| `AR_DISABLE_DATASET_SUBPROCESS` | `bool`    | `False`                     | Disable child-process dataset pre-processing (for research).|
| `AR_CALIB_DATA_MULTIPLIER`   | `int`        | `100`                       | Multiplier for calibration dataset sample count.            |
| `AR_AUTO_SCHEME_NSAMPLES`    | `int` or None| `None` (default 16)         | Default calibration sample count for AutoScheme scoring.    |
| `AR_AUTO_SCHEME_BATCH_SIZE`  | `int` or None| `None`                     | Default batch size for AutoScheme scoring.                   |
| `AR_AUTO_SCHEME_SEQLEN`      | `int` or None| `None`                     | Default calibration sequence length for AutoScheme scoring. |
| `AR_DISABLE_GGUF_MTP_EXPORT` | `bool`       | `False`                     | Disable multi-token prediction export in GGUF format.        |

These environment variables typically control aspects difficult or unwieldy to parameterize on the CLI, especially experimental or advanced features.

Example of setting an environment variable:

```bash
export AR_LOG_LEVEL=DEBUG
export AR_ENABLE_COMPILE_PACKING=1
```

This enables debug logging and compile packing optimizations.

Sources:  
`auto_round/envs.py:14-123`  
`docs/environments.md`


---

## 6. Device and Backend Options

Device selection and backend capabilities influence how quantization and inference run. The `--device_map` flag accepts device designation strings which are parsed and resolved to actual device placements.

Common device specifiers include `"cpu"`, `"cuda"`, `"hpu"`, `"xpu"` reflecting CPU, CUDA GPUs, Habana Gaudi, Intel XPU devices respectively. Multi-GPU and composite layouts are also supported.

Backends are catalogued programmatically in `auto_round/inference/backend.py` with `BackendInfo` metadata describing device support, data types, group sizes, and other capabilities. The backend registry is referenced during model loading and export to select appropriate kernels and format exporters.

Briefly:

- AutoRound auto-detects devices available (e.g., via PyTorch APIs `torch.cuda.is_available()`, `torch.xpu.is_available()`, etc.)
- `device_map` allows explicit placement of model layers across devices.
- Backend priority and compatibility are encoded, enabling fallbacks on unsupported combinations.

Sources:  
`auto_round/inference/backend.py:40-167`  
`auto_round/inference/convert_model.py:150-187`  


---

## 7. Complete Argument Reference Table

| Argument Name          | Type         | Default       | Description / Allowed Values                                  |
|------------------------|--------------|---------------|--------------------------------------------------------------|
| `model`                | `str`        | None          | Model path or HF ID                                          |
| `--scheme`             | `str`        | "W4A16"       | Preset quantization scheme                                   |
| `--bits`               | `float`      | None          | Weight quantization bitwidth                                 |
| `--group_size`         | `int` or `tuple` | None       | Weight group size (e.g., 128, -1 per-channel)                |
| `--asym`               | `bool`       | False         | Use asymmetric weight quantization                           |
| `--data_type`          | `str`        | None          | Weight quantization data type (e.g. int, fp8)                |
| `--act_bits`           | `int`        | None          | Activation quantization bits                                  |
| `--act_group_size`     | `int`        | None          | Activation group size                                         |
| `--act_asym`           | `bool`       | False         | Use asymmetric activation quantization                       |
| `--act_data_type`      | `str`        | None          | Activation data type                                          |
| `--disable_act_dynamic`| `bool`       | False         | Use static activation quantization                           |
| `--super_bits`         | `int`        | None          | Metadata double quantization bits                            |
| `--super_group_size`   | `int`        | None          | Metadata double quantization group size                      |
| `--ignore_layers`      | `str`        | ""            | Comma list of layers to keep in float precision             |
| `--quant_lm_head`      | `bool`       | False         | Quantize lm_head module                                      |
| `--to_quant_block_names` | `str`      | None          | Comma-separated block names to quantize                      |
| `--device_map`         | `str`        | "0"           | Device mapping specification                                   |
| `--platform`           | `str`        | "hf"          | Platform for model loading: "hf" or "model_scope"            |
| `--dataset`            | `str`        | None          | Calibration dataset or local filepath                         |
| `--batch_size`         | `int`        | None          | Calibration batch size                                        |
| `--seqlen`             | `int`        | None          | Calibration sequence length                                   |
| `--nsamples`           | `int`        | None          | Number of calibration samples                                |
| `--seed`               | `int`        | 42            | Random seed                                                  |
| `--model_free`         | `bool`       | False         | Enable model-free quantization                               |
| `--disable_model_free` | `bool`       | False         | Disable model-free quantization                              |
| `--scale_dtype`        | `str`        | None          | Scale tensor dtype (fp16, bf16, fp32)                        |
| `--extra_data_dir`     | `str`        | None          | Path for extra data used by some compressors                 |
| `--template`           | `str`        | None          | Prompt template string for multi-modal models                |
| `--guidance_scale`     | `float`      | None          | Conditional guidance scale for diffusion models              |
| `--num_inference_steps`| `int`        | None          | Number of inference steps for diffusion model calibration    |
| `--calib_num_inference_steps` | `int`  | None          | Number of diffusion steps for calibration                    |
| `--generator_seed`     | `int`        | None          | RNG seed for diffusion generation                            |
| `--diffusion_tuning_cache_size` | `int` | None         | Cache size for diffusion tuning                              |


---

## 8. Data Flow of CLI Arguments

1. User invokes CLI with a command and flags, for example:

   ```sh
   auto_round quantize --model mymodel --scheme W4A16 --bits 4 --asym --device_map cuda:0 --batch_size 16
   ```

2. The executable entrypoint calls `cli/main.py`, which invokes `build_quantize_parser()` to build argument parsers.

3. The command line is parsed into an `argparse.Namespace`.

4. Helper functions like `_extract_common_quantization_kwargs()` transform individual flags related to quantization into a dictionary for the quantizer.

5. `_to_autoround_kwargs()` constructs the complete set of keyword arguments for the AutoRound API, combining common, runtime, compressor-specific, and model-type-specific configurations.

6. These kwargs are passed to `AutoRound(...)` constructor, initializing the quantizer.

7. The quantize procedure runs, loading models, datasets, and executing quantization following the provided flags.

This layered approach cleanly separates parsing, flag normalization, and API invocation logic.

Sources: `auto_round/cli/main.py:31-130`  


---

## 9. Environment Variables Influencing CLI Behavior

The environment variables are primarily mapped and asserted in `auto_round/envs.py`. For instance:

- `AR_LOG_LEVEL` specifies the logging level and is read by the logger initialization.
- `AR_ENABLE_COMPILE_PACKING` enables packing optimization for FP4 quantization.
- `AR_USE_MODELSCOPE` toggles model downloader from HF Hub to ModelScope.
- Sample count multipliers for calibration datasets can be set via `AR_CALIB_DATA_MULTIPLIER`.
- `AR_DISABLE_OFFLOAD` controls the OffloadManager's usage, disabling weight offloading.
- AutoScheme-related defaults (`AR_AUTO_SCHEME_NSAMPLES`, `AR_AUTO_SCHEME_BATCH_SIZE`, `AR_AUTO_SCHEME_SEQLEN`) specify default calibration parameters when not overridden on CLI.

These environment variables provide crucial control knobs for tuning AutoRound behavior under different use cases and hardware environments without altering CLI commands.

Sources: `auto_round/envs.py:59-123`  
`docs/environments.md`  


---

## 10. Summary Mermaid Diagram: From CLI Arguments and Environment Variables to Quantizer API

```mermaid
flowchart LR
    subgraph CLI Layer
        CLI[/"User CLI Invocation\n(quantize, list, eval)"/] --> Parser[/"argparse Parser\n(cli/parser.py)"/]
        EnvVar["Environment Variables\n(unix env or Windows cmd)"] -.-> ConfigMerger
    end
    subgraph Config Extraction
        Parser --> ArgNamespace["argparse.Namespace instance"]
        ArgNamespace --> ExtractQuantKwargs[_extract_common_quantization_kwargs()]
        ArgNamespace --> ExtractBaseKwargs[_build_entry_base_kwargs()]
        ArgNamespace --> ExtractRouteKwargs[_build_entry_route_kwargs()]
        ArgNamespace --> ExtractCompressorKwargs[_build_entry_compressor_kwargs()]
        ArgNamespace --> ExtractModelTypeKwargs[_build_entry_model_type_kwargs()]
        ExtractQuantKwargs --> ConfigMerger
        ExtractBaseKwargs --> ConfigMerger
        ExtractRouteKwargs --> ConfigMerger
        ExtractCompressorKwargs --> ConfigMerger
        ExtractModelTypeKwargs --> ConfigMerger
        EnvVar --> ConfigMerger
    end
    subgraph Quantizer Construction
        ConfigMerger["Config dict\n(merge CLI + env vars)"] --> AutoRoundCtor[/"AutoRound(**kwargs)\n (quantizer init)"/]
        AutoRoundCtor --> QuantizeRun["AutoRound.quantize_and_save()"]
    end
```

This flowchart describes the full path from user inputs, through argument parsing and environment variable injection, towards the instantiation and execution of the AutoRound quantizer.

Sources: `auto_round/cli/main.py:15-130`  
`auto_round/envs.py:14-123`  
`auto_round/cli/parser.py:56-162`


---

# Summary

This page detailed every CLI argument supported by AutoRound with equivalent internal parameter mappings and environment-variable linkage. It described how arguments are parsed, normalized, and unified into configuration dicts that instantiate the core AutoRound quantizer. It also described environment variables that may override or extend CLI behavior for fine-grained control. Understanding these details allows accurate use, debugging, and extension of AutoRound's CLI quantization interface.

For related information, consult:  
- [5.1 CLI Architecture](../5.1/) for parsing and dispatch internals  
- [docs/environments.md] for full environment variable usage  
- [auto_round/cli/parser.py] for complete list of parser flags  
- [auto_round/envs.py] for environment data flow and defaults

---

# Page: Python API Reference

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

# Page: AutoRound Class

# AutoRound Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [auto_round/autoround.py](auto_round/autoround.py)
- [auto_round/version.py](auto_round/version.py)
- [auto_round_extension/ark/auto_round_kernel/version.py](auto_round_extension/ark/auto_round_kernel/version.py)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/unit/test_cpu/core/test_entry_contract.py](test/unit/test_cpu/core/test_entry_contract.py)

</details>



## Purpose and Scope

The `AutoRound` class is the main Python API entry point for performing model quantization in the AutoRound codebase. It acts as a factory that dynamically constructs and returns a specialized compressor instance tailored to the provided model type and configuration. This enables unified access to different quantization algorithms and support for varied model architectures (LLM, MLLM, Diffusion).

The class manages the complex details of configuration, device placement, dataset handling, and quantization scheme resolution. It provides a simple high-level interface via its `quantize_and_save()` method, which executes the complete quantization pipeline — from model preparation and calibration, through tuning, to exporting results in multiple supported formats.

---

## Class Definition and Factory Pattern

The `AutoRound` class overrides `__new__()` to implement a factory pattern:

- Detects the model type via heuristics considering the model object and its configuration metadata.
- Depending on the model type (`llm`, `mllm`, or `diffusion`), selects the appropriate base compressor class (e.g., `BaseCompressor` or subclasses with mixins).
- Dynamically creates a new class by combining a model-type mixin (e.g., `MLLMMixin`, `DiffusionMixin`) with the base compressor class.
- Optionally prepends the `AdamCompressor` class if Adam optimization is enabled.
- Instantiates and returns the constructed compressor instance, exposing the `AutoRound` interface to users.

This design allows the library to maintain a consistent external API while internally dispatching to the most suitable quantization implementation.

### AutoRound Factory Dispatch Logic

```mermaid
graph TB
    User["User Code"] --> AutoRound_New["AutoRound.__new__()"]
    
    subgraph "Model Type Detection"
        AutoRound_New --> Entry["create_compressor() in compressors/entry.py"]
        Entry --> Detect["resolve_model_type(model)"]
        Detect --> TypeResult{"Model Type?"}
    end

    subgraph "Compressor Selection"
        TypeResult -->|LLM| LLM_Path["base_cls = BaseCompressor"]
        TypeResult -->|MLLM| MLLM_Path["base_cls = BaseCompressor + MLLMMixin"]
        TypeResult -->|Diffusion| Diff_Path["base_cls = BaseCompressor + DiffusionMixin"]
    end

    subgraph "Dynamic Class Assembly"
        LLM_Path --> Build["_get_compressor_class(model_type, base_cls)"]
        MLLM_Path --> Build
        Diff_Path --> Build
        
        Build --> MixinCheck{"model_type == 'llm'?"}
        MixinCheck -->|Yes| ReturnBase["Return base_cls"]
        MixinCheck -->|No| Combine["type('{model_type}{base_cls.__name__}', (Mixin, base_cls), {})"]
    end

    subgraph "Final Instantiation"
        ReturnBase --> AdamCheck{"enable_adam?"}
        Combine --> AdamCheck
        AdamCheck -->|Yes| AddAdam["dynamic_cls = type('AutoRound', (AdamCompressor, dynamic_cls), {})"]
        AdamCheck -->|No| Final["instance = dynamic_cls(**args)"]
        AddAdam --> Final
    end

    Final --> Instance["Specialized Compressor Instance"]
```

**Sources:** [auto_round/autoround.py:42-75](), [auto_round/autoround.py:116-141](), [auto_round/utils/model.py:48-70]()

---

## Constructor Parameters

The `AutoRound` constructor accepts many parameters to customize the quantization workflow:

### Core Parameters Overview

| Parameter        | Type                              | Default            | Description                                                      |
|------------------|---------------------------------|--------------------|------------------------------------------------------------------|
| `model`          | `torch.nn.Module` or `str`       | Required           | Model object or HF/local ID string                               |
| `tokenizer`      | Any                              | `None`             | Required if tuning (`iters > 0`), used for calibration           |
| `scheme`         | `str` / `dict` / `QuantizationScheme` / `AutoScheme` | `"W4A16"`          | Quantization scheme / algorithm configuration                    |
| `iters`          | int                             | 200                | Number of tuning iterations; `0` activates optimized RTN mode    |
| `dataset`        | str / list / `DataLoader`         | `"NeelNanda/pile-10k"` | Calibration dataset                                              |
| `format`         | `str`                           | `"auto_round"`      | Output export format (e.g., `auto_round`, `auto_gptq`, `gguf`)   |

### Resource and Hardware Management

| Parameter          | Type              | Default  | Description                                            |
|--------------------|-------------------|----------|--------------------------------------------------------|
| `device_map`       | str/dict/int       | `0`      | Device placement strategy for model layers             |
| `low_gpu_mem_usage` | bool              | False    | Offload intermediate features to save GPU memory       |
| `low_cpu_mem_usage` | bool              | True     | Reduce CPU RAM overhead during model load               |
| `enable_torch_compile` | bool/null        | None     | Use `torch.compile` to speed tuning                     |

### Advanced Tuning Controls

| Parameter          | Type              | Default  | Description                                            |
|--------------------|-------------------|----------|--------------------------------------------------------|
| `enable_alg_ext`    | bool              | False    | Enable SignRoundV2 and advanced GGUF algorithm support|
| `enable_adam`       | bool              | False    | Use Adam optimizer instead of SignSGD                   |
| `nsamples`          | int               | 128      | Number of calibration samples                           |
| `seqlen`            | int               | 2048     | Sequence length for calibration                         |
| `disable_opt_rtn`   | bool              | False    | Disable optimized RTN mode and fallback to basic RTN  |

These parameters influence the entire quantization run, from initial preprocessing to weighting tuning and export.

**Sources:** [auto_round/autoround.py:188-273](), [auto_round/compressors/base.py:85-121]()

---

## Implementation Details

### Model Type Detection

`resolve_model_type` determines the model type to select an appropriate compressor mixin:

- Checks for `config.architectures` and maps known architecture class names to model types using `ARCHITECTURE_MODEL_TYPE_MAP`.
- If no architecture override, returns `config.model_type`.
- Enables automatic dispatch to LLM, MLLM, or Diffusion quantizers.

Example logic snippet for detection:

```python
def resolve_model_type(model):
    config = getattr(model, "config", None)
    if config is None:
        return None
    archs = getattr(config, "architectures", None)
    if archs:
        for arch in archs:
            if arch in ARCHITECTURE_MODEL_TYPE_MAP:
                return ARCHITECTURE_MODEL_TYPE_MAP[arch]
    return getattr(config, "model_type", None)
```

**Sources:** [auto_round/utils/model.py:42-70](), [auto_round/autoround.py:140-152]()

### Dynamic Class Assembly Details

- Uses `_get_compressor_class(model_type, base_cls)` which caches types.
- For `mllm` and `diffusion`, prepends respective Mixins (`MLLMMixin`, `DiffusionMixin`) to `BaseCompressor`.
- If `model_type == "llm"`, returns base compressor unchanged.
- May prepends `AdamCompressor` dynamically if `enable_adam` is true.

This ensures that the compressor class has the correct context and behavior for the model type.

**Sources:** [auto_round/autoround.py:42-75](), [auto_round/autoround.py:116-141]()

---

## Key Methods

### quantize_and_save()

This is the primary method orchestrating the quantization and export process. The typical workflow includes:

1. **Scheme Resolution:** The method resolves a final quantization scheme configuration from input parameters and any overrides, ensuring the scheme agrees with constraints and the desired quantization algorithm.

2. **Calibration:** For iterative tuning (`iters > 0`) and certain schemes, calibration datasets are loaded and activation statistics are collected to guide quantization.

3. **Tuning:** Optimization runs a specified number of iterations adjusting quantization parameters via sign-gradient descent or Adam optimization. It modifies model blocks to minimize quantization loss.

4. **Exporting:** Saves the quantized model weights and parameters in the selected export format, supporting native AutoRound, AutoGPTQ, AutoAWQ, or GGUF formats.

The function abstracts multiple internal steps and conditions, providing a single, user-friendly interface.

#### Data Flow Diagram - `quantize_and_save` Execution

```mermaid
sequenceDiagram
    participant U as User
    participant AR as AutoRound Instance
    participant C as Compressor (BaseOrchestrator)
    participant S as Scheme Resolver (AutoScheme)
    participant D as Dataset/Calibrator
    participant T as Tuner
    participant W as ShardWriter

    U->>AR: quantize_and_save(output_dir, format)
    AR->>S: resolve_scheme_and_validate()
    alt needs calibration
        AR->>D: load_calibration_dataset()
        D->>C: collect_activation_stats()
    end
    AR->>T: tune_blocks(iters)
    T-->C: update_quantization_params()
    AR->>W: save_quantized_checkpoint(output_dir, format)
    W-->>U: Exported Model Files
```

**Sources:** [auto_round/autoround.py:252-273](), [auto_round/compressors/base.py:165-185](), [auto_round/compressors/utils.py:109-172]()

---

## Natural Language to Code Entity Mapping

This table maps conceptual components and user-facing ideas directly to code entities and source files to aid exploration and comprehension:

| User Concept                 | Code Entity / Function/Class             | Location (File & Lines)                |
|------------------------------|-----------------------------------------|---------------------------------------|
| Quantization Entry Point      | `AutoRound` (class)                      | [auto_round/autoround.py:188-273]()   |
| Model Type Detection          | `resolve_model_type()`                   | [auto_round/utils/model.py:42-70]()   |
| Model-Type Compressor Mixins  | `MLLMMixin`, `DiffusionMixin`            | [auto_round/compressors/mllm_mixin.py]() <br> [auto_round/compressors/diffusion_mixin.py]() |
| Base Compressor Class         | `BaseCompressor`                         | [auto_round/compressors/base.py]()    |
| Adam Optimizer Wrapper        | `AdamCompressor`                        | [auto_round/compressors/adam.py]()    |
| Scheme Resolution             | `resolve_entry_scheme`, `preview_resolved_attrs` | [auto_round/scheme_entry.py]()        |
| Calibration Dataset Handling  | `CalibDataset`, `normalize_dataset_spec` | [auto_round/utils/dataset_utils.py]() |
| Device Mapping and Management | `normalize_default_device_map`          | [auto_round/utils/device_manager.py]()|
| Compressor Factory Logic      | `_get_compressor_class()`                | [auto_round/autoround.py:42-75]()     |

**Sources:** Composite from [auto_round/autoround.py](), [auto_round/utils/model.py](), [auto_round/compressors/*](), [auto_round/scheme_entry.py](), [auto_round/utils/dataset_utils.py]()

---

## System Interaction Diagram

This diagram illustrates the key interactions and data flow when invoking the `AutoRound` quantization workflow.

```mermaid
sequenceDiagram
    participant U as User
    participant AR as AutoRound (factory + instance)
    participant C as Compressor (resolved class instance)
    participant SC as AutoScheme resolver (optional)
    participant DS as Dataset handler
    participant TU as Tuner (optimization algorithms)
    participant SR as ShardWriter (exporter)

    U->>AR: initialize(params including model, scheme, device_map)
    AR->>C: instantiate specialized compressor
    U->>AR: quantize_and_save(output_dir, format)
    AR->>SC: resolve_and_validate_scheme() [if AutoScheme used]
    SC-->>C: scheme configuration
    AR->>DS: load_calibration_dataset() [if needed]
    DS-->>C: calibration batches / stats
    AR->>TU: tune_quantization(iters)
    TU->>C: update weights and quant params
    AR->>SR: export_quantized_model(output_dir, format)
    SR-->>U: saved quantized model artifacts
```

**Sources:** [auto_round/autoround.py:188-273](), [auto_round/compressors/base.py:165-185](), [auto_round/scheme_entry.py:24-31](), [auto_round/utils/dataset_utils.py:30-60]()

---

# Summary

The `AutoRound` class is a versatile, extensible, and user-friendly entry point for post-training quantization within the AutoRound library. Its factory-based design dynamically adapts its internal compressor and algorithm implementations according to model type and configuration, supporting a broad range of modern model architectures and quantization schemes. The class abstracts complex tuning and calibration routines, exposing a clean, effective interface for automated low-bit quantization and export.

---

# Page: Configuration Classes

# Configuration Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/algorithms/registry.py](auto_round/algorithms/registry.py)
- [auto_round/algorithms/transforms/awq/base.py](auto_round/algorithms/transforms/awq/base.py)
- [auto_round/algorithms/transforms/awq/config.py](auto_round/algorithms/transforms/awq/config.py)
- [auto_round/algorithms/transforms/awq/mappings.py](auto_round/algorithms/transforms/awq/mappings.py)
- [auto_round/algorithms/transforms/awq/qdq.py](auto_round/algorithms/transforms/awq/qdq.py)
- [auto_round/cli/algorithms.py](auto_round/cli/algorithms.py)
- [auto_round/compressors/utils.py](auto_round/compressors/utils.py)
- [auto_round/experimental/qmodules/__init__.py](auto_round/experimental/qmodules/__init__.py)
- [auto_round/experimental/qmodules/mx.py](auto_round/experimental/qmodules/mx.py)
- [auto_round/formats.py](auto_round/formats.py)
- [auto_round/schemes.py](auto_round/schemes.py)
- [test/unit/test_cpu/algorithms/test_awq.py](test/unit/test_cpu/algorithms/test_awq.py)
- [test/unit/test_cpu/core/test_autoround.py](test/unit/test_cpu/core/test_autoround.py)

</details>



This document details the configuration classes used to control quantization behavior in AutoRound. These classes encapsulate tuning hyperparameters, quantization schemes, and algorithm-specific settings. For information about the main AutoRound class that uses these configurations, see [6.1 AutoRound Class]().

---

## Overview

AutoRound provides a structured configuration system through the `ExtraConfig` class and specialized algorithm-specific config classes. These classes act as typed containers of parameters to configure different quantization pipelines, including tuning parameters, scheme parameters, and algorithm transforms.

### Configuration Categories

| Category         | Config Class             | Purpose                                                                            |
|------------------|-------------------------|------------------------------------------------------------------------------------|
| Tuning           | `TuningExtraConfig`     | Optimization hyperparameters: learning rate, AMP usage, tuning batch size, block tuning enablement [auto_round/compressors/config.py:247-262]() |
| Quantization     | `SchemeExtraConfig`     | Bit widths, grouping sizes, signedness, data types, act_bits, active data types, and activation quantization parameters [auto_round/compressors/config.py:264-281]() |
| Multimodal       | `MLLMExtraConfig`       | Configuration for vision and audio processing components in multimodal LLMs, including processor names and non-text modules to quantize or ignore [auto_round/compressors/config.py:283-290]() |
| Diffusion        | `DiffusionExtraConfig`  | Guidance scale, inference step count, RNG generator seed, output type for diffusion pipelines [auto_round/compressors/config.py:292-297]() |
| Scheme           | `QuantizationScheme`    | The core quantization scheme specifying weights and activations: bits, group sizes, symmetries, data types, dynamic flags, and optional rotation configs [auto_round/schemes.py:198-211]() |
| Algorithm Config | `SignRoundConfig`, `RTNConfig` | Algorithm-specific tuning parameters controlling iterations, learning rates, RTN behavior [auto_round/algorithms/quantization/sign_round/config.py:23](), [auto_round/algorithms/quantization/rtn/config.py:20]() |
| Pre-Quantization Transforms | `AWQConfig`, `RotationConfig` | Settings for activation-weight scaling (AWQ), and rotation transforms including Hadamard and QuaRot-type rotations [auto_round/algorithms/transforms/awq/config.py:67-175](), [auto_round/algorithms/transforms/hadamard.py:60-72]() |

**Sources:** [auto_round/compressors/config.py:22-297](), [auto_round/schemes.py:198-350](), [auto_round/algorithms/transforms/hadamard.py:60-72](), [auto_round/algorithms/transforms/awq/config.py:67-175]()

---

## ExtraConfig Class

The `ExtraConfig` class is a top-level container that holds all the specific configuration categories as nested attributes. It is the recommended way to pass tuning and scheme parameters collectively to `AutoRound.__init__()` under the `extra_config` parameter, enabling centralized management and pipeline-wide consistency.

### Class Excerpt

```python
class ExtraConfig:
    def __init__(
        self,
        # Tuning parameters
        amp: bool = True,
        lr: float | None = None,
        block_tune: bool = False,
        block_tune_batch_size: int = 128,
        # Scheme parameters
        bits: int | None = None,
        group_size: int | None = None,
        sym: bool | None = None,
        data_type: str | None = None,
        act_bits: int | None = None,
        act_data_type: str | None = None,
        # Multimodal-specific
        vision_processor: str | None = None,
        audio_processor: str | None = None,
        non_text_modules: list[str] | None = None,
        # Diffusion-specific
        guidance_scale: float = 1.0,
        inference_steps: int = 20,
        generator_seed: int | None = None,
        output_type: str = "samples",
        # Advanced
        rotation_config: dict | None = None,
        **kwargs,
    ):
        self.tuning_config = TuningExtraConfig(...)
        self.scheme_config = SchemeExtraConfig(...)
        self.mllm_config = MLLMExtraConfig(...)
        self.diffusion_config = DiffusionExtraConfig(...)
```

### Flow of Configuration Usage

```mermaid
flowchart TB
    subgraph "Entry Points"
        CLI["auto_round CLI<br/>(auto_round/cli/algorithms.py)"]
        API["AutoRound API<br/>(auto_round/compressors/base.py)"]
        RawExtraConfig["ExtraConfig Object<br/>(auto_round/compressors/config.py)"]
    end
    subgraph "Core Initialization"
        BaseInit["BaseOrchestrator._scheme_post_init<br/>auto_round/compressors/base.py"]
        ExtraDispatch["ExtraConfig processing and dispatch"]
        SchemeParsing["QuantizationScheme.from_dict<br/>auto_round/schemes.py"]
    end
    subgraph "Algorithm/Transform Configs"
        SignRoundCfg["SignRoundConfig"]
        RTNCfg["RTNConfig"]
        AWQCfg["AWQConfig / RotationConfig"]
    end

    CLI --> BaseInit
    API --> BaseInit
    RawExtraConfig --> ExtraDispatch
    BaseInit --> ExtraDispatch
    ExtraDispatch --> SchemeParsing
    SchemeParsing --> SignRoundCfg
    SchemeParsing --> RTNCfg
    SchemeParsing --> AWQCfg
```

This diagram illustrates how configuration data originates (via CLI or API), is collected and normalized in `ExtraConfig`, then parsed downstream into the quantization scheme and respective algorithm-specific configs.

**Sources:** [auto_round/compressors/config.py:22-155](), [auto_round/schemes.py:198-281](), [auto_round/compressors/base.py:173-180](), [auto_round/cli/algorithms.py:32-52]()

---

## QuantizationScheme Class

`QuantizationScheme` is a `dataclass` representing the full quantization specification. It encodes weight and activation quantization parameters in a single object, supporting cloning, merging, and validation of the fields.

### Definition Summary

```python
@dataclass
class QuantizationScheme:
    bits: int = 4
    group_size: int = 128
    sym: bool = True
    data_type: str = "int"
    act_bits: int | None = None
    act_group_size: int | None = None
    act_sym: bool | None = None
    act_data_type: str | None = None
    act_dynamic: bool | None = None
    super_bits: int | None = None
    super_group_size: int | None = None
    rotation_config: dict | None = None
```

- **bits** and **act_bits** specify bit widths for weights and activations.
- **group_size** and **act_group_size** define the granularity of quantization grouping.
- **sym** and **act_sym** indicate symmetric quantization.
- **data_type** and **act_data_type** describe backend-specific data types (e.g., `"mx_fp4"` or `"nv_fp"`).
- **super_bits** and **super_group_size** support double quantization (GGUF schemes).
- **rotation_config** can contain dictionary parameters for transforms like Hadamard rotations.

### Key Methods

- `from_dict(config: dict) -> QuantizationScheme`: Constructs an instance from a dictionary filter [auto_round/schemes.py:217-220]().
- `update_from_dict(config: dict)`: Updates attributes based on dictionary keys [auto_round/schemes.py:228-231]().
- `is_mx_fp() / is_nv_fp() / is_standard_fp() / is_mx_int()`: Boolean helpers to identify backend-specific dtype substrings [auto_round/schemes.py:180-195]().
- `__eq__`: Field-wise equality comparison that treats empty and None rotation configs as equal [auto_round/schemes.py:328-350]().

### Example Usage

```python
from auto_round.schemes import QuantizationScheme

scheme = QuantizationScheme(bits=4, group_size=32, sym=True, data_type="nv_fp")
if scheme.is_nv_fp():
    # Use NVFP specialized logic
    pass
```

**Sources:** [auto_round/schemes.py:198-350]()

---

## Algorithm-Specific Configurations

AutoRound uses specialized configuration classes for key quantization algorithms and transforms. These classes are often instantiated automatically based on the AutoRound input parameters or CLI flags.

### SignRoundConfig

Controls the sign-gradient descent tuning algorithm parameters:

- `iters`: Number of tuning iterations.
- `lr`: Learning rate for weight-rounding parameter optimization.
- `minmax_lr`: Learning rate for tuning scale parameters.

Defined in: [auto_round/algorithms/quantization/sign_round/config.py:23-45]()

---

### RTNConfig and OptimizedRTNConfig

Configuration classes handling Round-To-Nearest (RTN) quantization behavior including:

- `sym`: Symmetry flag.
- `disable_opt_rtn`: Option to disable optimized RTN path in downstream kernel.
- `iters`, `lr`, `skip_fused_rtn`, and other tuning parameters.

Defined in: [auto_round/algorithms/quantization/rtn/config.py:20-70]()

---

### AWQConfig (Activation-Aware Weight Quantization)

AWQ is a *preprocessing* stage that applies channel-wise scales to reduce quantization error based on activation patterns before weight quantization.

Key parameters:

- `duo_scaling`: Whether to perform duo scaling on both activations and weights (`True`/`False`/`"both"`).
- `n_grid`: Number of grid-search points for scaling ratio selection.
- `awq_seqlen`: Maximum sequence length used for AWQ calibration, distinct from global `seqlen`.
- `apply_smooth`, `apply_clip`, `clip_as_init`: Flags for smoothing and clipping operations.
- `disable_opt_rtn`: Option to disable optimized RTN during AWQ processing.

This config controls the preparatory scaling transform but *not* the final compression scheme, which uses a separate block quantizer config.

Defined in: [auto_round/algorithms/transforms/awq/config.py:67-175]()

---

### RotationConfig

Specifies parameters for pre-quantization rotation transforms such as Hadamard or QuaRot.

Example parameters:

- `algorithm`: The rotation algorithm to apply, e.g., `"hadamard"`.
- `hadamard_type`: Type of Hadamard rotation (`"random_hadamard"` or `"fixed_hadamard"`).
- `online_rotate`: Whether to perform rotation on-the-fly during inference.

Defined in: [auto_round/algorithms/transforms/hadamard.py:60-72]()

---

## Code Entity Association Diagram

This diagram connects the natural language names of configuration classes with their concrete class names and file locations, clarifying their relationships within AutoRound's codebase.

```mermaid
classDiagram
    class ExtraConfig {
        +tuning_config: TuningExtraConfig
        +scheme_config: SchemeExtraConfig
        +mllm_config: MLLMExtraConfig
        +diffusion_config: DiffusionExtraConfig
    }
    class QuantizationScheme {
        +bits: int
        +group_size: int
        +data_type: str
        +sym: bool
        +act_bits: int | None
    }
    class SignRoundConfig {
        +iters: int
        +lr: float
        +minmax_lr: float
    }
    class RTNConfig {
        +sym: bool
        +disable_opt_rtn: bool
        +iters: int
        +lr: float
    }
    class AWQConfig {
        +duo_scaling: bool | str
        +n_grid: int
        +awq_seqlen: int | None
    }
    class RotationConfig {
        +algorithm: str
        +hadamard_type: str
        +online_rotate: bool
    }

    ExtraConfig --> QuantizationScheme : uses
    ExtraConfig --> TuningExtraConfig
    ExtraConfig --> MLLMExtraConfig
    ExtraConfig --> DiffusionExtraConfig

    SignRoundConfig ..> ExtraConfig : tuning parameters
    RTNConfig ..> ExtraConfig : tuning parameters
    AWQConfig ..> ExtraConfig : pre-quant transform config
    RotationConfig ..> QuantizationScheme : transform config inside scheme

    class TuningExtraConfig {
        +block_tune: bool
        +lr: float | None
        +amp: bool
        +block_tune_batch_size: int
    }
    class SchemeExtraConfig {
        +bits: int | None
        +group_size: int | None
        +sym: bool | None
        +data_type: str | None
        +act_bits: int | None
        +act_data_type: str | None
    }
    class MLLMExtraConfig {
        +vision_processor: str | None
        +audio_processor: str | None
        +non_text_modules: list[str] | None
    }
    class DiffusionExtraConfig {
        +guidance_scale: float
        +inference_steps: int
        +generator_seed: int | None
        +output_type: str
    }
```

**Sources:**  
- [auto_round/compressors/config.py:22-297]()  
- [auto_round/schemes.py:198-350]()  
- [auto_round/algorithms/quantization/sign_round/config.py:23-45]()  
- [auto_round/algorithms/quantization/rtn/config.py:20-70]()  
- [auto_round/algorithms/transforms/awq/config.py:67-175]()  
- [auto_round/algorithms/transforms/hadamard.py:60-72]()

---

## Configuration Validation and Reconciliation

AutoRound includes internal logic to maintain consistency and compatibility among the various config parameters:

1. **Bit Width and Data Type Reconciliation:**  
   The function `_reconcile_bits_and_dtype(config)` ensures if a user specifies a known backend `data_type` with an implicit bit width (e.g. `"mx_fp4"` implies 4 bits), the dependent attributes like `bits` get automatically updated to reflect that match. This prevents user errors and harmonizes internal state.

2. **Format Compatibility and Selection:**  
   The resolution of export formats with `resolve_formats()` cross-checks the requested export format (e.g., GGUF, GPTQ, AWQ) against the quantization scheme to ensure compatibility and correct parameter passing.

3. **GGUF Preset Handling:**  
   Specific GGUF presets (`gguf:q4_k`, `gguf:q6_k`, etc.) are managed through a dictionary mapping their names to fixed quantization parameters such as bits and group sizes. This simplifies usage and export for those standard quantized formats.

4. **Algorithm Configs Synchronization:**  
   Some algorithm parameters, especially around optimized RTN disabling, are harmonized between AWQ and RTN via helper functions to ensure consistent opt-RTN policies when multiple algorithms co-exist.

**Sources:**  
- [auto_round/schemes.py:444-471]()  
- [auto_round/export/formats.py:46-50]()  
- [auto_round/formats.py:54-70]()  
- [auto_round/algorithms/transforms/awq/config.py:20-65]()

---

# Summary

This page provides details on the configuration infrastructure that powers AutoRound’s flexible quantization pipelines. The `ExtraConfig` practices a unified top-level view that delegates responsibility to sub-configs like `SchemeExtraConfig` and `TuningExtraConfig`. The heart of quantization specification is the `QuantizationScheme` dataclass, while algorithm-specific configs (e.g. `SignRoundConfig`, `RTNConfig`, `AWQConfig`) inject algorithmic control parameters.

Understanding these foundational classes is essential for customizing, extending, or debugging quantization behaviors in the AutoRound system.

# End of 6.2 Configuration Classes

---

# Page: Compressor Classes

# Compressor Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/algorithms/composer.py](auto_round/algorithms/composer.py)
- [auto_round/algorithms/transforms/base.py](auto_round/algorithms/transforms/base.py)
- [auto_round/algorithms/transforms/hadamard/apply.py](auto_round/algorithms/transforms/hadamard/apply.py)
- [auto_round/algorithms/transforms/hadamard/config.py](auto_round/algorithms/transforms/hadamard/config.py)
- [auto_round/algorithms/transforms/member.py](auto_round/algorithms/transforms/member.py)
- [auto_round/algorithms/transforms/spinquant/apply.py](auto_round/algorithms/transforms/spinquant/apply.py)
- [auto_round/algorithms/transforms/spinquant/preprocessor.py](auto_round/algorithms/transforms/spinquant/preprocessor.py)
- [auto_round/algorithms/transforms/spinquant/training.py](auto_round/algorithms/transforms/spinquant/training.py)
- [auto_round/compressors/base.py](auto_round/compressors/base.py)
- [auto_round/compressors/model_free.py](auto_round/compressors/model_free.py)
- [auto_round/compressors/orchestrator.py](auto_round/compressors/orchestrator.py)
- [auto_round/compressors/shard_writer.py](auto_round/compressors/shard_writer.py)
- [auto_round/special_model_handler.py](auto_round/special_model_handler.py)
- [auto_round/utils/common.py](auto_round/utils/common.py)
- [auto_round/utils/device.py](auto_round/utils/device.py)
- [auto_round/utils/model.py](auto_round/utils/model.py)
- [auto_round/utils/model_free_utils.py](auto_round/utils/model_free_utils.py)
- [docs/rotation_details.md](docs/rotation_details.md)
- [test/unit/common/compressors/test_reference_output.py](test/unit/common/compressors/test_reference_output.py)
- [test/unit/common/core/test_pipeline_fast.py](test/unit/common/core/test_pipeline_fast.py)
- [test/unit/common/utils/test_shard_writer.py](test/unit/common/utils/test_shard_writer.py)
- [test/unit/test_cpu/quantization/test_model_free.py](test/unit/test_cpu/quantization/test_model_free.py)
- [test/unit/test_cpu/utils/test_model_free_utils.py](test/unit/test_cpu/utils/test_model_free_utils.py)

</details>



This document covers the internal architecture of the compressor classes that orchestrate the quantization workflow in AutoRound. These classes implement the core quantization algorithms, manage calibration data, and coordinate the block-by-block tuning process.

For information about the high-level `AutoRound` factory class and its parameters, see [AutoRound Class](6.1). For configuration data structures, see [Configuration Classes](6.2). For quantization workflows specific to different model types, see sections [7.1](7.1), [7.2](7.2), and [7.3](7.3).

---

## Architecture Overview

The compressor system uses a class hierarchy with `BaseOrchestrator` as the foundation and specialized subclasses for different model types. The `AutoRound` factory dynamically creates compressor instances by combining these classes based on model type detection.

### Class Hierarchy

Title: Compressor Class Inheritance and Composition
```mermaid
graph TB
    AutoRound["AutoRound Factory<br/>(entry.py)"]
    
    subgraph "Base Classes"
        BaseOrch["BaseOrchestrator<br/>compressors/base.py"]
        DataDriven["DataDrivenCompressor<br/>compressors/data_driven.py"]
    end
    
    subgraph "Specialized Implementations"
        ModelFree["ModelFreeCompressor<br/>compressors/model_free.py"]
        CompressionOrch["CompressionOrchestrator<br/>(Standard Workflow)"]
    end
    
    subgraph "Mixins and Strategies"
        AdamComp["AdamCompressor<br/>(AdamRound Optimizer)"]
        DiffusionMixin["DiffusionMixin<br/>(Diffusion Logic)"]
    end
    
    AutoRound -->|"Selects"| BaseOrch
    BaseOrch --> DataDriven
    BaseOrch --> ModelFree
    
    DataDriven --> CompressionOrch
    
    CompressionOrch -.->|"Optional"| AdamComp
    CompressionOrch -.->|"Optional"| DiffusionMixin
```
Sources: [auto_round/compressors/base.py:165-185](), [auto_round/compressors/model_free.py:230-245](), [auto_round/compressors/orchestrator.py:68-98]()

---

## BaseOrchestrator

`BaseOrchestrator` (aliased as `BaseCompressor` for backward compatibility) is the core class that implements the fundamental quantization workflow. It handles model loading, device management, configuration parsing, and orchestration of the quantization pipeline.

### Core Responsibilities

Title: BaseOrchestrator Lifecycle and Data Flow
```mermaid
graph LR
    subgraph "Initialization Phase"
        LoadModel["Load Model<br/>ModelContext"]
        ParseConfig["resolve_scheme()"]
        ConfigLayers["resolve_layer_config()"]
    end
    
    subgraph "Execution Phase"
        Run["run()"]
        Calib["calib()<br/>(If Required)"]
        Quant["quantize()<br/>Block-wise"]
    end
    
    subgraph "Persistence Phase"
        Save["save_quants()"]
        ShardSave["ShardWriter<br/>Streaming"]
    end
    
    LoadModel --> ParseConfig
    ParseConfig --> ConfigLayers
    ConfigLayers --> Run
    Run --> Calib
    Calib --> Quant
    Quant --> Save
    Save --> ShardSave
```
Sources: [auto_round/compressors/base.py:165-185](), [auto_round/compressors/base.py:236-258](), [auto_round/compressors/base.py:1026-1045](), [auto_round/compressors/base.py:1114-1130]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `model_context` | `ModelContext` | Encapsulates the model, tokenizer, and loading logic [auto_round/compressors/base.py:43](). |
| `compress_context` | `CompressContext` | Manages runtime quantization state and devices [auto_round/compressors/base.py:42](). |
| `scheme` | `QuantizationScheme` | The resolved quantization configuration [auto_round/compressors/base.py:48](). |
| `shard_writer` | `ShardWriter` | Handles streaming serialization of quantized weights [auto_round/compressors/base.py:41](). |

Sources: [auto_round/compressors/base.py:41-48]()

---

## DataDrivenCompressor

`DataDrivenCompressor` extends `BaseOrchestrator` to handle algorithms that require calibration data (like SignRound). It introduces the `CalibrationState` and coordinates with calibrators to collect activation statistics.

- **Calibrator Selection**: It delegates data collection to specific calibrators (e.g., `LLM`, `MLLM`, `Diffusion`) [auto_round/compressors/orchestrator.py:117-122]().
- **Iterative Tuning**: In this class, parameters such as `iters` (defaulting to 200) are managed for the optimization phase.
- **Batch Management**: Controls `batch_size` and `seqlen` for the calibration forward passes [auto_round/compressors/orchestrator.py:142-145]().

Sources: [auto_round/compressors/base.py:109-111](), [auto_round/compressors/orchestrator.py:117-162]()

---

## ModelFreeCompressor

`ModelFreeCompressor` implements Round-To-Nearest (RTN) quantization without loading the full model into CPU/GPU memory. It operates shard-by-shard directly on disk-based tensors.

### Model-Free Workflow
1. **Shard Discovery**: Identifies safetensors shards and metadata files like `model.safetensors.index.json` [auto_round/compressors/model_free.py:328-350]().
2. **Parallel Processing**: Uses `ProcessPoolExecutor` to quantize weights across multiple CPU cores by processing individual shards in parallel [auto_round/compressors/model_free.py:465-480]().
3. **Restricted Schemes**: Limited to Integer (W2/W4/W8) and MXFP (4/8) weight-only schemes. GGUF and weight-activation quantization are not supported here [auto_round/compressors/model_free.py:170-181]().
4. **Memory Efficiency**: Tensors are loaded from a shard, quantized, packed, and immediately written to the output directory using `ShardWriter` to keep the memory footprint minimal [auto_round/compressors/model_free.py:440-460]().

Sources: [auto_round/compressors/model_free.py:15-88](), [auto_round/compressors/model_free.py:230-310](), [auto_round/utils/model_free_utils.py:15-63]()

---

## Specialized Mixins

### DiffusionCompressor
Diffusion quantization is handled by `CompressionOrchestrator` when a diffusion model is detected, utilizing `DiffusionMixin` for generative-specific logic.

- **Denoising Interception**: It runs the full denoising loop (multiple timesteps) to collect representative activations [auto_round/compressors/orchestrator.py:117-122]().
- **Input Management**: Handles complex positional arguments common in diffusion blocks by converting them to keyword arguments during block forward passes [auto_round/special_model_handler.py:99-137]().

Sources: [auto_round/compressors/orchestrator.py:117-122](), [auto_round/special_model_handler.py:99-137]()

### CalibratedRTNCompressor
A variant of the orchestrator that performs RTN quantization but uses calibration data to determine the optimal min/max clipping thresholds for weights.

---

## Internal Components

### ShardWriter Internals
The `ShardWriter` is responsible for the streaming save process to prevent OOM during model export.

- **Max Shard Size**: Manages shard boundaries based on a configured byte limit [auto_round/compressors/shard_writer.py:67]().
- **MoE Handling**: Automatically handles MoE models by ensuring expert weights are correctly managed during serialization [auto_round/utils/model_free_utils.py:127-166]().

Sources: [auto_round/compressors/shard_writer.py:39-71](), [auto_round/utils/model_free_utils.py:127-166]()

### Special Model Handlers
Integrated via `special_model_handler.py` to manage non-standard architectures.

- **Ignore Layers**: Predefined lists of layers (like embeddings or heads) that should remain in high precision based on model architecture [auto_round/special_model_handler.py:36-56]().
- **Replay Inputs**: Rewrites inputs for blocks that need special handling, such as `Gemma4` which requires normalized position embeddings [auto_round/special_model_handler.py:99-137]().

Sources: [auto_round/special_model_handler.py:1-137](), [auto_round/utils/model.py:51-74]()

---

## Summary of Compressor Variants

| Class | Calibration Type | Primary Use Case |
|-------|------------------|------------------|
| `BaseOrchestrator` | Generic | Foundation for all quantization workflows. |
| `DataDrivenCompressor` | Activation-based | Standard LLM/VLM tuning (SignRound). |
| `ModelFreeCompressor` | None (Weight-only) | Low-resource RTN for very large models on disk. |
| `CompressionOrchestrator` | Mixed | Unified entry point for modern quantization pipelines. |

Sources: [auto_round/compressors/base.py:165](), [auto_round/compressors/model_free.py:230](), [auto_round/compressors/orchestrator.py:68]()

---

# Page: Quantization Workflows

# Quantization Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/compressors/base.py](auto_round/compressors/base.py)
- [auto_round/compressors/shard_writer.py](auto_round/compressors/shard_writer.py)
- [auto_round/special_model_handler.py](auto_round/special_model_handler.py)
- [auto_round/utils/common.py](auto_round/utils/common.py)
- [auto_round/utils/device.py](auto_round/utils/device.py)
- [auto_round/utils/model.py](auto_round/utils/model.py)
- [test/unit/common/utils/test_shard_writer.py](test/unit/common/utils/test_shard_writer.py)

</details>



This page provides a high-level overview of the model-type-specific quantization workflows facilitated by AutoRound. The system supports specialized quantization pipelines tailored for three main model categories:

- **Text-only language models (LLMs)**
- **Multimodal models (MLLMs)**
- **Diffusion models**

Each of these workflows is implemented through dedicated compressor classes that encapsulate the unique data processing, calibration, input handling, and quantization steps relevant to the model type. This approach ensures efficient, accurate quantization tailored to the properties and use cases of each model category.

For detailed guidance and technical depth on any specific model type, please refer to the child pages:

- Text model quantization: see [Text Model Quantization](#7.1)
- Multimodal model quantization: see [Multimodal Model Quantization](#7.2)
- Diffusion model quantization: see [Diffusion Model Quantization](#7.3)

General quantization concepts and configuration details are discussed in [Core Concepts](#4) and the [Quantization Pipeline](#4.4).

---

## Model Type Detection and Workflow Dispatch

AutoRound automatically determines the most suitable quantization workflow by inspecting the provided model and optional extra configurations. This decision is critical for selecting the right compressor class, which governs downstream calibration, tuning, and export behaviors.

The detection and dispatch logic is implemented through a dynamic factory pattern in the `AutoRound` constructor. It considers both the model's architecture and any user-supplied flags to append one or more compressor base classes, resulting in a final compressor type equipped to handle the target model.

```mermaid
flowchart TD
    Input["AutoRound(...) Instantiation"]

    CheckMLLM["is_mllm_model() OR<br/>MLLMExtraConfig specified?"]
    CheckDiffusion["is_diffusion_model() OR<br/>DiffusionExtraConfig specified?"]
    CheckAdam["enable_adam=True?"]

    MLLMPath["Append MLLMCompressor<br/>to model_cls list"]
    DiffusionPath["Append DiffusionCompressor<br/>to model_cls list"]
    LLMPath["Append LLMCompressor<br/>to model_cls list"]

    AdamPath["Append AdamCompressor<br/>to model_cls list"]

    Factory["Create dynamic class:<br/>type('AutoRound', tuple(model_cls), {})"]

    Output["Return instantiated compressor"]

    Input --> CheckMLLM
    CheckMLLM -- "Yes" --> MLLMPath
    CheckMLLM -- "No" --> CheckDiffusion

    CheckDiffusion -- "Yes" --> DiffusionPath
    CheckDiffusion -- "No" --> LLMPath

    MLLMPath --> CheckAdam
    DiffusionPath --> CheckAdam
    LLMPath --> CheckAdam

    CheckAdam -- "Yes" --> AdamPath
    CheckAdam -- "No" --> Factory

    AdamPath --> Factory
    Factory --> Output
```

**Diagram: Model Type Dispatch in AutoRound Factory**

Key dispatch steps:

1. Check if the model qualifies as multimodal (MLLM) either by architecture or `mllm_config` presence.
2. Else, check if it is a diffusion model by architecture or `diffusion_config`.
3. If neither, default to standard language model compressor (`LLMCompressor`).
4. Optionally append `AdamCompressor` for advanced tuning if requested.

This class composition pattern allows flexible combinations like an MLLM with Adam tuning in a clean, DRY architecture.

**Sources:** [auto_round/compressors/base.py:165-185](), [auto_round/compressors/data_driven.py:74-108]()

---

## Model-Type Resolution Utilities

The system uses robust utilities to resolve model types, favoring architecture class names from model configs over `config.model_type` strings to handle exceptional cases like MiMo-Audio models.

| Function                     | Purpose                                                       | File Location                    |
|------------------------------|---------------------------------------------------------------|--------------------------------|
| `resolve_model_type()`        | Resolves effective model type prioritizing architecture class | [auto_round/utils/model.py:48-70]()      |
| `is_moe_model_via_config()`  | Identifies Mixture-of-Experts models from config inspection   | [auto_round/special_model_handler.py:22]() |
| `is_mx_fp()`                 | Determines if backend uses MX floating-point format           | [auto_round/compressors/utils.py:25-31]()    |

**Sources:** [auto_round/utils/model.py:42-70](), [auto_round/special_model_handler.py:24-56](), [auto_round/compressors/utils.py:25-31]()

---

## Compressor Class Hierarchy and Responsibilities

AutoRound's core quantization workflows derive from a base compressor class, specialized into data-driven compressors for different model types. The inheritance graph is approximately:

```mermaid
classDiagram
    class BaseCompressor {
        +model: torch.nn.Module
        +layer_config: dict
        +quant_block_list: list
        +resolve_scheme()
        +quantize()
        +save_pretrained()
    }

    class DataDrivenCompressor {
        +dataset: Union[str, list]
        +iters: int
        +calibrate()
        +cache_inter_data()
    }

    class MLLMCompressor {
        +processor: Any
        +template: Template
        +_get_calibrator_kind() "mllm"
    }

    class DiffusionCompressor {
        +pipe: DiffusionPipeline
        +num_inference_steps: int
        +_get_calibrator_kind() "diffusion"
    }

    BaseCompressor <|-- DataDrivenCompressor
    DataDrivenCompressor <|-- MLLMCompressor
    DataDrivenCompressor <|-- DiffusionCompressor
```

**Diagram: Compressor Classes and Responsibilities**

- `BaseCompressor` defines core quantization interface and model wrapping logic.
- `DataDrivenCompressor` adds dataset-driven calibration and input caching.
- `MLLMCompressor` customizes for multimodal inputs, processor management, and dataset templates.
- `DiffusionCompressor` integrates with diffusion-specific pipelines and inference steps.

**Sources:** [auto_round/compressors/base.py:165-185](), [auto_round/compressors/data_driven.py:74-108](), [auto_round/compressors/diffusion_mixin.py:1-20]()

---

## Workflow Comparison and Distinctions

Though sharing a unified infrastructure and quantization flow, the three workflows differ fundamentally by the input modalities, calibration datasets, batch size constraints, and special model handling.

| Aspect                  | Text (LLM) Workflow                                                 | Multimodal (MLLM) Workflow                                      | Diffusion Workflow                                      |
|-------------------------|-------------------------------------------------------------------|----------------------------------------------------------------|-------------------------------------------------------|
| **Input Type**          | Text token sequences (`input_ids`)                                | Multimodal inputs: text + images/audio/video                   | Text prompts for image/audio generation                |
| **Calibration Module**  | `LLMCalibrator`                                                   | `MLLMCalibrator`                                               | `DiffusionCalibrator`                                  |
| **Default Dataset**     | Typically `NeelNanda/pile-10k`                                   | Often uses `llava_conv_58k` or vision-language datasets       | Commonly `coco2014`, `audiocaps`                       |
| **Batch Size**          | Configurable, often moderate (default 8)                         | Often limited due to memory, sometimes to batch size 1         | Typically batch size 1                                   |
| **Special Handling**    | Support for MoE models: fused/unfused experts, tie_word_embeddings | Processor wrapping for image/text, special input pipelines      | Unique generative pipelines, caching `hidden_states`   |

These distinctions reflect the varying computational demands and input modalities of each model type, guiding calibration and tuning specifics.

**Sources:** [auto_round/compressors/data_driven.py:84-85](), [auto_round/special_model_handler.py:24-34](), [docs/step_by_step.md:6-12]()

---

## Common Workflow Components

Despite differences, the underlying quantization flow shares consistent stages, implemented by all compressors:

```mermaid
flowchart TD
    subgraph "Initialization"
        Init["BaseCompressor.__init__()"]
        Scheme["resolve_scheme()"]
        LayerCfg["Layer Configuration Resolution"]
    end
    
    subgraph "Calibration Preparation"
        GetCal["get_calibrator(kind)"]
        CacheInputs["cache_inter_data()"]
        BlockForward["make_block_forward_func()"]
    end
    
    subgraph "Quantization Loop"
        IterateBlocks["Iterate over model blocks"]
        WrapLayer["Inject & wrap linear modules (WrapperLinear)"]
        TuneParams["Tune via SignRound/AdamRound"]
        UnwrapLayer["Remove wrappers & apply quantization"]
    end
    
    subgraph "Export"
        ImmediatePack["Optionally immediate_pack()"]
        ShardSave["ShardWriter.save_module()"]
        SaveCheckpoints["save_pretrained() final export"]
    end
    
    Init --> Scheme --> LayerCfg
    LayerCfg --> GetCal --> CacheInputs
    CacheInputs --> BlockForward --> IterateBlocks
    IterateBlocks --> WrapLayer --> TuneParams --> UnwrapLayer
    UnwrapLayer --> IterateBlocks
    UnwrapLayer --> ImmediatePack --> ShardSave --> SaveCheckpoints
```

**Diagram: Shared Quantization Workflow Execution Flow**

This flow ensures consistent processes like layer discovery, input caching, tuning epochs, and efficient exporting, while allowing model-specific overrides and calibrations.

### Shared Components Summary

- **ShardWriter**: A singleton utility managing shard-wise checkpoint saving, supporting both binary and `safetensors` formats intelligently [auto_round/compressors/shard_writer.py:42-98]().
- **Special Model Handlers**: Provide hooks for models requiring positional input normalization (e.g., Gemma4) or expert layer fusion/unfusion for MoE models [auto_round/special_model_handler.py:74-92](), [auto_round/special_model_handler.py:21-22]().
- **Block Forward Utilities**: Abstracted functions that wrap block forward calls handling argument normalization across devices and model types [auto_round/compressors/utils.py:109-172]().

**Sources:** [auto_round/compressors/base.py:165-200](), [auto_round/compressors/data_driven.py:125-137](), [auto_round/compressors/shard_writer.py:42-98]()

---

## Workflow-Specific Considerations

### Text Model Quantization

Text-only language models use the standard LLM calibration and quantization procedures. They often benefit from expert handling in MoE architectures with fused expert execution that optimizes memory and compute during quantization. Special cases like `lm_head` sharing or tied embeddings are handled carefully for correct parameter offloading and checkpoint saving.

For comprehensive details and examples, see [Text Model Quantization](#7.1).

### Multimodal Model Quantization

Multimodal models require additional attention to input handling: processors for different data types (vision, audio) and dataset templates suited for multimodal calibration. Models such as `qwen2_vl` and `mllama` have enforced batch size limits during calibration to avoid out-of-memory errors.

For in-depth workflow, processor integration, and calibration dataset usage, see [Multimodal Model Quantization](#7.2).

### Diffusion Model Quantization

Diffusion pipelines necessitate special consideration because of the generative denoising process. Calibration datasets (e.g., COCO, AudioCaps) and `DiffusionMixin` allow integration with popular diffusion frameworks for evaluating and calibrating at the correct inference steps. Unique caching of hidden states and replay inputs are part of their pipeline.

For detailed technical treatment of diffusion model quantization, including replay input handling and denoising loops, see [Diffusion Model Quantization](#7.3).

**Sources:** [auto_round/special_model_handler.py:24-34](), [auto_round/compressors/utils.py:109-172](), [docs/step_by_step.md:6-12]()

---

# Summary

AutoRound provides a modular and extensible quantization system that dynamically selects the appropriate model-specific quantization workflow via a flexible factory pattern. Each specialized compressor balances shared core logic with unique model-type adaptations, optimizing quantization quality and efficiency for text, multimodal, and diffusion models alike.

For workflow implementation details and best practices, please follow the links to the child pages dedicated to each model type.

---

_End of Quantization Workflows (Section 7)_

---

# Page: Text Model Quantization

# Text Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/compressors/model_free.py](auto_round/compressors/model_free.py)
- [auto_round/modeling/fused_moe/utils.py](auto_round/modeling/fused_moe/utils.py)
- [auto_round/modeling/unfused_moe/__init__.py](auto_round/modeling/unfused_moe/__init__.py)
- [auto_round/modeling/unfused_moe/deepseek_v3.py](auto_round/modeling/unfused_moe/deepseek_v3.py)
- [auto_round/modeling/unfused_moe/ernie4_5_moe.py](auto_round/modeling/unfused_moe/ernie4_5_moe.py)
- [auto_round/modeling/unfused_moe/glm_moe.py](auto_round/modeling/unfused_moe/glm_moe.py)
- [auto_round/modeling/unfused_moe/glm_moe_dsa.py](auto_round/modeling/unfused_moe/glm_moe_dsa.py)
- [auto_round/modeling/unfused_moe/glm_moe_light.py](auto_round/modeling/unfused_moe/glm_moe_light.py)
- [auto_round/modeling/unfused_moe/qwen3_moe.py](auto_round/modeling/unfused_moe/qwen3_moe.py)
- [auto_round/modeling/unfused_moe/qwen3_next.py](auto_round/modeling/unfused_moe/qwen3_next.py)
- [auto_round/utils/model_free_utils.py](auto_round/utils/model_free_utils.py)
- [test/unit/test_cpu/quantization/test_model_free.py](test/unit/test_cpu/quantization/test_model_free.py)
- [test/unit/test_cpu/utils/test_model_free_utils.py](test/unit/test_cpu/utils/test_model_free_utils.py)

</details>



This page explains how to quantize Large Language Models (LLMs) using AutoRound. Text model quantization reduces model size and memory requirements while maintaining accuracy, making deployment more efficient across various hardware platforms.

## Overview

AutoRound provides advanced quantization for text models through sign gradient descent optimization, which fine-tunes both rounding values and min-max clipping thresholds. This approach enables high-quality quantization down to 2-bit precision. It also supports specialized modes like **Model-Free RTN** for low-memory environments and comprehensive **MoE** support.

```mermaid
flowchart TD
    Start["Input Model\n(FP16/BF16/FP32)"] --> LoadModel["Load Model & Tokenizer"]
    LoadModel --> PrepCalibration["Prepare Calibration Data"]
    PrepCalibration --> InitAutoRound["Initialize AutoRound\nwith Configuration"]
    InitAutoRound --> ProcessBlocks["Process Model Blocks"]
    
    subgraph "Per-Block Optimization"
        ProcessBlocks --> CacheInputs["Cache Intermediate Activations"]
        CacheInputs --> OptimizeRounding["Optimize Rounding Values\n(Sign Gradient Descent)"]
        OptimizeRounding --> MinMaxTuning["Min-Max Tuning"]
    end
    
    MinMaxTuning --> SaveModel["Save Quantized Model"]
    SaveModel --> ExportFormat["Export in Selected Format\n(auto_round, auto_gptq, auto_awq, gguf, llm_compressor)"]
    ExportFormat --> End["Quantized Model"]
```

Sources: [auto_round/compressors/base.py:165-220](), [docs/step_by_step.md:13-38]().

## Core Concepts

### Bit Width and Group Size

Two fundamental parameters in quantization:

1. **Bit Width (`bits`)**: Determines number of bits per weight (typically 2, 3, 4, or 8) [auto_round/compressors/base.py:86]().
2. **Group Size (`group_size`)**: Number of consecutive weights that share the same scaling factors (typically 128) [auto_round/compressors/base.py:90]().

Lower bit width = smaller models but potential accuracy loss. Smaller group size = better accuracy but larger scale storage overhead.

### Symmetric vs. Asymmetric Quantization

AutoRound supports both quantization modes:

- **Symmetric (`sym=True`)**: Weights are quantized symmetrically around zero [auto_round/compressors/base.py:92]().
- **Asymmetric (`sym=False`)**: Uses zero point offset for better representation of non-zero-centered weights.

```mermaid
graph TB
    subgraph "Symmetric Quantization (sym=True)"
        symOriginal["Original Weights"] --> symQuantized["Quantized Values\n(-8 to 7 for INT4)"]
        symScale["Scale Factor"] --- symQuantized
    end
    
    subgraph "Asymmetric Quantization (sym=False)"
        asymOriginal["Original Weights"] --> asymQuantized["Quantized Values\n(0 to 15 for INT4)"]
        asymScale["Scale Factor"] --- asymQuantized
        asymZeroPoint["Zero Point"] --- asymQuantized
    end
```

Sources: [auto_round/compressors/base.py:92-93](), [auto_round/compressors/utils.py:49-53]().

## Model-Free Quantization

For scenarios where the full model cannot be loaded into memory, AutoRound provides a `ModelFreeCompressor` [auto_round/compressors/model_free.py:23](). This mode performs Round-To-Nearest (RTN) weight-only quantization (WOQ) by reading `safetensors` files shard-by-shard and writing packed results to the output directory [auto_round/compressors/model_free.py:17-21]().

### Supported Model-Free Schemes
- **Integer WOQ**: `W2A16`, `W2A16G32`, `W2A16G64`, `W4A16`, `W4A16_MIXED`, `W8A16` (packed in `auto_round:auto_gptq` format, or QDQ weights with `fake` format) [auto_round/compressors/model_free.py:29-32]().
- **MXFP**: `MXFP4`, `MXFP8` (packed in `mxfp4-pack-quantized` or `mxfp8-quantized` via `compressed-tensors`) [auto_round/compressors/model_free.py:37-41]().
- **NVFP4**: `NVFP4_E5M3` (packed in `auto_round` format) [auto_round/compressors/model_free.py:43-47]().

```mermaid
sequenceDiagram
    participant Disk as "Storage (Safetensors)"
    participant MF as "ModelFreeCompressor"
    participant RTN as "quantize_weight_rtn"
    participant Out as "Output Shards"

    Disk->>MF: Load Shard Metadata (_load_weight_map_from_index)
    loop for each shard
        MF->>Disk: Read Tensors (_download_single_shard)
        MF->>RTN: Quantize Linear Weights (_process_shard)
        RTN-->>MF: Packed/Quantized Tensors
        MF->>Out: Write Shard (_write_output_shard)
    end
```

Sources: [auto_round/compressors/model_free.py:17-52](), [auto_round/compressors/model_free.py:122-150](), [auto_round/utils/model_free_utils.py:40-41](), [auto_round/utils/model_free_utils.py:145-150]().

## Mixture of Experts (MoE) Quantization

AutoRound provides specific handling for Mixture of Experts (MoE) models. MoE models often store expert weights as fused 3D tensors. The library includes mechanisms to unfuse these tensors into per-expert 2D tensors for quantization, or to preserve them as fused tensors if the model type requires it for native inference engine loaders [auto_round/utils/model_free_utils.py:127-166]().

### MoE Tensor Splitting
The `split_fused_expert_tensors` function [auto_round/utils/model_free_utils.py:127-130]() handles the transformation of fused expert tensors. For example, a `gate_up_proj` tensor with shape `[num_experts, 2*intermediate, hidden]` is split into `experts.{i}.gate_proj.weight` and `experts.{i}.up_proj.weight` [auto_round/utils/model_free_utils.py:140-141]().

```mermaid
graph TD
    A["Fused MoE Tensor\n(e.g., experts.gate_up_proj.weight)"] --> B{{"split_fused_expert_tensors\n(auto_round/utils/model_free_utils.py)"}}
    B --> C["Per-Expert Tensors\n(e.g., experts.0.gate_proj.weight)"]
    B --> D["Per-Expert Tensors\n(e.g., experts.0.up_proj.weight)"]
    
    subgraph "Native FusedMoE Naming"
        E["experts.w13_weight"] --> B
        F["experts.w2_weight_scale"] --> B
    end
    
    subgraph "Model Type Specific Handling"
        G{"_KEEP_FUSED_EXPERT_MODEL_TYPES"} -- "e.g., inkling_mm_model" --> H["Preserve Fused Tensors"]
        B -- "checks" --> G
    end
```
Sources: [auto_round/utils/model_free_utils.py:71-166]().

### Unfused MoE Module Replacements
For certain MoE models, AutoRound can apply monkey patches to replace original MoE blocks with linearized versions that expose individual expert modules. This is managed by `apply_model_monkey_patches` [auto_round/modeling/unfused_moe/__init__.py:187-187](). The `MODEL_CONFIG` dictionary [auto_round/modeling/unfused_moe/__init__.py:25-101]() defines mappings for various MoE architectures like `qwen3_moe`, `glm4_moe`, `deepseek_v3`, etc., to their respective `Linear*MoE` implementations. These linear modules (e.g., `LinearGlm4MoeMoE` [auto_round/modeling/unfused_moe/glm_moe.py:21](), `LinearDeepseekV3MoE` [auto_round/modeling/unfused_moe/deepseek_v3.py:25]()) use `sequential_moe_forward` [auto_round/modeling/fused_moe/utils.py:44-101]() for expert routing.

```mermaid
graph TD
    A["Original MoE Model\n(e.g., Qwen3Moe)"] --> B{{"apply_model_monkey_patches\n(auto_round/modeling/unfused_moe/__init__.py)"}}
    B --> C{"MODEL_CONFIG\n(model_type lookup)"}
    C -- "Match qwen3_moe" --> D["Patch Block:\nQwen3MoeSparseMoeBlock"]
    D --> E["Replaced with:\nLinearQwen3MoeSparseMoeBlock\n(auto_round/modeling/unfused_moe/qwen3_moe.py)"]
    E --> F{"experts_forward\n(sequential_moe_forward)"}
    F --> G["Quantized Individual Experts"]

    subgraph "Example MoE Implementations"
        H["LinearGlm4MoeMoE\n(auto_round/modeling/unfused_moe/glm_moe.py)"]
        I["LinearGlm4MoeLiteMoE\n(auto_round/modeling/unfused_moe/glm_moe_light.py)"]
        J["LinearGlmMoeDsaMoE\n(auto_round/modeling/unfused_moe/glm_moe_dsa.py)"]
        K["LinearDeepseekV3MoE\n(auto_round/modeling/unfused_moe/deepseek_v3.py)"]
        L["LinearQwen3NextSparseMoeBlock\n(auto_round/modeling/unfused_moe/qwen3_next.py)"]
        M["LinearErnie4_5_MoeSparseMoeBlock\n(auto_round/modeling/unfused_moe/ernie4_5_moe.py)"]
    end
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
    E --> M
```
Sources: [auto_round/modeling/unfused_moe/__init__.py:25-101](), [auto_round/modeling/unfused_moe/__init__.py:187-191](), [auto_round/modeling/fused_moe/utils.py:44-101](), [auto_round/modeling/unfused_moe/glm_moe.py:21-21](), [auto_round/modeling/unfused_moe/glm_moe_light.py:21-21](), [auto_round/modeling/unfused_moe/glm_moe_dsa.py:10-10](), [auto_round/modeling/unfused_moe/deepseek_v3.py:25-25](), [auto_round/modeling/unfused_moe/qwen3_next.py:26-26](), [auto_round/modeling/unfused_moe/qwen3_moe.py:26-26]().

## AutoRound Class and Configuration

The primary class for text model quantization is `AutoRound`. Key parameters are managed via the `SerializedCompressorConfig` [auto_round/compressors/base.py:85-119]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `bits` | int | 4 | Number of bits for weight quantization |
| `act_bits` | int | 16 | Number of bits for activation quantization |
| `sym` | bool | True | Whether to use symmetric quantization |
| `data_type` | str | None | Weight data type (e.g., "int", "mxfp", "nvfp4_v2") |
| `iters` | int | 200 | Number of tuning iterations |
| `nsamples` | int | 128 | Number of calibration samples |
| `model_free` | bool | False | Enable model-free RTN mode |

Sources: [auto_round/compressors/base.py:85-119](), [auto_round/compressors/model_free.py:170-181]().

### Layer Configuration
AutoRound allows per-layer settings via `layer_config` or regex patterns.
- **Exclusion**: Sensitive layers like `lm_head`, `gate`, or multimodal components (vision/audio keys) are often excluded from low-bit quantization [auto_round/compressors/model_free.py:193-203](). The `_LM_HEAD_PATTERNS` [auto_round/utils/model_free_utils.py:52-56]() define common `lm_head` variants.
- **Pattern Matching**: The `_PatternMatcher` class precompiles ignore and layer-config patterns to resolve schemes during shard processing [auto_round/utils/model_free_utils.py:75-108]().

Sources: [auto_round/utils/model_free_utils.py:52-56](), [auto_round/utils/model_free_utils.py:75-154](), [auto_round/special_model_handler.py:36-56]().

## Export Formats

| Format | Description | Compatibility | 
|--------|-------------|------------------------|
| `auto_round` | Native format supporting [2,3,4,8] bits and mixed-precision | CPU, Intel GPU, CUDA, HPU |
| `auto_gptq` | Industry standard for CUDA symmetric quantization | CUDA, CPU |
| `auto_awq` | 4-bit asymmetric quantization standard | CUDA |
| `gguf` | Llama.cpp format for CPU/Edge | CPU |
| `llm_compressor` | Format for NVFP4, MXFP4, and FP8 static schemes | vLLM, llm-compressor |

Sources: [docs/step_by_step.md:143-156](), [auto_round/compressors/model_free.py:52-60]().

## Best Practices for Text Models

1. **Dtype Selection**: For high precision, use `W4A16` or `W8A16`. For extreme compression, `W2A16` with a small `group_size` (e.g., 32 or 64) is recommended [docs/step_by_step.md:124-129]().
2. **Device Management**: Use `device_manager` to detect available hardware (CPU, CUDA, XPU, HPU) and automatically map models [auto_round/utils/device.py:34-42]().
3. **Calibration Data**: Use at least 128 samples (`nsamples`) with a sequence length (`seqlen`) of 2048 for optimal tuning [auto_round/compressors/base.py:105-109]().
4. **XPU Workaround**: On Intel XPU, `patch_xpu_sdpa_drop_causal_mask` is used to prevent VRAM blow-up in SDPA backends [auto_round/utils/device.py:208-215]().

Sources: [auto_round/utils/device.py:34-42](), [auto_round/utils/device.py:208-215](), [docs/step_by_step.md:60-74]().

---

# Page: Multimodal Model Quantization

# Multimodal Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/scripts/codeScan/markdown-link-check/markdown-link-check.json](.azure-pipelines/scripts/codeScan/markdown-link-check/markdown-link-check.json)
- [auto_round/compressors/mllm/README.md](auto_round/compressors/mllm/README.md)
- [auto_round/compressors/mllm/dataset.py](auto_round/compressors/mllm/dataset.py)
- [auto_round/compressors/mllm/processor.py](auto_round/compressors/mllm/processor.py)
- [auto_round/compressors/mllm/template.py](auto_round/compressors/mllm/template.py)
- [auto_round/compressors/mllm/utils.py](auto_round/compressors/mllm/utils.py)
- [auto_round_extension/torch/qlinear_torch.py](auto_round_extension/torch/qlinear_torch.py)
- [auto_round_extension/torch/qlinear_torch_zp.py](auto_round_extension/torch/qlinear_torch_zp.py)

</details>



This document describes the quantization workflow for multimodal models, specifically vision-language models (VLMs) and other architectures that combine text with visual, audio, or video modalities. For text-only language models, see [Text Model Quantization](7.1). For diffusion models, see [Diffusion Model Quantization](7.3).

AutoRound provides specialized handling for multimodal models through the `MLLMCompressor` class, which extends the base quantization pipeline to support multimodal calibration data and optional quantization of non-text components.

## Architecture Overview

The AutoRound factory pattern automatically detects multimodal models and instantiates the appropriate compressor class. When a model is identified as multimodal, the system creates an `MLLMCompressor` instead of the standard `LLMCompressor`.

```mermaid
graph TB
    subgraph "Factory Dispatch"
        AutoRound["AutoRound.__new__ (autoround.py)"]
        Detection["Model Type Detection (is_mllm_model)"]
        ExtraConfig["ExtraConfig.mllm_config check"]
    end
    
    subgraph "Compressor Selection"
        LLMComp["LLMCompressor"]
        MLLMComp["MLLMCompressor (mllm/compressor.py)"]
        DiffusionComp["DiffusionCompressor"]
    end
    
    subgraph "MLLM Components"
        BaseComp["BaseCompressor (base.py)"]
        Template["Template System (Template class, template.py)"]
        DataLoader["LlavaDataset & MLLM_DATASET (mllm/dataset.py)"]
        OnlyTextTest["_only_text_test()"]
    end
    
    AutoRound --> Detection
    AutoRound --> ExtraConfig
    Detection -->|"is_mllm=True"| MLLMComp
    Detection -->|"is_mllm=False"| LLMComp
    ExtraConfig -->|"non-default mllm_config"| MLLMComp
    
    MLLMComp --> BaseComp
    MLLMComp --> Template
    MLLMComp --> DataLoader
    MLLMComp --> OnlyTextTest
```
**Architecture: AutoRound Factory Dispatch to `MLLMCompressor`**

The detection logic evaluates the model configuration and user flags to instantiate the correct compressor for multimodal models before quantization begins.

Sources: `[auto_round/autoround.py:160-196]()`, `[auto_round/compressors/mllm/compressor.py:86-167]()`

---

## MLLMCompressor Class Structure

`MLLMCompressor` extends `BaseCompressor` to handle multimodal model specifics such as image and other modality processing, template-driven input formatting, and optional quantization of non-text model modules.

```mermaid
classDiagram
    class BaseCompressor {
        +model: torch.nn.Module
        +tokenizer
        +scheme: QuantizationScheme
        +layer_config: dict
        +dataset: Union[str, DataLoader]
        +calib(nsamples: int, bs: int)
        +quantize()
        +save_quantized(output_dir: str, format: str)
    }
    
    class MLLMCompressor {
        +processor: Callable
        +image_processor: Callable
        +template: Template
        +quant_nontext_module: bool
        +extra_data_dir: str
        +truncation: bool
        +__init__(model, tokenizer, processor, image_processor, ...)
        +calib(nsamples: int, batch_size: int)
        +save_quantized(output_dir: str, format: str, inplace: bool)
        -_check_quant_nontext(layer_config: dict, quant_nontext_module: bool)
        -_immediate_pack(name: str)
    }
    
    class Template {
        +model_type: str
        +default_dataset: str
        +processor: BasicProcessor
        +_encode(sources: List): Union[str, List]
    }
    
    class MLLMExtraConfig {
        +processor: Callable
        +image_processor: Callable
        +quant_nontext_module: bool
        +extra_data_dir: str
        +template: str
        +to_dict()
        +is_default()
    }
    
    BaseCompressor <|-- MLLMCompressor
    MLLMCompressor --> Template
    MLLMCompressor --> MLLMExtraConfig
```
**Class Hierarchy: `MLLMCompressor` Architecture**

`MLLMCompressor` integrates multimodal-specific processors and templates into the quantization pipeline while retaining core compressor functionality.

Sources: `[auto_round/compressors/mllm/compressor.py:86-306]()`, `[auto_round/compressors/base.py:152-196]()`, `[auto_round/compressors/config.py:283-290]()`

---

## Quantization Modes

AutoRound supports two quantization modes for multimodal models:

| Mode                   | Description                                                   | Default | Use Case                                    |
|------------------------|---------------------------------------------------------------|---------|---------------------------------------------|
| **Text-Only Quantization** | Quantizes only the text/language components                   | ✓       | Recommended for most VLMs; preserves vision quality |
| **Full Model Quantization** | Quantizes both text and non-text (vision/audio) model parts   | ✗       | Advanced scenarios requiring whole-model quantization |

### Text-Only Quantization

By default, `MLLMCompressor` quantizes only the language components of the model, excluding vision encoders, projection layers, and other non-text modules. Key points:

- Uses LLM calibration datasets such as `"NeelNanda/pile-10k"`.
- No special multimodal calibration or extra media data is required.
- Visual component modules identified using keys like `"vision_model"`, `"visual"`, `"audio"`, and `"multi_modal_projector"` remain at original precision.
- Provides good compression and minimal accuracy loss in multimodal pipelines.

### Full Model Quantization

If `quant_nontext_module=True`, the entire multimodal model is quantized, including vision and audio modules. This mode requires:

- Multimodal calibration datasets with image/video/audio data.
- `extra_data_dir` pointing to a directory or mapping with images/videos for non-text inputs.
- Installation of dependencies such as `pillow` and `torchvision`.
- Automatic batch size adjustment to 1 with gradient accumulation to preserve effective batch size.

Example usage:

```python
from auto_round import AutoRound

autoround = AutoRound(
    model_name="Qwen/Qwen2-VL-2B-Instruct",
    scheme="W4A16",
    dataset="liuhaotian/llava_conv_58k",
    quant_nontext_module=True,
    extra_data_dir="./data/coco/train2017",
)
output_dir = "./full_model_quant"
autoround.quantize_and_save(output_dir, format="auto_round")
```

Sources: `[auto_round/compressors/mllm/compressor.py:185-197]()`, `[auto_round/compressors/mllm/README.md:14-23]()`, `[auto_round/compressors/mllm/utils.py:24-39]()`

---

## Dataset Handling

Dataset selection is sensitive to model capabilities and quantization mode. The decision flow is:

```mermaid
graph TB
    Start["Start: Dataset Parameter"]
    QuantNonText{"quant_nontext_module flag set?"}
    IsTextOnly["_only_text_test()<br>Can model run text-only input?"]
    DatasetKnown{"Is dataset in CALIB_DATASETS?"}
    
    TextPath["Use Text Calibration Dataset<br>e.g., NeelNanda/pile-10k"]
    MLLMDataset["Use Multimodal Dataset:<br>LlavaDataset or local JSON"]
    
    Start --> QuantNonText
    QuantNonText -->|False| IsTextOnly
    QuantNonText -->|True| MLLMDataset
    
    IsTextOnly -->|Yes| DatasetKnown
    IsTextOnly -->|No| MLLMDataset
    
    DatasetKnown -->|Yes| TextPath
    DatasetKnown -->|No| MLLMDataset
```

- When `quant_nontext_module` is False, `_only_text_test()` attempts to run the model forward pass with text-only inputs to check compatibility.
  - If the model supports text-only input, standard LLM calibration datasets are used.
  - Otherwise, a multimodal dataset with images or related modalities is required.

- Supported calibration datasets include:
  - Text datasets: `"NeelNanda/pile-10k"`, HuggingFace text datasets.
  - Multimodal datasets: `"liuhaotian/llava_conv_58k"`, `"liuhaotian/llava_instruct_80k"`, `"liuhaotian/llava_instruct_150k"` or local JSON files referencing images and texts.

- `LlavaDataset` class in `mllm/dataset.py` manages dataset loading with fallback from local cache to remote download via HuggingFace Hub, supports role mapping, and handles image loading from extra data dirs.

Sources: `[auto_round/compressors/mllm/compressor.py:52-84]()`, `[auto_round/compressors/mllm/dataset.py:53-118]()`, `[auto_round/compressors/mllm/utils.py:28-38]()`

---

## Template System

Templates define model-specific conversation formatting rules and processing pipelines, encapsulated in the `Template` class.

```mermaid
graph LR
    subgraph "Template Registry"
        Templates["TEMPLATES dict (template.py)"]
        Factory["get_template() factory"]
    end
    
    subgraph "Template Components"
        TemplateObj["Template Instance"]
        ModelType["model_type: str"]
        Processor["processor: BasicProcessor"]
        Encode["_encode() method"]
    end
    
    subgraph "Input Preparation"
        RawData["Raw Data: messages + images"]
        EncodedData["Encoded prompt via _encode"]
        ProcessorInput["Processor.get_input()"]
        ModelInput["Model input tensors"]
    end
    
    Templates --> Factory
    Factory --> TemplateObj
    
    TemplateObj --> Encode
    TemplateObj --> Processor
    
    RawData --> EncodedData
    EncodedData --> ProcessorInput
    ProcessorInput --> ModelInput
```

- Templates are registered via `_register_template()` and capture formatting for user, assistant, system, function roles.
- The processor class (e.g., `BasicProcessor`, `HFProcessor`) manages input tensor creation and batching.
- Examples of registered templates include `"qwen2_vl"`, `"mllama"`, `"deepseek_vl_v2"`, `"mistral3_2"`.

Sources: `[auto_round/compressors/mllm/template.py:44-132]()`, `[auto_round/compressors/mllm/processor.py:40-108]()`

---

## Calibration Process and RAM Optimization

Calibration involves running the model on calibration datasets to gather statistics for quantization.

### Sequence Overview

```mermaid
sequenceDiagram
    participant Calib as calib()
    participant Loader as get_mllm_dataloader()
    participant Proc as processor.get_input()
    participant Model as model.forward()
    
    Calib->>Loader: Fetch batch of samples
    Loader->>Proc: Convert messages + images to tensors
    Proc-->>Loader: Batch inputs (input_ids, pixel_values, ...)
    Loader-->>Calib: Provide batch tensors
    
    loop For each calibration sample
        Calib->>Model: Forward pass
        Note over Model: Cache hidden states for quantization
    end
```

### RAM Optimization Strategies

Multimodal calibration can consume large amounts of GPU memory due to complex inputs (text + images + auxiliary tensors). To mitigate this:

- **Per-sample constant skipping:** The block forward execution skips caching tensors that are constant across samples (e.g., attention masks, fixed position IDs), preventing large `batch_size * nsamples` allocations.
- **Model-specific input replay:** For Gemma4 and similar models, special handling normalizes position IDs and manages shared KV caches during calibration.
- **Memory cleanup hooks:** MLLM calibration memory cleanup and multi-device memory reservation for non-target components (such as variational autoencoders or diffusion text encoders) reduce RAM pressure.

These improvements allow efficient calibration of large VLMs on single GPUs and avoid out-of-memory errors.

Sources: `[auto_round/compressors/mllm/compressor.py:307-443]()`, `[auto_round/special_model_handler.py:95-133]()`, `[auto_round/compressors/mllm/processor.py:78-82]()`

---

## Export and Sharding

Quantized multimodal models are often large, requiring sharding to manage storage and loading performance.

### `ShardWriter` Class Overview

- Monitors cumulative parameter size during quantization.
- Flushes partial weight shards to disk when reaching `max_shard_size` (default 1GB to 5GB depending on model bitwidth and size).
- Supports saving shards in `.safetensors` or PyTorch `.bin` formats.
- Supports immediate saving of quantized weights during compression to reduce peak memory usage.

This enables efficient export of large multimodal quantized models with high-bit precision.

Sources: `[auto_round/compressors/shard_writer.py:33-97]()`, `[auto_round/compressors/shard_writer.py:151-185]()`

---

## Supported Model Matrix

| Model Family             | Processor          | Template             | Quant Non-Text Supported |
|-------------------------|--------------------|----------------------|--------------------------|
| Qwen2-VL                | `Qwen2VLProcessor` | `qwen2_vl`           | ✔                        |
| Llama-3.2-Vision        | `HFProcessor`      | `mllama`             | ✔                        |
| Phi-3-Vision            | `HFProcessor`      | `hf`                 | ✔                        |
| Qwen2.5-Omni            | `Qwen2_5OmniProcessor` | `qwen2_5_omni`   | ✔                        |
| Qwen3-Omni-MoE          | `Qwen3OmniProcessor` | `qwen3_omni_moe`  | ✔                        |
| Mistral-Small-3.2       | `HFProcessor`      | `mistral3_2`         | ✘                        |

Sources: `[auto_round/compressors/mllm/template.py:120-132]()`, `[auto_round/special_model_handler.py:24-34]()`, `[auto_round/utils/model.py:42-45]()`

---

# Summary

The Multimodal Model Quantization pipeline in AutoRound builds upon the base compressor, extending it with:

- Detection and dispatch to `MLLMCompressor` for VLM and other multimodal models.
- Support for both text-only and full model quantization modes.
- Dataset templates and multimodal-specific dataset loading for calibration.
- Flexible processor handling for multimodal inputs.
- Calibration memory optimizations for large vision-language models.
- Export and sharding capabilities targeting large multimodal quantized models.

This enables users to compress cutting-edge vision and multimodal architectures with AutoRound while preserving accuracy and efficiency.

---

# References

- AutoRound dispatch and MLLMCompressor: `[auto_round/autoround.py:160-196]()`,[auto_round/compressors/mllm/compressor.py:86-306]()`
- Multimodal datasets and LlavaDataset: `[auto_round/compressors/mllm/dataset.py:53-118]()`
- Template system: `[auto_round/compressors/mllm/template.py:44-132]()`
- Processor classes: `[auto_round/compressors/mllm/processor.py:40-108]()`
- Utilities for image loading: `[auto_round/compressors/mllm/utils.py:28-38]()`
- Calibration memory optimizations and special model handlers: `[auto_round/compressors/mllm/compressor.py:307-443]()`, `[auto_round/special_model_handler.py:95-133]()`
- ShardWriter export: `[auto_round/compressors/shard_writer.py:33-97]()`, `[auto_round/compressors/shard_writer.py:151-185]()`

---

# Page: Diffusion Model Quantization

# Diffusion Model Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/calibration/base.py](auto_round/calibration/base.py)
- [auto_round/calibration/diffusion.py](auto_round/calibration/diffusion.py)
- [auto_round/calibration/llm.py](auto_round/calibration/llm.py)
- [auto_round/calibration/mllm.py](auto_round/calibration/mllm.py)
- [auto_round/compressors/diffusion/README.md](auto_round/compressors/diffusion/README.md)
- [auto_round/compressors/diffusion/README_CN.md](auto_round/compressors/diffusion/README_CN.md)
- [auto_round/compressors/diffusion/dataset.py](auto_round/compressors/diffusion/dataset.py)
- [auto_round/compressors/diffusion/tuning_cache.py](auto_round/compressors/diffusion/tuning_cache.py)
- [auto_round/compressors/diffusion_mixin.py](auto_round/compressors/diffusion_mixin.py)
- [auto_round/utils/dataset_utils.py](auto_round/utils/dataset_utils.py)
- [docs/svdquant_details.md](docs/svdquant_details.md)
- [docs/svdquant_details_CN.md](docs/svdquant_details_CN.md)
- [test/unit/common/calibration/test_diffusion.py](test/unit/common/calibration/test_diffusion.py)
- [test/unit/common/compressors/test_diffusion_mixin.py](test/unit/common/compressors/test_diffusion_mixin.py)
- [test/unit/common/compressors/test_diffusion_tuning_cache.py](test/unit/common/compressors/test_diffusion_tuning_cache.py)
- [test/unit/common/core/test_entry_normalization.py](test/unit/common/core/test_entry_normalization.py)
- [test/unit/common/models/test_diffusion_dataset.py](test/unit/common/models/test_diffusion_dataset.py)
- [test/unit/test_cpu/models/test_diffusion.py](test/unit/test_cpu/models/test_diffusion.py)
- [test/unit/test_cuda/models/test_diffusion.py](test/unit/test_cuda/models/test_diffusion.py)

</details>



## Purpose and Scope

This document covers the quantization of diffusion models (e.g., Flux, Stable Diffusion, Wan) using AutoRound. Diffusion models follow a fundamentally different architecture and inference pattern than text-based language models, requiring specialized handling during quantization. AutoRound uses a modular compressor architecture where diffusion-specific behavior is isolated in dedicated mixins and calibrators.

**Status**: Diffusion model quantization is experimental and currently validated primarily on Flux, Wan, and Ovis-Image models. Loading quantized diffusion models is not supported yet, so the `fake` format is used for quantization [auto_round/compressors/diffusion/README.md:9-12]().

Sources: [auto_round/compressors/diffusion/README.md:1-14](), [auto_round/compressors/diffusion_mixin.py:33-55]()

---

## Architecture Overview

### Compressor and Calibrator Selection

AutoRound uses a factory pattern to detect model types and assign specialized compressors. For diffusion models, the system combines a base compressor (typically `DataDrivenCompressor`) with the `DiffusionMixin` and the `DiffusionCalibrator`.

```mermaid
graph TB
    User["User: AutoRound(model, ...)"]
    Entry["auto_round/compressors/entry.py"]
    
    subgraph "Entity Space: Code Classes"
        DDC["DataDrivenCompressor"]
        DM["DiffusionMixin"]
        DC["DiffusionCalibrator"]
        BComp["BaseOrchestrator"]
        MC["ModelContext"]
    end
    
    User --> Entry
    Entry -- "detects diffusion via" --> MC
    Entry --> DDC
    DDC -- "Inherits" --> BComp
    DDC -- "Inherits" --> DM
    
    DM -- "_get_calibrator_kind() returns" --> Kind["'diffusion'"]
    Kind -- "triggers" --> DC
    
    DC -- "Inherits" --> LLMC["LLMCalibrator"]
```

**Diagram: Diffusion Model Detection and Routing**

Sources: [test/unit/common/compressors/test_diffusion_mixin.py:71-74](), [auto_round/calibration/diffusion.py:52](), [auto_round/compressors/diffusion_mixin.py:33-36]()

---

## Diffusion Calibration System

### Calibration Workflow

Unlike text models that use static token sequences, diffusion models require prompt-driven inference through a `DiffusionPipeline`. Each calibration sample triggers multiple denoising steps, during which intermediate features are cached.

```mermaid
sequenceDiagram
    participant C as DataDrivenCompressor
    participant Cal as DiffusionCalibrator
    participant Pipe as DiffusionPipeline
    participant B as Transformer Blocks
    
    C->>Cal: calib(nsamples, bs)
    Note over Cal: get_diffusion_dataloader()
    
    loop For each sample in dataloader
        Cal->>Pipe: pipe(prompts, num_inference_steps, ...)
        loop For each denoising step
            Pipe->>B: forward(hidden_states, ...)
            Note over B: wrap_block_forward_positional_to_kwargs
            B->>Cal: cache_inter_data() hook
        end
    end
    
    Cal-->>C: Collected Inputs
```

**Diagram: Diffusion Calibration Sequence**

The `DiffusionCalibrator` [auto_round/calibration/diffusion.py:53]() overrides standard behavior:
- **`_should_stop_cache_forward`**: Always returns `False` because diffusion models must run *all* denoising steps to collect enough input distributions [auto_round/calibration/diffusion.py:67-70]().
- **`_wrap_block_forward`**: Converts positional arguments to keyword arguments using `wrap_block_forward_positional_to_kwargs` to handle complex diffusion block signatures [auto_round/calibration/diffusion.py:63-65]().
- **I2V Support**: The calibrator detects if the pipeline requires an image input (Image-to-Video/Image-to-Image) by inspecting the pipeline signature and provides a synthetic gray image if needed [auto_round/calibration/diffusion.py:71-97]().
- **Pipeline Placement**: The `_prepare_pipeline_for_calibration` function handles placing the diffusion pipeline on the target device, optionally enabling model CPU offload for `low_gpu_mem_usage` scenarios [auto_round/calibration/diffusion.py:39-49]().

Sources: [auto_round/calibration/diffusion.py:14-162](), [auto_round/calibration/diffusion.py:63-70](), [auto_round/calibration/diffusion.py:39-49]()

---

## Configuration and Usage

### Diffusion-Specific Parameters

Diffusion quantization is controlled via `DiffusionMixin` which initializes parameters for the generative workflow.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `guidance_scale` | 7.5 | Controls how much the image generation follows the text prompt [auto_round/compressors/diffusion_mixin.py:60](). |
| `num_inference_steps` | 50 | Reference number of denoising steps [auto_round/compressors/diffusion_mixin.py:61](). |
| `calib_num_inference_steps` | 8 | Number of denoising steps used to collect calibration inputs [auto_round/compressors/diffusion_mixin.py:62](). |
| `generator_seed` | `None` | Seed for initial noise generation [auto_round/compressors/diffusion_mixin.py:63](). |
| `diffusion_tuning_cache_size` | 0 | Extra persistent GPU buffer budget in GiB for single-CUDA SignRound prefetch with `low_gpu_mem_usage`. "auto" selects a conservative budget [auto_round/compressors/diffusion_mixin.py:69](). |

### Batch Size Reset Logic

For tuning (`iters > 0`), the system automatically resets `batch_size` to 1 and adjusts `gradient_accumulate_steps`. This is necessary because diffusion calibration involves complex pipeline logic that typically does not support batching across non-text modules during the caching phase [auto_round/compressors/diffusion_mixin.py:92-113]().

Sources: [auto_round/compressors/diffusion_mixin.py:57-113](), [test/unit/common/compressors/test_diffusion_mixin.py:26-32]()

---

## Implementation Details

### Model Loading and Formats

Currently, quantized diffusion models should be saved in `auto_round` format. The `fake` format is primarily for research or debugging [auto_round/compressors/diffusion/README.md:9-12]().

```python
# API Example
autoround = AutoRound(
    "black-forest-labs/FLUX.1-dev",
    scheme="MXFP8",
    dataset="coco2014",
    calib_num_inference_steps=8,
    guidance_scale=7.5,
    generator_seed=None,
    batch_size=1,
)
# Save the quantized model
output_dir = "./tmp_autoround"
autoround.quantize_and_save(output_dir, format="auto_round", inplace=True)
```

Sources: [auto_round/compressors/diffusion/README.md:17-35]()

### Calibration Dataset Structure
For diffusion models, `opens2v` is used as the default calibration dataset. Pass `--dataset coco2014` to use COCO2014 explicitly [auto_round/compressors/diffusion/README.md:93-94](). To use custom prompts, a `.tsv` file is used:
```text
id      caption        image
0       YOUR_PROMPT    OPTIONAL_IMAGE_PATH
1       YOUR_PROMPT    OPTIONAL_IMAGE_PATH
...     ...            ...
```
The `image` column is optional and required by image-to-video pipelines [auto_round/compressors/diffusion/README.md:98-102](). The `_load_coco_dataframe` and `_load_opens2v_dataframe` functions handle downloading and caching these datasets [auto_round/compressors/diffusion/dataset.py:138-166](), [auto_round/compressors/diffusion/dataset.py:170-200]().

Sources: [auto_round/compressors/diffusion/README.md:93-102](), [auto_round/compressors/diffusion/dataset.py:138-166](), [auto_round/compressors/diffusion/dataset.py:170-200]()

### Multi-Transformer Support
Certain pipelines (e.g., Wan2.2) contain multiple transformer components. `DiffusionMixin` includes logic to find and align devices/dtypes for secondary transformers beyond the primary one [auto_round/compressors/diffusion_mixin.py:135-167](). The `_find_additional_transformers` method identifies these components [test/unit/common/compressors/test_diffusion_mixin.py:120-146]().

Sources: [auto_round/compressors/diffusion_mixin.py:135-167](), [test/unit/common/compressors/test_diffusion_mixin.py:120-146]()

### Evaluation Metrics
AutoRound provides a `diffusion_eval` utility to compute standard generative metrics:
- **CLIP Score**: Text-image alignment.
- **CLIP-IQA**: Image quality assessment.
- **ImageReward**: Human preference modeling.

Sources: [auto_round/compressors/diffusion/README.md:59-75]()

### Support Matrix
AutoRound has been validated on the following architectures:
- **Flux**: `black-forest-labs/FLUX.1-dev`
- **Wan**: `Wan-AI/Wan2.2-T2V-A14B-Diffusers`, `Wan-AI/Wan2.2-I2V-A14B-Diffusers`, `Wan-AI/Wan2.2-TI2V-5B-Diffusers`
- **Ovis**: `AIDC-AI/Ovis-Image-7B`
- **Z-Image**: `Tongyi-MAI/Z-Image`, `Tongyi-MAI/Z-Image-Turb`
- **Stable Audio**: `stabilityai/stable-audio-open-1.0` (using `audiocaps` dataset)
- **Cosmos**: `nvidia/Cosmos3-Nano`, `nvidia/Cosmos3-Super`
- **NextStep**: `stepfun-ai/NextStep-1.1`

Sources: [auto_round/compressors/diffusion/README.md:73-89]()

---

# Page: Calibration Datasets

# Calibration Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/algorithms/block_runner.py](auto_round/algorithms/block_runner.py)
- [auto_round/calib_dataset.py](auto_round/calib_dataset.py)
- [auto_round/calibration/base.py](auto_round/calibration/base.py)
- [auto_round/calibration/diffusion.py](auto_round/calibration/diffusion.py)
- [auto_round/calibration/inputs.py](auto_round/calibration/inputs.py)
- [auto_round/calibration/llm.py](auto_round/calibration/llm.py)
- [auto_round/calibration/mllm.py](auto_round/calibration/mllm.py)
- [auto_round/compressors/diffusion/README_CN.md](auto_round/compressors/diffusion/README_CN.md)
- [auto_round/compressors/diffusion/dataset.py](auto_round/compressors/diffusion/dataset.py)
- [auto_round/utils/dataset_utils.py](auto_round/utils/dataset_utils.py)
- [auto_round/utils/device_manager.py](auto_round/utils/device_manager.py)
- [test/unit/common/calibration/test_diffusion.py](test/unit/common/calibration/test_diffusion.py)
- [test/unit/common/core/test_calib_dataset_subprocess.py](test/unit/common/core/test_calib_dataset_subprocess.py)
- [test/unit/common/models/test_diffusion_dataset.py](test/unit/common/models/test_diffusion_dataset.py)
- [test/unit/common/utils/test_calib_dataset_helpers.py](test/unit/common/utils/test_calib_dataset_helpers.py)

</details>



Calibration datasets provide sample inputs used during the quantization tuning process to optimize weight rounding and minimize accuracy loss. AutoRound feeds calibration data through the model to collect intermediate activations, which guide the optimization of quantization parameters (e.g., via SignRound or AdamRound). The quality and relevance of calibration data directly impacts quantized model accuracy.

This page covers dataset loading, preprocessing, tokenization, and integration hooks. For details on the optimization algorithms themselves, see [Quantization Pipeline]().

## Dataset Registration System

AutoRound uses a decorator-based registry to map dataset names to loader functions. All registered datasets are stored in the `CALIB_DATASETS` dictionary [auto_round/calib_dataset.py:57]().

### Registration Pattern

Each dataset loader function is registered using the `@register_dataset` decorator with one or more alias names:

```python
@register_dataset(["NeelNanda/pile-10k", "pile-10k"])
def get_pile_dataset(tokenizer, seqlen, dataset_name, split, seed, 
                     apply_chat_template, system_prompt):
    # Implementation
    pass
```

The decorator supports multiple aliases to handle both full HuggingFace paths and short names [auto_round/calib_dataset.py:167-189](). Loaders are looked up in `get_dataset()` by matching against registered keys.

**Sources:** [auto_round/calib_dataset.py:57](), [auto_round/calib_dataset.py:167-189](), [test/unit/common/utils/test_calib_dataset_helpers.py:28-55]()

## Dataset Loading Pipeline

AutoRound implements a robust loading pipeline that includes deterministic fingerprinting for caching.

### Deterministic Caching
HuggingFace `datasets` uses `dill` to serialize transform functions. Since tokenizers are not reliably serializable, AutoRound computes a stable fingerprint in `_make_map_fingerprint` using the tokenizer name, sequence length, and prompt strings. This ensures that re-running quantization loads processed data from disk instead of re-tokenizing.

### Data Flow Diagram

```mermaid
graph TD
    Input["Dataset string<br/>e.g., 'pile-10k'"]
    Parse["Parse dataset syntax<br/>Extract split, num, concat<br/>auto_round/utils/dataset_utils.py:53-62"]
    
    Lookup["Lookup loader in<br/>CALIB_DATASETS<br/>auto_round/calib_dataset.py:185"]
    
    Load["Execute loader function<br/>e.g. get_pile_dataset<br/>auto_round/calib_dataset.py:185"]
    
    Tokenize["Apply tokenizer_function<br/>via Dataset.map()<br/>auto_round/calib_dataset.py:144-163"]
    
    Fingerprint["_make_map_fingerprint<br/>Stable cache hash<br/>auto_round/calib_dataset.py:120-141"]
    
    Filter["Filter by sequence length<br/>auto_round/calib_dataset.py:743-752"]
    
    Concat["Concatenate if enabled<br/>concat_dataset_element<br/>auto_round/calib_dataset.py:754-797"]
    
    Format["Set format to torch<br/>Cast to int64/int8<br/>auto_round/calib_dataset.py:854-864"]
    
    Output["Processed Dataset<br/>Ready for calibration"]
    
    Input --> Parse
    Parse --> Lookup
    Lookup --> Load
    Load --> Tokenize
    Tokenize --> Fingerprint
    Fingerprint --> Concat
    Concat --> Filter
    Filter --> Format
    Format --> Output
```

**Sources:** [auto_round/calib_dataset.py:120-141](), [auto_round/calib_dataset.py:144-163](), [auto_round/calib_dataset.py:185](), [auto_round/calib_dataset.py:754-797](), [auto_round/utils/dataset_utils.py:53-62]()

### Advanced Dataset Syntax

Dataset strings support colon-separated options [auto_round/utils/dataset_utils.py:53-62]():
`dataset_name:split=train:num=100:concat=false:apply_chat_template=true`

**Options:**
- `split`: Dataset split (e.g., `train`, `test`). Can combine: `split=train+test`.
- `num`: Number of samples to use.
- `concat`: Whether to concatenate samples to fill `seqlen` (default: `false` for most).
- `apply_chat_template`: Apply tokenizer's chat template (default: `false`).

**Code Calibration Mix**: The `get_code_calibration_dataset` function builds a balanced mix of `opencode-instruct` and `github-code-clean` based on the requested sample count [auto_round/calib_dataset.py:141-164]().

**Sources:** [auto_round/calib_dataset.py:141-164](), [auto_round/utils/dataset_utils.py:53-62]()

### Subprocess Preprocessing

To prevent issues with OpenMP thread pools and `multiprocessing.get_context("fork")` on macOS, dataset preprocessing is optionally run in a separate process. This uses `multiprocessing.get_context("spawn")` on macOS and `multiprocessing.get_context("fork")` on Linux [test/unit/common/core/test_calib_dataset_subprocess.py:55-70](), [test/unit/common/core/test_calib_dataset_subprocess.py:71-85](). Windows falls back to in-process processing [test/unit/common/core/test_calib_dataset_subprocess.py:87-99]().

Network errors during subprocess loading are caught, and if `modelscope` is installed, AutoRound attempts to fall back to the ModelScope FineWeb-Edu mirror [auto_round/calib_dataset.py:98-122](), [test/unit/common/core/test_calib_dataset_subprocess.py:101-142]().

**Sources:** [auto_round/calib_dataset.py:98-122](), [test/unit/common/core/test_calib_dataset_subprocess.py:55-70](), [test/unit/common/core/test_calib_dataset_subprocess.py:71-85](), [test/unit/common/core/test_calib_dataset_subprocess.py:87-99](), [test/unit/common/core/test_calib_dataset_subprocess.py:101-142]()

## Tokenization and Chat Templates

### Tokenization Logic
The `get_tokenizer_function` factory creates a processing function that applies truncation and max length.

### Chat Template Application
When `apply_chat_template=True`, the `apply_chat_template_to_samples` function wraps text in conversation format.

```mermaid
flowchart TD
    RawText["Raw text samples"]
    
    BuildMsg["Build message structure<br/>[role: system, content: prompt]<br/>[role: user, content: text]<br/>auto_round/utils/dataset_utils.py:100-108"]
    
    ApplyTemplate["tokenizer.apply_chat_template<br/>tokenize=False<br/>add_generation_prompt=True<br/>auto_round/utils/dataset_utils.py:110-114"]
    
    Fallback["Fallback: Remove system role<br/>If template fails<br/>auto_round/utils/dataset_utils.py:115-122"]
    
    Tokenize["tokenizer<br/>truncation=True<br/>max_length=seqlen<br/>auto_round/utils/dataset_utils.py:125"]
    
    Output["Tokenized chat inputs"]
    
    RawText --> BuildMsg
    BuildMsg --> ApplyTemplate
    ApplyTemplate -->|Success| Tokenize
    ApplyTemplate -->|Failure| Fallback
    Fallback --> Tokenize
    Tokenize --> Output
```

If the tokenizer's chat template fails with a system role, AutoRound automatically retries by removing the system role to ensure compatibility with models like DeepSeek [auto_round/utils/dataset_utils.py:115-122]().

**Sources:** [auto_round/utils/dataset_utils.py:100-108](), [auto_round/utils/dataset_utils.py:110-114](), [auto_round/utils/dataset_utils.py:115-122](), [auto_round/utils/dataset_utils.py:125]()

## Multimodal Calibration

Multimodal Large Language Models (MLLMs) require specialized datasets and templates to handle image-text interleaving.

### MLLM Dataset Registry
MLLM datasets are registered in `auto_round/compressors/mllm/dataset.py` via the `MLLM_DATASET` dictionary. Loaders like `LlavaDataset` handle downloading from HuggingFace or loading from local paths.

The `MLLMCalibrator` [auto_round/calibration/mllm.py:36]() is responsible for driving the multimodal model during calibration. It uses `get_mllm_dataloader` [auto_round/calibration/mllm.py:146-154]() to prepare the data, which can switch to a default dataset like `liuhaotian/llava_conv_58k` if the provided dataset is unsuitable for calibrating non-text modules [auto_round/calibration/mllm.py:102-109]().

### Template Processing
The `Template` class in MLLM workflows abstracts the model-specific prompt formatting. It uses the model's `processor` to convert text and images into tensors.

**Sources:** [auto_round/calibration/mllm.py:36](), [auto_round/calibration/mllm.py:102-109](), [auto_round/calibration/mllm.py:146-154]()

## Diffusion Calibration

Diffusion models also have specific calibration requirements, handled by the `DiffusionCalibrator` [auto_round/calibration/diffusion.py:53]().

### Diffusion Dataset Loading
The `DiffusionCalibrator` uses `get_diffusion_dataloader` [auto_round/calibration/diffusion.py:103-105]() to load datasets. This function supports various sources, including COCO and OpenS2V [auto_round/compressors/diffusion/dataset.py:32-43](). For image-to-video (I2V) tasks, it handles downloading and caching images [auto_round/compressors/diffusion/dataset.py:138-166]().

### Pipeline Preparation
The `_prepare_pipeline_for_calibration` function moves the diffusion pipeline to the target device, optionally enabling CPU offload for low GPU memory usage [auto_round/calibration/diffusion.py:39-47]().

### Block Forward Wrapping
Diffusion models often have different forward signature conventions (e.g., positional arguments). The `_wrap_block_forward` method in `DiffusionCalibrator` converts positional arguments to keyword arguments for compatibility [auto_round/calibration/diffusion.py:65-67](). The `BlockForwardRunner` also registers specific output key orders for various diffusion transformer blocks (e.g., `FluxTransformerBlock`, `StableAudioDiTBlock`) [auto_round/algorithms/block_runner.py:73-78]().

**Sources:** [auto_round/algorithms/block_runner.py:73-78](), [auto_round/calibration/diffusion.py:39-47](), [auto_round/calibration/diffusion.py:53](), [auto_round/calibration/diffusion.py:65-67](), [auto_round/calibration/diffusion.py:103-105](), [auto_round/compressors/diffusion/dataset.py:32-43](), [auto_round/compressors/diffusion/dataset.py:138-166](), [test/unit/common/models/test_diffusion_dataset.py:32-54](), [test/unit/common/models/test_diffusion_dataset.py:57-96](), [test/unit/common/models/test_diffusion_dataset.py:98-115]()

## Calibration Hooks and Input Handling

During the calibration phase, AutoRound captures the inputs to each block to allow for local, block-wise optimization.

### Capture and Preprocessing
The `BlockForwardRunner` executes the block forwards [auto_round/algorithms/block_runner.py:90-108](). Captured inputs are processed by `preprocess_block_inputs` [auto_round/calibration/inputs.py:66-72]() which:
1. **Splits** inputs into `input_ids` (primary hidden states) and `input_others` (auxiliary kwargs like masks) [auto_round/calibration/inputs.py:26-55]().
2. **Moves** data to the `cache_device` (usually CPU) to save GPU memory [auto_round/calibration/inputs.py:89-93]().
3. **Casts** tensors to the appropriate precision (e.g., `amp_dtype`) [auto_round/calibration/inputs.py:96-108]().

### Algorithm Hooks
The `Calibrator` base class [auto_round/calibration/base.py:38]() defines the interface for calibration. The `LLMCalibrator` [auto_round/calibration/llm.py:53]() implements the core logic for text-only models, including handling device mapping and memory management during calibration [auto_round/calibration/llm.py:101-155]().

Quantizers can register specific hooks to collect statistics during calibration:
- `register_fp_input_forward_hooks`: Used to collect statistics from the reference FP model (e.g., `imatrix` for Optimized RTN).
- `register_qinput_forward_hooks`: Used to collect stats from quantized activations when cascaded quantization is enabled.

**Sources:** [auto_round/algorithms/block_runner.py:90-108](), [auto_round/calibration/base.py:38](), [auto_round/calibration/inputs.py:26-55](), [auto_round/calibration/inputs.py:66-72](), [auto_round/calibration/inputs.py:89-93](), [auto_round/calibration/inputs.py:96-108](), [auto_round/calibration/llm.py:53](), [auto_round/calibration/llm.py:101-155]()

---

# Page: Export Formats

# Export Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/export/__init__.py](auto_round/export/__init__.py)
- [auto_round/export/utils.py](auto_round/export/utils.py)
- [test/integration/test_cpu/requirements_inc.txt](test/integration/test_cpu/requirements_inc.txt)
- [test/unit/common/export/test_export_utils.py](test/unit/common/export/test_export_utils.py)

</details>



This page provides a high-level overview of the export formats supported by AutoRound. Export formats define how quantized weights, scales, and related parameters are packed and serialized for various inference backends and hardware targets. Understanding these formats is essential for ensuring compatibility between the quantized models and deployment environments.

## Overview

AutoRound bridges advanced quantization tuning with diverse deployment targets by supporting multiple export formats. After tuning quantization parameters, models can be exported into different formats, each tailored to specific inference backends, hardware platforms, and quantization schemes.

The export system is based on a registry of `OutputFormat` classes defined in [`auto_round/export/formats/base.py`](auto_round/export/formats/base.py#L45-L68), with subclasses implementing backend-specific serialization logic. These formats encapsulate packing logic for quantized layers and handle compatibility checks.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserReq["User chooses format (e.g. 'auto_gptq', 'gguf', 'auto_round')"]
    end
    subgraph "Code Entity Space"
        BackendDT["BackendDataType (Enum)"]
        OutFormat["OutputFormat.register()"]
        PackFunc["pack_layer()"]
        SaveFunc["save_quantized_as_...()"]
        
        UserReq --> BackendDT
        BackendDT --> OutFormat
        OutFormat --> PackFunc
        PackFunc --> SaveFunc
        
        SaveFunc --> GGUF["export_to_gguf"]
        SaveFunc --> GPTQ["export_to_autogptq"]
        SaveFunc --> AWQ["export_to_awq"]
        SaveFunc --> ARNative["export_to_autoround"]
        SaveFunc --> LLMC["export_to_llmcompressor"]
    end

    GGUF -.-> |"llama.cpp (CPU)"| CPU["Edge Devices"]
    GPTQ -.-> |"AutoGPTQ / vLLM (CUDA)"| CUDA["NVIDIA GPUs"]
    ARNative -.-> |"Intel IntelXPU/HPU/CPU"| XPU["Intel Hardware"]
    LLMC -.-> |"compressed-tensors / vLLM"| FP8["Specialized FP8 & MXFP4"]
```
This diagram highlights how user-specified format choices map to code entities controlling the export pipeline.

Sources: [auto_round/export/formats/base.py:45-68](), [auto_round/export/formats/base.py:119-129](), [auto_round/export/formats/backends/autoround.py:28-34]().

## Format Selection and Compatibility

Format selection is driven by the `OutputFormat` registry and strictly validated via integration with `QuantizationScheme` definitions ([`auto_round/schemes.py`](auto_round/schemes.py#L35)). The system enforces constraints like tensor size divisibility to guarantee kernel compatibility on target hardware ([`auto_round/export/formats/base.py`](auto_round/export/formats/base.py#L70-L91)).

| Format Key | Implementation Class       | Primary Target                     | Supported Quantization Schemes and Features                          |
|------------|----------------------------|----------------------------------|----------------------------------------------------------------------|
| `auto_round`  | `AutoRoundFormat`          | Intel CPU/XPU/HPU, CUDA          | W4A16, MXFP4, FP8_STATIC; native packing and Triton activation quantization ([autoround.py:35-52]()) |
| `auto_gptq`  | `AutoGPTQFormat`            | NVIDIA GPU (standard AutoGPTQ)   | W2-W8 symmetric integer; dynamic configuration of layers ([export_to_autogptq/export.py:58-62]())       |
| `auto_awq`  | `AutoAWQFormat`              | NVIDIA GPU (asymmetric AWQ)      | 4-bit asymmetric quantization with WQLinear_GEMM support ([export_to_awq/export.py:120-123]())            |
| `gguf`      | `GGUFFormat`                | llama.cpp ecosystem (CPU)         | Various block types (Q4_K_M, Q2_K); double quantization support and llama.cpp headers                      |
| `llm-compressor` | `LLMCompressorFormat`        | vLLM, compressed-tensors backend | Experimental floating-point formats NVFP4, MXFP4, FP8_STATIC ([export_to_llmcompressor/export.py:69-80]()) |

For detailed format selection advice based on hardware, backend compatibility, and quantization scheme, see the child page [Format Selection Guide](#9.1).

Sources: [auto_round/export/formats/base.py:131-143](), [auto_round/export/formats/backends/autoround.py:35-52](), [auto_round/export/formats/base.py:70-91]().

## Supported Export Formats

### AutoRound Format (Native)

The AutoRound format is the native serialization format designed primarily for Intel hardware (CPU, XPU, HPU) but is also usable on CUDA devices. It supports advanced packing logic—including Triton-based activation quantization—and can handle Intel-specific quantized data types like `MXINT4` and `NVFP4_E5M3` [autoround.py:44-51](). This format emphasizes flexible packing and backend compatibility.

For in-depth details see [AutoRound Format](#9.2).

Sources: [auto_round/export/export_to_autoround/export.py:56-79](), [auto_round/export/formats/backends/autoround.py:137-146]().

---

### GPTQ Format

`auto_gptq` exports models conforming to the popular AutoGPTQ format supporting NVIDIA GPU execution. It features dynamic layer configuration mapping from AutoRound's regex style to AutoGPTQ's dynamic quantizer configs and uses `get_autogptq_packing_qlinear` for packing selection. It enables CUDA kernel optimizations for efficient inference.

For full details, including CUDA kernel support, see [GPTQ Format](#9.3).

Sources: [auto_round/export/export_to_autogptq/export.py:86-108](), [auto_round/export/export_to_autogptq/export.py:147-161]().

---

### AWQ Format

The `auto_awq` format targets asymmetric 4-bit quantization optimized for NVIDIA GPUs using the `WQLinear_GEMM` kernel. It carefully manages modules that should remain in higher precision to preserve model accuracy. This format facilitates efficient inference for asymmetric quantization schemes.

For further information on AWQ export and integration, see [AWQ Format](#9.4).

Sources: [auto_round/export/export_to_awq/export.py:60-111](), [auto_round/export/export_to_awq/export.py:134-143]().

---

### GGUF Format

The GGUF format is primarily used by the `llama.cpp` ecosystem for CPU-based inference of quantized LLMs. AutoRound supports multiple GGUF block types such as Q4_K_M and Q2_K, double quantization, and integrates specialized model metadata for correct header construction.

For technical specifics on GGUF block types, conversion, and llama.cpp integration, see [GGUF Format](#9.5).

---

### LLM-Compressor Format

This format leverages the `compressed-tensors` library to enable experimental quantization schemes including FP8 static, NVFP4, and MXFP4. It includes hardware compatibility logic such as the Intel Gaudi2 `float8_e4m3fnuz` quantization flavor and integrates tightly with vLLM inference frameworks that support these advanced formats.

For detailed discussion of experimental quantization and compression workflows, see [LLM-Compressor Format](#9.6).

Sources: [auto_round/export/export_to_llmcompressor/export.py:66-95](), [auto_round/export/export_to_llmcompressor/export_to_static_fp.py:148-161]().

## Export Workflow Logic

The export process is a stepwise pipeline:

1. **Compatibility Check** — The selected `OutputFormat` verifies compatibility with the quantization scheme and layer configuration, possibly updating configurations [base.py:176-185]().
2. **Layer Packing** — Quantized layers are packed via the `pack_layer()` method into backend formats.
3. **Saving Mode Detection** — `is_immediate_saving_mode()` determines if serialization happens block-by-block during quantization or deferred after all layers are processed.
4. **Model Serialization** — The packed layers and metadata are saved to disk using backend-specific exporters ([utils.py:69-85](), [export_to_autoround/export.py:143-159]()).

```mermaid
flowchart LR
    subgraph "Export Logic"
        Check["OutputFormat.check_and_reset_format()"]
        Pack["pack_layer()"]
        MetaCheck["is_immediate_saving_mode()"]
        Save["save_model()"]
    end
    subgraph "Code Entities"
        BaseQ["BaseQuantizer"]
        LayerCfg["layer_config (dict)"]
        ShardW["ShardWriter"]
    end

    BaseQ --> Check
    Check -->|Updates layer_config| LayerCfg
    LayerCfg --> Pack
    Pack --> MetaCheck
    MetaCheck -->|True: Immediate saving| ShardW
    MetaCheck -->|False: Deferred saving| Save
```

This design helps manage memory during export, especially for large models or constrained environments.

Sources: [auto_round/export/formats/base.py:176-185](), [auto_round/export/utils.py:69-85](), [auto_round/export/export_to_autoround/export.py:143-159]().

---

## Links to Child Pages for Detailed Coverage

| Section      | Title                           | Description                                                  |
|--------------|--------------------------------|--------------------------------------------------------------|
| 9.1          | Format Selection Guide          | How to select the right export format given hardware backend and quant scheme. |
| 9.2          | AutoRound Format                | Native AutoRound format: packing logic, qlinear variants, backend support. |
| 9.3          | GPTQ Format                    | AutoGPTQ export format, its dynamic config mapping and CUDA kernel optimizations. |
| 9.4          | AWQ Format                    | AutoAWQ export details and integration of WQLinear_GEMM modules. |
| 9.5          | GGUF Format                    | GGUF block types, double quantization, llama.cpp compatibility. |
| 9.6          | LLM-Compressor Format          | Support for experimental FP8/NVFP4/MXFP4 schemes and compressed tensor integration. |

Users should refer to these pages for comprehensive technical details and code references.

---

This overview situates the AutoRound export formats within the end-to-end quantization and deployment pipeline. Correct format selection and understanding export internals are critical for achieving efficient and accurate inference results on supported hardware targets.  

Sources:  
- [auto_round/export/formats/base.py:45-68,70-91,119-143,176-185]()  
- [auto_round/export/formats/backends/autoround.py:28-52,137-146]()  
- [auto_round/export/export_to_autoround/export.py:56-79,143-159]()  
- [auto_round/export/export_to_autogptq/export.py:58-62,86-108,147-161]()  
- [auto_round/export/export_to_awq/export.py:60-111,120-123,134-143]()  
- [auto_round/export/export_to_llmcompressor/export.py:66-95]()  
- [auto_round/export/export_to_llmcompressor/export_to_static_fp.py:148-161]()  
- [auto_round/export/utils.py:69-85]()

---

# Page: Format Selection Guide

# Format Selection Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/experimental/qmodules/fake.py](auto_round/experimental/qmodules/fake.py)
- [auto_round/experimental/qmodules/nvfp4_e5m3.py](auto_round/experimental/qmodules/nvfp4_e5m3.py)
- [auto_round/export/formats/backends/fake.py](auto_round/export/formats/backends/fake.py)
- [auto_round/export/utils.py](auto_round/export/utils.py)
- [test/integration/test_cpu/requirements_inc.txt](test/integration/test_cpu/requirements_inc.txt)
- [test/unit/common/export/test_export_utils.py](test/unit/common/export/test_export_utils.py)
- [test/unit/test_cpu/export/test_fake_format.py](test/unit/test_cpu/export/test_fake_format.py)

</details>





## Purpose and Scope

This page provides comprehensive guidance on selecting the appropriate export format in AutoRound based on your quantization scheme, target hardware platform, and inference backend compatibility. It explains the architectural design of the format dispatch system, the characteristics and constraints of each supported format, and strategic recommendations for practical deployment scenarios.

Choosing the right format affects runtime performance, hardware utilization, and compatibility with downstream inference pipelines, so understanding these aspects is crucial for successful deployment.

For detailed descriptions of individual formats, refer to the respective documentation pages:
- **9.2 AutoRound Format** – Native format supporting Intel CPU, XPU, HPU, and CUDA backends.
- **9.3 GPTQ Format** – AutoGPTQ compatibility for CUDA kernels.
- **9.4 AWQ Format** – AutoAWQ asymmetric 4-bit CUDA kernels.
- **9.5 GGUF Format** – llama.cpp ecosystem, CPU/Edge-friendly.
- **9.6 LLM-Compressor Format** – Modern schemes like NVFP4, MXFP4, FP8_STATIC.


---

## Export Format System Architecture

AutoRound employs a modular, extensible format selection system implemented primarily in the `resolve_formats` function [auto_round/export/formats.py:844-933](). This function takes user input (such as CLI flags or API parameters) along with quantization scheme metadata and outputs a list of validated export format handlers.

These format handlers are subclasses of the abstract base class `OutputFormat` [auto_round/export/formats.py:214-252](), which define the interface for checking scheme compatibility, layer packing, and saving quantized weights.

The system design supports multiple formats coexisting in one export (comma-separated format strings), automatic format expansion (e.g., GGUF presets), and scheme compatibility checks to prevent unsupported combinations.

### Natural Language to Code Entity Mapping: Format Dispatch

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserStr["Format String Input<br/>'auto_round,mlx'"]
        SchemeReq["Quantization Scheme Requirement"]
    end
    
    subgraph "Code Entity Space: auto_round/export/formats.py"
        ResolveFormats["resolve_formats()<br/>Line 844"]
        Validate["Format Validation Logic<br/>Line 880"]
        OutputFormat["OutputFormat (ABC)<br/>Line 214"]
        
        subgraph "Concrete Implementations"
            AutoRoundFmt["AutoRoundFormat<br/>Line 254"]
            MLXFmt["MLXFormat<br/>Line 368"]
            LLMCFmt["LLMCompressorFormat<br/>Line 442"]
            GPTQFmt["AutoGPTQFormat<br/>Line 615"]
            AWQFmt["AutoAWQFormat<br/>Line 694"]
            GGUFFmt["GGUFFormat<br/>Line 752"]
            FakeFmt["FakeFormat<br/>Line 333"]
        end
    end
    
    UserStr --> ResolveFormats
    SchemeReq --> ResolveFormats
    ResolveFormats --> Validate
    Validate --> OutputFormat
    OutputFormat --> AutoRoundFmt
    OutputFormat --> MLXFmt
    OutputFormat --> LLMCFmt
    OutputFormat --> GPTQFmt
    OutputFormat --> AWQFmt
    OutputFormat --> GGUFFmt
    OutputFormat --> FakeFmt
```

**Sources:** [auto_round/export/formats.py:214-252](), [auto_round/export/formats.py:844-933](), [auto_round/formats.py:54-70]()


---

## Available Export Formats

AutoRound supports multiple export formats optimized for different hardware and deployment contexts. Table below summarizes key formats, their representative classes, primary use cases, and format flags recognized by the system:

| Format Name        | Representative Class      | Primary Use Case                         | Format String Flag          |
|--------------------|---------------------------|----------------------------------------|----------------------------|
| **auto_round**      | `AutoRoundFormat`          | Native Intel x86 CPU, XPU, HPU backends | `"auto_round"`             |
| **mlx**             | `MLXFormat`                | Apple Silicon M1/M2 family deployment   | `"mlx"`                    |
| **auto_gptq**       | `AutoGPTQFormat`           | CUDA symmetric quantization (2,3,4,8b) | `"auto_gptq"`              |
| **auto_awq**        | `AutoAWQFormat`            | CUDA asymmetric 4-bit GEMM kernels      | `"auto_awq"`               |
| **gguf**            | `GGUFFormat`               | Portable CPU/Edge ecosystem (llama.cpp) | `"gguf:q4_k_m"`, `"gguf:q2_k"` etc. |
| **llm_compressor**  | `LLMCompressorFormat`      | Experimental schemes (NVFP4, MXFP4, FP8) | `"llm_compressor"`         |
| **fake**            | `FakeFormat`               | Research, debugging with no real packing | `"fake"`                   |

**Sources:** [auto_round/export/formats.py:254-331](), [auto_round/export/formats.py:368-440](), 
[auto_round/export/formats.py:442-613](), [auto_round/export/formats.py:615-692](), [auto_round/export/formats.py:694-750](), 
[auto_round/export/formats.py:752-842]()


---

## Scheme-Format Compatibility Matrix

Each export format class implements an `is_support_scheme()` method to declare compatibility with specific quantization schemes. This matrix summarizes compatibility constraints, including bitwidths and symmetry requirements:

| Format Name      | Supported Schemes and Constraints                                                                                                 |
|------------------|----------------------------------------------------------------------------------------------------------------------------------|
| **auto_round**   | Supports wide range: W2/3/4/8A16, MXFP4/MXFP8, NVFP4, FP8, BF16; broadest scheme support; CPU, XPU, HPU, CUDA native backends. [auto_round/export/formats.py:259-269]() |
| **mlx**          | Supports W2/3/4/5/6/8A16 with native mixed-bitlayer support specific to Apple Silicon. [auto_round/export/formats.py:373-379]() |
| **auto_awq**     | Strict 4-bit asymmetric quantization; CUDA GEMM kernels optimized for AWQ schemes. [auto_round/export/formats.py:699-703]()     |
| **auto_gptq**    | Supports W2/3/4/8A16 symmetric; Marlin CUDA kernels optimized for symmetric weights. [auto_round/export/formats.py:620-625]()  |
| **llm_compressor**| Supports NVFP4, MXFP4/8, W4/8A16, FP8_BLOCK; experimental schemes with compressed tensors. [auto_round/export/formats.py:447-456]()|
| **gguf**         | Supports built-in GGUF specific block types Q4_K_M, Q2_K, Q4_0, etc. with double quantization where applicable. [auto_round/schemes.py:22-121]()         |

**Sources:** [auto_round/export/formats.py:259-269](), [auto_round/export/formats.py:699-703](), [auto_round/schemes.py:22-121]()


---

## Hardware and Backend Compatibility

Export format choice is closely tied to your deployment hardware and the inference backend ecosystem used for runtime execution. The `BackendRegistry` system associates export formats and quantization schemes to inference runtimes, optimized layers, and hardware accelerators [auto_round/inference/backend.py:30]().

### Natural Language to Code Entity Mapping: Backend Selection and Hardware

```mermaid
graph LR
    subgraph "Natural Language Space"
        DeviceReq["Target Hardware Device<br/>(CPU, CUDA, XPU, HPU, MPS)"]
        FormatChoice["Selected Export Format"]
    end

    subgraph "Code Entity Space: auto_round/inference"
        BackendInfo["BackendInfo Dataclass<br/>backend.py:47"]
        DynamicImport["dynamic_import_inference_linear()<br/>backend.py:1181"]
        ConvertModel["convert_hf_model()<br/>convert_model.py:236"]
    end

    subgraph "Hardware-Optimized Kernels"
        ARK["ARK (CPU, XPU, CUDA)"]
        Marlin["Marlin (CUDA)"]
        MLXQuant["MLX QuantLinear (Apple MPS)"]
        IPEX["IPEX (Intel CPU/XPU)"]
    end

    DeviceReq --> ConvertModel
    FormatChoice --> ConvertModel
    ConvertModel --> DynamicImport
    DynamicImport --> BackendInfo
    BackendInfo --> ARK
    BackendInfo --> Marlin
    BackendInfo --> MLXQuant
    BackendInfo --> IPEX
```

**Sources:** [auto_round/inference/backend.py:47-106](), [auto_round/inference/backend.py:1181-1224](), [auto_round/inference/convert_model.py:236-318]()


### Format and Hardware Recommendations

| Target Hardware  | Recommended Export Format | Key Backend / Kernel   | Notes                                                         |
|------------------|--------------------------|-----------------------|---------------------------------------------------------------|
| **Intel CPU**    | `auto_round`              | ARK (auto_round_extension) | Best 2/4-bit kernel performance on Intel x86 CPUs            |
| **Intel XPU**    | `auto_round`              | ARK / IPEX            | Native optimization for Intel Gaudi (HPU) and Pearl (XPU) cores |
| **Intel HPU**    | `auto_round`              | HPU Backend           | Optimized for Gaudi accelerators                              |
| **NVIDIA CUDA**  | `auto_gptq`               | GPTQ Marlin Kernel    | Highest speed for symmetric quantization                      |
| **NVIDIA CUDA**  | `auto_awq`                | WQLinear_GEMM         | Asymmetric 4-bit standard kernels                             |
| **Apple Silicon**| `mlx`                     | MLX QuantLinear       | Best performance with native M1/M2/M3 unified memory          |
| **CPU/Edge**    | `gguf`                     | llama.cpp             | Portable, single-file format suitable for CPU and embedded    |

**Sources:** [auto_round/inference/backend.py:537-561](), [auto_round/inference/backend.py:841-860](), [docs/step_by_step.md:141-156]()


---

## Practical Selection Examples

### Example 1: Apple Silicon High-Precision Mixed-Bit Export

For Apple Silicon Macs, the `mlx` format handles mixed-bit quantization natively and exploits the MPS backend for acceleration.

```python
# CLI: --format mlx
autoround.quantize_and_save(output_dir="./mlx_model", format="mlx")
```

**Sources:** [auto_round/export/formats.py:368-380](), [docs/step_by_step.md:151-155]()

---

### Example 2: CUDA-based Symmetric 4-bit Quantization for Maximum Speed

For NVIDIA GPUs targeting the fastest inference using the Marlin kernel, export using `auto_gptq` with symmetric quantization enforced.

```python
# CLI: --format auto_gptq
autoround.quantize_and_save(output_dir="./gptq_model", format="auto_gptq")
```

**Sources:** [auto_round/export/export_to_autogptq/export.py:188-200](), [auto_round/inference/backend.py:24]()

---

### Example 3: Intel Gaudi (HPU) Deployment

Leverage AutoRound’s native format optimized for Intel Gaudi accelerators by exporting in `auto_round` format.

```python
# CLI: --format auto_round
autoround.quantize_and_save(output_dir="./hpu_model", format="auto_round")
```

**Sources:** [auto_round/export/export_to_autoround/export.py:143-159](), [docs/step_by_step.md:145-146]()

---

### Example 4: Experimental FP8 / NVFP4 Research Format

For new and evolving quantization data types such as FP8, MXFP4, or NVFP4, export using the `llm_compressor` format which supports compressed tensors.

```python
# CLI: --format llm_compressor
autoround.quantize_and_save(output_dir="./fp8_model", format="llm_compressor")
```

**Sources:** [auto_round/export/export_to_llmcompressor/export.py:1-13](), [docs/step_by_step.md:149-150]()


---

## Format Parsing and Expansion Rules

The `resolve_formats` function supports advanced parsing of format strings provided by users at export time. Key features:

- **Comma-separated lists** produce multiple export formats in one operation, e.g. `format="auto_round,mlx"`.
- **GGUF presets** in the form `gguf:xxx` are mapped internally to known GGUF scheme blocks such as `q4_k_m` or `q2_k` according to bits and group size [auto_round/schemes.py:22-121]().
- **Wildcard expansions**, e.g., `gguf:q*_0`, resolve at runtime based on bitwidth.
- **Validation and Fallbacks**: If a requested format does not support the scheme due to hardware or kernel limitations (e.g. `auto_gptq` with 2-bit weights when kernels only support 3/4 bits), warnings are issued and alternative packing logic may be used [auto_round/export/export_to_autoround/export.py:56-71]().

This robust parsing mechanism ensures the user passes valid combinations and abstracts complexity behind simple CLI/API flags.

**Sources:** [auto_round/export/formats.py:131-138](), [auto_round/export/formats.py:870-890](), [auto_round/schemes.py:141-155]()


---

## Supplemental: Fake Format Overview (Debugging and Research)

The `fake` export format provides a “no-pack” backend that preserves the in-memory quantized model structure but defers actual packing or weight rewriting to load time via special backend logic [auto_round/export/formats/backends/fake.py:113-165](). This is mainly for experimentation and debugging.

- Saves weights without modification.
- Retains calibration scales in buffers (e.g., NVFP4 activation global scales).
- Layer replacement to quantized versions occurs during model loading, not saving.
- Compatible with research quantization schemes such as NVFP4 with static global scale [auto_round/experimental/qmodules/fake.py:25-89]().
- Useful to iterate rapidly on tuning algorithms without expensive packing/unpacking.

**Sources:** [auto_round/export/formats/backends/fake.py:113-165](), [auto_round/experimental/qmodules/fake.py:25-89](), [test/unit/test_cpu/export/test_fake_format.py:28-174]()


---

# Summary

| Aspect                    | Details                                                      |
|---------------------------|--------------------------------------------------------------|
| Export format core        | `OutputFormat` ABC and subclasses                             |
| Format selection function | `resolve_formats()` in `auto_round/export/formats.py`        |
| Formats covered           | `auto_round`, `mlx`, `auto_gptq`, `auto_awq`, `gguf`, `llm_compressor`, `fake` |
| Scheme compatibility      | Checked in `is_support_scheme()` method per format           |
| Hardware mapping          | BackendRegistry maps formats and quant schemes to inference backends |
| Recommended formats       | Intel CPU/XPU/HPU=auto_round; CUDA symmetric=auto_gptq; Apple MPS=mlx; Edge/CPU=gguf; Research=llm_compressor |
| Format parsing            | Supports comma-lists, GGUF presets, wildcards, validation, fallbacks |

This detailed guide enables the selection of the optimal export format for your target hardware and quantization scheme, maximizing inference performance and compatibility.

---

**Sources:**

- [auto_round/export/formats.py:214-331]()
- [auto_round/export/formats.py:368-440]()
- [auto_round/export/formats.py:442-692]()
- [auto_round/export/formats.py:694-842]()
- [auto_round/schemes.py:22-121]()
- [auto_round/inference/backend.py:47-106]()
- [auto_round/inference/backend.py:1181-1224]()
- [auto_round/inference/convert_model.py:236-318]()
- [auto_round/export/export_to_autoround/export.py:56-71]()
- [auto_round/export/export_to_autogptq/export.py:188-200]()
- [auto_round/export/export_to_llmcompressor/export.py:1-13]()
- [auto_round/export/formats/backends/fake.py:113-165]()
- [auto_round/experimental/qmodules/fake.py:25-89]()
- [test/unit/test_cpu/export/test_fake_format.py:28-174]()

---

# Page: AutoRound Format

# AutoRound Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/export/export_to_autogptq/export.py](auto_round/export/export_to_autogptq/export.py)
- [auto_round/export/export_to_autoround/export.py](auto_round/export/export_to_autoround/export.py)
- [auto_round/export/export_to_autoround/export_to_fp8.py](auto_round/export/export_to_autoround/export_to_fp8.py)
- [auto_round/export/export_to_autoround/export_to_nvfp_mx.py](auto_round/export/export_to_autoround/export_to_nvfp_mx.py)
- [auto_round/export/export_to_autoround/qlinear_fp.py](auto_round/export/export_to_autoround/qlinear_fp.py)
- [auto_round/export/export_to_autoround/qlinear_triton_act.py](auto_round/export/export_to_autoround/qlinear_triton_act.py)
- [auto_round/export/export_to_awq/export.py](auto_round/export/export_to_awq/export.py)
- [auto_round/export/export_to_llmcompressor/export.py](auto_round/export/export_to_llmcompressor/export.py)
- [auto_round/export/export_to_llmcompressor/export_to_fp.py](auto_round/export/export_to_llmcompressor/export_to_fp.py)
- [auto_round/export/export_to_llmcompressor/export_to_static_fp.py](auto_round/export/export_to_llmcompressor/export_to_static_fp.py)

</details>



The AutoRound Format is the native quantization format of the AutoRound library. It is designed to efficiently store and deploy quantized models suitable for diverse hardware platforms, ranging from CPUs to Intel GPUs (XPU), CUDA GPUs, and HPU systems. The format supports a broad spectrum of quantization schemes including traditional integer quantization, floating-point variants (including FP8), and mixed-precision configurations with flexible packing and backend integration.

---

## Format Overview

AutoRound's format revolves around replacing standard linear or convolution layers with packed quantized layers that internally maintain compressed weight tensors and corresponding scale information. The key features include:

- **Support for Integer Quantization:** Native support for 2-bit, 4-bit, and 8-bit quantization of weights, with optional activation quantization when activation bits are ≤ 8 [auto_round/export/export_to_autoround/qlinear_triton_act.py:54-55]().
- **Floating Point Quantization:** Specialized support for mixed-precision floating-point schemes such as MXFP4, MXFP8, NVFP4, allowing fine-grained weight compression [auto_round/export/export_to_llmcompressor/export_to_fp.py:137-156]().
- **FP8 Quantization:** Experimental FP8 support, including dynamically packed FP8 weights with separate input activation scaling [auto_round/export/export_to_autoround/export_to_fp8.py:48-105]().
- **Backend Flexibility:** The format adapts through dynamic dispatch to multiple backends including native AutoRound, AutoGPTQ, and AWQ backends, each with their own specialized packing kernels and layers [auto_round/export/export_to_autoround/export.py:56-95]().

### AutoRound Format Export Decision Flow

```mermaid
flowchart TD
    Start["save_quantized_as_autoround()"] --> CheckDataType{"Check data_type"}
    
    CheckDataType -->|"is_nv_fp() or is_mx_fp()"| NVMX["export_to_nvfp_mx.save_quantized_as_fp()"]
    CheckDataType -->|"backend == llm_compressor"| LLMComp["export_to_llmcompressor.save_quantized_as_static_fp()"]
    CheckDataType -->|"data_type==fp8"| FP8Export["export_to_fp8.save_quantized_as_autoround()"]
    CheckDataType -->|"Standard int quantization"| CheckSym{"Check sym flag"}
    
    CheckSym -->|"sym=True && !gptq/awq"| UseGPTQ["backend = auto_round:auto_gptq"]
    CheckSym -->|"Otherwise"| UseAutoRound["backend = auto_round"]
    
    UseGPTQ --> PackLayers["pack_layer() for each layer"]
    UseAutoRound --> PackLayers
    NVMX --> PackLayers
    LLMComp --> PackLayers
    FP8Export --> PackLayers
    
    PackLayers --> SaveConfig["Save quantization_config"]
    SaveConfig --> SaveModel["save_model() with safetensors"]
```

Sources: [auto_round/export/export_to_autoround/export.py:38-40](), [auto_round/export/export_to_autoround/export.py:282-303](), [auto_round/export/export_to_autoround/export.py:382-385](), [auto_round/export/export_to_llmcompressor/export_to_static_fp.py:162-171]()

---

## Format Specification

### Quantization Configuration

The quantization configuration is stored inside the model configuration under the key `quantization_config`. This dictionary contains information describing the quantization parameters and how the model layers are quantized:

| Field                | Description                                                |
|----------------------|------------------------------------------------------------|
| `quant_method`       | Always `"auto-round"` indicating the AutoRound method.    |
| `packing_format`     | Backend format, e.g. `"auto_round"`, `"auto_gptq"`, or `"llm_compressor"`. |
| `bits`               | Default bit width (e.g., 4) for weight quantization.       |
| `group_size`         | Group size used for quantization granularity.              |
| `sym`                | Flag for symmetric quantization (`True` or `False`).       |
| `data_type`          | Data type of quantization, e.g. `"int"`, `"mx_fp"`, `"nv_fp"`, or `"fp8"`. |
| `extra_config`       | Per-layer or regex-pattern based overrides for quantization settings (bits, group sizes, sym flags, activation bits, etc.). |

This configuration guides packing, unpacking, and inference for the quantized model.

---

### Packed Layer Representation

In AutoRound format, standard layers such as `nn.Linear`, `Conv2d`, or `transformers.pytorch_utils.Conv1D` are replaced with specialized packed quantized layers. These packed layers carry the compressed weight tensors and associated metadata such as scales, zero points, and activation scales.

Key packed layer implementations in the AutoRound format include:

| Representation                                     | Description                                                                                                  | Source and Notes                                    |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------ | -------------------------------------------------- |
| **Integer (Standard):**                           | Use `auto_round_extension.torch.qlinear_torch.QuantLinear` for regular 4/8-bit quantization.                  | [auto_round/export/export_to_autoround/export.py:77-79]() |
| **Integer + Activation Quantized:**               | Use `auto_round.export.export_to_autoround.qlinear_triton_act.QuantLinear` specialized for W4A8 and lower.     | Includes `act_scales` and `w_bf16_to_fp8_scale` buffers [auto_round/export/export_to_autoround/qlinear_triton_act.py:49-170]() |
| **Floating Point (MXFP/NVFP):**                   | Use `qlinear_fp.QuantLinear` which manages packed weights (`weight_packed`) and scale buffers as FP16/FP32 exponents. | [auto_round/export/export_to_autoround/export_to_nvfp_mx.py:102-123]() |
| **FP8 Quantization:**                              | Use `FP8QLinear` or `FP8BlockQLinear`, which keep weights in native FP8 torch float8 types, with `weight_scale` and `input_scale`. | [auto_round/export/export_to_autoround/export_to_fp8.py:48-105]() |
| **MoE MXFP4 Implementation:**                      | The `AutoRoundMoEMethodMXFp4Impl` packs expert weights (`w13_weight_packed`, `w2_weight_packed`) and scales in a compact form. | [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:85-139]() |

---

### Entity Mapping: Format to Code Space

```mermaid
classDiagram
    class QuantizationConfig {
        +str quant_method
        +str packing_format
        +int bits
        +int group_size
        +dict extra_config
    }
    
    class QuantLinear_Triton_Act {
        +Tensor qweight
        +Tensor qzeros
        +Tensor scales
        +Tensor act_scales
        +Tensor w_bf16_to_fp8_scale
        +pack(linear, scales, zeros, act_scales, w_bf16_to_fp8_scale)
    }
    
    class FP8QLinear {
        +Parameter weight
        +Parameter bias
        +Buffer weight_scale
        +Buffer input_scale
        +pack(...)
    }

    class AutoRoundMoEMethodMXFp4Impl {
        +Tensor w13_weight_packed
        +Tensor w2_weight_packed
        +Tensor w13_weight_scale
        +Tensor w2_weight_scale
        +create_weights(layer, num_experts, ...)
    }
    
    QuantizationConfig --> QuantLinear_Triton_Act : "configures"
    QuantizationConfig --> FP8QLinear : "configures"
    QuantizationConfig --> AutoRoundMoEMethodMXFp4Impl : "configures"
```

Sources: [auto_round/export/export_to_autoround/export.py:310-348](), [auto_round/export/export_to_autoround/qlinear_triton_act.py:49-153](), [auto_round/export/export_to_autoround/export_to_fp8.py:48-105](), [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:85-139]()

---

## Packing Logic

Packing is the process of transforming standard high-precision weights (usually BF16 or FP16) into their compressed quantized representations using the appropriate packed QuantLinear classes.

### Integer Quantization with Activation (W4A8 etc.)

If the activation bits are ≤ 8, the `pack_qact_layer` function is used. It extracts:

- Weight tensor
- Scale (`scale` buffer)
- Zero points (`zp`)
- Activation scales (`act_scale`)
- Weight BF16-to-FP8 scale (`w_bf16_to_fp8_scale`),

and calls the `qlayer.pack()` method to compress and store the weights and quantization parameters.

This packing mechanism is specialized in the `qlinear_triton_act.QuantLinear` module that supports triton-based kernels optimized for activation quantization [auto_round/export/export_to_autoround/export.py:98-140]() and [auto_round/export/export_to_autoround/qlinear_triton_act.py:121-153]().

### FP8 Packing

FP8 quantization uses custom packed layer classes: `FP8QLinear` and `FP8BlockQLinear`. The process includes:

- Scaling the weights by the inverse of the scale tensor and applying zero-point corrections.
- Padding tensors to match group sizes.
- Clamping values into the target FP8 floating-point range (`float8_e4m3fn` or `float8_e5m2`).
- Storing weights as native torch FP8 parameters with appropriate scaling buffers.

Packing is handled in `export_to_fp8.py` which contains `pack_layer()` and related helper classes [auto_round/export/export_to_autoround/export_to_fp8.py:106-190]().

### MoE Experts Packing (MXFP4)

For Mixture of Experts (MoE) MXFP4 quantization, expert weights (`w13` and `w2`) are packed into `uint8` tensors. Two FP4 values (4 bits each) are packed into one byte across input channels. The method is implemented in `AutoRoundMoEMethodMXFp4Impl`, providing efficient per-expert compression with tightly packed scales [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:85-110]().

---

### pack_layer Function Flow

```mermaid
flowchart TD
    Start["pack_layer(layer_name, model, backend)"] --> GetLayer["get_module(model, layer_name)"]
    GetLayer --> CheckAct{"act_bits <= 8?"}
    
    CheckAct -->|"Yes"| PackQAct["pack_qact_layer()"]
    CheckAct -->|"No"| CheckQuant{"check_to_quantized(layer)?"}
    
    PackQAct --> End["Done"]
    
    CheckQuant -->|"No"| End
    CheckQuant -->|"Yes"| ImportQL["dynamic_import_quant_linear_for_packing()"]
    
    ImportQL --> CreateNewLayer["Instantiate QuantLinear (backend-specific)"]
    CreateNewLayer --> SetModule["set_module(model, layer_name, new_layer)"]
    SetModule --> PackWeights["qlayer.pack(weights, scales, zeros, ...)"]
    PackWeights --> MoveToDev["qlayer.to(orig_device)"]
    MoveToDev --> End
```

Sources: [auto_round/export/export_to_autoround/export.py:143-181](), [auto_round/export/export_to_autoround/export_to_fp8.py:106-190]()

---

## Backend Compatibility

The AutoRound format is compatible with multiple backends and adapts dynamically based on the selected backend and quantization parameters.

### Backend Dynamic Import Resolution

The function `dynamic_import_quant_linear_for_packing` selects and returns the proper `QuantLinear` class based on backend and quantization parameters:

| Backend Indicator         | QuantLinear Class Imported                                                      | Source Range               |
|--------------------------|--------------------------------------------------------------------------------|----------------------------|
| `"auto_round"` + `act_bits <= 8`  | `auto_round.export.export_to_autoround.qlinear_triton_act.QuantLinear`         | [auto_round/export/export_to_autoround/export.py:73-76]()  |
| `"auto_round"` standard           | `auto_round_extension.torch.qlinear_torch.QuantLinear`                       | [auto_round/export/export_to_autoround/export.py:77-79]()  |
| `"auto_round:auto_gptq"`          | `auto_round_extension.torch.qlinear_torch_zp.QuantLinear` with `g_idx=True`   | [auto_round/export/export_to_autoround/export.py:84-87]()  |
| `"awq"`                         | `WQLinear_GEMM` from AWQ export utils                                   | [auto_round/export/export_to_autoround/export.py:88-91]()  |
| `"gptq"`                        | AutoGPTQ packing QuantLinear via `get_autogptq_packing_qlinear()`          | [auto_round/export/export_to_autoround/export.py:92-93]()  |

If an unsupported backend string is provided, a `ValueError` is raised.

### Symmetric vs. Asymmetric Quantization

When symmetric quantization (`sym=True`) is detected, and the backend is unspecified or defaults to AutoRound, the system switches to `"auto_round:auto_gptq"` backend to leverage more optimized packing and inference kernels with symmetry support [auto_round/export/export_to_autoround/export.py:290-303]().

---

## LLM-Compressor Format Integration

Alongside the native AutoRound format, the project supports exporting to the `llm-compressor` format for compressed-tensors integration, especially for experimental floating-point quantization (FP8_STATIC) and certain mixed-precision schemes.

- **Config Groups:** Layers are grouped by their quantization signature (bit-width, data type, symmetry) to correctly map layers in inference engines like vLLM where simple `["Linear"]` targets would be ambiguous [auto_round/export/export_to_llmcompressor/export.py:140-181]().

- **Static FP8 Export:** Uses `QuantizationArgs` with fixed 8-bit floating-point quantization configured as dynamic=False for stable FP8 static quantization [auto_round/export/export_to_llmcompressor/export_to_static_fp.py:60-110](). This includes mechanisms to construct attention quantization configurations and support FP8 KV cache schemes.

- **Packing Support:** Uses the `FP8QLinear` classes and related utilities to convert standard torch layers to their compressed-tensors compatible packed equivalents [auto_round/export/export_to_llmcompressor/export_to_fp.py:70-138]().

Sources: [auto_round/export/export_to_llmcompressor/export.py:135-181](), [auto_round/export/export_to_llmcompressor/export_to_static_fp.py:44-108](), [auto_round/export/export_to_llmcompressor/export_to_fp.py:70-138]()

---

# Summary

The AutoRound Format is a comprehensive and flexible quantization format native to the AutoRound system. It encapsulates advanced packing logic for integer and floating-point quantization schemes, including activation-aware variants and experimental FP8 support. Through a dynamic backend interface, it accommodates multiple hardware and software inference engines for wide compatibility.

Its design balances efficient storage, runtime speed, and precision by maintaining detailed quantization configurations and layer-wise packing strategies. The format's tight integration with `llm-compressor` further extends its use in compressed-tensors frameworks supporting emerging quantization techniques.

---

# References

- `auto_round/export/export_to_autoround/export.py` [lines: 56-182]()
- `auto_round/export/export_to_autoround/qlinear_triton_act.py` [lines: 49-153]()
- `auto_round/export/export_to_autoround/export_to_fp8.py` [lines: 48-190]()
- `auto_round/export/export_to_autoround/export_to_nvfp_mx.py` [lines: 60-135]()
- `auto_round_extension/vllm_ext/moe_impl_mxfp4.py` [lines: 85-139]()
- `auto_round/export/export_to_llmcompressor/export.py` [lines: 140-181]()
- `auto_round/export/export_to_llmcompressor/export_to_static_fp.py` [lines: 44-108]()
- `auto_round/export/export_to_llmcompressor/export_to_fp.py` [lines: 70-138]()

---

# Page: GPTQ Format

# GPTQ Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/export/export_to_autogptq/export.py](auto_round/export/export_to_autogptq/export.py)
- [auto_round/export/export_to_autoround/export.py](auto_round/export/export_to_autoround/export.py)
- [auto_round/export/export_to_autoround/export_to_fp8.py](auto_round/export/export_to_autoround/export_to_fp8.py)
- [auto_round/export/export_to_autoround/export_to_nvfp_mx.py](auto_round/export/export_to_autoround/export_to_nvfp_mx.py)
- [auto_round/export/export_to_awq/export.py](auto_round/export/export_to_awq/export.py)
- [auto_round/export/export_to_llmcompressor/export.py](auto_round/export/export_to_llmcompressor/export.py)
- [auto_round/export/export_to_llmcompressor/export_to_fp.py](auto_round/export/export_to_llmcompressor/export_to_fp.py)
- [auto_round/export/export_to_llmcompressor/export_to_static_fp.py](auto_round/export/export_to_llmcompressor/export_to_static_fp.py)
- [auto_round_extension/cuda/gptqmodel_marlin.py](auto_round_extension/cuda/gptqmodel_marlin.py)

</details>



This document describes the AutoGPTQ export format, which enables saving AutoRound-quantized models in a format compatible with the AutoGPTQ library and Hugging Face Optimum. This format facilitates inference with high-performance GPTQ CUDA kernels.

For reference to the native AutoRound export format, see [9.2 AutoRound Format](9.2). This page focuses on the GPTQ format, including dynamic configuration, backend support, and CUDA kernel integration.

---

## Overview

The GPTQ export format supports converting AutoRound-quantized models into the AutoGPTQ-compatible structure. This enables:

- **CUDA Kernel Compatibility:** Supports high-performance GPTQ CUDA kernels such as ExLLaMAv2, Triton, CUDA basic, and Marlin for inference acceleration.
- **Optimum Integration:** Direct use with Hugging Face Optimum toolkit.
- **Flexible Mixed Precision:** Per-layer regex-based configuration for diverse bit-width and group size assignments.
- **Wide Framework Support:** Compatible with Transformers, vLLM, and other inference frameworks that utilize GPTQ.

During export, quantized weights are packed in a GPTQ-preferred layout, and an accompanying `quantize_config.json` is generated to describe the quantization parameters, including bits, group size, symmetry, and dynamic per-layer overrides.

**Sources:** [auto_round/export/export_to_autogptq/export.py:1-318]()

---

## Export Function

### save_quantized_as_autogptq

The main entry point for exporting to the GPTQ format is the function `save_quantized_as_autogptq()`. It manages the full export pipeline including preparing configurations, packing layers, and saving all relevant data and metadata.

```mermaid
graph TB
    Input["save_quantized_as_autogptq()"]
    Extract["Extract model, tokenizer,<br/>layer_config, etc."]
    PrepareConfig["Prepare quantization_config dict"]
    ConvertDynamic["Convert regex_config → GPTQ dynamic config"]
    PackLayers["Pack quantized layers using pack_layer()"]
    SaveArtifacts["Save model weights and quantize_config.json"]

    Input --> Extract
    Extract --> PrepareConfig
    PrepareConfig --> ConvertDynamic
    ConvertDynamic --> PackLayers
    PackLayers --> SaveArtifacts
```

- Inputs include a PyTorch model, tokenizer, layer configuration, and export options.
- Converts AutoRound's per-layer regex config into GPTQ's dynamic regex config format.
- Packs each quantized layer with `pack_layer()` to replace original layers with GPTQ-compatible packed layers.
- Saves both weight files (`model.safetensors`) and the JSON configuration file describing the quantization settings.

**Sources:** [auto_round/export/export_to_autogptq/export.py:190-318]()

---

## Configuration Structure

### GPTQ Configuration Format

The GPTQ format's metadata is stored in `quantize_config.json`. The format includes the following core fields:

```mermaid
graph LR
    QC["quantize_config.json"]
    Method["quant_method: 'gptq'"]
    Provider["provider: 'auto-round'"]
    Bits["bits (int): default bit width"]
    Group["group_size (int)"]
    Sym["sym (bool)"]
    Dynamic["dynamic (dict): regex-based overrides"]
    LMHead["lm_head (bool): LM head quantized"]
    DescAct["desc_act (bool): always false"]
    TrueSeq["true_sequential (bool): always false"]
    Damp["damp_percent (float): always 0.01"]
    Modules["modules_in_block_to_quantize (list)"]

    QC --> Method
    QC --> Provider
    QC --> Bits
    QC --> Group
    QC --> Sym
    QC --> Dynamic
    QC --> LMHead
    QC --> DescAct
    QC --> TrueSeq
    QC --> Damp
    QC --> Modules
```

| Field                       | Type   | Description                                                           |
|-----------------------------|--------|-----------------------------------------------------------------------|
| `quant_method`              | string | Fixed string "gptq" to identify the export format                    |
| `provider`                 | string | Identifier `"auto-round"` marking AutoRound as the exporter          |
| `bits`                     | int    | Default quantization bits per weight (e.g., 4, 8)                    |
| `group_size`               | int    | Group size applied during quantization                               |
| `sym`                      | bool   | Whether symmetric quantization is enabled                            |
| `dynamic`                  | dict   | Dynamic per-regex-layer overrides for bits, group size, symmetry    |
| `lm_head`                  | bool   | Indicates if the language model head (lm_head) was quantized        |
| `desc_act`                 | bool   | Always set `false` for compatibility                                 |
| `true_sequential`          | bool   | Always set `false` for compatibility                                 |
| `damp_percent`             | float  | Always set `0.01` for compatibility                                  |
| `modules_in_block_to_quantize` | list | Specific modules to quantize inside blocks                           |

**Sources:** [auto_round/export/export_to_autogptq/export.py:59-63](), [auto_round/export/export_to_autogptq/export.py:300-310]()

---

## Dynamic Configuration System

### Regex-Based Per-Layer Configuration

AutoRound supports flexible per-layer configuration via regex patterns with quantization parameters. The GPTQ format uses a `dynamic` dictionary with regex keys prefixed by `+:` or `-:` to control whether each layer is quantized or skipped.

```mermaid
graph TB
    AR["AutoRound regex_config<br>{'model.layers.*': {bits: 4}}"]
    Convert["convert_to_autogptq_dynamic()"]
    GPTQ["GPTQ dynamic config<br>{'+:model.layers.*': {bits: 4}}"]

    AR --> Convert --> GPTQ

    subgraph "Conversion Rules"
        B1["if bits < 16 → prefix key with '+:' (quantize)"]
        B2["if bits == 16 → prefix key with '-:' (skip)"]
    end
    Convert --> B1
    Convert --> B2
```

- Layers with `bits` less than 16 are explicitly marked for quantization by prefix `+:`.
- Layers with `bits` set to 16 are skipped by prefix `-:`, indicating no quantization (FP16 passthrough).
  
This conversion enables GPTQ's dynamic configuration system to select mixed precision on a fine granularity.

#### `convert_to_autogptq_dynamic(regex_config: dict) -> dict`

- Converts AutoRound regex config to GPTQ's dynamic config format.
- Keys are prefixed with `+:` or `-:` depending on quantization bits.  
- Copies only GPTQ-required keys: `bits`, `group_size`, `sym`.

#### `convert_from_autogptq_dynamic(dynamic_config: dict) -> dict`

- Reverses the above conversion to load GPTQ dynamic config back into AutoRound-style regex config.
- For quantized layers (`+:`) retains bits and other keys.
- For skipped layers (`-:`) sets `bits=16` and `act_bits=16`.

**Sources:** [auto_round/export/export_to_autogptq/export.py:86-110](), [auto_round/export/export_to_autogptq/export.py:111-131]()

---

## Layer Packing Process

### pack_layer Function

`pack_layer(name, model, backend, device=None)` converts individual layers from AutoRound format to GPTQ compatible layers for CUDA kernel acceleration.

```mermaid
graph TB
    Start["pack_layer(name, model, backend)"]
    CheckType{"Is layer type in SUPPORTED_LAYER_TYPES?"}
    CheckBits{"bits > 8?"}
    GetQL["Call get_autogptq_packing_qlinear(backend, bits, group_size, sym)"]
    ExtractShape["Extract shape info:<br/>in_features, out_features, bias"]
    CreateQL["Create new QuantLinear instance"]
    MoveCPU["Move layer to CPU for packing"]
    PackWeights["Call qlayer.pack(layer, scale, zero, ...)"]
    MoveBack["Move qlayer back to original device"]
    Replace["Replace layer in model with qlayer"]

    Start --> CheckType
    CheckType -- No --> End["Return (already packed)"]
    CheckType -- Yes --> CheckBits
    CheckBits -- Yes --> End
    CheckBits -- No --> GetQL
    GetQL --> ExtractShape
    ExtractShape --> CreateQL
    CreateQL --> MoveCPU
    MoveCPU --> PackWeights
    PackWeights --> MoveBack
    MoveBack --> Replace
```

Key steps:

- Verify the layer is a supported type (`nn.Linear`, `nn.Conv2d`, or `transformers.pytorch_utils.Conv1D`) [auto_round/export/export_to_autogptq/export.py:67-68, 136-141]().
- Skip layers with bits > 8 (higher bits not packed via GPTQ).
- Use `get_autogptq_packing_qlinear()` to dynamically fetch the relevant QuantLinear class implementation depending on backend and quantization parameters [auto_round/export/utils.py:33-50]() (also referenced in GPTQ export).
- Extract input/output features and bias presence.
- Instantiate a QuantLinear wrapper and call its `.pack()` method with quantized weights, scales, and zero-points on CPU.
- Replace the original layer in the model by `set_module()` with the packed `qlayer`.
- Explicitly release the original layer's parameters to free memory.

**Sources:** [auto_round/export/export_to_autogptq/export.py:133-186](), [auto_round/export/utils.py:33-50]()

---

## Backend Selection

The `backend` parameter directs which GPTQ kernel backend will be used. Supported backends include:

| Backend String                | Description                          | Hardware       | Bit Support            |
|------------------------------|------------------------------------|----------------|-----------------------|
| `auto_gptq:exllamav2`         | ExLLaMAv2 kernel (default)          | CUDA GPU       | 4-bit                 |
| `auto_gptq:triton`            | Triton kernel                      | CUDA GPU       | 2-bit, 4-bit, 8-bit   |
| `auto_gptq:cuda`              | Basic CUDA kernel                  | CUDA GPU       | 2-bit, 4-bit, 8-bit   |
| `auto_gptq:marlin`            | Marlin kernel (vLLM derived)        | CUDA GPU       | 4-bit, 8-bit           |

`get_autogptq_packing_qlinear()` dynamically returns the corresponding QuantLinear class constructor for the specified backend, bit-width, group size, and symmetry.

```mermaid
graph TD
    Backend["backend str"]
    GetQL["get_autogptq_packing_qlinear(backend, bits, group_size, sym)"]
    ExLLaMAv2["ExLLaMAv2 QuantLinear"]
    Triton["Triton QuantLinear"]
    CUDA["CUDA QuantLinear"]
    Marlin["Marlin QuantLinear"]

    Backend --> GetQL
    GetQL --> ExLLaMAv2
    GetQL --> Triton
    GetQL --> CUDA
    GetQL --> Marlin
```

This flexibility enables deploying on different CUDA kernel implementations optimized for various GPU architectures and quantization granularities.

**Sources:** [auto_round/export/export_to_autogptq/export.py:147-187](), [auto_round/export/export_to_autoround/export.py:56-95](), [auto_round/export/utils.py:33-50]()

---

## Special Handling

### LM Head Quantization Tracking

During export, layers that fall outside the standard quantized blocks but have low bit-width (`<= 8`) are scanned. If any such layers correspond to the language model head (`lm_head`), it sets a flag.

This flag (`lm_head: bool`) is saved in the `quantize_config.json` to assist inference frameworks in handling the masked LM head correctly.

**Sources:** [auto_round/export/export_to_autogptq/export.py:229-238](), [auto_round/export/export_to_autogptq/export.py:301-310]()

---

## CUDA Kernel Support: Marlin Integration

AutoRound integrates the Marlin GPTQ CUDA kernel via the `auto_round_extension` package. The `gptqmodel_marlin.py` file wraps and configures the Marlin kernel for inference.

Features:

- Version checks and conditional imports to accommodate different `gptqmodel` versions.
- Setting tensor attributes and preparing GPU workspaces.
- Permuting scales and sorting quantization group indices for efficient CUDA kernel launches.
- Wrapping backend-specific linear layer implementations with autograd compatibility.

This integration enables accelerated GPTQ inference leveraging the Marlin kernel with AutoRound-quantized models.

**Sources:** [auto_round_extension/cuda/gptqmodel_marlin.py:1-168]()

---

# Summary Mermaid Diagrams

### Mapping Natural Language Concepts to Code Entities (Export Pipeline)

```mermaid
graph LR
    NL_SaveFunction["Natural Language: Export Quantized Model"]
    Code_SaveFunc["Code: save_quantized_as_autogptq()"]
    Code_PackFunc["Code: pack_layer()"]
    Config_Dynamic["Config: convert_to_autogptq_dynamic()"]
    Backend_QL["Backend: get_autogptq_packing_qlinear()"]
    Saved_Files["Output: model.safetensors + quantize_config.json"]

    NL_SaveFunction --> Code_SaveFunc
    Code_SaveFunc --> Config_Dynamic
    Code_SaveFunc --> Code_PackFunc
    Code_PackFunc --> Backend_QL
    Code_SaveFunc --> Saved_Files
```

### Regex Configuration Conversion from AutoRound to GPTQ

```mermaid
graph TD
    AutoRoundRegex["AutoRound regex_config<br/>{'regex': {'bits': 4, ...}}"]
    FuncConvert["Function: convert_to_autogptq_dynamic()"]
    GPTQRegex["GPTQ dynamic config<br/>{'+:regex': {'bits': 4, ...}}"]
    Rule_Quantize["Rule: bits < 16 → quantize with '+:' prefix"]
    Rule_Skip["Rule: bits == 16 → skip with '-:' prefix"]

    AutoRoundRegex --> FuncConvert
    FuncConvert --> GPTQRegex
    FuncConvert --> Rule_Quantize
    FuncConvert --> Rule_Skip
```

---

This page documents the detailed mechanics of the GPTQ export format in AutoRound, elucidating how quantized models transition to a structure compatible with GPTQ CUDA kernels and the Hugging Face Optimum ecosystem.

**Sources:**  
- [auto_round/export/export_to_autogptq/export.py:1-318]()  
- [auto_round/export/export_to_autoround/export.py:56-182]()  
- [auto_round_extension/cuda/gptqmodel_marlin.py:1-168]()

---

# Page: AWQ Format

# AWQ Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/export/export_to_autogptq/export.py](auto_round/export/export_to_autogptq/export.py)
- [auto_round/export/export_to_autoround/export.py](auto_round/export/export_to_autoround/export.py)
- [auto_round/export/export_to_autoround/export_to_fp8.py](auto_round/export/export_to_autoround/export_to_fp8.py)
- [auto_round/export/export_to_autoround/export_to_nvfp_mx.py](auto_round/export/export_to_autoround/export_to_nvfp_mx.py)
- [auto_round/export/export_to_awq/export.py](auto_round/export/export_to_awq/export.py)
- [auto_round/export/export_to_awq/utils.py](auto_round/export/export_to_awq/utils.py)
- [auto_round/export/export_to_llmcompressor/export.py](auto_round/export/export_to_llmcompressor/export.py)
- [auto_round/export/export_to_llmcompressor/export_to_fp.py](auto_round/export/export_to_llmcompressor/export_to_fp.py)
- [auto_round/export/export_to_llmcompressor/export_to_static_fp.py](auto_round/export/export_to_llmcompressor/export_to_static_fp.py)
- [auto_round/export/formats/backends/auto_awq.py](auto_round/export/formats/backends/auto_awq.py)
- [auto_round/export/formats/backends/auto_gptq.py](auto_round/export/formats/backends/auto_gptq.py)
- [auto_round/export/formats/backends/autoround.py](auto_round/export/formats/backends/autoround.py)
- [auto_round/utils/bit_packing.py](auto_round/utils/bit_packing.py)
- [auto_round_extension/humming/__init__.py](auto_round_extension/humming/__init__.py)
- [auto_round_extension/humming/qlinear_humming.py](auto_round_extension/humming/qlinear_humming.py)
- [test/unit/test_cpu/export/test_export.py](test/unit/test_cpu/export/test_export.py)

</details>



This page documents the AutoAWQ format export implemented in AutoRound, enabling quantized models to be saved in a format compatible with the AutoAWQ inference runtime. The format uses AWQ’s GEMM-based quantized linear layers for efficient GPU inference. This page provides a detailed technical walkthrough of the implementation, data flow, key functions, and integration with the `WQLinear_GEMM` class.

---

## Purpose and Scope

The AutoAWQ format export is designed to convert AutoRound-quantized models into the AutoAWQ format for efficient inference on CUDA GPUs. It specifically supports 4-bit weight quantization with configurable group sizes, packing layers into `WQLinear_GEMM` modules which are optimized for the AutoAWQ CUDA kernels.

This page covers:

- The AWQ format characteristics and constraints
- The export function `save_quantized_as_autoawq`
- Layer packing with `pack_layer`
- Integration and usage of `WQLinear_GEMM` for packing
- Management of unquantized or incompatible layers
- The structure of the quantization configuration file used in AWQ export

---

## AWQ Format Overview

The AutoAWQ format export targets the AutoAWQ runtime and its optimized low-bit GEMM kernel. Its key specifications are:

| Characteristic         | Details                                 |
|-----------------------|-----------------------------------------|
| Supported Bits        | Primarily 4-bit (official support). Extended bits 5,6,7 are recognized but require special handling. |
| Weight Packing        | Via `WQLinear_GEMM` layers               |
| Kernel Backend        | GEMM kernel optimized for weight packing layout |
| Quantization Type     | Supports asymmetric (zero-point) quantization |
| Config Filename       | `quantization_config.json`               |
| Target Hardware       | NVIDIA CUDA GPUs                         |
| Weight Tensor Dtype   | FP16 (enforced during saving)            |
| Group Size            | Configurable with kernel constraints enforced     |

AWQ format uses the `WQLinear_GEMM` class to pack weight tensors appropriately and generate the necessary scale and zero-point parameters, transposing scales and zero-points as required for the kernel.

**Sources:** [auto_round/export/export_to_awq/export.py:113-140](), [auto_round/export/export_to_awq/utils.py:54-74]().

---

## Export Architecture and Data Flow

The main export function `save_quantized_as_autoawq` orchestrates the saving process. It:

1. Copies or modifies the input model (depending on `inplace`).
2. Iterates over layers specified in the layer config, packing quantized layers.
3. Collects layers to exclude from quantization due to AWQ kernel incompatibilities or user configuration.
4. Constructs the `quantization_config.json` to describe the quantization parameters.
5. Saves the model weights, configuration, and metadata.

### Diagram: AWQ Export Data Flow

```mermaid
graph TB
    subgraph Input
        QM["Quantized Model (AutoRound)"]
        LC["layer_config (per-layer)"]
        SD["serialization_dict (global config)"]
    end
    
    subgraph Export_Process
        SAVE["save_quantized_as_autoawq()"]
        VALIDATE["Validate Bits and Settings"]
    end
    
    subgraph Layer_Packing
        ITER["Iterate layer_config"]
        PACK["pack_layer(name, model)"]
        COLLECT["_collect_modules_to_not_convert()"]
    end
    
    subgraph Packing_Details
        EXTRACT["Extract scales & zero-points"]
        TRANSPOSE["Transpose scales & zero-points"]
        WQLINEAR["WQLinear_GEMM.from_linear()"]
        REPLACE["Replace module with packed layer"]
    end
    
    subgraph Output
        MODEL["Saved Packed Model"]
        QCONFIG["quantization_config.json"]
        WEIGHTS["model.safetensors (FP16)"]
        TOKENIZER["Tokenizer Files (if any)"]
    end
    
    QM --> SAVE
    LC --> SAVE
    SD --> SAVE
    
    SAVE --> VALIDATE
    VALIDATE --> ITER
    
    ITER --> PACK
    ITER --> COLLECT
    
    PACK --> EXTRACT
    EXTRACT --> TRANSPOSE
    TRANSPOSE --> WQLINEAR
    WQLINEAR --> REPLACE
    
    REPLACE --> MODEL
    COLLECT --> QCONFIG
    MODEL --> WEIGHTS
    SAVE --> TOKENIZER
    QCONFIG --> WEIGHTS
```

**Sources:** [auto_round/export/export_to_awq/export.py:148-205]()

---

## Export Function: `save_quantized_as_autoawq`

This function is the primary entry point to export a quantized model to the AutoAWQ format.

### Signature

```python
def save_quantized_as_autoawq(
    output_dir: str,
    model: torch.nn.Module = None,
    tokenizer: Callable | None = None,
    layer_config: dict | None = None,
    inplace: bool = True,
    device: str | torch.device = "cpu",
    serialization_dict: dict | None = None,
    **kwargs,
) -> torch.nn.Module:
```

### Key Parameters

| Parameter          | Description                                                |
|--------------------|------------------------------------------------------------|
| `output_dir`       | Output directory where the quantized model will be saved  |
| `model`            | The AutoRound-quantized model to export                    |
| `tokenizer`        | Optional tokenizer or processor saved alongside            |
| `layer_config`     | Per-layer quantization settings                            |
| `inplace`          | If False, works on a deep copy of the model, else in-place |
| `device`           | Device to perform packing operations (usually CPU)         |
| `serialization_dict` | Contains global quantization parameters from context    |

### Process Steps

- Copies or modifies the model as per `inplace`
- Saves tokenizer or processor artifacts if provided
- Iterates over each layer in the quantization configuration calling `pack_layer` to convert linear layers into AWQ packed layers
- Collects all layers that should not be converted (unquantized, fallback, high precision)
- Builds the quantization config dictionary including global quantization params and `modules_to_not_convert`
- Filters and saves `quantization_config.json`
- Saves the packed model weights in FP16 format for compatibility with AWQ CUDA kernels

**Sources:** [auto_round/export/export_to_awq/export.py:148-205]()

---

## Layer Packing: `pack_layer`

The `pack_layer` function replaces a standard quantized linear layer with an AWQ packed layer `WQLinear_GEMM`.

### How It Works

- Checks the layer type, skipping if already packed or unsupported
- Validates bits, skipping layers with bits > 8
- Checks if the layer's shape is compatible with the AWQ GEMM kernel constraints (e.g., `in_features` and `out_features` divisible by group size, `out_features` divisible by 64)
- Extracts quantization metadata such as `scale`, `zero_point`, group size, bits, and symmetric flags
- Transposes scale and zero-point tensors
- Calls `WQLinear_GEMM.from_linear` to create a packed quantized layer replacing the original layer in the model
- Releases the original layer's weights to free memory

### Code Flow Diagram: `pack_layer`

```mermaid
graph TB
    A["get_module(model, name) -> layer"]
    B["Check if layer type supported and not packed"]
    C["Check bits <= 8"]
    D["Check shape compatibility with AWQ kernel"]
    E["Extract: bits, group_size, sym, scale, zero_point"]
    F["Transpose scale: scale = scale.t().contiguous()"]
    G["Transpose zero_point if tensor, convert symmetric zp to int"]
    H["Create WQLinear_GEMM from_linear(...)"]
    I["Replace module: set_module(model, name, q_linear)"]
    J["release_layer_safely(layer)"]
    K["Return (skip layer)"]

    A --> B
    B -->|Not supported| K
    B -->|Supported| C
    C -->|bits > 8| K
    C -->|bits ≤ 8| D
    D -->|Not compatible| K
    D -->|Compatible| E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

### Kernel Shape Compatibility

A function `awq_gemm_kernel_supported` (from `auto_round/export/export_to_awq/utils.py`) verifies if the layer's input/output features and group size meet the GEMM kernel's divisibility requirements. If not compatible and the user hasn't forced quantization, the layer remains unquantized.

---

## `WQLinear_GEMM`: Core Packed Layer

`WQLinear_GEMM` is the quantized linear layer class central to the AWQ format.

- Implements weight packing as bit-packed tensors compatible with the AWQ kernel
- Uses transposed scales and zero points for efficient GEMM-based inference
- Supports asymmetric zero-points (non-symmetric quantization)
- Provides `from_linear` class method to create an AWQ packed layer from a regular linear layer, scales, and zero points

### Packing Details

The packing process encodes low-bit weights into int32 words with an AWQ-specific bit interleaving layout. For example, in 4-bit mode, 8 weights fit per 32-bit integer, and bits ordering uses a fixed permutation (`AWQ_REVERSE_ORDER`) to optimize the GEMM kernel's memory access pattern.

Additional helpers unpack weights and zero-points when loading (see `unpack_awq` and `reverse_awq_order` functions).

**Sources:** [auto_round/export/export_to_awq/export.py:128-146](), [auto_round/export/export_to_awq/utils.py:109-147]()

---

## Quantization Configuration File

When exporting in AWQ format, a JSON config file `quantization_config.json` is saved which describes the quantization parameters for the model. It includes:

- `"provider"`: set to `"auto-round"` to indicate source
- `"quant_method"`: set to `"awq"` to denote AutoAWQ quantization scheme
- `"bits"`: number of bits for weights (usually 4)
- `"group_size"`: group size used in weight quantization
- `"zero_point"`: boolean, true if asymmetric quantization is used (i.e., `sym==False`)
- `"version"`: string, usually `"gemm"` signifying GEMM kernel backend
- `"modules_to_not_convert"`: list of layer names excluded from quantization (e.g., unservable layers)

This file is essential for downstream inference stacks to correctly handle quantized and full-precision layers.

**Sources:** [auto_round/export/export_to_awq/export.py:193-201]()

---

## Handling Modules Not Converted (Unquantized Layers)

AutoAWQ format export collects a list of layers that were not quantized or whose shapes are incompatible with the AEW GEMM kernel into `modules_to_not_convert`.

### Criteria for Not Converting

- Blocks excluded from quantization via `to_quant_block_names` or MLLM exclude sets
- Layers explicitly marked with `bits=16` or disabled quantization in `layer_config`
- Standalone layers (supported types) outside recognized blocks and not marked in config
- Layers matching regex patterns with bits > 8 to avoid partial quantization
- Layers failing GEMM kernel shape constraints (if not forced)

This list informs the inference runtime which layers to treat as full precision, ensuring robust and correct inference.

---

## Limitations and Caveats

- Current official AWQ kernel and export supports 4-bit weights robustly. Bits 5/6/7 are acknowledged but rely on generic bit stream packing not supported upstream by the kernel.
- AWQ export forces saving weights and scales in FP16 dtype for runtime compatibility.
- Mixed-precision models export only via the fallback exclusion of non-4-bit layers as FP16 layers (via `modules_to_not_convert`). AWQ format itself does not natively encode mixed-bit layers.
- Layers with unsupported shapes are automatically dropped from quantization and marked for FP16 passthrough unless explicitly forced by users.

---

## Natural Language to Code Entity Mapping Diagram

```mermaid
graph TD
    "AutoRound Quantized Model" --> "save_quantized_as_autoawq()"
    "save_quantized_as_autoawq()" --> "pack_layer(name, model)"
    "pack_layer()" --> "get_module(model, name)"
    "pack_layer()" --> "WQLinear_GEMM.from_linear()"
    "pack_layer()" --> "set_module(model, name, q_linear)"
    "save_quantized_as_autoawq()" --> "_collect_modules_to_not_convert(model, layer_config, regex_config)"
    "save_quantized_as_autoawq()" --> "save_model(model, output_dir, backend_dtype=torch.float16)"
    "save_quantized_as_autoawq()" --> "save_pretrained_artifact(tokenizer, output_dir)"
    "pack_layer()" -.-> "awq_gemm_kernel_supported()"
    "_collect_modules_to_not_convert()" -.-> "get_block_names(model)"
```

---

## Summary Table: Key Code Entities

| Concept / Step                  | Code Entity / Function / Class                         | Description                                   |
|---------------------------------|-------------------------------------------------------|-----------------------------------------------|
| Main AWQ Export Entry           | `save_quantized_as_autoawq()` [export.py:170-205]()            | Orchestrates export of quantized model to AWQ |
| Layer Packing                  | `pack_layer(name, model, backend, device=None)` [export.py:119-168]() | Converts linear layers to AWQ packed layers    |
| Kernel Shape Checker           | `awq_gemm_kernel_supported(in_features, out_features, bits, group_size)` [utils.py:57-71]() | Validates GEMM kernel compatibility          |
| Core AWQ Quantized Layer       | `WQLinear_GEMM` [utils.py:156-209]()                          | Implements packing and unpacking for AWQ       |
| Collect Unquantized Layers     | `_collect_modules_to_not_convert(model, layer_config, regex_config)`  [export.py:65-110]() | Finds layers excluded from AWQ quantization   |
| Quantization Config Output     | JSON dict with `"quant_method": "awq"`, `"bits"`, ...          | Guides the inference runtime                    |

---

## References

- `save_quantized_as_autoawq()`: [auto_round/export/export_to_awq/export.py:170-205]()
- `pack_layer()`: [auto_round/export/export_to_awq/export.py:119-168]()
- `awq_gemm_kernel_supported()`: [auto_round/export/export_to_awq/utils.py:57-71]()
- `WQLinear_GEMM`: [auto_round/export/export_to_awq/utils.py:156-209]()
- `_collect_modules_to_not_convert()`: [auto_round/export/export_to_awq/export.py:65-110]()
- `mark_awq_unservable_layers()` and `AutoAWQFormat` class: [auto_round/export/formats/backends/auto_awq.py:29-110]()

---

This detailed technical overview aims to assist developers and contributors in understanding the design and implementation of the AWQ export format and its integration within the AutoRound quantization framework.

---

# Page: GGUF Format

# GGUF Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/data_type/gguf.py](auto_round/data_type/gguf.py)
- [auto_round/data_type/int.py](auto_round/data_type/int.py)
- [auto_round/export/export_to_gguf/config.py](auto_round/export/export_to_gguf/config.py)
- [auto_round/export/export_to_gguf/conversion/base.py](auto_round/export/export_to_gguf/conversion/base.py)
- [auto_round/export/export_to_gguf/conversion/minimax.py](auto_round/export/export_to_gguf/conversion/minimax.py)
- [auto_round/export/export_to_gguf/convert.py](auto_round/export/export_to_gguf/convert.py)
- [auto_round/export/export_to_gguf/export.py](auto_round/export/export_to_gguf/export.py)
- [auto_round/export/export_to_gguf/gguf_dtype.py](auto_round/export/export_to_gguf/gguf_dtype.py)
- [auto_round/export/export_to_gguf/packing.py](auto_round/export/export_to_gguf/packing.py)
- [auto_round/export/export_to_gguf/special_handle.py](auto_round/export/export_to_gguf/special_handle.py)
- [auto_round/utils/bagel_loader.py](auto_round/utils/bagel_loader.py)
- [auto_round/wrapper.py](auto_round/wrapper.py)
- [test/integration/test_cuda/test_huggingface.py](test/integration/test_cuda/test_huggingface.py)
- [test/integration/test_cuda/test_sglang.py](test/integration/test_cuda/test_sglang.py)
- [test/integration/test_cuda/test_vllm.py](test/integration/test_cuda/test_vllm.py)
- [test/unit/common/export/test_gguf_dtype_helpers.py](test/unit/common/export/test_gguf_dtype_helpers.py)
- [test/unit/common/inference/test_int_export_backend_selection.py](test/unit/common/inference/test_int_export_backend_selection.py)

</details>



This page documents the GGUF (GPT Generated Unified Format) export functionality in AutoRound. GGUF is a binary format specification created for the llama.cpp project, designed for efficient storage and loading of quantized LLM models. AutoRound implements GGUF export with support for multiple quantization variants including standard quants (q4_0, q4_1, q5_0, q5_1, q8_0) and k-quants (q2_k, q3_k, q4_k, q5_k, q6_k) with double quantization. The export also integrates with llama.cpp native concepts and supports multimodal vision-language models (VLMs) by exporting supplementary projector files.

---

## Overview

The GGUF export system in AutoRound converts quantized models into the GGUF binary format compatible with llama.cpp and its forks. The export is designed to handle:

- Different model architectures (text LLMs, vision-language models).
- Various quantization schemes with corresponding GGUF block types.
- Efficient memory usage during export.
- Special handling for MoE / aggregated expert weights.
- Integration with the llama.cpp ecosystem for model inference.

AutoRound’s GGUF export acts as a bridge between natural language model space and the llama.cpp model representation, managing tensor preparation, quantization, packing, and serialization.

---

### GGUF Export Flow with Code Entities

```mermaid
flowchart TB
    subgraph "Entry Points"
        API["AutoRound.quantize_and_save()"] --> SaveFunc["save_quantized_as_gguf()"]
        CLI["CLI --format gguf:q4_k_m"] --> SaveFunc
    end
    
    subgraph "Export Coordination"
        SaveFunc --> CreateClass["create_model_class()"]
        CreateClass --> LlamaCppConv["llama_cpp_conversion.get_conversion()"]
        LlamaCppConv --> ModelBase["ModelBase instantiation"]
        ModelBase --> Wrapper["wrapper_model_instance()"]
    end
    
    subgraph "Conversion Process"
        Wrapper --> GetTensors["get_tensors()"]
        GetTensors --> PrepareTensors["prepare_tensors()"]
        PrepareTensors --> QuantData["_quant_data()"]
        QuantData --> GgmlQuant["ggml_quant()"]
        GgmlQuant --> PackFunc["GGML_QUANT_TYPE call"]
    end
    
    subgraph "Output Generation"
        PackFunc --> Writer["gguf_writer.add_tensor()"]
        Writer --> WriteFile["model_instance.write()"]
        WriteFile --> GGUFFile["*.gguf file"]
    end
    
    subgraph "VLM Support"
        SaveFunc --> MMProj["ModelType.MMPROJ"]
        MMProj --> VisionFile["mmproj-model.gguf"]
    end
```

**Core high-level functions:**

- `save_quantized_as_gguf()` ([export.py:216-246]()) orchestrates the entire export and calls per-layer packing.
- `create_model_class()` ([export.py:112-177]()) creates GGUF model classes via llama.cpp converters.
- `wrapper_model_instance()` ([convert.py:77-101]()) wraps the model instance for export features.
- `prepare_tensors()` ([convert.py:408-651]()) handles tensor iteration, renaming, quantization.
- `ggml_quant()` ([packing.py:72-140]()) performs the GGML quantization and packing.

Sources: [auto_round/export/export_to_gguf/export.py:112-177](), [auto_round/export/export_to_gguf/export.py:216-246](), [auto_round/export/export_to_gguf/convert.py:77-101](), [auto_round/export/export_to_gguf/convert.py:408-651](), [auto_round/export/export_to_gguf/packing.py:72-140]()

---

## Supported GGUF Variants and Block Types

AutoRound supports a broad range of GGUF quantization formats, reflecting the schemes in llama.cpp and AutoRound's own schemes.

### 1. Standard Quantization Formats (Non-K Types)

These formats quantize weights at block size 32 with scales, either symmetric or asymmetric.

| Variant | Bits | Group Size | Symmetric | Quant Type             | Block Size | GGUF Config Key |
|---------|-------|------------|-----------|------------------------|------------|-----------------|
| q4_0    | 4     | 32         | Yes       | `int`                  | 32         | `gguf:q4_0`     |
| q4_1    | 4     | 32         | No        | `int_asym_float_zp`    | 32         | `gguf:q4_1`     |
| q5_0    | 5     | 32         | Yes       | `int`                  | 32         | `gguf:q5_0`     |
| q5_1    | 5     | 32         | No        | `int_asym_float_zp`    | 32         | `gguf:q5_1`     |
| q8_0    | 8     | 32         | Yes       | `int`                  | 32         | `gguf:q8_0`     |

### 2. K-Quant Formats (Double-Quantized)

K-quants use a large block size of 256 (`QK_K=256`), divide weights into groups (16 or 32), and apply double quantization to the scales themselves.

| Variant             | Bits | Group Size | Super Bits | Super Group Size | Quant Type (for scale)          | Block Size | GGUF Config Key          |
|---------------------|-------|------------|------------|------------------|--------------------------------|------------|-------------------------|
| q2_k (gguf:q2_k_s)  | 2     | 16         | 4          | 16               | `int_asym_float_zp`             | 256        | `gguf:q2_k_s`            |
| q3_k_s/m/l          | 3     | 16         | 6          | 16               | `int_sym_dq`                   | 256        | `gguf:q3_k_s/m/l`        |
| q4_k_s/m            | 4     | 32         | 6          | 8                | `int_asym_float_zp`             | 256        | `gguf:q4_k_s/m`          |
| q5_k_s/m            | 5     | 32         | 6          | 8                | `int_asym_float_zp`             | 256        | `gguf:q5_k_s/m`          |
| q6_k                | 6     | 16         | 8          | 16               | `int_sym_dq`                   | 256        | `gguf:q6_k`              |

---

### Block Size and Scale Sizes

From `auto_round/export/export_to_gguf/config.py`, the GGML block sizes and scale sizes are as follows:

```python
QK_K = 256
K_SCALE_SIZE = 12
GGML_QUANT_SIZES = {
    "bf16": (1, 2),
    "q4_0": (32, 2 + 16),
    "q4_1": (32, 2 + 2 + 16),
    "q5_0": (32, 2 + 4 + 16),
    "q5_1": (32, 2 + 2 + 4 + 16),
    "q8_0": (32, 2 + 32),
    "q2_k": (256, 2 + 2 + QK_K // 16 + QK_K // 4),
    "q3_k": (256, 2 + QK_K // 4 + QK_K // 8 + 12),
    "q4_k": (256, 2 + 2 + QK_K // 2 + 12),
    "q5_k": (256, 2 + 2 + QK_K // 2 + QK_K // 8 + 12),
    "q6_k": (256, 2 + QK_K // 2 + QK_K // 4 + QK_K // 16),
    "q8_k": (256, 4 + QK_K + QK_K // 8),
}
```

This indicates the number of float and int bytes used per block after packing.

---

### Double Quantization Concept for K-Quants

Double quantization means that the weight scale factors themselves are quantized to a lower precision ("super bits"), reducing memory overhead. The scales saved in the GGUF `scale` attribute are actually quantized, and their quantization parameters (`d_scale`, etc.) are saved alongside.

The quantization code in `auto_round/data_type/gguf.py` provides dedicated quantizers for these:

- `quant_tensor_sym_dq` for symmetric int quantization with double quantization, used by q3_k, q6_k.
- `quant_tensor_asym_float_zp` and `quant_tensor_gguf_asym_dq` for asymmetric double quantization, used by q2_k, q4_k, q5_k.

---

### Tensor Categories per GGUF Specification

GGUF organizes tensors into categories (token embedding, attention q/k/v, ffn_up/down/gate, output, etc.) for providing semantics and layout info. AutoRound maps tensor names to these categories in `gguf_dtype.py` via `_tensor_category()` and uses these for naming and packing decisions.

---

## Conversion and Export Pipeline

### Layer-by-Layer Conversion Approach

AutoRound converts and exports quantized models on a block-by-block basis to optimize memory usage:

```mermaid
flowchart TB
    subgraph "Quantization Phase"
        Layer --> CheckLast{"Is this last layer of block?"}
        CheckLast -- Yes --> CallPack["pack_gguf_layer()"]
        CallPack --> Prepare["prepare_tensors()"]
        Prepare --> Clear["Clear memory in block"]
    end

    subgraph "Tensor Processing"
        prepare_tensors() --> Iterate["Iterate tensors from get_tensors()"]
        Iterate --> Modify["Optional rename via modify_tensors()"]
        Modify --> DetermineQType["Determine quantization type"]
        DetermineQType --> QuantOrDirect{"Quantize or direct conversion?"}
        QuantOrDirect -->|Quantize| _quant_data()
        QuantOrDirect -->|Direct| convert_tensor_to_numpy()
        Output --> AddTensor["gguf_writer.add_tensor()"]
    end

    subgraph "Final Export"
        AllBlocksDone["All blocks processed"] --> WriteModel["model_instance.write()"]
        WriteModel --> OutputFile["Exported .gguf file"]
    end
```

---

### Key Functions and Classes

| Name                    | Location                                      | Role                                                                                     |
|-------------------------|-----------------------------------------------|------------------------------------------------------------------------------------------|
| `pack_gguf_layer()`      | [export.py:171-215]()                         | Layer-level callback during quantization, triggers tensor preparation and packing.       |
| `prepare_tensors()`      | [convert.py:407-651]()                        | Iterates tensors, calls quantization, applies special model handling, adds to GGUF.      |
| `_quant_data()`          | [convert.py:246-309]()                        | Packs a single quantized tensor using GGML quant functions, extracts scales/zp.          |
| `get_tensors()`          | [convert.py:181-245]()                        | Loads model tensors, checks for checkpoint mapping, loads extras from safetensors files.  |
| `wrapper_model_instance()`| [convert.py:76-101]()                        | Wraps the GGUF model instance with export-specific data and methods.                      |
| `create_model_class()`   | [export.py:96-167]()                         | Factory to create llama.cpp-compatible GGUF model class instances.                        |
| `ggml_quant()`           | [packing.py:72-140]()                         | Performs actual quantization into GGML packed byte arrays for GGUF.                      |

Sources: [auto_round/export/export_to_gguf/export.py:171-215](), [auto_round/export/export_to_gguf/convert.py:246-309](), [auto_round/export/export_to_gguf/convert.py:407-651](), [auto_round/export/export_to_gguf/convert.py:181-245](), [auto_round/export/export_to_gguf/convert.py:77-101](), [auto_round/export/export_to_gguf/export.py:96-167](), [auto_round/export/export_to_gguf/packing.py:72-140]()

---

## Quantization and Packing Details

### Quantization Modes

- **Tuning Mode (iters > 0):**  
  Layers wrapped in `WrapperLinear` to enable optimization with gradient-based tuning. Scale and zero points are stored into layer attributes after tuning during unwrapper.
  
- **RTN Mode (iters = 0):**  
  Quantization is applied directly during GGUF export using `search_scales()` or specialized RTN quantizers that replicate llama.cpp style algorithms.

```mermaid
flowchart LR
    TuneMode["WrapperLinear wrapped layers\n(iters > 0)"] --> ForwardPass["Forward passes with gradients"]
    ForwardPass --> Unwrap["Unwrapper registers\nscale and zero-points"]
    Unwrap --> ExportQuant["_quant_data()"]

    RTNMode["No wrapper; direct quant (_quant_data)"] --> SearchScale["search_scales()"]

    ExportQuant --> ExtractParams["Extract scale/zp/d_scale/d_wmin"]
    ExtractParams --> Pack["ggml_quant()"]
    Pack --> Result["Packed bytes"]
```

---

### RTN Quantization for K-Quants

K-quants require special handling to produce scales matching llama.cpp’s WLS quantization:

- **For q2_k, q4_k, q5_k:**  
  Use `quant_tensor_gguf_asym_dq()` function which performs iterative weighted least squares search to find per-group scales, implemented in `auto_round/data_type/gguf.py` [lines 444-491]().

- **For q3_k, q6_k:**  
  Use `quant_tensor_gguf_sym_dq()` symmetric search with chunking support [lines 353-396](). For large tensors, a chunked version `iterative_wls_quant_search_chunk()` is used [lines 563-623]().

These functions also handle an importance matrix (`imatrix`), which weighs contributions to error during search and handles zero-activation channels using the `_imatrix_handle_zero()` helper [lines 320-350]().

---

### GGML Quantization API

`ggml_quant()` (packing.py) dispatches actual packing to registered quantizers based on a string quant type. It processes data in blocks and optionally in chunks for large tensors to reduce VRAM peak usage.

```python
def ggml_quant(data, ggml_type, scale=None, zp=None, wmin=None, d_scale=None, d_wmin=None, imatrix=None, device="cuda", original=False):
    # Prepares tensor, splits into blocks.
    # Quantizes each block using GGML_QUANT_TYPE[ggml_type]
    # Supports chunked processing for large tensors.

    # Returns numpy array of packed uint8.
```

For example, the `make_qx_quants_chunk()` function implements highly optimized chunked quantization for q2/q3/q4/q5/q6 types.

Sources: [auto_round/data_type/gguf.py:333-491](), [auto_round/export/export_to_gguf/packing.py:72-140]()

---

## Special Handling and Conversion

- `handle_special_model()` ([special_handle.py:40-60]()) adapts the export pipeline to special models, including aggregated expert tensors in MoE models by renaming and splitting tensors appropriately.
- `get_moe_name()` ([convert.py:118-140]()) normalizes tensor names for MoE expert projections to GGUF compatible names.
- Loading missing tensors from safetensors checkpoints is supported via `_iter_extra_tensors()` ([convert.py:148-180]()).

---

## llama.cpp Integration

AutoRound tightly integrates GGUF export with llama.cpp internals:

- Uses llama.cpp’s `gguf` Python bindings (via LazyImport) for writer and enums.
- `create_model_class()` uses llama.cpp conversion classes to instantiate GGUF-compatible model objects ([export.py:96-167]()).
- Tensor naming and category classification correspond closely to llama.cpp conventions ([gguf_dtype.py:40-140]()).
- GGUF file types map to llama.cpp enums in `FTYPE_MAP`.
- Special model architectures like MMPROJ for vision-language GGUF export support.

---

## Vision-Language Model (VLM) Support

For VLMs, export produces two GGUF files:

- **Main text model file** — standard GGUF file (e.g. `model-Q4_K_M.gguf`).
- **Vision projector GGUF file** — named `mmproj-model.gguf`.

```mermaid
flowchart TB
    SaveGGUF["save_quantized_as_gguf(vlm=True)"] --> CreateText["create_model_class(model_type=TEXT)"]
    SaveGGUF --> CreateMMProj["create_model_class(model_type=MMPROJ)"]
    
    CreateText --> TextInstance["Text model GGUF instance"]
    CreateMMProj --> MMProjInstance["Vision projector GGUF instance"]

    TextInstance --> TextTensors["Filters lang model tensors"]
    MMProjInstance --> VisTensors["Filters vision/projector tensors"]

    TextTensors --> TextGGUF["Output model-Q4_K_M.gguf"]
    VisTensors --> VisionGGUF["Output mmproj-model.gguf"]
```

- `wrapper_model_instance()` sets the export path to `mmproj-model.gguf` for MMPROJ model ([convert.py:85-87]()).
- `is_mmproj_tensor_name()` ([convert.py:141-147]()) identifies projection tensors.
- `save_quantized_as_gguf()` ([export.py:100-130]()) handles this multi-file export flow.

Sources: [auto_round/export/export_to_gguf/export.py:96-130](), [auto_round/export/export_to_gguf/convert.py:85-87,141-147]()

---

## Memory Optimization During Export

For efficient CPU memory usage, especially with large models, AutoRound offers a low-memory mode:

- `_need_low_cpu_mem()` ([convert.py:103-115]()) enables low CPU memory mode based on flags and heuristics.
- When enabled, scale and zero-point tensors are discarded immediately after writing a tensor to the GGUF writer to free RAM ([convert.py:642-651]()).
- Module parameters can be cleaned from memory after packing to reduce peak usage.
- `ggml_quant_core()` in `packing.py` ([packing.py:43-69]()) catches OOM errors and retries quantization on CPU if needed.

---

# Summary Table: Relation of Code Entities to GGUF Concepts

```mermaid
graph TD
    A["AutoRound Entry\nquantize_and_save()"] --> B["save_quantized_as_gguf()"]
    B --> C["create_model_class()"]
    C --> D["llama_cpp_conversion.get_conversion()"]
    D --> E["ModelBase instance"]
    E --> F["wrapper_model_instance()"]
    F --> G["get_tensors()"]
    G --> H["prepare_tensors()"]
    H --> I["_quant_data()"]
    I --> J["ggml_quant()"]
    J --> K["Packing classes / functions"]
    K --> L["gguf_writer.add_tensor()"]
    L --> M["model_instance.write()"]
    M --> N["GGUF file output"]

    B --> O["ModelType.MMPROJ -> VLM export"]
    O --> P["create_model_class(MMPROJ)"]
    P --> Q["Vision projector mmproj-model.gguf"]
```

---

# References and Further Reading

- `auto_round/export/export_to_gguf/export.py` — Export orchestration, model class creation, layer packing ([export.py:96-177](), [export.py:171-246]())
- `auto_round/export/export_to_gguf/convert.py` — Tensor iteration, quantization, name mapping, wrapper ([convert.py:76-651]())
- `auto_round/export/export_to_gguf/packing.py` — GGML quantization and packing utilities ([packing.py:1-164]())
- `auto_round/data_type/gguf.py` — GGUF quantization algorithms, double quantization ([gguf.py:1-176]())
- `auto_round/export/export_to_gguf/config.py` — GGUF config, block sizes, model types ([config.py:20-67]())
- `auto_round/export/export_to_gguf/gguf_dtype.py` — Tensor category classification, type mapping ([gguf_dtype.py:1-178]())
- `auto_round/export/export_to_gguf/special_handle.py` — Special model handling for expert tensors ([special_handle.py:40-93]())

---

This page completes the detailed technical reference for GGUF export support within AutoRound, bridging quantization internals and llama.cpp-compatible GGUF file production.

---

# Page: LLM-Compressor Format

# LLM-Compressor Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/export/export_to_autogptq/export.py](auto_round/export/export_to_autogptq/export.py)
- [auto_round/export/export_to_autoround/export.py](auto_round/export/export_to_autoround/export.py)
- [auto_round/export/export_to_autoround/export_to_fp8.py](auto_round/export/export_to_autoround/export_to_fp8.py)
- [auto_round/export/export_to_autoround/export_to_nvfp_mx.py](auto_round/export/export_to_autoround/export_to_nvfp_mx.py)
- [auto_round/export/export_to_awq/export.py](auto_round/export/export_to_awq/export.py)
- [auto_round/export/export_to_llmcompressor/__init__.py](auto_round/export/export_to_llmcompressor/__init__.py)
- [auto_round/export/export_to_llmcompressor/config.py](auto_round/export/export_to_llmcompressor/config.py)
- [auto_round/export/export_to_llmcompressor/export.py](auto_round/export/export_to_llmcompressor/export.py)
- [auto_round/export/export_to_llmcompressor/export_to_fp.py](auto_round/export/export_to_llmcompressor/export_to_fp.py)
- [auto_round/export/export_to_llmcompressor/export_to_static_fp.py](auto_round/export/export_to_llmcompressor/export_to_static_fp.py)

</details>



## Purpose and Scope

This page details the **LLM-Compressor** export format used within the AutoRound framework. It integrates with the [compressed-tensors](https://github.com/vllm-project/llm-compressor) standard to serialize quantized models, supporting a range of **experimental quantization schemes** including:

- **NVFP4** (NVIDIA Floating Point 4-bit)
- **MXFP4** and **MXFP8** (Microscaling Floating Point 4/8-bit)
- **FP8_STATIC** (Static FP8 quantization)

The format is designed for compatibility with high-performance inference runtimes such as vLLM and HuggingFace Transformers, providing standardized metadata and compressed weight representations.

For other export formats, refer to:
- [9.2 AutoRound Format]()
- [9.3 GPTQ Format]()
- [9.4 AWQ Format]()
- [9.5 GGUF Format]()

---

## Overview

The LLM-Compressor format exports quantized models using the `compressed-tensors` library, which defines a modular and extensible way to represent quantized weights and associated metadata. This format acts as a bridge between AutoRound’s internal representations and a widely-adopted external standard, enabling seamless runtime integration.

Distinct export implementations align with the quantization scheme in use:

| Scheme Category          | Typical Schemes                  | Export Functions                |
|-------------------------|---------------------------------|-------------------------------|
| **Static FP8**           | `FP8_STATIC`                    | `save_quantized_as_static_fp()` [export_to_static_fp.py] |
| **Microscaling FP**      | `MXFP4`, `MXFP8`                | `save_quantized_as_fp()` [export_to_fp.py]               |
| **NVIDIA FP**            | `NVFP4`, `NVFP4_E5M3`           | Same as Microscaling (in FP path)                      |
| **General Compressed-Tensors** | `W4A16`, `W8A16`, etc.       | `save_quantized_as_llmcompressor()` [export.py]        |

These export paths manage layer packing, quantization scheme construction, format assignment, and final serialization.

**High-Level Data Flow**

```mermaid
flowchart TD
  AR["AutoRound.quantize_and_save(format='llm_compressor')"] --> CheckScheme{"Check Scheme & DataType"}

  CheckScheme -->|FP8_STATIC| StaticFP["save_quantized_as_static_fp()"]
  CheckScheme -->|MXFP/NVFP| FP["save_quantized_as_fp()"]
  CheckScheme -->|General INT/FP| CT["save_quantized_as_llmcompressor()"]

  StaticFP --> PackStatic["pack_layer (static_fp)"]
  FP --> PackFP["pack_layer (mx/nv_fp)"]
  CT --> PackCT["pack_layer (general compressed_tensors)"]

  PackStatic & PackFP & PackCT --> Compress["_compress_and_set_format()"]
  Compress --> CompLib["compressed_tensors.compressors.compress_module()"]
  CompLib --> Save["save_model()"]

  classDef code font-family:monospace,font-size:12px
  class StaticFP,FP,PackStatic,PackFP,PackCT,Compress,CompLib,Save code
```

Sources:  
`auto_round/export/export_to_llmcompressor/export.py:149-213`(),  
`auto_round/export/export_to_llmcompressor/export_to_static_fp.py:43-62`(),  
`auto_round/export/export_to_llmcompressor/export_to_fp.py:68-135`()

---

## Core Components and Implementation

### Quantization Scheme Construction

The function `construct_ct_scheme(layer)` constructs a `compressed_tensors.quantization.QuantizationScheme` instance for a given layer by interpreting AutoRound's quantization settings:

- It maps `group_size` to a quantization strategy category:
  - `0` → `"tensor"`
  - `-1` → `"channel"` (weights) or `"token"` (activations)
  - `tuple` → `"block"`
  - Positive `int` → `"group"`
- Interprets `data_type` (e.g., `"int"`, `"fp"`) to set numeric type accordingly.
- Supports activation quantization only if `act_bits < 16` and activation data type is set.

This scheme encapsulates per-layer quant parameters which are then attached as the `quantization_scheme` attribute on model modules before compression.

| AutoRound `group_size` | Compressed-Tensors Strategy | Applies To     |
|------------------------|-----------------------------|---------------|
| 0                      | tensor                      | weights/activations |
| -1                     | channel (weights) / token (activations) | weights/activations |
| tuple                  | block                       | weights       |
| int (>0)               | group                       | weights       |

Sources:  
`auto_round/export/export_to_llmcompressor/export.py:41-100`()

### Quantization Configuration Adjustment

Due to `construct_ct_scheme` assigning generic class targets (e.g., `"Linear"`) for all layers, mixed-precision models require remapping to avoid inference unpacking errors. The utility `_rewrite_config_group_targets`:

- Hashes quantization args signature per module
- Groups modules with identical scheme signatures
- Replaces config group's `targets` from generic type names to actual module names within the model

This ensures runtime engines can correctly identify and decode quantized layers as intended.

Sources:  
`auto_round/export/export_to_llmcompressor/export.py:120-147`()

### Layer Packing

Packing converts a standard PyTorch layer into a compressed-tensors friendly layer by:

- Using internal layer parameters: `weight`, `scale`, `zp` (zero point), and activation scales
- Applying scheme-specific packing logic to quantize and represent weights compactly
- Using scheme-specific QuantLinear classes, e.g.:
  - FP8 packing uses classes `FP8QLinear` or `FP8BlockQLinear` [export_to_fp8.py]
  - MXFP/NVFP packing uses FP or INT `QuantLinear` classes from [export_to_nvfp_mx.py]
  - For static FP8, specialized packing orchestrated in [export_to_static_fp.py]

After packing, the model module is replaced in-place with the packed version.

Sources:  
`auto_round/export/export_to_llmcompressor/export.py:184-213`(),  
`auto_round/export/export_to_llmcompressor/export_to_fp.py:70-135`(),  
`auto_round/export/export_to_llmcompressor/export_to_fp8.py:106-189`(),  
`auto_round/export/export_to_llmcompressor/export_to_static_fp.py:44-63`(),  
`auto_round/export/export_to_llmcompressor/export_to_nvfp_mx.py:60-135`()

### Compression and Saving

Once packed with attached `quantization_scheme` and other metadata, the `_compress_and_set_format` function calls into `compressed_tensors.compressors.compress_module()` to replace the linear layer weight tensors with compressed representations.

After compression, the model and its configuration JSON metadata (including schemes and config groups) are saved to the specified output directory.

This ensures full compatibility with compressed-tensors, preserving quantization info and enabling downstream runtime engines to load correctly.

Sources:  
`auto_round/export/export_to_llmcompressor/export.py:184-213`()

---

## Supported Schemes, Formats and Backend Integration

AutoRound supports a variety of experimental formats in the LLM-Compressor output, mainly differentiated by data type and bit-width:

| Scheme      | Data Type | Bits | compressed-tensors Format String           |
|-------------|---------|------|---------------------------------------------|
| W4A16       | int       | 4    | "W4A16"                                     |
| W8A16       | int       | 8    | "W8A16"                                     |
| MXFP4       | float (microscaling) | 4    | "mxfp4-pack-quantized"                      |
| MXFP8       | float (microscaling) | 8    | "mxfp8-quantized"                           |
| NVFP4       | float (NVIDIA FP4)    | 4    | "nvfp4-pack-quantized"                       |
| NVFP4_E5M3  | float (NVIDIA FP4)    | 4    | "nvfp4-e5m3-pack-quantized" (static scale)  |
| FP8_STATIC  | float (FP8)           | 8    | Uses static calibration + KV cache schemes    |

Special KV cache schemes are constructed for attention layers, e.g., NVFP4 KV cache might have static global scales stored for runtime use.

To fully enable compressed-tensors compatibility, AutoRound checks and requires the `compressed_tensors` Python package. If missing, an ImportError is raised suggesting the user install the dependency.

Sources:  
`auto_round/export/export_to_llmcompressor/export_to_fp.py:140-162`(),  
`auto_round/export/export_to_llmcompressor/config.py:29-55`(),  
`auto_round/export/export_to_llmcompressor/export_to_static_fp.py:103-145`()

---

## Integration with compressed_tensors and Runtime Compatibility

The format tightly integrates with the `compressed_tensors` library, supporting runtime engines like vLLM:

- Attaches `QuantizationScheme` metadata per layer for runtime interpretation.
- Supports mixed-precision by grouping layers via quant arg signatures.
- Enables specialized handling for experimental FP8 and microscaling quant schemes.
- Ensures format strings in config reflect the quantization type, facilitating backend dispatch.
- Includes optional attention input activation quantization for static FP8 schemes.

---

## Diagrams Bridging Natural Language Concepts to Code

### Concept to Code Mapping: Export Functions by Scheme

```mermaid
flowchart LR
    LLMCompressor["LLM-Compressor Format"]:::concept -->|Static FP8| StaticFP["save_quantized_as_static_fp() [export_to_static_fp.py:44-63]"]:::code
    LLMCompressor -->|MXFP/NVFP Schemes| FP["save_quantized_as_fp() [export_to_fp.py:68-135]"]:::code
    LLMCompressor -->|General INT/FP| CT["save_quantized_as_llmcompressor() [export.py:149-181]"]:::code

    StaticFP --> PackStatic["pack_layer (static_fp) [export_to_static_fp.py:44-63]"]:::code
    FP --> PackFP["pack_layer (fp) [export_to_fp.py:70-135]"]:::code
    CT --> PackCT["pack_layer (compressed_tensors) [export.py:184-213]"]:::code

    classDef concept fill:none,stroke:none,font-weight:bold,font-size:14px
    classDef code font-family:monospace,font-size:12px
```

### Concept to Code Mapping: Quantization Scheme and Packing Flow

```mermaid
sequenceDiagram
    participant Exporter as AutoRound Export
    participant PackLayer as pack_layer()
    participant SchemeCtor as construct_ct_scheme()
    participant Compressor as compressed_tensors.compressors.compress_module()
    participant SaveFunc as save_model()

    Exporter->>PackLayer: layer_name, model, device
    PackLayer->>SchemeCtor: construct scheme from layer config
    SchemeCtor-->>PackLayer: QuantizationScheme
    PackLayer->>Compressor: compress_module(layer)
    Compressor-->>PackLayer: compressed layer
    PackLayer-->>Exporter: packed model layer
    Exporter->>SaveFunc: save packed model and metadata
    SaveFunc-->>Exporter: saved files
```

Sources:  
`auto_round/export/export_to_llmcompressor/export.py:41-101`(),  
`auto_round/export/export_to_llmcompressor/export.py:184-213`(),  
`auto_round/export/export_to_llmcompressor/export_to_fp.py:70-135`()

---

## Example Usage

The LLM-Compressor format is employed by specifying `format="llm_compressor"` or related flags in the AutoRound `quantize_and_save` API. For instance, exporting a model using FP8 block quantization:

```python
from auto_round import AutoRound

autoround = AutoRound(model_name, scheme="FP8_BLOCK", ...)
compressed_model, output_path = autoround.quantize_and_save(
    output_dir="saved_model",
    format="llm_compressor"
)
```

The model will be converted with FP8 weights, packed, compressed using compressed-tensors, and saved with all necessary metadata.

---

## References and Sources

- `auto_round/export/export_to_llmcompressor/export.py:29-189`  
- `auto_round/export/export_to_llmcompressor/config.py:29-56`  
- `auto_round/export/export_to_llmcompressor/export_to_fp.py:70-196`  
- `auto_round/export/export_to_llmcompressor/export_to_static_fp.py:44-145`  
- `auto_round/export/export_to_llmcompressor/export_to_fp8.py:106-189`  
- `auto_round/export/export_to_llmcompressor/export_to_nvfp_mx.py:60-136`  

This completes the detailed technical documentation on the LLM-Compressor format in AutoRound.

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/inference/backend.py](auto_round/inference/backend.py)
- [auto_round/inference/convert_model.py](auto_round/inference/convert_model.py)
- [docs/step_by_step.md](docs/step_by_step.md)
- [docs/step_by_step_CN.md](docs/step_by_step_CN.md)

</details>



## Purpose and Scope

This document provides a high-level overview of how quantized models produced by AutoRound are loaded and used for inference across multiple hardware backends and integration frameworks. It introduces the backend selection mechanism, the model loading and conversion workflow, cross-device compatibility, and inference framework integration.

Detailed technical explanations and backend-specific implementations are covered in dedicated child pages:

- Backend Selection [Backend Selection](#10.1)
- Model Loading and Conversion [Model Loading and Conversion](#10.2)
- Hardware Compatibility [Hardware Compatibility](#10.3)
- Inference Integration [Inference Integration](#10.4)

## Overview

AutoRound's inference system automates the selection and preparation of the best available backend for quantized model loading, ensuring optimal hardware utilization without manual backend management. The core concepts include:

1. **Quantization Configuration Loading**: Reading the `quantization_config` from model metadata to understand layer quantization parameters.
2. **Backend Compatibility Checks**: Evaluating hardware device support, quantization scheme compatibility, and layer dimensional constraints against registered backends.
3. **Backend Selection**: Picking the backend with the highest priority that meets all the requirements.
4. **Model Conversion**: Replacing standard PyTorch linear layers with custom quantized linear implementations (`QuantLinear`) dynamically imported based on backend.
5. **Post Initialization**: Running backend-specific setup routines such as weight repacking and kernel initialization.

This system supports multiple backends spanning CPU (Intel/AMD), CUDA GPUs, Intel GPUs (XPU), and Habana Gaudi HPU accelerators. When the highest-performance backend is unavailable, fallback backends ensure inference remains functional.

Sources: [auto_round/inference/backend.py:1-139](), [auto_round/inference/convert_model.py:565-636]()

---

## Loading Quantized Models

### Basic Model Loading

Quantized models can be loaded seamlessly using the standard Transformers API. AutoRound automatically detects quantization metadata and triggers the backend selection and layer conversion process.

Example usage:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_name = "Intel/DeepSeek-R1-Distill-Qwen-7B-int4-auto_round"
model = AutoModelForCausalLM.from_pretrained(
    model_name, 
    device_map="auto", 
    torch_dtype="auto"
)
tokenizer = AutoTokenizer.from_pretrained(model_name)
```

> **Important:** Do not manually move quantized models across devices after loading (e.g., avoid `model.to('cpu')`) because some backends perform device-specific packing which can cause errors.

Sources: [auto_round/inference/convert_model.py:565-636]()

### Model Conversion Workflow

The internal workflow that occurs during quantized model loading can be summarized as follows:

```mermaid
graph TB
    subgraph "Natural Language Space"
        LoadRequest["Request to Load Quantized Model"]
        HardwareTarget["Target Hardware Device"]
    end

    subgraph "Code Entity Space: Config and Selection"
        QuantConfig["Load quantization_config (convert_model.py:get_layer_config)"]
        QuantScheme["QuantizationScheme (schemes.py)"]
        DeviceInfer["infer_target_device() (convert_model.py)"]
        BackendLookup["get_layer_backend(), check_compatible() (backend.py)"]
        BackendRegistry["BackendInfos (backend.py)"]
        BackendSelect["get_highest_priority_backend() (backend.py)"]
    end

    subgraph "Code Entity Space: Model Transformation"
        LayerReplacement["_replace_by_quant_layers() (convert_model.py)"]
        DynamicImport["dynamic_import_inference_linear() (backend.py)"]
        CreateQuantLayer["_create_quant_layer() (convert_model.py)"]
        PostInit["post_init() (convert_model.py)"]
    end

    LoadRequest --> QuantConfig
    HardwareTarget --> DeviceInfer
    QuantConfig --> QuantScheme
    QuantScheme --> BackendLookup
    DeviceInfer --> BackendLookup
    BackendLookup --> BackendRegistry
    BackendLookup --> BackendSelect
    BackendSelect --> LayerReplacement
    LayerReplacement --> DynamicImport
    DynamicImport --> CreateQuantLayer
    CreateQuantLayer --> PostInit
    PostInit --> Ready["Quantized Model Ready for Inference"]
```

This pipeline bridges the user’s intent ("load model for CPU or GPU") to concrete PyTorch modules that implement quantized computations.

Sources: [auto_round/inference/convert_model.py:565-636](), [auto_round/inference/convert_model.py:178-297](), [auto_round/inference/backend.py:959-1028]()

---

## Backend Selection System

### Backend Registry and Compatibility Checking

Backend selection in AutoRound revolves around a structured registry `BackendInfos` containing `BackendInfo` dataclasses that detail capabilities such as supported bit widths, devices, quantization symmetries, and OS constraints. Each backend is assigned a priority score for automatic selection.

The compatibility for each model layer against a backend is validated by `check_compatible()` using feature dimension checks (e.g., input/output features must be multiples of certain values). Example feature checkers include `feature_multiply_checker_32` for 32-aligned features.

This backend registry and checking system ensures selected backends are both functionally suitable and optimized for the given quantized model and hardware.

For comprehensive detail, see the dedicated Backend Selection page [Backend Selection](#10.1).

Sources: [auto_round/inference/backend.py:45-105](), [auto_round/inference/backend.py:617-687]()

### Dynamic Import and Layer Replacement

AutoRound defers importing backend-specific modules until required, using `dynamic_import_inference_linear()` to load the correct `QuantLinear` class for the selected backend. This keeps dependencies minimal and reduces overhead.

During model conversion (`_replace_by_quant_layers()`), standard linear modules (`nn.Linear`) are replaced per-layer with the backend's quantized implementation. This replacement is sensitive to layer-specific configs, backend compatibility, and adjusts behavior as needed (e.g., skipping untouched layers).

See [Model Loading and Conversion](#10.2) for detailed conversion implementation.

Sources: [auto_round/inference/backend.py:690-795](), [auto_round/inference/convert_model.py:306-369]()

---

## Hardware Compatibility

AutoRound supports multiple hardware platforms with backend implementations fine-tuned for each:

| Hardware        | Backends and Description                               |
|-----------------|--------------------------------------------------------|
| **CPU**         | ARK backend provides optimized INT2/4/8 kernels for Intel/AMD CPUs using auto_round_kernel extension. |
| **Intel GPU (XPU)** | IPEX kernels with ARK extensions for Intel discrete GPUs. |
| **CUDA GPUs**   | Multiple CUDA backends including Marlin GPTQ kernels (priority 6), ExLlamaV2, and AWQ GEMM kernels. |
| **Habana HPU**  | Specialized Habana Gaudi support through `hpu` backend with zero-point optimizations. |

Diagram mapping backend code to hardware targets:

```mermaid
graph LR
    subgraph "Hardware Targets"
        CPU["CPU (Intel/AMD)"]
        CUDA["NVIDIA GPU (CUDA)"]
        XPU["Intel GPU (XPU)"]
        HPU["Habana HPU"]
    end

    subgraph "Backend Modules"
        ARK["auto_round_kernel (ARK)"]
        MARLIN["gptqmodel_marlin (auto_round_extension.cuda)"]
        EXLLAMA2["auto_gptq exllamav2"]
        IPEX["ipex_gptq, ipex_awq"]
        HPU_BACKEND["hpu backend"]
    end

    ARK --> CPU
    ARK --> XPU
    MARLIN --> CUDA
    EXLLAMA2 --> CUDA
    IPEX --> XPU
    IPEX --> CPU
    HPU_BACKEND --> HPU
```

Detailed hardware-specific configurations, multi-GPU setups, and kernel-level optimizations are documented in the Hardware Compatibility page [Hardware Compatibility](#10.3).

Sources: [auto_round/inference/backend.py:201-615]()

---

## Inference Integration

AutoRound quantized models are compatible with a variety of inference frameworks and formats:

- **vLLM**: Supports AutoRound native formats, GPTQ, AWQ, and includes MXFP4 MoE layers optimized for quantized inference.
- **Experimental QModules**: Provided within the AutoRound repo are cutting-edge quantized linear implementations like `MXFP4QuantLinear`, `NVFP4QuantLinear`, and `WeightFP8ActFP8StaticQuantLinear`. These can be used for custom local inference experiments.
- **GGUF Format**: Models exported in GGUF format integrate with llama.cpp and similar engines, utilizing the `GGUFDTypeSelector` to map internal quantized tensors correctly.

For framework-specific integration usage, examples, and adapter code, see the Inference Integration page [Inference Integration](#10.4).

Sources: [auto_round/inference/backend.py:24-27](), [auto_round/experimental/qmodules/__init__.py:16-25](), [auto_round/export/export_to_gguf/gguf_dtype.py:171-191]()

---

# References and Next Steps

For detailed implementation and development information, please consult the child pages covering:

- [Backend Selection](#10.1)
- [Model Loading and Conversion](#10.2)
- [Hardware Compatibility](#10.3)
- [Inference Integration](#10.4)

These pages dive deeper into the backend APIs, model conversion internals, device-specific tuning, and integration samples.

---
Sources:  
- auto_round/inference/backend.py:1-139, 201-615, 617-687, 690-795, 959-1028  
- auto_round/inference/convert_model.py:178-297, 306-369, 565-636  
- auto_round/experimental/qmodules/__init__.py:16-25  
- auto_round/export/export_to_gguf/gguf_dtype.py:171-191

---

# Page: Backend Selection

# Backend Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/export/formats/backends/fp8.py](auto_round/export/formats/backends/fp8.py)
- [auto_round/inference/backend.py](auto_round/inference/backend.py)
- [auto_round/inference/convert_model.py](auto_round/inference/convert_model.py)
- [docs/step_by_step.md](docs/step_by_step.md)
- [docs/step_by_step_CN.md](docs/step_by_step_CN.md)
- [test/unit/test_cpu/backends/test_torch_backend.py](test/unit/test_cpu/backends/test_torch_backend.py)
- [test/unit/test_cuda/algorithms/test_auto_scheme.py](test/unit/test_cuda/algorithms/test_auto_scheme.py)
- [test/unit/test_cuda/backends/test_exllamav2_backend.py](test/unit/test_cuda/backends/test_exllamav2_backend.py)
- [test/unit/test_cuda/backends/test_marlin_backend.py](test/unit/test_cuda/backends/test_marlin_backend.py)
- [test/unit/test_cuda/backends/test_triton_backend.py](test/unit/test_cuda/backends/test_triton_backend.py)
- [test/unit/test_cuda/calibration/test_calib_dataset.py](test/unit/test_cuda/calibration/test_calib_dataset.py)
- [test/unit/test_cuda/export/test_auto_round_format.py](test/unit/test_cuda/export/test_auto_round_format.py)

</details>



## Purpose and Scope

Backend selection is the mechanism in AutoRound responsible for determining the most suitable inference backend for quantized layers based on the hardware device, quantization configuration, and available software libraries. This system ensures optimal inference performance by selecting the best compatible backend for each layer, such as Marlin, ExLlamaV2, Triton, IPEX, ARK, or others, transparently to the user. It manages backend compatibility checks, maintains priority scores, handles backend requirements, and supports dynamic backend import and post-initialization for optimal integration.

This page covers the backend registry system, compatibility validation, feature checkers, backend selection logic, dynamic import of backend `QuantLinear` classes, post-initialization steps, and automatic backend installation suggestions. It relies heavily on the implementation in `auto_round/inference/backend.py` and integration points in `auto_round/inference/convert_model.py`.

For the overall inference system and hardware-specific optimizations, see pages [10](), [10.2](), and [10.3]().

---

## Backend Registry System

### BackendInfo Dataclass

Backends in AutoRound are described by instances of the `BackendInfo` dataclass. This class captures detailed metadata about backend device support, quantization bit-widths, symmetry modes, packing formats, data types, operating system constraints, dependencies, and custom feature checkers.

```mermaid
classDiagram
    class BackendInfo {
        +list~str~ device
        +list~bool~ sym
        +list~str~ packing_format
        +list~int~ bits
        +list~str~ compute_dtype
        +list~str~ data_type
        +list~int~ group_size
        +list~int~ act_bits
        +list~int~ act_group_size
        +list~bool~ act_sym
        +list~str~ act_data_type
        +list~bool~ act_dynamic
        +int priority
        +list~Any~ checkers
        +list~str~ alias
        +list~str~ requirements
        +list~str~ systems
    }
    
    class BackendInfos {
        +"auto_gptq:exllamav2" BackendInfo
        +"auto_gptq:tritonv2" BackendInfo
        +"gptqmodel:marlin" BackendInfo
        +"auto_awq:gemm" BackendInfo
        +"auto_round_kernel" BackendInfo
        +"ipex_gptq" BackendInfo
        +"auto_round:torch" BackendInfo
        +"hpu" BackendInfo
        +more...
    }
    
    BackendInfos --> BackendInfo : contains
```

Attributes explanation:

| Attribute         | Type            | Description                                                                                     |
|-------------------|-----------------|-------------------------------------------------------------------------------------------------|
| `device`          | `list[str]`     | Supported devices: "cpu", "cuda", "xpu", "hpu", "mps"                                          |
| `sym`             | `list[bool]`    | Symmetric (`True`) or asymmetric (`False`) quantization support for weights                    |
| `packing_format`  | `list[str]`     | Compatible packing format identifiers (e.g., "auto_round:auto_gptq")                           |
| `bits`            | `list[int]`     | Supported bit-widths (2, 3, 4, 8, etc.)                                                        |
| `group_size`      | `list[int]` or `None` | Supported group sizes for quantization (or None for unrestricted)                         |
| `compute_dtype`   | `list[str]` or `None` | Supported compute data types (e.g., "float32", "bfloat16")                                |
| `data_type`       | `list[str]` or `None` | Weight data types (e.g., "int", "nv_fp", "mxfp")                                         |
| `priority`        | `int`           | Backend priority number for selection (higher is preferred)                                   |
| `checkers`        | `list[Any]`     | List of custom feature check functions                                                         |
| `alias`           | `list[str]` or `None` | Alternative backend names, facilitating flexible referencing                             |
| `requirements`    | `list[str]` or `None` | Required Python packages or libraries for backend functionality                             |
| `systems`         | `list[str]` or `None` | Target operating systems (e.g., "windows", "linux", "darwin")                              |

Sources: [auto_round/inference/backend.py:47-87]()

### Registered Backends

The `BackendInfos` dictionary aggregates all known backend entries. Each backend is registered with detailed capabilities and priority.

Some key backend examples include:

| Backend Name            | Priority | Supported Bits | Devices      | Requirements                  |
|------------------------|----------|----------------|--------------|-------------------------------|
| `gptqmodel:marlin`      | 6        | 4, 8           | cuda         | gptqmodel>=2.0               |
| `auto_gptq:exllamav2`   | 5        | 4              | cuda         | auto-gptq>=0.7.1             |
| `auto_awq:gemm`         | 5        | 4              | cuda         | autoawq                      |
| `auto_round:tritonv2`   | 2        | 2, 4, 8        | cuda, xpu    | triton>=2.0                  |
| `auto_round_kernel`     | 6        | 2, 4, 8        | cpu          | auto_round_kernel            |
| `ipex_gptq_cpu`         | 5        | 4              | cpu          | intel-extension-for-pytorch>=2.5 |
| `ipex_gptq`             | 5        | 4              | xpu          | intel-extension-for-pytorch>=2.5 |
| `hpu`                   | 5        | 4, 8           | hpu          | habana-torch-plugin         |

These entries guide how backends are selected and instantiated dynamically in inference.

Sources: [auto_round/inference/backend.py:195-614]()

---

## Backend Compatibility Checking

### Compatibility Validation Flow

When deciding whether a backend can support a quantized layer configuration, `check_compatible` conducts thorough validation against backend metadata.

```mermaid
flowchart TD
    Start["check_compatible(backend, device, config, packing_format, in_features, out_features)"] --> CheckPacking["Check packing_format in backend.packing_format"]
    CheckPacking -->|Not Compatible| Return_False["return False"]
    CheckPacking -->|Compatible| CheckSystem["Check OS compatibility if backend.systems specified"]
    
    CheckSystem -->|Incompatible| Return_False
    CheckSystem -->|Compatible| CheckScheme["Check config attributes against backend attrs"]
    
    CheckScheme --> CheckBits["config['bits'] in backend.bits?"]
    CheckBits -->|No| Return_False
    CheckBits -->|Yes| CheckGroupSize["config['group_size'] in backend.group_size?"]
    
    CheckGroupSize -->|No| Return_False
    CheckGroupSize -->|Yes| CheckSym["config['sym'] in backend.sym?"]
    
    CheckSym -->|No| Return_False
    CheckSym -->|Yes| CheckDataType["config['data_type'] in backend.data_type?"]
    
    CheckDataType -->|No| Return_False
    CheckDataType -->|Yes| CheckDevice["device in backend.device?"]
    
    CheckDevice -->|No| Return_False
    CheckDevice -->|Yes| RunCheckers["Run each checker in backend.checkers"]
    
    RunCheckers -->|Any Fail| Return_False
    RunCheckers -->|All Pass| CheckRequirements["If check_requirements==True, verify requirements"]
    
    CheckRequirements -->|Missing| Return_False
    CheckRequirements -->|Met| Return_True["return True"]
    
    style Start fill:#e1f5ff
    style Return_True fill:#e8f5e9
    style Return_False fill:#ffe1e1
```

This comprehensive procedure ensures that device compatibility, bit widths, symmetry modes, group sizes, data types, operating system restrictions, and any additional constraints (custom checkers) are satisfied before accepting a backend.

Sources: [auto_round/inference/backend.py:617-687]()

### Feature Checker Functions

Some backend compatibility depends on advanced constraints that basic attributes cannot express. Feature checkers are functions that examine specific quantization layer parameters such as input/output feature counts or CPU manufacturer. They are registered in backends' `checkers` list to add fine-grained validation logic.

Common checkers include:

```mermaid
graph LR
    subgraph "Feature Checkers"
        FC1["feature_multiply_checker_32
         (in_features % 32 == 0)"]
        FC2["exllamav2_feature_checker
         (in/out_features % 32 == 0
          and group_size checks)"]
        FC3["gptqmodel_marlin_feature_checker
         (out_features % 64 == 0 
          and group_size checks)"]
        FC4["ark_feature_checker
         (in_features % group_size == 0)"]
        FC5["intel_cpu_checker
         (CPU manufacturer=='intel')"]
    end
    
    subgraph "Backend Assignments"
        B1["auto_round:tritonv2"]
        B2["auto_gptq:exllamav2"]
        B3["gptqmodel:marlin"]
        B4["auto_round_kernel"]
        B5["ipex_gptq_cpu"]
    end
    
    FC1 --> B1
    FC2 --> B2
    FC3 --> B3
    FC4 --> B4
    FC5 --> B5
```

Example: The checker for ExLlamaV2 backend requires the input/output features to be multiples of 32 and validates group size constraints.

```python
# Defined at auto_round/inference/backend.py:169-172
exllamav2_feature_checker = functools.partial(
    feature_multiply_checker_group_size, in_feature_multiplier=32, out_feature_multiplier=32
)
```

Sources: [auto_round/inference/backend.py:121-180](), [auto_round/inference/backend.py:169-172]()

---

## Backend Selection Process

### Layer-Wise Backend Selection

The core function for choosing a backend for a given layer is `get_layer_backend`. It determines candidate backends (all known if `backend="auto"`), filters them for compatibility, checks package requirements, and then sorts by priority to pick the best backend. If no suitable backend is found, it attempts to find candidates omitted only due to missing package dependencies and suggests installation.

```mermaid
flowchart TD
    Start["get_layer_backend(device, backend, packing_format, config, in_features, out_features)"] --> DetermineBackends["Select candidate backends"]
    
    DetermineBackends -->|backend == 'auto'| AllBackends["backends = all keys in BackendInfos"]
    DetermineBackends -->|specific backend| FilterByName["filter by backend name or alias"]
    
    AllBackends --> IterateBackends["Check each candidate backend for compatibility"]
    FilterByName --> IterateBackends
    
    IterateBackends --> CompatibleCheck["check_compatible(...)"]
    CompatibleCheck -->|Yes| AddToSupported["add backend to supported list"]
    CompatibleCheck -->|No| ContinueIteration
    
    ContinueIteration --> IterateBackends
    AddToSupported --> MoreBackends{"More backends to check?"}
    MoreBackends -->|Yes| IterateBackends
    MoreBackends -->|No| SupportedEmptyCheck
    
    SupportedEmptyCheck{"supported_backends is empty?"} -->|Yes| TryWithoutReqCheck["check compatibility ignoring requirements"]
    TryWithoutReqCheck -->|found candidates| SuggestPackages
    TryWithoutReqCheck -->|none| ReturnEmpty
    
    SuggestPackages["process_requirement(...)"]
    SuggestPackages --> ReturnEmpty
    
    SupportedEmptyCheck -->|No| SortSupported["Sort supported_backends by priority desc"]
    SortSupported --> ReturnBest["return supported_backends[0]"]
    
    style Start fill:#e1f5ff
    style ReturnBest fill:#e8f5e9
    style ReturnEmpty fill:#ffe1e1
```

This method ensures that the inference system can dynamically adapt backend choice per layer and promotes backends with higher priority values for better performance and feature match.

Sources: [auto_round/inference/backend.py:959-1028]()

---

## Dynamic Backend Import

### QuantLinear Class Import

Backends provide specialized `QuantLinear` classes implementing the quantized linear layers suitable for their target hardware and quantization scheme. The `dynamic_import_inference_linear` function maps backend names to these classes by importing the required module dynamically.

| Backend Pattern          | QuantLinear Class                     | Module Path                                    |
|-------------------------|-------------------------------------|------------------------------------------------|
| `torch_fp8_static`       | `WeightFP8ActFP8StaticQuantLinear`  | `auto_round.experimental.qmodules`             |
| `torch_mxfp4`            | `MXFP4QuantLinear`                   | `auto_round.experimental.qmodules`             |
| `torch_nvfp4`            | `NVFP4QuantLinear`                   | `auto_round.experimental.qmodules`             |
| `auto_round_kernel`      | `QuantLinear`, `QuantLinearGPTQ`    | `auto_round_extension.ark.qlinear`             |
| `ipex_gptq`              | `QuantLinear`                       | `auto_round_extension.ipex.qlinear_ipex_gptq`  |
| `hpu`                   | `QuantLinear`                       | `auto_round_extension.hpu.qlinear_hpu`         |
| `gptqmodel:marlin`       | `MarlinQuantLinear`                  | `auto_round_extension.cuda.gptqmodel_marlin`   |
| `auto_round:tritonv2`    | `QuantLinear`                       | `auto_round_extension.triton.qlinear_tritonv2` |

Example snippet for loading Marlin backend quant linear layer:

```python
if backend.startswith("gptqmodel:marlin"):
    module = import_module("auto_round_extension.cuda.gptqmodel_marlin")
    quant_linear = module.MarlinQuantLinear
```

The function raises `ValueError` if the backend name is unknown or unsupported.

Sources: [auto_round/inference/backend.py:690-906]() ; also see `auto_round/experimental/qmodules/__init__.py:16-25`()

---

## Backend Post-Initialization

After replacing model layers with backend-specific quantized counterparts, `post_init` is called to perform any backend-specific final initialization tasks needed for correctness or performance enhancements. This can include converting internal formats, loading JIT kernels, or repacking model parameters.

```mermaid
flowchart TD
    Start["post_init(model, used_backends)"] --> AnalyzeBackends["Check which backends used"]

    AnalyzeBackends --> CheckAutoGPTQ{"Any backend starts with 'auto_gptq'?"}
    CheckAutoGPTQ -->|Yes| SetAutoGPTQFlag["need_autogptq_init = True"]
    CheckAutoGPTQ -->|No| CheckGPTQModel

    SetAutoGPTQFlag --> CheckExllama{"Is 'auto_gptq:exllamav2' used?"}
    CheckExllama -->|Yes| SetExllamaFlag["used_gptq_exllamav2 = True"]
    CheckExllama -->|No| CheckGPTQModel

    CheckGPTQModel{"Any backend starts with 'gptqmodel'?"}
    CheckGPTQModel -->|Yes| SetGPTQModelFlag["need_gptqmodel_init = True"]
    CheckGPTQModel -->|No| CheckIPEXARK

    SetGPTQModelFlag --> CheckIPEXARK

    CheckIPEXARK{"Any backend starts with 'ipex' or 'auto_round_kernel'?"}
    CheckIPEXARK -->|Yes| SetIPEXFlag["need_ipex_init = True"]
    CheckIPEXARK -->|No| RunInits

    SetIPEXFlag --> RunInits

    RunInits["Run backend-specific initializations"]
    RunInits --> InitAutoGPTQ{"need_autogptq_init?"}
    InitAutoGPTQ -->|Yes| CallAutoGPTQInit["autogptq_post_init(model, ... )"]
    InitAutoGPTQ -->|No| InitGPTQModel

    CallAutoGPTQInit --> InitGPTQModel

    InitGPTQModel{"need_gptqmodel_init?"}
    InitGPTQModel -->|Yes| CallGPTQModelInit["hf_gptqmodel_post_init(model, ... )"]
    InitGPTQModel -->|No| InitIPEX

    CallGPTQModelInit --> InitIPEX

    InitIPEX{"need_ipex_init?"}
    InitIPEX -->|Yes| RepackLayers["for every layer: layer.post_init()"]
    InitIPEX -->|No| End

    RepackLayers --> End["End"]
    
    style Start fill:#e1f5ff
    style End fill:#e8f5e9
```

This sequence ensures that libraries like `autogptq`, `gptqmodel`, and `ipex` get proper initialization hooks called for model layers replaced by their backends.

Sources: [auto_round/inference/convert_model.py:472-563]()

---

## Automatic Backend Recommendation

If a user specifies `backend="auto"` and none of the registered backends are immediately compatible (commonly due to missing required Python packages), the system performs a secondary check ignoring the requirement flags. If it finds better backends that are only blocked by missing dependencies, it prints informative instructions to install those dependencies.

Example execution snippet for requirement installation hint:

```python
logger.info(f"Better backend is found, please install all the following requirements to enable it.")
for req in requirements:
    logger.info(f"pip install \"{req}\"")
```

This feature assists users in unlocking higher-performance backends by guiding them to install missing libraries.

Sources: [auto_round/inference/backend.py:1008-1020](), [auto_round/inference/backend.py:1081-1138]()

---

# Summary Diagram: Natural Language to Backend Code Entities

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NLBackend["Backend System"]
        NLRegistry["Backend Registry"]
        NLCompat["Compatibility Checking"]
        NLPriority["Priority Scores"]
        NLSelection["Automatic Selection"]
    end
    
    subgraph "Code Entities"
        CodeBackendInfo["BackendInfo Dataclass\n(auto_round/inference/backend.py)"]
        CodeBackendInfos["BackendInfos Dict\n(auto_round/inference/backend.py)"]
        CodeCheckCompatible["check_compatible()\n(auto_round/inference/backend.py)"]
        CodeFeatureCheckers["Feature Checkers (e.g. exllamav2_feature_checker)\n(auto_round/inference/backend.py)"]
        CodeGetLayerBackend["get_layer_backend()\n(auto_round/inference/backend.py)"]
        CodeDynImport["dynamic_import_inference_linear()\n(auto_round/inference/backend.py)"]
        CodePostInit["post_init()\n(auto_round/inference/convert_model.py)"]
    end
    
    NLBackend --> CodeBackendInfo
    NLRegistry --> CodeBackendInfos
    NLCompat --> CodeCheckCompatible
    NLCompat --> CodeFeatureCheckers
    NLPriority --> CodeGetLayerBackend
    NLSelection --> CodeGetLayerBackend
    NLSelection --> CodeDynImport
    NLSelection --> CodePostInit
```

---

# Backend Selection System Architecture

```mermaid
flowchart TD
    UserRequest["User requests model inference"]

    ModelLoad["Load and convert model layers"]
    BackendSelect["Per-layer backend selection\n(get_layer_backend)"]
    BackendImport["Dynamic import of backend\nQuantLinear class"]
    LayerReplace["Replace original layer with backend layer"]
    BackendPostInit["Run backend post-initialization\n(post_init function)"]
    Inference["Run inference with quantized model"]

    UserRequest --> ModelLoad --> BackendSelect
    BackendSelect --> BackendImport --> LayerReplace --> BackendPostInit --> Inference
```

---

# References

- `auto_round/inference/backend.py:40-167,195-1028,1080-1138`
- `auto_round/inference/convert_model.py:472-563`
- `auto_round/experimental/qmodules/__init__.py:16-25`
- `test/unit/test_cuda/backends/test_triton_backend.py` (for integration validation)
- `test/unit/test_cuda/backends/test_marlin_backend.py` (for Marlin backend)
- `test/unit/test_cuda/backends/test_exllamav2_backend.py` (for ExLlamaV2 backend)

Sources: The above files and line ranges.

---

# Page: Model Loading and Conversion

# Model Loading and Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/inference/backend.py](auto_round/inference/backend.py)
- [auto_round/inference/convert_model.py](auto_round/inference/convert_model.py)
- [auto_round/utils/__init__.py](auto_round/utils/__init__.py)
- [auto_round/utils/missing_tensors.py](auto_round/utils/missing_tensors.py)
- [auto_round/utils/weight_handler.py](auto_round/utils/weight_handler.py)
- [docs/step_by_step.md](docs/step_by_step.md)
- [docs/step_by_step_CN.md](docs/step_by_step_CN.md)
- [test/unit/common/utils/test_missing_tensors.py](test/unit/common/utils/test_missing_tensors.py)
- [test/unit/test_cpu/export/test_qlinear_pack_clamp.py](test/unit/test_cpu/export/test_qlinear_pack_clamp.py)

</details>



This page describes the workflow for loading quantized models and converting them for inference by replacing standard `nn.Linear` layers with quantized `QuantLinear` layers. This process happens when loading a saved quantized model using transformers' `AutoModel.from_pretrained()` or explicitly via the `convert_hf_model` function.

For information about backend selection logic, see [Backend Selection](#10.1). For hardware-specific optimizations and device mapping, see [Hardware Compatibility](#10.3).

## Purpose and Scope

The model loading and conversion system handles:

- Extracting quantization configurations from saved model metadata.
- Determining appropriate backends and packing formats based on device and model type.
- Dynamically importing the correct `QuantLinear` class implementations.
- Replacing linear layers with their quantized equivalents.
- Performing backend-specific post-initialization steps, such as weight repacking.
- Applying special handling for MoE models (fused/unfused), multimodal architectures, and missing tensors (e.g., MTP layers).

This process transforms a standard HuggingFace model with quantization metadata into an inference-ready model with optimized quantized kernels.

Sources: [auto_round/inference/convert_model.py:565-637](), [auto_round/utils/missing_tensors.py:15-38]()

## Conversion Workflow Overview

The model conversion follows this high-level sequence:

```mermaid
flowchart TB
    Load["Load Model<br/>AutoModel.from_pretrained()"]
    Extract["Extract Config<br/>get_layer_config()"]
    Determine["Determine Format<br/>& Backend"]
    Preprocess["Preprocess Model<br/>update_module()"]
    Replace["Replace Layers<br/>_replace_by_quant_layers()"]
    PostInit["Post-Initialize<br/>post_init()"]
    Ready["Inference Ready Model"]
    
    Load --> Extract
    Extract --> Determine
    Determine --> Preprocess
    Preprocess --> Replace
    Replace --> PostInit
    PostInit --> Ready
    
    Extract -->|"quantization_config"| LayerConfigs["layer_configs dict<br/>{layer_name: QuantizationScheme}"]
    Determine -->|"backend, packing_format"| Replace
    Replace -->|"used_backends list"| PostInit
```

The `convert_hf_model` function [auto_round/inference/convert_model.py:565-637]() orchestrates the entire conversion:

1. Extracts `quantization_config` from `model.config.quantization_config` [auto_round/inference/convert_model.py:576-580]().
2. Determines `backend` (e.g., "auto", "marlin", "ark") and `packing_format` (e.g., "auto_round:auto_gptq") [auto_round/inference/convert_model.py:581-583]().
3. Preprocesses the model with `update_module` [auto_round/special_model_handler.py:37-37]() to apply MoE fusion or custom replacements like `llama4` or `deepseek_v2` [auto_round/modeling/fused_moe/replace_modules.py:33-45]().
4. Builds layer-wise configurations via `get_layer_config` [auto_round/inference/convert_model.py:598-600]().
5. Replaces layers using `_replace_by_quant_layers` [auto_round/inference/convert_model.py:615-620]().
6. Performs post-initialization with `post_init` [auto_round/inference/convert_model.py:623-623]().

Sources: [auto_round/inference/convert_model.py:565-637](), [auto_round/special_model_handler.py:36-69](), [auto_round/modeling/fused_moe/replace_modules.py:33-45]()

## Configuration Extraction

### Layer Configuration Discovery

The `get_layer_config` function constructs a mapping from each quantizable layer name to its corresponding `QuantizationScheme` configuration, applying global defaults, regex-based dynamic rules, extra per-layer overrides, and skipping layers as needed.

```mermaid
flowchart LR
    subgraph Inputs
        QC["quantization_config<br/>bits, group_size, sym, etc."]
        Model["model<br/>torch.nn.Module"]
    end
    
    subgraph "Layer Discovery"
        Blocks["Determine Quantizable Blocks<br/>quant_block_list"]
        Filter["Filter Layers<br/>check_start_with_block_name()"]
        Names["layer_names list"]
    end
    
    subgraph "Config Resolution"
        Extra["extra_config dict<br/>regex + per-layer overrides"]
        Expand["_expand_regex_config()"]
        Skip["skip_not_convert_modules()"]
        Merge["Merge Configurations"]
    end
    
    subgraph Output
        Final["layer_configs dict<br/>{name: QuantizationScheme}"]
    end
    
    QC --> Blocks
    Model --> Blocks
    Blocks --> Filter
    Filter --> Names
    
    QC --> Extra
    Names --> Expand
    Extra --> Expand
    Expand --> Skip
    Skip --> Merge
    Names --> Merge
    
    Merge --> Final
```

The priority order for configuration application:

1. **Defaults:** Base bits, group size, symmetry, and activation bits are extracted from `quantization_config.bits`, `quantization_config.group_size`, `quantization_config.sym`, and `quantization_config.act_bits` [auto_round/inference/convert_model.py:255-263]().
2. **Dynamic regex rules:** For AutoGPTQ dynamic configuration (`quantization_config.dynamic`), regex patterns map layers to schemes [auto_round/inference/convert_model.py:270-273]().
3. **Extra config:** AutoRound's extended per-layer regex overrides (`quantization_config.extra_config`) are expanded and incorporated [auto_round/inference/convert_model.py:276-281]().
4. **Skip modules:** Layers present in `quantization_config.modules_to_not_convert` are marked to be kept at full precision or 16-bit [auto_round/inference/convert_model.py:64-74]().

This resulting dictionary guides which layers are quantized with which parameters during conversion.

Sources: [auto_round/inference/convert_model.py:178-297]()

## Layer Replacement Workflow

### Layer Discovery and Filtering

The function `_replace_by_quant_layers` [auto_round/inference/convert_model.py:306-369]() performs the core replacement of model linear layers with quantized counterparts:

```mermaid
flowchart TB
    Start["For each layer_name in layer_configs"]
    CheckQuant["check_to_quantized(config)<br/>bits < 16?"]
    GetLayer["get_module(module, layer_name)"]
    GetFeatures["_get_layer_features(layer)<br/>in_features, out_features"]
    
    subgraph "Backend Selection"
        Cache["Check backend_cache"]
        SelectBackend["get_layer_backend()<br/>device, backend, packing_format,<br/>config, in/out features"]
        StoreCache["Store in backend_cache"]
    end
    
    DynamicImport["dynamic_import_inference_linear()<br/>backend, config"]
    CreateLayer["_create_quant_layer()<br/>layer, backend, config, features"]
    ReplaceLayer["set_module(module, layer_name, new_layer)"]
    
    Start --> CheckQuant
    CheckQuant -->|"No: skip"| Start
    CheckQuant -->|"Yes: quantize"| GetLayer
    GetLayer --> GetFeatures
    GetFeatures --> Cache
    Cache -->|"Miss"| SelectBackend
    SelectBackend --> StoreCache
    Cache -->|"Hit"| DynamicImport
    StoreCache --> DynamicImport
    DynamicImport --> CreateLayer
    CreateLayer --> ReplaceLayer
    ReplaceLayer --> Start
```

Key details:

- Only layers with configured bitwidth less than 16 are replaced.
- The backend for the layer is determined by `get_layer_backend`, considering device, backend choice, packing format, config scheme, and layer dimensions.
- The backend selection is cached for performance, keyed by scheme parameters plus in/out features [auto_round/inference/convert_model.py:339-342]().
- The appropriate `QuantLinear` class is dynamically imported for the backend.
- The new quantized layer replaces the original using `set_module`.

This loop transforms eligible linear layers into quantized layers with backend-appropriate implementations.

Sources: [auto_round/inference/convert_model.py:306-369]()

## Dynamic QuantLinear Import

### Import Decision Tree

The `dynamic_import_inference_linear` function [auto_round/inference/backend.py:690-796]() selects the appropriate `QuantLinear` class implementation based on the backend string and quantization scheme.

```mermaid
flowchart TD
    Start["dynamic_import_inference_linear(backend, config)"]
    
    FP8Check{"'torch_fp8_static'<br/>in backend?"}
    MXFP8Check{"'torch_mxfp8'<br/>in backend?"}
    MXFP4Check{"'torch_mxfp4'<br/>in backend?"}
    NVFP4Check{"'torch_nvfp4'<br/>in backend?"}
    ARKCheck{"'auto_round_kernel'<br/>or 'ark' in backend?"}
    IPEXGPTQCheck{"'ipex_gptq'<br/>in backend?"}
    HPUCheck{"'hpu'<br/>in backend?"}
    GPTQCheck{"'gptq'<br/>in backend?"}
    
    FP8Class["WeightFP8ActFP8StaticQuantLinear"]
    MXFP8Class["MXFP8QuantLinear"]
    MXFP4Class["MXFP4QuantLinear"]
    NVFP4Class["NVFP4QuantLinear"]
    ARKClass["ark.qlinear.QuantLinear<br/>QuantLinearGPTQ<br/>QuantLinearAWQ"]
    IPEXGPTQClass["qlinear_ipex_gptq.QuantLinear"]
    HPUClass["qlinear_hpu.QuantLinear"]
    GPTQCheckClass["get_autogptq_infer_linear()"]
    
    Start --> FP8Check
    FP8Check -->|Yes| FP8Class
    FP8Check -->|No| MXFP8Check
    MXFP8Check -->|Yes| MXFP8Class
    MXFP8Check -->|No| MXFP4Check
    MXFP4Check -->|Yes| MXFP4Class
    MXFP4Check -->|No| NVFP4Check
    NVFP4Check -->|Yes| NVFP4Class
    NVFP4Check -->|No| ARKCheck
    ARKCheck -->|Yes| ARKClass
    ARKCheck -->|No| IPEXGPTQCheck
    IPEXGPTQCheck -->|Yes| IPEXGPTQClass
    IPEXGPTQCheck -->|No| HPUCheck
    HPUCheck -->|Yes| HPUClass
    HPUCheck -->|No| GPTQCheck
    GPTQCheck -->|Yes| GPTQCheckClass
```

### Backend-Specific Details

| Backend Pattern         | Module Path                          | Class Name                      | Notes                                                                                      |
|------------------------|------------------------------------|--------------------------------|--------------------------------------------------------------------------------------------|
| `ark` or `auto_round_kernel` | `auto_round_extension.ark.qlinear` | `QuantLinear`, `QuantLinearGPTQ`, `QuantLinearAWQ` | CPU and XPU optimized kernels using ARK backend [auto_round/inference/backend.py:706-719]() |
| `torch_mxfp4`           | `auto_round.experimental.qmodules.mx` | `MXFP4QuantLinear`             | Experimental MXFP4 backend [auto_round/experimental/qmodules/mx.py:17-17]()                |
| `torch_nvfp4`           | `auto_round.experimental.qmodules.nvfp4` | `NVFP4QuantLinear`             | Experimental NVFP4 backend [auto_round/experimental/qmodules/nvfp4.py:23-23]()              |
| `torch_fp8_static`       | `auto_round.experimental.qmodules`  | `WeightFP8ActFP8StaticQuantLinear` | FP8 quantization static kernel                                                              |
| `ipex_gptq`              | `auto_round_extension.hpu.qlinear_hpu` | `QuantLinear`                  | Habana HPU support [auto_round/inference/backend.py:734-742]()                             |
| `hpu`                    | `auto_round_extension.hpu.qlinear_hpu` | `QuantLinear`                  | Habana HPU support                                                                          |
| `gptq`                   | Transformers autogptq               | Various                        | Uses transformers GPTQ's inference layers                                                 |

Sources: [auto_round/inference/backend.py:690-796](), [auto_round/experimental/qmodules/__init__.py:16-25]()

## QuantLinear Layer Creation

The `_create_quant_layer` function [auto_round/inference/convert_model.py:393-443]() initializes the quantized linear layers:

- For experimental floating-point backends like MXFP4, MXFP8, NVFP4, and FP8, it calls `from_original` class methods, which build quantized layers directly from full-precision originals [auto_round/inference/convert_model.py:438-440]().
- For standard AutoRound quantizers (e.g., "auto_round:auto_gptq"), the layer buffer attributes like `weight_packed`, `weight_scale`, and optional `bias` are manually initialized [auto_round/export/export_to_autoround/qlinear_fp.py:61-137]().

This function ensures the new quantized layer mimics the numerical properties and dimensions of the original.

Sources: [auto_round/inference/convert_model.py:393-443](), [auto_round/export/export_to_autoround/qlinear_fp.py:61-137]()

## Post-Initialization

After replacing all layers, a backend-specific post-initialization is triggered by the `post_init` function [auto_round/inference/convert_model.py:472-563]() to finalize the model for inference:

1. **AutoGPTQ backends:** Call `autogptq_post_init(model, use_act_order=False)` for final setup [auto_round/inference/convert_model.py:500-503]().
2. **GPTQModel backends:** Call `hf_gptqmodel_post_init(model, use_act_order=False)` which may perform activation order adjustments and weight repacking [auto_round/inference/convert_model.py:505-530]().
3. **IPEX/ARK backends:** Iterate model layers and invoke `layer.post_init()` explicitly to repack weights or recalculate quantization parameters [auto_round/inference/convert_model.py:532-541]().
4. **Data type enforcement:** After post-initialization, ensure the model is cast to a compute dtype (e.g., `float16`, `bfloat16`, or `float32`) supported by all active backends to avoid type mismatch issues [auto_round/inference/convert_model.py:547-562]().

This step is critical to ensure compatibility with backend kernels and stable, efficient inference.

Sources: [auto_round/inference/convert_model.py:472-563]()

## Special Model Handling

### Mixture of Experts (MoE) Layer Handling and Unfusing

Large models with Mixture of Experts layers need special processing to enable quantization of individual expert layers:

- **Unfusing 3D Expert Weights to Linear Layers:** The function `prepare_model_for_moe_quantization` [auto_round/modeling/fused_moe/moe_experts_interface.py:84-84]() uses a linear-loop implementation that replaces fused expert weights (in 3D tensors) with sets of independent `nn.Linear` modules, enabling quantization and tuning per expert [auto_round/modeling/fused_moe/moe_experts_interface.py:173-178]().

- **Replacement Modules for Weight Materialization:** Models like `Qwen3VLMoe` and `Qwen3Omni` define `ReplacementModuleBase` subclasses that materialize weights from meta-device placeholders dynamically during loading or quantization [auto_round/modeling/fused_moe/qwen3_vl_moe.py:36-36](), [auto_round/modeling/fused_moe/qwen3_omni.py:24-24](), [auto_round/modeling/fused_moe/replace_modules.py:173-173]().

- Custom patching in `update_module` applies these replacements conditionally during conversion to support fused/unfused MoE model variants [auto_round/special_model_handler.py:36-69]().

### Missing Tensor Recovery

When HuggingFace `transformers` saves a model checkpoint with `save_pretrained`, auxiliary parameters (not part of the standard forward graph) can be omitted. This is especially true for MTP (Multi-Token Prediction) layers, which are stored in original checkpoints but missing in saved outputs.

The utility `copy_missing_tensors_from_source` [auto_round/utils/missing_tensors.py:67-82]():

- Compares the source checkpoint tensor names and saved output tensors by layer parents.
- Detects tensors present in the original but missing in the saved checkpoint output.
- Copies these missing tensors into the saved output directory.
- Optionally dequantizes FP8 weights to BF16 and re-quantizes them with RTN into the target packing format (e.g., AutoRound format).

This ensures that auxiliary weights required for full inference fidelity are preserved.

Sources: [auto_round/modeling/fused_moe/moe_experts_interface.py:15-32](), [auto_round/modeling/fused_moe/replace_modules.py:33-45](), [auto_round/utils/missing_tensors.py:15-38]()

---

This page completes the detailed explanation of the `convert_hf_model` workflow, the quantized layer replacements, dynamic import of `QuantLinear`, missing tensor handling, backend-dependent post-initialization, and special treatment for MoE and auxiliary parameters to produce inference-ready quantized models.

# End of Section 10.2

Sources:  
- [auto_round/inference/convert_model.py:178-297,306-369,393-443,472-563,565-637]()  
- [auto_round/inference/backend.py:690-796]()  
- [auto_round/utils/missing_tensors.py:15-38,57-130]()  
- [auto_round/special_model_handler.py:36-69]()  
- [auto_round/modeling/fused_moe/moe_experts_interface.py:15-32,84-84,173-178]()  
- [auto_round/modeling/fused_moe/replace_modules.py:33-45,173-173]()  
- [auto_round/export/export_to_autoround/qlinear_fp.py:61-137]()  
- [auto_round/experimental/qmodules/__init__.py:16-25]()

---

# Page: Hardware Compatibility

# Hardware Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/experimental/qmodules/fp4_utils.py](auto_round/experimental/qmodules/fp4_utils.py)
- [auto_round/modeling/__init__.py](auto_round/modeling/__init__.py)
- [auto_round/modeling/finegrained_fp8_patch.py](auto_round/modeling/finegrained_fp8_patch.py)
- [auto_round/modeling/finegrained_fp8_patch_v4.py](auto_round/modeling/finegrained_fp8_patch_v4.py)
- [auto_round/modeling/fp8_quant.py](auto_round/modeling/fp8_quant.py)
- [auto_round/modeling/hpu_patch.py](auto_round/modeling/hpu_patch.py)
- [auto_round/utils/distributed.py](auto_round/utils/distributed.py)
- [auto_round_extension/triton/__init__.py](auto_round_extension/triton/__init__.py)
- [auto_round_extension/triton/qlinear_tritonv2.py](auto_round_extension/triton/qlinear_tritonv2.py)
- [auto_round_extension/triton/qlinear_tritonv2_zp.py](auto_round_extension/triton/qlinear_tritonv2_zp.py)
- [auto_round_extension/triton/triton_utils/__init__.py](auto_round_extension/triton/triton_utils/__init__.py)
- [auto_round_extension/triton/triton_utils/custom_autotune.py](auto_round_extension/triton/triton_utils/custom_autotune.py)
- [auto_round_extension/triton/triton_utils/dequant.py](auto_round_extension/triton/triton_utils/dequant.py)
- [auto_round_extension/triton/triton_utils/kernels.py](auto_round_extension/triton/triton_utils/kernels.py)
- [auto_round_extension/triton/triton_utils/mixin.py](auto_round_extension/triton/triton_utils/mixin.py)
- [auto_round_extension/triton/triton_utils_zp/custom_autotune.py](auto_round_extension/triton/triton_utils_zp/custom_autotune.py)
- [auto_round_extension/triton/triton_utils_zp/dequant.py](auto_round_extension/triton/triton_utils_zp/dequant.py)
- [auto_round_extension/triton/triton_utils_zp/kernels.py](auto_round_extension/triton/triton_utils_zp/kernels.py)
- [test/unit/common/utils/test_hpu_patch.py](test/unit/common/utils/test_hpu_patch.py)

</details>



This page describes the device-specific backends provided by AutoRound for quantization and inference, including CPU, CUDA, Intel XPU, and Habana HPU support. It details the optimized kernel implementations, device management strategies, and multi-GPU capabilities tailored to the supported hardware platforms.

---

## Device-Specific Backends

AutoRound implements separate backends and optimized kernels for different hardware platforms to leverage the unique capabilities of each. These backends ensure efficient inference and quantization on CPUs, NVIDIA CUDA GPUs, Intel XPU devices, and Habana HPU accelerators.

### Supported Backends Overview

| Device       | Backend Names / Implementations                               | Notes                                       |
|--------------|---------------------------------------------------------------|---------------------------------------------|
| **CPU**      | ARK CPU (Intel Xeon), ipex_gptq, ipex_awq, Torch, MXFP, NVFP, FP8  | Efficient packing and quantized kernels      |
| **CUDA GPU** | marlin, exllamav2, tritonv2 (2nd generation Triton kernels), awq:gemm, Torch, MXFP, NVFP, FP8 | Includes Triton-accelerated kernels for fast dequant and matmul |
| **Intel XPU**| ARK XPU, ipex_gptq, ipex_awq, tritonv2, Torch, MXFP, FP8      | Specialized support for Intel Data Center GPUs |
| **Habana HPU** | hpu, hpu_zp, finegrained_fp8 patch                        | Patches for HPU FP8 integration              |

**Sources:**  
- [auto_round/utils/device_manager.py:34-42]()  
- [auto_round/utils/device.py:198-199]()  
- [auto_round/modeling/hpu_patch.py:7-74]()  
- [auto_round_extension/ark/README.md:1-64]()

---

## Optimized Kernel Implementations

### Triton-based quantized linear layers (Triton v2)

AutoRound leverages Triton kernels for efficient quantized linear layers on CUDA and Intel XPU devices. The core components include:

- **Dequantization kernel** (`dequant_kernel_248`, `dequant248_core` in `auto_round_extension/triton/triton_utils/dequant.py` and `auto_round_extension/triton/triton_utils_zp/dequant.py`):  
  Uses Triton JIT-compiled kernels to unpack quantized weights with scales and zero-points efficiently.

- **QuantLinearFunction**:  
  A PyTorch `autograd.Function` that wraps quantized matmul operations using the dequantization kernel. Supports forward computation and backward gradient propagation using the dequantized weights.

- **QuantLinear module** (`auto_round_extension/triton/qlinear_tritonv2.py` and `qlinear_tritonv2_zp.py`):  
  Wraps the quantized parameters and invokes the Triton kernels for inference. Supports 2-, 4-, and 8-bit weights with specific packing schemes ensuring alignment with kernel requirements (e.g., infeatures and outfeatures divisible by 32).

**Data Flow in Triton QuantLinear:**

```mermaid
flowchart LR
    InputTensor["Input Tensor (FP16/FP32)"]
    QuantWeights["Packed Quantized Weights (qweight, qzeros, scales, g_idx)"]
    TritonKernel["Triton dequant kernel\n(dequant_kernel_248)"]
    MatMul["Matrix Multiply (input @ dequantized weights)"]
    Output["Output Tensor"]

    InputTensor --> MatMul
    QuantWeights --> TritonKernel
    TritonKernel --> MatMul
    MatMul --> Output
```

**Sources:**  
- [auto_round_extension/triton/triton_utils/dequant.py:44-186]()  
- [auto_round_extension/triton/triton_utils_zp/dequant.py:44-186]()  
- [auto_round_extension/triton/qlinear_tritonv2.py:54-181]()  
- [auto_round_extension/triton/qlinear_tritonv2_zp.py:50-186]()

---

### Habana HPU Support and Patching

Habana Gaudi HPU support is enabled with specific patches to allow AutoRound to leverage fine-grained FP8 quantization seamlessly with the HuggingFace Transformers ecosystem.

- The module `auto_round.modeling.hpu_patch` patches `transformers.integrations.finegrained_fp8` in-place with a set of replacements implementing HPU-compatible behavior [auto_round/modeling/hpu_patch.py:7-74]().  
- This patch is automatically applied on import if the device is detected as an HPU via the utility function `is_hpex_available()` [auto_round/modeling/hpu_patch.py:12-13]().  
- It also patches `torch.linalg.solve_triangular` to provide a runtime-probed FP32 fallback for device/dtype pairs lacking native triangular solve kernels, which is important on HPU devices [auto_round/modeling/hpu_patch.py:76-123]().  

**Patch Workflow:**

```mermaid
flowchart LR
    DetectHPU["Detect HPU via is_hpex_available()"]
    PatchFP8["Import & patch\ntransformers.integrations.finegrained_fp8"]
    PatchSolveTriangular["Patch torch.linalg.solve_triangular"]
    TransformersModule["transformers.integrations.finegrained_fp8\n(upstream module)"]
    AutoRoundPatchModule["auto_round.modeling.finegrained_fp8_patch\n(or v4 variant)"]

    DetectHPU -->|True| PatchFP8
    PatchFP8 --> TransformersModule
    AutoRoundPatchModule --> PatchFP8
    DetectHPU -->|True| PatchSolveTriangular
```

**Notes:**

- The patch avoids wholesale replacement to retain all upstream symbols and avoid import errors in newer Transformers versions.  
- Without HPU detection, the patch is a no-op, preserving normal operation.  
- HPU supports both lazy and compile modes controlled via environment variables (`PT_HPU_LAZY_MODE`) [auto_round/utils/device.py:73-80]().

**Sources:**  
- [auto_round/modeling/hpu_patch.py:7-74]()  
- [auto_round/modeling/__init__.py:15-20]()  
- [auto_round/utils/device.py:73-80]()  
- [test/unit/common/utils/test_hpu_patch.py:9-164]()

---

### Intel XPU Support and Workarounds

Intel XPU devices (Data Center GPUs) are supported primarily via ARK kernels and Triton backends:

- ARK kernels provide optimizations for MoE Grouped GEMM, SageAttention (SDPA), and rescale operators tailored for XPU [auto_round_extension/ark/README.md:5-50]().  
- XPU device support is integrated via Intel Extension for PyTorch (IPEX).  
- Known XPU issues, such as SDPA memory blow-ups, are handled by dropping `attn_mask` in computations as a workaround [auto_round/utils/device.py:199-218]().  

**Sources:**  
- [auto_round/utils/device.py:199-218]()  
- [auto_round_extension/ark/README.md:5-50]()

---

### CPU Backend and Packing

For CPU quantization and inference, AutoRound supports ARK kernels optimized for Intel architectures and also provides optional Numba and TBB accelerated weight packing:

- Numba + TBB boosts weight packing efficiency for CPUs supporting these frameworks.  
- CPU backends implement quantized GEMM kernels supporting INT1-INT8 and FP8 formats.  
- CPU backend has limited multi-GPU support.  
- Supports torch.compile for performance acceleration on CPUs [auto_round/utils/device.py:112-133, 175-185]().  

**Sources:**  
- [auto_round/utils/device.py:112-133]()  
- [auto_round/utils/device.py:175-185]()  
- [auto_round_extension/ark/README.md:5-50]()

---

## Multi-GPU Support and Distributed Training

AutoRound supports multi-GPU environments through the `accelerate` library for device mapping and dispatching. The distributed training utilities adapt based on GPU count per rank:

- **Single GPU per rank:** Wrap the model block with `DistributedDataParallel (DDP)`. Gradient synchronization during backward pass is automatic.  
- **Multi-GPU per rank (sharded model):** Unable to use DDP wrapping due to sharding; a manual `all_reduce` (average) is performed on gradients before optimizer steps.  
- **Non-distributed or CPU-only:** No synchronization needed.

### Setup Distributed Data Parallel (DDP) Helper

The helper function `setup_ddp_if_needed_` manages the above logic for wrapping or synchronizing gradients [auto_round/utils/distributed.py:30-101]().

```mermaid
flowchart TD
    Start["Call setup_ddp_if_needed_()"]
    CheckDistributed{"Is Distributed?"}
    CheckNumGPUs{"Num GPUs per rank == 1?"}

    WrapDDP["Wrap model block with DDP"]
    UseManualSync["Use manual all_reduce sync function"]
    NoSync["Return block with no-op sync"]

    Start --> CheckDistributed
    CheckDistributed -->|No| NoSync
    CheckDistributed -->|Yes| CheckNumGPUs
    CheckNumGPUs -->|Yes| WrapDDP
    CheckNumGPUs -->|No| UseManualSync
```

**Sources:**  
- [auto_round/utils/distributed.py:30-101]()  
- [auto_round/utils/device.py:29-32]()  
- [auto_round/compressors/base.py:165-185]()

---

## Device Map and Context-Aware Device Management

During the compression lifecycle, AutoRound uses contextual device management:

- `BaseOrchestrator` (inherited by all compressors) manages device contexts via `ModelContext` and `CompressContext`.  
- Layers or blocks are moved explicitly to target devices at block-boundaries to avoid cross-device communication during tuning, using the dispatching coordinated by `device_manager`.  

**Sources:**  
- [auto_round/compressors/base.py:165-185]()  
- [auto_round/utils/device.py:29-32]()

---

## Compile Mode Support

AutoRound supports `torch.compile` on all major backends to reduce Python overhead and accelerate quantization workflows.

- The generic `compile_func` utility delegates to device-specific compilation functions via the device singleton obtained from `get_ar_device(device)` [auto_round/utils/device.py:112-123]().  
- A helper `_bump_dynamo_cache_limit()` raises the cache size limit for TorchDynamo to avoid fallback recompilation or cache eviction issues during tuning [auto_round/utils/device.py:83-110]().  

| Function             | Device(s)                          | Implementation detail               |
|----------------------|----------------------------------|-----------------------------------|
| `compile_func`        | CPU, CUDA, XPU, HPU              | Device-specific dispatch           |
| `_bump_dynamo_cache_limit` | All supported devices        | Raise `cache_size_limit` to 65536 |

**Sources:**  
- [auto_round/utils/device.py:112-123]()  
- [auto_round/utils/device.py:83-110]()

---

# System Association Diagrams: Natural Language to Code Entities

### Diagram 1: Hardware Platforms and Device-Specific Backend Code Entities

```mermaid
graph TB
    CPU["Intel/AMD CPU"]
    CUDA["CUDA GPU (NVIDIA)"]
    XPU["Intel XPU"]
    HPU["Habana HPU"]

    ARK_CPU["ARK CPU Kernels\n(auto_round_extension/ark)"]
    IPEX_GPTQ["IPEX GPTQ, AWQ\n(auto_round_extension/ark, utils/device.py)"]
    TRITON_V2["Triton v2 Kernels\n(auto_round_extension/triton/qlinear_tritonv2.py)"]
    TRITON_ZP["Triton v2 Zero-Point Kernels\n(auto_round_extension/triton/qlinear_tritonv2_zp.py)"]
    FP8_PATCH["HPU FP8 Patch\n(auto_round/modeling/hpu_patch.py)"]
    HPU_LAZY["HPU Lazy/Compile Mode\n(auto_round/utils/device.py)"]

    CPU --> ARK_CPU
    CPU --> IPEX_GPTQ
    CUDA --> TRITON_V2
    CUDA --> TRITON_ZP
    XPU --> ARK_CPU
    XPU --> IPEX_GPTQ
    XPU --> TRITON_V2
    HPU --> FP8_PATCH
    HPU --> HPU_LAZY
```

---

### Diagram 2: Multi-GPU / Distributed Training Coordination

```mermaid
flowchart TD
    User["User's Model Block"]
    setupDDP["setup_ddp_if_needed_(ar, block, device_list)"]
    IsDistributed{"Is torch.distributed initialized?"}
    SingleGPU{"Single GPU per rank?"}
    WrapDDP["Wrap block in torch.nn.parallel.DistributedDataParallel"]
    ManualSync["Manual gradient all_reduce synchronization function"]
    NoSync["No sync needed (non-distributed)"]
    SyncFnCall["Call sync_fn() before optimizer.step()"]

    User --> setupDDP
    setupDDP --> IsDistributed
    IsDistributed -->|No| NoSync
    IsDistributed -->|Yes| SingleGPU
    SingleGPU -->|Yes| WrapDDP
    SingleGPU -->|No| ManualSync
    WrapDDP --> SyncFnCall
    ManualSync --> SyncFnCall
    NoSync --> SyncFnCall
```

---

# Summary

AutoRound supports broad hardware compatibility across CPU, CUDA, Intel XPU, and Habana HPU platforms by providing specialized backends and optimized kernels such as ARK for Intel hardware, Triton for CUDA/XPU, and HPU-specific FP8 patches. Device management, multi-GPU synchronization, and compile-time acceleration features ensure efficient deployment and tuning across devices.

---

**All citations:**  
- [auto_round/modeling/hpu_patch.py:7-74]()  
- [auto_round_extension/triton/triton_utils/dequant.py:44-186]()  
- [auto_round_extension/triton/triton_utils_zp/dequant.py:44-186]()  
- [auto_round_extension/triton/qlinear_tritonv2.py:54-181]()  
- [auto_round_extension/triton/qlinear_tritonv2_zp.py:50-186]()  
- [auto_round/utils/device_manager.py:34-42]()  
- [auto_round/utils/device.py:29-32, 34-42, 73-80, 83-123, 125-133, 175-185, 198-218]()  
- [auto_round/utils/distributed.py:30-101]()  
- [auto_round/compressors/base.py:165-185]()  
- [auto_round_extension/ark/README.md:1-64]()  
- [auto_round/modeling/__init__.py:15-20]()  
- [test/unit/common/utils/test_hpu_patch.py:9-164]()

---

# Page: Inference Integration

# Inference Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/__main__.py](auto_round/__main__.py)
- [auto_round/compressors/diffusion/eval.py](auto_round/compressors/diffusion/eval.py)
- [auto_round/eval/eval_cli.py](auto_round/eval/eval_cli.py)
- [auto_round/eval/evaluation.py](auto_round/eval/evaluation.py)
- [auto_round/export/export_to_gguf/gguf_dtype.py](auto_round/export/export_to_gguf/gguf_dtype.py)
- [test/e2e/test_cuda/conftest.py](test/e2e/test_cuda/conftest.py)
- [test/e2e/test_cuda/test_sglang_throughput.py](test/e2e/test_cuda/test_sglang_throughput.py)
- [test/e2e/test_cuda/test_vllm_throughput.py](test/e2e/test_cuda/test_vllm_throughput.py)
- [test/integration/test_cuda/test_huggingface.py](test/integration/test_cuda/test_huggingface.py)
- [test/integration/test_cuda/test_sglang.py](test/integration/test_cuda/test_sglang.py)
- [test/integration/test_cuda/test_vllm.py](test/integration/test_cuda/test_vllm.py)
- [test/unit/common/advanced/test_evaluation_functions.py](test/unit/common/advanced/test_evaluation_functions.py)
- [test/unit/common/export/test_gguf_dtype_helpers.py](test/unit/common/export/test_gguf_dtype_helpers.py)
- [test/unit/common/inference/test_int_export_backend_selection.py](test/unit/common/inference/test_int_export_backend_selection.py)

</details>





## Purpose and Scope

This document describes how to use AutoRound-quantized models with popular inference frameworks including **Transformers**, **vLLM**, **SGLang**, and other backends. It focuses on the practical API usage patterns and framework-specific considerations for running inference after model quantization and export.

For information about how AutoRound selects optimal backends for different hardware and formats, see [Backend Selection](#10.1). For details on the model loading and conversion process, see [Model Loading and Conversion](#10.2).

---

## Overview

AutoRound-quantized models integrate seamlessly with multiple inference frameworks through automatic backend detection and selection. The system supports multiple inference backends and automatically chooses the best available implementation based on export format, hardware, and installed dependencies.

```mermaid
graph TB
    QuantModel["Quantized Model<br/>(HuggingFace Hub or Local)"]
    
    subgraph "Inference Framework Selection"
        TF["Transformers<br/>AutoModelForCausalLM"]
        VLLM["vLLM<br/>LLM class"]
        SGL["SGLang<br/>Engine class"]
        Others["Other Frameworks<br/>llama.cpp, TensorRT-LLM, etc."]
    end
    
    subgraph "Automatic Backend Selection"
        Registry["Backend Registry<br/>BackendInfos"]
        Selection["get_layer_backend()"]
        Convert["convert_hf_model()"]
    end
    
    subgraph "Optimized Inference Kernels"
        CUDA["CUDA Kernels<br/>Marlin, ExLlama, AWQ"]
        CPU["CPU/XPU Kernels<br/>ARK, IPEX"]
        HPU["HPU Kernels<br/>Habana"]
    end
    
    QuantModel --> TF
    QuantModel --> VLLM
    QuantModel --> SGL
    QuantModel --> Others
    
    TF --> Registry
    Registry --> Selection
    Selection --> Convert
    
    Convert --> CUDA
    Convert --> CPU
    Convert --> HPU
    
    style Registry fill:#f9f9f9
    style Selection fill:#f9f9f9
```

**Diagram: Inference Integration Architecture**

Sources: `auto_round/inference/backend.py:30-106`(), `auto_round/inference/convert_model.py:25-49`()

---

## Transformers Integration

AutoRound integrates natively with HuggingFace Transformers through the `AutoModelForCausalLM` API. Models are loaded directly from the Hub or local directories without requiring explicit backend configuration.

### Backend Selection Sequence

When loading a quantized model with Transformers, AutoRound automatically validates compatibility and replaces layers with optimized `QuantLinear` implementations via `convert_hf_model` [auto_round/inference/convert_model.py:25-49]().

```mermaid
sequenceDiagram
    participant User
    participant AutoModel as "AutoModelForCausalLM"
    participant Registry as "Backend Registry"
    participant Converter as "convert_hf_model()"
    participant Backend as "Selected Backend"
    
    User->>AutoModel: from_pretrained(model_name)
    AutoModel->>Registry: Read quantization_config
    Registry->>Registry: Check device compatibility
    Registry->>Registry: Check format compatibility
    Registry->>Registry: Validate dependencies
    Registry->>Converter: Select optimal backend
    Converter->>Backend: dynamic_import_inference_linear()
    Backend->>Converter: Replace nn.Linear layers
    Converter->>AutoModel: Return converted model
    AutoModel->>User: Ready for inference
```

**Diagram: Transformers Model Loading Flow**

Sources: `auto_round/inference/convert_model.py:25-49`(), `auto_round/inference/backend.py:30-106`()

---

## vLLM Integration

vLLM provides high-throughput serving for LLMs with native AutoRound support. AutoRound extends vLLM's capabilities through its vLLM extension, which patches vLLM to support advanced quantization schemes and efficient handling of KV cache scales.

### AutoRound Extension for vLLM

The core of the extension is the `AutoRoundExtensionConfig` which subclasses vLLM's quantization configurations to support schemes like MXFP4 and LLM-Compressor format:

- Extends `AutoRoundConfig.SUPPORTED_DTYPES` with `"mx_fp"` for MXFP4 support.
- Supports `auto_round:llm_compressor` in `SUPPORTED_FORMATS`.
- Registers `AutoRoundMoEMethod`, `AutoRoundQuantLinearMethod`, and `AutoRoundKVCacheMethod` to handle fused MoE layers, basic linear layers, and attention KV cache scaling respectively [auto_round_extension/vllm_ext/auto_round_ext.py:31-133]().

### KV Cache Scale Handling

AutoRound introduces two KV cache scale handling classes:

- `AutoRoundKVCacheMethod`: Loads KV scale factors from compressed-tensors checkpoint formats [auto_round_extension/vllm_ext/kv_cache.py:25-41]().

- `AutoRoundKVCacheMethodForMLA` (Multi-Layer Attention): Applies an alignment rule that sets KV scales to the maximum between key and value scales to support MLA backends [auto_round_extension/vllm_ext/kv_cache.py:41-51]().

The extension patches `vllm_weight_utils.maybe_remap_kv_scale_name` to remap scale names from legacy or MXFP4 formats to expected scale names used during runtime [auto_round_extension/vllm_ext/vllm_oot_patches.py:33-131]().

### Weight Unpacking and GEMM Execution

MXFP4 weights can be pre-unpacked to FP8 for improved runtime performance:

- The environment variable `VLLM_MXFP4_PRE_UNPACK_TO_FP8` controls this behavior. If enabled, weights are pre-unpacked during model loading [auto_round_extension/vllm_ext/linear_impl_mxfp4.py:87-113]().

- The pre-unpacked FP8 weights and BF16 scales are used in `AutoRoundMXFP4LinearImpl.apply_weights` to perform GEMM via `mxfp4_gemm_with_unpacked_weight` under `apply_weights` [auto_round_extension/vllm_ext/linear_impl_mxfp4.py:115-124]().

### vLLM Tuning Environment Variables

The extension introduces several environment variables to tune inference features:

| Variable                            | Default  | Purpose                                      |
|-----------------------------------|----------|----------------------------------------------|
| VLLM_MXFP4_PRE_UNPACK_WEIGHTS     | False    | Enable weight pre-unpacking globally          |
| VLLM_MXFP4_PRE_UNPACK_TO_FP8      | True     | Pre-unpack MXFP4 weights to FP8               |
| VLLM_ENABLE_STATIC_MOE            | False    | Enable static Mixture-of-Experts execution    |
| VLLM_AR_FLASHINFER_WORKSPACE_BUFFER_SIZE | 0 | Size for FlashInfer workspace buffer           |

Sources: `auto_round_extension/vllm_ext/auto_round_ext.py:31-133`(), `auto_round_extension/vllm_ext/kv_cache.py:25-51`(), `auto_round_extension/vllm_ext/vllm_oot_patches.py:33-131`(), `auto_round_extension/vllm_ext/linear_impl_mxfp4.py:87-124`(), `auto_round_extension/vllm_ext/envs_ext.py:23-30`()

---

## SGLang Integration

SGLang provides an alternative efficient inference engine supporting AutoRound quantized models. Integration is done by loading the checkpoint via `sgl.Engine` with parameters tuned for AutoRound.

### Construction of SGLang Engine

The `_build_sglang_engine` function constructs the SGLang engine instance for AutoRound checkpoints with parameters like:

- `model_path`: path to the quantized checkpoint.
- `mem_fraction_static`: fraction of GPU memory reserved.
- `context_length`: sequence context length.
- Disable CUDA graph mechanisms (`disable_piecewise_cuda_graph=True, cuda_graph_bs=[1]`) for compatibility with GPTQ JIT kernels on older CUDA versions and GPU architectures [test/e2e/test_cuda/test_sglang_throughput.py:114-144]().

### Inference Flow

- The engine generates output by calling `llm.generate(prompts, sampling_params)`.
- Output dicts include `output_ids`, `completion_tokens`, and latency metrics such as Time-To-First-Token (TTFT).
- The throughput can be measured by counting generated tokens over elapsed wall-clock time [test/e2e/test_cuda/test_sglang_throughput.py:160-184]().

### End-to-End Benchmarking

The test framework quantizes models with AutoRound, saves them, then runs inference with SGLang to measure throughput and decode speed, ensuring correctness and performance [test/e2e/test_cuda/test_sglang_throughput.py:117-177]().

Sources: `test/e2e/test_cuda/test_sglang_throughput.py:114-184`()

---

## Advanced Integration: vLLM MoE and Attention

AutoRound provides specialized integration for Mixture-of-Experts (MoE) and Attention layers in vLLM through method dispatch and custom GEMM kernels.

```mermaid
graph TB
    subgraph "vLLM Model Executor"
        FusedMoE["vLLM FusedMoE Layer"]
        LinearBase["vLLM LinearBase Layer"]
        Attention["vLLM Attention Layer"]
    end
    
    subgraph "AutoRound Extension"
        Config["AutoRoundExtensionConfig"]
        MoEMethod["AutoRoundMoEMethod"]
        LinearMethod["AutoRoundQuantLinearMethod"]
        KVMethod["AutoRoundKVCacheMethod"]
    end
    
    subgraph "Quantization Kernels"
        MXFP4["MXFP4 GEMM<br/>mxfp4_gemm_with_unpacked_weight"]
        QDQ["MXFP4 QDQ Emulation<br/>run_mxfp4_emulations"]
    end
    
    FusedMoE --> MoEMethod
    LinearBase --> LinearMethod
    Attention --> KVMethod
    MoEMethod -.-> Config
    LinearMethod -.-> Config
    
    MoEMethod --> MXFP4
    LinearMethod --> QDQ
```

**Diagram: vLLM Extension Code Entity Space**

### MoE and KV Handling

- `AutoRoundExtensionConfig.get_quant_method` dynamically returns the appropriate quantization method based on layer type, such as `AutoRoundMoEMethod` for fused MoE layers [auto_round_extension/vllm_ext/auto_round_ext.py:67-85]().

- `AutoRoundKVCacheMethod` loads KV cache scale parameters for attention, while `AutoRoundKVCacheMethodForMLA` aligns key and value scales for compatibility with MLA backends [auto_round_extension/vllm_ext/kv_cache.py:25-51]().

- Legacy and MXFP4 FP8 KV scale names are remapped to uniform scale keys during model conversion [auto_round_extension/vllm_ext/vllm_oot_patches.py:33-131]().

Sources: `auto_round_extension/vllm_ext/auto_round_ext.py:67-85`(), `auto_round_extension/vllm_ext/kv_cache.py:25-51`(), `auto_round_extension/vllm_ext/vllm_oot_patches.py:33-131`()

---

## Throughput Benchmarking

The repository includes end-to-end throughput and latency tests that cover the full stack:

- Quantize real LLMs with AutoRound.
- Save checkpoints in deployment-ready formats (auto_round, auto_gptq, auto_awq, gguf, llm_compressor).
- Load the model with target inference engines: vLLM or SGLang.
- Measure throughput in tokens/s and latency metrics like Time-To-First-Token (TTFT).

### Metrics and Measurement

- **vLLM**: Measures output tokens per second (`gen_tokens_per_s`) and TTFT using internal vLLM metrics and wall-clock timing [test/e2e/test_cuda/test_vllm_throughput.py:153-182]().

- **SGLang**: Reports throughput with metadata including `completion_tokens` and decode-only token throughput from `meta_info`, alongside wall-clock timing [test/e2e/test_cuda/test_sglang_throughput.py:169-177]().

### Test Pipeline

1. Quantize a real model using AutoRound Python API.
2. Save the quantized checkpoint in the desired export format.
3. Load the model with vLLM `LLM` class or SGLang `Engine` class.
4. Run inference on predefined prompt batches.
5. Record performance metrics for comparison.

Sources: `test/e2e/test_cuda/test_vllm_throughput.py:121-182`(), `test/e2e/test_cuda/test_sglang_throughput.py:128-184`()

---

# Summary

This section detailed the mechanisms and code integrations enabling AutoRound quantized models to serve with Transformers, vLLM, and SGLang frameworks. It outlined backend selection, conversion workflows, vLLM extension internals including MXFP4 and KV cache handling, and touched on performance benchmarking to validate inference efficiency.

---

# References

- `auto_round/inference/backend.py:30-106`  
- `auto_round/inference/convert_model.py:25-49`  
- `auto_round_extension/vllm_ext/auto_round_ext.py:31-133`  
- `auto_round_extension/vllm_ext/kv_cache.py:25-51`  
- `auto_round_extension/vllm_ext/vllm_oot_patches.py:33-131`  
- `auto_round_extension/vllm_ext/linear_impl_mxfp4.py:87-124`  
- `auto_round_extension/vllm_ext/envs_ext.py:23-30`  
- `test/e2e/test_cuda/test_sglang_throughput.py:114-184`  
- `test/e2e/test_cuda/test_vllm_throughput.py:121-182`

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/compressors/base.py](auto_round/compressors/base.py)
- [auto_round/compressors/shard_writer.py](auto_round/compressors/shard_writer.py)
- [auto_round/special_model_handler.py](auto_round/special_model_handler.py)
- [auto_round/utils/common.py](auto_round/utils/common.py)
- [auto_round/utils/device.py](auto_round/utils/device.py)
- [auto_round/utils/model.py](auto_round/utils/model.py)
- [test/unit/common/utils/test_shard_writer.py](test/unit/common/utils/test_shard_writer.py)

</details>



This section provides deep dives into AutoRound's internal systems and advanced features. These topics cover the implementation details of quantization data types and algorithms, wrapper and tuning mechanisms, device and memory management, model-specific handlers, kernel integrations, and algorithmic transforms that enable the power and flexibility of AutoRound quantization.

**This page provides a high-level overview. For detailed documentation on each topic, see the subsections:**

- [Quantization Data Types](#11.1) — Integer, floating-point, MXFP, NVFP, and FP8 quantization implementations, scale computation, and dequantization.
- [Wrapper and Tuning System](#11.2) — `WrapperLinear` internals, learnable quantization parameters, sign-gradient descent, AdamRound optimizer, SignRoundV2, and block-wise tuning.
- [Device Management](#11.3) — Device detection, automatic device mapping, memory estimation, offloading, disk streaming, and multi-GPU allocation strategies.
- [Special Model Handlers](#11.4) — Model-specific adaptations, module replacements, MoE fusion/unfusion, fused MoE expert interfaces, and predefined ignore layers.
- [QBits and ARK Implementation](#11.5) — ARK kernel extensions (SYCL/XPU/CPU), Triton kernels, SDPA/sparse attention kernels, and torch-based QuantLinear.
- [vLLM MoE Integration](#11.6) — MXFp4 MoE layers for vLLM, weight unpacking strategies, fused expert execution, and out-of-tree patches.
- [Algorithm Transforms](#11.7) — Pre-quantization weight/activation transforms: AWQ smooth scaling, Hadamard rotation (QuaRot/SpinQuant), SVDQuant, rotation config, and the pipeline composer.

For common quantization workflows and API usage, refer to the earlier sections [Quantization Workflows](#7) and [Python API Reference](#6).

## Advanced Systems Architecture

AutoRound's advanced capabilities are implemented as distinct but interconnected subsystems, enabling flexible quantization workflows, optimized kernel execution, and model-specific adaptations.

```mermaid
graph TB
    subgraph "Quantization Core"
        WrapperLinear["WrapperLinear<br/>auto_round/wrapper.py (lines 62-175)"]
        DataTypes["Quantization Data Types<br/>auto_round/data_type/"]
        TuningParams["Tuning Parameters<br/>value, min_scale, max_scale"]
    end
    
    subgraph "Device & Hardware"
        DeviceDetect["detect_device_count()<br/>auto_round/utils/device_manager.py (lines 34-42)"]
        MemEst["get_device_memory()<br/>auto_round/utils/device_manager.py (lines 34-42)"]
        DeviceMap["set_non_auto_device_map()<br/>auto_round/utils/device.py (lines 78-130)"]
    end
    
    subgraph "Model Adaptations"
        SpecialHandlers["Special Model Handlers<br/>auto_round/special_model_handler.py (lines 20-56)"]
        MoEFusion["MoE Module Replacement<br/>apply_replacements() / release_original_module_()"]
        ModuleReplacement["update_module()"]
    end
    
    subgraph "Export & Kernels"
        QBits["QBits QuantLinear (Torch and Triton)<br/>auto_round/qbits/"]
        ARK["ARK Kernel Extensions<br/>auto_round/auto_round_kernel/"]
        GGUFPacking["GGUF Export & Packing<br/>auto_round/export/export_to_gguf/"]
        vLLMMoE["vLLM MoE Integration<br/>auto_round/vllm_moe/"]
    end
    
    WrapperLinear --> DataTypes
    WrapperLinear --> TuningParams
    
    DeviceDetect --> DeviceMap
    MemEst --> DeviceMap
    DeviceMap --> WrapperLinear
    
    SpecialHandlers --> MoEFusion
    SpecialHandlers --> ModuleReplacement
    
    WrapperLinear --> QBits
    DataTypes --> GGUFPacking
    MoEFusion --> vLLMMoE
```

This diagram captures main subsystems with representative code references indicating where their core logic resides.

Sources:  
- [auto_round/wrapper.py:62-175]()  
- [auto_round/data_type/utils.py:105-124]()  
- [auto_round/utils/device_manager.py:34-42]()  
- [auto_round/utils/device.py:78-130]()  
- [auto_round/special_model_handler.py:20-56]()  

---

## Quantization Data Types System

AutoRound supports multiple quantization data type implementations, enabling flexible trade-offs between precision, compute efficiency, and hardware compatibility.

### Data Type Registration and Dispatch

A registry system maps quantization data type names (e.g., `"int_sym"`, `"mx_fp4"`, `"nv_fp4"`, `"fp8_sym"`) to their corresponding quantization functions decorated with `@register_dtype` [auto_round/data_type/register.py:19](). This enables dynamic selection of quant functions based on the quantization scheme or model configuration:

```mermaid
graph LR
    RegisterDecorator["@register_dtype()"]
    DTypeRegistry["QUANT_FUNC_WITH_DTYPE<br/>dict of dtype-name → function"]
    IntSym["quant_tensor_sym() — int_sym"]
    IntOptRTN["quant_tensor_opt_rtn_sym() — opt_rtn_int_sym"]
    IntRTN["quant_tensor_rtn_sym() — rtn_int_sym"]
    MXFP["quant_mx_opt_rtn() — mx_fp4, mx_fp8"]
    NVFP["nv_fp4() — nv_fp4"]
    FP8["quant_fp8_sym() — fp8_sym"]
    GGUF["Formats like int_sym_dq, int_asym_float_zp"]

    RegisterDecorator --> DTypeRegistry
    IntSym --> DTypeRegistry
    IntOptRTN --> DTypeRegistry
    IntRTN --> DTypeRegistry
    MXFP --> DTypeRegistry
    NVFP --> DTypeRegistry
    FP8 --> DTypeRegistry
    GGUF --> DTypeRegistry

    GetQuantFunc["get_quant_func() — select by dtype name<br/>auto_round/data_type/utils.py"]
    GetQuantFunc --> DTypeRegistry
```

### Supported Formats

- **Integer Quantization**  
  Symmetric operations include standard int symmetric formats, optimized RTN (round-to-nearest with iterative scale searching), and baseline RTN modes [auto_round/data_type/int.py:89-162]().

- **MXFP (Micro Floating Point)**  
  Microscaling FP4/FP8 formats use group-shared exponents with quantized mantissas per group [auto_round/data_type/mxfp.py:26-43](). The `MXFP_FORMAT_CACHE` stores precalculated format parameters.

- **NVFP**  
  NVIDIA FP4 uses global parameters computed with `calculate_gparam()` to quantize 4-bit FP data [auto_round/data_type/nvfp.py:56-64]().

- **FP8**  
  Full E4M3 and E5M2 FP8 quantization and dequantization [auto_round/data_type/fp8.py:82-134]().

- **GGUF Special Formats**  
  Includes double quantization signed int, asymmetric float zero-points, and other novel GGUF block types [auto_round/data_type/gguf.py:32-152]().

Quantization function selection integrates with quantization wrappers and export formats for consistent behavior.

For implementation detail, see [Quantization Data Types](#11.1).

Sources:  
- [auto_round/data_type/int.py:89-162]()  
- [auto_round/data_type/mxfp.py:26-43]()  
- [auto_round/data_type/nvfp.py:56-64]()  
- [auto_round/data_type/fp8.py:82-134]()  
- [auto_round/data_type/gguf.py:32-152]()  
- [auto_round/data_type/utils.py:105-124]()  

---

## Wrapper and Tuning System

The `WrapperLinear` component (defined in `auto_round/wrapper.py`) is central to AutoRound's runtime quantization and tuning. It wraps original PyTorch linear or Conv1D layers to implement learned rounding, parameter tuning, and quantized forward passes.

### WrapperLinear Architecture

```mermaid
graph TB
    OrigLayer["orig_layer<br/>Original nn.Linear or Conv1D"]
    WrapperLinear["WrapperLinear class<br/>auto_round/wrapper.py (lines 62-130)"]

    TuneParams["Tuning parameters<br/>value, min_scale, max_scale"]
    LinearOp["linear_forward()"]
    ConvOp["conv1d_forward()"]
    
    OrigLayer --> WrapperLinear
    TuneParams --> WrapperLinear
    
    WrapperLinear --> LinearOp
    WrapperLinear --> ConvOp
```

The wrapper maintains key tuning parameters representing perturbations (`value`) for the rounding grid, and optionally `min_scale` and `max_scale` bounds. These parameters allow sign-gradient descent (SignRound) and Adam-based (AdamRound) tuning to iteratively refine quantization points for accuracy preservation [auto_round/wrapper.py:133-175]().

`WrapperLinear` retrieves the currently active quantization function via `get_quant_func()` by querying the data type and RTN optimization flags [auto_round/wrapper.py:119]().

This system smoothly integrates:
- Learnable quant parameters per layer (with block-wise tuning support).
- Algorithmic switching between tuning and non-tuning modes.
- Custom forward passes for quantized linear and convolution layers.

For full design and implementation details, see [Wrapper and Tuning System](#11.2).

Sources:  
- [auto_round/wrapper.py:62-175]()  
- [auto_round/data_type/utils.py:105-124]()  

---

## Device Management and Multi-GPU Support

AutoRound handles device detection, memory estimation, and multi-GPU strategies internally to support quantization at scale on CPU, CUDA, HPU, and XPU hardware.

- `device_manager` exposes key functions to detect device counts and query available memory [auto_round/utils/device_manager.py:34-42]().

- Layer-to-device mapping respects available memory via `set_non_auto_device_map()` enabling automatic model parallelism [auto_round/utils/device.py:78-130]().

- Special device-aware optimizations include support for deep learning frameworks like HuggingFace Accelerate and custom backends (HPU lazy vs compile modes).

- XPU-specific patches such as `patch_xpu_sdpa_drop_causal_mask()` resolve hardware memory issues at runtime [auto_round/utils/device.py:200-203]().

- Wrapper layers dynamically detect and handle multi-GPU distributed layers like `LinearAllreduce` from DeepSpeed [auto_round/wrapper.py:120-130]().

This layered device management ensures quantization runs efficiently on diverse platforms without manual device pinning.

For more, see [Device Management](#11.3).

Sources:  
- [auto_round/utils/device_manager.py:34-42]()  
- [auto_round/utils/device.py:78-203]()  
- [auto_round/wrapper.py:120-130]()  

---

## Special Model Handlers

AutoRound includes specialized logic to adapt quantization pipelines for particular architectures, especially those with unique constructs such as MoE (Mixture-of-Experts) or multimodal processing.

Highlights include:

- **MoE Fusion and Unfusion**  
  Functions like `apply_replacements()` and `release_original_module_()` allow dynamic fusion or splitting of expert layers for optimized quantized execution [auto_round/special_model_handler.py:20-56]().

- **Static Ignore Layers**  
  Predefined layer patterns are excluded from tuning or quantization using `get_predefined_ignore_layers()` to maintain model correctness and accuracy [auto_round/compressors/base.py:55-74]().

- **Model and Architecture Mapping**  
  Architecture class names are used to override or supplement model_type detection for specialized handling, e.g., MiMoAudio models vs general qwen2 [auto_round/utils/model.py:31-45]().

- **Model-Specific Input Preparation**  
  Replay inputs and positional encodings for models like Gemma4 are normalized and adjusted before quantized replay/inference to avoid input shape mismatches [auto_round/special_model_handler.py:78-137]().

- **Fused MoE Expert Interfaces**  
  Supports fused MoE expert weights and gating layers with expert-wise unpacking for quantization and export.

These handlers enable AutoRound to extend seamlessly to new or complex architectures.

For full details, see [Special Model Handlers](#11.4).

Sources:  
- [auto_round/special_model_handler.py:20-56,78-137]()  
- [auto_round/compressors/base.py:55-74]()  
- [auto_round/utils/model.py:31-45]()  

---

## QBits and ARK Kernel Implementation

AutoRound's QBits subsystem integrates highly optimized quantized kernels and linear implementations targeting diverse hardware backends.

- **ARK Kernels:**  
  SYCL-powered kernels support XPU and CPU backends for quantized matrix multiplication and attention [auto_round/auto_round_kernel/].

- **Triton Kernels:**  
  CUDA kernels accelerate sparse and SDPA attention with quantized linear kernels.

- **Torch-Based QuantLinear:**  
  PyTorch-native quantized linear modules (`QuantLinear`, `QuantLinearGPTQ`, `QuantLinearAWQ`) enable integration into existing pipelines with rich quantization features.

This kernel integration layer enables AutoRound to maximize throughput and efficiency across heterogeneous devices.

For details, see [QBits and ARK Implementation](#11.5).

---

## vLLM MoE Integration

The vLLM integration extends AutoRound quantization into distributed MoE models within the vLLM framework.

- Implements `AutoRoundMoEMethodMXFp4Impl` for MXFp4 quantization of MoE layers.

- Supports weight unpacking strategies tailored to fused expert parameters for efficient quant inference.

- Enables fused expert execution paths minimizing overhead in MoE dispatch.

- Incorporates out-of-tree patches to integrate AutoRound quantization into vLLM inference workflows.

This enables robust quantized MoE support in vLLM, a leading inference engine for LLMs.

See [vLLM MoE Integration](#11.6) for implementation details.

---

## Algorithm Transforms and Quantization Pipelines

AutoRound features advanced pre-quantization transforms and a composable algorithm pipeline abstraction.

- **AWQ Smooth Scaling:**  
  Applies activation-aware weight pre-scaling for smoother quantization error distribution.

- **Hadamard Rotation (QuaRot/SpinQuant):**  
  Utilizes configurable Hadamard matrix rotations (`BaseRotationConfig`) to decorrelate weight/activation tensors before quantization [auto_round/algorithms/transforms/__init__.py](), providing improved quantization fidelity.

- **SVDQuant:**  
  Performs low-rank singular value decomposition to optimize activation quantization.

- **QuantizationPipeline Abstraction:**  
  Composes sequential transforms and per-block quantizers, abstracting complex quantization flows [auto_round/compressors/base.py:25-28]().

This pipeline system enables rich and configurable quantization workflows applicable to diverse models and hardware.

See [Algorithm Transforms](#11.7) for details.

Sources:  
- [auto_round/compressors/base.py:25-28]()  
- [auto_round/algorithms/transforms/__init__.py]()  

---

## Shard Saving and Large Model Memory Management

To handle large models without excessive memory usage, AutoRound adopts sharded saving mechanisms:

- The `ShardWriter` class incrementally writes quantized tensors to disk shards respecting a `max_shard_size` limit [auto_round/compressors/shard_writer.py:42-160]().

- This prevents out-of-memory errors during export by flushing tensors progressively.

- For GGUF export, large tensors beyond `_LARGE_TENSOR_BYTES_THRESHOLD` are chunked efficiently using the `ggml_quant` packing strategy [auto_round/export/export_to_gguf/packing.py:31-93]().

- Layer parameters that are normally tied (e.g., embedding and LM head) are carefully handled during saving and offloading for correctness and reloading.

This robust export subsystem ensures safe, resumable, and memory-efficient saving of quantized models.

Sources:  
- [auto_round/compressors/shard_writer.py:42-160]()  
- [auto_round/export/export_to_gguf/packing.py:31-93]()  

---

## Summary

This chapter introduces the advanced internal design and systems that enable AutoRound's high-performance, flexible quantization for modern machine learning models:

- Diverse quantization data types and dynamic dispatch enable broad hardware compatibility.

- The `WrapperLinear` and tuning subsystems provide adaptive rounding and optimization.

- Sophisticated device management and multi-GPU support maximize resource utilization.

- Special model handlers extend quantization to complex architectures like MoEs and multimodal networks.

- QBits and ARK kernel integrations provide hardware-specific acceleration.

- vLLM integration extends quantized MoE support for scalable inference.

- Algorithm transforms and pipelines enable sophisticated pre-quantization processing.

- Sharded saving and chunking prevent memory issues with large model exports.

Together, these systems deliver a modular, extensible, and scalable framework for accurate quantization tailored to next-generation model workloads.

For detailed exploration of each topic, please visit the linked child pages.

# Links to Child Pages

- [Quantization Data Types](#11.1)  
- [Wrapper and Tuning System](#11.2)  
- [Device Management](#11.3)  
- [Special Model Handlers](#11.4)  
- [QBits and ARK Implementation](#11.5)  
- [vLLM MoE Integration](#11.6)  
- [Algorithm Transforms](#11.7)  

---

*End of Section 11 — Advanced Topics*

---

# Page: Quantization Data Types

# Quantization Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/data_type/__init__.py](auto_round/data_type/__init__.py)
- [auto_round/data_type/fp8.py](auto_round/data_type/fp8.py)
- [auto_round/data_type/mxfp.py](auto_round/data_type/mxfp.py)
- [auto_round/data_type/nvfp.py](auto_round/data_type/nvfp.py)
- [auto_round/data_type/utils.py](auto_round/data_type/utils.py)
- [auto_round/data_type/w4fp8.py](auto_round/data_type/w4fp8.py)
- [auto_round_extension/cuda/cute_nvfp4_e5m3.py](auto_round_extension/cuda/cute_nvfp4_e5m3.py)
- [test/unit/common/data_type/test_nvfp.py](test/unit/common/data_type/test_nvfp.py)
- [test/unit/test_cuda/quantization/test_nvfp4_e5m3_cute.py](test/unit/test_cuda/quantization/test_nvfp4_e5m3_cute.py)

</details>





## Purpose and Scope

This document describes the quantization data types supported by AutoRound, including their mathematical formulations, scale computation methods, and implementation details. It covers integer quantization (symmetric and asymmetric), floating-point quantization (FP8, NVFP, MXFP), and specialized schemes like two-stage progressive quantization and double quantization.

AutoRound uses these data types to map high-precision tensors (FP16/BF16) into lower-precision representations while minimizing accuracy loss through tuning or optimized Round-To-Nearest (RTN) search.

---

## Quantization Data Type System Overview

AutoRound implements a registry-based system for quantization data types, allowing different quantization functions to be registered and invoked by name. The core registry is implemented in `auto_round/data_type/register.py` and supports a variety of quantization formats.

### Code Entity Relationship: Registry to Implementation

```mermaid
graph TB
    subgraph "Data_Type_Registry"
        Registry["@register_dtype<br/>auto_round/data_type/register.py"]
    end
    
    subgraph "Integer_Implementations"
        IntSym["quant_tensor_sym<br/>auto_round/data_type/int.py"]
        IntAsym["quant_tensor_asym<br/>auto_round/data_type/int.py"]
        RTNIntSym["quant_tensor_rtn_sym<br/>auto_round/data_type/int.py"]
        OptRTNIntSym["quant_tensor_opt_rtn_sym<br/>auto_round/data_type/int.py"]
        IntSymDQ["quant_tensor_sym_dq<br/>auto_round/data_type/gguf.py"]
    end
    
    subgraph "Floating_Point_Implementations"
        FP8["quant_fp8_sym<br/>auto_round/data_type/fp8.py"]
        NVFP["nv_fp4<br/>auto_round/data_type/nvfp.py"]
        MXFP["quant_mx_opt_rtn<br/>auto_round/data_type/mxfp.py"]
    end
    
    subgraph "Hybrid_Implementations"
        W4FP8["progressive_quant_fp8_int4<br/>auto_round/data_type/w4fp8.py"]
    end
    
    Registry --> IntSym
    Registry --> IntAsym
    Registry --> RTNIntSym
    Registry --> OptRTNIntSym
    Registry --> IntSymDQ
    Registry --> FP8
    Registry --> NVFP
    Registry --> MXFP
    Registry --> W4FP8
```

**Sources:** [auto_round/data_type/register.py:1-40](), [auto_round/data_type/int.py:150-200](), [auto_round/data_type/mxfp.py:170-200](), [auto_round/data_type/nvfp.py:83-98](), [auto_round/data_type/w4fp8.py:21-74](), [auto_round/data_type/gguf.py:30-95]()

---

## Integer Quantization

### Symmetric Integer Quantization (`int_sym`)

Symmetric quantization maps floating-point weights to integers using a per-group scale factor, with a zero-point fixed at zero.

**Mathematical Formulation:**

```
maxq = 2^(bits-1)
scale = max(abs(wmin), abs(wmax)) / maxq
quantized = clamp(round(weight / scale + v), -maxq, maxq-1)
dequantized = quantized * scale
```

Where `v` is an optional correction or offset parameter.

**Implementation Details:**

The function `quant_tensor_sym` in `auto_round/data_type/int.py` performs the quantization. The tensor is first reshaped and padded based on the `group_size` for efficient block-wise quantization. The scale is computed per group, and quantization is performed with Straight-Through Estimator (STE) rounding [auto_round/data_type/int.py:165-200](). Tensor reshaping and padding are handled via `reshape_pad_tensor_by_group_size` and reverted with `revert_tensor_by_pad` in `auto_round/data_type/utils.py` [auto_round/data_type/utils.py:28-70]().

**Sources:** [auto_round/data_type/int.py:165-200](), [auto_round/data_type/utils.py:28-70]()

### Optimized RTN Search (`opt_rtn_int_sym`)

For cases where iterative tuning is disabled (e.g., 0 iterations), the `opt_rtn_int_sym` scheme offers fast optimized Round-To-Nearest with scale search to minimize quantization loss.

This uses grid search over candidate scales around an initial estimate based on tensor maximums to pick the best scale, optionally weighted by an importance matrix (`imatrix`) that prioritizes certain weights [auto_round/data_type/int.py:89-122](). This reduces tuning time while maintaining quantization accuracy.

**Sources:** [auto_round/data_type/int.py:24-86](), [auto_round/data_type/int.py:89-122]()

### Double Quantization (`int_sym_dq`)

Double quantization further compresses the scale tensor from the first quantization pass by quantizing it again (e.g., for GGUF format export). The `scale` is reshaped into supergroups, then quantized using a second quantization function `double_quant_tensor_sym`. The final output contains the dequantized tensor, the original scale, and the double quantized scale (`d_scale`) [auto_round/data_type/gguf.py:81-92]().

**Sources:** [auto_round/data_type/gguf.py:30-95]()

---

## Floating-Point Quantization

Floating-point quantization schemes represent tensors using low-precision floating-point encodings that allow for dynamic range while compressing parameters.

### MXFP (Microscaling Floating Point Format)

MXFP implements block-wise floating-point quantization with shared exponent scaling per group.

- MXFP supports various precisions including `mx_fp4`, `mx_fp6`, and `mx_fp8` with corresponding exponent bits (`ebits`), mantissa bits (`mbits`), and maximum representable norm (`max_norm`) configured in `MXFP_FORMAT_CACHE` [auto_round/data_type/mxfp.py:26-43]().
- The exponent for the shared scale is computed as `floor(log2(max_val))` per group and clamped within format limits.
- Mantissa rounding supports multiple modes: even, nearest, floor, and stochastic, implemented in `quant_element` [auto_round/data_type/mxfp.py:49-85]().
- The main quantization function `quant_mx_opt_rtn` performs reshape, scale computation, optional imatrix handling for importance weighting, and final quantization [auto_round/data_type/mxfp.py:170-196]().

**Sources:** [auto_round/data_type/mxfp.py:26-43](), [auto_round/data_type/mxfp.py:49-85](), [auto_round/data_type/mxfp.py:170-196]()

### NVFP (NVIDIA Floating Point FP4 Format)

NVFP uses a custom NVIDIA FP4 format mixing a float8 scale with a specialized 4-bit floating-point quantization:

- A global scaling factor is computed from tensor maximums and predefined format max values (FLOAT8_E4M3_MAX and FLOAT4_E2M1_MAX) [auto_round/data_type/nvfp.py:56-64]().
- The core quantization uses per-group maximum absolute values combined with the global scale and rounds to the specialized FP4 representation using function `cast_to_fp4` which implements quantization based on thresholds and rounding rules [auto_round/data_type/nvfp.py:26-39](), [auto_round/data_type/nvfp.py:67-81]().
- Padding and grouping is managed using `reshape_pad_tensor_by_group_size` and `revert_tensor_by_pad`.
- NVFP also supports variants with static global scale to allow fixed-scale quantization.

**CUDA Accelerated Variant:**  
AutoRound optionally supports NVIDIA CuTe DSL kernels for efficient NVFP4 quantization on recent GPUs. The checks and dispatches are present to try `try_cute_nvfp4_v2_qdq` to replace the Python reference implementation if available [test/unit/test_cuda/quantization/test_nvfp4_e5m3_cute.py:10-70]().

**Sources:** [auto_round/data_type/nvfp.py:26-98](), [test/unit/test_cuda/quantization/test_nvfp4_e5m3_cute.py:4-70]()

### FP8 Quantization

AutoRound supports FP8 quantization in multiple formats including E4M3 and E5M2:

- Supports dynamic per-token scaling or block-wise symmetric quantization.
- Implementations like `quant_fp8_sym` offer per-row scale calculation and quantization using the `float8_e4m3fn_ste` operator for differentiability during tuning [auto_round/data_type/fp8.py:82-134]().

- Block-based FP8 quantization (`block_fp8_sym`) reshapes tensors by block (e.g., 128x128), computes max values to derive scale, applies quantization, and reverts padding [auto_round/data_type/fp8.py:29-79]().

**Sources:** [auto_round/data_type/fp8.py:29-79](), [auto_round/data_type/fp8.py:82-134]()

---

## Two-Stage Progressive Quantization

The `fp8_to_int_sym` scheme applies a two-stage quantization:

1. Tensor is first quantized into FP8 format (e.g. float8_e4m3fn) with a global per-tensor scale.
2. The FP8 tensor is then quantized into grouped int4 using symmetric quantization.

This effectively simulates precision loss introduced by FP8 intermediate storage combined with final 4-bit compression, enabling finer tuning versus direct int4 quantization [auto_round/data_type/w4fp8.py:22-74]().

**Sources:** [auto_round/data_type/w4fp8.py:21-74]()

---

## Tensor Reshaping and Padding Utilities

Quantization methods rely on reshaping input tensors into groups for block-wise quantization and applying padding if necessary. These utilities reside primarily in `auto_round/data_type/utils.py`.

| Function | Description | Lines |
| --- | --- | --- |
| `reshape_pad_tensor_by_group_size` | Reshape tensor so its last dimension is divisible by `group_size`; pad tensor with zeros or specified value if needed. Supports 1D or 2D grouping. | [auto_round/data_type/utils.py:28-70]() |
| `revert_tensor_by_pad` | Remove previously added padding and restore the original tensor shape. Supports 1D or 2D padded shapes. | [auto_round/data_type/utils.py:73-102]() |

---

## Quantization Function Resolution

AutoRound resolves string-based dtype names and bitwidth parameters into concrete quantization functions using `get_quant_func` in `auto_round/data_type/utils.py`.

- This function supports prefixes like `opt_rtn_`, `rtn_`, and `block_` to apply optimized or block-based quantization variants.
- The function signature accepts parameters controlling symmetry, group size, iterations for tuning, and optional NeUQI grid search flags.
- Examples: `"int4"`, `"mxfp4"`, `"nv_fp4"`, `"fp8_e4m3"`, `"opt_rtn_int4_sym"` [auto_round/data_type/utils.py:104-173]().

**Sources:** [auto_round/data_type/utils.py:104-173]()

---

## Data Flow Diagram: Quantization Types to Code Entities

```mermaid
graph TD
    A["Natural Language: Quantization Data Types"] --> B["Integer Quantization"]
    A --> C["Floating Point Quantization"]
    A --> D["Two-stage Progressive Quantization"]

    B --> E["quant_tensor_sym (int.py)"]
    B --> F["quant_tensor_opt_rtn_sym (int.py)"]
    B --> G["quant_tensor_sym_dq (gguf.py)"]

    C --> H["nv_fp4 (nvfp.py)"]
    C --> I["quant_mx_opt_rtn (mxfp.py)"]
    C --> J["quant_fp8_sym (fp8.py)"]
    C --> K["quant_block_fp_sym (fp8.py)"]

    D --> L["progressive_quant_fp8_int4 (w4fp8.py)"]
```

---

## Data Flow Diagram: Wrapper System Quantization Flow

```mermaid
flowchart TD
    subgraph WrapperLinear_Class
        Init["__init__ (wrapper.py)"]
        Init -->|calls| GetQuantFunc["get_quant_func (utils.py)"]
        Init -->|may call| CalcGlobalScale["calculate_gparam (nvfp.py)"]
        Init -->|gets scale shape| GetScaleShape["get_scale_shape (wrapper.py)"]
    end

    subgraph Forward_Pass
        Forward["linear_forward (wrapper.py)"]
        Forward -->|calls| QuantFunc["self.quant_func (e.g. quant_tensor_sym)"]
        QuantFunc -->|uses| ReshapePad["reshape_pad_tensor_by_group_size (utils.py)"]
        QuantFunc -->|performs| Quantization["Quant & Dequant"]
        Quantization -->|outputs| Dequantized["Dequantized Weight Tensor"]
        Dequantized -->|fed into| MatMul["F.linear (PyTorch)"]
    end

    Init --> Forward
```

**Sources:** [auto_round/wrapper.py:39-59](), [auto_round/wrapper.py:109-114](), [auto_round/wrapper.py:139-180](), [auto_round/wrapper.py:348-360](), [auto_round/data_type/utils.py:28-70](), [auto_round/data_type/nvfp.py:56-64]()

---

# Summary

This section covers the detailed implementations of AutoRound's quantization data types for integer, floating-point (MXFP, NVFP, FP8), and hybrid schemes. It highlights the function registration system and utilities for tensor reshaping and scaling critical for efficient block-wise quantization. Additionally, it bridges the high-level conceptual understanding of quantization data types to concrete code entities and their interactions in the model quantization workflow.

Understanding these types is essential to configure AutoRound's quantization pipeline, define schemes, and tune quantization algorithms with proper scale management and dequantization methods.

---

# References

- **Integer quantization:** `auto_round/data_type/int.py` (lines 150-200, 24-122)
- **Floating-point quantization:**  
  `auto_round/data_type/mxfp.py` (lines 26-43, 49-85, 170-196),  
  `auto_round/data_type/nvfp.py` (lines 26-98),  
  `auto_round/data_type/fp8.py` (lines 29-79, 82-134)  
- **Hybrid quantization:** `auto_round/data_type/w4fp8.py` (lines 21-74)
- **Utils:** `auto_round/data_type/utils.py` (lines 28-173)
- **GGUF double quant:** `auto_round/data_type/gguf.py` (lines 30-95)
- **Wrapper forward:** `auto_round/wrapper.py` (lines 39-59, 109-114, 139-180, 348-360)
- **Tests & CUDA:** `test/unit/test_cuda/quantization/test_nvfp4_e5m3_cute.py` (lines 4-70)

**Sources:**  
[auto_round/data_type/int.py:24-122,150-200](),  
[auto_round/data_type/mxfp.py:26-43,49-85,170-196](),  
[auto_round/data_type/nvfp.py:26-98](),  
[auto_round/data_type/fp8.py:29-79,82-134](),  
[auto_round/data_type/w4fp8.py:21-74](),  
[auto_round/data_type/utils.py:28-173](),  
[auto_round/data_type/gguf.py:30-95](),  
[auto_round/wrapper.py:39-59,109-114,139-180,348-360](),  
[test/unit/test_cuda/quantization/test_nvfp4_e5m3_cute.py:4-70]()

---

# Page: Wrapper and Tuning System

# Wrapper and Tuning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/algorithms/quantization/base.py](auto_round/algorithms/quantization/base.py)
- [auto_round/algorithms/quantization/rtn/quantizer.py](auto_round/algorithms/quantization/rtn/quantizer.py)
- [auto_round/algorithms/quantization/sign_round/config.py](auto_round/algorithms/quantization/sign_round/config.py)
- [auto_round/algorithms/quantization/sign_round/quantizer.py](auto_round/algorithms/quantization/sign_round/quantizer.py)
- [auto_round/algorithms/quantization/sign_roundv2/quantizer.py](auto_round/algorithms/quantization/sign_roundv2/quantizer.py)
- [auto_round/data_type/gguf.py](auto_round/data_type/gguf.py)
- [auto_round/data_type/int.py](auto_round/data_type/int.py)
- [auto_round/export/export_to_gguf/config.py](auto_round/export/export_to_gguf/config.py)
- [auto_round/export/export_to_gguf/convert.py](auto_round/export/export_to_gguf/convert.py)
- [auto_round/export/export_to_gguf/export.py](auto_round/export/export_to_gguf/export.py)
- [auto_round/export/export_to_gguf/packing.py](auto_round/export/export_to_gguf/packing.py)
- [auto_round/wrapper.py](auto_round/wrapper.py)
- [test/unit/common/algorithms/test_autocast_context.py](test/unit/common/algorithms/test_autocast_context.py)
- [test/unit/common/algorithms/test_signroundv2_loss.py](test/unit/common/algorithms/test_signroundv2_loss.py)

</details>



This document describes the internal architecture of the wrapper and tuning system in AutoRound. The system intercepts layer forward passes to apply learnable quantization parameters, which are optimized through sign-gradient descent or AdamRound to minimize quantization error.

---

## Purpose and Scope

The wrapper system enables AutoRound's core innovation: learning optimal quantization parameters through iterative optimization rather than using fixed heuristics. During the tuning phase (when `iters > 0`), linear and conv1d layers are temporarily wrapped with `WrapperLinear` objects.

**Key Components:**

- **WrapperLinear**: Intercepts layer forward passes to apply quantization logic, manage learnable parameters, and facilitate tuning [auto_round/wrapper.py:62-450]().
- **Learnable Parameters**: Includes rounding deltas (`value`), range scales (`min_scale`/`max_scale`), and bias offsets, all of which are updated by tuning [auto_round/wrapper.py:145-193]().
- **Sign-Gradient Descent**: The primary optimization mechanism implemented in `SignSGD`, which performs sign-based gradient updates for learnable parameters [auto_round/algorithms/quantization/sign_round/sign_sgd.py:18-100]().
- **AdamRound Optimizer**: An alternative optimizer that applies Adam-style updates to quantization parameters (available in SignRound variants).
- **SignRoundV2**: An optimized quantization and tuning approach with specialized wrappers that support double quantization and precomputed scales [auto_round/algorithms/quantization/sign_roundv2/quantizer.py:101-233]().
- **Block-wise Tuning System**: Layers are wrapped per block, tuned, and unwrapped, enabling efficient memory usage and localized quantization improvements.

---

## System Architecture

The following diagram maps the high-level tuning flow from the algorithm entry points through the wrapper system into learnable parameters and the optimization loop.

```mermaid
graph TB
    subgraph "Quantization Entry"
        Composer["AlgorithmComposer (algorithms/composer.py)"]
        BaseQuantizer["BaseQuantizer (algorithms/quantization/base.py)"]
    end

    subgraph "Wrapper System"
        WrapperBlock["wrapper_block() (wrapper.py)"]
        WrapperLinear["WrapperLinear (wrapper.py)"]
        SignRoundOptWrapper["SignRoundOptimizedWrapperLinear (sign_roundv2/quantizer.py)"]
        SignRoundDQWrapper["SignRoundDQWrapperLinear (sign_roundv2/quantizer.py)"]
    end

    subgraph "Learnable Parameters"
        RoundingDelta["value (rounding delta)"]
        MinMaxScale["min_scale / max_scale (range tuners)"]
        BiasTuning["bias_v (bias tuning)"]
    end

    subgraph "Optimization"
        MSELoss["MSE Loss against FP output"]
        SignSGD["SignSGD Optimizer (sign_sgd.py)"]
        AdamRoundOpt["AdamRound Optimizer"]
    end

    Composer --> BaseQuantizer
    BaseQuantizer --> WrapperBlock
    WrapperBlock --> WrapperLinear
    WrapperBlock --> SignRoundOptWrapper
    WrapperBlock --> SignRoundDQWrapper

    WrapperLinear --> RoundingDelta
    WrapperLinear --> MinMaxScale
    WrapperLinear --> BiasTuning

    WrapperLinear --> MSELoss
    MSELoss --> SignSGD
    MSELoss --> AdamRoundOpt
    SignSGD --> WrapperLinear
    AdamRoundOpt --> WrapperLinear
```

**Sources:**  
[auto_round/wrapper.py:62-450](), [auto_round/algorithms/quantization/sign_roundv2/quantizer.py:101-233](), [auto_round/algorithms/composer.py:94-200](), [auto_round/algorithms/quantization/base.py:37-145]()

---

## WrapperLinear Internals

`WrapperLinear` is a subclass of `torch.nn.Module` designed to wrap standard linear layers (e.g., `torch.nn.Linear`, `transformers.pytorch_utils.Conv1D`) to intercept the forward pass and enable quantization and tuning with learnable parameters.

### Initialization and Parameter Setup

- **Original Layer**: The wrapped layer is set as `self.orig_layer`.
- **Device Handling**: Tuned parameters are placed on a specified device (`self.device`), falling back on the original layer's tuning device if present.
- **Learnable Parameters Set**:
  - **Rounding Delta (`value`)**: Initialized as zeros with the same shape as the grouped and reshaped weights. This tensor controls learned rounding shifts per weight group.
  - **Weight Min/Max (`weight_min`, `weight_max`)**: Calculated clipping bounds based on the original weights, used for learnable min-max range scaling.
  - **Scale Parameters (`min_scale`, `max_scale`)**: Learnable scale factors initialized to 1.0, bounded usually between 0 and 1 to fine-tune the clipping range during optimization.
  - **Bias Tuning (`bias_v`)**: Learnable bias offsets enabled optionally to compensate rounding-induced bias shifts.
- The quantization function (`weight_quant_func`) is dynamically selected based on the data type and configured quantization scheme.

```python
class WrapperLinear(torch.nn.Module):
    def __init__(self, orig_layer, enable_minmax_tuning=True, enable_norm_bias_tuning=False, device="cpu", ...):
        ...
        self.weight_min = clamped minimum of grouped weight
        self.weight_max = clamped maximum of grouped weight
        self.value = torch.nn.Parameter(torch.zeros_like(weight_reshape))  # rounding delta
        self.min_scale = torch.nn.Parameter(torch.ones_like(weight_min))  # min scale tuning
        self.max_scale = torch.nn.Parameter(torch.ones_like(weight_max))  # max scale tuning
        if enable_norm_bias_tuning:
            self.bias_v = torch.nn.Parameter(torch.zeros_like(orig_layer.bias))
        ...
```

### Quantization and Forward Pass

The main forward path replaces the original weight with a quantized-dequantized version (QDQ) computed via the current parameters. The quantization function is called with parameters including the rounding delta and the adjusted clipping range computed with the learnable scales.

During forward:

- The wrapped weight is quantized and dequantized on-the-fly with the current quantization parameters.
- The output is computed as a regular linear or conv1d operation using the QDQ weight and optionally the tuned bias.

```mermaid
sequenceDiagram
    participant X as Input
    participant WL as WrapperLinear
    participant QF as quant_func
    participant Orig as orig_layer

    X->>WL: forward(x)
    WL->>WL: _qdq_weight(value, min_scale, max_scale)
    WL->>QF: quant_func(weight, value, min_scale, max_scale)
    QF-->>WL: qdq_weight, scale, zp
    WL->>Orig: linear/conv1d(x, qdq_weight, qdq_bias)
    Orig-->>WL: output
    WL->>X: output
```

- The method `_qdq_weight` in `WrapperLinear` uses the configured `weight_quant_func` to compute the quantized, dequantized weight tensor using the current rounding deltas and scaling parameters.
- The bias is optionally tuned by adding the learned `bias_v` during the forward pass.

### Parameter Constraints and Bounds

- Range scales are clipped between predefined bounds (typically between 0 and 1 or slightly extended for SignRoundV2) during forward to ensure stable quantization.
- The rounding delta is typically initialized to zero and updated by gradient methods.
- The bias tuning tensor is similarly constrained to small adjustments.

---

## Learnable Quantization Parameters

AutoRound employs the following learnable parameters in the wrapper to allow gradient-based tuning of quantization behavior:

| Parameter         | Description                                        | Purpose                       | Initialization                         |
|-------------------|--------------------------------------------------|-------------------------------|--------------------------------------|
| `value`           | Rounding perturbation delta tensor                | Fine-tune rounding decisions  | All zeros                            |
| `min_scale`       | Per-group clipping lower bound scale               | Adjust min weight clipping    | Ones (clipped during forward)        |
| `max_scale`       | Per-group clipping upper bound scale               | Adjust max weight clipping    | Ones (clipped during forward)        |
| `bias_v`          | Additive bias delta                                 | Bias correction after QDQ     | Zeros (optional)                      |

These parameters allow tuning to reduce quantization-induced error via gradient-based optimization.

---

## Sign-Gradient Descent and AdamRound Optimizers

### SignSGD (Sign-Gradient Descent)

- Implements optimization using the sign of the gradient, which is effective in tuning rounding directions and scales that are discrete or near-discrete.
- Used primarily for tuning the `value` rounding parameter in `WrapperLinear`.
- Updates clipping scales and bias vectors when enabled.
- Supports momentum and learning rate scheduling.
- Implements gradient accumulation and multi-GPU synchronization to optimize memory and speed.
- Configured via `SignRoundConfig` [auto_round/algorithms/quantization/sign_round/quantizer.py:45-170]() and optimized in `SignSGD` [auto_round/algorithms/quantization/sign_round/sign_sgd.py:18-100]().

### AdamRound Optimizer

- A variation using Adam optimizer behavior for better convergence on very low-bit configurations.
- Alternative to `SignSGD` when configured.
- Provides adaptive momentum and learning rate updates for parameters.
- Both optimizers interact tightly with the wrapper's learnable parameters and the block tuning loop.

---

## SignRoundV2 Wrappers

SignRoundV2 enhances the tuning system with specialized wrapper classes designed for optimized and double-quantized formats (especially GGUF).

### SignRoundOptimizedWrapperLinear

- Extends `WrapperLinear` for optimized symmetric quantization tuning.
- Uses `search_optimized_init_scale` to seed initial scaling parameters.
- Supports integration with AWQ prequantization clipping (`awq_clip_min` and `awq_clip_max`).
- Adjusts min/max scaling ranges to `[0.0, 2.0]` for tuning.
- Uses compiled quant functions when TorchScript compilation is enabled.
- Designed for INT, MX, NV data types (symmetric quant schemes) [auto_round/algorithms/quantization/sign_roundv2/quantizer.py:103-163]().

### SignRoundDQWrapperLinear

- Wraps layers with double quantization support (DQ), needed for GGUF block-type quant formats like `q4_k`, `q5_k`.
- Overrides standard min-max tuning, disabling it because scale tuning is handled differently.
- Maintains `prev_scale` and `prev_wmin` parameters to track previous DQ scale and minimum values.
- Implements DQ-specific quantization and dequantization logic leveraging `double_quant_tensor_sym_rtn` from `data_type.gguf`.
- Used only for relevant GGUF quantization formats [auto_round/algorithms/quantization/sign_roundv2/quantizer.py:164-233]().

---

## Block-wise Tuning Workflow

AutoRound's tuning happens on a per-block basis (blocks are contiguous transformer or conv layers) with the following workflow:

1. **Wrapping Layers**  
   - Target linear and conv1d layers within a block are replaced by `WrapperLinear` or related wrappers using the `wrapper_block` function [auto_round/wrapper.py:453-480]().

2. **Tuning Iterations**  
   - The quantization parameters in the wrappers are optimized by the selected optimizer (SignSGD or AdamRound) over `iters` iterations.
   - The optimizer minimizes the mean squared error between the quantized model block outputs and the original floating-point outputs.
   - Optionally, quantized inputs from previous blocks propagate for better error modeling.

3. **Best Checkpoint and Unwrapping**  
   - The best-performing quantization parameters (yielding minimal error) are checkpointed during tuning iterations.
   - After tuning, parameters are applied back to the original layer weights and biases.
   - The wrappers are removed, and the model restored to its original module hierarchy with tuned quantized weights.
   - The unwrapping is done via `unwrapper_block` and `unwrapper_layer` functions [auto_round/wrapper.py:550-568]().

---

## Summary Table: RTN vs SignRound Tuning

| Feature                     | RTN (Round to Nearest)         | SignRound Tuning (iters > 0)                  |
|-----------------------------|-------------------------------|-----------------------------------------------|
| **Quantization Method**     | Static, heuristic scale search | Learned rounding & scale via gradient tuning  |
| **Wrapper Usage**           | Optional (for optimized RTN)   | Mandatory (WrapperLinear for parameter tuning)|
| **Parameter Learning**      | None or minimal scale tuning    | Rounding delta, min/max scales, bias tuning    |
| **Optimizer**               | N/A or simple                  | SignSGD or AdamRound                           |
| **Performance**             | Faster, less memory-intensive  | Slower, higher accuracy                         |
| **Activation Quantization**| Typically disabled             | Enabled with learnable scale tuning             |

---

## Summary

The AutoRound wrapper and tuning system form the backbone of learnable quantization. The `WrapperLinear` provides a versatile interface that transparently manages quantized weights with learnable parameters. Optimization is predominantly driven by sign-gradient descent to efficiently tune rounding and clipping scales to minimize quantization error.

The SignRoundV2 variant and the AdamRound optimizer extend flexibility and accuracy, supporting complex quantization schemes like GGUF double quantization. The block-wise tuning workflow ensures efficient memory use and the ability to selectively refine model parts.

---

# Mermaid Diagram: Mapping Natural Language Concepts to Code Entities

```mermaid
graph TD
    subgraph "Wrapper and Tuning System"
        WrapperLinearClass["WrapperLinear (auto_round/wrapper.py)"]
        SignRoundQuantizerClass["SignRoundQuantizer (sign_round/quantizer.py)"]
        SignRoundV2Wrapper["SignRoundOptimizedWrapperLinear & SignRoundDQWrapperLinear (sign_roundv2/quantizer.py)"]
        SignSGDOptimizer["SignSGD (sign_round/sign_sgd.py)"]
        AdamRoundOptimizer["AdamRound Optimizer"]
        WrapperBlockFunc["wrapper_block() (wrapper.py)"]
        UnwrapperBlockFunc["unwrapper_block() (wrapper.py)"]
    end

    subgraph "Learnable Quant Params"
        RoundingDeltaVal["value (rounding delta)"]
        MinScaleVal["min_scale"]
        MaxScaleVal["max_scale"]
        BiasAdjustment["bias_v"]
    end

    WrapperBlockFunc --> WrapperLinearClass
    WrapperBlockFunc --> SignRoundV2Wrapper
    WrapperLinearClass --> RoundingDeltaVal
    WrapperLinearClass --> MinScaleVal
    WrapperLinearClass --> MaxScaleVal
    WrapperLinearClass --> BiasAdjustment
    WrapperLinearClass --> SignSGDOptimizer
    WrapperLinearClass --> AdamRoundOptimizer
    SignRoundQuantizerClass --> SignSGDOptimizer
    SignRoundQuantizerClass --> WrapperBlockFunc
    SignRoundQuantizerClass --> UnwrapperBlockFunc
```

---

**Sources:**  
[auto_round/wrapper.py:62-450, 453-480, 550-568](),  
[auto_round/algorithms/quantization/sign_round/quantizer.py:47-170](),  
[auto_round/algorithms/quantization/sign_roundv2/quantizer.py:101-233](),  
[auto_round/algorithms/quantization/sign_round/sign_sgd.py:18-100]()

---

# Mermaid Diagram: WrapperLinear Detailed Data Flow

```mermaid
stateDiagram-v2
    [*] --> Init
    state Init {
        direction LR
        W_reshape: Group and reshape orig_weight
        value: Init rounding delta (zeros)
        min_scale,max_scale: Init scale coefficients (ones)
        bias_v: Init bias delta (zeros if enabled)
        weight_quant_func: Setup quant function based on dtype
    }
    Init --> Forward
    state Forward {
        direction LR
        compute_clipped_scale: Clip min_scale and max_scale per bounds
        quantize_call: Call quant_func(weight, value, scales)
        qdq_compute: Obtain quantized-dequantized weights
        bias_add: Add bias_v if enabled
        orig_layer_call: Forward with qdq weights and bias
    }
    Forward --> [*]
```

---

# Notes

- The wrapper system is adaptable with support for multiple quantization schemes and device placements.
- Activation quantization support (`enable_act_quant`) is integrated within the wrapper for low-bit activation schemes.
- Support for DeepSpeed Linear variants and conv1d layers is included.

---

**Page authoring completed.**

---

# Page: Device Management

# Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/algorithms/block_runner.py](auto_round/algorithms/block_runner.py)
- [auto_round/auto_scheme/delta_loss.py](auto_round/auto_scheme/delta_loss.py)
- [auto_round/auto_scheme/gen_auto_scheme.py](auto_round/auto_scheme/gen_auto_scheme.py)
- [auto_round/auto_scheme/utils.py](auto_round/auto_scheme/utils.py)
- [auto_round/calibration/inputs.py](auto_round/calibration/inputs.py)
- [auto_round/context/model.py](auto_round/context/model.py)
- [auto_round/envs.py](auto_round/envs.py)
- [auto_round/modeling/fused_moe/moe_experts_interface.py](auto_round/modeling/fused_moe/moe_experts_interface.py)
- [auto_round/modeling/fused_moe/replace_modules.py](auto_round/modeling/fused_moe/replace_modules.py)
- [auto_round/utils/device_manager.py](auto_round/utils/device_manager.py)
- [auto_round/utils/disk_stream_util.py](auto_round/utils/disk_stream_util.py)
- [auto_round/utils/offload.py](auto_round/utils/offload.py)
- [docs/environments.md](docs/environments.md)
- [docs/environments_CN.md](docs/environments_CN.md)
- [test/unit/common/core/test_init.py](test/unit/common/core/test_init.py)
- [test/unit/common/utils/test_disk_stream_util.py](test/unit/common/utils/test_disk_stream_util.py)
- [test/unit/common/utils/test_offload_helpers.py](test/unit/common/utils/test_offload_helpers.py)
- [test/unit/test_cpu/models/test_fused_moe_detection.py](test/unit/test_cpu/models/test_fused_moe_detection.py)

</details>



This document describes AutoRound's device detection, automatic device mapping, memory estimation, offloading, disk streaming, and multi-GPU allocation strategies. It explains the implementation details, data flow, and key functions/classes involved in device management.

---

## Purpose and Scope

The device management system in AutoRound is responsible for:

- Detecting available compute devices (CPU, CUDA GPUs, Intel XPU, Habana HPU).
- Automatic and manual device mapping of model layers to devices, supporting multi-GPU allocation.
- Estimating memory usage to guide device mapping and prevent out-of-memory errors.
- Managing memory by clearing caches and monitoring usage for safe execution.
- Offloading model parts to CPU or disk to reduce RAM/GPU usage.
- Streaming large models from disk shard-wise for minimal memory footprint.

This module unifies these functions to enable efficient quantization and inference workflows on diverse hardware and large models.

Sources: [[auto_round/utils/device_manager.py:1-435](), [auto_round/utils/device.py:1-1480](), [auto_round/utils/offload.py:1-162](), [auto_round/utils/disk_stream_util.py:1-149]()]

---

## Device Detection System

### Overview

AutoRound provides an abstraction called `DeviceManager` alongside the `ARDevice` class that wraps device-specific implementations (CUDA, XPU, HPU, CPU). The detection system prioritizes devices in the order: HPU → CUDA → XPU → CPU.

The key detection function is `get_current_device_type()`, which probes available devices using PyTorch’s accelerator detection APIs augmented with custom heuristics for special devices like Habana HPU.

### Detection Flow

```mermaid
flowchart TD
    A["get_current_device_type()"] --> B{"Is HPU available (_hpu_available())?"}
    B -->|Yes| C["Return 'hpu'"]
    B -->|No| D{"Is torch.accelerator.available()?"}
    D -->|Yes| E["Return accelerator type (cuda/xpu/mps/npu)"]
    D -->|No| F["Check manual priority order: cuda, xpu, hpu"]
    F --> |Found| G["Return first available device type"]
    F --> |None| H["Return 'cpu'"]
```

This flow prioritizes Habana HPU since it is often out-of-tree and not yet fully integrated with PyTorch’s standard APIs. If PyTorch's accelerator types are available (Torch 2.6+), those are used preferentially.

### Key Classes and Functions

| Entity                  | Role                                     | Key Methods/Properties                                    |
|-------------------------|------------------------------------------|---------------------------------------------------------|
| `ARDevice`              | Backend-specific device wrapper          | `.empty_cache()`, `.device_id`, `.device_type`          |
| `DeviceManager`          | Global coordinator for device operations | `.detect_device_count()`, `.device`, `.device_type`     |
| `get_ar_device(name)`   | Factory for `ARDevice` instances          | Returns proper ARDevice instance for device type         |
| `get_current_device_manager()` | Returns current active device manager | Singleton pattern for managing current backend          |

Sources: [[auto_round/utils/device_manager.py:58-77](), [auto_round/utils/device_manager.py:113-143](), [auto_round/utils/device_manager.py:186-210](), [auto_round/utils/device_manager.py:273-288]()]

---

## Device Mapping Strategies

AutoRound supports flexible device mapping strategies for allocating model layers to devices.

### 1. Single Device Mapping

By default, all layers and operations run on a single detected device.

### 2. Manual Device Mapping

Users may manually specify layer-to-device assignments using `set_non_auto_device_map`, where each layer name maps directly to a device string.

### 3. Automatic Device Mapping (Multi-GPU Load Balancing)

When multiple GPUs are available, AutoRound uses an intelligent load-balancing algorithm implemented in `set_auto_device_map_for_block_with_tuning` to assign layers based on memory requirements and spatial continuity.

### Automatic Device Mapping Algorithm

```mermaid
flowchart TD
    start["Invoke set_auto_device_map_for_block_with_tuning(layers)"]
    start --> estimate["estimate_tuning_block_mem(layer) for each layer"]
    estimate --> get_mem["Query each device's available memory"]
    get_mem --> sort_layers["Sort layers descending by required memory"]
    sort_layers --> loop["For each layer in sorted order"]
    
    loop --> conditional{"Layer index < N_devices - 1?"}
    conditional -->|Yes| assign_high["Assign to higher-index device (cuda:2 > cuda:1 > cuda:0)"]
    conditional -->|No| score_devices["Calculate score for each device:"]
    score_devices --> mem_score["Memory score = available_memory / required_memory"]
    mem_score --> cont_score["Add continuity bonus (+1.0 if neighbor layer on same device)"]
    cont_score --> pick_device["Pick device with highest total score"]
    
    assign_high --> update_mem["Update device available memory"]
    pick_device --> update_mem
    update_mem --> end_loop["More layers?"]
    end_loop -->|Yes| loop
    end_loop -->|No| set_attr["Set tuning_device attribute on layers"]
    set_attr --> result["Return device map"]
```

This algorithm prefers assigning very large layers to less-parallel devices first and then scores devices for other layers combining memory availability and layer adjacency to minimize inter-device communication overhead.

Sources: [[auto_round/utils/device.py:958-1027](), [auto_round/utils/device.py:675-768]()]

---

## Memory Management

### Memory Clearing System

AutoRound centralizes memory clearing operations for multiple hardware backends through the `clear_memory()` function and the `ARDevice.empty_cache()` abstraction.

```mermaid
graph LR
    subgraph ApplicationAPI
        clearMem["clear_memory()"]
        clearMemThresh["clear_memory_if_reached_threshold()"]
    end
    
    subgraph BackendImpl
        cudaClear["ARDevice('cuda').empty_cache()"]
        xpuClear["ARDevice('xpu').empty_cache()"]
        cpuClear["gc.collect() + _force_trim_malloc()"]
    end
    
    clearMem --> cudaClear
    clearMem --> xpuClear
    clearMem --> cpuClear
    clearMemThresh --> clearMem
```

- `clear_memory()` triggers immediate cache eviction and memory freeing on the active device backend [[auto_round/utils/device_manager.py:421-435]().
- `clear_memory_if_reached_threshold()` monitors current usage and triggers clearing above a threshold (default 85%) [[auto_round/utils/device.py:452-492]().
- For CPU, it forces garbage collection and heap trimming.
- For CUDA and XPU, respective device caches are cleared.

This memory management minimizes fragmentation and helps avoid OOM errors during quantization.

Sources: [[auto_round/utils/device_manager.py:421-435](), [auto_round/utils/device.py:452-492]()]

---

## Memory Estimation

### Purpose

Before quantization and device mapping, AutoRound estimates per-layer memory usage to optimize device allocation and avoid memory overcommit. This is computed mainly in `estimate_tuning_block_mem`.

### Memory Estimation Components

```mermaid
graph TB
    input["Input: Block, input_ids, batch_size"]

    subgraph ParamsMem["Parameter Memory"]
        weightMem["Weight size (weight.nbytes)"]
        vTensor["V Tensor (times 2 multiplier)"]
        gradMem["Gradient storage (times 2 multiplier)"]
    end

    subgraph ActivationsMem["Activation Memory"]
        layerOutput["Output tensor size (batch * seqlen * out_features)"]
        moeRatio["Adjust with MoE ratio: active_experts / total_experts"]
    end

    subgraph AdditionalMem["Additional Buffers"]
        ioMem["Input/output tensors at block level"]
        xpuExtra["XPU extra buffer (+12GB) if applicable"]
    end

    input --> ParamsMem
    input --> ActivationsMem
    ParamsMem --> AdditionalMem
    ActivationsMem --> AdditionalMem
```

- **Parameter Memory** includes weights, gradient memory for rounding and backpropagation.
- **Activation Memory** varies with batch size and sequence length; for Mixture-of-Experts (MoE) layers, it's scaled by the ratio of active to total experts.
- **Additional Memory** includes input/output buffers and special platform overheads (XPU).

This allows informed device assignment given realistic memory costs.

Sources: [[auto_round/utils/device.py:855-956]()]

---

## CPU Offloading and Disk Streaming

When model sizes exceed available RAM or VRAM, AutoRound supports offloading and disk streaming to reduce memory footprint.

### OffloadManager

`OffloadManager` can offload any named module (block or layer) from GPU or CPU memory to:

- Disk (via temporary files),
- Or clear weights in-place (clean mode) and restore from original HF checkpoint later.

The offload manager intercepts forward passes and loads back required blocks on-demand.

### ShardWriter

The `ShardWriter` saves large model tensors into shards with heuristics to keep shard sizes manageable and adapts the number of shards based on model size and avg bit-rate requirements for quantization.

```mermaid
flowchart TD
    model["Model layers"] --> shardWriter["ShardWriter: save shards"]
    shardWriter --> offloadManager["OffloadManager"]
    offloadManager --> forwardPass["Intercept forward -> Load shards from disk"]
```

### Disk Streaming Utilities

The `SafetensorsIndex` class provides lazy, mmap-backed reads of tensors by name directly from safetensors checkpoint shards. This avoids reading the entire model into RAM at once and supports streaming one block at a time for scoring in quantization algorithms.

Sources: [[auto_round/utils/offload.py:1-162](), [auto_round/compressors/shard_writer.py:34-116](), [auto_round/utils/disk_stream_util.py:1-149]()]

---

## Platform-Specific Handling

### Habana HPU

AutoRound supports Habana’s HPU with two modes:

- **Lazy Mode (default)**: Compatible with older PyTorch versions and backend.
- **Compile Mode**: Newer mode requiring PyTorch 2.4+, activated by setting `PT_HPU_LAZY_MODE=0` and `PT_ENABLE_INT64_SUPPORT=1`. Offers better performance.

The switching logic handles PyTorch version checking and environment variable adjustments [[auto_round/utils/device.py:51-82]()].

### Intel XPU

Intel XPU devices require special handling due to memory management characteristics and some known issues (e.g., SDPA peak VRAM blow-up). AutoRound patches these via environment-configured workarounds like `patch_xpu_sdpa_drop_causal_mask`.

Additionally, an extra ~12GB buffer is considered during memory estimation to accommodate XPU specifics [[auto_round/utils/device.py:208-224]()].

---

# Diagram of Device Management System Entities and Data Flow

```mermaid
flowchart TB
    subgraph System
        A["User specifies model and device options"]
        B["DeviceManager"]
        C["ARDevice (CUDA/XPU/HPU/CPU)"]
        D["Model with layers"]
        E["Memory Estimation (estimate_tuning_block_mem)"]
        F["Device Mapping (set_auto_device_map_for_block_with_tuning)"]
        G["Memory Management (clear_memory, empty_cache)"]
        H["OffloadManager for CPU/Disk Offloading"]
        I["SafetensorsIndex for disk streaming"]

        A --> B
        B --> C
        C --> G
        D --> E
        E --> F
        F --> C
        F --> D
        H --> D
        I --> H
    end

    click B href ""
    click C href ""
    click D href ""
    click E href ""
    click F href ""
    click G href ""
    click H href ""
    click I href ""
```

---

# Mapping Natural Language Concepts to Code Entities

```mermaid
graph TD
    "Device detection" -->|"Function"| "get_current_device_type()"
    "Device detection" -->|"Class"| "DeviceManager"
    "Backend/device abstraction" -->|"Class"| "ARDevice"
    "Device mapping algorithm" -->|"Function"| "set_auto_device_map_for_block_with_tuning()"
    "Memory estimation for tuning" -->|"Function"| "estimate_tuning_block_mem()"
    "Memory clearing" -->|"Function"| "clear_memory()"
    "Memory clearing" -->|"Class method"| "ARDevice.empty_cache()"
    "CPU offloading" -->|"Class"| "OffloadManager"
    "Disk streaming" -->|"Class"| "SafetensorsIndex"
```

---

# Summary

AutoRound's device management subsystem is a crucial infrastructure layer enabling efficient quantization workflows on heterogeneous hardware. By combining smart device detection, automatic device-to-layer mapping enabled by memory estimation, offloading capabilities, and fine-tuned memory management, the system accommodates large models and diverse platforms transparently.

This design decouples hardware specifics from quantization algorithms, supporting smooth multi-GPU utilization, partial loading, and hardware-specific optimizations.

---

# Sources

- `auto_round/utils/device_manager.py:1-435`  
- `auto_round/utils/device.py:1-1480`  
- `auto_round/utils/offload.py:1-162`  
- `auto_round/utils/disk_stream_util.py:1-149`  
- `docs/environments.md:1-143`  
- `auto_round/modeling/fused_moe/replace_modules.py:1-164`

---

# Page: Special Model Handlers

# Special Model Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/modeling/fused_moe/gpt_oss.py](auto_round/modeling/fused_moe/gpt_oss.py)
- [auto_round/modeling/fused_moe/llama4.py](auto_round/modeling/fused_moe/llama4.py)
- [auto_round/modeling/fused_moe/qwen3_5_moe.py](auto_round/modeling/fused_moe/qwen3_5_moe.py)
- [auto_round/modeling/fused_moe/qwen3_omni.py](auto_round/modeling/fused_moe/qwen3_omni.py)
- [auto_round/modeling/fused_moe/qwen3_vl_moe.py](auto_round/modeling/fused_moe/qwen3_vl_moe.py)
- [auto_round/modeling/fused_moe/step3_5_moe.py](auto_round/modeling/fused_moe/step3_5_moe.py)
- [auto_round/modeling/fused_moe/utils.py](auto_round/modeling/fused_moe/utils.py)
- [auto_round/modeling/unfused_moe/deepseek_v3.py](auto_round/modeling/unfused_moe/deepseek_v3.py)
- [auto_round/modeling/unfused_moe/ernie4_5_moe.py](auto_round/modeling/unfused_moe/ernie4_5_moe.py)
- [auto_round/modeling/unfused_moe/glm_moe.py](auto_round/modeling/unfused_moe/glm_moe.py)
- [auto_round/modeling/unfused_moe/glm_moe_dsa.py](auto_round/modeling/unfused_moe/glm_moe_dsa.py)
- [auto_round/modeling/unfused_moe/glm_moe_light.py](auto_round/modeling/unfused_moe/glm_moe_light.py)
- [auto_round/modeling/unfused_moe/qwen3_moe.py](auto_round/modeling/unfused_moe/qwen3_moe.py)
- [auto_round/modeling/unfused_moe/qwen3_next.py](auto_round/modeling/unfused_moe/qwen3_next.py)

</details>



## Overview

The Special Model Handlers module is responsible for applying model-specific adaptations essential for successful quantization and tuning within AutoRound. This includes module replacements (notably for Mixture of Experts (MoE) fused weights), MoE fusion and unfusion mechanics, interfaces for fused MoE experts, and configuring layers that should be ignored during tuning or quantization.

This system addresses the architectural diversity across various model families, ensuring compatibility, efficiency, and correctness during quantization and inference phases.

**Sources:** [auto_round/special_model_handler.py:1-13](), [auto_round/modeling/fused_moe/replace_modules.py:1-60]()

---

## Architecture

The Special Model Handlers framework integrates deeply with the model loading and initialization process to apply transformations automatically where needed. The workflow includes:

- Identification of model type and architecture.
- Applying replacements for fused MoE modules with per-expert unfused modules.
- Registering model-specific ignore layer patterns.
- Handling model-specific input preparations for tuning on complex models like Gemma 4.

```mermaid
graph TB
    subgraph "Model Loading & Initialization"
        ModelLoad["BaseCompressor.__init__()<br>Loads model"]
        ResolveType["resolve_model_type()<br>Deterministic type resolver"]
    end
    
    subgraph "Matching & Adaptations"
        Matchers["Matcher Classes:<br>- ModelNameMatcher<br>- ArchitectureMatcher<br>- ModelTypeMatcher"]
        IgnoreLayers["_PRE_DEFINED_IGNORE_LAYERS Registry"]
        ReplacementApply["apply_replacements()<br>Replace fused MoE with unfused"]
        InputPrep["prepare_special_model_block_inputs()<br>Special input preps"]
    end
    
    subgraph "MoE Module Handling"
        FusedMoE["Original Fused MoE Module<br>(3D gate_up_proj)"]
        UnfusedMoE["Unfused Experts<br>(nn.Linear per expert)"]
        ForwardUtils["grouped_or_sequential_moe_forward()<br>Efficient MoE forward"]
    end

    ModelLoad --> ResolveType
    ResolveType --> Matchers
    Matchers --> IgnoreLayers
    Matchers --> ReplacementApply
    ReplacementApply --> UnfusedMoE
    UnfusedMoE --> ForwardUtils
    ModelLoad --> InputPrep
```

**Sources:**  
[auto_round/special_model_handler.py:43-114](),  
[auto_round/modeling/fused_moe/replace_modules.py:1-60](),  
[auto_round/modeling/fused_moe/utils.py:30-146]()

---

## Model Identification and Matcher System

### Model Type Resolution

The system determines the model type primarily by inspecting the `architectures` field of the model’s config, falling back to `model_type` where necessary. Some class names map to custom model types to enable specialized behaviors, e.g., "mimo_audio".

| Model Config Class Name     | Resolved Model Type |
|----------------------------|--------------------|
| `MiMoAudioModel`            | `mimo_audio`        |
| `MiMoAudioForCausalLM`      | `mimo_audio`        |

Resolvers ensure that handlers apply only when appropriate.

### Matcher Classes for Layer Ignoring and Adaptation

Matchers apply string or pattern matching to several model config fields.

| Matcher Class       | Property Checked        | Matching Logic                 |
|---------------------|------------------------|-------------------------------|
| ModelNameMatcher    | `config.name_or_path`    | exact, substring, regex match |
| ArchitectureMatcher | `config.architectures`   | regex on joined names         |
| ModelTypeMatcher    | `config.model_type`      | exact comparison              |

These matchers drive conditional adaptation including which layers to exclude during quantization.

**Sources:**  
[auto_round/special_model_handler.py:140-201](),  
[auto_round/utils/model.py:42-70]()

---

## MoE Module Replacement and Fused Expert Handling

### Problem Outline

MoE models often use fused 3D tensors for expert weights (e.g., `gate_up_proj` of shape `[num_experts, 2 * intermediate_size, hidden_size]`). This fused layout complicates quantization. The system replaces these fused modules with unfused individual `nn.Linear` layers for each expert to enable per-expert quantization support.

### Replacement Registry

AutoRound registers lazy loaders for known fused MoE model handlers in the registry `BUILTIN_MODULES`:

| Model Type       | Module Path                                  |
|------------------|----------------------------------------------|
| `llama4`         | `auto_round.modeling.fused_moe.llama4`       |
| `deepseek_v2`    | `auto_round.modeling.fused_moe.deepseek_v2`  |
| `qwen3_5_moe`    | `auto_round.modeling.fused_moe.qwen3_5_moe`  |
| `step3p5`        | `auto_round.modeling.fused_moe.step3_5_moe`  |
| `qwen3_omni_moe` | `auto_round.modeling.fused_moe.qwen3_omni`   |

This modularity enables easy addition of new MoE handlers.

### Replacement Workflow

The transformation flow for MoE modules during model update is:

```mermaid
graph LR
    UpdateModule["update_module()"]
    ApplyReplacements["apply_replacements()"]
    BaseRepl["ReplacementModuleBase Class"]
    LinearLoop["prepare_model_for_moe_quantization()"]
    FusedExperts["Original Fused MoE Block<br>(3D gate_up_proj)"]
    UnfusedExperts["Unfused Experts<br>(Per-expert nn.Linear modules)"]
    ShardWriter["ShardWriter._expand_fused_experts<br>(Expands during saving)"]
    SkipPrefixes["MOE_SKIP_PREFIXES<br>(Some models excluded from unfusing)"]
    
    UpdateModule --> ApplyReplacements
    ApplyReplacements --> LinearLoop
    LinearLoop --> FusedExperts
    FusedExperts --> UnfusedExperts
    UnfusedExperts -.implements.-> BaseRepl
    SkipPrefixes -.handled by.-> ShardWriter
```

### Efficient Expert Forward

To avoid performance and driver issues on some hardware (notably XPU), inference uses either:

- **Grouped GEMM path** (fast on CUDA) if experts expose gating hooks.
- **Sequential per-expert forward** (one sort gather + scatter, avoids per-expert gather kernels) on XPU or unsupported situations.

The function responsible for this adaptive dispatch is `grouped_or_sequential_moe_forward` (see utilities).

### Example Handler Summary

| Model            | Key Class                                  | Notes                                  |
|------------------|--------------------------------------------|----------------------------------------|
| Llama 4          | `SequentialLlama4TextMoe`                   | Custom splitting of fused weights      |
| Qwen3 Omni Thinker| `LinearQwen3OmniThinkerSparseMoeBlock`     | Unfused experts for thinker only       |
| Qwen3 5 Moe      | `LinearQwen3_5MoeSparseMoeBlock`            | Uses `SequentialQwen3_5MoeExperts`     |
| GPT OSS          | `SequentialGPTOSSMoE`                        | Expert gating custom (GLU style)        |
| Step3.5 Moe      | `LinearStep3p5MoEMLP`                        | Applies clamping gate/up activations    |

**Sources:**  
[auto_round/modeling/fused_moe/replace_modules.py:10-60](),  
[auto_round/modeling/fused_moe/utils.py:31-146](),  
[auto_round/modeling/fused_moe/llama4.py:30-133](),  
[auto_round/modeling/fused_moe/qwen3_omni.py:20-130](),  
[auto_round/modeling/fused_moe/qwen3_5_moe.py:20-129](),  
[auto_round/modeling/fused_moe/gpt_oss.py:15-152](),  
[auto_round/modeling/fused_moe/step3_5_moe.py:15-156]()

---

## Multimodal & Other Model-Specific Adaptations

### Batch Size Restrictions for MLLMs

Certain multimodal large language models (MLLMs) require batch size 1 during calibration to avoid tensor mismatch errors. These restrictions are cataloged in the list `mllms_with_limited_bs`, which includes models like:

- `llava`
- `qwen2_vl`
- `mimo_audio`
- `qwen3_omni_moe`

### Input Normalization for Gemma 4

Gemma 4 models require input tensors (e.g., `position_embeddings`, `shared_kv_states`, or `rotary_emb`) to be normalized to the sequence length of hidden states. The helper `_normalize_gemma4_per_layer_input` pads or truncates to the right length, ensuring consistent replay inputs for block-wise tuning.

### MLLM Text Mode Support

Some MLLMs only support calibration on text-only datasets. The system maintains flags for models that support or exclude strict text-only mode calibration, informing tuning logic.

| Support Type           | Models                                        |
|-----------------------|----------------------------------------------|
| Supported Text-Only   | `phi3_v`, `llava`, `qwen2_vl`, `internvl_chat`, `gemma3`, `mimo_audio`, `qwen3_omni_moe` |
| Not Supported         | `mllama`, `mistral3_2`                        |

**Sources:** [auto_round/special_model_handler.py:20-92]()

---

## Predefined Ignore Layers

### Purpose

AutoRound selectively disables quantization tuning on layers known to cause issues or be incompatible with certain inference scenarios. These layers are specified by model name or pattern in `_PRE_DEFINED_IGNORE_LAYERS`.

### Definition & Lookup Flow

```mermaid
graph TB
    RulesRegistry["_PRE_DEFINED_IGNORE_LAYERS Registry"]
    Lookup["get_predefined_ignore_layers(model)"]
    Iterate["For rule in Registry:"]
    MatcherCheck["Matcher(rule.pattern)(model) ?"]
    AddLayer["Add rule.ignore_layers to ignore list"]
    
    RulesRegistry --> Lookup
    Lookup --> Iterate
    Iterate --> MatcherCheck
    MatcherCheck --Yes--> AddLayer
```

### Notable Rules

| Pattern            | Layers to Ignore     | Rationale                          |
|--------------------|---------------------|----------------------------------|
| `.*Qwen3.*Moe`     | `mlp.gate`          | Avoid routing layer tuning issues |
| `Longcat`          | `classifier`        | Avoid downstream weight calls    |
| `Glm4MoeLite`      | `layers.{i}.mlp`    | Dynamic based on config           |

These layers are excluded automatically to maintain tuning stability.

**Sources:** [auto_round/special_model_handler.py:266-285]()

---

## Utility Functions

### Parameter Cleanup

`clean_module_parameter()` empties the data of a parameter instead of detaching and deleting directly, preserving module state and references, e.g., for tied embeddings.

### Model Materialization

`materialize_model_()` moves model weights from "meta" device placeholders to actual computing devices after replacing modules.

### Input Preparation for Special Blocks

`prepare_special_model_block_inputs()` rewrites per-block inputs during replay to handle complex shared states, e.g., `shared_kv_states` for Gemma 4.

### Fused Expert Tensor Splitting

The function `split_fused_expert_tensors()` detects checkpoint parameters in fused 3-D shape and splits them into separate 2-D tensors per expert (e.g., splitting `gate_up_proj` into `gate_proj` and `up_proj`). This supports loading fused MoE checkpoints into quantizable unfused modules.

**Sources:**  
[auto_round/utils/model.py:79-104](),  
[auto_round/modeling/fused_moe/replace_modules.py:130-153](),  
[auto_round/special_model_handler.py:95-133](),  
[auto_round/utils/missing_tensors.py:85-172]()

---

# Mapping Natural Language Models and MoE Concepts to Code Entities

### Model Handler Identification to Replacement Classes

```mermaid
graph TD
    "ModelType & Config" -->|"Determined by<br>resolve_model_type()"| "Special Model Handlers"
    "Special Model Handlers" -->|"Triggers"| "apply_replacements() in replace_modules.py"
    "apply_replacements()" -->|Instantiates| "ReplacementModuleBase subclasses"
    subgraph MoE Model Examples
        llama4["SequentialLlama4TextMoe<br>(llama4)"]
        qwen3_5["LinearQwen3_5MoeSparseMoeBlock<br>(qwen3_5_moe)"]
        qwen3_omni["LinearQwen3OmniThinkerSparseMoeBlock<br>(qwen3_omni_moe)"]
        gpt_oss["SequentialGPTOSSMoE<br>(gpt_oss)"]
    end
    "ReplacementModuleBase subclasses" --> llama4
    "ReplacementModuleBase subclasses" --> qwen3_5
    "ReplacementModuleBase subclasses" --> qwen3_omni
    "ReplacementModuleBase subclasses" --> gpt_oss
```

**Sources:** [auto_round/special_model_handler.py:43-114](), [auto_round/modeling/fused_moe/replace_modules.py:20-60](), [auto_round/modeling/fused_moe/llama4.py:30-133](), [auto_round/modeling/fused_moe/qwen3_5_moe.py:20-129]()

---

### MoE Forwarding Implementation and Utilities

```mermaid
graph TD
    "MoE Fused Experts" -->|"Unfused as"| "Per-expert nn.Linear modules"
    "Per-expert nn.Linear modules" -->|"Forward using"| "grouped_or_sequential_moe_forward()"
    "grouped_or_sequential_moe_forward()" -->|"May use"|"grouped_linear_experts_forward() (CUDA optimized)"
    "grouped_or_sequential_moe_forward()" -->|"Or fallback to"| "sequential_moe_forward() (single sort gather/scatter)"
    "sequential_moe_forward()" --> "Avoids XPU gather kernel bugs"
```

**Sources:** [auto_round/modeling/fused_moe/utils.py:40-146]()

---

# Conclusion

Special Model Handlers provide crucial adaptations enabling AutoRound to support a wide variety of transformer and MoE architectures with complex fused modules. Module replacement from fused to unfused, efficient expert forwarding methods, and precise layer exclusion configurations enable robust quantization and tuning. The system cleanly integrates with model loading and supports extensions for future model types.

This foundational layer enables other AutoRound pipeline modules, such as algorithm transforms, data types, and backend inference, to reliably and efficiently work with specialized models including MoE and multimodal architectures.

---

# References and File Sources

- [auto_round/special_model_handler.py:1-201, 203-285]()
- [auto_round/modeling/fused_moe/replace_modules.py:1-60, 130-153]()
- [auto_round/modeling/fused_moe/utils.py:20-146]()
- [auto_round/modeling/fused_moe/llama4.py:30-133]()
- [auto_round/modeling/fused_moe/qwen3_5_moe.py:20-129]()
- [auto_round/modeling/fused_moe/qwen3_omni.py:20-130]()
- [auto_round/modeling/fused_moe/gpt_oss.py:15-152]()
- [auto_round/modeling/fused_moe/step3_5_moe.py:15-156]()
- [auto_round/utils/model.py:42-104]()
- [auto_round/utils/missing_tensors.py:85-172]()

---

# Page: QBits and ARK Implementation

# QBits and ARK Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/compressors/mllm/dataset.py](auto_round/compressors/mllm/dataset.py)
- [auto_round_extension/ark/auto_round_kernel/__init__.py](auto_round_extension/ark/auto_round_kernel/__init__.py)
- [auto_round_extension/ark/auto_round_kernel/ark.cpp](auto_round_extension/ark/auto_round_kernel/ark.cpp)
- [auto_round_extension/ark/auto_round_kernel/sdpa.cpp](auto_round_extension/ark/auto_round_kernel/sdpa.cpp)
- [auto_round_extension/ark/auto_round_kernel/torch_sdpa_patch.py](auto_round_extension/ark/auto_round_kernel/torch_sdpa_patch.py)
- [auto_round_extension/ark/auto_round_kernel/wrapper/include/cpu_wrapper.hpp](auto_round_extension/ark/auto_round_kernel/wrapper/include/cpu_wrapper.hpp)
- [auto_round_extension/ark/auto_round_kernel/wrapper/include/stla/xe_sage_fwd_kernel.hpp](auto_round_extension/ark/auto_round_kernel/wrapper/include/stla/xe_sage_fwd_kernel.hpp)
- [auto_round_extension/ark/auto_round_kernel/wrapper/include/stla/xe_sagev1_fwd_mainloop.hpp](auto_round_extension/ark/auto_round_kernel/wrapper/include/stla/xe_sagev1_fwd_mainloop.hpp)
- [auto_round_extension/ark/auto_round_kernel/wrapper/include/stla/xe_sdpa_fwd_mainloop.hpp](auto_round_extension/ark/auto_round_kernel/wrapper/include/stla/xe_sdpa_fwd_mainloop.hpp)
- [auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_s8_wrapper.hpp](auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_s8_wrapper.hpp)
- [auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_tla_common.hpp](auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_tla_common.hpp)
- [auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_tla_dense_gemm.hpp](auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_tla_dense_gemm.hpp)
- [auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_tla_s8_gemm.hpp](auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_tla_s8_gemm.hpp)
- [auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_tla_sdpa.hpp](auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_tla_sdpa.hpp)
- [auto_round_extension/ark/auto_round_kernel/wrapper/include/xpu_wrapper.hpp](auto_round_extension/ark/auto_round_kernel/wrapper/include/xpu_wrapper.hpp)
- [auto_round_extension/ark/auto_round_kernel/wrapper/test/test_sdpa.hpp](auto_round_extension/ark/auto_round_kernel/wrapper/test/test_sdpa.hpp)
- [auto_round_extension/ark/setup.py](auto_round_extension/ark/setup.py)
- [auto_round_extension/ark/test/test_matmul.py](auto_round_extension/ark/test/test_matmul.py)
- [auto_round_extension/ark/test/test_sage_dynquant.py](auto_round_extension/ark/test/test_sage_dynquant.py)
- [auto_round_extension/ark/test/test_sdpa.py](auto_round_extension/ark/test/test_sdpa.py)
- [auto_round_extension/ark/test/test_sdpa_parity.py](auto_round_extension/ark/test/test_sdpa_parity.py)
- [auto_round_extension/ark/test/test_weightonly.py](auto_round_extension/ark/test/test_weightonly.py)
- [auto_round_extension/ark/test/ut_utils.py](auto_round_extension/ark/test/ut_utils.py)
- [auto_round_extension/torch/qlinear_torch.py](auto_round_extension/torch/qlinear_torch.py)
- [auto_round_extension/torch/qlinear_torch_zp.py](auto_round_extension/torch/qlinear_torch_zp.py)

</details>



## Purpose and Scope

This page details the implementation of the **QBits** quantization system and the **ARK (Auto Round Kernel)** backend kernel extensions in AutoRound. It covers ARK's high-performance SYCL/XPU/CPU kernels, Triton-based kernels, SDPA/sparse attention kernels, and the torch-based `QuantLinear` implementations. The focus is on how these components work together to deliver efficient low-bit quantized inference, including kernel support, data flow, packing schemes, and device integration.

---

## ARK Backend: Overview and Architecture

The ARK backend is a critical component providing optimized quantized linear algebra operations for Intel hardware platforms including CPUs and XPUs (Intel Arc GPUs). It leverages low-bit matrix multiplication kernels with multi-bit quantization schemes and supports complex attention operations like SDPA and Mixture-of-Experts (MoE).

### Key Characteristics of ARK
- Supports a wide range of bit precisions: from 1-bit up to 8-bit and FP8/FP4 formats.
- Uses Intel's BesTLA (formerly low-bit accelerations) and oneDNN libraries for backend computations.
- Employs SYCL and oneAPI for cross-platform hardware acceleration on XPUs.
- Provides fast packing and unpacking routines for quantized weights.
- Implements efficient prefill (batch) and decode (incremental) paths for transformers' attention with scaled dot-product attention (SDPA).
- Contains MoE specific kernel implementations enabling grouped GEMMs for expert routing.

### ARK Software Stack

```mermaid
graph TD
    subgraph Python_API["Python API (qlinear.py)"]
        QL["QuantLinear (ARK native)"]
        QLG["QuantLinearGPTQ"]
        QLAWQ["QuantLinearAWQ"]
    end

    subgraph Cpp_ARKExt["ARK Extension Core (ark.cpp)"]
        ARK_API["ark::woqgemm"]
        ARK_REPACK["ark::repack_quantized_weight / unpack_weight"]
        ARK_SDPA["ark::sdpa"]
        ARK_MOE["ark::moe_gemm / moe_gemm_decode"]
    end

    subgraph Kernel_Wrapper["Backend Wrappers (wrapper/include)"]
        XPUW["XpuWrapper (SYCL TLA)"]
        CPUW["CpuWrapper (BesTLA)"]
        DNNLW["DnnlWrapper (oneDNN)"]
    end

    subgraph Libraries["Underlying Libraries"]
        BTLA["BesTLA"]
        DNNL["oneDNN"]
        SYCL["SYCL / SYCL-TLA"]
    end

    QL --> ARK_API
    QLG --> ARK_API
    QLAWQ --> ARK_API

    ARK_API --> XPUW
    ARK_API --> CPUW
    XPUW --> BTLA
    CPUW --> BTLA
    ARK_API --> DNNLW
    DNNLW --> DNNL

    ARK_SDPA --> SYCL
    ARK_MOE --> SYCL
```

*Diagram: ARK backend architecture depicting Python classes, C++ extension APIs, hardware wrappers, and underlying libraries.*

Sources:  
[auto_round_extension/ark/auto_round_kernel/ark.cpp:15-90](),  
[auto_round_extension/ark/auto_round_kernel/wrapper/include/xpu_wrapper.hpp:20-140](),  
[auto_round_extension/ark/README.md:15-62]()

---

## ARK Data Types and Tensor Layouts

ARK defines a set of internal constants for data types, extending PyTorch dtypes with custom low-bit representations (e.g., int2-int8, float8 variants). The mapping between PyTorch and ARK dtypes happens via `cvt_dtype` and `cvtstr_dtype`.

Tensor layouts for attention follow the conventions:

| Layout | Shape        | Explanation             |
|--------|--------------|-------------------------|
| HND    | [B, H, S, D] | Batch, Heads, SeqLen, Dim |
| NHD    | [B, S, H, D] | Batch, SeqLen, Heads, Dim |

ARK validates that tensors have canonical strides to match the layout since backend kernels rely on packed contiguous strides for correctness and performance.

Sources:  
[auto_round_extension/ark/auto_round_kernel/__init__.py:34-188]()

---

## ARK Kernel Extensions for Quantized GEMM

The core ARK kernels exposed from C++ (ark.cpp) perform quantized GEMM operations supporting various weight and compute types.

### Core Kernel Functions

- `ark::woqgemm`: Primary low-bit weight-only GEMM function. Accepts activations, packed quantized weights, biases, and parameters to perform a quantized matrix multiplication optimized for the hardware backend (CPU/XPU) [auto_round_extension/ark/auto_round_kernel/ark.cpp:93-118]().

- `ark::repack_quantized_weight`: Converts raw quantized weight representation along with scales and zero-points into a packed internal ARK blob optimized for fast GEMM [auto_round_extension/ark/auto_round_kernel/ark.cpp:120-129]().

- `ark::unpack_weight`: Reverses packed ARK quantized weights back into a dense tensor for debugging/verification or fallback [auto_round_extension/ark/auto_round_kernel/ark.cpp:130-140]().

### Kernel Selection

- For XPU, `ark::woqgemm` dispatches to SYCL-based kernels via `XpuWrapper`.
- For CPU, it calls into BesTLA-backed routines.
- When enabled, oneDNN GEMMs are used for certain data types (`DnnlWrapper::gemm`).

Sources:  
[auto_round_extension/ark/auto_round_kernel/ark.cpp:60-120](),  
[auto_round_extension/ark/auto_round_kernel/wrapper/include/xpu_wrapper.hpp:40-180]()

---

## QuantLinear Implementations

AutoRound provides multiple `QuantLinear` class variants implementing quantized linear layers:

### 1. Torch-based QuantLinear (`auto_round_extension/torch/qlinear_torch.py`)

- Pure PyTorch module supporting bit widths: 2, 3, 4, 5, 6, 7, 8 bits.
- Supports generic bit packing for 5-7 bits via a bit-stream packing scheme, and optimized hand-rolled packing for 2, 3, 4, 8 bits.
- Packs weights into compressed int32 tensors with rows representing groups of packed weights.
- Performs unpack + `torch.matmul` for inference.
- Designed for portability and fallback when ARK native extension is not available.

```python
# Example packing snippet from qlinear_torch.py
intweight = intweight.reshape(-1, intweight.shape[1] // 32 * self.bits, 32 // self.bits)
order_map = torch.arange(0, 32 // self.bits, device=device) * self.bits
intweight = intweight << order_map
intweight = torch.sum(intweight, dim=-1)
self.qweight = intweight.t().contiguous().to("cpu")
```

- 3-bit packing is special-cased with a custom `_wf_3bits` tensor to manage bit boundaries [auto_round_extension/torch/qlinear_torch.py:30-44, 120-174]().

### 2. Torch QuantLinear with Zero Points (`auto_round_extension/torch/qlinear_torch_zp.py`)

- Similar to the Torch variant but supports explicit zero-points stored alongside scales.
- Implements GPTQ zero-point conventions (e.g., zero point minus one).
- Performs customized packing/unpacking reflecting zero-point handling.

### 3. Triton-based QuantLinear (`auto_round_extension/triton/qlinear_tritonv2.py`)

- Uses Triton JIT kernels for on-GPU dequantization and matmul.
- Optimized for CUDA and Intel XPU environments.
- Kernel `quant_matmul_248` unpacks 2/4/8-bit quantized weights in kernel and multiplies with activations.

```mermaid
sequenceDiagram
    participant Forward as QuantLinear.forward
    participant KernelLogic as QuantLinearFunction.apply
    participant TritonKernel as quant_matmul_248 (Triton kernel)

    Forward->>KernelLogic: Inputs x, qweight, scales, qzeros, g_idx, bits
    KernelLogic->>TritonKernel: Launch (grid M, N)
    TritonKernel->>TritonKernel: Unpack qweight and qzeros using bit-shifts and masks
    TritonKernel->>TritonKernel: Dequantize weights = (qweight - qzeros) * scale
    TritonKernel->>TritonKernel: Perform dot product with input x
    TritonKernel->>Forward: Return output tensor
```

*Diagram: Data flow inside Triton-based QuantLinear dequantization and GEMM.*

Sources:  
[auto_round_extension/torch/qlinear_torch.py:50-174](),  
[auto_round_extension/torch/qlinear_torch_zp.py:40-160](),  
[auto_round_extension/triton/qlinear_tritonv2.py:140-185]()

---

## Advanced Attention Kernels: SDPA and Sparse Attention

ARK provides highly optimized scaled dot-product attention (SDPA) kernels implemented for Intel XPUs, built on SYCL and Cutlass frameworks.

### Features

- Supports head dimension sizes of 64, 96, 128, 192, etc.
- Handles causal/non-causal attention, masked/unmasked, variable-length sequences.
- Supports floating-point types (FP16/BF16) and INT8 quantized weights.
- Implements fastest prefill kernels for batch mode transformer attention.
- The kernel selection is managed dynamically based on dtype, layout, and execution mode.

### Kernel Selection Example

A launcher selector `select_prefill_launcher` chooses kernel implementations:

```c++
KernelLauncher select_prefill_launcher(BTLA_DTYPE dtype, int head_dim, bool is_causal, bool has_mask, bool is_varlen)
```

- Provides pointers to specialized kernel functions compiled for specific head sizes and conditions.
- Used in SDPA prefill routines.

Sources:  
[auto_round_extension/ark/auto_round_kernel/sdpa.cpp:10-165](),  
[auto_round_extension/ark/auto_round_kernel/wrapper/include/stla/xe_sage_fwd_kernel.hpp:30-167](),  
[auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_tla_sdpa.hpp:50-130]()

---

## Mixture-of-Experts (MoE) Kernels

ARK implements MoE kernels optimized for Intel XPUs leveraging SYCL-TLA.

### Core MoE Calls

- `moe_gemm`: Grouped GEMM for the prefill phase; dispatches batched expert GEMMs.
- `moe_gemm_decode`: Optimized GEMV for the decode phase where tokens per expert are small; supports FP16/BF16/int4/int8.
- Supports both symmetric and asymmetric quantization with per-group scales and zero-points.

### MoE Workflow Highlights

- Activation and weight buffers are arranged to conform to the expected layout:
  - Activations shape: `[total_tokens, K]`
  - Weights shape (quantized): `[num_experts, N, K_packed]` for packed int4/int8 or `[num_experts, K, N]` for FP16/BF16
- Scales and zeros buffers adjust for quantization parameters per expert.
- Optimal kernel dispatch respects data types and quantization schemes using runtime context.

Sources:  
[auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_tla_common.hpp:20-130]()

---

## Environmental and Hardware Configuration

ARK uses environment variables and runtime detection to configure kernel selection and execution.

### Important Environment Variables

- `IGC_RemoveUnusedIdImplicitLocalIDs=0`: Ensures Intel GPU compiler does not remove unused implicit local IDs, preventing regressions in SYCL kernels [auto_round_extension/ark/auto_round_kernel/__init__.py:15-27]().

- `ARK_DNNL`: Enables oneDNN accelerated kernels on CPU or fallback to SYCL kernels [auto_round_extension/ark/setup.py:100-110]().

- `ARK_SYCL_TARGET`: Allows overriding automatic SYCL target detection, e.g., for Intel GPUs like `intel_gpu_bmg_g31` or `intel_gpu_pvc` [auto_round_extension/ark/setup.py:110-175]().

### Hardware Detection

- SYCL target is detected by querying `torch.xpu` device properties or executing commands like `xpu-smi` or `sycl-ls` [auto_round_extension/ark/setup.py:110-175]().

- The oneAPI compiler version is detected to enable/disable SYCL TLA kernel usage based on version thresholds [auto_round_extension/ark/setup.py:60-110]().

---

## Summary Table of Implementations and Supported Features

| Component                 | Backend            | Supported Bitwidths                | Platform            | Notes                          |
|---------------------------|--------------------|----------------------------------|---------------------|--------------------------------|
| ARK C++ Kernels           | Native C++ (SYCL)  | 2,4,8-bit, INT1-INT8, FP8, FP4   | CPU, XPU            | Low-bit WOQ GEMM, SDPA, MoE    |
| Torch QuantLinear          | PyTorch            | 2-8 bits (incl. 3,5,6,7 generic) | CPU, GPU            | Pure Torch fallback             |
| Torch QuantLinear ZP       | PyTorch            | Same as Torch but with zero-points | CPU, GPU            | GPTQ-style zero-point handling |
| Triton QuantLinear         | Triton CUDA/XPU    | 2, 4, 8 bits                     | CUDA, XPU           | JIT kernel dequant+matmul      |
| SDPA Kernel                | SYCL TLA           | FP16, BF16, INT8                 | XPU                 | Optimized scaled dot-product   |
| MoE GEMM/Decode kernels    | SYCL TLA           | FP16, BF16, INT4, INT8, FP8     | XPU                 | Grouped GEMMs for experts      |

---

## References to Key Files and Lines

| Area                          | File Path / Lines                                       |
|-------------------------------|--------------------------------------------------------|
| ARK Backend Initialization    | `auto_round_extension/ark/auto_round_kernel/__init__.py:1-202` |
| Core C++ Kernels (GEMM)       | `auto_round_extension/ark/auto_round_kernel/ark.cpp:15-160`    |
| XPU Wrapper and Pack Size     | `auto_round_extension/ark/auto_round_kernel/wrapper/include/xpu_wrapper.hpp:40-180` |
| Torch QuantLinear (QBits)     | `auto_round_extension/torch/qlinear_torch.py:30-174`           |
| Torch QuantLinear (ZP)        | `auto_round_extension/torch/qlinear_torch_zp.py:20-167`        |
| Triton QuantLinear            | `auto_round_extension/triton/qlinear_tritonv2.py:140-185`      |
| SDPA Kernel Launchers         | `auto_round_extension/ark/auto_round_kernel/sdpa.cpp:10-165`   |
| SYCL TLA MoE Kernels          | `auto_round_extension/ark/auto_round_kernel/wrapper/include/sycl_tla_common.hpp:20-130` |
| Setup and SYCL Target Detection| `auto_round_extension/ark/setup.py:60-178`                 |

---

This page provides thorough technical details on QBits quantization and ARK kernel implementations within AutoRound for both CPU and Intel's heterogeneous platforms, encompassing kernel design, data layout, packing, and execution flow.

---

# Page: vLLM MoE Integration

# vLLM MoE Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/context/model.py](auto_round/context/model.py)
- [auto_round/experimental/attention.py](auto_round/experimental/attention.py)
- [auto_round/experimental/kv_cache.py](auto_round/experimental/kv_cache.py)
- [auto_round/experimental/qmodules/base.py](auto_round/experimental/qmodules/base.py)
- [auto_round/experimental/qmodules/fp8_static.py](auto_round/experimental/qmodules/fp8_static.py)
- [auto_round/experimental/utils.py](auto_round/experimental/utils.py)
- [auto_round/modeling/fused_moe/moe_experts_interface.py](auto_round/modeling/fused_moe/moe_experts_interface.py)
- [auto_round/modeling/fused_moe/replace_modules.py](auto_round/modeling/fused_moe/replace_modules.py)
- [auto_round/utils/disk_stream_util.py](auto_round/utils/disk_stream_util.py)
- [test/integration/test_cpu/test_inc_calib_dataset.py](test/integration/test_cpu/test_inc_calib_dataset.py)
- [test/integration/test_cpu/test_inc_static_attn.py](test/integration/test_cpu/test_inc_static_attn.py)
- [test/unit/common/advanced/test_low_precision_input_model.py](test/unit/common/advanced/test_low_precision_input_model.py)
- [test/unit/common/utils/test_disk_stream_util.py](test/unit/common/utils/test_disk_stream_util.py)
- [test/unit/test_cpu/export/test_llmc_format.py](test/unit/test_cpu/export/test_llmc_format.py)
- [test/unit/test_cpu/models/test_fused_moe_detection.py](test/unit/test_cpu/models/test_fused_moe_detection.py)

</details>



This page documents the integration of AutoRound quantization with vLLM's Mixture-of-Experts (MoE) inference system, focusing on MXFP4 (4-bit floating point) quantized expert weights. It covers the implementation of MXFP4 MoE layers for vLLM, weight unpacking strategies, fused expert execution, and out-of-tree patches for vLLM.

For general quantization information, see [Quantization Schemes (4.1)] and for inference backend selection, see [Backend Selection (10.1)]. For format export specifics, see [LLM-Compressor Format (9.6)].

---

## Purpose and Architectural Overview

AutoRound enhances vLLM's MoE inference by integrating MXFP4 quantized expert weights, enabling efficient and accurate inference of quantized MoE models. The key component is the class `AutoRoundMoEMethodMXFp4Impl`, which bridges AutoRound quantization with vLLM's MoE inference kernels, handling multiple experts and their quantized weights efficiently.

The integration patches vLLM's `AutoRoundConfig` at import to register its MoE method, enabling vLLM to instantiate MoE layers that use quantized weights and specialized execution paths.

### Component Interaction Diagram

```mermaid
graph TB
    subgraph "AutoRound Extension [auto_round_ext.py]"
        ARConfig["AutoRoundExtensionConfig"]
        Registry["vLLM Quantization Registry"]
    end

    subgraph "MoE Method Dispatch [quant_method_moe.py]"
        MoEMethod["AutoRoundMoEMethod"]
        MXFp4Impl["AutoRoundMoEMethodMXFp4Impl"]
    end

    subgraph "Weight Management [moe_impl_mxfp4.py]"
        PackedWeights["Packed Weights<br/>w13_weight_packed, w2_weight_packed"]
        WeightScales["Scales<br/>w13_weight_scale, w2_weight_scale"]
    end

    subgraph "Unpacking Strategies"
        StrategyEmulation["Direct MXFP4 Emulation<br/>run_mxfp4_emulations()"]
        StrategyUnpackFP8["Unpack to FP8<br/>VLLM_MXFP4_PRE_UNPACK_TO_FP8"]
    end

    Registry --> ARConfig
    ARConfig -- "get_quant_method()" --> MoEMethod
    MoEMethod -- "get_moe_method()" --> MXFp4Impl

    MXFp4Impl -- "create_weights()" --> PackedWeights
    MXFp4Impl -- "create_weights()" --> WeightScales

    PackedWeights --> StrategyEmulation
    PackedWeights --> StrategyUnpackFP8
```

**Phases**:
1. **Weight Creation**: Packed MXFP4 weights and scales are created and registered as model parameters.
2. **Weight Processing**: Weights are optionally unpacked to FP8 or bfloat16 tensors depending on environment configuration.
3. **Inference Execution**: Execution follows either a modular fused MoE kernel path or a static expert-by-expert path.

Sources: [auto_round_extension/vllm_ext/auto_round_ext.py:31-85](), [auto_round_extension/vllm_ext/quant_method_moe.py:26-36](), [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:57-81]()

---

## MXFP4 Quantized MoE Weight Representation

AutoRound stores expert weights in MXFP4 packed format consisting of 4-bit floating-point values packed into `uint8` tensors. 

### Expert Weight Tensors

| Tensor Name           | Shape                         | Type           | Description                             |
|----------------------|-------------------------------|----------------|-------------------------------------|
| `w13_weight_packed`   | (E, 2 * IN, H/2)              | uint8          | Packed MXFP4 values for W1 and W3    |
| `w2_weight_packed`    | (E, H, IN/2)                  | uint8          | Packed MXFP4 values for W2            |
| `w13_weight_scale`    | (E, 2 * IN, H/32)             | uint8 (E8M0)   | Scales for W1 and W3 in E8M0 format   |
| `w2_weight_scale`     | (E, H, IN/32)                 | uint8 (E8M0)   | Scales for W2 in E8M0 format          |
| `w13_bias`            | (E, 2 * IN)                   | bfloat16       | Optional bias for W1 and W3            |
| `w2_bias`             | (E, H)                        | bfloat16       | Optional bias for W2                   |

- E = Number of experts  
- H = Hidden dimension  
- IN = Intermediate dimension (per partition)  
- Group size fixed at 32 for MXFP4 quantization [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:65-65]()

```mermaid
graph LR
    subgraph "Expert Weights (MXFP4 Packed) [moe_impl_mxfp4.py]"
        W13["w13_weight_packed: [E, 2*IN, H/2], uint8"]
        W2["w2_weight_packed: [E, H, IN/2], uint8"]
    end

    subgraph "Weight Scales (E8M0 format) [moe_impl_mxfp4.py]"
        S13["w13_weight_scale: [E, 2*IN, H/32], uint8"]
        S2["w2_weight_scale: [E, H, IN/32], uint8"]
    end

    subgraph "Optional Biases"
        B13["w13_bias: [E, 2*IN], bfloat16"]
        B2["w2_bias: [E, H], bfloat16"]
    end

    W13 -.-> S13
    W2 -.-> S2
```

Sources: [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:85-156](), [auto_round_extension/vllm_ext/fp4_utils.py:34-62]()

### Bias Tensor Ordering

When the environment variable `VLLM_AR_POST_PROCESS_GPTOSS` is enabled, the model must reorder the bias tensors (e.g., converting blocked layout to interleaved) upon weight loading to conform to kernel expectations for GPT-OSS models [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:260-289](). This involves reshaping and rearranging bias blocks to the format required by fused kernels.

---

## Weight Unpacking and Dequantization Strategies

The integration supports multiple strategies to unpack and process MXFP4 weights at runtime, driven by environment variable settings [auto_round_extension/vllm_ext/envs_ext.py:23-30]().

### 1. Direct MXFP4 Emulation (Default)

- Uses the packed MXFP4 tensors directly.
- Input and weight quantization/dequantization simulations run on-the-fly with `run_mxfp4_emulations()` which:
  - Converts inputs to MXFP4 via `to_dtype()`
  - Dequantizes weights and inputs dynamically before computing linear GEMM
- No weight unpacking occurs, minimizing memory footprint.
- Suitable for basic CPU inference or when memory saving is critical.

```mermaid
graph LR
    PackedWeight["Packed MXFP4 Weight"]
    Input["Input Tensor"]
    run_mxfp4_emulations["run_mxfp4_emulations() (on-the-fly q/dq)"]
    Output["Output Tensor"]

    PackedWeight --> run_mxfp4_emulations
    Input --> run_mxfp4_emulations
    run_mxfp4_emulations --> Output
```

Sources: [auto_round_extension/vllm_ext/mxfp4_qdq_utils.py:72-104](), [auto_round_extension/vllm_ext/mxfp4_qdq_utils.py:107-144]()

### 2. Pre-Unpack to FP8

- Enabled by environment variable `VLLM_MXFP4_PRE_UNPACK_TO_FP8=1`.
- During `process_weights_after_loading()`, MXFP4 packed weights are unpacked into float8 tensors (`float8_e4m3fn`) together with bfloat16 scales via `dequant_mxfp4_to_fp8()`.
- This unpacking trades memory for faster GEMM since kernels expect FP8 data.
- The `OCP_MX_Scheme` is set in this mode to indicate the origin of the quantized data to inference kernels.

```mermaid
graph LR
    PackedMXFP4Weight["w13_weight_packed (uint8 FP4)"]
    ScaleE8M0["w13_weight_scale (uint8 E8M0)"]
    dequant_mxfp4_to_fp8["dequant_mxfp4_to_fp8()"]
    FP8Weight["FP8 Weight (float8_e4m3fn)"]
    BF16Scale["BF16 Weight Scale (bfloat16)"]

    PackedMXFP4Weight --> dequant_mxfp4_to_fp8
    ScaleE8M0 --> dequant_mxfp4_to_fp8
    dequant_mxfp4_to_fp8 --> FP8Weight
    dequant_mxfp4_to_fp8 --> BF16Scale
```

Sources: [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:206-247](), [auto_round_extension/vllm_ext/mxfp4_qdq_utils.py:147-157]()

### Other Modes (Experimental)

- `VLLM_MXFP4_PRE_UNPACK_WEIGHTS` triggers bfloat16 unpacking without FP8, but this mode is disabled by default.
- The configuration variables allow tuning memory-vs-speed tradeoffs in weight format and unpack strategy.

---

## Inference Execution Paths

The MXFP4 MoE integration supports two main execution modes for MoE layers:

### 1. Modular MoE Execution (Default)

- Enabled by `VLLM_AR_MXFP4_MODULAR_MOE=1`.
- Use the vLLM `FusedMoE` kernel which accepts the expert weights, scales, and optional biases.
- When weights are pre-unpacked to FP8, configure the kernel's scheme to `OCP_MX_Scheme` indicating MXFP4 origin.
- This path batches computation efficiently for large numbers of experts.

```mermaid
graph TB
    InputTensor["Input Tensor"]
    MXFp4MoEMethod["AutoRoundMoEMethodMXFp4Impl modular_moe_forward()"]
    FusedMoEKernel["vLLM FusedMoE Kernel"]
    OutputTensor["Output Tensor"]

    InputTensor --> MXFp4MoEMethod
    MXFp4MoEMethod --> FusedMoEKernel
    FusedMoEKernel --> OutputTensor
```

Sources: [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:388-467](), [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:183-187]()

### 2. Static MoE Execution (Legacy Path)

- Enabled by `VLLM_ENABLE_STATIC_MOE=1`.
- Executes each expert projection individually with manual MXFP4 emulation.
- Workflow:
  1. Compute W1 and W3 projections with `run_mxfp4_emulations()` [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:497-508]().
  2. Apply activation function (supports `silu` and `swigluoai`) [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:41-54]().
  3. Compute W2 projection similarly.
- Bias is optionally added if present.

```mermaid
graph LR
    Input["Input"]
    W13Proj["W1 + W3 projection (run_mxfp4_emulations)"]
    Activation["Activation (silu or swigluoai)"]
    W2Proj["W2 projection (run_mxfp4_emulations)"]
    Output["Output"]

    Input --> W13Proj --> Activation --> W2Proj --> Output
```

Sources: [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:479-533]()

---

## Environment Configuration

Environment variables control the integration behavior:

| Variable                               | Default | Description                                                              |
|------------------------------------|---------|--------------------------------------------------------------------------|
| `VLLM_MXFP4_PRE_UNPACK_TO_FP8`       | `1`     | Pre-unpack MXFP4 weights to FP8 float dtype for faster GEMMs.            |
| `VLLM_AR_MXFP4_MODULAR_MOE`          | `1`     | Enable vLLM's modular fused MoE kernel infrastructure.                   |
| `VLLM_ENABLE_STATIC_MOE`              | `0`     | Use static per-expert looped MoE exec path instead of fused kernel.      |
| `VLLM_MXFP4_PRE_UNPACK_WEIGHTS`       | `0`     | Unpack weights to bfloat16 instead of packed format (disabled default). |
| `VLLM_AR_FLASHINFER_WORKSPACE_BUFFER_SIZE` | `0`     | Override FlashInfer backend workspace buffer size.                       |

The constants are defined in the extension environment module and read during runtime to alter methods dynamically.

Sources: [auto_round_extension/vllm_ext/envs_ext.py:23-30](), [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:159-204]()

---

## KV Cache and MLA (Multi-Head Latent Attention) Support

The integration includes quantization-aware KV cache management with classes `AutoRoundKVCacheMethod` and `AutoRoundKVCacheMethodForMLA` [auto_round_extension/vllm_ext/kv_cache.py:25-51]().

For MLA, `process_weights_after_loading` aligns the KV scales by taking the maximum of `k_scale` and `v_scale` to ensure consistent quantization granularity across keys and values, improving accuracy [auto_round_extension/vllm_ext/kv_cache.py:42-51]().

---

## Out-of-Tree (OOT) Patches for vLLM

To support AutoRound naming conventions and calibration for FP8 scales and weights, the extension applies several monkey patches to vLLM. These patches are injected on import and adapt vLLM internals as needed:

### Key Patches

- **KV Scale Name Remapping**: The patch `oot_maybe_remap_kv_scale_name` remaps various checkpoint tensor names (`.self_attn.q_scale`, `.self_attn.k_scale`, etc.) to conform to AutoRound's naming and vLLM's expectations. It supports multiple naming conventions from checkpoints and ensures the correct scaled parameters are loaded and indexed.

- **Workspace Buffer Size Override**: Allows dynamic override of FlashInfer backend workspace buffer sizes for tuning inference memory [auto_round_extension/vllm_ext/vllm_oot_patches.py:22-33]().

- **Layer Composition Patching**: Fixes module composition so that AutoRound's special expert quantized layers propagate the correct attributes (device, dtype) for seamless use in inference pipelines.

The patching ensures vLLM can transparently use AutoRound quantized MoE models with minimal friction.

```mermaid
graph LR
    vLLMLoad["vLLM Model checkpoint loading"]
    OOTPatch["OOT patches (oot_maybe_remap_kv_scale_name, ... )"]
    ScaleRemap["KV Scale remapping & lookup update"]
    WorkspaceSize["FlashInfer buffer override"]
    CalibratedModel["AutoRound-quantized MoE model ready"]

    vLLMLoad --> OOTPatch --> ScaleRemap --> CalibratedModel
    OOTPatch --> WorkspaceSize
```

Sources: [auto_round_extension/vllm_ext/vllm_oot_patches.py:15-131](), [auto_round_extension/vllm_ext/kv_cache.py:42-51]()

---

# Summary Mermaid Linking Natural Language to Code

```mermaid
graph LR
    subgraph "AutoRound vLLM MXFP4 Integration"
        ARConfig["AutoRoundExtensionConfig (auto_round_ext.py:31-85)"]
        MoEMethod["AutoRoundMoEMethod (quant_method_moe.py:26-36)"]
        MXFp4Impl["AutoRoundMoEMethodMXFp4Impl (moe_impl_mxfp4.py:57-592)"]
        EnvVars["Environment Flags (envs_ext.py:23-30)"]
        WeightPacking["MXFP4 Weights & Scales (moe_impl_mxfp4.py:85-157)"]
        WeightUnpacking["Unpacking to FP8/Emulation (moe_impl_mxfp4.py:159-290)"]
        ExecutionModular["Modular Fused MoE Kernel Call (moe_impl_mxfp4.py:388-467)"]
        ExecutionStatic["Static expert-by-expert path (moe_impl_mxfp4.py:479-533)"]
    end

    EnvVars --> MXFp4Impl
    ARConfig --> MoEMethod --> MXFp4Impl
    MXFp4Impl --> WeightPacking
    MXFp4Impl --> WeightUnpacking
    WeightUnpacking --> ExecutionModular
    WeightUnpacking --> ExecutionStatic
```

---

```mermaid
graph LR
    subgraph "OOT Patches & KV Cache Support"
        KVCacheMethod["AutoRoundKVCacheMethod (kv_cache.py:25-45)"]
        KVCacheMLA["AutoRoundKVCacheMethodForMLA (kv_cache.py:46-51)"]
        Patches["vLLM OOT Patches (vllm_oot_patches.py:15-131)"]
        ScaleMap["KV Scale Remapping Logic"]
    end

    Patches --> ScaleMap
    KVCacheMethod --> Patches
    KVCacheMLA --> Patches
```

---

# See Also

- [Quantization Schemes (4.1)]()
- [Backend Selection (10.1)]()
- [LLM-Compressor Format (9.6)]()
- [FusedMoE Layer Implementation and Fused Expert Exec (auto_round_extension/vllm_ext/moe_impl_mxfp4.py)]()
- [Weight Packing and Unpacking Utilities for MXFP4 (auto_round_extension/vllm_ext/fp4_utils.py)]()
- [KV Cache Quantization and MLA (auto_round_extension/vllm_ext/kv_cache.py)]()
- [OOT Patches Applied to vLLM (auto_round_extension/vllm_ext/vllm_oot_patches.py)]()

---

# References

- `AutoRoundMoEMethodMXFp4Impl` implementation: [auto_round_extension/vllm_ext/moe_impl_mxfp4.py:57-592]()
- Environment variables controlling behavior: [auto_round_extension/vllm_ext/envs_ext.py:23-30]()
- MoE method dispatch: [auto_round_extension/vllm_ext/quant_method_moe.py:26-36]()
- AutoRound extension config and registry: [auto_round_extension/vllm_ext/auto_round_ext.py:31-85]()
- MXFP4 unpacking utility functions: [auto_round_extension/vllm_ext/mxfp4_qdq_utils.py:72-157]()
- KV cache method adaptations: [auto_round_extension/vllm_ext/kv_cache.py:25-51]()
- vLLM OOT patches: [auto_round_extension/vllm_ext/vllm_oot_patches.py:15-131]()

---

This completes the detailed technical documentation for the vLLM MoE Integration in AutoRound.

---

# Page: Algorithm Transforms

# Algorithm Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/algorithms/composer.py](auto_round/algorithms/composer.py)
- [auto_round/algorithms/quantization/__init__.py](auto_round/algorithms/quantization/__init__.py)
- [auto_round/algorithms/transforms/__init__.py](auto_round/algorithms/transforms/__init__.py)
- [auto_round/algorithms/transforms/base.py](auto_round/algorithms/transforms/base.py)
- [auto_round/algorithms/transforms/hadamard/apply.py](auto_round/algorithms/transforms/hadamard/apply.py)
- [auto_round/algorithms/transforms/hadamard/config.py](auto_round/algorithms/transforms/hadamard/config.py)
- [auto_round/algorithms/transforms/member.py](auto_round/algorithms/transforms/member.py)
- [auto_round/algorithms/transforms/spinquant/__init__.py](auto_round/algorithms/transforms/spinquant/__init__.py)
- [auto_round/algorithms/transforms/spinquant/apply.py](auto_round/algorithms/transforms/spinquant/apply.py)
- [auto_round/algorithms/transforms/spinquant/preprocessor.py](auto_round/algorithms/transforms/spinquant/preprocessor.py)
- [auto_round/algorithms/transforms/spinquant/training.py](auto_round/algorithms/transforms/spinquant/training.py)
- [auto_round/algorithms/transforms/svdquant/apply.py](auto_round/algorithms/transforms/svdquant/apply.py)
- [auto_round/algorithms/transforms/svdquant/config.py](auto_round/algorithms/transforms/svdquant/config.py)
- [auto_round/algorithms/transforms/svdquant/residual.py](auto_round/algorithms/transforms/svdquant/residual.py)
- [auto_round/algorithms/transforms/svdquant/smooth_adapters/__init__.py](auto_round/algorithms/transforms/svdquant/smooth_adapters/__init__.py)
- [auto_round/algorithms/transforms/svdquant/smooth_adapters/sdxl.py](auto_round/algorithms/transforms/svdquant/smooth_adapters/sdxl.py)
- [auto_round/compressors/orchestrator.py](auto_round/compressors/orchestrator.py)
- [auto_round/export/formats/backends/svdquant_nunchaku.py](auto_round/export/formats/backends/svdquant_nunchaku.py)
- [auto_round/export/svdquant_adapters/__init__.py](auto_round/export/svdquant_adapters/__init__.py)
- [auto_round/export/svdquant_adapters/sdxl.py](auto_round/export/svdquant_adapters/sdxl.py)
- [auto_round/export/svdquant_nunchaku.py](auto_round/export/svdquant_nunchaku.py)
- [docs/awq_details.md](docs/awq_details.md)
- [docs/awq_details_CN.md](docs/awq_details_CN.md)
- [docs/rotation_details.md](docs/rotation_details.md)
- [test/e2e/test_cuda/test_sdxl_svdquant_nunchaku.py](test/e2e/test_cuda/test_sdxl_svdquant_nunchaku.py)
- [test/unit/common/compressors/test_reference_output.py](test/unit/common/compressors/test_reference_output.py)
- [test/unit/common/core/test_pipeline_fast.py](test/unit/common/core/test_pipeline_fast.py)

</details>



Algorithm transforms in AutoRound are mathematical operations applied to model weights or activations before the quantization step. These transforms improve numerical properties—such as redistributing outliers or balancing activation magnitudes—to reduce quantization error. The system supports architecture-aware rotations (QuaRot/SpinQuant), activation-aware smoothing (AWQ), SVD-based decomposition (SVDQuant), and block-diagonal Hadamard transforms.

## 1. Overview and Architecture

The transform system is designed as a modular preprocessing layer that can be composed with any block-quantizer (e.g., SignRound, RTN). It utilizes a registry-based factory pattern to instantiate specific algorithms based on a unified configuration interface defined by `BaseRotation` and `BaseRotationConfig` [auto_round/algorithms/transforms/base.py:60-147]().

### Transform Pipeline Flow

The following diagram illustrates how transforms integrate into the `QuantizationPipeline` and the transition from user configuration (natural language space) to algorithm implementation (code entity space):

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Configuration (Dict/Str/Object)"]
    end

    subgraph "Code Entity Space: auto_round.algorithms.transforms"
        Normalize["normalize_rotation_config()"]
        BaseRot["BaseRotation Factory"]
        BasePrep["BasePreprocessor Interface"]
        
        subgraph "Algorithm Implementations"
            SQP["SpinQuantPreprocessor (spinquant)"]
            AWQT["AWQTransform (awq)"]
            HR["HadamardRotation (hadamard)"]
            SVDQ["SVDQuantTransform (svdquant)"]
        end
    end

    UserConfig --> Normalize
    Normalize --> BaseRot
    BaseRot --> SQP
    BaseRot --> HR
    BaseRot --> SVDQ
    BasePrep --> AWQT
    
    SQP -- "In-place Model Mutation + Online Hooks" --> Model["torch.nn.Module"]
    AWQT -- "In-place Weight Smoothing" --> Model
    HR -- "Block-diagonal Hadamard Rotation" --> Model
    SVDQ -- "Residual Branch Low-Rank Decomposition" --> Model
```

**Sources:** [auto_round/algorithms/transforms/__init__.py:102-188](), [auto_round/algorithms/transforms/base.py:33-147](), [auto_round/algorithms/transforms/spinquant/preprocessor.py:64-146](), [auto_round/algorithms/transforms/awq/base.py:16-52]().

---

## 2. Hadamard Rotation (QuaRot & SpinQuant)

Hadamard rotations redistribute outliers in weights and activations by multiplying tensors with orthogonal Hadamard matrices. Since `R Rᵀ = I`, applying paired rotations before and after a linear layer preserves the exact network function but flattens distributions for more quantization-friendly values [auto_round/algorithms/transforms/spinquant/preprocessor.py:9-20]().

### 2.1 Rotation Positions (R1–R4)

The QuaRot / SpinQuant pipeline supports four architectural rotation positions tailored for transformers:

| Position | Target | Dimension | Mode | Effect |
| -------- | ------ | --------- | ---- | ------ |
| **R1**   | Residual stream — inputs/outputs of projections, embeddings | Hidden size or rotation size | Online or Offline (fused) | Smooths weight outliers across linear layers |
| **R2**   | Attention V-proj output / O-proj input per head | Head dimension | Offline fused | Balances per-head activation distributions |
| **R3**   | Q/K after rotary positional encoding (RoPE) | Head dimension | Online hook (RoPE monkeypatch) | Improves KV-cache quantization friendliness |
| **R4**   | MLP activation input (FFN) | Intermediate size or rotation size | Online hook + weight fuse | Suppresses activation outliers in FFN |

R1 rotation is online by default, implemented as a rotation on weights plus forward pre-hooks. R2 is always offline and fused into weights with no runtime cost. R3 and R4 are experimental online hook rotations [docs/rotation_details.md:28-65](), [auto_round/algorithms/transforms/spinquant/preprocessor.py:84-149]().

### 2.2 Configuration and Normalization

The unified function `normalize_rotation_config()` dispatches user-provided configs or shorthand strings (e.g., `"quarot"`, `"spinquant"`) to `SpinQuantConfig` or the block-diagonal `RotationConfig` [auto_round/algorithms/transforms/__init__.py:102-159]().

- `"quarot"`: Fixed deterministic Hadamard, no training, no calibration data.
- `"spinquant"`: Trainable rotations and smooth values via Adam and Cayley SGD (experimental).

This config system is integrated with the AlgorithmComposer, enabling layering SpinQuant rotations with block quantizers seamlessly [auto_round/algorithms/composer.py:87-153]().

**Sources:** [auto_round/algorithms/transforms/__init__.py:102-158](), [auto_round/algorithms/transforms/spinquant/preprocessor.py:64-146](), [docs/rotation_details.md:28-113]().

---

## 3. AWQ (Activation-Aware Weight Quantization) Smooth Scaling

AWQ performs activation-aware smoothing on weights by scaling weight channels inversely proportional to observed activation magnitudes to reduce quantization loss [auto_round/algorithms/transforms/awq/base.py:16-52]().

### 3.1 Key Implementation Details

- **Mapping Resolution:** AWQ auto-resolves model-specific layer correspondences for smoothness scaling, e.g., matching LayerNorm inputs with corresponding linear projections [auto_round/algorithms/transforms/awq/mappings.py:80-85]().
  
- **Unit Offset Detection:** Detects Gemma-style RMSNorm (outputs computed as `(1 + weights) * normalized_input`) heuristically via source code inspection and disables scale folding to maintain correctness [auto_round/algorithms/transforms/awq/base.py:60-104](). 

- **Grid Search:** AWQ uses calibrated activation statistics to grid-search scaling coefficients (alpha values) to minimize quantization error per channel [auto_round/algorithms/transforms/awq/config.py:60-65]().

### 3.2 AWQ Configuration Options

AWQConfig supports advanced features for algorithmic flexibility:

| Feature | Description |
| ------- | ----------- |
| `duo_scaling` | Searches both activation-scale and weight-scale smoothing modes |
| `apply_clip` | Enables searching a per-group clipping range for balance layers to minimize MSE loss |
| `clip_as_init` | Outputs searched clip threshold as initialization parameter to downstream quantizers instead of hard clamping weights |

These options enable AWQ to be combined with other quantizers (RTN, SignRound) in a modular workflow [auto_round/algorithms/transforms/awq/config.py:50-135]().

**Sources:** [auto_round/algorithms/transforms/awq/base.py:16-104](), [auto_round/algorithms/transforms/awq/config.py:19-135]().

---

## 4. SVDQuant Residual Low-Rank Decomposition

SVDQuant implements a residual low-rank decomposition of weight matrices inspired by "SVDQuant: Absorbing Outliers by Low-Rank Components for 4-Bit Diffusion Models" (ICLR 2025). It decomposes target weights into a quantized residual component plus a small FP low-rank branch [auto_round/algorithms/transforms/svdquant/residual.py:15-178]().

- The SVD decomposition is computed with configurable rank and CUDA driver selection to optimize decomposition speed and memory use [auto_round/algorithms/transforms/svdquant/apply.py:55-163]().
- It is implemented as a `BasePreprocessor` subclass `SVDQuantTransform` compatible with the same composable pipeline [auto_round/algorithms/transforms/svdquant/apply.py:133-164]().

Because SVDQuant decomposes parts of the model separately from the main quantization routine, it can absorb outliers in the "residual" component of weights to improve quantization.

**Sources:** [auto_round/algorithms/transforms/svdquant/apply.py:133-164](), [auto_round/algorithms/transforms/svdquant/residual.py:15-178]().

---

## 5. Rotation Configuration and Pipeline Composition

### 5.1 Rotation Config Classes

- `BaseRotationConfig` provides a minimal base dataclass for all rotations; it defines the common interface and supports layer-wise rotation flag overriding [auto_round/algorithms/transforms/base.py:59-147]().
- `SpinQuantConfig` extends it with rich parameters controlling R1-R4 enablement, trainable options, random Hadamard selection, training hyperparameters, and more [auto_round/algorithms/transforms/spinquant/preprocessor.py:64-146]().

### 5.2 Algorithm Composer: Fusion Pipeline

`AlgorithmComposer` composes multiple preprocessing algorithms and a terminal block quantizer into an ordered pipeline. It automatically detects and creates preprocessors for transforms like AWQ, SpinQuant, Hadamard, and SVDQuant from config instances and ensures only one terminal block quantizer is included (e.g., RTN, SignRound) [auto_round/algorithms/composer.py:87-153]().

The composer runs preprocessors in sequence per block and then the final quantizer, managing lifecycle hooks such as `pre_quantize_block` and `post_quantize_block`.

**Diagram: AlgorithmComposer and Pipeline Interaction**

```mermaid
graph LR
    subgraph "CompressionOrchestrator"
        Orchestrator["CompressionOrchestrator"]
    end

    subgraph "AlgorithmComposer Pipeline"
        AC["AlgorithmComposer"]
        PreProcs["Preprocessors (AWQTransform, SpinQuantPreprocessor, SVDQuantTransform, HadamardRotation)"]
        BlockQuant["Terminal Block Quantizer (RTN, SignRound)"]
    end

    Orchestrator --> AC
    AC --> PreProcs
    AC --> BlockQuant

    PreProcs -->|pre_quantize_block(ctx)| BlockQuant
```

### 5.3 Lifecycle Hooks

Each preprocessor implements lifecycle hooks:

- `pre_quantize_block(ctx)`: Called before the quantizer runs on a block; used for transformations and calibration [auto_round/algorithms/transforms/base.py:40-50]().
- `post_quantize_block(ctx)`: After quantization, used for cleanup or state updates.

---

## 6. Pipeline Integration with SignRoundV2

The SignRoundV2 quantizer integrates with AWQ and other transforms by consuming metadata exposed on layers. For example, if `awq_clip_min` and `awq_clip_max` are present on a wrapped linear layer, the quantizer clamps weights during initialization to respect the AWQ-suggested clipping range [auto_round/algorithms/quantization/sign_roundv2/quantizer.py:140-160]().

This tight integration exemplifies how transforms modify weight properties to enhance quantization results while allowing the terminal quantizer to adapt accordingly.

---

# Summary

AutoRound's algorithm transforms provide a flexible, composable approach to weight and activation preprocessing before quantization. The key supported transforms in the system include:

| Algorithm          | Purpose                                   | Key Classes/Configs                      | Notes                        |
| ------------------ | ----------------------------------------- | -------------------------------------- | ---------------------------- |
| AWQ Smooth Scaling | Activation-aware per-channel weight scaling | `AWQTransform`, `AWQConfig`             | Grid search, unit-offset aware |
| QuaRot / SpinQuant | Hadamard rotations at architectural points R1–R4 | `SpinQuantPreprocessor`, `SpinQuantConfig`, `SpinQuantRotation` | Supports both fixed and trainable modes |
| Hadamard Rotation  | Block-diagonal Hadamard transforms        | `HadamardRotation`, `RotationConfig`   | Simpler uniform rotation     |
| SVDQuant           | Residual low-rank decomposition on weights | `SVDQuantTransform`, `SVDQuantConfig`  | Decomposes weights for residual QDQ |

All these preprocessing algorithms are orchestrated by `AlgorithmComposer` within `CompressionOrchestrator` and leverage the same unified lifecycle interface.

---

# Appendix: Key Code Entities and Relationships

```mermaid
graph LR
    subgraph "Pre-Quantization Transforms"
        AWQ["AWQTransform\n[auto_round/algorithms/transforms/awq/base.py]"]
        SpinQuant["SpinQuantRotation\n[auto_round/algorithms/transforms/spinquant/apply.py]"]
        SpinQuantPre["SpinQuantPreprocessor\n[auto_round/algorithms/transforms/spinquant/preprocessor.py]"]
        Hadamard["HadamardRotation\n[auto_round/algorithms/transforms/hadamard/apply.py]"]
        SVDQuant["SVDQuantTransform\n[auto_round/algorithms/transforms/svdquant/apply.py]"]
    end

    subgraph "Rotation Configs"
        SpinQuantCfg["SpinQuantConfig\n[auto_round/algorithms/transforms/spinquant/preprocessor.py]"]
        RotationCfg["RotationConfig\n[auto_round/algorithms/transforms/hadamard/config.py]"]
        SVDQuantCfg["SVDQuantConfig\n[auto_round/algorithms/transforms/svdquant/config.py]"]
    end

    subgraph "Pipeline Composition"
        AlgorithmComposer["AlgorithmComposer\n[auto_round/algorithms/composer.py]"]
        Compressor["CompressionOrchestrator\n[auto_round/compressors/orchestrator.py]"]
    end

    Compressor --> AlgorithmComposer
    AlgorithmComposer -- "build from configs" --> SpinQuantCfg
    AlgorithmComposer -- "build from configs" --> RotationCfg
    AlgorithmComposer -- "build from configs" --> SVDQuantCfg
    AlgorithmComposer -- "instantiates" --> AWQ
    AlgorithmComposer -- "instantiates" --> SpinQuantPre
    AlgorithmComposer -- "instantiates" --> Hadamard
    AlgorithmComposer -- "instantiates" --> SVDQuant
```

---

# References

- `auto_round/algorithms/transforms/base.py` Lines 33-147  
- `auto_round/algorithms/transforms/__init__.py` Lines 100-188  
- `auto_round/algorithms/transforms/spinquant/preprocessor.py` Lines 64-146  
- `auto_round/algorithms/transforms/spinquant/apply.py` Lines 58-170  
- `auto_round/algorithms/transforms/awq/base.py` Lines 14-104  
- `auto_round/algorithms/transforms/awq/config.py` Lines 19-135  
- `auto_round/algorithms/transforms/svdquant/apply.py` Lines 133-164  
- `auto_round/algorithms/transforms/svdquant/residual.py` Lines 15-178  
- `auto_round/algorithms/composer.py` Lines 87-153  
- `auto_round/compressors/orchestrator.py` Lines 68-185  
- `auto_round/algorithms/quantization/sign_roundv2/quantizer.py` Lines 101-161  
- `docs/rotation_details.md` Lines 1-113  

This completes the detailed overview and technical decomposition of Algorithm Transforms in AutoRound.

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/__main__.py](auto_round/__main__.py)
- [auto_round/compressors/diffusion/eval.py](auto_round/compressors/diffusion/eval.py)
- [auto_round/eval/eval_cli.py](auto_round/eval/eval_cli.py)
- [auto_round/eval/evaluation.py](auto_round/eval/evaluation.py)
- [test/e2e/test_cuda/conftest.py](test/e2e/test_cuda/conftest.py)
- [test/e2e/test_cuda/test_sglang_throughput.py](test/e2e/test_cuda/test_sglang_throughput.py)
- [test/e2e/test_cuda/test_vllm_throughput.py](test/e2e/test_cuda/test_vllm_throughput.py)
- [test/unit/common/advanced/test_evaluation_functions.py](test/unit/common/advanced/test_evaluation_functions.py)

</details>



This page provides a high-level overview of the evaluation system within AutoRound, which enables accuracy benchmarking and performance assessment of quantized models. Evaluation supports diverse model types—including text-only language models, multimodal models (vision-language), and diffusion models—and integrates multiple backends such as HuggingFace and vLLM for scalable, flexible evaluation workflows. Various quantization formats (AutoRound native, GGUF, GPTQ, AWQ) are accommodated in evaluation operations.

For in-depth technical details, see the following child pages:
- [LM-Eval Harness Integration](#12.1) — covers internals of evaluation.py and eval_cli.py including task selection, OOM retry strategies, vLLM/SGLang backends, and GGUF evaluation.
- [Diffusion and Multimodal Evaluation](#12.2) — details evaluation of diffusion pipelines with metrics (CLIP score, CLIP-IQA, ImageReward) and multimodal model evaluation paths.

---

## Evaluation Architecture

The evaluation system in AutoRound integrates tightly with the external `lm-eval` library to provide robust accuracy benchmarking of quantized models. It supports standalone evaluation of prequantized models as well as evaluation integrated post-quantization. Key evaluation components include command-line entry points, CLI-layer argument parsing and dispatch, core evaluation functions for various model types, and backend wrapper layers.

```mermaid
  graph TB
    subgraph "EntryPoints"
      CLI["CLI Entry<br/>`run_eval()` in __main__.py"]
      STANDALONE["Standalone Eval<br/>`auto-round --eval`"]
      POST_QUANT["Post-Quantization<br/>Automatic eval flow"]
    end
    
    subgraph "Eval CLI Layer"
      EVAL_PARSER["`EvalArgumentParser` in eval_cli.py"]
      EVAL_MAIN["`eval()` main function"]
      EVAL_TASK_SEQ["`eval_task_by_task()`<br/>Sequential task evaluation"]
    end
    
    subgraph "Core Eval Functions"
      SIMPLE_EVAL["`simple_evaluate()`<br/>general lm-eval wrapper"]
      USER_MODEL_EVAL["`simple_evaluate_user_model()`<br/>in-memory model eval"]
      DIFF_EVAL["`evaluate_diffusion_model()`<br/>diffusion eval"]
    end
    
    subgraph "Backend Wrappers"
      HFLM["`HFLM`<br/>lm_eval.models.huggingface"]
      HFVLM["`HFMultimodalLM`<br/>lm_eval.models.hf_vlms"]
      VLLM["vLLM backend<br/>custom lm_eval wrapper"]
    end
    
    subgraph "External Libraries"
      LM_EVAL["`lm_eval` library - core evaluation"]
      DIFFUSERS["`diffusers` - diffusion pipeline"]
    end
    
    CLI --> EVAL_PARSER
    STANDALONE --> EVAL_PARSER
    POST_QUANT --> EVAL_MAIN
    EVAL_PARSER --> EVAL_MAIN
    EVAL_PARSER --> EVAL_TASK_SEQ
    EVAL_MAIN --> SIMPLE_EVAL
    EVAL_MAIN --> USER_MODEL_EVAL
    EVAL_MAIN --> DIFF_EVAL
    EVAL_TASK_SEQ --> HFLM
    EVAL_TASK_SEQ --> HFVLM
    SIMPLE_EVAL --> LM_EVAL
    USER_MODEL_EVAL --> HFLM
    USER_MODEL_EVAL --> HFVLM
    DIFF_EVAL --> DIFFUSERS
    HFLM --> LM_EVAL
    HFVLM --> LM_EVAL
```

This layered architecture allows flexible evaluation across formats and backends, enabling both quick single-run evaluation and comprehensive task-by-task analysis with memory optimizations.

**Sources:** [auto_round/__main__.py:17-17](), [auto_round/eval/eval_cli.py:33-117](), [auto_round/eval/evaluation.py:57-120]()

---

## Model Format Handling in Evaluation

AutoRound evaluation automatically detects quantization format to select the appropriate loading and evaluation path:

- **GGUF format**: Uses specialized GGUF loaders and model identifier extraction. GGUF files are scanned in the evaluation folder via `select_gguf_eval_file` to pick appropriate files matching requested format variants.
- **Quantized checkpoint directory**: Loaded directly with saved AutoRound/GPTQ/AWQ weights.
- **In-memory/fake models**: Used for evaluation of models not serialized on disk.

```mermaid
  graph LR
    MODEL_PATH["Model path or object"]
    FORMAT_CHECK["Format detection & validation"]
    GGUF_SELECTION["`select_gguf_eval_file`"]
    
    MODEL_PATH --> FORMAT_CHECK
    FORMAT_CHECK -->|GGUF found| GGUF_SELECTION
    GGUF_SELECTION --> GGUF_PATH["GGUF Model loading path (AutoModelForCausalLM with gguf_file)"]
    FORMAT_CHECK -->|format=fake| FAKE_PATH["In-memory model eval path"]
    FORMAT_CHECK -->|Saved checkpoint| QUANT_PATH["Normal quantized model eval path"]
```

This abstraction allows plug-and-play support for new formats and ensures evaluation workflows adapt transparently.

**Sources:** [auto_round/eval/evaluation.py:187-210](), [auto_round/eval/eval_cli.py:173-210]()

---

## Command Line Evaluation Overview

The CLI supports standalone model evaluation without running quantization. Users invoke the `run_eval` function or the `--eval` CLI flag to evaluate saved quantized models.

Example CLI command:

```bash
auto-round --eval \
  --model /path/to/quantized/model \
  --tasks mmlu,wikitext,piqa \
  --eval_bs 16 \
  --device 0
```

- `--model`: Path or model identifier.
- `--tasks`: Comma-separated list of accuracy tasks.
- `--eval_bs`: Batch size for evaluation.
- `--device`: Device ID(s) for evaluation.

The evaluation CLI parses these options through the `EvalArgumentParser`.

**Sources:** [auto_round/__main__.py:17-17](), [auto_round/eval/eval_cli.py:37-63](), [auto_round/eval/eval_cli.py:104-109]()

### Key CLI Evaluation Arguments

| Argument | Description | Default | Notes |
| --- | --- | --- | --- |
| `--tasks` | List of lm-eval tasks for evaluation | `"lambada_openai,hellaswag,winogrande,piqa,mmlu,wikitext,truthfulqa_mc1,truthfulqa_mc2,openbookqa,boolq,rte,arc_easy,arc_challenge"` | Can specify specific subsets |
| `--eval_bs` | Batch size for evaluation runs | None (auto mode) | Controls throughput vs memory usage |
| `--limit` | Limit number or fraction of examples per task | None | Useful for quick/economical eval |
| `--eval_task_by_task` | Flag to evaluate each task sequentially | False | Saves GPU memory, useful for large models |
| `--eval_model_dtype` | Data type to load model with (`float16`, `bfloat16`, `float32`) | None | Helps align with hardware precision |
| `--mllm` | Evaluate a multimodal model | False | Uses HFMultimodalLM wrapper |
| `--eval_backend` | Backend to run evaluation | `"hf"` | Choices: `"hf"` (default), `"vllm"` |

**Sources:** [auto_round/eval/eval_cli.py:33-178]()

---

## Python API Evaluation

### Evaluating In-Memory User Models

`simple_evaluate_user_model` enables evaluation of a model object held in memory together with its tokenizer. It constructs the appropriate `lm_eval` wrapper depending on whether the model is monomodal or multimodal.

Example usage:

```python
from auto_round.eval.evaluation import simple_evaluate_user_model
from transformers import AutoModelForCausalLM, AutoTokenizer

model = AutoModelForCausalLM.from_pretrained("path/to/model")
tokenizer = AutoTokenizer.from_pretrained("path/to/model")

results = simple_evaluate_user_model(
    user_model=model,
    tokenizer=tokenizer,
    tasks=["piqa"],
    batch_size=16,
    eval_model_dtype="auto"
)
print(results)
```

This function handles dtype normalization, batch sizing, and backend wrapping.

**Sources:** [auto_round/eval/evaluation.py:57-96]()

### Task-by-Task Evaluation for Memory Efficiency

For memory-constrained setups, evaluation can be forced to run tasks one by one using the `eval_task_by_task` flag in CLI or an analogous function, which reloads or re-dispatches the model between tasks to reduce peak memory usage and avoid OOM errors.

**Sources:** [auto_round/eval/eval_cli.py:84-86]()

---

## Evaluation Backend Details

### HuggingFace Backend (`hf`)

- Uses `HFLM` (`lm_eval.models.huggingface`) for text LMs.
- Uses `HFMultimodalLM` (`lm_eval.models.hf_vlms`) when evaluating vision-language models (`mllm=True`).
- For multimodal evals, batch size auto mode is disabled and defaults to 16.
- Handles dtype normalization across mixed floating parameters via `_normalize_model_eval_dtype`.
- Integrates with the `lm_eval.simple_evaluate` method for core execution.

### vLLM Backend (`vllm`)

- Uses the `vLLM` acceleration framework for sampling and throughput gains.
- Accepts custom backend arguments via `--vllm_args` (parsed and typed).
- Supports GPU memory utilization, tensor parallelism, and other config options.
- Provides a fast backend option for evaluation to stress test quantized models under realistic serving conditions.

```bash
auto-round --eval \
  --model /path/to/model \
  --eval_backend vllm \
  --vllm_args "tensor_parallel_size=2,gpu_memory_utilization=0.9"
```

**Sources:** [auto_round/eval/eval_cli.py:115-128](), [test/unit/common/advanced/test_evaluation_functions.py:55-125]()

---

## Special Model Types and Evaluation

### GGUF Format Evaluation

AutoRound supports GGUF format evaluation by detecting GGUF files in the model folder and applying specialized loading mechanisms. The `select_gguf_eval_file` function identifies candidate GGUF files matching requested subformats, defaulting to the first text-compatible file if multiple matches exist.

This enables seamless evaluation of gguf-format quantized checkpoints with HuggingFace compatible loading paths.

**Sources:** [auto_round/eval/evaluation.py:187-210]()

### Diffusion Model Evaluation

Evaluation of diffusion models is handled by the `evaluate_diffusion_model()` function in `evaluation.py`. It supports either:

- Single prompt generation and saving an output image.
- Batch prompt evaluation via a prompt file, running diffusion model inferences and gathering outputs.

This pipeline integrates with the `diffusion_eval` method from `compressors.diffusion.eval` which computes several meaningful metrics:

| Metric Name  | Meaning                                  | Source Function                  |
|--------------|------------------------------------------|---------------------------------|
| `clip`       | CLIP score measuring text-image alignment | `compute_clip()`                |
| `clip-iqa`   | CLIP-based image quality assessment       | `compute_clip_iqa()`            |
| `imagereward`| Learned image quality reward metric       | `compute_image_reward_metrics()`|

These metrics enable quantitative assessment of diffusion outputs with respect to prompt relevance and image quality.

**Sources:** [auto_round/eval/evaluation.py:121-185](), [auto_round/compressors/diffusion/eval.py:30-63](), [auto_round/compressors/diffusion/eval.py:66-120]()

---

This overview equips users and developers with the big picture of AutoRound's evaluation system. For detailed usage instructions, internal mechanics, and supporting utilities, refer to the linked child pages.

---

# References

- Evaluation entry points and CLI: `auto_round/__main__.py:17-17`  
- CLI argument parsing and dispatch: `auto_round/eval/eval_cli.py:33-178`  
- Core evaluation functions for LM, multimodal, diffusion: `auto_round/eval/evaluation.py:24-120, 121-185`  
- Diffusion evaluation metrics and pipelines: `auto_round/compressors/diffusion/eval.py:30-63, 66-120`  
- GGUF evaluation file selection logic: `auto_round/eval/evaluation.py:187-210`  
- vLLM argument parsing tests examples: `test/unit/common/advanced/test_evaluation_functions.py:55-125`

---

# Page: LM-Eval Harness Integration

# LM-Eval Harness Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/__main__.py](auto_round/__main__.py)
- [auto_round/compressors/diffusion/eval.py](auto_round/compressors/diffusion/eval.py)
- [auto_round/eval/eval_cli.py](auto_round/eval/eval_cli.py)
- [auto_round/eval/evaluation.py](auto_round/eval/evaluation.py)
- [auto_round/export/export_to_gguf/gguf_dtype.py](auto_round/export/export_to_gguf/gguf_dtype.py)
- [test/e2e/test_cuda/conftest.py](test/e2e/test_cuda/conftest.py)
- [test/e2e/test_cuda/test_sglang_throughput.py](test/e2e/test_cuda/test_sglang_throughput.py)
- [test/e2e/test_cuda/test_vllm_throughput.py](test/e2e/test_cuda/test_vllm_throughput.py)
- [test/integration/test_cuda/test_huggingface.py](test/integration/test_cuda/test_huggingface.py)
- [test/integration/test_cuda/test_sglang.py](test/integration/test_cuda/test_sglang.py)
- [test/integration/test_cuda/test_vllm.py](test/integration/test_cuda/test_vllm.py)
- [test/unit/common/advanced/test_evaluation_functions.py](test/unit/common/advanced/test_evaluation_functions.py)
- [test/unit/common/export/test_gguf_dtype_helpers.py](test/unit/common/export/test_gguf_dtype_helpers.py)
- [test/unit/common/inference/test_int_export_backend_selection.py](test/unit/common/inference/test_int_export_backend_selection.py)

</details>



This section (12.1) documents the integration of the LM-Eval Harness framework into AutoRound for evaluating quantized language models. It covers key implementation details inside `evaluation.py` and `eval_cli.py`, focusing on task selection, task-by-task execution with out-of-memory (OOM) retries, the use of vLLM and SGLang evaluation backends, and special handling for GGUF-format model evaluation.

---

## Purpose and Scope

The LM-Eval Harness integration allows users to benchmark the quality of quantized models on various language model evaluation tasks using a flexible CLI or Python API. Evaluation can be done with different backends (Hugging Face-transformer-based, vLLM, or SGLang) and supports robust handling of memory and compute constraints.

This integration is primarily implemented in:

- `auto_round/eval/evaluation.py`: Core evaluation logic, utilities for task and backend management, simple evaluation interfaces, and diffusion model evaluation bridges.
- `auto_round/eval/eval_cli.py`: Command-line interface for evaluation, including argument parsing, environment setup, backend dispatch, task selection, and iterative error-handling during evaluation.

---

## 1. Core Evaluation Logic (`evaluation.py`)

### 1.1 LM-Eval Harness Wrapping and Task Handling

- The module sets the environment variable `TOKENIZERS_PARALLELISM=false` to avoid tokenizer parallelism warnings internally.
- The core evaluation call uses the external package `lm_eval` [auto_round/eval/evaluation.py:67-96]() which wraps Hugging Face models as `HFLM` or multimodal models as `HFMultimodalLM`.
- It provides the function `simple_evaluate_user_model()` that:
  - Wraps user-loaded models and tokenizers into LM-Eval compatible wrappers.
  - Handles batching parameters and can set model dtype evaluation mode (`float16`, `bfloat16`, `float32`, or `auto`).
  - Supports multimodal LLM evaluation mode (`mllm=True`).

### 1.2 Evaluation Wrappers and Model Normalization

- `_collect_model_floating_dtypes()` inspects model parameters and buffers to collect floating-point types.
- `_normalize_model_eval_dtype()` attempts to unify dtype of model parameters to an evaluation dtype if requested, with some heuristics to avoid issues for mixed dtypes [auto_round/eval/evaluation.py:24-54]().

### 1.3 Diffusion Model Evaluation Bridge

- The `evaluate_diffusion_model()` function integrates AutoRound diffusion pipelines with evaluation prompts and metrics.
- It supports prompt-based single or batch generation and routes to a helper `diffusion_eval` in the diffusion compressor folder for metric computations like CLIP, CLIP-IQA, and ImageReward [auto_round/eval/evaluation.py:121-121]() and [auto_round/compressors/diffusion/eval.py:66-120]().

### 1.4 GGUF-format Model Evaluation Selection

- A specialized utility `select_gguf_eval_file()` picks the most appropriate GGUF model file based on requested GGUF quantization formats (e.g., `q2_k`, `q4_0`) from the evaluation data folder [auto_round/eval/evaluation.py:187-197]().

---

## 2. CLI Evaluation Interface (`eval_cli.py`)

### 2.1 Argument Parser and CLI Options

- The `EvalArgumentParser` class builds a CLI supporting model paths, selection of evaluation tasks (e.g., MMLU, LAMBADA, HellaSwag), batch size, few-shot examples, evaluation backend (HuggingFace (`hf`) or `vllm`), etc.
- Additional switches support device mapping, enabling multi-turn fewshot formatting, controlling trust of remote model code, disabling task batching to run tasks separately to reduce memory pressure (OOM retries), and custom generation arguments for evaluation [auto_round/eval/eval_cli.py:33-170]().

### 2.2 Backend Support: Hugging Face, vLLM, & SGLang

- The CLI supports three evaluation backends:
  - **HF backend**: baseline Hugging Face-based evaluation using `lm_eval`.
  - **vLLM backend**: Uses the `vllm` inference engine for batch-efficient evaluation, passing custom `vllm_args` parsed from CLI.
  - **SGLang backend**: Uses the `sglang` engine integration, suited for CUDA GPUs with specific options.
- Backend-specific environment variables are mapped and set during evaluation launch for GPU memory or other resource tuning [auto_round/eval/eval_cli.py:22-31, 103-170]().

### 2.3 Task-by-Task Execution With OOM Retry

- One important feature is the `eval_task_by_task` flag which disables running all tasks in one batch.
- When enabled, the CLI evaluates each specified LM-Eval Harness task sequentially and wraps their execution in a retry loop.
- Each task is evaluated individually with memory cleanup between tasks, catching CUDA OOM errors.
- On OOM, it retries after dropping batch size, and will terminate with error if repeated failures occur.
- This feature improves robustness on limited GPU memory devices and large models [auto_round/eval/eval_cli.py:270-320]().

### 2.4 GGUF Model Special Handling

- The CLI detects GGUF models by inspecting file extensions and index files.
- If a GGUF model is used, the CLI loads an appropriate evaluation config and handles its particularities, integrating with LM-Eval routines and passing device information accordingly [auto_round/eval/eval_cli.py:200-230]().

---

## 3. Evaluation Flow and Key Functions

The overall evaluation flow can be summarized as follows:

```mermaid
flowchart TD
    A["User CLI command or API call"] --> B["EvalArgumentParser parse arguments"]
    B --> C{"Detect evaluation backend?"}
    C -->|hf| D["Prepare HuggingFace model & tokenizer wrappers"]
    C -->|vllm| E["Configure vLLM inference engine with vllm_args"]
    C -->|sglang| F["Configure SGLang engine with CUDA options"]

    D --> G["Select LM-Eval Harness tasks"]
    E --> G
    F --> G

    G --> H{"Run tasks batch or task-by-task?"}
    H -->|batch| I["Call lm_eval.simple_evaluate on all tasks"]
    H -->|task-by-task| J["Iterate tasks; retry on OOM, clean memory between"]

    I --> K["Aggregate and display scores"]
    J --> K

    K --> L["Return results summary or exit"]
```

---

## 4. Backend Bridge to Code Entities

### 4.1 Natural Language → Code Backend Mapping

```mermaid
graph TD
    subgraph Backends
        HF["HuggingFace Backend"]
        VLLM["vLLM Backend"]
        SGLANG["SGLang Backend"]
    end
    subgraph Code Entities
        EVAL_CLI["auto_round.eval.eval_cli:EvalArgumentParser"]
        SIMPLE_EVAL["auto_round.eval.evaluation:simple_evaluate_user_model"]
        VLLM_BUILD["TestVllmThroughput:_build_vllm_engine"]
        SGLANG_BUILD["TestSglangThroughput:_build_sglang_engine"]
    end

    HF --> EVAL_CLI
    VLLM --> EVAL_CLI
    SGLANG --> EVAL_CLI

    EVAL_CLI -->|HF calls| SIMPLE_EVAL
    EVAL_CLI -->|vLLM calls| VLLM_BUILD
    EVAL_CLI -->|SGLang calls| SGLANG_BUILD
```

### 4.2 Evaluation Execution and Retry Loop

```mermaid
sequenceDiagram
    participant CLI as eval_cli.py
    participant LM_EVAL as lm_eval.simple_evaluate
    participant GPU as CUDA Device

    CLI->>CLI: Parse CLI arguments
    CLI->>CLI: Split tasks if eval_task_by_task=True
    loop for each Task
        CLI->>GPU: Prepare model, tokenizer, resources
        CLI->>LM_EVAL: Run task evaluation
        LM_EVAL-->>CLI: Results or OOM error
        alt OOM
            CLI->>GPU: Clear cache, reduce batch size
            CLI->>LM_EVAL: Retry evaluation
        else Success
            CLI->>CLI: Collect results
        end
    end
    CLI->>CLI: Aggregate and output final evaluation summary
```

---

## 5. Key Classes and Functions

| Component                             | Location                            | Description                                                                                     |
|-------------------------------------|-----------------------------------|-------------------------------------------------------------------------------------------------|
| `EvalArgumentParser`                 | `eval_cli.py:33-170`               | CLI parser with all evaluation-related arguments and default values                              |
| `simple_evaluate_user_model()`      | `evaluation.py:57-96`              | Wraps user model/tokenizer for simple LM-Eval evaluation, supports mllm variant                  |
| `simple_evaluate()`                 | `evaluation.py:99-118`             | Thin wrapper around `lm_eval.simple_evaluate` for directly passing LM-Eval models               |
| `evaluate_diffusion_model()`         | `evaluation.py:121-185`            | Handles diffusion model evaluation through generation pipelines and metrics                      |
| `select_gguf_eval_file()`            | `evaluation.py:187-197`            | Utility for choosing proper GGUF format files for evaluation                                    |
| Task-by-task OOM retry logic         | `eval_cli.py:270-320`              | Iterates tasks sequentially; retries on OOM by lowering batch size and clearing CUDA cache      |
| vLLM argument parsing (`parse_vllm_args`) | `eval_cli.py:~300-340` (implied) | Parses custom comma-separated backend arguments for vLLM config                                                                                       |

---

## 6. Additional Notes: Tests Validate Backend Integration

- The test suite includes end-to-end tests verifying SGLang and vLLM throughput with quantized models.
- These tests demonstrate loading quantized checkpoints and running batched prompt generation, ensuring the evaluation backend integration works effectively on CUDA hardware [test/e2e/test_cuda/test_sglang_throughput.py]() and [test/e2e/test_cuda/test_vllm_throughput.py]().

---

# Summary

The LM-Eval Harness integration in AutoRound is a sophisticated system enabling flexible and robust evaluation of quantized models across multiple backends. The combination of the CLI parser, evaluation orchestration with retries, and backend bridges to HuggingFace, vLLM, and SGLang engines allows comprehensive quantitative benchmarking within memory-constrained environments and for diverse model formats, including GGUF.

---

## Sources

- `auto_round/eval/evaluation.py:1-198`  
- `auto_round/eval/eval_cli.py:1-170`  
- `test/e2e/test_cuda/test_sglang_throughput.py:1-187`  
- `test/e2e/test_cuda/test_vllm_throughput.py:1-182`  
- `auto_round/compressors/diffusion/eval.py:1-121`

---

# Page: Diffusion and Multimodal Evaluation

# Diffusion and Multimodal Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [auto_round/__main__.py](auto_round/__main__.py)
- [auto_round/compressors/diffusion/README.md](auto_round/compressors/diffusion/README.md)
- [auto_round/compressors/diffusion/eval.py](auto_round/compressors/diffusion/eval.py)
- [auto_round/compressors/diffusion/tuning_cache.py](auto_round/compressors/diffusion/tuning_cache.py)
- [auto_round/compressors/diffusion_mixin.py](auto_round/compressors/diffusion_mixin.py)
- [auto_round/eval/eval_cli.py](auto_round/eval/eval_cli.py)
- [auto_round/eval/evaluation.py](auto_round/eval/evaluation.py)
- [test/e2e/test_cuda/conftest.py](test/e2e/test_cuda/conftest.py)
- [test/e2e/test_cuda/test_sglang_throughput.py](test/e2e/test_cuda/test_sglang_throughput.py)
- [test/e2e/test_cuda/test_vllm_throughput.py](test/e2e/test_cuda/test_vllm_throughput.py)
- [test/unit/common/advanced/test_evaluation_functions.py](test/unit/common/advanced/test_evaluation_functions.py)
- [test/unit/common/compressors/test_diffusion_mixin.py](test/unit/common/compressors/test_diffusion_mixin.py)
- [test/unit/common/compressors/test_diffusion_tuning_cache.py](test/unit/common/compressors/test_diffusion_tuning_cache.py)
- [test/unit/common/core/test_entry_normalization.py](test/unit/common/core/test_entry_normalization.py)
- [test/unit/test_cuda/models/test_diffusion.py](test/unit/test_cuda/models/test_diffusion.py)

</details>



This section documents the evaluation systems and architecture designed specifically for diffusion pipelines and multimodal models within AutoRound. It covers the key evaluation metrics like CLIP score, CLIP-IQA, and ImageReward used for diffusion model image quality and alignment assessment, as well as the distinct multimodal evaluation paths. We discuss the implementation details, data flow, and critical classes and functions that enable evaluation in AutoRound.

---

## Purpose and Scope

Diffusion models pose unique challenges in quantization evaluation due to their generative nature producing images from text prompts and the need to capture perceptual and semantic fidelity. Similarly, multimodal models that combine text and vision inputs require specialized evaluation harnesses. AutoRound supports both types with tailored pipelines and metrics integrated into its evaluation framework.

This page explores:

- Diffusion pipeline evaluation metrics: implementation and usage of CLIP score, CLIP-IQA, and ImageReward for qualitative and quantitative diffusion model assessment.
- Data flow for diffusion evaluation starting from text prompts to image generation and metric scoring.
- Multimodal model evaluation: integration paths using HuggingFace, LM-Eval Harness compatibility, and backend management (HF vs vLLM).
- Primary evaluation entrypoints and subsystem collaborations.
- Architectural diagrams bridging natural evaluation concepts to code entities.

---

## 1. Diffusion Pipeline Evaluation

### Key Metrics

AutoRound supports three prominent metrics for diffusion model evaluation:

- **CLIP Score**: Measures semantic similarity between generated image and input text prompt leveraging OpenAI's CLIP model. It quantifies prompt alignment.
- **CLIP-IQA**: A CLIP-based Image Quality Assessment metric, evaluating the perceptual quality of images via CLIP embeddings.
- **ImageReward**: A learned reward model designed to judge image quality and relevance more robustly than the direct CLIP score.

These metrics are specified as CLI arguments or configuration targets under the `--metrics` flag.

---

### Evaluation Function — `evaluate_diffusion_model`

The core function that orchestrates diffusion model evaluation is `evaluate_diffusion_model()` defined at `auto_round/eval/evaluation.py` [auto_round/eval/evaluation.py:121-185]().

**Signature**:
```python
def evaluate_diffusion_model(args, autoround=None, model=None, pipe=None):
    """Evaluate diffusion models."""
```

- Accepts CLI args or config with evaluation parameters.
- Supports two input modes:
  - Provide an existing diffusion pipeline (`pipe`) directly.
  - Or provide an `AutoRound` instance and diffusion model separately.
- Validates inputs, sets correct device and dtype.
- Initializes generation configuration like guidance scale, inference steps, RNG seeds.
- Supports:
  - Single prompt image generation and saving.
  - Batch evaluation from prompt file using the `diffusion_eval` subroutine.
  
Major steps:

1. **Model and Device Setup:**
   - Transfer diffusion pipeline or transformer model to appropriate dtype and device.
   - Check for unsupported meta-device quantized models.

2. **Generation Configuration:**
   - Prepare generation arguments like `guidance_scale`, `num_inference_steps`.
   - Random seed for reproducibility if provided.

3. **Image Outputs:**
   - Single prompt: generate an image and save as PNG.
   - Batch prompts: load prompts from file and evaluate with multiple metrics.

4. **Delegation to `diffusion_eval`:**
   - Actual batch evaluation including metric computation is performed by the helper in the diffusion compressor.

---

### Diffusion Evaluation Workflow with Metrics

The batch evaluation process (invoked inside `evaluate_diffusion_model`) uses the `diffusion_eval` function from `auto_round.compressors.diffusion.eval` [auto_round/eval/eval_cli.py:180-185] and related diffusion-specific modules.

- Inputs a diffusion pipeline instance, prompts, list of metrics, output directory.
- Generates images per prompt.
- Computes requested metrics scored against the prompt:
  - Using CLIP models for semantic similarity.
  - Using additional models for IQA and reward estimation.
- Stores images optionally to disk in the specified save directory.
- Aggregates and logs metric values for comprehensive evaluation.

---

### Data Flow Diagram: Diffusion Evaluation Pipeline

```mermaid
flowchart TD
    A["CLI Args / Config (args)"] --> B["Call evaluate_diffusion_model(args, autoround, model, pipe)"]
    B --> C{"pipe provided?"}
    C -- Yes --> D["Setup pipe device and dtype"]
    C -- No --> E["Setup autoround.pipe and model to device/dtype"]
    D --> F["Prepare generation args: guidance_scale, seed, num_steps"]
    E --> F
    F --> G{"Prompt input?"}
    G -- Single prompt --> H["pipe(prompt) generates images"]
    G -- Prompt file --> I["diffusion_eval(pipe, prompts, metrics, save_dir)"]
    H --> J["Save generated image to disk"]
    I --> K["Generate images batch"]
    K --> L["Compute CLIP, CLIP-IQA, ImageReward metrics"]
    L --> M["Save images and metrics"]
```

---

## 2. Multimodal Model Evaluation

### Integration with LM-Eval Harness

For multimodal models including vision-language and multi-turn dialog architectures, AutoRound uses LM-Eval Harness-compatible evaluation logic. The key function `simple_evaluate_user_model` in `auto_round/eval/evaluation.py` supports multimodal flag `mllm=True` to dispatch evaluation via HuggingFace wrappers.

- Uses `HFMultimodalLM` for Vision-Language Models evaluation and `HFLM` for text-only models.
- Supports batch sizes, tokens per batch, and advanced generation parameters.
- Integrates with LM-Eval's `simple_evaluate()` which manages loading tasks and dataset splits.

---

### CLI Evaluation Interface: `EvalArgumentParser`

The CLI evaluation interface enhances diffusion and multimodal evaluation paradigms by handling arguments specific to each domain in `auto_round/eval/eval_cli.py` [auto_round/eval/eval_cli.py:33-170]().

- Supports `--mllm` for multimodal model evaluation switch.
- Supports diffusion-specific flags:
  - `--prompt_file` (batch diffusion prompts)
  - `--prompt` (single diffusion prompt)
  - `--metrics` for diffusion metrics (e.g., "clip", "clip-iqa", "imagereward")
  - `--image_save_dir` for saving generated images
  - `--guidance_scale` and `--num_inference_steps` for diffusion generation control.
- Includes device mapping and batch size arguments applicable to all evaluations.
- Contains backend selection for evaluation via `--eval_backend` (HuggingFace or vLLM backends).

---

### Backend Dispatch and Model Loading

Evaluation pipelines leverage backend abstractions for inference:

- HuggingFace (`HFLM` and `HFMultimodalLM`) models load standard and multimodal checkpoints.
- vLLM backend supports large-scale efficient multimodal inference.
- Diffusion models rely on the `auto_round` diffusion pipeline, which internally interfaces with `diffusers` or related libraries.

---

## 3. Diffusion-Specific Compressor Integration

### `DiffusionMixin` Class

Diffusion functionality is encapsulated in the `DiffusionMixin` class in `auto_round/compressors/diffusion_mixin.py` [auto_round/compressors/diffusion_mixin.py:33-150]().

- Wraps compressors with diffusion knowledge including generation parameters.
- Maintains:
  - `guidance_scale`
  - `num_inference_steps`
  - `calib_num_inference_steps` (for calibration phase)
  - `generator_seed` for deterministic noise.
- Manages pipeline call kwargs for flexible diffusion generation settings.
- Adjusts batch and gradient accumulation for non-text modules.
- Coexists with compressor base classes supporting quantization and tuning.
- Interfaces tightly with `model_context` holding the diffusion pipeline and transformer.

---

### Diffusion Tuning Cache

An optional GPU buffer caching mechanism for faster SignRound tuning cycles in diffusion is implemented in `DiffusionTuningCache` in `auto_round/compressors/diffusion/tuning_cache.py`.

- Provides bounded CUDA staging buffers for batches to accelerate iterative tuning.
- Manages pinned host and GPU memory asynchronously with a background thread.
- Budget controlled via `diffusion_tuning_cache_size` parameter ("auto" or explicit GiB).
- Influences tuning runtime by caching input batches efficiently.

---

### Diffusion Evaluation Class and Function Interactions

- The evaluation function utilizes the diffusion compressor classes combined with `DiffusionMixin`.
- Calibration datasets (`opens2v`, `coco2014`) supply evaluation prompts.
- Models are evaluated by generating images per prompt and scoring with metrics.
- Images may be saved for visual inspection.

---

## 4. Code Entity to Natural Language Bridge Diagrams

### Diagram 1: Diffusion Model Evaluation Components

```mermaid
graph TD
    CLI["CLI: auto-round -h (eval subcommand)"]
    EvalParser["auto_round.eval.eval_cli.EvalArgumentParser"]
    EvalFunc["auto_round.eval.evaluation.evaluate_diffusion_model()"]
    DiffEval["auto_round.compressors.diffusion.eval.diffusion_eval()"]
    DiffComp["DiffusionMixin (diffusion compressor mixin)"]
    DiffPipe["diffusers.Pipeline (model_context.pipe)"]
    Metrics["Metrics (CLIP, CLIP-IQA, ImageReward)"]
    ImageSaveDir["Image Save Directory"]
    
    CLI --> EvalParser
    EvalParser --> EvalFunc
    EvalFunc --> DiffPipe
    EvalFunc --> DiffEval
    DiffEval --> DiffComp
    DiffEval --> Metrics
    EvalFunc --> ImageSaveDir
```

### Diagram 2: Multimodal Model Evaluation Flow

```mermaid
graph TD
    CLI["CLI: auto-round eval --mllm"]
    EvalParser["auto_round.eval.eval_cli.EvalArgumentParser"]
    SimpleEval["auto_round.eval.evaluation.simple_evaluate_user_model()"]
    HFMultiLM["lm_eval.models.hf_vlms.HFMultimodalLM"]
    HFTextLM["lm_eval.models.huggingface.HFLM"]
    LMHarness["LM Evaluation Harness"]
    
    CLI --> EvalParser
    EvalParser --> SimpleEval
    SimpleEval -- mllm=True --> HFMultiLM
    SimpleEval -- mllm=False --> HFTextLM
    HFMultiLM --> LMHarness
    HFTextLM --> LMHarness
```

---

## Summary

The AutoRound evaluation subsystem provides comprehensive tools for:

- Quantitative and perceptual evaluation of diffusion models through generation with pipeline and prompt inputs.
- Computing state-of-the-art metrics (CLIP score, CLIP-IQA, ImageReward) to assess image generation quality.
- Supporting multimodal model evaluation via LM-Eval harness integration and flexible backends.
- Offering CLI-level argument parsing to unify diffusion and multimodal evaluation workflows.
- Leveraging diffusion-specific mixin compressors and GPU tuning caches to optimize performance during evaluation.

This system bridges natural language prompts to visual outputs and automated scoring, enabling robust measurement of quantized model quality after compression.

---

### Sources

- `auto_round/eval/evaluation.py:21-185`
- `auto_round/eval/eval_cli.py:33-170`
- `auto_round/compressors/diffusion_mixin.py:33-150`
- `auto_round/compressors/diffusion/tuning_cache.py:1-158`
- `auto_round/compressors/diffusion/README.md`

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/alg_202508.md](docs/alg_202508.md)
- [docs/mxnv_acc.md](docs/mxnv_acc.md)
- [examples/Cloudflare-clef/clef-flash_W4A16.ipynb](examples/Cloudflare-clef/clef-flash_W4A16.ipynb)
- [examples/Cloudflare-clef/clef_W4A16.ipynb](examples/Cloudflare-clef/clef_W4A16.ipynb)
- [examples/DotsOCR/DotsmOCR_W4A16.ipynb](examples/DotsOCR/DotsmOCR_W4A16.ipynb)
- [examples/LightOnOCR/LightOnOCR-3-0.8B_W4A16.ipynb](examples/LightOnOCR/LightOnOCR-3-0.8B_W4A16.ipynb)
- [examples/LightOnOCR/LightOnOCR-3-4B_W4A16.ipynb](examples/LightOnOCR/LightOnOCR-3-4B_W4A16.ipynb)
- [examples/LiquidAI/LiquidAId3B_W4A16.ipynb](examples/LiquidAI/LiquidAId3B_W4A16.ipynb)
- [examples/Muse-Glimmer/Muse-Glimmer_W2A16.ipynb](examples/Muse-Glimmer/Muse-Glimmer_W2A16.ipynb)
- [examples/Muse-Glimmer/Muse-Glimmer_W4A16.ipynb](examples/Muse-Glimmer/Muse-Glimmer_W4A16.ipynb)
- [examples/NuExtract3/NuExtract3_W4A16.ipynb](examples/NuExtract3/NuExtract3_W4A16.ipynb)
- [examples/Qwen3.5/Qwen3.5-0.8B_NVFP4.ipynb](examples/Qwen3.5/Qwen3.5-0.8B_NVFP4.ipynb)
- [examples/Qwen3.5/Qwen3.5-2B_NVFP4.ipynb](examples/Qwen3.5/Qwen3.5-2B_NVFP4.ipynb)
- [examples/Qwen3.5/Qwen3.5-4B_NVFP4.ipynb](examples/Qwen3.5/Qwen3.5-4B_NVFP4.ipynb)
- [examples/Qwen3.5/Qwen3.5-9B_NVFP4.ipynb](examples/Qwen3.5/Qwen3.5-9B_NVFP4.ipynb)
- [examples/Qwen3.5/Qwen3_5_0.8B_W4A16.ipynb](examples/Qwen3.5/Qwen3_5_0.8B_W4A16.ipynb)
- [examples/Qwen3.5/Qwen3_5_4B_W2A16.ipynb](examples/Qwen3.5/Qwen3_5_4B_W2A16.ipynb)
- [examples/Qwen3.5/Qwen3_5_4B_W4A16.ipynb](examples/Qwen3.5/Qwen3_5_4B_W4A16.ipynb)
- [examples/Qwen3.5/Qwen3_5_9B_W4A16.ipynb](examples/Qwen3.5/Qwen3_5_9B_W4A16.ipynb)
- [examples/Qwen3.8/Qwen3_8_27B_W4A16.ipynb](examples/Qwen3.8/Qwen3_8_27B_W4A16.ipynb)
- [examples/vLLM-sr/d3-mini_W4A16.ipynb](examples/vLLM-sr/d3-mini_W4A16.ipynb)

</details>



This page provides practical, end-to-end examples and recipes illustrating how to quantize various model types with AutoRound. The examples cover text models, multimodal models, multiple quantization schemes (e.g., Qwen3.5 NVFP4/W4A16), different export formats, and deployment on diverse hardware backends. These notebooks demonstrate best practices and key configurations, supporting beginners and advanced users alike.

For detailed API descriptions, refer to [Python API Reference](#6). For an overview of quantization schemes, consult [Quantization Schemes](#4.1).

---

## 13.1 Practical Notebook Examples Overview

The `examples/` directory contains notebooks focusing on different scenarios and model families:

| Example Name                  | Model / Focus                 | Quantization Scheme   | Key Features and Usage                          |
|------------------------------|------------------------------|----------------------|------------------------------------------------|
| Qwen3.5 NVFP4/W4A16           | Qwen3.5 2B, 4B, 9B etc.      | NVFP4 / W4A16         | NVIDIA FP4, weight/activation quantization, recommended configs, exporting in `llm_compressor` format, HuggingFace Hub integration |
| LightOnOCR                   | LightOn OCR 3B-4B and 0.8B    | W4A16                 | Multimodal image-text-to-text model quantization, handling processor, large seq length calibration, multi-format export |
| DotsOCR                      | Dots.mOCR model               | W4A16                 | Causal LM with OCR focus, tokenizer and remote code handling, compatible with HuggingFace Hub |
| Muse-Glimmer                 | Muse-Glimmer family           | W2A16/W4A16           | Includes recipes for 2-bit weights as well, uses sign-round config tuning |
| vLLM-sr                      | Small vLLM model (d3-mini)    | W4A16                 | Small scale example highlighting vLLM compatibility and SignRound tuning |

Each notebook follows a common workflow pattern:

1. Environment setup and dependency installation.
2. Model download and loading (using HuggingFace APIs).
3. Tokenizer and processor initialization.
4. Algorithm configuration and AutoRound pipeline instantiation.
5. Calibration quantization.
6. Multi-format export and optionally pushing to HuggingFace Hub.

Sources: Multiple notebooks in `examples/` directory, eg. [examples/Qwen3.5/Qwen3.5-9B_NVFP4.ipynb:1-191](), [examples/LightOnOCR/LightOnOCR-3-4B_W4A16.ipynb:1-201]().

---

## 13.2 Example: Qwen3.5 NVFP4 Quantization (Multi-Model: 2B, 4B, 9B)

### Summary

This collection demonstrates quantizing Qwen3.5 models using the NVIDIA FP4 (NVFP4) scheme, which supports reduced memory usage and accelerated inference on compatible NVIDIA hardware. The notebooks cover different model sizes including Qwen3.5 2B, 4B, and 9B.

### Implementation Highlights

- Dependencies include `transformers`, `auto-round`, `compressed-tensors`, and GitHub repos for linear attention and convolution.
- Models are loaded with `AutoModelForImageTextToText` and the corresponding `AutoProcessor` and tokenizer.
- Quantization algorithm configuration is done via `SignRoundConfig` specifying:
  - Iterations (e.g., 1000)
  - Group size of 16 (required for NVFP4)
  - Symmetric quantization enabled
- AutoRound initialization specifies:
  - `scheme="NVFP4"`
  - Exclusion of layers like `linear_attn`, `mtp`, and `visual` from quantization
  - Layer-specific config overriding MTP layers to BF16 precision
  - Disabling `torch.compile` to avoid NVFP4 warnings
  - Calibration on 512 samples, batch sizes of 4, sequence length of 2048
- Quantize and export uses compressed-tensors format (`llm_compressor`) tailored for NVFP4 inference with vLLM or Neural Magic.
- Example includes HuggingFace Hub login and repo upload for model sharing.

### Dataflow Diagram

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    ModelName["Qwen3.5-9B/4B/2B"]
    UserConfig["User configs: group_size=16, iters=1000, sym=True"]
    Download["Download model & tokenizer"]
  end

  subgraph "Code Entity Space"
    LoadModel["transformers.AutoModelForImageTextToText.from_pretrained"]
    LoadProcessor["transformers.AutoProcessor.from_pretrained"]
    SignCfg["auto_round.ExtraConfig.SignRoundConfig"]
    AR["auto_round.main.AutoRound"]
    Quantize["AutoRound.quantize_and_save"]
    Export["Multi-format Export (llm_compressor)"]
  end

  ModelName --> Download
  Download --> LoadModel & LoadProcessor
  UserConfig --> SignCfg
  LoadModel & LoadProcessor --> AR
  SignCfg --> AR
  AR --> Quantize --> Export
```

Sources: [examples/Qwen3.5/Qwen3.5-9B_NVFP4.ipynb:50-191](), [examples/Qwen3.5/Qwen3.5-4B_NVFP4.ipynb:50-191](), [examples/Qwen3.5/Qwen3.5-2B_NVFP4.ipynb:50-191]()

---

## 13.3 Example: LightOnOCR 3-4B W4A16 Quantization

### Summary

This notebook demonstrates quantizing the LightOnOCR 3-4B (also 0.8B variant) multimodal image-to-text model using the W4A16 scheme (4-bit weights, 16-bit activations).

### Implementation Highlights

- Dependency management includes installing transformers, auto-round, and experimental repos for linear attention and convolution support.
- HuggingFace Hub login and local model download for the LightOnOCR model.
- Model loading as `AutoModelForImageTextToText`, with associated image-text processor.
- Tokenizer extraction from processor.
- SignRound optimization configured with:
  - 1200 iterations (longer for higher accuracy)
  - Group size=32 (must be ≥ 32 for vLLM compatibility)
  - Symmetric quantization enabled
- AutoRound instantiated with:
  - `scheme="W4A16"`
  - Calibration set to 512 samples, batch_size=4, sequence length 4096 (long context for OCR processing)
  - Torch compilation enabled for acceleration
  - Non-text modules left unquantized
- Post-quantization saves in three formats:
  - AutoRound native (`auto_round`)
  - AutoGPTQ (`auto_gptq`)
  - Compressed-tensors (`llm_compressor`)
- Upload helper handles pushing the quantized model and auxiliary remote code files (necessary for processor and inference) to HuggingFace Hub.

### Dataflow Diagram

```mermaid
flowchart TD
  subgraph "Natural Language Space"
    ModelName["lightonai/LightOnOCR-3-4B"]
    Download["Download and Local Cache"]
    UserConfig["SignRoundConfig(iters=1200, group_size=32, sym=True)"]
  end

  subgraph "Code Entity Space"
    LoadModel["AutoModelForImageTextToText.from_pretrained"]
    LoadProc["AutoProcessor.from_pretrained"]
    AR["AutoRound(model, tokenizer, processor, scheme='W4A16', alg_configs)"]
    Quantize["AutoRound.quantize_and_save(formats='auto_round,auto_gptq,llm_compressor')"]
    PushHub["push_to_hub() helper"]
  end

  ModelName --> Download --> LoadModel & LoadProc
  UserConfig --> AR
  LoadModel & LoadProc --> AR
  AR --> Quantize --> PushHub
```

Sources: [examples/LightOnOCR/LightOnOCR-3-4B_W4A16.ipynb:60-201](), [examples/LightOnOCR/LightOnOCR-3-0.8B_W4A16.ipynb:60-192]()

---

## 13.4 Example: DotsOCR W4A16 Quantization

### Summary

This example concentrates on quantizing a specific OCR-focused causal LM, `dots-studio/dots.mocr`, with emphasis on tokenizer compatibility and remote code execution trust for model loading.

### Implementation Highlights

- Initial dependency installs and environment setup reducing tokenizer parallelism.
- Model load with `AutoModelForCausalLM.from_pretrained` enabling trusted remote code for custom model architectures.
- Processor and tokenizer loaded accordingly.
- The sign-round algorithm configured with:
  - 1000 iterations
  - Group size=32 for symmetric quantization compatible with vLLM GPTQ kernels.
- AutoRound configured for W4A16 scheme with calibration of 512 samples and batch size 4.
- Multi-format export includes `auto_round` and `auto_gptq` formats for broad compatibility.
- HuggingFace Hub integration for model sharing.
  
### Implementation Detail Table

| Step                     | Code Entity / Method                               | Role                                                |
|--------------------------|---------------------------------------------------|-----------------------------------------------------|
| Model Loading            | `transformers.AutoModelForCausalLM.from_pretrained` | Custom causal LM loading with remote code trusted   |
| Processor Loading        | `transformers.AutoProcessor.from_pretrained`      | Preprocessing and tokenization                       |
| Algorithm Config         | `auto_round.SignRoundConfig`                       | Gradient-based rounding optimization settings       |
| AutoRound Initialization | `auto_round.AutoRound`                             | Quantization pipeline instantiation                  |
| Quantization & Export    | `AutoRound.quantize_and_save`                      | Calibration + export to multiple formats             |

Sources: [examples/DotsOCR/DotsmOCR_W4A16.ipynb:40-192]()

---

## 13.5 Other Noteworthy Recipes

### Muse-Glimmer W2A16 / W4A16

- Demonstrates 2-bit weight quantization, which is more delicate and requires more iterations and careful tuning.
- Uses `SignRoundConfig` with adjusted iteration counts for balanced calibration time and accuracy.

### vLLM-sr Small Model Example

- Focuses on a smaller vLLM model (`d3-mini`), showcasing usage in resource-constrained environments.
- Uses W4A16 scheme, illustrating the standard flow of quantization for light models.

### Cloudflare Models: Clef & Clef-Flash

- Quantization recipes for Cloudflare Clef models demonstrate typical W4A16 precision workflows.
- Utilizes `AutoModelForImageTextToText` transformer interface.
- Includes layer ignoring strategies and layer config overrides to preserve specific non-text modules in BF16.

### LiquidAI d1-3B W4A16

- Quantization of LiquidAI's 3 billion parameter model using W4A16 settings.
- Export optimized for Transformers native loader.

Sources: Various notebooks in `examples/` folders, e.g. [examples/LiquidAI/LiquidAId3B_W4A16.ipynb:40-170](), [examples/Cloudflare-clef/clef_W4A16.ipynb:40-190](), [examples/Cloudflare-clef/clef-flash_W4A16.ipynb:40-191]()

---

## 13.6 Cross-Reference Diagram: Natural Language Use Cases to Code Entities

```mermaid
flowchart LR
    subgraph "Natural Language Model Examples"
      Qwen35["Qwen3.5 NVFP4 W4A16"]
      LightOn["LightOnOCR W4A16"]
      DotsOCR["DotsOCR W4A16"]
      MuseGlimmer["Muse-Glimmer W2A16/W4A16"]
      vLLMSR["vLLM-sr Small W4A16"]
    end

    subgraph "Primary Code Entities"
      AR_Class["auto_round.AutoRound"]
      SignCfg["auto_round.SignRoundConfig"]
      ModelLoad["transformers.AutoModel*"]
      ProcessorLoad["transformers.AutoProcessor"]
      QuantizeSave["AutoRound.quantize_and_save()"]
      PushHub["HuggingFace Hub push_to_hub()"]
    end

    Qwen35 --> ModelLoad
    Qwen35 --> ProcessorLoad
    Qwen35 --> SignCfg
    Qwen35 --> AR_Class
    Qwen35 --> QuantizeSave

    LightOn --> ModelLoad
    LightOn --> ProcessorLoad
    LightOn --> SignCfg
    LightOn --> AR_Class
    LightOn --> QuantizeSave
    LightOn --> PushHub

    DotsOCR --> ModelLoad
    DotsOCR --> ProcessorLoad
    DotsOCR --> SignCfg
    DotsOCR --> AR_Class
    DotsOCR --> QuantizeSave
    DotsOCR --> PushHub

    MuseGlimmer --> SignCfg
    MuseGlimmer --> AR_Class
    MuseGlimmer --> QuantizeSave

    vLLMSR --> SignCfg
    vLLMSR --> AR_Class
    vLLMSR --> QuantizeSave
```

Sources: [examples/Qwen3.5/Qwen3.5-9B_NVFP4.ipynb:50-191](), [examples/LightOnOCR/LightOnOCR-3-4B_W4A16.ipynb:60-201](), [examples/DotsOCR/DotsmOCR_W4A16.ipynb:40-192](), [examples/Muse-Glimmer/Muse-Glimmer_W2A16.ipynb](), [examples/vLLM-sr/d3-mini_W4A16.ipynb]()

---

## 13.7 Summary: Common Pattern of Examples

| Phase                 | Description                                                                                  | Key Classes/Functions                      |
|-----------------------|----------------------------------------------------------------------------------------------|------------------------------------------|
| Initialization        | Set environment variables, import necessary libraries and extensions                         | `torch`, `auto_round.AutoRound`, `transformers` |
| Model & Tokenizer Load | Load model and processor/tokenizer for the calibration dataset                               | `AutoModelForImageTextToText`, `AutoProcessor` |
| Algorithm Setup       | Configure quantization parameters with `SignRoundConfig` or other algorithm configs        | `SignRoundConfig`                        |
| AutoRound Pipeline    | Instantiate AutoRound with model, tokenizer, processor, scheme, and config                  | `AutoRound.__init__`                     |
| Quantization          | Run calibration and tuning using `quantize_and_save()` with desired output formats          | `AutoRound.quantize_and_save`            |
| Export & Upload       | Optionally push quantized model with auxiliary code files to HuggingFace Hub                 | `HfApi`, `create_repo`, `upload_folder` |

Sources: Various example notebooks as above.

---

# Conclusion

The extensive set of practical notebooks in the `examples/` directory illustrates the flexibility and configurability of AutoRound for quantizing multiple model architectures (text, multimodal, OCR-specialized), using various quantization formats (NVFP4, W4A16, W2A16) and export schemas. The shared best practices around algorithm tuning, calibration dataset sizes, and selective layer quantization provide a strong foundation for adapting AutoRound to new models and use cases.

---

### References

- [examples/Qwen3.5/Qwen3.5-9B_NVFP4.ipynb]  
- [examples/Qwen3.5/Qwen3.5-4B_NVFP4.ipynb]  
- [examples/Qwen3.5/Qwen3.5-2B_NVFP4.ipynb]  
- [examples/LightOnOCR/LightOnOCR-3-4B_W4A16.ipynb]  
- [examples/DotsOCR/DotsmOCR_W4A16.ipynb]  
- [examples/Cloudflare-clef/clef_W4A16.ipynb]  
- [examples/Cloudflare-clef/clef-flash_W4A16.ipynb]  
- [examples/LiquidAI/LiquidAId3B_W4A16.ipynb]  
- [examples/Muse-Glimmer/Muse-Glimmer_W2A16.ipynb]  
- [examples/vLLM-sr/d3-mini_W4A16.ipynb]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/adapt-new-diffusion-model/SKILL.md](.claude/skills/adapt-new-diffusion-model/SKILL.md)
- [.claude/skills/adapt-new-llm/SKILL.md](.claude/skills/adapt-new-llm/SKILL.md)
- [.claude/skills/add-export-format/SKILL.md](.claude/skills/add-export-format/SKILL.md)
- [.claude/skills/add-quantization-datatype/SKILL.md](.claude/skills/add-quantization-datatype/SKILL.md)
- [.claude/skills/add-vlm-model/SKILL.md](.claude/skills/add-vlm-model/SKILL.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [auto_round_extension/ark/auto_round_kernel/sparse_attention.py](auto_round_extension/ark/auto_round_kernel/sparse_attention.py)
- [test/unit/common/algorithms/test_rotation.py](test/unit/common/algorithms/test_rotation.py)

</details>



This document provides an overview of the development workflow, testing infrastructure, and CI/CD pipeline for contributors to the AutoRound project. It guides you through setting up the development environment, running tests locally and in CI, and following contribution guidelines.

For detailed information about specific topics, refer to the child pages:
- Test infrastructure, fixtures, multi-platform suites, and integration tests: see [Test Infrastructure](#14.1)
- CI/CD pipeline configuration, GPU/HPU/XPU pipelines, AI failure analysis, and release process: see [CI/CD Pipeline](#14.2)

---

## Purpose and Scope

This page is intended as a high-level guide for developers contributing to AutoRound. It covers:

- Development environment setup including linting and formatting.
- Overview of the organized test infrastructure covering multiple hardware backends (CPU, CUDA, HPU, XPU, ARK).
- How continuous integration and delivery pipelines operate.
- Pull request preparation and review process.
- Links to deeper guides in child pages.

Detailed technical and configuration specifics are covered in the linked child pages.

---

## Development Environment Setup

### Linting and Formatting

AutoRound enforces code quality with a standardized set of pre-commit hooks defined in `.pre-commit-config.yaml`. These are triggered automatically before commits to ensure consistency.

| Tool     | Purpose             | Configuration Highlights              |
|----------|---------------------|-------------------------------------|
| `black`  | Code formatting     | Line length set to 120               |
| `ruff`   | Linting             | Selected error codes (E4, E7, E9, F, NPY, FURB) |
| `isort`  | Import sorting      | Profile aligned with `black`         |
| `codespell` | Spelling checks  | Excludes some generated files        |
| `bandit` | Security scanning   | Targets `auto_round/` and extensions |

Local installation of `pre-commit` is recommended to automatically run these checks.

### Installing Dependencies

The project supports CPU-only, HPU, CUDA, and other platforms. Dependency installation varies accordingly. In CI environments, the `uv` utility is used for reliable dependency caching and installation.

**Example: CPU environment setup**
```bash
uv pip install -r requirements.txt
uv pip install -r requirements-cpu.txt
uv pip install .
```

**Example: HPU environment setup**
```bash
pip install build
BUILD_HPU_ONLY=1 python -m build
pip install dist/*.whl
pip install -r test/unit/test_hpu/requirements.txt
```

Refer to `.azure-pipelines/template/ut-template.yml` for CI dependency installation commands.

---

## Test Organization

AutoRound organizes tests to run efficiently across multiple hardware platforms. Tests are divided by backend and type (unit, integration, e2e), allowing selective execution in CI and local setups.

### Test Suites and Helpers Mapping

This diagram shows how testing concepts in natural language map to code entities and directories in the project:

**Test Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TestSuites["Hardware Test Suites"]
        UtilityHelpers["Test Helpers & Fixtures"]
        CICD["CI/CD Pipelines"]
    end

    subgraph "Code Entity Space"
        CPU["test/unit/test_cpu/"]
        CUDA["test/unit/test_cuda/"]
        HPU["test/unit/test_hpu/"]
        XPU["test/unit/test_xpu/"]
        ARK["test/unit/test_ark/"]
        AzureYAML[".azure-pipelines/unit-test.yml"]
        CudaYAML[".azure-pipelines/unit-test-cuda.yml"]
    end

    TestSuites -.-> CPU
    TestSuites -.-> CUDA
    TestSuites -.-> HPU
    TestSuites -.-> XPU
    TestSuites -.-> ARK
    CICD -.-> AzureYAML
    CICD -.-> CudaYAML
```
Sources: [.azure-pipelines/unit-test.yml:23-30](), [.azure-pipelines/unit-test-cuda.yml:10-18](), [.azure-pipelines/unit-test-xpu.yml:10-14](), [.azure-pipelines/unit-test-hpu.yml:10-13]()

### Hardware-specific Test Suites

- **CPU tests** reside in `test/unit/test_cpu/`
- **CUDA tests** reside in `test/unit/test_cuda/`
- **HPU tests** reside in `test/unit/test_hpu/`
- **XPU tests** reside in `test/unit/test_xpu/`
- **ARK special tests** reside in `test/unit/test_ark/`

Test helpers and common pytest fixtures support multi-platform testing and can be found throughout `test/` directories.

### Integration and E2E Tests

Integration tests cover compatibility and functionality across core inference frameworks (e.g., LLM-Compressor, vLLM/SGLang, ARK kernels). These tests ensure end-to-end correctness beyond unit tests.

---

## CI/CD Pipeline

### Pipeline Overview

AutoRound uses Azure Pipelines with specialized YAML configurations and scripts. The pipeline runs on a trigger-per-PR basis and splits work by hardware platform:

**CI/CD Pipeline Execution Flow**
```mermaid
graph TD
    subgraph "Azure Pipelines"
        Trigger["PR Trigger"]
        BuildLib["Build auto-round-lib"]
        UT["Unit Test Stage"]
        Cov["Collect Coverage"]
    end

    subgraph "Environment Execution"
        RunUT["run_ut.sh (CPU)"]
        RunCUDA["run_cuda_ut.sh (CUDA)"]
        RunXPU["run_ut_xpu.sh (XPU)"]
        RunHPU["run_ut_hpu.sh (HPU)"]
    end

    Trigger --> BuildLib
    BuildLib --> UT
    UT --> Cov
    
    UT -- "CPU Partition" --> RunUT
    UT -- "CUDA Partition" --> RunCUDA
    UT -- "XPU Partition" --> RunXPU
    UT -- "HPU Partition" --> RunHPU
```
Sources: [.azure-pipelines/unit-test.yml:58-90](), [.azure-pipelines/scripts/ut/run_ut.sh:165-180](), [.azure-pipelines/scripts/cuda_unit_test/run_cuda_ut.sh:56-113](), [.azure-pipelines/scripts/ut/run_ut_xpu.sh:122-134](), [.azure-pipelines/scripts/ut/run_ut_hpu.sh:85-93]()

### Test Execution Optimization

- Change-based filtering scripts detect only relevant tests impacted by a PR, speeding up CI runs [.azure-pipelines/scripts/ut/detect_changed_tests.sh:7]().
- CUDA tests are triggered separately and can be requested via GitHub comments in PRs for efficiency [.github/pull_request_template.md:22-23]().

### Coverage and Performance Testing

- Code coverage is collected and aggregated across platforms, ensuring no coverage regressions.
- Periodic performance testing tracks quantization speed and inference latency under real workloads.

---

## Pull Request Process and Contribution Guidelines

### PR Pre-Submission Checklist

Contributors should ensure:

1. All relevant local tests pass on intended platforms (CPU, CUDA, HPU, XPU).
2. Code passes pre-commit linting and formatting hooks.
3. Adequate test coverage is added for new features or fixes.
4. PR does not significantly reduce coverage or introduce flaky tests.
5. CUDA tests are run by triggering `/azp run Unit-Test-CUDA-AutoRound` if CUDA changes are made.

### PR Review Focus

Reviewers will evaluate based on:

- Hardware compatibility: Changes should not break tests outside the target platform.
- Test adequacy: Each feature or bug fix must be properly tested.
- Resource usage: Tests must be efficient and respect CI environment limits.
- Security and code quality: As enforced by linting and pre-commit checks.

### Contribution Governance

- All contributions must be signed off by the author as per Developer Certificate of Origin in `CONTRIBUTING.md`.
- Contributors agree to abide by the Code of Conduct outlined in `CODE_OF_CONDUCT.md`.
- Security vulnerabilities should be reported as detailed in `SECURITY.md`.

---

## Agent Skills for Development

AutoRound includes modular skill documents that guide contributors on adapting the system for new model architectures or formats, e.g.:

- `adapt-new-llm` skill for integrating new LLMs with custom layers or MoE handling.
- `add-vlm-model` skill for supporting new vision-language models with multimodal calibration.
- `adapt-new-diffusion-model` skill for adding new diffusion architectures handling hybrid AR+DiT pipelines.

These modular skill guides assist developers in extending AutoRound’s architecture safely and effectively.

---

## Summary

This page provided a high-level overview of:

- Development environment setup with quality enforcement tools.
- Structured test infrastructure organizing tests by hardware platform.
- CI/CD pipeline execution flow and optimization for multi-platform tests.
- PR process and contribution guidelines ensuring code quality and security.
- Providing links to detailed child pages and skill guides supporting extensibility.

For in-depth guidance, please refer to the child pages:
- [Test Infrastructure](#14.1)
- [CI/CD Pipeline](#14.2)

---

# References and Sources

- `.azure-pipelines/unit-test.yml`
- `.azure-pipelines/unit-test-cuda.yml`
- `.azure-pipelines/scripts/ut/run_ut.sh`
- `.azure-pipelines/scripts/cuda_unit_test/run_cuda_ut.sh`
- `test/unit/test_cpu/`, `test/unit/test_cuda/`, `test/unit/test_hpu/`, `test/unit/test_xpu/`
- `.pre-commit-config.yaml`
- `CONTRIBUTING.md`
- `CODE_OF_CONDUCT.md`
- `SECURITY.md`
- `.claude/skills/adapt-new-llm/SKILL.md`
- `.claude/skills/add-vlm-model/SKILL.md`
- `.claude/skills/adapt-new-diffusion-model/SKILL.md`

---

# Development and Testing page completed.

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/conftest.py](test/conftest.py)
- [test/e2e/test_cuda/test_moe_accuracy.py](test/e2e/test_cuda/test_moe_accuracy.py)
- [test/fixtures.py](test/fixtures.py)
- [test/helpers.py](test/helpers.py)
- [test/unit/common/utils/test_common_utils.py](test/unit/common/utils/test_common_utils.py)
- [test/unit/common/utils/test_device.py](test/unit/common/utils/test_device.py)
- [test/unit/test_cpu/models/test_block_names.py](test/unit/test_cpu/models/test_block_names.py)
- [test/unit/test_cuda/algorithms/test_block_runner.py](test/unit/test_cuda/algorithms/test_block_runner.py)
- [test/unit/test_cuda/algorithms/test_config_resolver.py](test/unit/test_cuda/algorithms/test_config_resolver.py)
- [test/unit/test_cuda/algorithms/test_sign_sgd_pipeline.py](test/unit/test_cuda/algorithms/test_sign_sgd_pipeline.py)
- [test/unit/test_cuda/auto_scheme/test_auto_scheme.py](test/unit/test_cuda/auto_scheme/test_auto_scheme.py)
- [test/unit/test_cuda/compressors/test_layer_config.py](test/unit/test_cuda/compressors/test_layer_config.py)
- [test/unit/test_cuda/export/test_autoround_int_export.py](test/unit/test_cuda/export/test_autoround_int_export.py)
- [test/unit/test_cuda/export/test_fp8_schemes.py](test/unit/test_cuda/export/test_fp8_schemes.py)
- [test/unit/test_cuda/export/test_mxfp_nvfp.py](test/unit/test_cuda/export/test_mxfp_nvfp.py)
- [test/unit/test_cuda/export/test_nvfp_autoround_export.py](test/unit/test_cuda/export/test_nvfp_autoround_export.py)
- [test/unit/test_cuda/models/test_fp8_model.py](test/unit/test_cuda/models/test_fp8_model.py)
- [test/unit/test_cuda/models/test_special_model.py](test/unit/test_cuda/models/test_special_model.py)
- [test/unit/test_cuda/quantization/test_act_quantization.py](test/unit/test_cuda/quantization/test_act_quantization.py)
- [test/unit/test_cuda/quantization/test_mxfp_nvfp.py](test/unit/test_cuda/quantization/test_mxfp_nvfp.py)

</details>



## Purpose and Scope

This document details the comprehensive test infrastructure implemented for the AutoRound quantization framework. It covers test organization, pytest fixtures and helpers, multi-platform test suites targeting CPU, CUDA, HPU, XPU, ARK, MLX devices, and the arrangement of integration/end-to-end (e2e) tests. The goal is to ensure correctness, performance, and cross-device compatibility of AutoRound's quantization algorithms, export formats, and inference backends by employing a scalable, reproducible, and maintainable testing framework.

## Test Organization

AutoRound’s tests are organized hierarchically by platform and test scope to balance coverage and runtime efficiency.

### Test Tiering

- **unit/**: Fast, focused unit and component tests validating core functionality and small workflows. Executed on every Pull Request (PR) to catch regressions early.
- **integration/**: Tests combining AutoRound with third-party frameworks such as vLLM, SGLang, and LLM-Compressor. These tests run on nightly builds to cover cross-system functionality.
- **e2e/**: Full-model level tests including real inference engines that verify the entire quantization-inference pipeline end-to-end. Typically invoked manually due to cost and runtime.

### Platform-Based Subdivisions

Each platform receives specialized tests under its own subdirectory inside `unit/` and `integration/`, facilitating isolated testing of device-specific kernels and features.

```mermaid
graph TB
    TestRoot["test/"];

    subgraph "Platform Test Suites"
        CPU["unit/test_cpu/ - CPU tests"]
        CUDA["unit/test_cuda/ - CUDA GPU tests"]
        HPU["unit/test_hpu/ - Habana Gaudi HPU tests"]
        XPU["unit/test_ark/ - XPU/ARK tests"]
        MLX["unit/test_mlx/ - MLX tests"]
    end

    subgraph "Shared Infrastructure"
        Fixtures["fixtures.py - Pytest fixtures"]
        Helpers["helpers.py - Test utilities & helpers"]
        Conftest["conftest.py - Global pytest hooks & config"]
    end

    TestRoot --> CPU
    TestRoot --> CUDA
    TestRoot --> HPU
    TestRoot --> XPU
    TestRoot --> MLX
    TestRoot --> Fixtures
    TestRoot --> Helpers
    TestRoot --> Conftest
```

This layout promotes clear separation of concerns and the reuse of shared test infrastructure components.

**Sources:** [test/README.md:13-34](), [test/README.md:186-193](), [test/conftest.py:7-8]()

## Fixture System

The test suite extensively relies on `pytest` fixtures to provide reusable test data and environments, notably "tiny" models, which are miniature versions of large pretrained models truncated to minimal size (e.g., 1-2 layers). This facilitates rapid test runs without the overhead of full model downloads or heavy computation.

### Tiny Model Generation Flow

Tiny models are generated via the function `save_tiny_model` which systematically modifies model configurations to shrink them, supporting various architectures including multimodal and Mixture-of-Experts (MoE) models.

```mermaid
graph LR
    NL["Natural Language Space"] -->|Model Name| PathHelper[get_model_path()]
    PathHelper --> Slicer[_reduce_config_layers()]
    Slicer --> Saver[save_tiny_model()]
    Saver --> Fixture[tiny_*_model_path pytest fixture]
```

- **`get_model_path()`** resolves whether a model name corresponds to a remote repo or a local cached path.
- **`_reduce_config_layers()`** (internal) manipulates model configs to reduce layer counts and sizes.
- **`save_tiny_model()`** persists the reduced model locally for repeated reuse.
- Corresponding pytest session-scoped fixtures yield these paths for tests.

### Key Fixtures Examples

| Fixture Name                | Scope       | Type        | Description                              |
|----------------------------|-------------|-------------|------------------------------------------|
| `tiny_opt_model_path`       | session     | str (path)  | 2-layer OPT model tiny version            |
| `tiny_qwen_model_path`      | session     | str (path)  | Tiny Qwen model version                    |
| `tiny_flux_model_path`      | session     | str (path)  | Single-layer Flux diffusion model         |
| `tiny_qwen_vl_model_path`   | session     | str (path)  | 3-layer Qwen-VL multimodal model          |
| `dataloader`                | session     | object      | Dataset loader fixture for calibration    |

These fixtures are implemented in [test/fixtures.py:34-215]() and constructed using helpers in [test/helpers.py:144-230]().

**Sources:** [test/helpers.py:144-174](), [test/helpers.py:177-200](), [test/fixtures.py:34-215]()

## Platform-Specific Test Suites

### CPU Test Infrastructure

CPU tests prioritize core logic verification, CI-friendly speed, and basic quantization feature correctness.

- Validate proper parsing and application of `layer_config` overrides for quantization bit-widths [test/unit/test_cpu/core/test_autoround.py:1-142]().
- Confirm mixed-precision AutoScheme functionality including the correctness of the dynamic programming bit assignment algorithm [test/unit/test_cpu/schemes/test_auto_scheme.py:1-145]().
- CLI tests ensure valid argument parsing and execution with options like `--eval` and multi-layer configs [test/unit/test_cpu/utils/test_cli_usage.py:1-210]().
- Tests use timeout decorators for expensive runs, with a 30-second default limit in CI [test/unit/test_cpu/core/test_autoround.py:39-48]().

### CUDA and Specialized Device Infrastructure

CUDA tests verify GPU-specific kernels, quantization workflows, and export format compatibility with GPU inference runtimes.

- **HPU (Habana Gaudi) Tests**: Enabled by the `--mode` pytest option in `conftest.py` allowing switching between `lazy` and `compile` modes (reflects HPU compile modes) [test/conftest.py:39-67]().
- **Torch Compile Control**: By default, tests patch `torch.compile` to a no-op to speed up and stabilize tests; opt-in real compilation flagged with `@pytest.mark.enable_torch_compile` [test/conftest.py:74-88]().
- Validate multi-backend support with heavy use of `AutoRound` quantization flows, including advanced quantization schemes like MXFP4, NVFP4, FP8, and MoE setups [test/unit/test_cuda/models/test_fp8_model.py:1-139]().
- Export and reload tests cover multiple backend formats (auto_round, gguf, etc.) and check for correctness of quantized weights and model forward outputs [test/unit/test_cuda/export/test_autoround_int_export.py:1-146]().

These test suites also feature large models calibration with datasets and multi-platform device distribution.

**Sources:** [test/conftest.py:39-88](), [test/unit/test_cuda/models/test_fp8_model.py:1-139](), [test/unit/test_cuda/quantization/test_mxfp_nvfp.py:1-127](), [test/unit/test_cuda/export/test_autoround_int_export.py:1-146]()

## Test Helpers and Utilities

Common test utilities live primarily in `test/helpers.py`, providing reusable functions for model evaluation, prompt generation, environment setup, and patching.

### Key Utility Functions

| Function                | Purpose                                                                                           |
|-------------------------|-------------------------------------------------------------------------------------------------|
| `evaluate_accuracy()`   | Runs a simple evaluation task (e.g., `lambada_openai`), asserting model accuracy exceeds a threshold [test/helpers.py:93-140]() |
| `eval_generated_prompt()`| Generates text from a completion-style prompt and asserts expected substrings exist in output [test/helpers.py:71-92]()          |
| `generate_prompt()`     | General text generation helper that handles device dispatch and token decoding [test/helpers.py:30-68]()                           |
| `get_model_path()`      | Resolves model names to existing local cache paths or returns original path otherwise [test/helpers.py:144-158]()                  |
| `forbid_threaded_packing()` | Monkeypatches thread pools in packing code to raise errors if threads are spawned, ensuring deterministic test runs [test/helpers.py:18-28]() |

### Threading and Resource Controls

Tests impose restrictions on multi-threading during quantization packing steps to prevent flaky and non-deterministic runs by throwing explicit errors if thread pools are spawned during packing.

Timeout support for long running tests are registered globally, and per-test timeouts are declared in test metadata and CI configs to avoid build hangs.

**Sources:** [test/helpers.py:18-158](), [test/README.md:143-161](), [test/unit/test_cuda/quantization/test_act_quantization.py:1-120]()

## Integration and End-to-End Tests

Higher tier tests consolidate quantization and inference across the codebase's supported workflows and platforms.

- Integration tests (in `test/integration/`) validate quantized models running in conjunction with vLLM, SGLang, or LLM-Compressor. They check for data format compatibility and runtime fidelity.
- e2e tests under `test/e2e/` run fully trained quantized models through real inference backends, on GPU or other accelerators, verifying generation correctness and performance.

These tests use the same fixture models, with larger sample sizes and iterations to reflect realistic scenarios. Examples include validation of advanced algorithms like SignRound, AdamRound, and AutoScheme mixed precision with actual datasets.

## Summary Diagram: Natural Language Workflows to Test Code Entities

```mermaid
graph TD
    NL["Natural Language Space"] -->|Model Loading/Quantization| AutoRound[AutoRound class]
    AutoRound -->|Uses| Dataset[Dataloader fixture]
    AutoRound -->|Loads/Quantizes| TinyModels["tiny_*_model_path fixtures"]
    TinyModels -->|Created by| SaveTinyModel[save_tiny_model() in helpers.py]
    Dataset -->|Used in| IntegrationTests["Integration/E2E test suites"]
    IntegrationTests -->|Run on| Platforms["Platforms: CPU, CUDA, HPU, XPU, ARK, MLX"]
    Platforms -->|Use| BackendKernels["Backend-specific kernels tested in unit tests"]

    %% Label grouping
    subgraph "Test Code Entities"
        AutoRound
        SaveTinyModel
        Dataset
        TinyModels
        IntegrationTests
        BackendKernels
    end

    subgraph "Natural Language Models & Workflows"
        NL
        Platforms
    end
```

**Sources:** [test/fixtures.py:1-215](), [test/helpers.py:30-158](), [test/unit/test_cuda/models/test_fp8_model.py:1-139]()

## Summary Diagram: Pytest Infrastructure and Test Flow

```mermaid
graph TD
    Entry["pytest invocation"]
    Conftest["conftest.py (global fixtures, hooks, CLI options)"]
    Fixtures["fixtures.py (model and dataset fixtures)"]
    Helpers["helpers.py (utility functions)"]
    UnitTests["unit/ (fast unit tests)"]
    IntegrationTests["integration/ (3rd-party integrations)"]
    E2ETests["e2e/ (full pipeline e2e tests)"]

    Entry --> Conftest
    Entry --> Fixtures
    Entry --> Helpers
    Entry --> UnitTests
    Entry --> IntegrationTests
    Entry --> E2ETests

    UnitTests -->|Depends| Fixtures
    UnitTests -->|Depends| Helpers
    IntegrationTests -->|Depends| Fixtures
    IntegrationTests -->|Depends| Helpers
    E2ETests -->|Depends| Fixtures
    E2ETests -->|Depends| Helpers

    Conftest -->|Modifies| pytest_runtime["pytest runtime environment"]
```

This diagram illustrates how pytest hooks and fixtures structure the test environment and coordinate test execution across tiers and platforms.

**Sources:** [test/conftest.py:1-126](), [test/fixtures.py:1-215](), [test/helpers.py:1-158]()

---

This detailed test infrastructure ensures AutoRound testing is comprehensive, efficient, and robust across the multiple quantization schemes, hardware backends, and integration targets supported by the framework. Test helpers and fixtures abstract complexity and enable code reuse, while tiered test execution strategies optimize CI/CD pipelines and developer productivity.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.azure-pipelines/ark-unit-test.yml](.azure-pipelines/ark-unit-test.yml)
- [.azure-pipelines/compatibility-test.yml](.azure-pipelines/compatibility-test.yml)
- [.azure-pipelines/performance-test.yaml](.azure-pipelines/performance-test.yaml)
- [.azure-pipelines/scripts/ai_analysis/ai_analyze.py](.azure-pipelines/scripts/ai_analysis/ai_analyze.py)
- [.azure-pipelines/scripts/ai_analysis/analyze_failures.py](.azure-pipelines/scripts/ai_analysis/analyze_failures.py)
- [.azure-pipelines/scripts/ai_analysis/match_known_issues.py](.azure-pipelines/scripts/ai_analysis/match_known_issues.py)
- [.azure-pipelines/scripts/ai_analysis/merge_reports.py](.azure-pipelines/scripts/ai_analysis/merge_reports.py)
- [.azure-pipelines/scripts/ai_analysis/post_pr_comment.py](.azure-pipelines/scripts/ai_analysis/post_pr_comment.py)
- [.azure-pipelines/scripts/compat_smoke_test.py](.azure-pipelines/scripts/compat_smoke_test.py)
- [.azure-pipelines/scripts/cuda_unit_test/run_cuda_ut.sh](.azure-pipelines/scripts/cuda_unit_test/run_cuda_ut.sh)
- [.azure-pipelines/scripts/performance/check_performance.py](.azure-pipelines/scripts/performance/check_performance.py)
- [.azure-pipelines/scripts/performance/perf_test.sh](.azure-pipelines/scripts/performance/perf_test.sh)
- [.azure-pipelines/scripts/ut/collect_log.sh](.azure-pipelines/scripts/ut/collect_log.sh)
- [.azure-pipelines/scripts/ut/collect_result.py](.azure-pipelines/scripts/ut/collect_result.py)
- [.azure-pipelines/scripts/ut/run_ark_ut.sh](.azure-pipelines/scripts/ut/run_ark_ut.sh)
- [.azure-pipelines/scripts/ut/run_ut.sh](.azure-pipelines/scripts/ut/run_ut.sh)
- [.azure-pipelines/scripts/ut/run_ut_cuda.sh](.azure-pipelines/scripts/ut/run_ut_cuda.sh)
- [.azure-pipelines/scripts/ut/run_ut_hpu.sh](.azure-pipelines/scripts/ut/run_ut_hpu.sh)
- [.azure-pipelines/scripts/ut/run_ut_xpu.sh](.azure-pipelines/scripts/ut/run_ut_xpu.sh)
- [.azure-pipelines/template/ai-stage-template.yml](.azure-pipelines/template/ai-stage-template.yml)
- [.azure-pipelines/template/docker-template.yml](.azure-pipelines/template/docker-template.yml)
- [.azure-pipelines/template/lib-build-template.yml](.azure-pipelines/template/lib-build-template.yml)
- [.azure-pipelines/template/ut-template.yml](.azure-pipelines/template/ut-template.yml)
- [.azure-pipelines/unit-test-cuda.yml](.azure-pipelines/unit-test-cuda.yml)
- [.azure-pipelines/unit-test-hpu.yml](.azure-pipelines/unit-test-hpu.yml)
- [.azure-pipelines/unit-test-xpu.yml](.azure-pipelines/unit-test-xpu.yml)
- [.azure-pipelines/unit-test.yml](.azure-pipelines/unit-test.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/workflows/compatibility-test.yml](.github/workflows/compatibility-test.yml)
- [.github/workflows/manual-binary-build-publish.yml](.github/workflows/manual-binary-build-publish.yml)
- [.github/workflows/nightly-binary-release.yml](.github/workflows/nightly-binary-release.yml)
- [auto_round_extension/ark/MANIFEST.in](auto_round_extension/ark/MANIFEST.in)
- [auto_round_extension/ark/requirements.txt](auto_round_extension/ark/requirements.txt)
- [auto_round_extension/ark/test/test_moe_prefill_accuracy.py](auto_round_extension/ark/test/test_moe_prefill_accuracy.py)
- [pyproject.toml](pyproject.toml)
- [test/README.md](test/README.md)

</details>





## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure for AutoRound. It covers the automated testing, coverage reporting, and release process across multiple hardware platforms including CPU, CUDA, HPU, XPU, and ARK. The pipeline is designed to ensure that quantization logic remains robust across diverse backends and model architectures (LLM, VLM, Diffusion).

---

## CI/CD Architecture Overview

AutoRound utilizes **Azure Pipelines** as the primary CI/CD engine, orchestrating builds, tests, and reporting on multi-hardware configurations. The system is modular, employing reusable templates to standardize pipeline steps like Docker image management and unit test execution.

Key external interactions include:
- **RunPod API** for provisioning ephemeral GPU environments dynamically.
- **GitHub API** comments for CUDA pipeline triggering.
- **HuggingFace Hub** for model dependencies.
- **GitHub Actions** for ARM64 compatibility checks.

### Overall CI/CD System

```mermaid
graph TB
    subgraph "Triggers"
        PR["Pull Request to main"]
        Manual["Manual Trigger"]
    end
    
    subgraph "Azure Pipelines CI"
        direction TB
        DetectArk["DetectArkChanges<br/>lib-build-template.yml"]
        BuildArk["BuildArkWheel<br/>lib-build-template.yml"]
        
        subgraph "Unit Test Stage"
            UT_CPU["CPU Unit Test<br/>run_ut.sh"]
            UT_CUDA["CUDA Unit Test<br/>run_ut_cuda.sh"]
            UT_HPU["HPU Unit Test<br/>run_ut_hpu.sh"]
            UT_XPU["XPU Unit Test<br/>run_ut_xpu.sh"]
            UT_ARK["ARK Unit Test<br/>run_ark_ut.sh"]
        end
        
        Coverage["Coverage Stage<br/>collect_log.sh"]
    end
    
    subgraph "External Resources"
        RunPod["RunPod API<br/>runpod_manager.py"]
        HuggingFace["HF Hub"]
        GitHubActions["GitHub Actions<br/>ARM64 Compatibility"]
    end

    PR --> DetectArk
    DetectArk --> BuildArk
    BuildArk --> UT_CPU
    BuildArk --> UT_CUDA
    BuildArk --> UT_HPU
    BuildArk --> UT_XPU
    BuildArk --> UT_ARK
    
    UT_CUDA -.-> RunPod
    UT_CPU --> Coverage
    UT_CUDA --> Coverage
    UT_HPU --> Coverage
    UT_XPU --> Coverage
    UT_ARK --> Coverage
    PR --> GitHubActions
```

**Sources:**  
[.azure-pipelines/unit-test.yml:1-55](), [.azure-pipelines/unit-test-cuda.yml:1-35](), [.azure-pipelines/unit-test-hpu.yml:1-38](), [.azure-pipelines/unit-test-xpu.yml:1-40](), [.azure-pipelines/ark-unit-test.yml:1-110](), [.github/workflows/compatibility-test.yml:1-22]()

---

## Azure Pipelines Configuration

### Pipeline Orchestration

The core Azure pipeline is defined in `.azure-pipelines/unit-test.yml`. This pipeline performs the following high-level steps:

- **Change Detection and Library Build**: Detects changes that affect the ARK Python extension and builds wheel packages for multiple Python versions [[.azure-pipelines/unit-test.yml:57-60]]().
- **Unit Test Stage**: Runs unit testing across supported platforms (CPU, CUDA, HPU, XPU, and ARK) in parallel, conditionally based on build results and change detection [[.azure-pipelines/unit-test.yml:61-84]]().
- **AI Failure Analysis**: After unit testing, triggers an AI-based failure analysis stage to parse and classify test failures for better diagnostics [[.azure-pipelines/unit-test.yml:86-91]]().
- **Coverage Collection**: Aggregates coverage results from all parallel jobs, generating an overall report [[.azure-pipelines/unit-test.yml:92-131]]().
- **CUDA Trigger Stage**: For pull requests, the pipeline can post a GitHub comment `/azp run Unit-Test-CUDA-AutoRound` to trigger CUDA-specific GPU tests on RunPod instances [[.azure-pipelines/unit-test.yml:136-186]]().

The architecture restricts pipeline runs based on specific path filters to optimize resource usage, excluding platform-specific tests not relevant to a given pipeline [[.azure-pipelines/unit-test.yml:9-32]]().

### Docker Image Management via Template

Docker images for testing environments are managed using `.azure-pipelines/template/docker-template.yml`. This template performs:

- **Dockerfile Change Detection**: Prevents needless rebuilds by hashing the Dockerfile and comparing with existing image labels [[.azure-pipelines/template/docker-template.yml:29-43]]().
- **Image Build and Run**: Builds a Docker image if changes detected or missing image, then runs a container named according to the test job [[.azure-pipelines/template/docker-template.yml:44-68]]().

This templated approach ensures consistency in environment setup across hardware types.

### Unified Unit Test Template

The `.azure-pipelines/template/ut-template.yml` builds on the Docker template to:

- Instantiate the Docker container.
- Download the ARK wheel package artifact if applicable.
- Install dependencies inside the container suited to the hardware platform (CPU, CUDA, XPU, HPU).
- Run the platform-specific unit test shell script (e.g., `run_ut.sh`, `run_ut_cuda.sh`) inside the container.
- Publish the coverage artifact or failed logs.
- Cleanup Docker container [[.azure-pipelines/template/ut-template.yml:18-160]]().

The build and dependency install use the `uv pip` tool for faster installs and proper package isolation.

---

## Test Execution Scripts and Pipelines

### CPU Unit Tests — `run_ut.sh`

- **Environment**: Installs dependencies including `llama.cpp/gguf-py` and `pytest-cov` inside the container [[.azure-pipelines/scripts/ut/run_ut.sh:14-42]]().
- **Test Partitioning**: Supports splitting CPU tests into parts to parallelize test execution, binding via `numactl` for NUMA support [[.azure-pipelines/scripts/ut/run_ut.sh:108-138]]().
- **Integration Tests**: Specialized subroutines exist for INC (Intel Neural Compressor) and LLMC tests executed conditionally [[.azure-pipelines/scripts/ut/run_ut.sh:140-186]]().
- **Result Aggregation**: Captures logs and summarises test outcomes for publication [[.azure-pipelines/scripts/ut/run_ut.sh:188-223]]().

### CUDA Unit Tests — `run_ut_cuda.sh`

- **Conda management**: Creates Python 3.12 conda environments for test isolation [[.azure-pipelines/scripts/ut/run_ut_cuda.sh:18-40]]().
- **Dependency Installation**: Installs specific CUDA 13.0 compatible PyTorch, `llama-cpp-python` with GPU support, and related ML dependencies [[.azure-pipelines/scripts/ut/run_ut_cuda.sh:92-120]]().
- **Test Execution**: Tests are partitioned and executed with explicit logs. Includes subtests for VLM and other CUDA-specific models [[.azure-pipelines/scripts/ut/run_ut_cuda.sh:121-156]]().
- **Reporting**: Summarizes and prints test results with indication of failures [[.azure-pipelines/scripts/ut/run_ut_cuda.sh:42-90]]().

### HPU Unit Tests — `run_ut_hpu.sh`

- **Setup**: Installs HPU-specific test requirements and sets flags like `FORCE_BF16` for precision modes [[.azure-pipelines/scripts/ut/run_ut_hpu.sh:6-26]]().
- **Dual Mode Testing**: Runs each test file twice — once in lazy mode (`PT_HPU_LAZY_MODE=1`) and once in compile mode (`PT_HPU_LAZY_MODE=0`) to validate both execution paths [[.azure-pipelines/scripts/ut/run_ut_hpu.sh:28-53]]().
- **Coverage and Summaries**: Collects coverage data and prints test summaries [[.azure-pipelines/scripts/ut/run_ut_hpu.sh:54-98]]().

### XPU Unit Tests — `run_ut_xpu.sh`

- **Environment Checks**: Verifies XPU availability and configures affinity masks [[.azure-pipelines/scripts/ut/run_ut_xpu.sh:22-37]]().
- **Test Discovery & Selection**: Detects changed test files for efficient execution; supports retesting failed tests [[.azure-pipelines/scripts/ut/run_ut_xpu.sh:97-129]]().
- **ARK & LLMC Testing**: Runs ARK extension tests and LLMC integration tests within XPU pipelines [[.azure-pipelines/scripts/ut/run_ut_xpu.sh:130-154]]().
- **Logging and Reports**: Aggregates results and coverage similar to other test runners [[.azure-pipelines/scripts/ut/run_ut_xpu.sh:170-187]]().

### ARK Extension Testing

ARK-specific unit tests are run separately in the pipeline (`ark-unit-test.yml`). The ARK build is multi-version Python and PyTorch-aware, with testing performed against multiple Python/Torch combinations [[.azure-pipelines/ark-unit-test.yml:51-100]]().

The pipeline optionally publishes wheel files to PyPI or TestPyPI during release flows [[.azure-pipelines/ark-unit-test.yml:103-161]]().

---

## AI Failure Analysis

The pipeline includes an AI-analysis stage template (`ai-stage-template.yml`) that, after unit testing:

- Collects failed test logs.
- Runs heuristics and AI models (scripts like `analyze_failures.py`, `post_pr_comment.py`) to classify and summarize failure types.
- Posts structured comments or alerts on GitHub PRs for faster developer feedback [[.azure-pipelines/unit-test.yml:86-91]]().

This integration helps streamline troubleshooting and minimizes manual log inspection.

---

## Performance Tests

Performance test configuration exists (`performance-test.yaml`) leveraging baseline timing checks and GPU/CPU profiling scripts, though less central to everyday CI runs. Custom scripts monitor performance regression on key kernels and quantization routines [[.azure-pipelines/performance-test.yaml]]().

---

## Coverage Reporting

The coverage stage downloads `.coverage` files from all unit test partitions and merges them to generate combined HTML/XML reports [[.azure-pipelines/unit-test.yml:92-131]]().

Inside container test scripts use coverage configuration files `.coveragerc` tailored per hardware backend to include/exclude relevant files [[.azure-pipelines/scripts/ut/run_ut.sh:38]]().

Coverage reports feed into Azure DevOps via the `PublishCodeCoverageResults` task for visualization.

---

## Release Process

Release of packages and artifacts follows stages defined in `ark-unit-test.yml` and supporting templates:

- Wheels for various Python and Torch versions are built and tested.
- Publishing to TestPyPI or PyPI is conditional on the build mode (Dev or Release) and secrets availability [[.azure-pipelines/ark-unit-test.yml:103-161]]().
- Releases integrate with Git tags and semantic versioning (tracked externally).

---

## CI/CD Data Flow Summary

```mermaid
flowchart LR
    PR["GitHub Pull Request"] -->|Trigger| DetectArkChanges[DetectArkChanges Stage]
    DetectArkChanges --> BuildARK[BuildArkWheel Stage]
    BuildARK -->|Artifact: ARK wheel| UnitTestCPU[CPU Unit Tests (run_ut.sh)]
    BuildARK -->|Artifact: ARK wheel| UnitTestCUDA[CUDA Unit Tests (run_ut_cuda.sh)]
    BuildARK -->|Artifact: ARK wheel| UnitTestHPU[HPU Unit Tests (run_ut_hpu.sh)]
    BuildARK -->|Artifact: ARK wheel| UnitTestXPU[XPU Unit Tests (run_ut_xpu.sh)]
    BuildARK -->|Artifact: ARK wheel| UnitTestARK[ARK Unit Tests]

    UnitTestCPU --> CoverageStage[Coverage Aggregation]
    UnitTestCUDA --> CoverageStage
    UnitTestHPU --> CoverageStage
    UnitTestXPU --> CoverageStage
    UnitTestARK --> CoverageStage

    UnitTestCUDA -.-> RunPodAPI["RunPod instance management<br/>runpod_manager.py"]
    PR --> GitHubActions["GitHub Actions<br/>ARM64 compatibility check"]

    CoverageStage --> PublishCoverage["PublishCoverageResults to Azure DevOps"]

    UnitTestCPU --> AIAnalysis["AI Failure Analysis<br/>analyze_failures.py"]
    UnitTestCUDA --> AIAnalysis
    UnitTestHPU --> AIAnalysis
    UnitTestXPU --> AIAnalysis
    UnitTestARK --> AIAnalysis

    AIAnalysis --> GitHubPRComment["GitHub PR Feedback<br/>post_pr_comment.py"]

```

---

## Natural Language to Code Entity Mapping: Pipeline and Scripts

```mermaid
graph TB
    classDef nl fill:#f9f,stroke:#333,stroke-width:2px;
    classDef code fill:#ccf,stroke:#333,stroke-width:2px;

    PR["GitHub PR\nTrigger"]:::nl
    AzurePipelines["Azure Pipelines Config\nunit-test.yml\nark-unit-test.yml"]:::code
    DockerTemplate["Docker Template\ndocker-template.yml"]:::code
    UTTemplate["Unit Test Template\nut-template.yml"]:::code

    RunUTCPU["CPU Tests\nrun_ut.sh"]:::code
    RunUTCUDA["CUDA Tests\nrun_ut_cuda.sh"]:::code
    RunUTHPU["HPU Tests\nrun_ut_hpu.sh"]:::code
    RunUTXPU["XPU Tests\nrun_ut_xpu.sh"]:::code

    AIAnalysis["AI Failure Analysis Scripts\nanalyze_failures.py, post_pr_comment.py"]:::code
    RunPodMgr["RunPod API Manager\nrunpod_manager.py"]:::code

    PR --> AzurePipelines
    AzurePipelines --> DockerTemplate
    DockerTemplate --> UTTemplate
    UTTemplate --> RunUTCPU
    UTTemplate --> RunUTCUDA
    UTTemplate --> RunUTHPU
    UTTemplate --> RunUTXPU
    RunUTCUDA -.-> RunPodMgr
    AzurePipelines --> AIAnalysis
    AIAnalysis --> PR
```

---

## Natural Language to Code Entity Mapping: Hardware-specific Unit Test Execution

```mermaid
flowchart TB
    subgraph "Unit Test Execution Scripts"
        CPU["CPU Tests\n/.azure-pipelines/scripts/ut/run_ut.sh"]
        CUDA["CUDA Tests\n/.azure-pipelines/scripts/cuda_unit_test/run_cuda_ut.sh"]
        HPU["HPU Tests\n/.azure-pipelines/scripts/ut/run_ut_hpu.sh"]
        XPU["XPU Tests\n/.azure-pipelines/scripts/ut/run_ut_xpu.sh"]
        ARK["ARK Tests\n/.azure-pipelines/scripts/ut/run_ark_ut.sh"]
    end

    subgraph "Dependency Installation"
        CPUDeps["CPU Requirements\nrequirements.txt, requirements-cpu.txt"]
        CUDADeps["CUDA Requirements\nrequirements.txt, test_cuda.txt"]
        HPUDeps["HPU Requirements\nrequirements-hpu.txt"]
        XPUDeps["XPU Requirements\nark/requirements.txt, test_xpu.txt"]
        ARKDeps["ARK-specific\nark/requirements.txt"]
    end

    CPU --> CPUDeps
    CUDA --> CUDADeps
    HPU --> HPUDeps
    XPU --> XPUDeps
    ARK --> ARKDeps
```

---

# Summary

The AutoRound CI/CD pipeline ensures quality and compatibility across multiple platforms by integrating hardware-specific Docker build environments, isolated unit test runners, distributed coverage collection, and AI-assisted failure analysis. It is anchored in Azure Pipelines with complementary GitHub workflows and external service integration to maintain robustness and developer feedback velocity.

**Sources:**  
[.azure-pipelines/unit-test.yml](), [.azure-pipelines/template/ut-template.yml](), [.azure-pipelines/template/docker-template.yml](), [.azure-pipelines/scripts/ut/run_ut.sh](), [.azure-pipelines/scripts/cuda_unit_test/run_cuda_ut.sh](), [.azure-pipelines/scripts/ut/run_ut_hpu.sh](), [.azure-pipelines/scripts/ut/run_ut_xpu.sh](), [.azure-pipelines/ark-unit-test.yml](), [.azure-pipelines/unit-test-cuda.yml](), [.azure-pipelines/unit-test-xpu.yml](), [.azure-pipelines/unit-test-hpu.yml](), [.azure-pipelines/scripts/ut/collect_log.sh](), [.azure-pipelines/scripts/ai_analysis/analyze_failures.py](), [.azure-pipelines/scripts/ai_analysis/post_pr_comment.py](), [.azure-pipelines/scripts/cuda_unit_test/runpod_manager.py]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [auto_round/auto_scheme/delta_loss.py](auto_round/auto_scheme/delta_loss.py)
- [auto_round/auto_scheme/gen_auto_scheme.py](auto_round/auto_scheme/gen_auto_scheme.py)
- [auto_round/auto_scheme/utils.py](auto_round/auto_scheme/utils.py)
- [auto_round/autoround.py](auto_round/autoround.py)
- [auto_round/compressors/utils.py](auto_round/compressors/utils.py)
- [auto_round/envs.py](auto_round/envs.py)
- [auto_round/experimental/qmodules/__init__.py](auto_round/experimental/qmodules/__init__.py)
- [auto_round/experimental/qmodules/mx.py](auto_round/experimental/qmodules/mx.py)
- [auto_round/formats.py](auto_round/formats.py)
- [auto_round/schemes.py](auto_round/schemes.py)
- [auto_round/utils/offload.py](auto_round/utils/offload.py)
- [auto_round/version.py](auto_round/version.py)
- [auto_round_extension/ark/auto_round_kernel/version.py](auto_round_extension/ark/auto_round_kernel/version.py)
- [docs/environments.md](docs/environments.md)
- [docs/environments_CN.md](docs/environments_CN.md)
- [requirements-cpu.txt](requirements-cpu.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/unit/common/core/test_init.py](test/unit/common/core/test_init.py)
- [test/unit/common/utils/test_offload_helpers.py](test/unit/common/utils/test_offload_helpers.py)

</details>



This page provides definitions and technical details for the key terms, jargon, algorithms, hardware backends, quantization formats, internal systems, and important code entities within the AutoRound codebase. It is intended to help onboarding engineers navigate the system's architecture and concepts efficiently.

---

## 1. Core Quantization Concepts

### 1.1. Sign-Gradient Descent (SignRound)

**Definition:** SignRound is the core algorithm in AutoRound that optimizes the rounding of neural network weights by using the sign of the gradient to decide whether to round each weight up or down. This improves quantization accuracy compared to naive Round-To-Nearest (RTN).

- **Fundamental difference:** Unlike RTN, which rounds solely based on proximity to quantization levels, SignRound uses gradient information to minimize output reconstruction loss during tuning.
- **Implementation:** Managed through the `WrapperLinear` class which wraps a layer to add learnable rounding offsets and apply quantization-aware rounding [auto_round/wrapper.py:62-88]().
- **Optimization:** Tuning is performed using sign-based gradient descent or variants like `AdamRound`, configurable by tuning iterations (`iters`) [auto_round/wrapper.py:99-99]().
- **SignRoundV2:** An improved SignRound variant available when `enable_alg_ext` is enabled, providing higher accuracy especially for 2-bit mixed precision and GGUF formats [README.md:55-67]().

---

### 1.2. Quantization Schemes

A **Quantization Scheme** defines bit widths, grouping, symmetries, and data types for weight and activation quantization.

| Name       | Weight Bits | Group Size | Symmetry | Activation Bits | Data Type  | Notes                                  |
|------------|-------------|------------|----------|-----------------|------------|----------------------------------------|
| **W4A16**  | 4-bit       | 128        | Sym     | 16-bit          | Integer    | Standard 4-bit weight quantization     |
| **W2A16**  | 2-bit       | 128        | Sym     | 16-bit          | Integer    | Very low-bit scheme for weight         |
| **MXFP4**  | 4-bit       | 32         | Sym     | 4-bit           | MX Floating-Point | Microscaling floating format (OCP std)|
| **NVFP4**  | 4-bit       | 16         | Sym     | 4-bit           | NV Floating-Point | NVIDIA FP4 custom floating format     |
| **FP8_BLOCK** | 8-bit    | Block-wise | Sym     | 8-bit           | Floating-Point Static | Block-wise FP8 quantization          |

Key properties:

- `bits`: Quantization bit width for weights.
- `group_size`: Number of weights sharing one scale factor.
- `sym`: Symmetric (zero-centered) or asymmetric quantization.
- `act_bits`: Bit width for activations.
- `data_type`: Specifies integer, floating-point variants such as MXFP or NVFP.

Schemes can be dynamically composed and resolved for layers by referencing `QuantizationScheme` objects [auto_round/schemes.py:198-234](), and used extensively throughout tuning and export.

---

### 1.3. AutoScheme: Automatic Mixed Precision Quantization

**AutoScheme** automatically generates an optimized mixed-precision bit allocation for layers.

- **Purpose:** Maximize accuracy under bit-width and resource constraints by assigning different bits and data types per layer.
- **How:** Uses sensitivity analysis based on a *delta-loss* scoring mechanism, which quantifies the impact of quantization on outputs by combining weight and activation errors.
- **Implementation:** Core class `AutoScheme` in `auto_round.auto_scheme.gen_auto_scheme` performs evaluation and generates layer configs [auto_round/auto_scheme/delta_loss.py:1-122]() [auto_round/autoround.py:28-30]().
- **Workflow:** Integrates into the tuning pipeline, updating layer-wise quantization parameters and supported by the compressor/ orchestrator classes.

---

## 2. Hardware Backends

AutoRound supports execution on multiple hardware backends:

| Backend | Description                                              | Detection & Support                          | Code Reference                           |
|---------|----------------------------------------------------------|----------------------------------------------|------------------------------------------|
| **CPU** | Intel architectures, optimized for Xeon processors. Uses CPU kernels and checks via `cpuinfo`. | CPU detection uses `cpuinfo` to confirm Intel CPU | [auto_round/inference/backend.py:38-43]() |
| **CUDA**| NVIDIA GPUs with standard CUDA kernels.                   | Detected by PyTorch CUDA availability and device maps | [auto_round/inference/convert_model.py:172-174]() |
| **HPU** | Intel Habana Gaudi AI accelerators.                      | Uses Habana frameworks and related PyTorch extensions | [auto_round/inference/convert_model.py:175-177]() |
| **XPU** | Intel XPU devices, including Intel Gaudi, Arc GPUs.      | Managed via SYCL/XPU runtime; detected by device manager | [auto_round/inference/convert_model.py:178-180]() |

### Backend Selection System

The backend management system maintains a registry of supported backends (`BackendInfos`) prioritized by hardware affinity and kernel support for different quant formats.

- **Entry Point:** Function `get_highest_priority_backend()` selects the ideal `BackendInfo` for given quantization.
- **BackendInfo:** Class encapsulating backend capabilities, device types, and supported schemes.
- **Dynamic:** New backends can be registered and prioritized dynamically.

#### Backend Selection Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Target Hardware (e.g. CUDA)"]
        B["Quantization Format (e.g. GPTQ)"]
    end

    subgraph "Code Entity Space"
        C["BackendInfo Class [auto_round/inference/backend.py:47]"]
        D["get_highest_priority_backend() [auto_round/inference/backend.py:29]"]
        E["BackendInfos Registry [auto_round/inference/backend.py:30]"]
    end

    A --> D
    B --> D
    D --> E
    E --> C
```

**Sources:** [auto_round/inference/backend.py:20-110](), [auto_round/inference/convert_model.py:170-190]()

---

## 3. Quantization Formats and Data Types

AutoRound supports multiple quantization data formats, each with different numeric representations and hardware compatibilities:

### 3.1. Standard Integer and Floating Formats

- **INT**: Symmetric integer quantization (e.g., W4A16 uses 4-bit integer weights).
- **FP16/BF16**: Standard half-precision floating point (used in activations or some weights).
  
### 3.2. Specialized Formats

| Format   | Description                          | Code/Config Entry                          |
|----------|------------------------------------|-------------------------------------------|
| **MXFP4** | Microscaling floating point 4-bit (OCP standard) | `is_mx_fp()` checks [auto_round/schemes.py:180-192]() |
| **NVFP4** | NVIDIA FP4 floating point format   | `is_nv_fp()` checks [auto_round/schemes.py:184-187]() |
| **FP8_STATIC** | Static FP8 format                | Used in FP8 block quantization mode   |
| **MXINT4** | Microscaling integer 4-bit format | Detected by `is_mx_int()` [auto_round/schemes.py:188-191]() |

### 3.3. GGUF Quantization Presets

GGUF is a low-bit quantized model format popular for llama.cpp and derivatives, supporting various block-wise quant types:

- `gguf:q4_0`, `gguf:q4_1` — 4-bit symmetric/asymmetric integer quant.
- `gguf:q2_k`, `gguf:q3_k`, … — 2-6 bit integer quantized kernels with double quantization.
- `gguf:bf16` — BF16 data.

Each GGUF preset defines `bits`, `group_size`, `sym`, and `data_type` (e.g. `int`, `int_asym_float_zp`) [auto_round/schemes.py:22-123]().

---

## 4. System Components and Implementation Details

### 4.1. Wrapper System

- **WrapperLinear**: Key class that replaces normal linear (or Conv1D) modules to intercept forward passes during tuning. It introduces quantization noise, holds learnable quantization parameters (such as scale, zero point, rounding offsets).
- **Functions:** 
  - Forward implementations: dispatch to `linear_forward` or `conv1d_forward`.
  - Supports enabling Torch Compile for JIT speedups.
- **Tuning params:** weight min/max, group size, bits, scale dtype, etc., are accessed as layer attributes [auto_round/wrapper.py:62-100](), [auto_round/wrapper.py:154-167]().

### 4.2. Compressor Architecture

AutoRound uses a compressor abstraction:

- **AutoRound.main** returns an orchestrator compressor class specialized per model type: `"llm"`, `"mllm"`, or `"diffusion"`.
- **Compressor registry:** Plugins to mix in model-type specific behavior (`MLLMMixin`, `DiffusionMixin`) via multiple inheritance [auto_round/autoround.py:47-75]().
- **Compressor orchestration:** Base orchestrator class manages tuning lifecycle and dispatches to quantization pipeline and algorithm implementations [auto_round/compressors/base.py:157-185]().

#### Compressor Lifecycle Diagram

```mermaid
graph TD
    subgraph "Entry Point"
        AR["AutoRound Class [auto_round/autoround.py:100]"]
    end

    subgraph "Compressor Logic"
        BC["BaseOrchestrator [auto_round/compressors/base.py:157]"]
        DDC["DataDrivenCompressor"]
        MC["MLLMCompressor"]
        DC["DiffusionCompressor"]
    end

    subgraph "Execution"
        QP["QuantizationPipeline [auto_round/algorithms/quantization/pipeline.py]"]
    end

    AR -- "__new__ factory returns" --> BC
    BC <|-- DDC
    BC <|-- MC
    BC <|-- DC
    BC -- "executes" --> QP
```

### 4.3. Export Formats

- **AutoRound Format:** The native export format, supports mixed bit depths and running on Intel CPUs/XPUs with custom kernels. Supports qlinear variants with quantized weights and scale parameters [auto_round/export/formats/backends/auto_round_qlinear.py:10-40]().

- **GGUF:** Block-wise int and float quantization presets compatible with `llama.cpp`. It uses double quantization and different block types like `Q4_K_M`, `Q2_K`. Conversion handled in export scripts [auto_round/export/export_to_gguf/convert.py:40-70]().

- **GPTQ / AWQ:** NVIDIA GPU focused formats with dynamic calibration and CUDA kernel support. Export handled by adapters in `auto_round.export.formats` [auto_round/inference/convert_model.py:20-40]().

---

## 5. Technical Terms & Abbreviations

| Term              | Definition                                                                                                                  | Code Location / Reference                    |
|-------------------|-----------------------------------------------------------------------------------------------------------------------------|----------------------------------------------|
| **RTN**           | Round-To-Nearest quantization — simplest scheme rounding based on quantized value proximity.                               | `RTNConfig` usage [auto_round/autoround.py:27-27]() |
| **Group Size**    | Number of contiguous weights sharing the same scaling factor.                                                               | `group_size` usage [auto_round/wrapper.py:39-59]()  |
| **Sym (Symmetry)**| Symmetric quantization uses zero-centered scales vs. asymmetric which includes zero-point offsets.                         | `sym` attribute [auto_round/compressors/base.py:90-95]() |
| **AMP**           | Automatic Mixed Precision, typically FP16/BF16 used during tuning/calibration to speed up computation.                      | `amp` flag [auto_round/compressors/base.py:95-95]() |
| **NSamples**      | Number of calibration samples to estimate quantization scales during AutoScheme and tuning.                                 | `nsamples` attribute [auto_round/compressors/base.py:105-105]() |
| **SeqLen**        | The length of the token sequences used during calibration or tuning.                                                        | `seqlen` attribute [auto_round/compressors/base.py:109-109]() |
| **MXFP**          | Microscaling floating-point type formats, notably 4-bit and 8-bit variants used in AutoRound.                               | `is_mx_fp()` [auto_round/compressors/utils.py:36-39]() |
| **NVFP**          | NVIDIA 4-bit floating-point format (NVFP4), a special floating-point quantization scheme.                                    | `is_nv_fp()` [auto_round/compressors/utils.py:38-41]() |
| **Hpex**          | Habana PyTorch Extensions (for Gaudi AI hardware acceleration).                                                             | `is_hpex_available` [auto_round/utils/model.py:170-180]() |
| **Model-Free Quantization** | Quantization method that does not require the model architecture code, using fast round-to-nearest via `auto-round-rtn` CLI. | [README.md:111-111](), constructor in `ModelFreeCompressor` [auto_round/autoround.py:102-137]() |

---

## 6. Internal System Names and Important Code Entities

| System Name         | Description                                               | Code Reference                           |
|---------------------|-----------------------------------------------------------|----------------------------------------|
| **AutoRound**       | Main interface class creating compressors per model. It acts as a factory returning the appropriate orchestrator | `auto_round/autoround.py` [100-153]() |
| **WrapperLinear**    | Wraps nn.Linear (or Conv1D) layers to intercept forward, apply quantization noise, and expose parameters for tuning | `auto_round/wrapper.py`                 |
| **CompressionOrchestrator** | Core orchestrator managing compressor lifecycle, tuning, and export functions | `auto_round/compressors/base.py:157-185`() |
| **QuantizationPipeline** | Pipeline managing calibration data collection, layer-wise quantization, and tuning algorithm execution | `auto_round/algorithms/quantization/pipeline.py` |
| **BackendInfo**      | Class describing backend (CPU, CUDA, HPU, XPU) capabilities, priority, and supported formats | `auto_round/inference/backend.py:47-105`() |
| **AutoScheme**       | Automatic mixed precision quantization system generating per-layer bit and dtype configs | `auto_round/auto_scheme/gen_auto_scheme.py` |
| **ModelFreeCompressor** | Compressor variant enabling model-free quantization with only model path (no source code) | `auto_round/autoround.py:102-137`() |
| **GGUF_PRESET_ALIASES** | Dictionary mapping GGUF format preset aliases to standard names | `auto_round/schemes.py:125-141`() |

---

## 7. Diagrams Bridging Natural Language Terms to Code Entities

### 7.1. Quantization Algorithm to Code Classes

```mermaid
graph TD
    subgraph "Algorithm Terms"
        A["SignRound"]
        B["AdamRound"]
        C["RTN (Round To Nearest)"]
        D["AutoScheme"]
    end

    subgraph "Code Implementations"
        W[WrapperLinear [auto_round/wrapper.py]]
        AR[AdamRound Optimizer]
        QP[QuantizationPipeline [quantization/pipeline.py]]
        AS[AutoScheme Class [auto_round/auto_scheme/gen_auto_scheme.py]]
    end

    A --> W
    B --> AR
    C --> QP
    D --> AS
```

### 7.2. Compressor and Backend Selection Flow

```mermaid
graph TD
    subgraph "User Inputs"
        M["Model (str or torch.nn.Module)"]
        S["Scheme (QuantizationScheme)"]
        LC["Layer Config"]
        DM["Device Map"]
    end

    subgraph "Compressor Construction"
        AR[AutoRound Class Factory [auto_round/autoround.py]]
        GC[Get Compressor Class _get_compressor_class()]
        MC[ModelFreeCompressor (model-free quant mode)]
        BC[BaseOrchestrator or derived compressor]
    end

    subgraph "Inference Backend"
        BI[BackendInfo Class Registry]
        BSEL[get_highest_priority_backend()]
    end

    M --> AR
    S --> AR
    LC --> AR
    DM --> AR
    AR --> GC
    GC --> BC
    AR -- if model_free=True --> MC
    BSEL --> BI

    BC --> BSEL
```

---

# Summary

This glossary documents critical system terminologies, special quantization formats, supported hardware backends, key algorithms, and internal entities with relevant code references to support technical onboarding and seamless deep-dives into AutoRound's architecture.

---

**Sources:**  
- [README.md:33-101]()  
- [auto_round/autoround.py:40-160]()  
- [auto_round/schemes.py:20-234]()  
- [auto_round/auto_scheme/delta_loss.py:1-180]()  
- [auto_round/compressors/utils.py:10-180]()  
- [auto_round/inference/backend.py:10-110]()  
- [auto_round/wrapper.py:50-170]()  
- [auto_round/compressors/base.py:150-185]()  
- [auto_round/export/export_to_gguf/convert.py:40-70]()  
- [auto_round/inference/convert_model.py:170-190]()