<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/distrifuser · page 3 Parallelism Strategies · fetched 2026-11-22 -->

# Parallelism Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distrifuser/pipelines.py](distrifuser/pipelines.py)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of the parallelism strategies implemented in DistriFusion. These strategies enable distributed inference of diffusion models across multiple GPUs, significantly reducing latency for high-resolution image generation while maintaining quality. For information about how these strategies are integrated into pipelines, see [Pipeline System](#2.1).

## Overview of Parallelism Strategies

DistriFusion implements three distinct approaches to distribute diffusion model inference:

```mermaid
flowchart TD
    A["Parallelism Strategies"]
    A --> B["Patch Parallelism\n(DistriUNetPP)"]
    A --> C["Tensor Parallelism\n(DistriUNetTP)"]
    A --> D["Naive Patch Approach\n(NaivePatchUNet)"]
    
    B --> E["Synchronous first step +\nAsynchronous subsequent steps"]
    C --> F["Model weights split\nacross devices"]
    D --> G["Independent patch processing\n(no interaction)"]
    
    style A stroke-width:2px
```

Sources: [distrifuser/pipelines.py:30-37]()

## Strategy Selection

When initializing a DistriFusion pipeline, the appropriate UNet implementation is selected based on the `parallelism` parameter in the `DistriConfig`:

```mermaid
flowchart TB
    A["DistriConfig.parallelism"] -->|"patch"| B["DistriUNetPP"]
    A -->|"tensor"| C["DistriUNetTP"]
    A -->|"naive_patch"| D["NaivePatchUNet"]
    
    B --> E["UNet2DConditionModel"]
    C --> E
    D --> E
    
    style A stroke-width:2px
```

Sources: [distrifuser/pipelines.py:30-37](), [distrifuser/pipelines.py:188-195]()

## 1. Patch Parallelism (DistriUNetPP)

Patch Parallelism is DistriFusion's primary innovation - a two-phase communication strategy that balances quality and performance.

### How It Works

```mermaid
sequenceDiagram
    participant GPU1 as "GPU 1"
    participant GPU2 as "GPU 2"
    
    Note over GPU1, GPU2: First Step (Synchronous Communication)
    
    GPU1->>GPU1: Process Patch 1
    GPU2->>GPU2: Process Patch 2
    
    GPU1->>GPU2: Send boundary data
    GPU2->>GPU1: Send boundary data
    
    Note over GPU1, GPU2: Establish global context
    
    Note over GPU1, GPU2: Subsequent Steps (Asynchronous Communication)
    
    par Computation and Communication
        GPU1->>GPU2: Async send boundary
        GPU1->>GPU1: Continue processing
        GPU2->>GPU1: Async send boundary
        GPU2->>GPU2: Continue processing
    end
    
    Note over GPU1, GPU2: Communication overhead hidden
```

Sources: [README.md:21-23]()

Patch Parallelism splits the image spatially into patches and distributes them across devices. The key innovation is its two-phase communication strategy:

1. **First step**: Uses synchronous communication to establish global context across patches
2. **Subsequent steps**: Uses asynchronous communication to hide communication overhead

This approach effectively prevents the boundary artifacts that appear in the naive patch approach while maintaining high performance.

The implementation uses the `PatchParallelismCommManager` to coordinate boundary information exchange between devices.

Sources: [distrifuser/pipelines.py:132-141]()

## 2. Tensor Parallelism (DistriUNetTP)

Tensor Parallelism takes a fundamentally different approach by splitting the model itself rather than the input data.

### How It Works

```mermaid
flowchart LR
    subgraph "GPU 1"
        A1["Model\nPart 1"]
    end
    
    subgraph "GPU 2"
        A2["Model\nPart 2"]
    end
    
    B["Full Input"] --> A1
    B --> A2
    
    A1 --> C1["Partial\nOutput 1"]
    A2 --> C2["Partial\nOutput 2"]
    
    C1 --> D["All-reduce\nOperation"]
    C2 --> D
    
    D --> E["Final Output"]
```

Tensor Parallelism divides the UNet model weights and computation across GPUs rather than splitting the image. Each GPU processes the entire image but only computes a portion of the model's parameters. The partial results are then combined through collective operations like all-reduce.

This approach:
- Avoids boundary artifacts entirely
- May require more communication for large models
- Typically works best with models that have large parameter counts

Tensor Parallelism has a simpler CUDA graph structure compared to other strategies, using only a single counter value of 0.

Sources: [distrifuser/pipelines.py:155]()

## 3. Naive Patch Approach (NaivePatchUNet)

