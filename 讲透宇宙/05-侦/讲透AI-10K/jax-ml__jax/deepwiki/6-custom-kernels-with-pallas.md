<!-- source: DeepWiki mcp.deepwiki.com · repo jax-ml/jax · page 6 Custom Kernels with Pallas · fetched 2026-11-19 -->

# Custom Kernels with Pallas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/jax.experimental.pallas.mosaic_gpu.rst](docs/jax.experimental.pallas.mosaic_gpu.rst)
- [jax/_src/pallas/core.py](jax/_src/pallas/core.py)
- [jax/_src/pallas/mosaic/__init__.py](jax/_src/pallas/mosaic/__init__.py)
- [jax/_src/pallas/mosaic/core.py](jax/_src/pallas/mosaic/core.py)
- [jax/_src/pallas/mosaic/interpret/interpret_pallas_call.py](jax/_src/pallas/mosaic/interpret/interpret_pallas_call.py)
- [jax/_src/pallas/mosaic/lowering.py](jax/_src/pallas/mosaic/lowering.py)
- [jax/_src/pallas/mosaic/pallas_call_registration.py](jax/_src/pallas/mosaic/pallas_call_registration.py)
- [jax/_src/pallas/mosaic/primitives.py](jax/_src/pallas/mosaic/primitives.py)
- [jax/_src/pallas/mosaic_gpu/BUILD](jax/_src/pallas/mosaic_gpu/BUILD)
- [jax/_src/pallas/mosaic_gpu/core.py](jax/_src/pallas/mosaic_gpu/core.py)
- [jax/_src/pallas/mosaic_gpu/lowering.py](jax/_src/pallas/mosaic_gpu/lowering.py)
- [jax/_src/pallas/mosaic_gpu/pallas_call_registration.py](jax/_src/pallas/mosaic_gpu/pallas_call_registration.py)
- [jax/_src/pallas/mosaic_gpu/pipeline.py](jax/_src/pallas/mosaic_gpu/pipeline.py)
- [jax/_src/pallas/mosaic_gpu/primitives.py](jax/_src/pallas/mosaic_gpu/primitives.py)
- [jax/_src/pallas/pallas_call.py](jax/_src/pallas/pallas_call.py)
- [jax/_src/pallas/primitives.py](jax/_src/pallas/primitives.py)
- [jax/_src/pallas/triton/lowering.py](jax/_src/pallas/triton/lowering.py)
- [jax/_src/pallas/triton/pallas_call_registration.py](jax/_src/pallas/triton/pallas_call_registration.py)
- [jax/_src/tpu_custom_call.py](jax/_src/tpu_custom_call.py)
- [jax/experimental/mosaic/gpu/__init__.py](jax/experimental/mosaic/gpu/__init__.py)
- [jax/experimental/mosaic/gpu/core.py](jax/experimental/mosaic/gpu/core.py)
- [jax/experimental/mosaic/gpu/dialect_lowering.py](jax/experimental/mosaic/gpu/dialect_lowering.py)
- [jax/experimental/mosaic/gpu/examples/matmul_blackwell.py](jax/experimental/mosaic/gpu/examples/matmul_blackwell.py)
- [jax/experimental/mosaic/gpu/fragmented_array.py](jax/experimental/mosaic/gpu/fragmented_array.py)
- [jax/experimental/mosaic/gpu/launch_context.py](jax/experimental/mosaic/gpu/launch_context.py)
- [jax/experimental/mosaic/gpu/mma_utils.py](jax/experimental/mosaic/gpu/mma_utils.py)
- [jax/experimental/mosaic/gpu/tcgen05.py](jax/experimental/mosaic/gpu/tcgen05.py)
- [jax/experimental/mosaic/gpu/utils.py](jax/experimental/mosaic/gpu/utils.py)
- [jax/experimental/mosaic/gpu/wgmma.py](jax/experimental/mosaic/gpu/wgmma.py)
- [jax/experimental/pallas/mosaic_gpu.py](jax/experimental/pallas/mosaic_gpu.py)
- [jax/experimental/pallas/ops/gpu/attention_mgpu.py](jax/experimental/pallas/ops/gpu/attention_mgpu.py)
- [jax/experimental/pallas/tpu.py](jax/experimental/pallas/tpu.py)
- [tests/mosaic/gpu_test.py](tests/mosaic/gpu_test.py)
- [tests/pallas/mgpu_attention_test.py](tests/pallas/mgpu_attention_test.py)
- [tests/pallas/mosaic_gpu_test.py](tests/pallas/mosaic_gpu_test.py)
- [tests/pallas/ops_test.py](tests/pallas/ops_test.py)
- [tests/pallas/pallas_test.py](tests/pallas/pallas_test.py)
- [tests/pallas/tpu_ops_test.py](tests/pallas/tpu_ops_test.py)
- [tests/pallas/tpu_pallas_test.py](tests/pallas/tpu_pallas_test.py)

