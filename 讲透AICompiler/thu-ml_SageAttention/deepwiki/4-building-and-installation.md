<!-- source: DeepWiki mcp.deepwiki.com · repo thu-ml/SageAttention · page 4 Building and Installation · fetched 2026-11-17 -->

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This document covers the build system and installation process for SageAttention, including system requirements, compilation procedures, and the architecture-specific extension system. The build process automatically detects available GPU architectures and compiles optimized CUDA kernels accordingly.

For details on hardware and software prerequisites, see [System Requirements](#4.1). For an in-depth explanation of the compilation logic, see [Compilation Process](#4.2).

## System Requirements

SageAttention requires specific hardware and software components to build and run effectively. The build system in `setup.py` performs automatic detection and validation of these requirements during installation.

### Hardware Requirements

| Component | Requirement | Supported GPUs | Detected by |
|-----------|-------------|----------------|-------------|
| GPU Architecture | SM 8.0+ (compute capability) | Ampere, Ada, Hopper, Blackwell | `torch.cuda.get_device_capability()` |
| Supported Compute Capabilities | 8.0, 8.6, 8.9, 9.0, 10.0, 12.0, 12.1 | A100, RTX 30/40/50 series, H100, B200, etc. | [setup.py:48-48]() |
| Minimum Device Count | 1 GPU | Build requires at least one supported GPU | [setup.py:113-119]() |

The build system iterates through all available GPUs and collects their compute capabilities. GPUs with compute capability below 8.0 are skipped with a warning [setup.py:116-118]().

### Software Requirements

| Component | Version Requirement | Validation Method | Purpose |
|-----------|---------------------|-------------------|---------|
| Python | `>=3.9` | Package metadata | Runtime and build environment |
| PyTorch | `>=2.3.0` (recommended) | Import torch | CUDA extension compilation framework |
| Triton | `>=3.0.0` (recommended) | Import triton | Portable kernel backend |
| CUDA Toolkit | Version-dependent (see below) | `get_nvcc_cuda_version()` | Kernel compilation |

**CUDA Version Requirements by Architecture:**

| CUDA Version | Required For | Architectures | Validation |
|--------------|--------------|---------------|------------|
| `>= 12.0` | Base requirement | SM 8.0 (Ampere) | [setup.py:130-131]() |
| `>= 12.3` | Hopper support | SM 9.0 | [setup.py:135-137]() |
| `>= 12.4` | Ada FP8 support | SM 8.9 | [setup.py:132-134]() |
| `>= 12.8` | Blackwell support | SM 12.0 | [setup.py:138-140]() |

For details, see [System Requirements](#4.1).

**GPU Architecture Detection Flow**

```mermaid
flowchart TD
    START["setup.py execution"] --> CHECK_ENV{"TORCH_CUDA_ARCH_LIST set?"}
    CHECK_ENV -->|Yes| PARSE_ENV["Parse architectures from env"]
    CHECK_ENV -->|No| DETECT_LOCAL["torch.cuda.get_device_capability()"]
    PARSE_ENV --> VALIDATE_CUDA["get_nvcc_cuda_version(CUDA_HOME)"]
    DETECT_LOCAL --> VALIDATE_CUDA
    VALIDATE_CUDA --> CHECK_COMPAT{"Check CUDA version vs Arch"}
    CHECK_COMPAT -->|Fail| ERROR["RuntimeError"]
    CHECK_COMPAT -->|Pass| SET_FLAGS["Set HAS_SM80/89/90/120 flags"]
    SET_FLAGS --> BUILD["Build ext_modules"]
```

Sources: [setup.py:79-89](), [setup.py:95-109](), [setup.py:113-121](), [setup.py:130-141]()

## Extension Architecture

The SageAttention build system creates multiple architecture-specific extensions that are conditionally compiled based on detected GPU compute capabilities. These extensions are dynamically loaded at runtime by `sageattention/core.py`.

### Extension Compilation Matrix

| GPU Architecture | Extension Module | Compiled When | Key Features |
|------------------|------------------|---------------|--------------|
| SM 8.0+ | `sageattention._qattn_sm80` | `HAS_SM80` or higher | INT8 QK, FP16 PV [setup.py:177-184]() |
| SM 8.9+ | `sageattention._qattn_sm89` | `HAS_SM89` or higher | FP8 PV, Fused V scaling [setup.py:189-204]() |
| SM 9.0 | `sageattention._qattn_sm90` | `HAS_SM90` | WGMMA, TMA access [setup.py:206-216]() |
| All | `sageattention._fused` | Always | Quantization utilities [setup.py:220-227]() |

The `_qattn_sm89` extension includes multiple kernel variants for different accumulation strategies, such as `sm89_qk_int8_sv_f8_accum_f16_attn_inst_buf.cu` for SageAttention2++ [setup.py:193-193]().

For details, see [Compilation Process](#4.2).

## Compilation Process

The build system uses PyTorch's `CUDAExtension` with architecture-specific compiler flags and source files. The process supports parallel compilation for faster builds.

### Installation Methods

**Method 1: Build from Source**

```bash
git clone https://github.com/thu-ml/SageAttention.git
cd SageAttention 
python setup.py install
```

**Method 2: Development Install**

```bash
pip install -e .
```

### Compiler Configuration

The build process configures C++ and NVCC compiler flags for optimal performance:

| Flag Category | Flags | Purpose |
|---------------|-------|---------|
| CXX Optimization | `-O3`, `-fopenmp` | Maximum optimization, OpenMP support [setup.py:51-51]() |
| NVCC Optimization | `--use_fast_math`, `--threads=8` | Fast math, parallel NVCC threads [setup.py:57-58]() |
| ABI Compatibility | `-D_GLIBCXX_USE_CXX11_ABI` | Matches PyTorch ABI [setup.py:71-73]() |

**Parallel Build Support**

The build system uses a custom `BuildExtensionSeparateDir` class to handle parallel compilation and prevent file conflicts when building multiple extensions simultaneously [setup.py:236-262]().

**Build System to Code Entity Mapping**

```mermaid
flowchart LR
    subgraph "Build System"
        SETUP["setup.py"]
        PYPROJ["pyproject.toml"]
        MANIFEST["MANIFEST.in"]
    end

    subgraph "Code Entities"
        SM80_EXT["_qattn_sm80"]
        SM89_EXT["_qattn_sm89"]
        SM90_EXT["_qattn_sm90"]
        FUSED_EXT["_fused"]
    end

    SETUP -->|compiles| SM80_EXT
    SETUP -->|compiles| SM89_EXT
    SETUP -->|compiles| SM90_EXT
    SETUP -->|compiles| FUSED_EXT
    PYPROJ -->|defines backend| SETUP
    MANIFEST -->|includes| SM80_EXT
```

Sources: [setup.py:174-233](), [pyproject.toml:1-7](), [MANIFEST.in:1-7]()

For details, see [Compilation Process](#4.2).

---

