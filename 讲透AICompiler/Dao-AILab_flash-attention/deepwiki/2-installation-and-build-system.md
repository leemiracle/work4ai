<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 2 Installation and Build System · fetched 2026-11-17 -->

# Installation and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/publish-fa4.yml](.github/workflows/publish-fa4.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [flash_attn/__init__.py](flash_attn/__init__.py)
- [flash_attn/cute/MANIFEST.in](flash_attn/cute/MANIFEST.in)
- [flash_attn/cute/README.md](flash_attn/cute/README.md)
- [flash_attn/cute/__init__.py](flash_attn/cute/__init__.py)
- [flash_attn/cute/cache_utils.py](flash_attn/cute/cache_utils.py)
- [flash_attn/cute/pyproject.toml](flash_attn/cute/pyproject.toml)
- [hopper/flash.h](hopper/flash.h)
- [hopper/flash_api.cpp](hopper/flash_api.cpp)
- [hopper/flash_attn_interface.py](hopper/flash_attn_interface.py)
- [hopper/flash_fwd_launch_template.h](hopper/flash_fwd_launch_template.h)
- [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp](hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp)
- [hopper/setup.py](hopper/setup.py)
- [hopper/test_flash_attn.py](hopper/test_flash_attn.py)
- [hopper/utils.h](hopper/utils.h)
- [setup.py](setup.py)
- [training/Dockerfile](training/Dockerfile)

</details>



This document describes how to install and build all three FlashAttention implementations (FA2, FA3, FA4) from either prebuilt wheels or source. It covers dependency management, architecture support, build configuration, and the CI/CD pipeline that produces distribution packages.

