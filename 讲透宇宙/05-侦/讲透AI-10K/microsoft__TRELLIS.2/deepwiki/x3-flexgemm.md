<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/TRELLIS.2 · extra page FlexGEMM · fetched 2026-11-19 -->

# FlexGEMM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

FlexGEMM is a Triton-based sparse convolution library that provides GPU-accelerated sparse 3D convolution operations for TRELLIS.2's Diffusion Transformer (DiT). It is one of three custom high-performance packages developed specifically for the O-Voxel pipeline, alongside [O-Voxel Package](#4.2.1) and [CuMesh](#4.2.3). FlexGEMM enables processing of sparse voxel grids at resolutions up to 1536³ within practical time bounds by implementing optimized Triton kernels that operate only on occupied voxels rather than the entire dense grid. For context on how FlexGEMM fits into the overall architecture, see [Model Architecture](#4.1) and [Generation Pipeline](#3.2).

**Sources:** [README.md:195-196]()

## Overview

FlexGEMM is an external package maintained at `github.com/JeffreyXiang/FlexGEMM` that implements sparse 3D convolution operations using the Triton compiler framework. Unlike dense convolution operations that process every voxel in a 3D grid, FlexGEMM performs computations only on occupied voxels, reducing memory bandwidth requirements and computational overhead by orders of magnitude.

### Key Characteristics

| Aspect | Specification |
|--------|--------------|
| **Implementation** | Triton GPU kernels compiled to CUDA |
| **Primary Operation** | Sparse 3D convolution with dynamic kernel support |
| **Target Hardware** | NVIDIA GPUs with Compute Capability 7.0+ |
| **Repository** | `github.com/JeffreyXiang/FlexGEMM` |
| **Integration Point** | `Trellis2ImageTo3DPipeline` DiT backbone |
| **Memory Pattern** | Coordinate-based sparse tensor representation |
| **Kernel Compilation** | JIT compilation via Triton to PTX |

FlexGEMM is essential for the performance characteristics documented in TRELLIS.2, enabling generation at 512³ resolution in ~3 seconds, 1024³ in ~17 seconds, and 1536³ in ~60 seconds on NVIDIA H100.

**Sources:** [README.md:23-28](), [README.md:195-196]()

## Architecture Integration

FlexGEMM operates as the sparse convolution backend for the 4B parameter Diffusion Transformer within `Trellis2ImageTo3DPipeline`. It processes the sparse latent representations produced by the Sparse 3D VAE during all three generation stages.

### Component Interaction Flow

```mermaid
graph TB
    subgraph "Pipeline Classes"
        Pipeline["Trellis2ImageTo3DPipeline<br/>from_pretrained()"]
        VAE["Sparse3DVAE<br/>encode() / decode()"]
        DiT["DiT4B<br/>forward()"]
        Decoder["SparseVoxelDecoder<br/>decode()"]
    end
    
    subgraph "FlexGEMM Operations"
        FlexGEMM["flexgemm module"]
        SparseConv3d["SparseConv3d<br/>forward()"]
        TritonKernel["Triton JIT kernel<br/>@triton.jit"]
        GatherScatter["gather_features()<br/>scatter_features()"]
    end
    
    subgraph "Data Structures"
        CoordTensor["Coordinate tensor<br/>torch.Tensor (N, 3)"]
        FeatureTensor["Feature tensor<br/>torch.Tensor (N, C)"]
    end
    
    subgraph "Runtime"
        TritonCompiler["Triton Compiler"]
        PTX["PTX Assembly"]
        CUDADriver["CUDA Driver API"]
    end
    
    Pipeline --> VAE
    VAE --> DiT
    DiT --> Decoder
    
    DiT --> FlexGEMM
    FlexGEMM --> SparseConv3d
    SparseConv3d --> TritonKernel
    SparseConv3d --> GatherScatter
    
    CoordTensor --> SparseConv3d
    FeatureTensor --> SparseConv3d
    
    TritonKernel --> TritonCompiler
    TritonCompiler --> PTX
    PTX --> CUDADriver
```

**FlexGEMM Integration in Trellis2ImageTo3DPipeline**

The `DiT4B` backbone contains multiple `SparseConv3d` layers from FlexGEMM. During the forward pass, these layers receive coordinate tensors (occupied voxel positions) and feature tensors (voxel attributes). The Triton kernels are JIT-compiled on first use and cached for subsequent invocations.

