<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/text-generation-inference · page 5 Multi-Backend Support · fetched 2026-11-19 -->

# Multi-Backend Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/autodocs.yaml](.github/workflows/autodocs.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/ci_build.yaml](.github/workflows/ci_build.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Dockerfile](Dockerfile)
- [Dockerfile_amd](Dockerfile_amd)
- [Dockerfile_intel](Dockerfile_intel)
- [README.md](README.md)
- [docs/openapi.json](docs/openapi.json)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/architecture.md](docs/source/architecture.md)
- [docs/source/basic_tutorials/gated_model_access.md](docs/source/basic_tutorials/gated_model_access.md)
- [docs/source/conceptual/quantization.md](docs/source/conceptual/quantization.md)
- [docs/source/installation_amd.md](docs/source/installation_amd.md)
- [docs/source/installation_inferentia.md](docs/source/installation_inferentia.md)
- [docs/source/installation_intel.md](docs/source/installation_intel.md)
- [docs/source/installation_nvidia.md](docs/source/installation_nvidia.md)
- [docs/source/installation_tpu.md](docs/source/installation_tpu.md)
- [docs/source/multi_backend_support.md](docs/source/multi_backend_support.md)
- [docs/source/quicktour.md](docs/source/quicktour.md)
- [docs/source/reference/api_reference.md](docs/source/reference/api_reference.md)
- [integration-tests/conftest.py](integration-tests/conftest.py)
- [integration-tests/neuron/test_implicit_env.py](integration-tests/neuron/test_implicit_env.py)
- [rust-toolchain.toml](rust-toolchain.toml)
- [server/Makefile](server/Makefile)
- [update_doc.py](update_doc.py)

</details>



## Purpose and Scope

This document describes TGI's multi-backend architecture, which enables deployment across diverse hardware platforms including Nvidia GPUs, AMD GPUs, Intel GPUs/CPUs, Intel Gaudi accelerators, AWS Inferentia/Trainium, and Google TPUs. The backend abstraction layer provides a consistent API interface while allowing platform-specific optimizations.