The naive patch approach is implemented in DistriFusion primarily as a baseline for comparison.

### How It Works

```mermaid
flowchart TD
    A["Original Image"] --> B["Split into Patches"]
    
    B --> C1["Patch 1\n(GPU 1)"]
    B --> C2["Patch 2\n(GPU 2)"]
    
    C1 --> D1["Process\nIndependently"]
    C2 --> D2["Process\nIndependently"]
    
    D1 --> E["Merge Patches"]
    D2 --> E
    
    E --> F["Final Image\n(with visible seams)"]
```

The naive approach:
1. Splits the input image into separate patches
2. Distributes patches to different GPUs
3. Processes each patch independently with no communication between GPUs
4. Merges the processed patches to form the final image

### Limitations

This approach results in visible seams at patch boundaries due to the lack of context sharing between patches. The diffusion model can't properly handle the transition between patches, as each patch is processed in isolation.

The approach primarily serves as a baseline to demonstrate the effectiveness of DistriFusion's more sophisticated strategies.

Sources: [README.md:21-22](), [distrifuser/pipelines.py:151]()

## Comparison of Strategies

| Strategy | Pros | Cons | Best For |
|----------|------|------|----------|
| **Patch Parallelism** | - Prevents boundary artifacts<br>- Efficient communication<br>- Near-linear scaling | - Requires two-phase communication<br>- More complex implementation | - High-resolution images<br>- Multiple GPUs |
| **Tensor Parallelism** | - No boundary artifacts<br>- Simpler implementation | - Higher communication overhead<br>- Less efficient for some models | - Large models<br>- Lower resolution images |
| **Naive Patch** | - Simplest implementation<br>- Minimal communication | - Visible seams at boundaries<br>- Poor image quality | - Baseline comparison only |

Sources: [README.md:13-14](), [README.md:21-23](), [README.md:26-30]()

## Implementation Details

### CUDA Graph Integration

Different parallelism strategies use different CUDA graph patterns:

```mermaid
flowchart LR
    A["DistriConfig.parallelism"] -->|"naive_patch"| B["counters = [0, 1]"]
    A -->|"patch"| C["counters = [0, warmup_steps+1, warmup_steps+2]"]
    A -->|"tensor"| D["counters = [0]"]
```

- **Patch Parallelism**: Uses multiple counter values to handle different communication phases
- **Tensor Parallelism**: Uses a single counter (simpler execution pattern)
- **Naive Patch**: Uses two counters for basic operation

Sources: [distrifuser/pipelines.py:150-156](), [distrifuser/pipelines.py:282-288]()

### Communication Systems

Both Patch Parallelism and Naive Patch approaches utilize `PatchParallelismCommManager` to handle inter-GPU communication:

```mermaid
flowchart TD
    A["PatchParallelismCommManager"] --> B["create_buffer()"]
    A --> C["clear()"]
    
    B --> D["Communication buffer\nfor boundary data"]
    
    E["DistriUNetPP/NaivePatchUNet"] -->|"set_comm_manager()"| A
```

The communication manager is initialized and configured during pipeline preparation, with buffer creation happening before the main execution.

Sources: [distrifuser/pipelines.py:132-141](), [distrifuser/pipelines.py:264-273]()

## Usage Guidelines

When choosing a parallelism strategy:

1. **Patch Parallelism** (default): Best for most use cases, especially high-resolution images
2. **Tensor Parallelism**: Consider for situations where model size is the bottleneck rather than image size
3. **Naive Patch**: Not recommended for production use; primarily for comparison

To specify a parallelism strategy, set the `parallelism` parameter in `DistriConfig`:

```python
from distrifuser.utils import DistriConfig

# For patch parallelism (default)
distri_config = DistriConfig(height=1024, width=1024, parallelism="patch")

# For tensor parallelism
distri_config = DistriConfig(height=1024, width=1024, parallelism="tensor")

# For naive patch approach (not recommended for production)
distri_config = DistriConfig(height=1024, width=1024, parallelism="naive_patch")
```

Sources: [README.md:86-87](), [README.md:152-162]()

## Performance Considerations

When scaling to multiple GPUs:
- At 3840×3840 resolution, DistriFusion's Patch Parallelism achieves 1.8×, 3.4× and 6.1× speedups with 2, 4, and 8 A100s, respectively
- Higher resolutions benefit more from parallelism strategies
- Patch parallelism maintains visual fidelity while significantly reducing latency

Sources: [README.md:26-30](), [README.md:34-37]()

For more detailed information on performance optimization techniques, see [Performance Optimization](#5).

---