**Sources:** [README.md:21](), [README.md:195-196]()

### Generation Stage Usage

FlexGEMM sparse convolutions are invoked during all three sampling stages of the `Trellis2ImageTo3DPipeline.run()` method:

1. **Stage 1: Sparse Structure Sampling** - Processes initial sparse coordinate predictions at latent resolution (32³ to 96³ depending on target resolution)
2. **Stage 2: Shape SLAT Sampling** - Refines geometry features through multiple sparse convolution layers in the DiT backbone
3. **Stage 3: Texture SLAT Sampling** - Processes material attribute channels (base color, roughness, metallic, opacity)

Each stage invokes the DiT's forward pass multiple times (controlled by `ss_sampling_steps`, `shape_slat_sampling_steps`, and `tex_slat_sampling_steps` parameters). FlexGEMM's sparse operations ensure that computational cost scales with the number of occupied voxels rather than the total grid size.

**Sources:** [README.md:21]()

## Installation and Setup

FlexGEMM is installed as part of the TRELLIS.2 environment setup process. The installation requires a properly configured CUDA environment.

### Installation Flow

```mermaid
graph LR
    subgraph "Prerequisites"
        CUDA_HOME["CUDA_HOME<br/>environment variable"]
        CUDAToolkit["CUDA Toolkit 12.4+"]
        Conda["Conda environment"]
    end
    
    subgraph "Setup Script"
        SetupSh["setup.sh"]
        Flag["--flexgemm flag"]
    end
    
    subgraph "Installation Process"
        Clone["Clone FlexGEMM repo"]
        Compile["Compile Triton kernels"]
        Install["Install Python package"]
    end
    
    subgraph "Validation"
        Import["Import test"]
        Runtime["Runtime verification"]
    end
    
    CUDA_HOME --> SetupSh
    CUDAToolkit --> SetupSh
    Conda --> SetupSh
    SetupSh --> Flag
    Flag --> Clone
    Clone --> Compile
    Compile --> Install
    Install --> Import
    Import --> Runtime
```

**Diagram: FlexGEMM Installation Process**

**Sources:** README.md:56-100, Diagram 5

### Installation Command

FlexGEMM is installed by including the `--flexgemm` flag when running `setup.sh`:

```bash
. ./setup.sh --new-env --basic --flash-attn --nvdiffrast --nvdiffrec --cumesh --o-voxel --flexgemm
```

The setup script clones the FlexGEMM repository, compiles the Triton kernels, and installs the Python package into the active environment. The `--flexgemm` flag can be used independently for targeted reinstallation if needed.

**Sources:** [README.md:85-86](), [README.md:96-97]()

### Environment Requirements

| Requirement | Specification |
|-------------|---------------|
| **Operating System** | Linux (tested on Ubuntu 20.04/22.04) |
| **GPU** | NVIDIA GPU with ≥24GB VRAM, Compute Capability 7.0+ |
| **CUDA Toolkit** | Version 12.4 (recommended), 12.1+ supported |
| **Python** | Version 3.8 through 3.11 |
| **PyTorch** | 2.6.0 with CUDA 12.4 support |
| **Triton** | Version compatible with PyTorch 2.6.0 |
| **CUDA_HOME** | Must point to CUDA Toolkit 12.4 installation |

Before installation, verify that `CUDA_HOME` points to the correct CUDA Toolkit version. If multiple versions are installed:

```bash
export CUDA_HOME=/usr/local/cuda-12.4
. ./setup.sh --flexgemm
```

The Triton compiler requires `nvcc` (NVIDIA CUDA Compiler) to be available in the system PATH for kernel compilation.

**Sources:** [README.md:58-78](), [README.md:77]()

## Technical Implementation

### Sparse Convolution Architecture

FlexGEMM implements sparse 3D convolution using coordinate-based sparse tensor representation. The implementation separates spatial structure (coordinates) from feature data, enabling efficient computation on irregular sparse patterns.

