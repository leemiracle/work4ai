<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/text-generation-inference · page 6 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [docs/source/basic_tutorials/gated_model_access.md](docs/source/basic_tutorials/gated_model_access.md)
- [docs/source/conceptual/quantization.md](docs/source/conceptual/quantization.md)
- [docs/source/installation_amd.md](docs/source/installation_amd.md)
- [docs/source/installation_intel.md](docs/source/installation_intel.md)
- [docs/source/installation_nvidia.md](docs/source/installation_nvidia.md)
- [docs/source/quicktour.md](docs/source/quicktour.md)
- [docs/source/reference/api_reference.md](docs/source/reference/api_reference.md)
- [integration-tests/conftest.py](integration-tests/conftest.py)
- [rust-toolchain.toml](rust-toolchain.toml)
- [server/Makefile](server/Makefile)

</details>



This page covers how to deploy Text Generation Inference (TGI) in production environments using Docker containers and direct installation methods. It documents the deployment architectures, configuration options, hardware-specific considerations, and the container build system.

For information about building TGI from source for development purposes, see [Development and Testing](#7). For details about the underlying system architecture and how components interact at runtime, see [System Architecture](#2).

---

## Deployment Overview

```mermaid
graph TB
    subgraph "Deployment Methods"
        Docker["Docker Container<br/>(Recommended)"]
        Direct["Direct Installation<br/>(Advanced)"]
    end
    
    subgraph "Container Registries"
        GHCR["ghcr.io/huggingface/<br/>text-generation-inference"]
        DockerHub["docker.io/huggingface/<br/>text-generation-inference"]
        Internal["registry.internal.huggingface.tech"]
    end
    
    subgraph "Hardware Platforms"
        CUDA["CUDA<br/>ghcr.io/.../tgi:VERSION"]
        ROCm["ROCm<br/>ghcr.io/.../tgi:VERSION-rocm"]
        IntelXPU["Intel XPU<br/>ghcr.io/.../tgi:VERSION-intel-xpu"]
        IntelCPU["Intel CPU<br/>ghcr.io/.../tgi:VERSION-intel-cpu"]
        Gaudi["Gaudi<br/>ghcr.io/.../tgi:VERSION-gaudi"]
        Neuron["Neuron<br/>ghcr.io/.../tgi:VERSION-neuron"]
        TRTLLM["TensorRT-LLM<br/>ghcr.io/.../tgi:VERSION-trtllm"]
    end
    
    Docker --> GHCR
    Docker --> DockerHub
    GHCR --> CUDA
    GHCR --> ROCm
    GHCR --> IntelXPU
    GHCR --> IntelCPU
    GHCR --> Gaudi
    GHCR --> Neuron
    GHCR --> TRTLLM
    
    style Docker fill:#e1f5ff
```

TGI is primarily deployed using official Docker images that are pre-built for specific hardware platforms. Each platform variant is optimized with hardware-specific kernels and dependencies. The recommended deployment pattern uses Docker with GPU device passthrough and volume mounting for model weights.

**Sources:** [README.md:75-156](), [.github/workflows/build.yaml:56-135]()

---

## Docker Deployment Architecture

```mermaid
graph TB
    subgraph "Host System"
        CLI["docker run command"]
        Volumes["Volume Mounts<br/>$PWD/data -> /data"]
        Devices["GPU Devices<br/>--gpus all / --device"]
        Network["Network<br/>-p 8080:80"]
        EnvVars["Environment Variables<br/>HF_TOKEN, HF_HOME"]
    end
    
    subgraph "Container: text-generation-inference:TAG"
        Entrypoint["tgi-entrypoint.sh<br/>or sagemaker-entrypoint.sh"]
        Launcher["text-generation-launcher<br/>/usr/local/bin"]
        Router["text-generation-router<br/>/usr/local/bin"]
        Server["text-generation-server<br/>Python venv at /usr/src/.venv"]
        ModelData["/data<br/>Model weights cache"]
    end
    
    subgraph "Runtime Flow"
        Start["Container Start"] --> Entrypoint
        Entrypoint --> Launcher
        Launcher -->|Spawns| Router
        Launcher -->|Spawns| Server
    end
    
    CLI --> Volumes
    CLI --> Devices
    CLI --> Network
    CLI --> EnvVars
    
    Volumes --> ModelData
    Devices --> Server
    EnvVars --> Launcher
    
    style Launcher fill:#e1f5ff
```

The Docker container packages all three TGI components (`text-generation-launcher`, `text-generation-router`, `text-generation-server`) along with their dependencies. The launcher is the container's entrypoint and orchestrates the startup of the router and server processes.

**Sources:** [Dockerfile:218-250](), [README.md:82-88](), [tgi-entrypoint.sh]()

---

## Basic Docker Deployment Commands

### CUDA/Nvidia GPUs

```bash
model=teknium/OpenHermes-2.5-Mistral-7B
volume=$PWD/data

docker run --gpus all --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:3.3.5 \
    --model-id $model
```

The `--gpus all` flag enables GPU access, `--shm-size 1g` allocates shared memory for NCCL communication in tensor parallelism, and `-v $volume:/data` mounts a persistent volume for caching model weights.

**Sources:** [README.md:82-88](), [docs/source/installation_nvidia.md:9-16]()

### ROCm/AMD GPUs

```bash
docker run --device=/dev/kfd --device=/dev/dri --group-add video \
    --shm-size 1g -p 8080:80 -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:3.3.5-rocm \
    --model-id $model
```

AMD GPUs require `/dev/kfd` and `/dev/dri` device access instead of `--gpus`. The `--group-add video` grants permission to access GPU devices.

**Sources:** [README.md:124](), [docs/source/installation_amd.md:6-16]()

### Intel XPU

```bash
docker run --rm --privileged --cap-add=sys_nice \
    --device=/dev/dri --ipc=host --shm-size 1g --net host \
    -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:3.3.5-intel-xpu \
    --model-id $model --cuda-graphs 0
```

Intel XPU deployment requires `/dev/dri` device access and `--ipc=host` for shared memory. CUDA graphs must be disabled (`--cuda-graphs 0`).

**Sources:** [docs/source/installation_intel.md:8-17]()

### Intel CPU

```bash
docker run --rm --privileged --cap-add=sys_nice \
    --ipc=host --shm-size 1g --net host -v $volume:/data \
    ghcr.io/huggingface/text-generation-inference:3.3.5-intel-cpu \
    --model-id $model --cuda-graphs 0
```

CPU deployment uses the same flags as XPU but without GPU device requirements.

**Sources:** [docs/source/installation_intel.md:25-34]()

---

## Configuration Options

### Environment Variables

| Variable | Purpose | Default | Example |
|----------|---------|---------|---------|
| `HF_TOKEN` | Hugging Face Hub authentication token for gated/private models | None | `hf_xxxxx` |
| `HF_HOME` | Cache directory for model weights | `/data` | `/data` |
| `HF_HUB_ENABLE_HF_TRANSFER` | Enable faster downloads using hf_transfer | `1` | `1` |
| `PORT` | HTTP server port inside container | `80` | `80` |
| `NCCL_SHM_DISABLE` | Disable NCCL shared memory (may impact performance) | `0` | `1` |
| `CUDA_GRAPHS` | Enable CUDA graphs optimization | `1` | `0` |
| `ATTENTION` | Attention implementation | Auto-detected | `flashdecoding`, `paged` |
| `PREFIX_CACHING` | Enable prefix caching | `1` | `0` |

**Sources:** [Dockerfile:147-149](), [README.md:138-156](), [Dockerfile_intel:217-220]()

### Launcher CLI Flags

The `text-generation-launcher` binary accepts numerous configuration flags. To view all options:

```bash
docker run ghcr.io/huggingface/text-generation-inference:3.3.5 --help
```

Key flags include:

| Flag | Description |
|------|-------------|
| `--model-id` | Hugging Face Hub model ID or local path |
| `--num-shard` | Number of tensor parallel shards |
| `--quantize` | Quantization method: `bitsandbytes`, `gptq`, `awq`, `eetq`, `fp8` |
| `--max-batch-prefill-tokens` | Maximum tokens for prefill batching |
| `--max-total-tokens` | Maximum sequence length |
| `--max-input-length` | Maximum input prompt length |
| `--dtype` | Data type: `float16`, `bfloat16` |
| `--trust-remote-code` | Allow remote code execution |
| `--disable-custom-kernels` | Disable custom CUDA kernels (for CPU) |
| `--otlp-endpoint` | OpenTelemetry collector endpoint |

**Sources:** [README.md:126-129](), [launcher/src/main.rs]()

---

## Production Deployment Considerations

### Shared Memory Configuration

```yaml
# Kubernetes Example
volumes:
  - name: shm
    emptyDir:
      medium: Memory
      sizeLimit: 1Gi

volumeMounts:
  - name: shm
    mountPath: /dev/shm
```

NCCL (NVIDIA Collective Communications Library) requires shared memory for efficient multi-GPU communication. The default Docker shared memory (`64MB`) is insufficient for tensor parallelism. Allocate at least `1GB` using `--shm-size 1g` or mount a memory-backed volume in Kubernetes.

**Sources:** [README.md:158-182]()

### Volume Mounting Strategy

```bash
# Persistent volume for model cache
volume=$PWD/data
docker run -v $volume:/data ...

# Read-only model weights (optional)
docker run -v /path/to/local/model:/models:ro \
    --model-id /models ...
```

Mounting a persistent volume at `/data` prevents re-downloading model weights on each container restart. For models stored locally, mount them read-only and specify the local path with `--model-id`.

**Sources:** [README.md:84](), [integration-tests/conftest.py:64]()

### Authentication for Gated Models

```bash
export HF_TOKEN=hf_xxxxx

docker run --shm-size 1g -e HF_TOKEN=$token -p 8080:80 \
    -v $volume:/data ghcr.io/huggingface/text-generation-inference:3.3.5 \
    --model-id meta-llama/Meta-Llama-3.1-8B-Instruct
```

Gated models (e.g., Llama) require a Hugging Face Hub token with read access. Generate a token at https://huggingface.co/settings/tokens and pass it via the `HF_TOKEN` environment variable.

**Sources:** [README.md:136-156](), [docs/source/basic_tutorials/gated_model_access.md:6-24]()

### Distributed Tracing

```bash
docker run --otlp-endpoint http://collector:4317 \
    --otlp-service-name tgi-production ...
```

TGI instruments requests with OpenTelemetry for distributed tracing. Configure the OTLP collector endpoint and service name for production monitoring.

**Sources:** [README.md:184-188]()

---

## Container Build System

### Multi-Stage Build Architecture

```mermaid
graph TB
    subgraph "Stage 1: Rust Builder"
        Chef["lukemathwalker/cargo-chef<br/>Dependency caching"]
        Planner["Planner Stage<br/>cargo chef prepare"]
        Builder["Builder Stage<br/>cargo build --release-opt"]
        RustBinaries["Rust Binaries:<br/>text-generation-launcher<br/>text-generation-router<br/>text-generation-benchmark"]
    end
    
    subgraph "Stage 2: PyTorch Install"
        PyTorchBase["nvidia/cuda:12.4.1-devel-ubuntu22.04"]
        UVInstall["Install uv package manager"]
        TorchInstall["torch==2.7<br/>torchvision"]
    end
    
    subgraph "Stage 3: Kernel Builders"
        FlashAttn["flash-att-builder<br/>Flash Attention v1"]
        FlashAttnV2["flash-att-v2-builder<br/>Flash Attention v2"]
        ExllamaKernels["exllama-kernels-builder"]
        ExllamaV2Kernels["exllamav2-kernels-builder"]
        AWQKernels["awq-kernels-builder"]
        CustomKernels["custom-kernels-builder"]
        MambaKernels["mamba-builder"]
        FlashInfer["flashinfer-builder"]
    end
    
    subgraph "Stage 4: Final Image"
        BaseImage["nvidia/cuda:12.4.0-base-ubuntu22.04"]
        ServerInstall["Install text-generation-server<br/>uv sync --extra gen --extra bnb"]
        CopyKernels["Copy all compiled kernels"]
        CopyBinaries["Copy Rust binaries"]
        Entrypoint["ENTRYPOINT /tgi-entrypoint.sh"]
    end
    
    Chef --> Planner
    Planner --> Builder
    Builder --> RustBinaries
    
    PyTorchBase --> UVInstall
    UVInstall --> TorchInstall
    TorchInstall --> FlashAttn
    TorchInstall --> FlashAttnV2
    TorchInstall --> ExllamaKernels
    TorchInstall --> ExllamaV2Kernels
    TorchInstall --> AWQKernels
    TorchInstall --> CustomKernels
    TorchInstall --> MambaKernels
    TorchInstall --> FlashInfer
    
    TorchInstall --> BaseImage
    RustBinaries --> CopyBinaries
    FlashAttn --> CopyKernels
    FlashAttnV2 --> CopyKernels
    ExllamaKernels --> CopyKernels
    ExllamaV2Kernels --> CopyKernels
    AWQKernels --> CopyKernels
    CustomKernels --> CopyKernels
    MambaKernels --> CopyKernels
    FlashInfer --> CopyKernels
    
    BaseImage --> ServerInstall
    ServerInstall --> CopyKernels
    CopyKernels --> CopyBinaries
    CopyBinaries --> Entrypoint
    
    style Builder fill:#e1f5ff
    style CopyKernels fill:#fff4e1
```

The Dockerfile uses a multi-stage build to minimize the final image size while compiling platform-specific optimizations. The `cargo-chef` pattern caches Rust dependencies to speed up rebuilds.

**Sources:** [Dockerfile:1-250]()

### Build Stages Breakdown

#### Stage 1: Rust Builder (Lines 1-43)

```dockerfile
FROM lukemathwalker/cargo-chef:latest-rust-1.85.1 AS chef
# Planner stage: Generate dependency recipe
FROM chef AS planner
COPY Cargo.toml Cargo.lock rust-toolchain.toml proto benchmark router backends launcher .
RUN cargo chef prepare --recipe-path recipe.json

# Builder stage: Compile Rust binaries
FROM chef AS builder
RUN cargo chef cook --profile release-opt --recipe-path recipe.json
COPY ...
RUN cargo build --profile release-opt --frozen
```

Produces: `text-generation-launcher`, `text-generation-router`, `text-generation-benchmark` at `/usr/src/target/release-opt/`

**Sources:** [Dockerfile:1-43]()

#### Stage 2: PyTorch Installation (Lines 47-70)

```dockerfile
FROM nvidia/cuda:12.4.1-devel-ubuntu22.04 AS pytorch-install
ARG PYTORCH_VERSION=2.7
ARG PYTHON_VERSION=3.11
RUN uv venv --python ${PYTHON_VERSION} && \
    uv pip install torch==${PYTORCH_VERSION} torchvision
```

Installs PyTorch with CUDA support using the `uv` package manager for fast dependency resolution.

**Sources:** [Dockerfile:47-70]()

#### Stage 3: Custom Kernel Builders (Lines 72-142)

Each kernel builder inherits from `pytorch-install` and compiles hardware-specific optimizations:

| Builder | Purpose | Output Location |
|---------|---------|-----------------|
| `flash-att-builder` | Flash Attention v1 | `/usr/src/flash-attention/build/lib.linux-x86_64-cpython-311` |
| `flash-att-v2-builder` | Flash Attention v2 | `/usr/src/.venv/lib/python3.11/site-packages/flash_attn_2_cuda.cpython-311-x86_64-linux-gnu.so` |
| `exllama-kernels-builder` | ExLlama GPTQ kernels | `/usr/src/build/lib.linux-x86_64-cpython-311` |
| `exllamav2-kernels-builder` | ExLlamaV2 kernels | `/usr/src/exllamav2/build/lib.linux-x86_64-cpython-311` |
| `awq-kernels-builder` | AWQ quantization kernels | `/usr/src/llm-awq/awq/kernels/build/lib.linux-x86_64-cpython-311` |
| `custom-kernels-builder` | Custom Transformers kernels | `/usr/src/build/lib.linux-x86_64-cpython-311` |
| `mamba-builder` | Mamba SSM kernels | `/usr/src/mamba/build/lib.linux-x86_64-cpython-311` |
| `flashinfer-builder` | FlashInfer paged attention | `/usr/src/.venv/lib/python3.11/site-packages/flashinfer/` |

**Sources:** [Dockerfile:83-141]()

#### Stage 4: Final Image Assembly (Lines 144-250)

```dockerfile
FROM nvidia/cuda:12.4.0-base-ubuntu22.04 AS base
COPY --from=pytorch-install /usr/src/.venv /usr/src/.venv
COPY proto server server/Makefile .
RUN cd server && \
    uv sync --frozen --extra gen --extra bnb --extra accelerate \
    --extra compressed-tensors --extra quantize --extra peft \
    --extra outlines --extra torch --active

# Copy all kernel artifacts
COPY --from=flash-att-builder /usr/src/flash-attention/build/... /usr/src/.venv/...
COPY --from=flash-att-v2-builder /usr/src/.venv/lib/.../flash_attn_2_cuda.so /usr/src/.venv/...
# ... (other kernels)

# Copy Rust binaries
COPY --from=builder /usr/src/target/release-opt/text-generation-benchmark /usr/local/bin/
COPY --from=builder /usr/src/target/release-opt/text-generation-router /usr/local/bin/
COPY --from=builder /usr/src/target/release-opt/text-generation-launcher /usr/local/bin/

ENTRYPOINT ["/tgi-entrypoint.sh"]
```

The final image is based on a minimal CUDA runtime (not the full development image), copies the Python virtual environment, server code, compiled kernels, and Rust binaries. The entrypoint script launches the full TGI stack.

**Sources:** [Dockerfile:144-250]()

---

## Platform-Specific Build Configurations

### AMD ROCm Dockerfile

```mermaid
graph TB
    subgraph "ROCm Build Stages"
        Base["rocm/dev-ubuntu-22.04:6.3.1-complete"]
        HipBLASLt["build_hipblaslt<br/>Custom ROCm linear algebra library"]
        RCCL["build_rccl<br/>ROCm Collective Communications"]
        Triton["build_triton<br/>ROCm Triton compiler"]
        PyTorch["build_pytorch<br/>PyTorch for ROCm from source<br/>Includes Flash Attention ROCm port"]
        AMDSMI["build_amdsmi<br/>AMD GPU monitoring"]
        VLLMBuilder["vllm-builder<br/>vLLM with ROCm kernels"]
        MarlinKernels["marlin-kernels<br/>Marlin quantization for ROCm"]
        MoEKernels["moe-kernels<br/>Mixture of Experts kernels"]
    end
    
    subgraph "Final ROCm Image"
        FinalBase["final stage"]
        InstallHipBLASLt["Install hipBLASLt .deb"]
        InstallRCCL["Install RCCL .deb"]
        InstallPyTorch["Install PyTorch wheels"]
        InstallServer["Install text-generation-server"]
        InstallKernels["Install vLLM, Marlin, MoE"]
        EnvVars["Environment:<br/>ROCM_USE_FLASH_ATTN_V2_TRITON=0<br/>ROCM_USE_CUSTOM_PAGED_ATTN=1<br/>ATTENTION=paged"]
    end
    
    Base --> HipBLASLt
    Base --> RCCL
    Base --> Triton
    Base --> PyTorch
    Base --> AMDSMI
    Base --> VLLMBuilder
    Base --> MarlinKernels
    Base --> MoEKernels
    
    HipBLASLt --> InstallHipBLASLt
    RCCL --> InstallRCCL
    PyTorch --> InstallPyTorch
    Triton --> FinalBase
    AMDSMI --> FinalBase
    InstallPyTorch --> InstallServer
    InstallServer --> InstallKernels
    VLLMBuilder --> InstallKernels
    MarlinKernels --> InstallKernels
    MoEKernels --> InstallKernels
    InstallKernels --> EnvVars
    
    style PyTorch fill:#e1f5ff
```

The ROCm Dockerfile builds PyTorch from source with AMD GPU support, including a custom Flash Attention implementation. It also builds ROCm-specific versions of hipBLASLt (linear algebra) and RCCL (collective communications).

**Key ROCm Environment Variables:**
- `ROCM_USE_FLASH_ATTN_V2_TRITON=0` - Use Composable Kernel implementation instead of Triton
- `ROCM_USE_CUSTOM_PAGED_ATTN=1` - Enable custom paged attention kernel
- `PYTORCH_ROCM_ARCH=gfx90a;gfx942` - Target MI250/MI300 architectures
- `ATTENTION=paged` - Use paged attention by default

**Sources:** [Dockerfile_amd:44-314](), [docs/source/installation_amd.md:20-37]()

### Intel Dockerfile

```mermaid
graph TB
    subgraph "Intel XPU Path"
        XPUBase["intel/oneapi-basekit:2025.1.3-0-devel"]
        InstallMamba["Install Mambaforge<br/>Python 3.11"]
        InstallPyTorch["torch==2.8.0<br/>torchvision==0.23.0<br/>--index-url pytorch.org/whl/xpu"]
        InstallIPEX["intel_extension_for_pytorch<br/>2.8.10+xpu"]
        SetEnvXPU["Environment:<br/>CCL_ZE_IPC_EXCHANGE=sockets<br/>TORCH_LLM_ALLREDUCE=1"]
    end
    
    subgraph "Intel CPU Path"
        CPUBase["ubuntu:22.04"]
        InstallCompiler["gcc-12, g++-12<br/>cmake, ninja-build"]
        InstallTorchCPU["torch==2.7.0<br/>--index-url pytorch.org/whl/cpu"]
        InstallIPEXCPU["intel_extension_for_pytorch<br/>2.7.0+cpu<br/>oneccl_bind_pt"]
        SetEnvCPU["Environment:<br/>LD_PRELOAD=/opt/conda/lib/libtcmalloc.so<br/>CCL_ROOT=.../oneccl_bindings_for_pytorch"]
    end
    
    subgraph "Common Final Stage"
        InstallServer["Install text-generation-server<br/>uv pip install -e .[accelerate,peft,outlines]"]
        CopyBinaries["Copy Rust binaries"]
        FinalEnv["ATTENTION=flashdecoding-ipex<br/>PREFIX_CACHING=1<br/>PREFILL_CHUNKING=1<br/>CUDA_GRAPHS=0"]
    end
    
    XPUBase --> InstallMamba
    InstallMamba --> InstallPyTorch
    InstallPyTorch --> InstallIPEX
    InstallIPEX --> SetEnvXPU
    SetEnvXPU --> InstallServer
    
    CPUBase --> InstallCompiler
    InstallCompiler --> InstallTorchCPU
    InstallTorchCPU --> InstallIPEXCPU
    InstallIPEXCPU --> SetEnvCPU
    SetEnvCPU --> InstallServer
    
    InstallServer --> CopyBinaries
    CopyBinaries --> FinalEnv
    
    style InstallIPEX fill:#e1f5ff
```

The Intel Dockerfile uses a build argument `PLATFORM` to select between `xpu` (GPU) and `cpu` targets. Intel Extension for PyTorch (IPEX) provides optimized operators for both platforms.

**Key Intel Environment Variables:**
- `ATTENTION=flashdecoding-ipex` - Use IPEX flash decoding attention
- `CCL_ZE_IPC_EXCHANGE=sockets` - Configure oneAPI collective communications
- `CUDA_GRAPHS=0` - Disable CUDA graphs (not supported on Intel)

**Sources:** [Dockerfile_intel:1-223]()

---

## CI/CD Pipeline

### Build Matrix Strategy

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        Trigger["Trigger:<br/>push to main<br/>tag v*<br/>pull_request"]
        Matrix["Matrix Strategy:<br/>hardware: [cuda, cuda-trtllm, rocm,<br/>intel-xpu, intel-cpu, neuron, gaudi]"]
    end
    
    subgraph "Build Job (Per Platform)"
        Checkout["Checkout repository"]
        ConstructVars["Construct hardware variables:<br/>dockerfile, label_extension,<br/>docker_devices, runs_on"]
        DockerBuildx["Initialize Docker Buildx<br/>with BuildKit"]
        Login["Login to registries:<br/>ghcr.io, docker.io,<br/>registry.internal.huggingface.tech"]
        ExtractMeta["Extract metadata:<br/>tags, labels"]
        BuildPush["Build and push image:<br/>--file $DOCKERFILE<br/>--platforms linux/amd64<br/>--cache-from/to type=s3"]
    end
    
    subgraph "Integration Tests"
        PullImage["Pull built image"]
        RunTests["pytest integration-tests<br/>$PYTEST_FLAGS $EXTRA_PYTEST"]
    end
    
    Trigger --> Matrix
    Matrix --> Checkout
    Checkout --> ConstructVars
    ConstructVars --> DockerBuildx
    DockerBuildx --> Login
    Login --> ExtractMeta
    ExtractMeta --> BuildPush
    BuildPush --> PullImage
    PullImage --> RunTests
    
    style Matrix fill:#e1f5ff
```

The CI/CD pipeline builds all hardware variants in parallel using GitHub Actions matrix strategy. Each variant is built with platform-specific Dockerfiles and tagged accordingly.

**Image Tags:**
- `latest` - Latest stable release for the platform (e.g., `latest-rocm`)
- `X.Y.Z` - Semantic version (e.g., `3.3.5-rocm`)
- `sha-XXXXXXX` - Git commit SHA for dev builds

**Sources:** [.github/workflows/build.yaml:22-250](), [.github/workflows/ci_build.yaml:36-52]()

### Hardware-Specific Build Variables

The workflow dynamically sets variables based on the hardware platform:

| Platform | Dockerfile | Label Extension | Docker Devices | Runs On |
|----------|-----------|-----------------|----------------|---------|
| `cuda` | `Dockerfile` | `` | `` | `aws-g6-12xl-plus-priv-cache` |
| `cuda-trtllm` | `Dockerfile_trtllm` | `-trtllm` | `` | `ubuntu-latest` |
| `rocm` | `Dockerfile_amd` | `-rocm` | `/dev/kfd,/dev/dri` | `ubuntu-latest` |
| `intel-xpu` | `Dockerfile_intel` | `-intel-xpu` | `` | `ubuntu-latest` |
| `intel-cpu` | `Dockerfile_intel` | `-intel-cpu` | `none` | `aws-highmemory-32-plus-priv` |
| `neuron` | `Dockerfile.neuron` | `-neuron` | `/dev/neuron0` | `aws-inf2-8xlarge` |
| `gaudi` | `Dockerfile_gaudi` | `-gaudi` | `` | `itac-bm-emr-gaudi3-dell-2gaudi` |

**Sources:** [.github/workflows/build.yaml:56-152]()

### BuildKit Cache Strategy

```yaml
cache-from: type=s3,region=us-east-1,
  bucket=$AWS_S3BUCKET_GITHUB_BUILDX_CACHE,
  name=text-generation-inference-cache$LABEL,mode=max
cache-to: type=s3,region=us-east-1,
  bucket=$AWS_S3BUCKET_GITHUB_BUILDX_CACHE,
  name=text-generation-inference-cache$LABEL,mode=max
```

Docker BuildKit caches build layers in S3 to accelerate subsequent builds. Each platform variant maintains a separate cache namespace.

**Sources:** [.github/workflows/build.yaml:234-235]()

---

## Direct Installation (Advanced)

For development or custom deployments, TGI can be installed directly without Docker:

### Prerequisites

1. Install Rust (1.85.1+):
```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

2. Install Python 3.11+ and protoc:
```bash
# Linux
sudo apt-get install python3.11-dev protobuf-compiler

# macOS
brew install protobuf
```

3. Create Python virtual environment:
```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### Build and Install

```bash
git clone https://github.com/huggingface/text-generation-inference
cd text-generation-inference

# Build with custom kernels
BUILD_EXTENSIONS=True make install

# Or CPU-only
make install-cpu
```

The Makefile orchestrates building the Rust binaries and Python server with dependencies.

### Run Locally

```bash
text-generation-launcher --model-id mistralai/Mistral-7B-Instruct-v0.2
```

**Limitations:** Direct installation requires manual management of CUDA/ROCm toolchains, kernel compilation dependencies, and may not include all optimizations present in Docker images.

**Sources:** [README.md:196-252](), [server/Makefile:32-51]()

---

## Nix Installation (Reproducible Builds)

TGI provides a Nix flake for reproducible development environments:

```bash
# Enable Hugging Face binary cache
cachix use huggingface

# Run TGI with Nix
cd text-generation-inference
nix run --extra-experimental-features nix-command \
    --extra-experimental-features flakes . \
    -- --model-id meta-llama/Llama-3.1-8B-Instruct

# Or enter development shell
nix develop .#impure
```

The Nix flake pins all dependencies (including Rust toolchain, Python packages, and system libraries) to specific versions for deterministic builds.

**Note:** Nix support is currently limited to x86_64 Linux with CUDA GPUs. On non-NixOS systems, you must create symlinks for CUDA driver libraries.

**Sources:** [README.md:253-291]()

---

## Monitoring and Observability

### Prometheus Metrics

TGI exposes Prometheus metrics at `/metrics`:

```bash
curl http://localhost:8080/metrics
```

Key metrics include:
- Request throughput and latency
- Token generation rate
- Batch utilization
- KV cache usage
- Queue depth

### Health Checks

```bash
# Readiness probe
curl http://localhost:8080/health

# Model info
curl http://localhost:8080/info
```

The `/health` endpoint returns `200 OK` when the model is loaded and ready to serve requests.

**Sources:** [docs/openapi.json:326-373](), [router/src/server.rs]()

---

## Sagemaker Deployment

TGI provides a specialized entrypoint for AWS SageMaker:

```python
from sagemaker.huggingface import HuggingFaceModel, get_huggingface_llm_image_uri

hub = {
    'HF_MODEL_ID': 'HuggingFaceH4/zephyr-7b-beta',
    'SM_NUM_GPUS': '1',
}

huggingface_model = HuggingFaceModel(
    image_uri=get_huggingface_llm_image_uri("huggingface", version="3.3.5"),
    env=hub,
    role=role,
)

predictor = huggingface_model.deploy(
    initial_instance_count=1,
    instance_type="ml.g5.2xlarge",
)
```

The Sagemaker variant uses `sagemaker-entrypoint.sh` which handles the `/invocations` endpoint required by Sagemaker's inference protocol.

**Sources:** [Dockerfile:234-240](), [docs/source/reference/api_reference.md:142-185]()

---

## Troubleshooting Common Deployment Issues

### Issue: Out of Shared Memory

**Symptom:** `Bus error (core dumped)` or NCCL errors

**Solution:** Increase shared memory allocation:
```bash
docker run --shm-size 64g ...
# Or disable NCCL SHM
docker run -e NCCL_SHM_DISABLE=1 ...
```

### Issue: Model Download Failures

**Symptom:** `Connection timeout` or `401 Unauthorized`

**Solution:** 
1. Verify `HF_TOKEN` is set correctly for gated models
2. Ensure persistent volume is mounted to avoid re-downloading
3. Check network connectivity to huggingface.co

### Issue: Custom Kernels Not Loading

**Symptom:** `Kernel not found` warnings, slower inference

**Solution:**
1. Verify correct Docker image for your hardware (e.g., `-rocm` for AMD)
2. Check GPU architecture compatibility (`TORCH_CUDA_ARCH_LIST`)
3. For CPU deployment, add `--disable-custom-kernels` flag

### Issue: Port Already in Use

**Symptom:** `Address already in use`

**Solution:**
```bash
# Change host port mapping
docker run -p 8081:80 ...
# Or change container port
docker run -e PORT=8080 -p 8080:8080 ...
```

**Sources:** [README.md:158-182](), [integration-tests/conftest.py:394-418]()

---