</details>



## Purpose and Scope

This page provides an overview of the Pallas framework for writing custom GPU and TPU kernels in Python. Pallas enables developers to write high-performance kernels with explicit control over memory hierarchy and execution patterns while remaining within JAX's ecosystem. 

For detailed information about specific components:
- Core API and abstractions: see [Pallas Core and API](#6.1)
- TPU-specific features: see [TPU Backend (Mosaic)](#6.2)
- GPU-specific features: see [GPU Backend (Triton and Mosaic GPU)](#6.3)
- TPU compiler infrastructure: see [TPU Compiler Infrastructure](#6.4)

---

## What is Pallas?

Pallas is JAX's framework for writing custom kernels that execute on GPUs and TPUs. Unlike standard JAX operations that are automatically compiled by XLA, Pallas allows fine-grained control over:

- **Memory hierarchy**: Explicit management of different memory spaces (GMEM, SMEM, VMEM, TMEM)
- **Execution grid**: Control over how work is partitioned across hardware
- **Data movement**: Manual control of data transfers between memory levels
- **Hardware-specific features**: Access to specialized instructions (WGMMA, TMA, async operations)

Pallas kernels are written in Python using JAX primitives and are lowered to backend-specific representations (Mosaic for TPU, Triton or Mosaic GPU for NVIDIA GPUs).

**Sources**: [jax/_src/pallas/core.py:1-54](), [jax/_src/pallas/pallas_call.py:1-76]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "User Code"
        A["Python Kernel Function"]
        B["pallas_call invocation"]
    end
    
    subgraph "Pallas Core"
        C["pallas_call_p primitive"]
        D["GridMapping"]
        E["BlockSpec"]
        F["MemorySpace abstractions"]
    end
    
    subgraph "Backend Selection"
        G["TPU Backend"]
        H["GPU Triton Backend"]
        I["GPU Mosaic Backend"]
    end
    
    subgraph "Lowering"
        J["Mosaic TPU Lowering"]
        K["Triton Lowering"]
        L["Mosaic GPU Lowering"]
    end
    
    subgraph "Hardware Execution"
        M["TPU HW<br/>VMEM, SMEM, HBM"]
        N["GPU HW<br/>Registers, SMEM, GMEM"]
        O["GPU HW<br/>TMEM, SMEM, GMEM"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    
    C --> G
    C --> H
    C --> I
    
    G --> J
    H --> K
    I --> L
    
    J --> M
    K --> N
    L --> O
    
    style C fill:#f9f9f9
    style J fill:#f9f9f9
    style K fill:#f9f9f9
    style L fill:#f9f9f9
```

**Diagram: Pallas Architecture - From User Code to Hardware**

**Sources**: [jax/_src/pallas/pallas_call.py:75-89](), [jax/_src/pallas/core.py:1-100]()

---

## Memory Hierarchy

Pallas exposes different memory spaces that correspond to hardware memory levels. Understanding these is crucial for writing efficient kernels.

| Memory Space | Hardware | Speed | Size | Typical Use |
|--------------|----------|-------|------|-------------|
| `GMEM` (Global Memory) | GPU DRAM / TPU HBM | Slowest | Largest (GB) | Input/output buffers |
| `SMEM` (Shared Memory) | GPU Shared Memory / TPU SMEM | Fast | Medium (KB) | Block-level collaboration |
| `VMEM` (Vector Memory) | TPU Vector Memory | Very Fast | Small (MB) | TPU vector operations |
| `TMEM` (Tensor Memory) | GPU Tensor Memory (Hopper+) | Very Fast | Small (KB) | Tensor Core accumulation |
| `REGS` (Registers) | Thread registers | Fastest | Tiny | Thread-local computation |

**Memory Space Definitions**:
- TPU: [jax/_src/pallas/mosaic/core.py:86-90]()
- GPU: [jax/_src/pallas/mosaic_gpu/core.py:56-67]()

```mermaid
graph LR
    subgraph "GPU Memory Hierarchy"
        GPU_GMEM["GMEM<br/>Global Memory<br/>~GB"]
        GPU_SMEM["SMEM<br/>Shared Memory<br/>~100KB"]
        GPU_TMEM["TMEM<br/>Tensor Memory<br/>Hopper+ only"]
        GPU_REGS["REGS<br/>Registers<br/>per thread"]
        
        GPU_GMEM --> GPU_SMEM
        GPU_SMEM --> GPU_REGS
        GPU_SMEM --> GPU_TMEM
    end
    
    subgraph "TPU Memory Hierarchy"
        TPU_HBM["HBM<br/>High Bandwidth Memory<br/>~GB"]
        TPU_VMEM["VMEM<br/>Vector Memory<br/>~MB"]
        TPU_SMEM["SMEM<br/>Scalar Memory<br/>~KB"]
        
        TPU_HBM --> TPU_VMEM
        TPU_HBM --> TPU_SMEM
    end
```

**Diagram: Memory Hierarchy on GPU and TPU**

**Sources**: [jax/_src/pallas/mosaic/core.py:86-93](), [jax/_src/pallas/mosaic_gpu/core.py:1-67]()

---

## Core Abstractions

### GridMapping and BlockSpec

Pallas uses a **grid-and-block** execution model similar to CUDA:

- **Grid**: Defines how many parallel program instances (blocks) execute
- **BlockSpec**: Defines which portion of an array each block accesses
- **GridMapping**: Maps grid indices to block specifications for each operand

```mermaid
graph TB
    subgraph "Execution Grid"
        G00["Block (0,0)"]
        G01["Block (0,1)"]
        G10["Block (1,0)"]
        G11["Block (1,1)"]
    end
    
    subgraph "Input Array"
        I0["Block 0<br/>rows 0-127"]
        I1["Block 1<br/>rows 128-255"]
    end
    
    subgraph "Output Array"
        O00["Block (0,0)<br/>rows 0-127<br/>cols 0-127"]
        O01["Block (0,1)<br/>rows 0-127<br/>cols 128-255"]
        O10["Block (1,0)<br/>rows 128-255<br/>cols 0-127"]
        O11["Block (1,1)<br/>rows 128-255<br/>cols 128-255"]
    end
    
    G00 --> |"index_map(0,0)"| O00
    G01 --> |"index_map(0,1)"| O01
    G10 --> |"index_map(1,0)"| O10
    G11 --> |"index_map(1,1)"| O11
    
    G00 --> |"reads"| I0
    G10 --> |"reads"| I1
```

**Diagram: Grid and Block Mapping**

**Key Classes**:
- `GridMapping`: [jax/_src/pallas/core.py:800-900]()
- `BlockSpec`: [jax/_src/pallas/core.py:600-750]()
- `BlockMapping`: [jax/_src/pallas/core.py:450-590]()

**Sources**: [jax/_src/pallas/core.py:450-900]()

---

## The pallas_call API

The primary entry point for Pallas is the `pallas_call` function (or its backend-specific variants).

### Basic Structure

```python
# Conceptual example (not executable)
def kernel(x_ref, y_ref, output_ref):
    # x_ref, y_ref are input references (read-only)
    # output_ref is output reference (write)
    x = x_ref[:]           # Read from GMEM
    y = y_ref[:]
    output_ref[:] = x + y  # Write to GMEM

result = pl.pallas_call(
    kernel,
    out_shape=jax.ShapeDtypeStruct((128,), jnp.float32),
    grid=(1,)              # Single block
)(x, y)
```

### Key Components

| Parameter | Type | Purpose |
|-----------|------|---------|
| `kernel` | Callable | The kernel function to execute |
| `out_shape` | ShapeDtypeStruct or tuple | Shape/dtype of outputs |
| `in_specs` | BlockSpec or list | How inputs are blocked |
| `out_specs` | BlockSpec or list | How outputs are blocked |
| `grid` | int or tuple | Number of parallel invocations |
| `compiler_params` | CompilerParams | Backend-specific parameters |
| `input_output_aliases` | dict | Input-output buffer aliasing |

**Sources**: [jax/_src/pallas/pallas_call.py:400-600]()

### Reference Parameters

Kernel functions receive **references** (`Ref` types) rather than arrays:

- **Input references**: Read-only views of input arrays
- **Output references**: Write-only views of output arrays
- **Scratch references**: Temporary memory in SMEM/VMEM

```mermaid
graph LR
    subgraph "Host Memory"
        H_IN["Input Array"]
        H_OUT["Output Array"]
    end
    
    subgraph "Kernel Execution"
        K_IN_REF["x_ref<br/>AbstractRef"]
        K_OUT_REF["output_ref<br/>AbstractRef"]
        K_COMPUTE["Kernel Computation"]
        
        K_IN_REF --> K_COMPUTE
        K_COMPUTE --> K_OUT_REF
    end
    
    H_IN -.->|"bound to"| K_IN_REF
    K_OUT_REF -.->|"written to"| H_OUT
```

**Diagram: Reference-Based Kernel Interface**

**Sources**: [jax/_src/pallas/core.py:200-350](), [jax/_src/state/types.py:1-100]()

---

## Kernel Definition Pattern

### Typical Kernel Structure

```python
# Example pattern (conceptual)
def matmul_kernel(x_ref, y_ref, out_ref):
    # 1. Load inputs from GMEM to local memory
    x_block = x_ref[...]
    y_block = y_ref[...]
    
    # 2. Compute
    result = jnp.dot(x_block, y_block)
    
    # 3. Store result back to GMEM
    out_ref[...] = result
```

### Key Operations

| Operation | Purpose | Example |
|-----------|---------|---------|
| `ref[...]` | Read from reference | `x = x_ref[:]` |
| `ref[...] = val` | Write to reference | `out_ref[:] = result` |
| `pl.load()` | Explicit load (GPU) | `x = pl.load(x_ref, ...)` |
| `pl.store()` | Explicit store (GPU) | `pl.store(out_ref, result)` |
| `pl.dot()` | Matrix multiplication | `c = pl.dot(a, b)` |
| `pl.program_id(axis)` | Get grid index | `i = pl.program_id(0)` |

**Sources**: [jax/_src/pallas/primitives.py:1-300]()

---

## Backend Differences

Pallas supports multiple backends, each with different capabilities and programming models.

### Backend Comparison

| Feature | TPU (Mosaic) | GPU (Triton) | GPU (Mosaic) |
|---------|--------------|--------------|--------------|
| **Primary Memory** | VMEM | SMEM | SMEM + TMEM |
| **Target Hardware** | Google TPU | NVIDIA GPU (all) | NVIDIA Hopper+ |
| **Async Operations** | Yes (DMA) | Limited | Yes (TMA, TensorCore) |
| **Semaphores** | Yes | No | Yes (Barriers) |
| **Layout Control** | Implicit | Limited | Explicit (FragmentedArray) |
| **Tensor Core Access** | Native | Via primitives | Explicit (WGMMA) |

**Backend Selection**:
- Automatic based on device type
- Override via `compiler_params` parameter
- [jax/_src/pallas/pallas_call.py:200-250]()

```mermaid
graph TB
    subgraph "Pallas Call"
        PC["pallas_call_p.bind"]
    end
    
    subgraph "Backend Detection"
        BD["Backend Selection"]
        BD_TPU["is TPU?"]
        BD_GPU["is GPU?"]
        BD_TRITON["use Triton?"]
        BD_MGPU["use Mosaic GPU?"]
    end
    
    subgraph "Lowering Rules"
        LR_TPU["mosaic.lowering.lower_jaxpr_to_module"]
        LR_TRITON["triton.lowering.lower_jaxpr_to_triton_module"]
        LR_MGPU["mosaic_gpu.lowering.lower_jaxpr_to_module"]
    end
    
    PC --> BD
    BD --> BD_TPU
    BD --> BD_GPU
    
    BD_TPU -->|"Yes"| LR_TPU
    BD_GPU -->|"Yes"| BD_TRITON
    BD_TRITON -->|"Yes"| LR_TRITON
    BD_TRITON -->|"No"| BD_MGPU
    BD_MGPU -->|"Yes"| LR_MGPU
```

**Diagram: Backend Selection and Lowering**

**Sources**: [jax/_src/pallas/pallas_call.py:200-300](), [jax/_src/pallas/mosaic/lowering.py:1-50](), [jax/_src/pallas/triton/lowering.py:1-50](), [jax/_src/pallas/mosaic_gpu/lowering.py:1-50]()

---

## GPU Backend: FragmentedArray

On GPU with Mosaic backend, data in registers and tensor memory is represented as **FragmentedArray**, which provides explicit control over data layout.

```mermaid
graph TB
    subgraph "FragmentedArray"
        FA["FragmentedArray<br/>shape: (128, 128)<br/>dtype: float32"]
        FA_REG["registers<br/>ndarray of ir.Value"]
        FA_LAYOUT["layout<br/>TiledLayout"]
        FA_SHAPE["shape<br/>logical shape"]
        
        FA --> FA_REG
        FA --> FA_LAYOUT
        FA --> FA_SHAPE
    end
    
    subgraph "Operations"
        OP_LOAD["load_strided<br/>load_tiled"]
        OP_STORE["store_untiled<br/>store_tiled"]
        OP_ARITH["Arithmetic ops<br/>+, -, *, /"]
        OP_LAYOUT["to_layout<br/>layout_cast"]
    end
    
    FA --> OP_LOAD
    FA --> OP_STORE
    FA --> OP_ARITH
    FA --> OP_LAYOUT
```

**Diagram: FragmentedArray Structure**

**Key Layouts**:
- `WGMMA_LAYOUT`: Layout for tensor core operations
- `WGMMA_ROW_LAYOUT`, `WGMMA_COL_LAYOUT`: Specialized WGMMA layouts
- Custom tiled layouts with swizzling

**Sources**: [jax/experimental/mosaic/gpu/fragmented_array.py:1-100](), [jax/experimental/mosaic/gpu/fragmented_array.py:300-450]()

---

## TPU Backend: Async Operations and Semaphores

TPU kernels can use asynchronous DMA operations with semaphores for synchronization.

```mermaid
graph LR
    subgraph "Async Copy Pattern"
        START["Start DMA<br/>HBM -> VMEM"]
        SEM_SIGNAL["Semaphore Signal"]
        COMPUTE["Compute on<br/>previous data"]
        SEM_WAIT["Semaphore Wait"]
        USE["Use copied data"]
        
        START --> SEM_SIGNAL
        SEM_SIGNAL --> COMPUTE
        COMPUTE --> SEM_WAIT
        SEM_WAIT --> USE
    end
```

**Diagram: TPU Asynchronous Copy with Semaphore**

**Key Primitives**:
- `pltpu.async_copy()`: Initiate async copy
- `pltpu.async_remote_copy()`: Copy between devices
- `pltpu.semaphore_signal()`: Signal completion
- `pltpu.semaphore_wait()`: Wait for completion

**Sources**: [jax/_src/pallas/mosaic/primitives.py:1-200](), [jax/experimental/pallas/tpu.py:1-100]()

---

## Common Patterns

### Pattern 1: Simple Elementwise Operation

```python
# Conceptual example
@pl.pallas_call(
    out_shape=jax.ShapeDtypeStruct(shape, dtype),
    grid=(num_blocks,)
)
def add_kernel(x_ref, y_ref, out_ref):
    out_ref[:] = x_ref[:] + y_ref[:]
```

### Pattern 2: Blocked Matrix Multiplication

```python
# Conceptual example with tiling
@pl.pallas_call(
    in_specs=[
        pl.BlockSpec((block_m, K), lambda i, j: (i, 0)),
        pl.BlockSpec((K, block_n), lambda i, j: (0, j)),
    ],
    out_specs=pl.BlockSpec((block_m, block_n), lambda i, j: (i, j)),
    grid=(M // block_m, N // block_n)
)
def matmul_kernel(x_ref, y_ref, out_ref):
    # Accumulate partial results
    acc = jnp.zeros(out_ref.shape)
    for k in range(num_k_blocks):
        x_block = x_ref[:, k*block_k:(k+1)*block_k]
        y_block = y_ref[k*block_k:(k+1)*block_k, :]
        acc += pl.dot(x_block, y_block)
    out_ref[:] = acc
```

**Example Sources**: [tests/pallas/pallas_test.py:73-98](), [tests/pallas/ops_test.py:1-100]()

### Pattern 3: Using Scratch Memory

```python
# Conceptual example
@pl.pallas_call(
    out_shape=output_spec,
    scratch_shapes=[
        pl.SMEM((scratch_size,), dtype)  # GPU
        # or pltpu.VMEM((scratch_size,), dtype)  # TPU
    ]
)
def kernel_with_scratch(x_ref, out_ref, scratch_ref):
    # Use scratch_ref for intermediate computations
    scratch_ref[:] = process(x_ref[:])
    out_ref[:] = finalize(scratch_ref[:])
```

**Sources**: [jax/_src/pallas/core.py:1000-1100]()

---

## Integration with JAX Transformations

Pallas kernels work with JAX transformations:

- **`jax.jit`**: Always JIT compiled (Pallas itself is JIT-based)
- **`jax.grad`**: Can differentiate through kernels (with limitations)
- **`jax.vmap`**: Can be vmapped over batch dimensions
- **`shard_map`**: Can be used within distributed computations

```mermaid
graph LR
    subgraph "JAX Transformations"
        JIT["jax.jit"]
        GRAD["jax.grad"]
        VMAP["jax.vmap"]
        SHARD["shard_map"]
    end
    
    subgraph "Pallas Kernels"
        KERNEL["pallas_call"]
    end
    
    JIT -.->|"always applied"| KERNEL
    GRAD -.->|"custom rules"| KERNEL
    VMAP -.->|"batching rules"| KERNEL
    SHARD -.->|"mesh integration"| KERNEL
```

**Diagram: JAX Transformation Integration**

**Sources**: [jax/_src/pallas/pallas_call.py:500-700]()

---

## Lowering Pipeline

```mermaid
graph TB
    subgraph "Python"
        PY_KERNEL["Kernel Function"]
        PY_CALL["pallas_call"]
    end
    
    subgraph "JAX IR"
        JAX_PRIM["pallas_call_p primitive"]
        JAX_JAXPR["Jaxpr with state effects"]
    end
    
    subgraph "Backend Lowering"
        BE_TPU["Mosaic TPU"]
        BE_TRITON["Triton"]
        BE_MGPU["Mosaic GPU"]
    end
    
    subgraph "MLIR"
        MLIR_TPU["TPU Dialect + Vector"]
        MLIR_TRITON["Triton Dialect"]
        MLIR_MGPU["Mosaic GPU Dialect"]
    end
    
    subgraph "Code Generation"
        CG_TPU["Mosaic Compiler"]
        CG_TRITON["Triton Compiler"]
        CG_MGPU["Mosaic GPU Compiler"]
    end
    
    subgraph "Hardware"
        HW_TPU["TPU Executable"]
        HW_GPU["PTX/CUBIN"]
    end
    
    PY_KERNEL --> PY_CALL
    PY_CALL --> JAX_PRIM
    JAX_PRIM --> JAX_JAXPR
    
    JAX_JAXPR --> BE_TPU
    JAX_JAXPR --> BE_TRITON
    JAX_JAXPR --> BE_MGPU
    
    BE_TPU --> MLIR_TPU
    BE_TRITON --> MLIR_TRITON
    BE_MGPU --> MLIR_MGPU
    
    MLIR_TPU --> CG_TPU
    MLIR_TRITON --> CG_TRITON
    MLIR_MGPU --> CG_MGPU
    
    CG_TPU --> HW_TPU
    CG_TRITON --> HW_GPU
    CG_MGPU --> HW_GPU
```

**Diagram: Pallas Lowering Pipeline**

**Sources**: [jax/_src/pallas/pallas_call.py:75-200](), [jax/_src/pallas/mosaic/lowering.py:727-800](), [jax/_src/pallas/triton/lowering.py:302-373](), [jax/_src/pallas/mosaic_gpu/lowering.py:1-100]()

---

## Summary

Pallas provides a Python-based framework for writing custom kernels with the following key features:

| Aspect | Description |
|--------|-------------|
| **API Entry** | `pallas_call` primitive (via `pl.pallas_call()`) |
| **Execution Model** | Grid-and-block with explicit memory hierarchy |
| **Memory Spaces** | GMEM, SMEM, VMEM (TPU), TMEM (GPU Hopper+), REGS |
| **Backends** | TPU (Mosaic), GPU (Triton), GPU (Mosaic) |
| **Key Abstractions** | `GridMapping`, `BlockSpec`, references (`Ref`) |
| **Integration** | Works with JAX transformations (jit, grad, vmap) |

For implementation details:
- Core API: [Pallas Core and API](#6.1)
- TPU specifics: [TPU Backend (Mosaic)](#6.2)
- GPU specifics: [GPU Backend (Triton and Mosaic GPU)](#6.3)
- Compiler infrastructure: [TPU Compiler Infrastructure](#6.4)

**Sources**: [jax/_src/pallas/core.py:1-100](), [jax/_src/pallas/pallas_call.py:1-150](), [jax/experimental/pallas/mosaic_gpu.py:1-50](), [jax/experimental/pallas/tpu.py:1-50]()

---

