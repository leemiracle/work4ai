<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/glake · page 3 Multi-Path: IO Acceleration · fetched 2026-11-22 -->

# Multi-Path: IO Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MultiPath/README.md](MultiPath/README.md)
- [README.md](README.md)
- [docs/figures/glake_arch_en.png](docs/figures/glake_arch_en.png)
- [docs/figures/gmlake-wechat.jpg](docs/figures/gmlake-wechat.jpg)
- [docs/figures/multi_path_view.png](docs/figures/multi_path_view.png)

</details>



Multi-Path is a component of GLake that addresses the CPU-GPU IO transmission bottleneck by utilizing multiple data transfer paths simultaneously. It exploits the high-bandwidth NVLink connections between GPUs and multiple PCIe paths to achieve significantly higher IO throughput than traditional direct PCIe transfers.

## Problem Statement: The IO Transmission Wall

In modern AI workloads, especially large model training and inference, GPU computing power has increased dramatically. However, the bandwidth of PCIe connections between CPU and GPU (~24GB/s for PCIe gen4) hasn't kept pace, creating an "IO transmission wall" that limits overall system performance.

When large amounts of data need to be moved between CPU memory and GPU memory, this limited bandwidth becomes a major bottleneck that can't be solved through computational optimizations alone.

Sources: [MultiPath/README.md:1-2](), [README.md:15-17](), [README.md:25-26]()

## Multi-Path Architecture

Multi-Path works by identifying and utilizing alternative data transfer paths beyond the direct PCIe connection. It recognizes that:

1. GPU-to-GPU NVLink connections offer significantly higher bandwidth than PCIe
2. Multiple PCIe paths may exist in multi-GPU systems
3. These paths can be used in parallel to maximize throughput

### System Architecture Diagram

```mermaid
flowchart TD
    subgraph "CPU Memory"
        CPUMem["Host Memory"]
    end

    subgraph "Multi-Path System"
        Hook["CUDA API Hooks"]
        Controller["Path Controller"]
        Scheduler["Path Scheduler"]
        GDR["GDR Integration"]
    end

    subgraph "GPU Interconnect"
        PCIe["PCIe Connections"]
        NVLink["NVLink Mesh"]
    end

    subgraph "GPU Memory"
        GPU0["GPU 0 Memory"]
        GPU1["GPU 1 Memory"]
        GPU2["GPU 2 Memory"]
        GPUn["GPU n Memory"]
    end

    CPUMem <--> Hook
    Hook <--> Controller
    Controller <--> Scheduler
    Controller <--> GDR
    Scheduler <--> PCIe
    Scheduler <--> NVLink
    PCIe <--> GPU0
    PCIe <--> GPU1
    PCIe <--> GPU2
    PCIe <--> GPUn
    NVLink <--> GPU0
    NVLink <--> GPU1
    NVLink <--> GPU2
    NVLink <--> GPUn
```

Sources: [README.md:61-65](), [MultiPath/README.md:4-5]()

### Data Path Selection

Multi-Path optimizes data transfers by selecting the most efficient combination of paths:

```mermaid
flowchart LR
    subgraph "Host"
        CPU[("CPU Memory")]
    end

    subgraph "Multi-Path Transfer Options"
        P1["Direct PCIe Path"]
        P2["NVLink Indirect Path"]
    end

    subgraph "GPUs"
        GPU0[("Target GPU")]
        GPU1[("Intermediate GPU")]
    end

    CPU -->|"Path 1"| P1
    P1 -->|"PCIe Direct"| GPU0
    
    CPU -->|"Path 2"| P2
    P2 -->|"PCIe to intermediate"| GPU1
    GPU1 -->|"NVLink (high bandwidth)"| GPU0
```

Sources: [README.md:61-65]()

In the diagram above, data traveling from CPU to the target GPU can take either:
- Direct path (Path 1): CPU → PCIe → Target GPU
- Indirect path (Path 2): CPU → PCIe → Intermediate GPU → NVLink → Target GPU

The indirect path may be faster when NVLink bandwidth substantially exceeds PCIe bandwidth.

## Implementation Details

Multi-Path is implemented by intercepting CUDA driver API calls that perform memory transfers. It dynamically replaces standard transfer operations with optimized multi-path transfers without requiring any code changes.

### CUDA API Hooks

Multi-Path intercepts key CUDA API functions related to memory transfer, including:
- `cuMemcpyHtoDAsync`
- `cuMemcpyDtoHAsync`
- And other memory transfer functions

By hooking these functions, Multi-Path can transparently redirect data transfers through optimal paths.