For usage of the Python API after installation, see [Python API Reference](#3). For architecture-specific implementation details, see [Blackwell (SM100/SM120) Architecture](#4), [Hopper (SM90) Implementations](#5), and [Ampere (SM80) and Legacy Architectures](#6).

---

## Installation Overview

FlashAttention provides three installation paths corresponding to its three implementations:

| Implementation | Package Name | Installation Method | Compilation Required |
|---|---|---|---|
| **FA2** (CUDA/C++) | `flash-attn` | `pip install flash-attn` | Yes (unless prebuilt wheel available) |
| **FA3** (Hopper) | `flash_attn_3` | `cd hopper && python setup.py install` | Yes |
| **FA4** (CuTe DSL) | `flash-attn-4` | `pip install flash-attn-4` | No (JIT at runtime) |

FA2 is the production implementation supporting all NVIDIA GPUs from Ampere onwards. FA3 targets Hopper H100/H800 with specialized optimizations. FA4 is a Python DSL implementation supporting Hopper and Blackwell with rapid iteration capabilities.

**Sources:** [README.md:49-79](), [setup.py:54](), [hopper/setup.py:36](), [flash_attn/cute/pyproject.toml:6]()

---

## Three-Tier Build System Architecture

```mermaid
graph TB
    subgraph "FA2: setup.py + CUDA Compilation"
        FA2Setup["setup.py"]
        FA2Ext["CUDAExtension<br/>flash_attn_2_cuda"]
        FA2Sources["72 .cu files<br/>csrc/flash_attn/src/"]
        FA2Nvcc["nvcc compilation<br/>-gencode arch=..."]
        FA2Cache["CachedWheelsCommand<br/>Download prebuilt wheel"]
        FA2Wheel["flash-attn-*.whl<br/>200+ configurations"]
        
        FA2Setup --> FA2Cache
        FA2Cache -->|Not found| FA2Ext
        FA2Cache -->|Found| FA2Wheel
        FA2Ext --> FA2Sources
        FA2Sources --> FA2Nvcc
        FA2Nvcc --> FA2Wheel
    end
    
    subgraph "FA3: hopper/setup.py + SM90 CUDA"
        FA3Setup["hopper/setup.py"]
        FA3Ext["CUDAExtension<br/>flash_attn_3_cuda"]
        FA3Sources["*.cu files<br/>mainloop_fwd_sm90_*.hpp"]
        FA3Ninja["_write_ninja_file<br/>SM80/SM90/SM100 rules"]
        FA3Config["flash_attn_config.py<br/>Build flags"]
        FA3Wheel["flash_attn_3-*.whl"]
        
        FA3Setup --> FA3Config
        FA3Setup --> FA3Ext
        FA3Ext --> FA3Sources
        FA3Sources --> FA3Ninja
        FA3Ninja --> FA3Wheel
    end
    
    subgraph "FA4: pyproject.toml + Pure Python"
        FA4Toml["pyproject.toml"]
        FA4Setup["setuptools + setuptools-scm"]
        FA4Sources["*.py files only<br/>flash_attn/cute/"]
        FA4Version["Git tags: fa4-v*<br/>Automatic versioning"]
        FA4Wheel["flash-attn-4-*.whl<br/>Platform-independent"]
        
        FA4Toml --> FA4Setup
        FA4Toml --> FA4Version
        FA4Setup --> FA4Sources
        FA4Version --> FA4Wheel
        FA4Sources --> FA4Wheel
    end
    
    FA2Wheel --> PyPI2["PyPI: flash-attn"]
    FA3Wheel --> Local["Local install only"]
    FA4Wheel --> PyPI4["PyPI: flash-attn-4"]
```

The build systems reflect fundamental architectural differences: FA2 and FA3 compile CUDA kernels at installation time, while FA4 defers compilation to runtime via JIT. FA2's `CachedWheelsCommand` downloads prebuilt binaries from GitHub Releases to avoid lengthy compilation. FA3 uses a custom Ninja file generator to compile different source files with architecture-specific flags. FA4 requires no compilation machinery—it's a pure Python package that depends on `nvidia-cutlass-dsl` for JIT.

**Sources:** [setup.py:548-581](), [hopper/setup.py:125-290](), [flash_attn/cute/pyproject.toml:1-52]()

---

## Installing FlashAttention-2 (Production)

### Prerequisites

**Required:**
- CUDA 11.7+ or ROCm 6.0+ toolkit
- PyTorch 2.2+
- Python packages: `packaging`, `psutil`, `ninja`
- Linux (Windows experimental as of v2.3.2)

**GPU Requirements:**
- NVIDIA: Ampere (SM80), Ada (SM89), Hopper (SM90), Blackwell (SM100/120)
- AMD: MI200x, MI250x, MI300x, MI355x (with ROCm backend)

**Sources:** [README.md:82-96](), [setup.py:253-257]()

### Installation from PyPI (Recommended)

```bash
pip install flash-attn --no-build-isolation
```

The `--no-build-isolation` flag is critical—it allows `pip` to use the preinstalled PyTorch CUDA runtime rather than downloading a CPU-only version. The installation process:

1. `CachedWheelsCommand.run()` constructs wheel URL based on environment
2. Attempts download from `https://github.com/Dao-AILab/flash-attention/releases/download/{tag}/{wheel}`
3. If download succeeds, renames wheel and skips compilation
4. If download fails, falls back to full CUDA compilation (3-5 minutes with ninja, 2+ hours without)

**Sources:** [setup.py:548-581](), [setup.py:517-545](), [README.md:97-112]()

### Installation from Source

```bash
git clone https://github.com/Dao-AILab/flash-attention
cd flash-attention
python setup.py install
```

To limit parallel compilation jobs (important on low-memory systems):

```bash
MAX_JOBS=4 pip install flash-attn --no-build-isolation
```

The build system auto-detects available memory and CPU cores via `NinjaBuildExtension` [setup.py:583-609]() and sets `MAX_JOBS` heuristically to prevent OOM.

**Sources:** [README.md:101-112](), [setup.py:583-609]()

### ROCm Backend Installation

FlashAttention-2 supports AMD GPUs via two backends:

**Composable Kernel (default):**
```bash
pip install flash-attn --no-build-isolation
```

Automatically generates kernels via `csrc/composable_kernel/example/ck_tile/01_fmha/generate.py` at build time.

**Triton Backend:**
```bash
FLASH_ATTENTION_TRITON_AMD_ENABLE="TRUE" pip install --no-build-isolation .
```

Uses the `aiter` submodule [third_party/aiter]() which provides Triton kernels for AMD CDNA/RDNA GPUs.

**Sources:** [README.md:131-176](), [setup.py:215-226](), [.gitmodules:8-10]()

---

## Installing FlashAttention-3 (Hopper)

FA3 is a beta release optimized for H100/H800 GPUs with SM90 architecture.

### Prerequisites

- H100 or H800 GPU (SM90)
- CUDA 12.3+ (12.8+ recommended for best performance)
- PyTorch 2.2+

### Installation

```bash
cd hopper
python setup.py install
```

This compiles kernels from `hopper/` directory targeting SM90 exclusively. The custom `_write_ninja_file` [hopper/setup.py:125-290]() creates separate compilation rules:
- `cuda_compile`: SM90 kernels with `-gencode arch=compute_90a,code=sm_90a`
- `cuda_compile_sm80`: SM80 kernels (for fallback paths)
- `cuda_compile_sm100`: SM100 kernels (forward-looking support)

After installation, import as:
```python
import flash_attn_interface
flash_attn_interface.flash_attn_func()
```

**Sources:** [README.md:30-63](), [hopper/setup.py:1-663](), [hopper/flash_attn_interface.py:1-27]()

---

## Installing FlashAttention-4 (CuTe DSL)

FA4 requires no CUDA compilation—it's a pure Python package with JIT kernels.

### Installation

```bash
pip install flash-attn-4
```

### Usage

```python
from flash_attn.cute import flash_attn_func
out = flash_attn_func(q, k, v, causal=True)
```

On first call, `cute.compile()` JIT-compiles the kernel for the specific input shapes and caches the binary. The `JITPersistentCache` [flash_attn/cute/cache_utils.py:149-243]() manages a disk cache in `$FLASH_ATTENTION_CUTE_DSL_CACHE_DIR` (defaults to `/tmp/$USER/flash_attention_cute_dsl_cache`).

### Development Setup

```bash
git clone https://github.com/Dao-AILab/flash-attention
cd flash-attention
pip install -e "flash_attn/cute[dev]"
pytest tests/cute/
```

The `-e` flag installs in editable mode, allowing modifications to Python sources without reinstalling.

**Sources:** [README.md:65-79](), [flash_attn/cute/README.md:1-27](), [flash_attn/cute/cache_utils.py:40-56]()

---

## CUDA Architecture Support Matrix

```mermaid
graph LR
    subgraph "GPU Architectures"
        SM80["SM80<br/>Ampere<br/>A100, A30"]
        SM89["SM89<br/>Ada Lovelace<br/>RTX 4090"]
        SM90["SM90<br/>Hopper<br/>H100, H800"]
        SM100["SM100<br/>Blackwell<br/>B100, B200"]
        SM120["SM120<br/>Blackwell Ultra<br/>B200A"]
    end
    
    subgraph "FA2 Support"
        FA2_SM80["✓ Full support<br/>kBlockM=128"]
        FA2_SM90["✓ Full support<br/>TMA, GMMA"]
        FA2_SM100["✓ Experimental<br/>CUDA 12.8+"]
    end
    
    subgraph "FA3 Support"
        FA3_SM90["✓ Primary target<br/>Warp specialization"]
        FA3_Fallback["Fallback to FA2"]
    end
    
    subgraph "FA4 Support"
        FA4_SM80["✓ Base<br/>CuTe DSL"]
        FA4_SM90["✓ Optimized<br/>Intra-WG overlap"]
        FA4_SM100["✓ Advanced<br/>16 warps, TMEM"]
    end
    
    SM80 --> FA2_SM80
    SM89 --> FA2_SM80
    SM90 --> FA2_SM90
    SM100 --> FA2_SM100
    SM120 --> FA2_SM100
    
    SM90 --> FA3_SM90
    SM80 --> FA3_Fallback
    SM100 --> FA3_Fallback
    
    SM80 --> FA4_SM80
    SM90 --> FA4_SM90
    SM100 --> FA4_SM100
    SM120 --> FA4_SM100
```

### Architecture Detection and Dispatch

At runtime, FA2 detects GPU architecture via `at::cuda::getCurrentDeviceProperties()` [hopper/flash_api.cpp:162]() and dispatches to architecture-specific kernels using the `ARCH_SWITCH` macro. The gencode flags are set at compile time:

**FA2 Gencode Generation** [setup.py:100-150]():
- SM80: Always included (`-gencode arch=compute_80,code=sm_80`)
- SM90: Requires CUDA 11.8+ (`-gencode arch=compute_90,code=sm_90`)
- SM100: Requires CUDA 12.8+, uses "family-specific" on 12.9+ (`arch=compute_100f`)
- SM110 (Thor): Maps to SM101 on CUDA 12.8-12.9, SM110 on CUDA 13.0+

**Sources:** [setup.py:100-150](), [hopper/flash_api.cpp:162-168]()

---

## Build Configuration Flags

Both FA2 and FA3 support compile-time feature flags via environment variables to reduce binary size and compilation time.

### FA2 Configuration Flags

```bash
# Disable specific features
FLASHATTENTION_DISABLE_BACKWARD=TRUE pip install flash-attn --no-build-isolation
FLASHATTENTION_DISABLE_DROPOUT=TRUE pip install flash-attn --no-build-isolation
FLASHATTENTION_DISABLE_ALIBI=TRUE pip install flash-attn --no-build-isolation
FLASHATTENTION_DISABLE_SOFTCAP=TRUE pip install flash-attn --no-build-isolation
FLASHATTENTION_DISABLE_LOCAL=TRUE pip install flash-attn --no-build-isolation
```

These flags add preprocessor macros (e.g., `-DFLASHATTENTION_DISABLE_BACKWARD`) that conditionally exclude code paths at compile time [setup.py:283-289]().

### FA3 Configuration Flags

FA3 extends this system with head dimension and architecture toggles:

```bash
# Disable head dimensions
FLASH_ATTENTION_DISABLE_HDIM64=TRUE
FLASH_ATTENTION_DISABLE_HDIM96=TRUE
FLASH_ATTENTION_DISABLE_HDIM128=TRUE
FLASH_ATTENTION_DISABLE_HDIM192=TRUE
FLASH_ATTENTION_DISABLE_HDIM256=TRUE

# Disable features
FLASH_ATTENTION_DISABLE_BACKWARD=TRUE
FLASH_ATTENTION_DISABLE_SPLIT=TRUE
FLASH_ATTENTION_DISABLE_PAGEDKV=TRUE
FLASH_ATTENTION_DISABLE_LOCAL=TRUE
FLASH_ATTENTION_DISABLE_FP16=TRUE
FLASH_ATTENTION_DISABLE_FP8=TRUE

# Enable experimental features
FLASH_ATTENTION_ENABLE_VCOLMAJOR=TRUE
```

The `create_build_config_file()` function [hopper/setup.py:89-123]() writes these to `flash_attn_config.py`, which is imported at runtime to determine available features.

**Sources:** [setup.py:270-289](), [hopper/setup.py:51-112](), [hopper/setup.py:89-123]()

---

## Dependency Management

### FA2 Dependencies

**Build-time:**
- `ninja`: Fast parallel build system (critical for reasonable compile times)
- `packaging`: Version parsing for CUDA/PyTorch compatibility checks
- `psutil`: Memory/CPU detection for auto-tuning `MAX_JOBS`

**Runtime:**
- `torch`: PyTorch 2.2+ (must be pre-installed with CUDA support)
- `einops`: Tensor rearrangement utilities

For ROCm Triton backend, add `triton==3.5.1` [setup.py:612-622]().

### FA3 Dependencies

Same as FA2, since it uses the same build infrastructure.

### FA4 Dependencies

**Runtime only** (no build dependencies):
- `nvidia-cutlass-dsl>=4.4.2`: CuTe DSL compiler
- `torch`: PyTorch 2.2+
- `einops`: Tensor utilities
- `typing_extensions`: Type hints
- `apache-tvm-ffi>=0.1.5,<0.2`: FFI for CUDA runtime
- `torch-c-dlpack-ext`: DLPack integration
- `quack-kernels>=0.3.3`: Kernel utilities

**Sources:** [setup.py:611-665](), [flash_attn/cute/pyproject.toml:24-32]()

---

## Prebuilt Wheel System

### Wheel Naming Convention

FA2 wheels follow this pattern:
```
flash_attn-{version}+cu{cuda}torch{torch}cxx11abi{abi}-cp{python}-cp{python}-{platform}.whl
```

Example:
```
flash_attn-2.8.4+cu12torch2.10cxx11abiTRUE-cp312-cp312-linux_x86_64.whl
```

### Wheel URL Construction

The `get_wheel_url()` function [setup.py:517-545]() constructs URLs:

```python
def get_wheel_url():
    # Extract versions from environment
    torch_version_raw = parse(torch.__version__)  # e.g., 2.10.0
    python_version = f"cp{sys.version_info.major}{sys.version_info.minor}"  # e.g., cp312
    platform_name = get_platform()  # e.g., linux_x86_64
    flash_version = get_package_version()  # e.g., 2.8.4
    torch_version = f"{torch_version_raw.major}.{torch_version_raw.minor}"
    cxx11_abi = str(torch._C._GLIBCXX_USE_CXX11_ABI).upper()  # TRUE or FALSE
    
    # Determine CUDA version (major only, e.g., cu12)
    torch_cuda_version = parse(torch.version.cuda)
    cuda_version = f"{torch_cuda_version.major}"
    
    wheel_filename = f"flash_attn-{flash_version}+cu{cuda_version}torch{torch_version}cxx11abi{cxx11_abi}-{python_version}-{python_version}-{platform_name}.whl"
    wheel_url = f"https://github.com/Dao-AILab/flash-attention/releases/download/v{flash_version}/{wheel_filename}"
    
    return wheel_url, wheel_filename
```

### Download Fallback Logic

```mermaid
graph TD
    Start["pip install flash-attn"]
    Build["CachedWheelsCommand.run()"]
    ForceCheck{FLASH_ATTENTION_FORCE_BUILD?}
    URLConstruct["get_wheel_url()<br/>Construct download URL"]
    Download["urllib.request.urlretrieve()"]
    DownloadSuccess{Download<br/>successful?}
    Rename["Rename wheel to<br/>correct dist format"]
    Install["Install wheel"]
    Compile["Run CUDA compilation<br/>BuildExtension"]
    CompileInstall["Install compiled extension"]
    
    Start --> Build
    Build --> ForceCheck
    ForceCheck -->|TRUE| Compile
    ForceCheck -->|FALSE| URLConstruct
    URLConstruct --> Download
    Download --> DownloadSuccess
    DownloadSuccess -->|Yes| Rename
    DownloadSuccess -->|No| Compile
    Rename --> Install
    Compile --> CompileInstall
```

If `FLASH_ATTENTION_FORCE_BUILD=TRUE`, the download is skipped entirely [setup.py:557-558]().

**Sources:** [setup.py:548-581](), [setup.py:517-545]()

---

## CI/CD Pipeline and Wheel Matrix

### FA2 Release Pipeline

The `.github/workflows/publish.yml` workflow triggers on tags matching `v*`:

```mermaid
graph TB
    Tag["Git tag: v2.8.4"]
    Release["Create GitHub Release"]
    
    subgraph "Wheel Build Matrix"
        Matrix["40 build jobs"]
        OS["OS: ubuntu-22.04<br/>ubuntu-22.04-arm"]
        Python["Python: 3.10, 3.11<br/>3.12, 3.13"]
        Torch["PyTorch: 2.6.0, 2.7.1<br/>2.8.0, 2.9.1, 2.10.0"]
        CUDA["CUDA: 12.9.1, 13.0.1"]
        ABI["CXX11_ABI: FALSE, TRUE"]
    end
    
    Build["_build.yml:<br/>Compile with nvcc"]
    Upload["Upload to GitHub Release"]
    PyPI["Publish to PyPI"]
    
    Tag --> Release
    Tag --> Matrix
    Matrix --> OS
    Matrix --> Python
    Matrix --> Torch
    Matrix --> CUDA
    Matrix --> ABI
    OS --> Build
    Python --> Build
    Torch --> Build
    CUDA --> Build
    ABI --> Build
    Build --> Upload
    Upload --> PyPI
```

**Matrix Exclusions** [.github/workflows/publish.yml:49-68]():
- CUDA 13.0 requires PyTorch 2.9+
- PyTorch 2.6.0 has no ARM wheels
- PyTorch 2.7+ uses CXX11_ABI=TRUE by default (no FALSE variant)

Total configurations: 2 (OS) × 4 (Python) × 5 (PyTorch) × 2 (CUDA) × 2 (ABI) = 160 before exclusions → ~120 actual builds.

### FA4 Release Pipeline

The `.github/workflows/publish-fa4.yml` workflow triggers on tags matching `fa4-v*`:

```mermaid
graph LR
    Tag["Git tag: fa4-v0.1.0"]
    Build["python -m build<br/>in flash_attn/cute"]
    Wheel["flash-attn-4-*.whl<br/>(platform-independent)"]
    Release["GitHub Release"]
    PyPI["PyPI: flash-attn-4"]
    
    Tag --> Build
    Build --> Wheel
    Wheel --> Release
    Wheel --> PyPI
```

FA4 produces a single platform-independent wheel since it contains only Python code. Version is automatically derived from Git tags via `setuptools-scm` [flash_attn/cute/pyproject.toml:48-52]().

**Sources:** [.github/workflows/publish.yml:1-106](), [.github/workflows/publish-fa4.yml:1-66](), [.github/workflows/README.md:1-32]()

---

## Environment Variables Reference

| Variable | Default | FA2 | FA3 | FA4 | Description |
|---|---|---|---|---|---|
| `FLASH_ATTENTION_FORCE_BUILD` | `FALSE` | ✓ | ✓ | - | Skip wheel download, force local compilation |
| `FLASH_ATTENTION_SKIP_CUDA_BUILD` | `FALSE` | ✓ | ✓ | - | Skip CUDA compilation (for sdist) |
| `FLASH_ATTENTION_FORCE_CXX11_ABI` | `FALSE` | ✓ | ✓ | - | Force C++11 ABI (for nvcr images) |
| `FLASH_ATTENTION_TRITON_AMD_ENABLE` | `FALSE` | ✓ | - | - | Use Triton backend for ROCm |
| `FLASH_ATTN_CUDA_ARCHS` | `80;90;100;110;120` | ✓ | - | - | CUDA architectures to compile |
| `NVCC_THREADS` | `4` | ✓ | - | - | Number of nvcc threads |
| `MAX_JOBS` | Auto | ✓ | ✓ | - | Parallel compilation jobs |
| `BUILD_TARGET` | `auto` | ✓ | - | - | `cuda` or `rocm` |
| `FLASHATTENTION_DISABLE_*` | `FALSE` | ✓ | ✓ | - | Disable specific features at compile time |
| `FLASH_ATTENTION_CUTE_DSL_CACHE_ENABLED` | `0` | - | - | ✓ | Enable JIT cache |
| `FLASH_ATTENTION_CUTE_DSL_CACHE_DIR` | `/tmp/$USER/...` | - | - | ✓ | JIT cache directory |

**Sources:** [setup.py:41-73](), [hopper/setup.py:40-112](), [flash_attn/cute/cache_utils.py:40-56]()

---

## Submodule Management

FlashAttention depends on external repositories via Git submodules:

```mermaid
graph TB
    Repo["flash-attention repository"]
    
    subgraph "CUDA Backend"
        Cutlass["csrc/cutlass<br/>NVIDIA/cutlass.git"]
        CutlassInc["CUTLASS template library<br/>Used by FA2, FA3"]
    end
    
    subgraph "ROCm Backend"
        CK["csrc/composable_kernel<br/>ROCm/composable_kernel.git"]
        CKGen["CK code generator<br/>example/ck_tile/01_fmha/generate.py"]
        
        Aiter["third_party/aiter<br/>ROCm/aiter.git"]
        AiterTriton["Triton kernels for AMD"]
    end
    
    Repo --> Cutlass
    Repo --> CK
    Repo --> Aiter
    
    Cutlass --> CutlassInc
    CK --> CKGen
    Aiter --> AiterTriton
```

Submodules are automatically initialized by `setup.py`:

**CUDA path** [setup.py:236-241]():
```python
if os.path.isdir(".git"):
    subprocess.run(["git", "submodule", "update", "--init", "csrc/cutlass"], check=True)
```

**ROCm CK path** [setup.py:228-233]():
```python
if os.path.isdir(".git"):
    subprocess.run(["git", "submodule", "update", "--init", "csrc/composable_kernel"], check=True)
```

**ROCm Triton path** [setup.py:217-226]():
```python
if os.path.isdir(".git"):
    subprocess.run(["git", "submodule", "update", "--init", "third_party/aiter"], check=True)
```

If installing from a source tarball (not Git), these directories must already exist [setup.py:239-241]().

**Sources:** [.gitmodules:1-11](), [setup.py:215-241]()

---

## Version Management

### FA2 and FA3 Versioning

Version is hardcoded in `flash_attn/__init__.py`:
```python
__version__ = "2.8.4"
```

The `get_package_version()` function [setup.py:506-514]() optionally appends a local version suffix via `FLASH_ATTN_LOCAL_VERSION`:
```python
def get_package_version():
    with open("flash_attn/__init__.py", "r") as f:
        version_match = re.search(r"^__version__\s*=\s*(.*)$", f.read(), re.MULTILINE)
    public_version = ast.literal_eval(version_match.group(1))  # "2.8.4"
    local_version = os.environ.get("FLASH_ATTN_LOCAL_VERSION")
    if local_version:
        return f"{public_version}+{local_version}"  # "2.8.4+cu12torch2.10"
    return str(public_version)
```

CI sets `FLASH_ATTN_LOCAL_VERSION` to distinguish wheels for different environments.

### FA4 Versioning

FA4 uses `setuptools-scm` for automatic version derivation from Git tags [flash_attn/cute/pyproject.toml:48-52]():

```toml
[tool.setuptools_scm]
root = "../.."
tag_regex = "^fa4-v(?P<version>.+)$"
git_describe_command = "git describe --dirty --tags --long --match 'fa4-v*'"
fallback_version = "0.0.0"
```

Tags like `fa4-v0.1.0` become package version `0.1.0`. Development versions include commit info: `0.1.0+g1234567.d20250101`.

**Sources:** [flash_attn/__init__.py:6](), [setup.py:506-514](), [flash_attn/cute/pyproject.toml:48-52]()

---

## Troubleshooting Build Issues

### Ninja Not Found or Non-Zero Exit Code

```bash
pip uninstall -y ninja && pip install ninja
ninja --version && echo $?  # Should return 0
```

Without `ninja`, compilation is serialized and takes 2+ hours [README.md:90-95]().

### Out of Memory During Compilation

Limit parallel jobs:
```bash
MAX_JOBS=2 pip install flash-attn --no-build-isolation
```

The `NinjaBuildExtension` [setup.py:583-609]() auto-detects available memory (assuming ~5GB per nvcc thread) but may overestimate on low-memory systems.

### C++11 ABI Mismatch

If importing fails with `undefined symbol: _ZN3c105ErrorC2ENS_14SourceLocationESs`, the PyTorch and FlashAttention C++ ABIs don't match. Force C++11 ABI:
```bash
FLASH_ATTENTION_FORCE_CXX11_ABI=TRUE pip install flash-attn --no-build-isolation
```

This sets `torch._C._GLIBCXX_USE_CXX11_ABI = True` [setup.py:267-268]() before compilation.

### CUDA Version Mismatch

FA2 requires CUDA 11.7+, FA3 requires 12.3+. Check version:
```bash
nvcc --version
```

If using the wrong CUDA, install PyTorch with the correct CUDA version first:
```bash
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

### ROCm Triton Backend Not Compiling

Ensure `aiter` submodule is initialized:
```bash
git submodule update --init third_party/aiter
FLASH_ATTENTION_TRITON_AMD_ENABLE="TRUE" pip install --no-build-isolation .
```

The Triton backend installs `aiter` as a separate package [setup.py:217-226]().

**Sources:** [README.md:88-95](), [setup.py:264-268](), [setup.py:583-609]()

---

