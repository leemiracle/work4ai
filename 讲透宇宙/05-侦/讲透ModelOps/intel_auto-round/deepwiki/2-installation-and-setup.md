<!-- source: DeepWiki mcp.deepwiki.com · repo intel/auto-round · page 2 Installation and Setup · fetched 2026-11-28 -->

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

