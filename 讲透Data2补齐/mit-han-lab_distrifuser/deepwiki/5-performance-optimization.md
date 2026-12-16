<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/distrifuser · page 5 Performance Optimization · fetched 2026-11-22 -->

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/pipelines.py](distrifuser/pipelines.py)
- [scripts/run_sdxl.py](scripts/run_sdxl.py)

</details>



This page details the performance optimization techniques used in DistriFusion to achieve efficient distributed inference of diffusion models across multiple GPUs. These optimizations help maximize throughput and minimize latency while maintaining image quality.

For information about specific parallelism strategies, see [Parallelism Strategies](#3).

## Overview of Performance Optimizations

DistriFusion employs several key performance optimization techniques to achieve near-linear speedup with multiple GPUs:

1. CUDA Graph optimization for reducing kernel launch overhead
2. Multiple GroupNorm synchronization modes to balance accuracy and performance
3. Two-phase communication strategy (synchronous first step, asynchronous subsequent steps)
4. Warmup steps for stabilizing performance

```mermaid
flowchart TD
    A["DistriFusion Performance\nOptimizations"]
    A --> B["CUDA Graph\nOptimization"]
    A --> C["GroupNorm\nSynchronization Modes"]
    A --> D["Two-Phase\nCommunication"]
    A --> E["Warmup Steps"]
    
    B --> B1["Reduced kernel\nlaunch overhead"]
    C --> C1["Accuracy vs.\nPerformance trade-offs"]
    D --> D1["Hide communication\nlatency"]
    E --> E1["Stable initial\nsteps"]
```

Sources: [README.md:25-30](), [distrifuser/pipelines.py:147-165]()

## CUDA Graph Optimization

CUDA Graphs significantly reduce kernel launch overhead by pre-recording sequences of CUDA operations and replaying them with minimal CPU overhead. This is particularly beneficial for diffusion models that perform numerous iterations with similar kernel patterns.

### Implementation in DistriFusion

DistriFusion captures CUDA graphs during the preparation phase of the pipeline and replays them during inference. The implementation differs based on the parallelism strategy:

```mermaid
sequenceDiagram
    participant Pipeline as "DistriSDXLPipeline"
    participant UNet as "DistriUNet"
    participant CUDA as "CUDA Runtime"
    
    Note over Pipeline: prepare() method
    
    Pipeline->>UNet: Pre-run with static inputs
    Pipeline->>CUDA: Create CUDA Graph
    
    alt Naive Patch Parallelism
        Note over Pipeline: Capture graphs for counters [0, 1]
    else Patch Parallelism
        Note over Pipeline: Capture graphs for counters [0, warmup_steps+1, warmup_steps+2]
    else Tensor Parallelism
        Note over Pipeline: Capture graph for counter [0]
    end
    
    loop For each counter
        Pipeline->>CUDA: Begin graph capture
        Pipeline->>UNet: set_counter(counter)
        Pipeline->>UNet: Forward pass with static inputs
        Pipeline->>CUDA: End graph capture
    end
    
    Pipeline->>UNet: setup_cuda_graph(static_outputs, cuda_graphs)
    
    Note over Pipeline: During inference
    UNet->>CUDA: Replay appropriate CUDA graph
```

Sources: [distrifuser/pipelines.py:147-165](), [distrifuser/pipelines.py:280-297]()

### Configuration Options

CUDA graph optimization can be controlled through the `DistriConfig` class:

```python
distri_config = DistriConfig(
    # ... other parameters
    use_cuda_graph=True,  # Enable CUDA graph optimization (default)
)
```

Or disabled via command line in the scripts:

```
--no_cuda_graph  # Disable CUDA graph optimization
```

Sources: [scripts/run_sdxl.py:53-54](), [distrifuser/pipelines.py:147]()

## GroupNorm Synchronization Modes

GroupNorm layers require statistics to be calculated across the entire feature maps. In distributed settings, synchronization of these statistics presents a trade-off between accuracy and performance.

### Available Synchronization Modes

DistriFusion offers several GroupNorm synchronization modes to balance accuracy and performance:

| Mode | Description | Use Case |
|------|-------------|----------|
| `corrected_async_gn` | Default mode, uses corrected asynchronous GroupNorm that maintains accuracy while hiding latency | General use |
| `separate_gn` | Treats each patch independently with no synchronization | Fastest but may have boundary artifacts |
| `stale_gn` | Uses statistics from previous step | Good compromise between speed and quality |
| `sync_gn` | Synchronizes GroupNorm statistics but allows computation to proceed | Better quality but some latency impact |
| `full_sync` | Full synchronization of all operations | Highest quality but highest latency |
| `no_sync` | No synchronization at all | Testing/debugging only |

```mermaid
graph TD
    subgraph "GroupNorm Synchronization Modes"
        A["GroupNorm\nSynchronization"]
        
        A --> B["corrected_async_gn"]
        A --> C["separate_gn"]
        A --> D["stale_gn"]
        A --> E["sync_gn"]
        A --> F["full_sync"]
        A --> G["no_sync"]
        
        B --> B1["Default:\nBalance of speed\nand accuracy"]
        C --> C1["Fastest:\nIndependent patches"]
        D --> D1["Fast:\nUses previous\nstatistics"]
        E --> E1["Medium:\nSynchronizes stats\nbut not computation"]
        F --> F1["Slowest:\nFull synchronization"]
        G --> G1["Testing only:\nNo synchronization"]
    end
```

Sources: [scripts/run_sdxl.py:39-45]()

### Configuring GroupNorm Synchronization

The synchronization mode can be set through the `DistriConfig` class or command line:

```python
distri_config = DistriConfig(
    # ... other parameters
    mode="corrected_async_gn",  # Set GroupNorm synchronization mode
)
```

Or via command line:

```
--sync_mode corrected_async_gn  # Default
--sync_mode separate_gn         # Fastest but lower quality
--sync_mode full_sync           # Highest quality but slower
```

Sources: [scripts/run_sdxl.py:39-45]()

## Two-Phase Communication Strategy

DistriFusion employs a two-phase communication strategy to optimize performance in distributed inference:

1. **Synchronous Communication (First Step)**: In the first step of inference, DistriFusion uses synchronous communication to establish global context across all devices.

2. **Asynchronous Communication (Subsequent Steps)**: In subsequent steps, communication is performed asynchronously to hide latency behind computation.

```mermaid
sequenceDiagram
    participant GPU1
    participant Comm as "Communication System"
    participant GPU2
    
    Note over GPU1, GPU2: First Step (Synchronous)
    GPU1->>Comm: Send boundary data
    GPU2->>Comm: Send boundary data
    Comm->>GPU1: Receive from GPU2
    Comm->>GPU2: Receive from GPU1
    GPU1->>GPU1: Continue computation
    GPU2->>GPU2: Continue computation
    
    Note over GPU1, GPU2: Subsequent Steps (Asynchronous)
    par Asynchronous Communication and Computation
        GPU1->>Comm: Send boundary data
        GPU1->>GPU1: Continue computation
        GPU2->>Comm: Send boundary data
        GPU2->>GPU2: Continue computation
    end
    Comm->>GPU1: Receive from GPU2 (async)
    Comm->>GPU2: Receive from GPU1 (async)
```

Sources: [README.md:21-23]()

### Benefits of the Two-Phase Approach

1. **Global Context**: The synchronous first step ensures all devices have a consistent global context, which is essential for maintaining image quality.

2. **Hidden Latency**: By overlapping communication with computation in subsequent steps, much of the communication latency is hidden, improving overall performance.

3. **Reduced Boundary Artifacts**: This approach significantly reduces boundary artifacts compared to the naive patch approach.

## Warmup Steps and Other Optimizations

### Warmup Steps

DistriFusion uses additional warmup steps to stabilize the initial denoising process. This is particularly important for distributed inference, as it helps establish more consistent features across patch boundaries.

```python
distri_config = DistriConfig(
    # ... other parameters
    warmup_steps=4,  # Default number of warmup steps
)
```

```mermaid
graph LR
    subgraph "UNet Execution with Warmup Steps"
        A["Input\nLatent"] --> B["Warmup\nSteps (4)"]
        B --> C["Regular\nDenoising Steps"]
        C --> D["Output\nLatent"]
    end
```

Sources: [scripts/run_sdxl.py:38](), [distrifuser/pipelines.py:153]()

### Benchmarking Optimizations

DistriFusion includes benchmarking utilities that incorporate additional optimizations:

1. **Warmup Runs**: Before measuring performance, several warmup runs are executed to ensure the GPU is in a stable state.

2. **Outlier Removal**: When calculating average latency, the fastest and slowest runs (controlled by `ignore_ratio`) are ignored to provide more consistent measurements.

```python
# Benchmark example
latency_list = sorted(latency_list)
ignored_count = int(args.ignore_ratio * len(latency_list) / 2)
if ignored_count > 0:
    latency_list = latency_list[ignored_count:-ignored_count]
```

Sources: [scripts/run_sdxl.py:126-153]()

## Performance Optimization Configuration Summary

Below is a summary of all performance optimization parameters available in DistriFusion:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `use_cuda_graph` | `True` | Whether to use CUDA graph optimization |
| `sync_mode` | `"corrected_async_gn"` | GroupNorm synchronization mode |
| `warmup_steps` | `4` | Number of additional warmup steps |
| `split_batch` | `True` | Whether to split batch for classifier-free guidance |
| `split_scheme` | `"alternate"` | Split scheme for patch parallelism |

You can configure these parameters either through the `DistriConfig` class or via command line arguments in the provided scripts.

Sources: [scripts/run_sdxl.py:34-60](), [distrifuser/pipelines.py:83-94]()

---