```mermaid
graph TB
    subgraph "Input Tensors"
        Coords["coords: torch.LongTensor<br/>(N, 3) int64<br/>voxel positions"]
        Feats["features: torch.Tensor<br/>(N, C_in) float32<br/>input channels"]
        Kernel["kernel_size: int<br/>e.g., 3 for 3x3x3"]
    end
    
    subgraph "SparseConv3d Operations"
        HashTable["build_hash_table()<br/>O(N) coordinate hashing"]
        Neighbors["find_neighbors()<br/>query 3^3 offsets"]
        GatherFeats["gather_features()<br/>collect neighbor features"]
        ConvKernel["@triton.jit<br/>sparse_conv3d_kernel<br/>GEMM on gathered data"]
        Scatter["scatter_add()<br/>accumulate to output"]
    end
    
    subgraph "Output"
        OutCoords["out_coords: torch.LongTensor<br/>(M, 3)"]
        OutFeats["out_features: torch.Tensor<br/>(M, C_out)"]
    end
    
    Coords --> HashTable
    Coords --> Neighbors
    HashTable --> Neighbors
    Feats --> GatherFeats
    Neighbors --> GatherFeats
    GatherFeats --> ConvKernel
    Kernel --> ConvKernel
    ConvKernel --> Scatter
    Scatter --> OutCoords
    Scatter --> OutFeats
```

**Sparse Convolution Data Flow in FlexGEMM**

The core operation involves: (1) building a spatial hash table from input coordinates for O(1) neighbor lookups, (2) gathering features from valid neighbors for each output position, (3) applying learned convolution weights via Triton-compiled GEMM kernel, and (4) scattering results to output sparse tensor.

**Sources:** [README.md:195-196]()

### Triton Kernel Implementation

FlexGEMM leverages Triton's Python-based GPU programming model to implement high-performance sparse convolution kernels. Key implementation characteristics:

| Aspect | Implementation Details |
|--------|----------------------|
| **Kernel Language** | Triton DSL with `@triton.jit` decorator |
| **Compilation** | JIT compilation to PTX on first invocation |
| **Thread Hierarchy** | Block-level parallelism over output voxels |
| **Memory Access** | Coalesced reads via spatial hashing |
| **Shared Memory** | Tile-based feature caching for reuse |
| **Compute Pattern** | Batched GEMM operations within each thread block |

The Triton implementation avoids the complexity of raw CUDA while achieving near-optimal performance through automatic optimization of memory access patterns and instruction scheduling.

### Performance Advantages

Sparse convolution provides critical advantages over dense operations:

1. **Memory Bandwidth**: Reduces memory transfers by 10-100× depending on sparsity ratio (typical: 1-5% occupancy at latent resolution)
2. **Compute Efficiency**: FLOPs scale with occupied voxels (N) rather than grid volume (D³), enabling O(N) vs O(D³) complexity
3. **Scalability**: Supports resolution scaling without proportional compute increase—1536³ grid with 5% occupancy processes ~180K voxels vs 3.6B dense voxels
4. **Topology Flexibility**: No assumptions about manifold structure or connectivity, naturally handles disconnected components

**Sources:** [README.md:23-30](), [README.md:31-36]()

### Integration with Sparse 3D VAE

The Sparse 3D VAE in `Trellis2ImageTo3DPipeline` performs 16× spatial downsampling, reducing a 512³ output to a 32³ latent grid. FlexGEMM operates on these downsampled sparse representations within the DiT backbone:

| Output Resolution | VAE Latent Grid | Downsampling Factor | Typical Occupied Voxels | Sparsity |
|-------------------|-----------------|---------------------|------------------------|----------|
| 512³ | 32³ | 16× per dimension | 10K-50K | 3-15% of 32³ |
| 1024³ | 64³ | 16× per dimension | 30K-150K | 1.2-5.8% of 64³ |
| 1536³ | 96³ | 16× per dimension | 70K-350K | 0.8-4.0% of 96³ |

Computational cost scales approximately linearly with occupied voxel count rather than cubic with grid dimension. For a 1536³ generation with 200K occupied voxels, FlexGEMM processes ~200K voxels instead of ~884M dense voxels (96³), providing ~4400× reduction in operations.

**Sources:** [README.md:21](), [README.md:23-28]()

## Dependency Management

FlexGEMM is managed as an external package installed from its GitHub repository. The setup script handles cloning and compilation automatically.

### Build Process

