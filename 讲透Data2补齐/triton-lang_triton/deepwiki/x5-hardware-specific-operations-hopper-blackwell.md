<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · extra page Hardware-Specific Operations (Hopper, Blackwell) · fetched 2026-11-22 -->

# Hardware-Specific Operations (Hopper, Blackwell)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/examples/gluon/03-matmul-multicta.py](python/examples/gluon/03-matmul-multicta.py)
- [python/examples/gluon/04-2cta-block-scale-matmul.py](python/examples/gluon/04-2cta-block-scale-matmul.py)
- [python/src/gluon_ir.cc](python/src/gluon_ir.cc)
- [python/test/gluon/test_core.py](python/test/gluon/test_core.py)
- [python/test/gluon/test_frontend.py](python/test/gluon/test_frontend.py)
- [python/test/gluon/test_lowerings.py](python/test/gluon/test_lowerings.py)
- [python/triton/experimental/gluon/language/__init__.py](python/triton/experimental/gluon/language/__init__.py)
- [python/triton/experimental/gluon/language/_core.py](python/triton/experimental/gluon/language/_core.py)
- [python/triton/experimental/gluon/language/_layouts.py](python/triton/experimental/gluon/language/_layouts.py)
- [python/triton/experimental/gluon/language/_semantic.py](python/triton/experimental/gluon/language/_semantic.py)
- [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py](python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py)
- [python/triton/experimental/gluon/language/nvidia/blackwell/clc.py](python/triton/experimental/gluon/language/nvidia/blackwell/clc.py)
- [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py](python/triton/experimental/gluon/language/nvidia/hopper/__init__.py)
- [python/tutorials/gluon/12-cluster-launch-control.py](python/tutorials/gluon/12-cluster-launch-control.py)
- [python/tutorials/gluon/14-multicta.py](python/tutorials/gluon/14-multicta.py)
- [test/Conversion/clc_to_llvm.mlir](test/Conversion/clc_to_llvm.mlir)
- [test/Conversion/tma_multicast_to_llvm.mlir](test/Conversion/tma_multicast_to_llvm.mlir)

</details>



## Purpose and Scope

This document describes Gluon's hardware-specific APIs for NVIDIA Hopper (SM90) and Blackwell (SM100) GPU architectures. These APIs provide direct access to advanced hardware features including TMA (Tensor Memory Accelerator), TMEM (Tensor Memory), TCGen5 (Tensor Core Generation 5), and enhanced synchronization primitives like mbarriers and Cluster Launch Control (CLC).

For general Gluon type system and memory descriptors, see [Gluon Type System and Memory Descriptors](#2.6.1). For backend-specific compilation and code generation, see [NVIDIA CUDA Backend](#5.6).

Sources: [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:1-23](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:1-45]()

---

## Architecture Feature Overview

The following diagram maps high-level hardware features to their corresponding Gluon API entities across architecture generations, bridging architectural concepts to code symbols.

### Feature Mapping and Code Entity Space Diagram
```mermaid
graph TB
    subgraph "AmpereBackend[SM80+]"
        A1["async_copy<br/>triton.experimental.gluon.language.nvidia.ampere.async_copy"]
        A2["mbarrier<br/>ampere.mbarrier"]
        A3["mma_v2<br/>ampere.mma_v2"]
    end
    
    subgraph "HopperBackend[SM90]"
        H1["tma<br/>hopper.tma"]
        H2["warpgroup_mma<br/>hopper.warpgroup_mma"]
        H3["mbarrier.expect<br/>hopper.mbarrier"]
        H4["fence_async_shared<br/>hopper.fence_async_shared"]
        H5["cluster<br/>hopper.cluster"]
    end
    
    subgraph "BlackwellBackend[SM100]"
        B1["allocate_tensor_memory<br/>blackwell.allocate_tensor_memory"]
        B2["tcgen05_mma<br/>blackwell.tcgen05_mma"]
        B3["tcgen05_mma_scaled<br/>blackwell.tcgen05_mma_scaled"]
        B4["tcgen05_commit<br/>blackwell.tcgen05_commit"]
        B5["TensorMemoryLayout<br/>blackwell.TensorMemoryLayout"]
        B6["clc<br/>blackwell.clc"]
    end
    
    A1 --> H1
    A2 --> H3
    A3 --> H2
    H1 --> B1
    H2 --> B2
    H3 --> B4
    H5 --> B6
```
Sources: [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:11-21](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:21-35](), [python/test/gluon/test_core.py:31-49]()

---

## Hopper Architecture Support

### TMA (Tensor Memory Accelerator)

TMA enables efficient bulk data transfers between global memory and shared memory using hardware-managed descriptors. The API is located in `triton.experimental.gluon.language.nvidia.hopper.tma`.

#### TMA Operations

| Operation | Description | Synchronization |
|-----------|-------------|-----------------|
| `tma.async_copy_global_to_shared` | Copy from global to shared memory | MBarrier-driven |
| `tma.async_copy_shared_to_global` | Copy from shared to global memory | `tma.store_wait()` |
| `tma.make_tensor_descriptor` | Create device-side descriptor | Immediate |
| `tma.store_wait` | Wait for TMA stores to complete | Blocking |

Sources: [python/triton/experimental/gluon/language/nvidia/hopper/tma.py:12-31](), [python/test/gluon/test_core.py:87-111]()

#### TMA Descriptor Creation

TMA descriptors can be created on the host (for kernel arguments) or dynamically on the device.

**Host-side creation** (via `TensorDescriptor`):
```python
# Example from test_core.py
desc = gluon.nvidia.hopper.TensorDescriptor.from_tensor(
    tensor,                  # PyTorch tensor
    [16, 16],               # Block shape
    layout                  # Shared memory layout
)
```
[python/test/gluon/test_core.py:45-46](), [python/test/gluon/test_core.py:12-12]()

**Device-side creation** (via `tma.make_tensor_descriptor`):
```python
input_desc = tma.make_tensor_descriptor(
    input_ptr,
    shape=[XBLOCK, XBLOCK],
    strides=[XBLOCK, 1],
    block_shape=[XBLOCK, XBLOCK],
    layout=smem_layout,
)
```
Sources: [python/triton/experimental/gluon/language/nvidia/hopper/tma.py:30-30](), [python/test/gluon/test_core.py:326-334]()

### Warpgroup MMA Operations

Hopper introduces `warpgroup_mma` which executes Tensor Core operations at the warpgroup level (128 threads) asynchronously.

| Function | Purpose | Returns |
|----------|---------|---------|
| `warpgroup_mma` | Perform warpgroup MMA | `tensor` (sync) or `warpgroup_mma_accumulator` (async) |
| `warpgroup_mma_wait` | Wait for async MMA completion | Updated tensors |
| `warpgroup_mma_init` | Convert tensor to accumulator | `warpgroup_mma_accumulator` |

Sources: [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:98-149](), [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:153-171]()

---

## Blackwell Architecture Support

### Tensor Memory (TMEM)

Blackwell introduces Tensor Memory (TMEM), a dedicated on-chip memory for matrix multiplication accumulators and scaling factors.

#### TMEM Data Flow and Code Entity Interaction
```mermaid
graph LR
    subgraph "GlobalMemory"
        GM["Global Tensors & Scales"]
    end
    subgraph "SharedMemory"
        SM["tma.async_copy_global_to_shared"]
    end
    subgraph "TensorMemory"
        TM_ACC["allocate_tensor_memory"]
        TM_SCALE["TensorMemoryScalesLayout"]
    end
    subgraph "Registers"
        REG["tensor.store / convert_layout"]
    end

    GM --"tma.async_copy"--> SM
    GM --"TMA Load Scales"--> TM_SCALE
    SM --"tcgen05_mma"--> TM_ACC
    TM_SCALE --"tcgen05_mma_scaled"--> TM_ACC
    TM_ACC --"tmem_load / inline_asm"--> REG
```
Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:39-60](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:207-240](), [python/test/gluon/test_core.py:66-73]()

