<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · page 6 GPU and Hardware Support · fetched 2026-11-26 -->

# GPU and Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [discover/cuda_compat.go](discover/cuda_compat.go)
- [discover/cuda_compat_test.go](discover/cuda_compat_test.go)
- [discover/gpu.go](discover/gpu.go)
- [discover/gpu_darwin.go](discover/gpu_darwin.go)
- [discover/runner.go](discover/runner.go)
- [discover/runner_test.go](discover/runner_test.go)
- [discover/types.go](discover/types.go)
- [docs/docker.mdx](docs/docker.mdx)
- [docs/gpu.mdx](docs/gpu.mdx)
- [docs/import.mdx](docs/import.mdx)
- [docs/linux.mdx](docs/linux.mdx)
- [docs/modelfile.mdx](docs/modelfile.mdx)
- [docs/template.mdx](docs/template.mdx)
- [docs/troubleshooting.mdx](docs/troubleshooting.mdx)
- [docs/windows.mdx](docs/windows.mdx)
- [llm/server_wait_test.go](llm/server_wait_test.go)
- [llm/status.go](llm/status.go)
- [llm/status_test.go](llm/status_test.go)
- [ml/device.go](ml/device.go)
- [ml/device_test.go](ml/device_test.go)

</details>



Ollama provides comprehensive GPU acceleration support across NVIDIA, AMD, Apple, and Vulkan platforms. This page documents the hardware detection system, configuration options, memory management, and multi-GPU support. It serves as the primary high-level reference for understanding how Ollama discovers, configures, and utilizes GPU hardware.