For specific deployment instructions on each platform, see:
- Nvidia GPUs: see platform-specific documentation (not in wiki)
- AMD GPUs: see platform-specific documentation  
- Intel hardware: see platform-specific documentation
- Other backends: [TensorRT-LLM backend](#5), [Neuron backend](#5), [llama.cpp backend](#5)

For information about the overall system architecture, see [System Architecture](#2).

## Backend Architecture Overview

TGI's backend system separates the platform-agnostic **Router** component from platform-specific **Model Server** implementations. The launcher (`text-generation-launcher`) selects and configures the appropriate backend at startup based on environment variables and command-line arguments.

```mermaid
graph TB
    subgraph "Common Layer"
        Launcher["text-generation-launcher<br/>[launcher/src/main.rs]"]
        Router["text-generation-router<br/>[backends/v3/src]<br/>Platform-agnostic gRPC client"]
    end
    
    subgraph "Backend Selection Logic"
        EnvDetect["Environment Detection<br/>CUDA_VISIBLE_DEVICES<br/>ROCR_VISIBLE_DEVICES<br/>etc."]
        DockerImage["Docker Image Selection<br/>Dockerfile*"]
    end
    
    subgraph "Backend Implementations"
        CudaServer["CUDA Server<br/>[server/text_generation_server]<br/>Nvidia GPUs"]
        RocmServer["ROCm Server<br/>[Dockerfile_amd]<br/>AMD GPUs"]
        IntelServer["Intel Server<br/>[Dockerfile_intel]<br/>XPU/CPU"]
        GaudiServer["Gaudi Server<br/>[backends/gaudi]<br/>Intel Gaudi"]
        NeuronServer["Neuron Server<br/>[backends/neuron]<br/>AWS Inferentia"]
        TrtllmServer["TensorRT-LLM Server<br/>[backends/trtllm]<br/>Nvidia Optimized"]
        LlamacppServer["llama.cpp Server<br/>[backends/llamacpp]<br/>CPU/Universal"]
    end
    
    subgraph "Hardware Layer"
        NvidiaGPU["Nvidia GPU<br/>H100/A100/etc."]
        AMDGPU["AMD GPU<br/>MI210/MI250/MI300"]
        IntelXPU["Intel GPU<br/>Max1100/Max1550"]
        IntelCPU["Intel CPU"]
        GaudiChip["Gaudi Accelerator"]
        InferentiaChip["AWS Inferentia"]
    end
    
    Launcher --> EnvDetect
    Launcher --> DockerImage
    Launcher --> Router
    
    Router -.->|"gRPC Interface"| CudaServer
    Router -.->|"gRPC Interface"| RocmServer
    Router -.->|"gRPC Interface"| IntelServer
    Router -.->|"gRPC Interface"| GaudiServer
    Router -.->|"gRPC Interface"| NeuronServer
    Router -.->|"gRPC Interface"| TrtllmServer
    Router -.->|"gRPC Interface"| LlamacppServer
    
    CudaServer --> NvidiaGPU
    RocmServer --> AMDGPU
    IntelServer --> IntelXPU
    IntelServer --> IntelCPU
    GaudiServer --> GaudiChip
    NeuronServer --> InferentiaChip
    TrtllmServer --> NvidiaGPU
    LlamacppServer --> IntelCPU
```

**Sources:** [README.md:65-72](), [docs/source/multi_backend_support.md:1-17](), [Cargo.toml:3-11]()

## Backend Selection Mechanism

Backend selection occurs through multiple mechanisms:

### Docker Image Selection

The primary method for backend selection is choosing the appropriate Docker image. Each backend has a dedicated Dockerfile that installs platform-specific dependencies:

| Backend | Dockerfile | Base Image | Docker Tag Suffix |
|---------|-----------|------------|-------------------|
| CUDA (Default) | `Dockerfile` | `nvidia/cuda:12.4.0-base-ubuntu22.04` | *(none)* |
| ROCm | `Dockerfile_amd` | `rocm/dev-ubuntu-22.04:6.3.1-complete` | `-rocm` |
| Intel XPU | `Dockerfile_intel` | `intel/oneapi-basekit:2025.1.3-0-devel-ubuntu22.04` | `-intel-xpu` |
| Intel CPU | `Dockerfile_intel` | `ubuntu:22.04` | `-intel-cpu` |
| Gaudi | `Dockerfile_gaudi` | Backend-specific | `-gaudi` |
| Neuron | `Dockerfile.neuron` | Backend-specific | `-neuron` |
| TensorRT-LLM | `Dockerfile_trtllm` | Backend-specific | `-trtllm` |

**Sources:** [.github/workflows/build.yaml:58-136](), [Dockerfile:1-251](), [Dockerfile_amd:1-315](), [Dockerfile_intel:1-223]()

### Environment Variable Configuration

Backends are configured through environment variables set in the Docker containers:

```mermaid
graph LR
    subgraph "CUDA Backend Variables"
        CUDA_VISIBLE["CUDA_VISIBLE_DEVICES"]
        TORCH_ARCH["TORCH_CUDA_ARCH_LIST"]
        EXLLAMA["EXLLAMA_NO_FLASH_ATTN"]
    end
    
    subgraph "ROCm Backend Variables"
        ROCM_DEVICE["ROCR_VISIBLE_DEVICES"]
        ROCM_FA["ROCM_USE_FLASH_ATTN_V2_TRITON"]
        ROCM_PA["ROCM_USE_CUSTOM_PAGED_ATTN"]
        PYTORCH_TUNE["PYTORCH_TUNABLEOP_ENABLED"]
        HIP_FORCE["HIP_FORCE_DEV_KERNARG"]
    end
    
    subgraph "Intel Backend Variables"
        CCL_ZE["CCL_ZE_IPC_EXCHANGE"]
        TORCH_LLM["TORCH_LLM_ALLREDUCE"]
        CCL_TOPO["CCL_TOPO_FABRIC_VERTEX_CONNECTION_CHECK"]
    end
    
    subgraph "Common Variables"
        ATTENTION["ATTENTION"]
        PREFIX_CACHE["PREFIX_CACHING"]
        PREFILL_CHUNK["PREFILL_CHUNKING"]
        CUDA_GRAPHS["CUDA_GRAPHS"]
    end
```

**Sources:** [Dockerfile:147-216](), [Dockerfile_amd:242-306](), [Dockerfile_intel:93-119](), [Dockerfile_intel:192-197]()

### Build Matrix Strategy

The CI/CD system builds all backend variants in parallel using a matrix strategy:

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        Trigger["Workflow Trigger<br/>ci_build.yaml"]
        Matrix["Matrix Strategy<br/>7 Hardware Platforms"]
    end
    
    subgraph "Build Jobs"
        CudaBuild["cuda build<br/>Dockerfile"]
        TrtllmBuild["cuda-trtllm build<br/>Dockerfile_trtllm"]
        RocmBuild["rocm build<br/>Dockerfile_amd"]
        IntelXpuBuild["intel-xpu build<br/>Dockerfile_intel<br/>PLATFORM=xpu"]
        IntelCpuBuild["intel-cpu build<br/>Dockerfile_intel<br/>PLATFORM=cpu"]
        NeuronBuild["neuron build<br/>Dockerfile.neuron"]
        GaudiBuild["gaudi build<br/>Dockerfile_gaudi"]
    end
    
    subgraph "Build Outputs"
        DockerRegistry["Docker Registries<br/>ghcr.io/huggingface/text-generation-inference:*"]
    end
    
    subgraph "Integration Tests"
        TestRunner["pytest integration-tests/<br/>--neuron or --gaudi flags"]
    end
    
    Trigger --> Matrix
    Matrix --> CudaBuild
    Matrix --> TrtllmBuild
    Matrix --> RocmBuild
    Matrix --> IntelXpuBuild
    Matrix --> IntelCpuBuild
    Matrix --> NeuronBuild
    Matrix --> GaudiBuild
    
    CudaBuild --> DockerRegistry
    TrtllmBuild --> DockerRegistry
    RocmBuild --> DockerRegistry
    IntelXpuBuild --> DockerRegistry
    IntelCpuBuild --> DockerRegistry
    NeuronBuild --> DockerRegistry
    GaudiBuild --> DockerRegistry
    
    DockerRegistry --> TestRunner
```

**Sources:** [.github/workflows/ci_build.yaml:36-52](), [.github/workflows/build.yaml:21-52]()

## Supported Backends

### CUDA Backend (Nvidia GPUs)

The default and most feature-complete backend, optimized for Nvidia GPUs with CUDA 12.2+.

**Key Features:**
- Flash Attention v1 and v2
- Paged Attention
- FP8/INT8 quantization (GPTQ, AWQ, bitsandbytes, EETQ, Marlin)
- CUDA Graphs for reduced kernel launch overhead
- NCCL for multi-GPU tensor parallelism
- Custom kernels for specific operations (RoPE, LayerNorm, etc.)

**Kernel Build Stages:**

```mermaid
graph LR
    BaseImage["pytorch-install stage<br/>PyTorch 2.7 + CUDA 12.4"]
    
    FlashAtt["flash-att-builder<br/>[server/Makefile-flash-att]"]
    FlashAttV2["flash-att-v2-builder<br/>[server/Makefile-flash-att-v2]"]
    Exllama["exllama-kernels-builder<br/>[server/exllama_kernels/]"]
    ExllamaV2["exllamav2-kernels-builder<br/>[server/Makefile-exllamav2]"]
    AWQ["awq-kernels-builder<br/>[server/Makefile-awq]"]
    Custom["custom-kernels-builder<br/>[server/custom_kernels/]"]
    Mamba["mamba-builder<br/>[server/Makefile-selective-scan]"]
    Flashinfer["flashinfer-builder<br/>[server/Makefile-flashinfer]"]
    
    BaseImage --> FlashAtt
    BaseImage --> FlashAttV2
    BaseImage --> Exllama
    BaseImage --> ExllamaV2
    BaseImage --> AWQ
    BaseImage --> Custom
    BaseImage --> Mamba
    BaseImage --> Flashinfer
    
    FlashAtt --> FinalImage["Final CUDA Image"]
    FlashAttV2 --> FinalImage
    Exllama --> FinalImage
    ExllamaV2 --> FinalImage
    AWQ --> FinalImage
    Custom --> FinalImage
    Mamba --> FinalImage
    Flashinfer --> FinalImage
```

**Environment Variables:**
- `TORCH_CUDA_ARCH_LIST="8.0;8.6;9.0+PTX"` - Target GPU architectures
- `EXLLAMA_NO_FLASH_ATTN=1` - Disable flash attention in exllama
- `MAX_JOBS=8` - Parallel compilation jobs

**Sources:** [Dockerfile:1-251](), [Dockerfile:73-142](), [server/Makefile:1-51]()

### ROCm Backend (AMD GPUs)

Supports AMD Instinct MI210, MI250, and MI300 GPUs using the ROCm platform.

**Key Features:**
- Flash Attention (Composable Kernel or Triton implementation)
- Custom Paged Attention kernel
- TunableOp for GEMM optimization
- ROCm-specific quantization kernels

**Backend-Specific Optimizations:**

```mermaid
graph TB
    subgraph "ROCm Kernel Builds"
        HipBLASLt["build_hipblaslt stage<br/>hipBLASLt library<br/>HIPBLASLT_BRANCH=4d40e36"]
        RCCL["build_rccl stage<br/>RCCL collective ops<br/>RCCL_BRANCH=648a58d"]
        Triton["build_triton stage<br/>Triton compiler<br/>TRITON_BRANCH=e5be006"]
        PyTorch["build_pytorch stage<br/>PyTorch + ROCm<br/>PYTORCH_BRANCH=3a585126"]
        FlashAttn["Flash Attention<br/>FA_BRANCH=b7d29fb"]
        Aiter["aiter library<br/>AITER_BRANCH=21d47a9"]
    end
    
    subgraph "Custom Kernels"
        VllmROCm["vllm-builder<br/>[server/Makefile-vllm]<br/>ROCm-specific vLLM"]
        MarlinROCm["marlin-kernels<br/>v0.3.6<br/>VLLM_TARGET_DEVICE=rocm"]
        MoeROCm["moe-kernels<br/>v0.8.2<br/>VLLM_TARGET_DEVICE=rocm"]
    end
    
    subgraph "Environment Configuration"
        FlashMode["ROCM_USE_FLASH_ATTN_V2_TRITON=0<br/>Use CK instead of Triton"]
        PagedMode["ROCM_USE_CUSTOM_PAGED_ATTN=1<br/>Custom paged attention"]
        TunableOp["PYTORCH_TUNABLEOP_ENABLED=1<br/>GEMM kernel selection"]
        SkinnyGemm["ROCM_USE_SKINNY_GEMM=1<br/>Optimized GEMM shapes"]
    end
```

**Configuration Variables:**
- `ROCM_USE_FLASH_ATTN_V2_TRITON=0` - Use Composable Kernel (default)
- `ROCM_USE_CUSTOM_PAGED_ATTN=1` - Enable custom paged attention
- `PYTORCH_TUNABLEOP_ENABLED=1` - Enable TunableOp warmup
- `PYTORCH_ROCM_ARCH="gfx90a;gfx942"` - Target GPU architectures
- `HIP_FORCE_DEV_KERNARG=1` - ROCm execution optimization

**Sources:** [Dockerfile_amd:1-315](), [Dockerfile_amd:44-66](), [Dockerfile_amd:97-230](), [docs/source/installation_amd.md:1-45]()

### Intel XPU Backend (Intel GPUs)

Supports Intel Data Center GPUs (Max1100, Max1550) using Intel Extension for PyTorch (IPEX).

**Key Features:**
- Flash Decoding attention via IPEX
- OneDNN optimizations
- Prefix caching and prefill chunking

**Build Process:**

```mermaid
graph LR
    BaseOneAPI["intel/oneapi-basekit:2025.1.3-0<br/>OneAPI Tools"]
    
    Mambaforge["Mambaforge Install<br/>Python 3.11.10"]
    
    LibSSL["libssl.so.1.1 Install<br/>Ubuntu 22.04 compatibility"]
    
    IntelRepos["Intel Repository Setup<br/>intel-graphics.key<br/>oneAPI repos"]
    
    XPUTools["XPU Tools Install<br/>xpu-smi, ocloc, libnl-genl"]
    
    PyTorchXPU["PyTorch XPU Install<br/>torch==2.8.0<br/>--index-url pytorch.org/whl/xpu"]
    
    IPEX["IPEX Install<br/>intel_extension_for_pytorch<br/>2.8.10+xpu"]
    
    BaseOneAPI --> Mambaforge
    Mambaforge --> LibSSL
    LibSSL --> IntelRepos
    IntelRepos --> XPUTools
    XPUTools --> PyTorchXPU
    PyTorchXPU --> IPEX
```

**Environment Variables:**
- `CCL_ZE_IPC_EXCHANGE=sockets` - Collective communication method
- `TORCH_LLM_ALLREDUCE=1` - Enable all-reduce optimization
- `CCL_TOPO_FABRIC_VERTEX_CONNECTION_CHECK=0` - Disable topology check
- `TORCH_DEVICE_BACKEND_AUTOLOAD=0` - Disable auto-loading
- `ATTENTION=flashdecoding-ipex` - Use IPEX flash decoding

**Sources:** [Dockerfile_intel:1-120](), [Dockerfile_intel:48-120](), [docs/source/installation_intel.md:1-18]()

### Intel CPU Backend

Optimized inference on Intel CPUs using IPEX and OneDNN.

**Key Features:**
- OneDNN primitive operations
- MKL (Math Kernel Library) optimizations
- tcmalloc memory allocator
- OneCCL for multi-socket communication

**Build Configuration:**

```mermaid
graph TB
    UbuntuBase["ubuntu:22.04"]
    
    Compilers["g++-12, gcc-12, cmake<br/>libnuma-dev"]
    
    Mambaforge["Mambaforge<br/>Python 3.11.10"]
    
    CondaTools["conda install<br/>gperftools, mkl"]
    
    PyTorchCPU["PyTorch CPU<br/>torch==2.7.0<br/>--index-url pytorch.org/whl/cpu"]
    
    TritonLibnuma["triton==3.2.0<br/>py-libnuma"]
    
    IPEXCPU["IPEX CPU<br/>intel_extension_for_pytorch<br/>2.7.0+cpu"]
    
    OneCCL["oneccl_bind_pt<br/>2.7.0+cpu"]
    
    UbuntuBase --> Compilers
    Compilers --> Mambaforge
    Mambaforge --> CondaTools
    CondaTools --> PyTorchCPU
    PyTorchCPU --> TritonLibnuma
    TritonLibnuma --> IPEXCPU
    IPEXCPU --> OneCCL
```

**Environment Variables:**
- `LD_PRELOAD=/opt/conda/lib/libtcmalloc.so` - Memory allocator
- `CCL_ROOT=/opt/conda/lib/python3.11/site-packages/oneccl_bindings_for_pytorch`
- `ATTENTION=flashdecoding-ipex`
- `PREFIX_CACHING=1`
- `PREFILL_CHUNKING=1`
- `CUDA_GRAPHS=0` - Disabled for CPU

**Sources:** [Dockerfile_intel:130-214](), [Dockerfile_intel:181-197](), [docs/source/installation_intel.md:19-36]()

### Gaudi Backend (Intel Gaudi Accelerators)

Specialized backend for Intel Gaudi AI accelerators with HPU-specific optimizations.

**Key Features:**
- HPU Graphs for kernel fusion
- Exponential bucketing for sequence lengths
- HPU-specific paged attention
- Custom collective operations

**Integration:**
- Backend code in separate directory: `backends/gaudi/`
- Specialized Docker image: `Dockerfile_gaudi`
- Test fixtures: `integration-tests/fixtures/gaudi/service.py`

**Configuration:**
- Requires `--gaudi` flag in integration tests
- Custom environment setup for HPU devices
- Test subset via `--gaudi-all-models` flag

**Sources:** [integration-tests/conftest.py:76-84](), [integration-tests/conftest.py:101-114](), [.github/workflows/build.yaml:127-136]()

### Neuron Backend (AWS Inferentia/Trainium)

Backend for AWS Neuron SDK on Inferentia and Trainium chips.

**Key Features:**
- Model pre-compilation to Neuron format
- Export models script for compilation
- Specialized test fixtures

**Pre-compilation Workflow:**

```mermaid
graph LR
    HubModel["Hugging Face Hub Model<br/>Original Model"]
    
    ExportScript["export_models.py<br/>[integration-tests/fixtures/neuron/]<br/>Compilation script"]
    
    NeuronModel["Neuron-compiled Model<br/>Optimized for Inferentia"]
    
    TestFixture["tgi_service fixture<br/>[integration-tests/neuron/test_implicit_env.py]<br/>hub/hub-neuron/local-neuron"]
    
    TGIService["TGI Service<br/>--neuron flag"]
    
    HubModel --> ExportScript
    ExportScript --> NeuronModel
    NeuronModel --> TestFixture
    TestFixture --> TGIService
```

**Test Configuration:**
- Environment variables: `MAX_BATCH_SIZE`, `MAX_INPUT_TOKENS`, `MAX_TOTAL_TOKENS`, `HF_NUM_CORES`, `HF_AUTO_CAST_TYPE`
- Model deployment options: hub original, hub pre-exported, local path
- Integration test flag: `--neuron`

**Sources:** [integration-tests/conftest.py:68-84](), [integration-tests/conftest.py:116-131](), [integration-tests/neuron/test_implicit_env.py:1-65](), [.github/workflows/build.yaml:250-278]()

### TensorRT-LLM Backend

High-performance backend leveraging Nvidia's TensorRT-LLM library.

**Key Features:**
- Model-specific compilation for GPU architecture
- Custom optimized kernels
- Advanced quantization support
- Requires compilation step per model/GPU combination

**Build System:**
- Dockerfile: `Dockerfile_trtllm`
- Backend directory: `backends/trtllm/`
- Version extraction: `grep -oP '([a-z,0-9]{40})' backends/trtllm/cmake/trtllm.cmake`
- Build type selection: `release` for tags, `dev` with `ci-runtime` target otherwise

**Sources:** [.github/workflows/build.yaml:51-54](), [.github/workflows/build.yaml:69-83](), [Cargo.toml:7]()

### llama.cpp Backend

Universal CPU/GPU backend using llama.cpp inference engine.

**Key Features:**
- CPU-optimized inference
- Wide model compatibility
- No GPU required
- Portable deployment

**Integration:**
- Backend directory: `backends/llamacpp/`
- Rust workspace member
- Universal fallback option

**Sources:** [Cargo.toml:8](), [docs/source/multi_backend_support.md:14-15]()

## Backend-Specific Optimizations

### Attention Mechanisms by Backend

```mermaid
graph TB
    subgraph "CUDA Optimizations"
        CudaFA1["Flash Attention v1<br/>[flash-att-builder]"]
        CudaFA2["Flash Attention v2<br/>[flash-att-v2-builder]"]
        CudaPA["Paged Attention<br/>vLLM integration"]
        CudaFI["Flashinfer<br/>[flashinfer-builder]"]
    end
    
    subgraph "ROCm Optimizations"
        RocmCK["Flash Attention CK<br/>Composable Kernel"]
        RocmTriton["Flash Attention Triton<br/>Optional via env var"]
        RocmCustomPA["Custom Paged Attention<br/>ROCM_USE_CUSTOM_PAGED_ATTN"]
    end
    
    subgraph "Intel Optimizations"
        IntelFlashDec["Flash Decoding IPEX<br/>ATTENTION=flashdecoding-ipex"]
        IntelOneDNN["OneDNN Primitives<br/>MKL backend"]
    end
    
    subgraph "Common Features"
        PrefixCache["Prefix Caching<br/>PREFIX_CACHING=1"]
        PrefillChunk["Prefill Chunking<br/>PREFILL_CHUNKING=1"]
    end
```

**Sources:** [Dockerfile:82-142](), [Dockerfile_amd:199-230](), [Dockerfile_intel:217-219]()

### Quantization Support Matrix

| Quantization | CUDA | ROCm | Intel XPU | Intel CPU | Gaudi | Neuron |
|--------------|------|------|-----------|-----------|-------|--------|
| GPTQ | ✓ | ✓ | ✗ | ✗ | ? | ✗ |
| AWQ | ✓ | ✗ | ✗ | ✗ | ? | ✗ |
| bitsandbytes | ✓ | ✓ | ✗ | ✗ | ? | ✗ |
| EETQ | ✓ | ✓ | ✗ | ✗ | ? | ✗ |
| FP8 | ✓ | ✓ | ✗ | ✗ | ? | ✗ |
| Marlin | ✓ | ✓ | ✗ | ✗ | ? | ✗ |
| EXL2 | ✓ | ✓ | ✗ | ✗ | ? | ✗ |

**Sources:** [README.md:48-54](), [docs/source/installation_amd.md:42-44](), [docs/source/conceptual/quantization.md:1-72]()

## Build System Integration

### Multi-Stage Docker Build Pattern

All backends follow a similar multi-stage build pattern:

```mermaid
graph TB
    subgraph "Stage 1: Rust Build"
        Chef["cargo-chef<br/>Dependency caching"]
        Planner["planner stage<br/>recipe.json generation"]
        Builder["builder stage<br/>Release compilation"]
    end
    
    subgraph "Stage 2: Python Environment"
        PyBase["Base Python Stage<br/>PyTorch + dependencies"]
        KernelBuilders["Kernel Builder Stages<br/>Platform-specific"]
    end
    
    subgraph "Stage 3: Assembly"
        ServerInstall["Server Install<br/>[server/text_generation_server]<br/>uv sync"]
        KernelCopy["Copy Kernel Artifacts<br/>--from=kernel-builders"]
        BinaryCopy["Copy Rust Binaries<br/>text-generation-*"]
    end
    
    subgraph "Final Stage"
        Entrypoint["Entrypoint Setup<br/>tgi-entrypoint.sh"]
        EnvVars["Environment Variables<br/>Backend-specific"]
    end
    
    Chef --> Planner
    Planner --> Builder
    
    PyBase --> KernelBuilders
    
    Builder --> BinaryCopy
    KernelBuilders --> KernelCopy
    PyBase --> ServerInstall
    
    BinaryCopy --> Entrypoint
    KernelCopy --> Entrypoint
    ServerInstall --> Entrypoint
    Entrypoint --> EnvVars
```

**Common Rust Binaries:**
- `text-generation-launcher` - [launcher/src/main.rs]()
- `text-generation-router` - [backends/v3/src]()
- `text-generation-benchmark` - [benchmark/src]()

**Sources:** [Dockerfile:1-251](), [Dockerfile_amd:1-315](), [Dockerfile_intel:1-223]()

### CI/CD Matrix Build

The build workflow constructs all backends in parallel:

```mermaid
graph TB
    PushTrigger["GitHub Push/Tag/PR<br/>ci_build.yaml"]
    
    MatrixDef["Matrix Definition<br/>hardware: [cuda, cuda-trtllm, rocm,<br/>intel-xpu, intel-cpu, neuron, gaudi]"]
    
    subgraph "Per-Backend Jobs"
        HWVars["Construct Hardware Variables<br/>dockerfile, label_extension,<br/>docker_devices, runs_on, platform"]
        DockerBuild["Docker Build & Push<br/>--platform linux/amd64<br/>AWS S3 cache"]
        IntTests["Integration Tests<br/>pytest integration-tests/<br/>--release flag conditional"]
    end
    
    Registries["Push to Registries<br/>ghcr.io, docker.io<br/>registry.internal.huggingface.tech"]
    
    PushTrigger --> MatrixDef
    MatrixDef --> HWVars
    HWVars --> DockerBuild
    DockerBuild --> Registries
    DockerBuild --> IntTests
```

**Build Variables per Hardware:**
- `dockerfile` - Dockerfile name
- `label_extension` - Docker tag suffix (e.g., `-rocm`, `-intel-xpu`)
- `docker_devices` - Device mount points (e.g., `/dev/kfd`, `/dev/dri`)
- `docker_volume` - Cache volume mount
- `runs_on` - GitHub runner label
- `platform` - Backend platform identifier
- `extra_pytest` - Additional pytest flags

**Sources:** [.github/workflows/ci_build.yaml:35-52](), [.github/workflows/build.yaml:55-152](), [.github/workflows/build.yaml:212-235]()

## Testing Infrastructure

### Backend-Specific Test Fixtures

The test infrastructure provides backend-specific fixtures:

```mermaid
graph TB
    subgraph "pytest Configuration"
        AddOptions["pytest_addoption<br/>[conftest.py:68-84]<br/>--release, --neuron, --gaudi"]
        Configure["pytest_configure<br/>Register markers"]
        ModifyItems["pytest_collection_modifyitems<br/>Skip logic per backend"]
    end
    
    subgraph "Service Fixtures"
        NeuronService["neuron_launcher fixture<br/>[fixtures/neuron/service.py]"]
        GaudiService["gaudi_launcher fixture<br/>[fixtures/gaudi/service.py]"]
        GenericLauncher["launcher fixture<br/>[conftest.py:463-587]<br/>local_launcher context manager"]
    end
    
    subgraph "Test Execution"
        NeuronTests["Neuron Tests<br/>integration-tests/neuron/<br/>@pytest.mark.neuron"]
        GaudiTests["Gaudi Tests<br/>@pytest.mark.gaudi"]
        StandardTests["Standard Tests<br/>All other tests"]
    end
    
    subgraph "Docker Configuration"
        DockerImage["DOCKER_IMAGE env var<br/>Backend-specific image"]
        DockerDevices["DOCKER_DEVICES env var<br/>/dev/kfd, /dev/neuron0, etc."]
        DockerVolume["DOCKER_VOLUME env var<br/>Cache mount point"]
    end
    
    AddOptions --> Configure
    Configure --> ModifyItems
    ModifyItems --> NeuronTests
    ModifyItems --> GaudiTests
    ModifyItems --> StandardTests
    
    NeuronService --> NeuronTests
    GaudiService --> GaudiTests
    GenericLauncher --> StandardTests
    
    DockerImage --> GenericLauncher
    DockerDevices --> GenericLauncher
    DockerVolume --> GenericLauncher
```

**Environment Variables:**
- `DOCKER_IMAGE` - Backend-specific image from build matrix
- `DOCKER_DEVICES` - Hardware device mounts
- `DOCKER_VOLUME` - Volume for model cache
- `HF_TOKEN` - Hugging Face authentication

**Test Markers:**
- `@pytest.mark.neuron` - Neuron backend tests
- `@pytest.mark.gaudi` - Gaudi backend tests
- `@pytest.mark.release` - Long-running release tests

**Sources:** [integration-tests/conftest.py:1-587](), [integration-tests/conftest.py:68-136](), [integration-tests/conftest.py:463-587](), [.github/workflows/build.yaml:279-310]()

### Backend Test Execution Flow

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant Build as build-and-push Job
    participant Docker as Docker Registry
    participant Test as integration_tests Job
    participant Neuron as precompile_neuron_models Job
    
    GHA->>Build: Trigger for hardware backend
    Build->>Build: Construct hardware variables
    Build->>Build: docker build with platform args
    Build->>Docker: Push image with label_extension
    Build->>Test: Output docker_image, docker_devices
    
    alt Neuron Backend
        Build->>Neuron: Trigger if label_extension == '-neuron'
        Neuron->>Docker: Pull docker_image
        Neuron->>Neuron: python export_models.py
        Neuron->>Neuron: Pre-compile models to neuron format
        Neuron->>Test: Signal completion
    end
    
    Test->>Docker: Pull docker_image
    Test->>Test: Set DOCKER_IMAGE, DOCKER_DEVICES, DOCKER_VOLUME
    Test->>Test: pytest integration-tests ${PYTEST_FLAGS} ${EXTRA_PYTEST}
    Test->>Test: Backend-specific test skipping
```

**Test Skip Logic:**
- If `--neuron` not provided, skip tests marked with `@pytest.mark.neuron`
- If `--gaudi` not provided, skip tests marked with `@pytest.mark.gaudi`
- If `--gaudi` provided, skip tests NOT marked with `@pytest.mark.gaudi`
- If `--release` not provided, skip tests marked with `@pytest.mark.release`

**Sources:** [.github/workflows/build.yaml:250-310](), [integration-tests/conftest.py:86-136]()

## Backend Deployment Examples

### CUDA Deployment
```bash
docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:3.3.5 \
    --model-id $model
```

### ROCm Deployment
```bash
docker run --device=/dev/kfd --device=/dev/dri --shm-size 1g \
    -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:3.3.5-rocm \
    --model-id $model
```

### Intel XPU Deployment
```bash
docker run --privileged --device=/dev/dri --shm-size 1g \
    -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:3.3.5-intel-xpu \
    --model-id $model --cuda-graphs 0
```

### Intel CPU Deployment
```bash
docker run --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:3.3.5-intel-cpu \
    --model-id $model --cuda-graphs 0
```

**Sources:** [README.md:81-88](), [README.md:124](), [docs/source/quicktour.md:7-28](), [docs/source/installation_amd.md:6-16](), [docs/source/installation_intel.md:6-34]()

---