#### TMEM Allocation and Layout
TMEM is allocated using `allocate_tensor_memory`. It requires a `TensorMemoryLayout` which defines block dimensions and CTA distribution.

```python
# From test_frontend.py and test_core.py
tmem_layout = TensorMemoryLayout(block=[128, 128], col_stride=1)
acc_tmem = allocate_tensor_memory(ttgl.float32, [128, 128], tmem_layout)
```
Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:128-150](), [python/test/gluon/test_core.py:103-103]()

### TCGen5 MMA Operations

TCGen5 is the Blackwell Tensor Core engine. It supports standard MMA and hardware-accelerated FP8 scaling.

| Operation | Description |
|-----------|-------------|
| `tcgen05_mma` | Standard MMA using TMEM accumulators. |
| `tcgen05_mma_scaled` | MMA with hardware-applied FP8 scales from TMEM. |
| `tcgen05_commit` | Synchronizes multicast descriptors across CTAs. |
| `tcgen05_copy` | Direct TMEM-to-TMEM copy. |

Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:361-385](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:417-452](), [python/triton/experimental/gluon/language/nvidia/blackwell/__init__.py:485-502]()

### Cluster Launch Control (CLC)

CLC provides hardware-accelerated tile scheduling and synchronization across CTA clusters.

```python
# From 03-matmul-multicta.py
clc_sched = clc.ClcTileSchedulerConsumer(
    clc_result_buffers=smem_clc_results,
    clc_barriers=smem_clc_barriers,
    ...
)
```
Sources: [python/triton/experimental/gluon/language/nvidia/blackwell/clc.py:12-30](), [python/examples/gluon/03-matmul-multicta.py:191-205]()

---

## Synchronization and Barriers

### MBarrier Operations

MBarriers are the primary synchronization primitive for asynchronous operations (TMA, CP.ASYNC).

```mermaid
sequenceDiagram
    participant T as Thread[tl_core]
    participant B as MBarrier[mbarrier.init]
    participant H as Hardware[tma.async_copy]

    T->>B: mbarrier.init(count=1)
    T->>B: mbarrier.expect(bytes=1024)
    T->>H: tma.async_copy(..., barrier=B)
    Note over H: Transferring data asynchronously...
    H-->>B: signal completion
    T->>B: mbarrier.wait(phase=0)
    Note over T: Data visible in shared memory
```
Sources: [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:19-47](), [python/test/gluon/test_core.py:154-158]()

#### MBarrier API Summary
- `mbarrier.init`: Initializes the arrival count. [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:19-23]()
- `mbarrier.expect`: Increments the transaction tracking for TMA. [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:26-31]()
- `mbarrier.arrive`: Manual arrival at the barrier. [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:34-39]()
- `mbarrier.wait`: Blocks until the barrier reaches the specified phase. [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:42-47]()

### Fence Operations
- `fence_async_shared`: Ensures that previous asynchronous shared memory operations are visible. [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:30-38]()
- `fence_init_release_cluster`: Specifically used for cluster-wide barrier initialization. [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:49-51]()

Sources: [python/triton/experimental/gluon/language/nvidia/hopper/__init__.py:30-38](), [python/triton/experimental/gluon/language/nvidia/hopper/mbarrier.py:49-51]()

---

