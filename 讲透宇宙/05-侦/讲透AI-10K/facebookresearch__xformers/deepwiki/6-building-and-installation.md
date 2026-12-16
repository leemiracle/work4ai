<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · page 6 Building and Installation · fetched 2026-11-19 -->

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-build-cuda/action.yml](.github/actions/setup-build-cuda/action.yml)
- [.github/workflows/wheels.yml](.github/workflows/wheels.yml)
- [.github/workflows/win-build.yml](.github/workflows/win-build.yml)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [xformers/_cpp_lib.py](xformers/_cpp_lib.py)
- [xformers/ops/fmha/flash.py](xformers/ops/fmha/flash.py)
- [xformers/ops/fmha/flash3.py](xformers/ops/fmha/flash3.py)
- [xformers/ops/fmha/torch_attention_compat.py](xformers/ops/fmha/torch_attention_compat.py)

</details>



This page documents the methods for installing xFormers and the technical details of the build system. xFormers supports installation via pre-built binary wheels and compilation from source. The build system handles CUDA/ROCm toolkit detection, third-party dependency integration (Flash-Attention, CUTLASS), and cross-platform compilation.

Related pages:
- [Platform Support](#6.1): Detailed platform compatibility matrix including CUDA 12.6-13.0 and ROCm 7.0-7.1.
- [Build System](#6.2): Internal build system architecture, `setup.py` extension building, and `ccache` integration.
- [Package Distribution](#6.3): Distribution channels, PyTorch S3 buckets, and wheel versioning.

## Installation Methods

xFormers provides two primary installation methods: pre-built binary wheels and source compilation. Pre-built wheels are the recommended approach for most users. Source builds are required when using custom PyTorch versions or when pre-built wheels are unavailable for your platform.

### Pre-built Binary Wheels

Binary wheels are distributed through PyTorch's S3 buckets and PyPI. These wheels are built for specific CUDA/ROCm versions to ensure maximum performance.

**PyTorch S3 Distribution:**
```bash
# [linux & win] cuda 12.6 version
pip3 install -U xformers --index-url https://download.pytorch.org/whl/cu126

# [linux & win] cuda 12.8 version
pip3 install -U xformers --index-url https://download.pytorch.org/whl/cu128

# [linux & win] cuda 13.0 version
pip3 install -U xformers --index-url https://download.pytorch.org/whl/cu130

# [linux only] (EXPERIMENTAL) rocm 7.1 version
pip3 install -U xformers --index-url https://download.pytorch.org/whl/rocm7.1
```

**PyPI Distribution:**
```bash
# Latest stable release
pip install xformers

# Development builds (pre-release)
pip install --pre -U xformers
```

Sources: [README.md:28-46](), [.github/workflows/wheels.yml:36-37](), [.github/workflows/wheels.yml:101-105]()

### Building from Source

Source installation is required for custom PyTorch versions (including nightly-releases) or unsupported hardware configurations.

**Prerequisites:**
```bash
# PyTorch must be installed first (>= 2.10)
pip install torch>=2.10

# Ninja accelerates compilation (optional but recommended)
pip install ninja
```

**Installation Command:**
```bash
# Set TORCH_CUDA_ARCH_LIST if building for different GPU types
export TORCH_CUDA_ARCH_LIST="7.0;7.5;8.0;8.6;9.0"
pip install -v --no-build-isolation -U git+https://github.com/facebookresearch/xformers.git@main#egg=xformers
```

The `--no-build-isolation` flag is required to ensure the build uses the existing PyTorch installation rather than creating a new environment.

Sources: [README.md:48-57](), [requirements.txt:3-3](), [pyproject.toml:3-3]()

### Verification

After installation, verify the build and check available kernels with:
```bash
python -m xformers.info
```
This command provides information on the installation, including which kernels (Flash Attention, CUTLASS, etc.) were successfully built and are available for the current hardware.

Sources: [README.md:72-78](), [.github/workflows/win-build.yml:90-93]()

## Build System Overview

The xFormers build system is implemented in `setup.py` and orchestrates the compilation of C++/CUDA/HIP extensions. It handles platform-specific flags, detects toolkits (CUDA/ROCm), and manages third-party submodules like CUTLASS.

**Build System Architecture:**

```mermaid
graph TB
    subgraph "Entry Points"
        PIP["pip install"]
        SETUP["setup.py"]
    end

    subgraph "Detection Logic"
        CUDA_DET["get_cuda_version()<br/>[setup.py:83-94]"]
        HIP_DET["get_hip_version()<br/>[setup.py:96-111]"]
    end

    subgraph "Extension Management"
        GET_EXT["get_extensions()<br/>[setup.py:118-510]"]
        FA3_EXT["get_flash_attention3_extensions()<br/>[setup.py:168-255]"]
    end

    subgraph "Compiled Entities"
        C_EXT["xformers._C<br/>(Main C++ Extension)"]
        FA3_LIB["xformers.ops.fmha.flash3<br/>(Flash Attention 3)"]
    end

    PIP --> SETUP
    SETUP --> GET_EXT
    GET_EXT --> CUDA_DET
    GET_EXT --> HIP_DET
    GET_EXT --> FA3_EXT
    GET_EXT --> C_EXT
    FA3_EXT --> FA3_LIB
```

Sources: [setup.py:83-111](), [setup.py:118-510](), [setup.py:168-255]()

### Key Build Components

| Component | Purpose | Source |
|-----------|---------|--------|
| `get_extensions` | Main logic for collecting sources and defining `CppExtension`/`CUDAExtension` | [setup.py:118-510]() |
| `get_cuda_version` | Detects the bare metal CUDA version using `nvcc -V` | [setup.py:83-94]() |
| `get_hip_version` | Detects ROCm/HIP version using `hipcc --version` | [setup.py:96-111]() |
| `BuildExtension` | PyTorch utility used to compile the defined extensions | [setup.py:24-29]() |
| `FLASH_ATTN` | Submodule integration for Flash Attention v2/v3 | [setup.py:168-255]() |

Sources: [setup.py:83-510]()

## Compilation Process

The compilation process is highly dependent on the target platform (Linux/Windows) and the available accelerator (CUDA/ROCm).

**Compilation Flow:**

```mermaid
graph TD
    START["Start Build"] --> ENV_CHECK["Check Environment Variables<br/>(FORCE_CUDA, TORCH_CUDA_ARCH_LIST)"]
    ENV_CHECK --> TOOLKIT_DET["Detect Toolkit<br/>(CUDA_HOME or ROCM_HOME)"]
    
    TOOLKIT_DET -- "CUDA" --> NVCC_FLAGS["Set NVCC Flags<br/>(--use_fast_math, -std=c++17)"]
    TOOLKIT_DET -- "ROCm" --> HIP_FLAGS["Set HIP Flags<br/>(-DCK_TILE_FMHA_FWD_FAST_EXP2)"]
    
    NVCC_FLAGS --> SRC_COLL["Collect Sources<br/>(csrc/**/*.cpp, csrc/**/*.cu)"]
    HIP_FLAGS --> SRC_COLL
    
    SRC_COLL --> COMP_MAIN["Compile xformers._C"]
    SRC_COLL --> COMP_FA3["Compile Flash Attention 3<br/>(if Sm80+)"]
    
    COMP_MAIN --> END["Build Complete"]
    COMP_FA3 --> END
```

Sources: [setup.py:173-205](), [setup.py:459-479](), [setup.py:118-135]()

### Platform-Specific Considerations

*   **Windows**: Requires `DISTUTILS_USE_SDK=1` to prevent MSVC version conflicts. Long path support must be enabled in Git and the OS. [README.md:101-101](), [.github/workflows/win-build.yml:16-16]()
*   **Linux**: Uses `gcc-toolset-11` for older toolkits and `gcc-toolset-13` for CUDA 12.6+ to ensure compatibility. [.github/actions/setup-build-cuda/action.yml:88-102]()
*   **ROCm**: Requires `ROCM_PATH` to be set. Sources are often renamed from `.cpp` to `.cu` during the build process to satisfy HIP requirements. [setup.py:113-116](), [setup.py:441-446]()

### Build Environment Configuration

The build can be customized using several environment variables:

| Variable | Description |
|----------|-------------|
| `TORCH_CUDA_ARCH_LIST` | Specifies which GPU architectures to compile for (e.g., "8.0;9.0"). |
| `XFORMERS_BUILD_TYPE` | Controls optimization/debug level (`Release`, `RelWithDebInfo`, `Debug`). |
| `MAX_JOBS` | Limits the number of parallel compilation jobs to prevent OOM. |
| `NVCC_FLAGS` | Passes extra arguments directly to the `nvcc` compiler. |

Sources: [setup.py:40-54](), [README.md:99-100](), [.github/workflows/win-build.yml:13-17]()

For detailed technical specifications of the build process, see [Build System](#6.2).

---

