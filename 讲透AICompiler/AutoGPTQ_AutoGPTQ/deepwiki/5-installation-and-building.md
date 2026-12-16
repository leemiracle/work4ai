<!-- source: DeepWiki mcp.deepwiki.com · repo AutoGPTQ/AutoGPTQ · page 5 Installation and Building · fetched 2026-11-17 -->

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_wheels_rocm.yml](.github/workflows/build_wheels_rocm.yml)
- [auto_gptq/__init__.py](auto_gptq/__init__.py)
- [setup.py](setup.py)

</details>



This page provides a comprehensive guide to installing and building AutoGPTQ for different platforms. It covers installation methods, environment configuration, CUDA and ROCm build processes, and troubleshooting common issues. For information about using AutoGPTQ after installation, see [Usage Guide](#6).

## Prerequisites

Before installing AutoGPTQ, ensure your system meets the following requirements:

- **Python**: 3.8 - 3.11
- **PyTorch**: 1.13.0 or higher
- **CUDA**: 11.7, 11.8, or 12.x (for CUDA builds)
- **ROCm**: 5.4.2, 5.6.1, or 5.7.3 (for AMD GPU builds)
- **C++ Compiler**: Compatible with your CUDA/ROCm version

Supported platforms include Linux and Windows, with appropriate development tools installed.

Sources: [setup.py:125-138](), [setup.py:28-40]()

## Installation Options

### Installation Diagram

```mermaid
flowchart LR
    subgraph "Installation Methods"
        PyPI["PyPI Installation"]
        Source["Source Installation"]
    end
    
    subgraph "Build Options"
        CUDA["CUDA Build"]
        ROCm["ROCm Build"]
        CPU["CPU-only Build"]
    end
    
    PyPI --> |"pip install auto-gptq"| StandardInstall["Standard Install"]
    PyPI --> |"pip install auto-gptq[triton]"| TritonInstall["With Triton"]
    
    Source --> |"BUILD_CUDA_EXT=1"| CUDA
    Source --> |"ROCM_VERSION=x.x.x"| ROCm
    Source --> |"BUILD_CUDA_EXT=0"| CPU
    
    CUDA --> |"Supports"| CudaBackends["CUDA/Exllama/Marlin Backends"]
    ROCm --> |"Supports"| RocmBackends["ROCm Backends"]
    CPU --> |"Supports"| CPUBackends["CPU/Triton Backends"]
```

Sources: [setup.py:43-48](), [setup.py:77-247]()

### From PyPI

The simplest installation method is via PyPI:

```bash
pip install auto-gptq
```

For additional features, install with optional dependencies:

```bash
pip install auto-gptq[triton]  # With Triton support
pip install auto-gptq[test]    # With testing dependencies
```

Sources: [setup.py:139-144]()

### From Source

Building from source allows for customization and ensures compatibility with your specific environment:

```bash
git clone https://github.com/AutoGPTQ/AutoGPTQ.git
cd AutoGPTQ
pip install -e .
```

For specialized builds (discussed in the following sections), you can set environment variables to control the build process.

Sources: [setup.py:254-261]()

## Build Configuration

### Environment Variables

The build process is controlled by several environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `BUILD_CUDA_EXT` | `1` | Whether to build CUDA extensions |
| `DISABLE_QIGEN` | `1` | Whether to disable QiGen kernel generation |
| `COMPILE_MARLIN` | `1` | Whether to compile Marlin backend |
| `ROCM_VERSION` | None | ROCm version (e.g., "5.7.3") for AMD GPU builds |
| `TORCH_CUDA_ARCH_LIST` | Auto-detected | CUDA architectures to build for |
| `CUDA_PATH` | Auto-detected | Path to CUDA installation (required on Windows) |
| `PYPI_RELEASE` | None | Whether building for PyPI release |

Sources: [setup.py:43-48](), [setup.py:107-119](), [setup.py:214-219]()

## CUDA Build Process

The CUDA build process compiles several optimized kernels and extensions to enable GPU acceleration for AutoGPTQ. More detailed information can be found in [CUDA Build Process](#5.1).

### CUDA Build Components

```mermaid
flowchart TD
    subgraph "CUDA Extensions"
        cuda64["autogptq_cuda_64"]
        cuda256["autogptq_cuda_256"]
        exllama["exllama_kernels"]
        exllamav2["exllamav2_kernels"]
        marlin["autogptq_marlin_cuda"]
        qigen["cQIGen"]
    end
    
    subgraph "Dependencies"
        torch["PyTorch CUDA"]
        compiler["C++ Compiler"]
        nvidia["NVIDIA CUDA Toolkit"]
    end
    
    subgraph "Build Process"
        setup["setup.py"]
        detect["Detect CUDA Arch"]
        build["Build Extensions"]
    end
    
    torch --> setup
    compiler --> setup
    nvidia --> setup
    
    setup --> detect
    detect --> build
    
    build --> cuda64
    build --> cuda256
    build --> exllama
    build --> exllamav2
    build --> |"if COMPILE_MARLIN=1"| marlin
    build --> |"if not DISABLE_QIGEN"| qigen
```

Sources: [setup.py:172-246]()

### CUDA Architecture Detection

AutoGPTQ automatically detects the CUDA architecture of your GPUs and builds optimized code for those architectures. You can also manually specify architectures using the `TORCH_CUDA_ARCH_LIST` environment variable.

Note: AutoGPTQ requires Pascal architecture (compute capability 6.0) or higher. The following compute capabilities are not supported:
- 3.5, 3.7 (Kepler)
- 5.0, 5.2, 5.3 (Maxwell)

Sources: [setup.py:48-74](), [setup.py:107-119]()

## ROCm Build Process

The ROCm build process enables AutoGPTQ to run on AMD GPUs. More details can be found in [ROCm Build Process](#5.2).

### ROCm Build Diagram

```mermaid
flowchart TD
    subgraph "ROCm Build Environment"
        rocm["ROCm Installation"]
        hip["HIP Framework"]
        rocsparse["rocSPARSE Library"]
        rocblas["rocBLAS Library"]
    end
    
    subgraph "Build Process"
        setup["setup.py"]
        version["Set ROCM_VERSION"]
        extensions["Build Extensions"]
    end
    
    subgraph "Output"
        wheel["Python Wheel"]
    end
    
    rocm --> hip
    rocm --> rocsparse
    rocm --> rocblas
    
    hip --> setup
    rocsparse --> setup
    rocblas --> setup
    
    setup --> version
    version --> extensions
    extensions --> wheel
```

Sources: [.github/workflows/build_wheels_rocm.yml:84-127]()

### ROCm Setup

To build with ROCm support, set the `ROCM_VERSION` environment variable:

```bash
ROCM_VERSION=5.7.3 pip install -e .
```

Currently supported ROCm versions are 5.4.2, 5.6.1, and 5.7.3, with 5.7.3 being the recommended version for compatibility with PyTorch 2.2.0.

Note that the ROCm build does not include the Marlin backend, which is CUDA-specific.

Sources: [.github/workflows/build_wheels_rocm.yml:90-99](), [setup.py:84-98]()

## Extension Architecture

### Quantized Linear Layers

```mermaid
graph TD
    subgraph "QuantLinear Backend Selection"
        dynamic["dynamically_import_QuantLinear()"]
        selection["Backend Selection Logic"]
    end
    
    subgraph "CUDA Kernels"
        cuda64["autogptq_cuda_64"]
        cuda256["autogptq_cuda_256"]
    end
    
    subgraph "Specialized Backends"
        exllama["exllama_kernels"]
        exllamav2["exllamav2_kernels"]
        marlin["autogptq_marlin_cuda"]
        qigen["cQIGen"]
    end
    
    dynamic --> selection
    selection --> |"Based on bits, group_size"| cuda64
    selection --> |"Based on bits, group_size"| cuda256
    selection --> |"If not disable_exllama"| exllama
    selection --> |"If not disable_exllama"| exllamav2
    selection --> |"If use_marlin"| marlin
    selection --> |"If bits=4, not Windows/ARM"| qigen
```

Sources: [setup.py:172-246]()

## Platform-Specific Considerations

### Windows

Windows builds require additional configuration:

- Set `CUDA_PATH` environment variable to your CUDA installation path
- Visual Studio with C++ build tools must be installed
- For Exllama/ExllamaV2, additional libraries are linked (cublas.lib)

Sources: [setup.py:214-219](), [setup.py:223-245]()

### Linux/Unix

Linux builds support more optimization options:

- QiGen kernels are automatically generated (unless disabled)
- Marlin backend can be compiled
- More optimization flags are available for C++ extensions

Sources: [setup.py:152-162](), [setup.py:189-212]()

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Missing CUDA when building | Ensure PyTorch is installed with CUDA support |
| Compilation errors | Make sure your compiler is compatible with your CUDA version |
| Missing CUDA_PATH on Windows | Set the environment variable to point to your CUDA installation |
| Unsupported architecture | Check if your GPU's compute capability is supported (requires ≥ 6.0) |
| Build isolation issues | Use `pip install --no-build-isolation -e .` |
| ROCm compatibility | Ensure PyTorch is built with ROCm support matching your version |

Sources: [setup.py:78-105](), [setup.py:113-119]()

## Version Information

The current version of AutoGPTQ is defined in `__init__.py` and referenced in `setup.py`. Version strings include CUDA or ROCm version information when built from source (e.g., "0.8.0.dev0+cu121" for CUDA 12.1).

Sources: [auto_gptq/__init__.py:6](), [setup.py:98-123]()

## Dependencies

AutoGPTQ requires the following dependencies:

```
accelerate>=0.26.0
datasets
sentencepiece
numpy
rouge
gekko
torch>=1.13.0
safetensors
transformers>=4.31.0
peft>=0.5.0
tqdm
threadpoolctl
```

Optional dependencies include:
- `triton==2.0.0` for Triton backend
- Testing dependencies: `pytest`, `parameterized`
- Code quality tools: `ruff==0.1.5`

Sources: [setup.py:125-144]()

---