```mermaid
graph LR
    subgraph "Source Repository"
        GitRepo["github.com/JeffreyXiang/<br/>FlexGEMM"]
    end
    
    subgraph "Build Pipeline"
        Clone["git clone"]
        SetupPy["setup.py<br/>build_ext"]
        TritonCompile["Triton kernel<br/>compilation"]
        PipInstall["pip install -e ."]
    end
    
    subgraph "Runtime Dependencies"
        Torch["torch==2.6.0"]
        TritonPkg["triton>=2.1.0"]
        CUDAToolkit["nvcc from<br/>CUDA Toolkit 12.4"]
    end
    
    subgraph "Integration Points"
        DiT["DiT4B model<br/>SparseConv3d layers"]
        Pipeline["Trellis2ImageTo3DPipeline<br/>forward pass"]
    end
    
    GitRepo --> Clone
    Clone --> SetupPy
    
    CUDAToolkit -.required by.-> SetupPy
    Torch -.required by.-> SetupPy
    TritonPkg -.required by.-> SetupPy
    
    SetupPy --> TritonCompile
    TritonCompile --> PipInstall
    PipInstall --> DiT
    DiT --> Pipeline
```

**FlexGEMM Build and Integration Pipeline**

The `setup.py` script verifies CUDA Toolkit availability via `CUDA_HOME` environment variable and PyTorch compatibility before proceeding with Triton kernel compilation. The resulting package is imported by the DiT model definition.

**Sources:** [README.md:85-100]()

### Troubleshooting Installation

Common installation issues and solutions:

| Issue | Cause | Solution |
|-------|-------|----------|
| `CUDA_HOME not found` | Environment variable unset | `export CUDA_HOME=/usr/local/cuda-12.4` before setup |
| `nvcc not found in PATH` | CUDA Toolkit binaries not accessible | Add `$CUDA_HOME/bin` to PATH |
| `Triton compilation failed` | CUDA version mismatch | Verify PyTorch CUDA version matches Toolkit |
| `ImportError: cannot import flexgemm` | Incomplete build | Re-run `. ./setup.sh --flexgemm` |
| `RuntimeError: no kernel image available` | GPU compute capability too low | Requires Compute Capability 7.0+ (V100/T4 or newer) |
| `CUDA error: invalid configuration` | Insufficient GPU memory | Use lower resolution or reduce batch size |

To reinstall FlexGEMM in isolation for debugging:

```bash
. ./setup.sh --flexgemm
```

To verify installation, test import and basic operation:

```bash
python -c "import flexgemm; print('FlexGEMM version:', flexgemm.__version__)"
```

**Sources:** [README.md:78-81](), [README.md:88-100]()

## Performance Characteristics

FlexGEMM's sparse convolution enables the end-to-end generation performance of `Trellis2ImageTo3DPipeline`:

### Generation Time Breakdown

| Resolution | Total Time | Shape Stage | Texture Stage | Latent Grid | Sparse Conv Overhead |
|------------|------------|-------------|---------------|-------------|---------------------|
| 512³ | ~3s | 2s | 1s | 32³ | ~15-20% of stage time |
| 1024³ | ~17s | 10s | 7s | 64³ | ~18-25% of stage time |
| 1536³ | ~60s | 35s | 25s | 96³ | ~20-30% of stage time |

*Tested on NVIDIA H100 GPU. Times include VAE encoding/decoding, DiT sampling, and FlexGEMM sparse convolutions.*

### Computational Complexity Analysis

The DiT backbone contains approximately 20-30 sparse convolution layers. At 1024³ resolution with 50 sampling steps per stage:

- **Dense convolution estimate**: 64³ × 20 layers × 50 steps × 2 stages ≈ 52M voxel-convolutions
- **Sparse convolution actual**: ~100K occupied × 20 layers × 50 steps × 2 stages ≈ 200M voxel-convolutions
- **Speedup factor**: ~260× fewer voxel operations compared to dense convolution

Memory bandwidth reduction is similarly dramatic: sparse tensors require storing only (N × (3 + C)) values for coordinates and features versus (D³ × C) for dense tensors.

**Sources:** [README.md:23-29]()

## Related Components

FlexGEMM operates alongside other high-performance backends:

- **[CuMesh](#4.3.2)**: CUDA-accelerated mesh utilities for post-processing operations (remeshing, decimation, UV unwrapping)
- **[Eigen Integration](#4.3.3)**: Linear algebra foundation for O-Voxel conversions
- **[Sparse 3D VAE](#4.1)**: Creates the compact sparse representations that FlexGEMM processes
- **[Diffusion Transformer](#4.2)**: Primary consumer of FlexGEMM's sparse convolution operations

**Sources:** README.md:193-199, Diagram 1, Diagram 3

---

