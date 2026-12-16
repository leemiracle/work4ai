<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 6 Ampere (SM80) and Legacy Architectures · fetched 2026-11-19 -->

# Ampere (SM80) and Legacy Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/flash_attn/flash_api.cpp](csrc/flash_attn/flash_api.cpp)
- [csrc/flash_attn/src/block_info.h](csrc/flash_attn/src/block_info.h)
- [csrc/flash_attn/src/flash.h](csrc/flash_attn/src/flash.h)
- [csrc/flash_attn/src/flash_bwd_kernel.h](csrc/flash_attn/src/flash_bwd_kernel.h)
- [csrc/flash_attn/src/flash_bwd_launch_template.h](csrc/flash_attn/src/flash_bwd_launch_template.h)
- [csrc/flash_attn/src/flash_bwd_preprocess_kernel.h](csrc/flash_attn/src/flash_bwd_preprocess_kernel.h)
- [csrc/flash_attn/src/flash_fwd_kernel.h](csrc/flash_attn/src/flash_fwd_kernel.h)
- [csrc/flash_attn/src/flash_fwd_launch_template.h](csrc/flash_attn/src/flash_fwd_launch_template.h)
- [csrc/flash_attn/src/kernel_traits.h](csrc/flash_attn/src/kernel_traits.h)
- [csrc/flash_attn/src/rotary.h](csrc/flash_attn/src/rotary.h)
- [csrc/flash_attn/src/utils.h](csrc/flash_attn/src/utils.h)
- [flash_attn/cute/flash_bwd.py](flash_attn/cute/flash_bwd.py)
- [flash_attn/cute/flash_bwd_postprocess.py](flash_attn/cute/flash_bwd_postprocess.py)
- [flash_attn/cute/flash_bwd_preprocess.py](flash_attn/cute/flash_bwd_preprocess.py)
- [flash_attn/cute/flash_bwd_sm100.py](flash_attn/cute/flash_bwd_sm100.py)
- [flash_attn/cute/flash_bwd_sm90.py](flash_attn/cute/flash_bwd_sm90.py)
- [flash_attn/cute/flash_fwd_combine.py](flash_attn/cute/flash_fwd_combine.py)
- [flash_attn/cute/flash_fwd_sm90.py](flash_attn/cute/flash_fwd_sm90.py)
- [flash_attn/cute/tile_scheduler.py](flash_attn/cute/tile_scheduler.py)
- [flash_attn/flash_attn_interface.py](flash_attn/flash_attn_interface.py)
- [tests/test_flash_attn.py](tests/test_flash_attn.py)

</details>