**Related Child Pages:**
- [GPU Discovery and Backend Loading](#6.1) — Explores the `discover/` package: GPU enumeration, native probes, CUDA compat checks, Vulkan detection, `ml.DeviceID`, and backend library loading for Metal, CUDA, ROCm, and Vulkan.
- [Installation and Setup](#6.2) — Platform-specific installation instructions including automated installers (`install.sh`), GPU driver requirements, and verification steps.
- [Docker Deployment](#6.3) — Guide to running Ollama in Docker including the multi-stage Dockerfile backends, GPU passthrough, multi-arch images, and environment configuration.
- [Troubleshooting and Performance](#6.4) — Common issues, performance tuning, GPU utilization optimization, context length configuration, `envconfig` environment variables, benchmarking with `cmd/bench`, and debugging techniques.

## Supported Hardware Platforms

Ollama implements GPU acceleration through a dynamic backend system where specific libraries are loaded based on detected hardware. Each backend targets specific SDK versions and architectures.

### Platform Compatibility Matrix

| Platform | Library Key | Operating Systems | Minimum Requirements |
|----------|-------------|-------------------|----------------------|
| **NVIDIA CUDA** | `cuda_v11`, `cuda_v12`, `cuda_v13` | Linux, Windows | Compute Capability 5.0+, Driver 550+ [docs/gpu.mdx:6-7]() |
| **NVIDIA JetPack** | `cuda_jetpack5`, `cuda_jetpack6` | Linux ARM64 | JetPack 5 or 6 [discover/gpu.go:40-68]() |
| **AMD ROCm** | `rocm_v6`, `rocm_v7` | Linux, Windows | ROCm v7 / HIP7 capable driver [docs/windows.mdx:15]() |
| **Apple Metal** | Built-in | macOS | Apple Silicon (M1, M2, M3, M4) |
| **Vulkan** | `vulkan` | Linux, Windows | Vulkan-capable driver (RDNA2 fallback) |
| **CPU** | `cpu`, `cpu_avx`, `cpu_avx2` | All | AVX2 preferred for performance [docs/troubleshooting.mdx:46-59]() |

Ollama also handles specific integrated AMD targets such as `gfx1151` (Ryzen AI Max+) [discover/runner.go:31-34]().

For deep technical details on backend library loading, see [GPU Discovery and Backend Loading](#6.1). For platform installation and requirements, see [Installation and Setup](#6.2).

Sources: [discover/runner.go:31-34](), [discover/gpu.go:40-68](), [docs/gpu.mdx:5-36](), [docs/troubleshooting.mdx:46-59](), [docs/windows.mdx:11-16]()

## Hardware Detection Architecture

Ollama uses a multi-phase discovery process managed by the `discover` package to identify GPUs, validate driver compatibility, and deduplicate devices that might be reported by multiple backends.

Title: GPU Discovery and Initialization Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["\"User starts Ollama\""]
        Detect["\"System detects GPUs\""]
        Valid["\"Validate Drivers\""]
        Dedupe["\"Deduplicate Devices\""]
    end

    subgraph "Code Entity Space"
        Main["\"discover.GPUDevices\""]
        Boot["\"discover.cudaJetpack\""]
        Info["\"ml.DeviceInfo\""]
        DeviceID["\"ml.DeviceID\""]
        Compare["\"ml.DeviceInfo.Compare\""]
    end

    User --> Main
    Main --> Boot
    Boot --> Info
    Info --> DeviceID
    DeviceID --> Detect
    Detect --> Valid
    Valid --> Compare
    Compare --> Dedupe
```
Sources: [discover/runner.go:36-124](), [discover/gpu.go:40-68](), [ml/device.go:16-27](), [ml/device.go:180-204]()

**Discovery Phases:**
1. **Bootstrap Phase**: Ollama scans runner library directories (`ml.LibOllamaPath`) for files matching `*ggml-*` [discover/runner.go:48-54]() and runs discovery passes [discover/runner.go:75-124](). It inspects environment overrides and JetPack constraints [discover/runner.go:67-77]().
2. **Validation Phase**: For devices requiring verification (`NeedsInitValidation`), Ollama performs deeper checks and spawns initialization probes [discover/runner.go:140-179]().
3. **Deduplication**: Devices reported across multiple libraries are compared and filtered using `ml.DeviceInfo.Compare` to resolve overlaps (e.g. Vulkan vs CUDA/ROCm) [ml/device.go:180-226](). Device details are logged via `discover.LogDetails` [discover/types.go:19-46]().

For complete implementation details on enumeration logic and native probes, see [GPU Discovery and Backend Loading](#6.1).

Sources: [discover/runner.go:36-183](), [discover/gpu.go:40-68](), [ml/device.go:16-27](), [ml/device.go:180-226](), [discover/types.go:19-46]()

## Memory Management and Allocation

Ollama dynamically calculates how many model layers can fit into VRAM using structures defined in the `ml` package. This calculation accounts for model weights, KV cache, and compute graph overhead, while handling out-of-memory conditions using runtime error analysis.

### Memory Structures and OOM Handling

| Component | Description | Code Entity |
|-----------|-------------|-------------|
| **Device Info** | Memory capacity and free space tracking | `ml.DeviceInfo` [ml/device.go:28-82]() |
| **System Info** | Host RAM and swap tracking | `ml.SystemInfo` [discover/gpu.go:21-38]() |
| **Memory Sorting** | Free memory ordering for scheduling | `ml.ByFreeMemory` [ml/device.go:119-130]() |
| **Status Writer** | Subprocess error capture and OOM detection | `llm.StatusWriter` / `llm.IsOutOfMemory` [llm/status.go:10-16](), [llm/status.go:106-111]() |

### Allocation Strategy
The system evaluates available memory across discovered devices to determine placement. Devices are ordered via `ml.ByFreeMemory` to prioritize discrete or integrated GPUs [ml/device.go:119-130](). When execution encounters memory exhaustion, `llm.IsOutOfMemory` inspects subprocess stderr streams for substrings like `cudaMalloc failed` or `vk_error_out_of_device_memory` to trigger recovery or fallback paths [llm/status.go:85-111]().

For details on performance tuning, context configuration, and VRAM optimization, see [Troubleshooting and Performance](#6.4).

Sources: [ml/device.go:28-130](), [discover/gpu.go:21-38](), [llm/status.go:10-111]()

## Multi-GPU and Environment Configuration

Ollama supports multi-GPU setups and integrated GPU (iGPU) filtering. Users can control which devices are visible to Ollama using environment variables.

### Visibility Control

| Variable | Purpose |
|----------|---------|
| `CUDA_VISIBLE_DEVICES` | Limits visibility to specific NVIDIA GPU IDs or UUIDs [docs/gpu.mdx:42-46]() |
| `HIP_VISIBLE_DEVICES` | Limits visibility for ROCm/AMD devices |
| `GGML_VK_VISIBLE_DEVICES` | Limits visibility for Vulkan devices |
| `OLLAMA_LLM_LIBRARY` | Forces a specific backend (e.g., `cpu_avx2`) [docs/troubleshooting.mdx:54-59]() |

### Multi-GPU Logic
Ollama identifies devices uniquely using `ml.DeviceID` which pairs a backend library name with an identifier [ml/device.go:16-26](). Library paths are aggregated via `ml.LibraryPaths` and grouped using `ml.ByLibrary` [ml/device.go:132-170]().

Title: Multi-GPU Device Allocation Mapping
```mermaid
graph LR
    subgraph "Hardware Entities"
        GPU0["\"Device_0_ml.DeviceInfo\""]
        GPU1["\"Device_1_ml.DeviceInfo\""]
    end

    subgraph "Code Entity Space"
        ID["\"ml.DeviceID\""]
        LibPaths["\"ml.LibraryPaths\""]
        ByLib["\"ml.ByLibrary\""]
    end

    GPU0 --> ID
    GPU1 --> ID
    ID --> LibPaths
    LibPaths --> ByLib
```
Sources: [ml/device.go:16-151]()

For instructions on deploying in containerized environments with multi-GPU passthrough, see [Docker Deployment](#6.3). For setup instructions and automated installation scripts, see [Installation and Setup](#6.2).

Sources: [ml/device.go:16-151](), [docs/gpu.mdx:40-46](), [docs/troubleshooting.mdx:54-59]()

---