Sources: [MultiPath/README.md:18-18]()

### GDR Integration

Multi-Path integrates with NVIDIA's GPUDirect RDMA (GDR) technology to further optimize data transfers. GDR allows direct access to GPU memory from third-party devices, eliminating the need for CPU-side buffering.

Sources: [MultiPath/README.md:10-14]()

## Installation and Configuration

### Build Instructions

To build Multi-Path with GDR support:

```bash
cd src
wget https://github.com/NVIDIA/gdrcopy/archive/refs/tags/v2.4.tar.gz
tar xvzf v2.4.tar.gz
cd gdrcopy-2.4/src; make
cd -; make
```

Sources: [MultiPath/README.md:8-15]()

### Configuration Options

Multi-Path can be enabled using the following environment variable:

| Environment Variable | Value | Description |
|----------------------|-------|-------------|
| GLAKE_MULTI_PATH     | 1     | Enables Multi-Path IO acceleration |

Sources: [MultiPath/README.md:18-18]()

## Usage and Performance

Using Multi-Path requires no code changes to your application. Simply set the environment variable `GLAKE_MULTI_PATH=1` before running your application, and Multi-Path will automatically optimize data transfers.

### Performance Benefits

Multi-Path can dramatically improve data transfer rates between CPU and GPU:

| Direction      | Standard PCIe (Gen4) | With Multi-Path | Improvement |
|----------------|----------------------|-----------------|-------------|
| Host to Device | ~24 GB/s             | ~83.1 GB/s      | ~3.5x       |
| Device to Host | ~24 GB/s             | ~71.2 GB/s      | ~3x         |

These benchmarks were measured on a node with 8 NVIDIA A100 (80GB) GPUs connected via NVLink and four PCIe paths.

Sources: [MultiPath/README.md:26-27](), [README.md:48]()

### Benchmarking

To run the Multi-Path benchmark:

```bash
cd test
sudo make bench
```

Sources: [MultiPath/README.md:22-24]()

## Integration with GLake

Multi-Path is one of the core components of GLake, complementing other optimizations like memory defragmentation ([GMLake](#2)) and data deduplication ([Data Deduplication](#4.1)).

```mermaid
flowchart TD
    subgraph "GLake Core Optimizations"
        GMLake["GMLake: Memory Defragmentation"]
        MultiPath["Multi-Path: IO Acceleration"]
        Dedup["Data Deduplication"]
        KVCache["KV Cache Optimization"]
    end

    subgraph "System Integration"
        PyTorch["PyTorch Integration"]
        Apps["AI Applications"]
    end

    subgraph "Hardware Resources"
        CPU["CPU"]
        PCIe["PCIe Bus"]
        NVLink["NVLink"]
        GPUs["NVIDIA GPUs"]
    end

    Apps --> PyTorch
    PyTorch --> GMLake
    PyTorch --> MultiPath
    PyTorch --> Dedup
    PyTorch --> KVCache
    
    GMLake --> GPUs
    MultiPath --> PCIe
    MultiPath --> NVLink
    MultiPath --> CPU
    MultiPath --> GPUs
    Dedup --> GPUs
    KVCache --> GPUs
```

Sources: [README.md:15-22](), [README.md:40-44]()

## Use Cases and Applications

Multi-Path provides the most significant benefits in scenarios where CPU-GPU data transfer is a bottleneck:

1. **Large Model Training**: When loading large datasets from CPU memory to GPU
2. **Distributed Training**: When communicating between multiple GPUs through CPU memory
3. **Inference with Large Inputs/Outputs**: When processing large inputs or generating large outputs
4. **Data Pre-processing**: When CPU processing is required before GPU computation

Sources: [README.md:15-20]()

## Limitations and Future Work

While Multi-Path significantly improves IO performance, it works best in systems with:

1. Multiple GPUs connected via NVLink
2. Multiple PCIe paths between CPU and GPU

The effectiveness of Multi-Path depends on the hardware topology and the specific data transfer patterns of the application.

Sources: [MultiPath/README.md:4-5](), [MultiPath/README.md:26-27]()

## Conclusion

Multi-Path: IO Acceleration addresses one of the fundamental bottlenecks in GPU computing - the limited bandwidth between CPU and GPU. By leveraging alternative data paths through NVLink and multiple PCIe connections, it can achieve significant performance improvements without requiring application code changes.

This transparent optimization can boost IO throughput by 3-12x, unlocking the full potential of GPU computing for data-intensive AI workloads.

Sources: [README.md:40-42]()

---