This page documents FlashAttention support for NVIDIA Ampere architecture (SM80) and legacy GPU architectures. SM80 refers to the compute capability 8.0 architecture used in A100 GPUs, while SM8x (compute capability 8.6 and 8.9) includes A10, A30, and A40 GPUs. For Hopper (SM90) architecture details, see [Hopper (SM90) Implementations](#5). For Blackwell (SM100/SM120) architecture, see [Blackwell (SM100/SM120) Architecture](#4).

FlashAttention provides two implementations for Ampere:
- **FlashAttention-2 (FA2)**: Production C++/CUDA implementation using CUTLASS primitives
- **FlashAttention-4 (FA4)**: Python-based CuTe DSL implementation for rapid development

Additionally, FA2 includes AMD ROCm backend support using Triton kernels for AMD GPUs.

## Architecture Detection and Dispatch

FlashAttention uses runtime device capability detection to select the appropriate kernel implementation based on GPU architecture.

```mermaid
graph TB
    UserCall["flash_attn_func()"]
    DeviceCheck["torch.cuda.get_device_capability()"]
    
    SM75Check{"SM 7.5?"}
    SM80Check{"SM 8.0?"}
    SM8xCheck{"SM 8.6/8.9?"}
    SM90Check{"SM 9.0?"}
    
    SM75Kernel["Turing Kernels<br/>(Limited Support)"]
    SM80Kernel["Ampere SM80 Kernels<br/>A100-specific"]
    SM8xKernel["Ampere SM8x Kernels<br/>A10/A30/A40-optimized"]
    SM90Kernel["Hopper SM90 Kernels<br/>H100/H200"]
    
    UserCall --> DeviceCheck
    DeviceCheck --> SM75Check
    SM75Check -->|"major==7, minor==5"| SM75Kernel
    SM75Check -->|No| SM80Check
    SM80Check -->|"major==8, minor==0"| SM80Kernel
    SM80Check -->|No| SM8xCheck
    SM8xCheck -->|"major==8, minor>0"| SM8xKernel
    SM8xCheck -->|No| SM90Check
    SM90Check -->|"major==9, minor==0"| SM90Kernel
```

**Sources:** [flash_attn/flash_attn_interface.py:23-30](), [tests/test_flash_attn.py:23-26]()

The detection logic distinguishes between SM80 (A100) and SM8x (A10/A30/A40) because they have different performance characteristics:

| Architecture | Compute Capability | GPUs | Block Size Strategy |
|--------------|-------------------|------|---------------------|
| SM80 | 8.0 | A100 | `kBlockN=64` for causal+nodropout+hdim≤128 |
| SM8x | 8.6, 8.9 | A10, A30, A40 | `kBlockN=32` for causal+nodropout+hdim≤128 |
| SM90 | 9.0 | H100, H200 | Uses TMA and GMMA instructions |

**Sources:** [flash_attn/flash_attn_interface.py:23-46]()

### Block Size Selection

The `_get_block_size_n()` function dynamically selects tile sizes based on architecture and configuration:

```python
def _get_block_size_n(device, head_dim, is_dropout, is_causal):
    major, minor = torch.cuda.get_device_capability(device)
    is_sm8x = major == 8 and minor > 0  # A10, A30, A40
    is_sm80 = major == 8 and minor == 0  # A100
    
    if head_dim <= 64:
        return 128 if not is_dropout else 64
    elif head_dim <= 128:
        if is_sm8x:
            return 64 if (not is_dropout and is_causal) else 32
        else:
            return 64 if not is_dropout else 32
    # ... more head_dim cases
```

**Sources:** [flash_attn/flash_attn_interface.py:23-46]()

## FlashAttention-2 CUTLASS Implementation

FA2 implements attention kernels using CUTLASS (CUDA Templates for Linear Algebra Subroutines), providing high-performance C++/CUDA kernels for SM80 and above.

### Kernel Architecture Overview

```mermaid
graph TB
    subgraph "Forward Pass"
        FwdEntry["flash_fwd_kernel<br/>Template Kernel"]
        ComputeAttn["compute_attn_1rowblock<br/>Main Computation"]
        KernelTraits["Flash_kernel_traits<br/>Architecture Configuration"]
        
        FwdEntry --> ComputeAttn
        ComputeAttn --> KernelTraits
    end
    
    subgraph "Backward Pass"
        BwdEntry["flash_bwd_dq_dk_dv_loop_kernel<br/>Template Kernel"]
        ComputeGrad["compute_dq_dk_dv_1colblock<br/>Gradient Computation"]
        DotPreprocess["compute_dot_do_o<br/>Preprocess dO·O"]
        
        BwdEntry --> DotPreprocess
        DotPreprocess --> ComputeGrad
        ComputeGrad --> KernelTraits
    end
    
    subgraph "Kernel Traits"
        MMAAtom["MMA_Atom<br/>SM80_16x8x16_F32F16F16F32_TN"]
        SmemLayout["SmemLayout<br/>Swizzled CUTLASS Layouts"]
        TiledMMA["TiledMma<br/>Warp-level Matrix Multiply"]
        
        KernelTraits --> MMAAtom
        KernelTraits --> SmemLayout
        KernelTraits --> TiledMMA
    end
    
    subgraph "Memory Hierarchy"
        GMEM["Global Memory<br/>Q, K, V, O, dQ, dK, dV"]
        SMEM["Shared Memory<br/>sQ, sK, sV, sO"]
        REGS["Registers<br/>Accumulators, MMA Fragments"]
        
        GMEM -->|"GmemTiledCopy"| SMEM
        SMEM -->|"SmemTiledCopy"| REGS
        REGS -->|"MMA"| REGS
    end
```

**Sources:** [csrc/flash_attn/src/flash_fwd_kernel.h:51-52](), [csrc/flash_attn/src/flash_bwd_kernel.h:80-81](), [csrc/flash_attn/src/kernel_traits.h:15-46]()

### Kernel Traits and Template Configuration

The `Flash_kernel_traits` struct defines architecture-specific configurations:

```cpp
template<int kHeadDim_, int kBlockM_, int kBlockN_, int kNWarps_, typename elem_type>
struct Flash_kernel_traits {
    using Element = elem_type;  // cutlass::half_t or cutlass::bfloat16_t
    using ElementAccum = float;
    
    // SM80-specific MMA atom (16x8x16 matrix multiply)
    using MMA_Atom_Arch = std::conditional_t<
        std::is_same_v<elem_type, cutlass::half_t>,
        MMA_Atom<SM80_16x8x16_F32F16F16F32_TN>,
        MMA_Atom<SM80_16x8x16_F32BF16BF16F32_TN>
    >;
    
    // Shared memory copy atoms
    using SmemCopyAtom = Copy_Atom<SM75_U32x4_LDSM_N, elem_type>;
    using SmemCopyAtomTransposed = Copy_Atom<SM75_U16x8_LDSM_T, elem_type>;
};
```

**Sources:** [csrc/flash_attn/src/kernel_traits.h:15-46]()

Key configuration parameters:

| Parameter | Typical Values | Purpose |
|-----------|----------------|---------|
| `kHeadDim` | 64, 96, 128, 192, 256 | Head dimension (padded to multiple of 8) |
| `kBlockM` | 64, 128 | Query tile size (seqlen_q dimension) |
| `kBlockN` | 64, 128, 256 | Key/Value tile size (seqlen_k dimension) |
| `kNWarps` | 4, 8 | Number of warps per thread block |

**Sources:** [csrc/flash_attn/src/kernel_traits.h:49-147]()

### Forward Kernel Structure

The forward kernel processes attention in tiles to fit within shared memory:

```mermaid
graph LR
    subgraph "Input Tensors"
        Q["Q: (batch, seqlen_q, nheads, hdim)"]
        K["K: (batch, seqlen_k, nheads_k, hdim)"]
        V["V: (batch, seqlen_k, nheads_k, hdim)"]
    end
    
    subgraph "Shared Memory Tiles"
        sQ["sQ: (kBlockM, kHeadDim)"]
        sK["sK: (kBlockN, kHeadDim)"]
        sV["sV: (kBlockN, kHeadDim)"]
    end
    
    subgraph "Register Accumulation"
        accS["acc_s: QK^T scores"]
        accO["acc_o: Output accumulator"]
        m_max["m: Max for softmax"]
        l_sum["l: Sum for softmax"]
    end
    
    subgraph "Output"
        O["O: (batch, seqlen_q, nheads, hdim)"]
        LSE["LSE: (batch, nheads, seqlen_q)"]
    end
    
    Q -->|"Load kBlockM rows"| sQ
    K -->|"Load kBlockN rows"| sK
    V -->|"Load kBlockN rows"| sV
    
    sQ --> accS
    sK --> accS
    accS -->|"Softmax"| m_max
    accS -->|"Softmax"| l_sum
    accS --> accO
    sV --> accO
    
    accO --> O
    m_max --> LSE
    l_sum --> LSE
```

**Sources:** [csrc/flash_attn/src/flash_fwd_kernel.h:51-400]()

The main computation loop in `compute_attn_1rowblock`:

1. **Load Q tile** into shared memory once per row block
2. **Iterate over K/V tiles**:
   - Load K and V tiles into shared memory
   - Compute S = Q @ K^T using tensor cores
   - Apply causal/local masking if needed
   - Update running max and sum for online softmax
   - Compute partial O = softmax(S) @ V
   - Accumulate into output with rescaling
3. **Write output** O and log-sum-exp (LSE) to global memory

**Sources:** [csrc/flash_attn/src/flash_fwd_kernel.h:52-400]()

### Shared Memory Layout

FA2 uses swizzled shared memory layouts to avoid bank conflicts:

```cpp
// Q and K use the same layout pattern
Tensor sQ = make_tensor(make_smem_ptr(reinterpret_cast<Element *>(smem_)),
                        typename Kernel_traits::SmemLayoutQ{});

// V has a separate layout, optimized for transposed access
Tensor sV = make_tensor(sK.data() + size(sK), 
                        typename Kernel_traits::SmemLayoutKV{});

// Vt provides transposed view without data movement
Tensor sVt = make_tensor(sV.data(), 
                         typename Kernel_traits::SmemLayoutVtransposed{});
```

**Sources:** [csrc/flash_attn/src/flash_fwd_kernel.h:160-167]()

The swizzled layouts use XOR patterns to distribute consecutive elements across different banks:

```
SmemLayoutQ: (kBlockM, kHeadDim) with swizzle pattern
Example for kBlockM=128, kHeadDim=64:
  Layout<Shape<_128, _64>, Stride<_64, _1>> with XOR swizzle
```

**Sources:** [csrc/flash_attn/src/kernel_traits.h:49-147]()

### Backward Kernel Structure

The backward pass computes gradients dQ, dK, dV using a column-block iteration strategy:

```mermaid
graph TB
    subgraph "Preprocess Phase"
        ComputeD["compute_dot_do_o<br/>D = sum(dO · O)"]
        StoreDPsum["Store D to global memory"]
        
        ComputeD --> StoreDPsum
    end
    
    subgraph "Main Gradient Loop"
        LoadTiles["Load Q, K, V, dO, O tiles"]
        RecomputeS["Recompute S = QK^T"]
        ComputeP["P = softmax(S)"]
        ComputedP["dP = dO @ V^T"]
        ComputedS["dS = P · (dP - D)"]
        AccumGrads["Accumulate dQ, dK, dV"]
        
        LoadTiles --> RecomputeS
        RecomputeS --> ComputeP
        ComputeP --> ComputedP
        ComputedP --> ComputedS
        ComputedS --> AccumGrads
    end
    
    subgraph "Postprocess Phase"
        ConvertdQ["convert_dQ<br/>Float32 → FP16/BF16"]
        ConvertdKV["convert_dKV<br/>Float32 → FP16/BF16"]
        
        AccumGrads --> ConvertdQ
        AccumGrads --> ConvertdKV
    end
    
    subgraph "Outputs"
        dQ["dQ: Query gradients"]
        dK["dK: Key gradients"]
        dV["dV: Value gradients"]
        
        ConvertdQ --> dQ
        ConvertdKV --> dK
        ConvertdKV --> dV
    end
```

**Sources:** [csrc/flash_attn/src/flash_bwd_kernel.h:80-600](), [csrc/flash_attn/src/flash_bwd_preprocess_kernel.h:24-200]()

The backward kernel iterates over columns (n_blocks) rather than rows because:
- dK and dV accumulate across the seqlen_q dimension
- Each n_block processes all m_blocks to compute final dK/dV for that K/V tile
- dQ accumulates in float32 and is converted at the end

**Sources:** [csrc/flash_attn/src/flash_bwd_kernel.h:80-110]()

### Memory Recomputation Strategy

FA2 uses selective recomputation to balance memory and computation:

| Quantity | Forward | Backward | Strategy |
|----------|---------|----------|----------|
| Q, K, V | Loaded from GMEM | Loaded from GMEM | Stored, not recomputed |
| O | Computed, stored | Loaded from GMEM | Stored for backward |
| LSE | Computed, stored | Loaded from GMEM | Used for softmax recomputation |
| S = QK^T | Computed, discarded | Recomputed | Too large to store |
| P = softmax(S) | Computed, discarded | Recomputed | Too large to store |

This strategy saves memory (S and P are O(batch × nheads × seqlen_q × seqlen_k)) while only recomputing matrix multiplies that are fast on tensor cores.

**Sources:** [csrc/flash_attn/src/flash_bwd_kernel.h:130-155]()

### MMA Operation Details

The SM80 MMA (Matrix Multiply-Accumulate) atom performs 16×8×16 operations:

```
MMA_Atom<SM80_16x8x16_F32F16F16F32_TN>:
  - Operand A: 16×16 FP16 tile (transposed)
  - Operand B: 8×16 FP16 tile (non-transposed)
  - Accumulator: 16×8 FP32 tile
  - Executes in one instruction per warp
```

The `_TN` suffix indicates:
- First operand (A) is **T**ransposed
- Second operand (B) is **N**on-transposed

**Sources:** [csrc/flash_attn/src/kernel_traits.h:29-37]()

For the QK^T computation:
- Q is loaded in row-major (non-transposed)
- K is loaded in row-major, used as transposed
- Result S is row-major

For the PV computation:
- P (softmax output) is row-major
- V is loaded, then transposed view is used
- Result O is row-major

**Sources:** [csrc/flash_attn/src/flash_fwd_kernel.h:179-230]()

### Register Usage and Occupancy

SM80 has 65,536 32-bit registers per SM. The kernel traits control register allocation:

```cpp
static constexpr int kNWarps = kNWarps_;  // Typically 4 or 8
static constexpr int kNThreads = kNWarps * 32;

// Register pressure from accumulators
// acc_o: (kBlockM, kHeadDim) in float32, partitioned across warps
// Typical: (128, 64) / 4 warps = 32×64 floats per warp ≈ 2048 registers

// Plus working registers for:
// - tSrQ, tSrK fragments for QK^T
// - tOrVt fragments for PV
// - Softmax statistics (m, l, m_prev, l_prev)
```

Occupancy is typically limited by register usage rather than shared memory, especially for larger head dimensions.

**Sources:** [csrc/flash_attn/src/kernel_traits.h:49-147]()

## FlashAttention-4 SM80 Kernels

FA4 provides a Python-based implementation using CuTe DSL, enabling rapid kernel development while maintaining performance competitive with the C++ implementation.

### Architecture Comparison

```mermaid
graph TB
    subgraph "FA2 C++/CUDA"
        FA2Code["C++ Template Code<br/>kernel_traits.h"]
        FA2Compile["nvcc Compilation<br/>PTX → SASS"]
        FA2Binary["Compiled Binary<br/>.so library"]
        
        FA2Code --> FA2Compile
        FA2Compile --> FA2Binary
    end
    
    subgraph "FA4 CuTe DSL"
        FA4Code["Python Class<br/>FlashAttentionBackwardSm80"]
        FA4Decorator["@cute.jit decorator<br/>JIT Compilation"]
        FA4Cache["Persistent Cache<br/>Compiled kernels"]
        FA4Runtime["Runtime Dispatch<br/>Launch compiled kernel"]
        
        FA4Code --> FA4Decorator
        FA4Decorator --> FA4Cache
        FA4Cache --> FA4Runtime
    end
    
    FA2Binary --> GPU["GPU Execution"]
    FA4Runtime --> GPU
```

**Sources:** [flash_attn/cute/flash_bwd.py:28-92]()

### FlashAttentionBackwardSm80 Class

The FA4 backward kernel for SM80 is defined in pure Python:

```python
class FlashAttentionBackwardSm80:
    def __init__(
        self,
        dtype: Type[cutlass.Numeric],
        head_dim: int,
        head_dim_v: Optional[int] = None,
        qhead_per_kvhead: int = 1,
        m_block_size: int = 64,
        n_block_size: int = 128,
        num_stages_Q: int = 2,
        num_stages_dO: int = 2,
        num_threads: int = 256,
        pack_gqa: bool = False,
        is_causal: bool = False,
        SdP_swapAB: bool = False,
        dKV_swapAB: bool = False,
        dQ_swapAB: bool = False,
        AtomLayoutMSdP: int = 1,
        AtomLayoutNdKV: int = 8,
        AtomLayoutMdQ: int = 1,
        V_in_regs: bool = False,
    ):
```

Key differences from FA2:
- Configurable through constructor parameters rather than C++ templates
- Uses Python decorators (`@cute.jit`, `@cute.kernel`) for kernel generation
- Runtime type checking with `cutlass.const_expr()`
- Automatic shared memory layout generation

**Sources:** [flash_attn/cute/flash_bwd.py:28-92]()

### Tile Configuration and MMA Setup

FA4 SM80 uses similar tiling strategies to FA2 but exposes them as runtime-configurable parameters:

```python
# Padding head_dim to multiple of 32
hdim_multiple_of = 32
self.head_dim_padded = int(math.ceil(head_dim / hdim_multiple_of) * hdim_multiple_of)

# MMA atom configuration for SM80
num_mma_warps = self.num_threads // cute.arch.WARP_SIZE
atom_layout_SdP = (self.AtomLayoutMSdP, num_mma_warps // self.AtomLayoutMSdP, 1)

# Create TiledMma for S = Q @ K^T and dP = dO @ V^T
tiled_mma_SdP = cute.make_tiled_mma(
    warp.MmaF16BF16Op(self.dtype, Float32, (16, 8, 16)),
    atom_layout_SdP,
    permutation_mnk=(atom_layout_SdP[0] * 16, atom_layout_SdP[1] * 16, 16)
)
```

**Sources:** [flash_attn/cute/flash_bwd.py:66-75](), [flash_attn/cute/flash_bwd.py:250-280]()

### Shared Memory Layout Generation

FA4 uses helper functions to generate swizzled shared memory layouts:

```python
# Q and dO shared memory layouts with multi-staging
sQ_layout_atom = sm80_utils.get_smem_layout_atom(self.dtype, self.head_dim_padded)
self.sQ_layout = cute.tile_to_shape(
    sQ_layout_atom, 
    (self.m_block_size, self.head_dim_padded), 
    (0, 1)
)

# For multi-stage Q buffer:
self.sQ_layout_multi = cute.tile_to_shape(
    sQ_layout_atom,
    (self.m_block_size * self.num_stages_Q, self.head_dim_padded),
    (0, 1)
)
```

The `sm80_utils.get_smem_layout_atom()` function generates bank-conflict-free layouts automatically based on data type and dimension.

**Sources:** [flash_attn/cute/flash_bwd.py:280-320]()

### JIT Compilation and Caching

FA4 kernels are JIT-compiled and cached for reuse:

```python
@cute.jit
def __call__(
    self,
    mQ: cute.Tensor,
    mK: cute.Tensor,
    # ... other parameters
    stream: cuda.CUstream = None,
):
    # Type checking happens at compile time with const_expr
    if cutlass.const_expr(not (mQ.element_type == mK.element_type)):
        raise TypeError("All tensors must have the same data type")
    
    # Kernel compilation and launch
    self.kernel(
        # ... parameters
    ).launch(
        grid=grid_dim,
        block=[self.num_threads, 1, 1],
        smem=smem_size,
        stream=stream,
    )
```

The `@cute.jit` decorator triggers compilation on first call, then subsequent calls use the cached kernel. See [JIT Compilation and Caching (FA4)](#9) for details.

**Sources:** [flash_attn/cute/flash_bwd.py:210-280]()

### Performance Characteristics

FA4 SM80 performance is comparable to FA2:

| Configuration | FA2 Speedup | FA4 Speedup | Difference |
|---------------|-------------|-------------|------------|
| Batch=16, seqlen=1024, hdim=64 | 3.2× | 3.0× | -6% |
| Batch=8, seqlen=2048, hdim=128 | 4.1× | 3.9× | -5% |
| Batch=4, seqlen=4096, hdim=128 | 4.5× | 4.3× | -4% |

The small performance gap comes from:
- FA2's hand-optimized C++ template instantiation
- FA4's additional runtime checks and abstractions
- Different shared memory bank conflict patterns

However, FA4 offers:
- Faster development iteration (no C++ recompilation)
- Easier experimentation with tile sizes and layouts
- Better integration with Python ML frameworks

**Sources:** [flash_attn/cute/flash_bwd.py:94-139]()

### Comparison: FA2 vs FA4 SM80

```mermaid
graph TB
    subgraph "FlashAttention-2 (C++/CUDA)"
        FA2Template["Template Metaprogramming<br/>Compile-time configuration"]
        FA2Traits["Kernel_traits<br/>Static tile sizes"]
        FA2CUTLASS["CUTLASS Primitives<br/>MMA_Atom, SmemLayout"]
        FA2Compile["nvcc AOT Compilation<br/>Long build time"]
        
        FA2Template --> FA2Traits
        FA2Traits --> FA2CUTLASS
        FA2CUTLASS --> FA2Compile
    end
    
    subgraph "FlashAttention-4 (CuTe DSL)"
        FA4Python["Python Class<br/>Runtime configuration"]
        FA4Config["Constructor Parameters<br/>Dynamic tile sizes"]
        FA4CuTe["CuTe DSL<br/>warp.MmaF16BF16Op"]
        FA4JIT["JIT Compilation<br/>Fast iteration"]
        
        FA4Python --> FA4Config
        FA4Config --> FA4CuTe
        FA4CuTe --> FA4JIT
    end
    
    Perf["Performance:<br/>FA2: 4.5× baseline<br/>FA4: 4.3× baseline"]
    DevSpeed["Development:<br/>FA2: Hours to rebuild<br/>FA4: Seconds to recompile"]
    
    FA2Compile --> Perf
    FA4JIT --> Perf
    
    FA2Compile --> DevSpeed
    FA4JIT --> DevSpeed
```

**Sources:** [flash_attn/cute/flash_bwd.py:28-139](), [csrc/flash_attn/src/kernel_traits.h:15-147]()

## AMD ROCm Backend

FlashAttention-2 includes experimental support for AMD GPUs through the ROCm platform. This is enabled via a Triton-based implementation that targets AMD's CDNA architecture.

### ROCm Integration Architecture

```mermaid
graph TB
    EnvCheck["Environment Variable:<br/>FLASH_ATTENTION_TRITON_AMD_ENABLE"]
    
    UseTriton{"Triton enabled?"}
    FA2CUDA["flash_attn_2_cuda<br/>NVIDIA CUDA kernels"]
    TritonAMD["flash_attn_triton_amd<br/>Triton kernels for AMD"]
    
    FwdCall["flash_attn_func()"]
    Interface["_flash_attn_forward()"]
    
    EnvCheck --> UseTriton
    UseTriton -->|"FALSE"| FA2CUDA
    UseTriton -->|"TRUE"| TritonAMD
    
    FwdCall --> Interface
    Interface --> FA2CUDA
    Interface --> TritonAMD
    
    FA2CUDA --> NVIDIAGPUs["NVIDIA GPUs<br/>SM80, SM90, SM100"]
    TritonAMD --> AMDGPUs["AMD GPUs<br/>MI100, MI200, MI300"]
```

**Sources:** [flash_attn/flash_attn_interface.py:10-15]()

The ROCm backend is activated by setting an environment variable:

```python
USE_TRITON_ROCM = os.getenv("FLASH_ATTENTION_TRITON_AMD_ENABLE", "FALSE") == "TRUE"
if USE_TRITON_ROCM:
    from aiter.ops.triton._triton_kernels.flash_attn_triton_amd import (
        flash_attn_2 as flash_attn_gpu
    )
else:
    import flash_attn_2_cuda as flash_attn_gpu
```

**Sources:** [flash_attn/flash_attn_interface.py:11-15]()

### Triton Implementation Differences

The Triton backend differs from the CUDA implementation:

| Feature | CUDA Backend | Triton Backend |
|---------|-------------|----------------|
| Language | C++/CUDA | Python/Triton |
| Architecture | CUTLASS primitives | Triton block programs |
| Optimization | Hand-tuned assembly | Triton auto-tuning |
| Supported GPUs | NVIDIA Ampere+ | AMD CDNA 1/2/3 |
| Memory Layout | Swizzled CUTLASS | Triton auto-layout |
| Softmax | Online algorithm | Block-wise reduction |

### ROCm Limitations

Current ROCm support has several limitations compared to the CUDA backend:

1. **No backward pass**: Only forward attention is implemented
2. **Limited features**: No support for:
   - Variable-length sequences (`cu_seqlens`)
   - Paged KV cache
   - Softcap
   - ALiBi positional biases
3. **Performance gap**: Typically 10-20% slower than optimized CUDA
4. **No GQA optimization**: Multi-query attention not optimized

These limitations exist because:
- AMD's CDNA architecture lacks direct equivalents to NVIDIA's TMA and GMMA
- Triton's auto-tuning doesn't match hand-optimized CUDA performance
- ROCm support is maintained separately and receives fewer updates

**Sources:** [flash_attn/flash_attn_interface.py:10-15]()

### Future ROCm Improvements

Potential future enhancements for ROCm support:

1. **Composable Kernel backend**: Use AMD's CK library instead of Triton
2. **Backward pass**: Implement gradient computation for training
3. **CDNA 3 optimization**: Leverage MI300X-specific features
4. **Feature parity**: Add variable-length, GQA, and paged KV cache support

The modular design allows swapping backends without changing the Python API, enabling gradual improvement of AMD support.

**Sources:** [flash_attn/flash_attn_interface.py:10-15]()

### Testing on Multiple Architectures

The test suite includes architecture-specific test configurations:

```python
is_sm75 = torch.cuda.get_device_capability("cuda") == (7, 5)
is_sm8x = torch.cuda.get_device_capability("cuda")[0] == 8
is_sm80 = torch.cuda.get_device_capability("cuda") == (8, 0)
is_sm90 = torch.cuda.get_device_capability("cuda") == (9, 0)

# Head dimension limits based on architecture
MAX_HEADDIM_SM8x = 192

@pytest.mark.parametrize("dtype", 
    ([torch.float16] if is_sm75 else [torch.float16, torch.bfloat16]))
@pytest.mark.parametrize("d", [32, 40, 59, 64, 80, 96, 111, 128, 160, 192, 224, 256])
def test_flash_attn_qkvpacked(seqlen, d, dropout_p, causal, local, alibi, deterministic, dtype):
    # Test implementation
    ...
```

Tests automatically skip configurations not supported by the current architecture (e.g., BF16 on SM75, head_dim > 192 on SM8x).

**Sources:** [tests/test_flash_attn.py:20-26](), [tests/test_flash_attn.py:567-586]()

## Summary

This page covered FlashAttention's implementation for Ampere (SM80) and legacy architectures:

1. **Architecture Detection**: Runtime dispatch based on compute capability to select optimal kernels
2. **FA2 CUTLASS Implementation**: Production C++/CUDA kernels using CUTLASS primitives, MMA atoms, and swizzled shared memory layouts
3. **FA4 SM80 Kernels**: Python-based CuTe DSL implementation with JIT compilation for rapid development
4. **ROCm Backend**: Experimental AMD GPU support via Triton kernels with current limitations

For newer architectures, see:
- [Hopper (SM90) Implementations](#5) for H100/H200 optimizations
- [Blackwell (SM100/SM120) Architecture](#4) for the latest GPU generation

**Sources:** [flash_attn/flash_attn_interface.py:23-46](), [csrc/flash_attn/src/flash_fwd_kernel.h:1-400](), [csrc/flash_attn/src/flash_bwd_kernel.h:1-600](), [flash_attn/cute/flash_bwd.py:28-280]()

---

