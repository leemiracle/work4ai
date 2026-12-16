<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/whisper.cpp · extra page CANN Backend · fetched 2026-11-19 -->

# CANN Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ggml/include/ggml-cann.h](ggml/include/ggml-cann.h)
- [ggml/src/ggml-cann/CMakeLists.txt](ggml/src/ggml-cann/CMakeLists.txt)
- [ggml/src/ggml-cann/acl_tensor.cpp](ggml/src/ggml-cann/acl_tensor.cpp)
- [ggml/src/ggml-cann/acl_tensor.h](ggml/src/ggml-cann/acl_tensor.h)
- [ggml/src/ggml-cann/aclnn_ops.cpp](ggml/src/ggml-cann/aclnn_ops.cpp)
- [ggml/src/ggml-cann/aclnn_ops.h](ggml/src/ggml-cann/aclnn_ops.h)
- [ggml/src/ggml-cann/common.h](ggml/src/ggml-cann/common.h)
- [ggml/src/ggml-cann/ggml-cann.cpp](ggml/src/ggml-cann/ggml-cann.cpp)

</details>



The CANN (Compute Architecture for Neural Networks) backend provides hardware acceleration support for Huawei Ascend NPUs within the GGML framework. This backend implements the GGML backend interface using Huawei's ACL (Ascend Computing Language) and ACLNN (ACL Neural Network) APIs to execute tensor operations on Ascend devices, featuring optimized memory pools, NZ weight layouts, and ACL graph execution mode.

For information about other GPU backends, see [Vulkan Backend](#2.4.1), [CUDA Backend](#2.4.2), [Metal Backend](#2.4.3), [SYCL Backend](#2.4.4), and [OpenCL Backend](#2.4.6). For CPU optimizations, see [CPU Optimizations](#2.4.7).

## Architecture Overview

The CANN backend integrates into GGML's backend system as a hardware acceleration provider for Ascend NPUs. It translates GGML operations into ACLNN API calls and manages device memory through specialized memory pools.

Title: "CANN Backend Integration Architecture"
```mermaid
graph TB
    subgraph "GGML Core Layer"
        GGMLOps["GGMLOperations<br/>(ggml_tensor, ggml_op)"]
        BackendInterface["BackendInterface<br/>(ggml_backend)"]
    end
    
    subgraph "CANN Backend Implementation"
        CANNBackend["ggml_backend_cann<br/>[ggml-cann.cpp:2297-2463]"]
        CANNContext["ggml_backend_cann_context<br/>[common.h:549-640]"]
        CANNBuffer["ggml_backend_cann_buffer<br/>[ggml-cann.cpp:784-1073]"]
    end
    
    subgraph "Memory Management"
        PoolInterface["ggml_cann_pool<br/>[common.h:112-137]"]
        PoolBuf["ggml_cann_pool_buf<br/>[ggml-cann.cpp:398-592]"]
        PoolPrio["ggml_cann_pool_buf_prio<br/>[ggml-cann.cpp:200-391]"]
        PoolVMM["ggml_cann_pool_vmm<br/>[ggml-cann.cpp:600-756]"]
    end
    
    subgraph "Operation Execution"
        ACLNNOps["ACLNNOperations<br/>[aclnn_ops.cpp/h]"]
        TensorUtils["ACL金具TensorUtils<br/>[acl_tensor.cpp/h]"]
    end
    
    subgraph "Huawei Ascend Runtime"
        ACL["ACLRuntime<br/>(aclrt*)"]
        ACLNN["ACLNNLibrary<br/>(aclnn*)"]
    end
    
    GGMLOps --> BackendInterface
    BackendInterface --> CANNBackend
    CANNBackend --> CANNContext
    CANNBackend --> CANNBuffer
    
    CANNContext --> PoolInterface
    PoolInterface --> PoolBuf
    PoolInterface --> PoolPrio
    PoolInterface --> PoolVMM
    
    CANNContext --> ACLNNOps
    ACLNNOps --> TensorUtils
    TensorUtils --> ACLNN
    
    PoolBuf --> ACL
    PoolPrio --> ACL
    PoolVMM --> ACL
    ACLNNOps --> ACLNN
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:2297-2463](), [ggml/src/ggml-cann/common.h:112-137](), [ggml/src/ggml-cann/aclnn_ops.h]()

## Device Management

The CANN backend manages Ascend NPU devices through the `ggml_cann_device_info` structure and device-scoped operations [ggml/src/ggml-cann/common.h:81-99]().

### Device Information Structure

| Component | Type | Description |
|-----------|------|-------------|
| `device_count` | `int32_t` | Number of available Ascend devices |
| `devices[]` | `cann_device_info[GGML_CANN_MAX_DEVICES]` | Per-device information array |
| `vmm` | `bool` | Virtual memory management support |
| `vmm_granularity` | `size_t` | Allocation granularity for VMM |
| `total_vram` | `size_t` | Total device memory available |

Sources: [ggml/src/ggml-cann/common.h:81-99](), [ggml/src/ggml-cann/ggml-cann.cpp:147-178]()

### Device Selection and Context

The backend maintains thread-local device state (`g_current_cann_device`) to support multi-device execution and avoid redundant context switching [ggml/src/ggml-cann/ggml-cann.cpp:74-97]().

Title: "Device Selection Flow"
```mermaid
graph LR
    ThreadLocal["g_current_cann_device<br/>[ggml-cann.cpp:74]"]
    SetDevice["ggml_cann_set_device()<br/>[ggml-cann.cpp:81-97]"]
    ACLRTSet["aclrtSetDevice()"]
    
    SetDevice --> ThreadLocal
    SetDevice --> ACLRTSet
```

The `ggml_backend_cann_context` structure manages per-device resources including streams, memory pools, and execution state [ggml/src/ggml-cann/common.h:549-640]().

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:74-97](), [ggml/src/ggml-cann/common.h:549-640]()

## Memory Management

The CANN backend implements three memory pool strategies, selected based on device capabilities and environment configuration via `ggml_cann_pool` [ggml/src/ggml-cann/common.h:112-137]().

Title: "Memory Pool Selection Logic"
```mermaid
graph TD
    Start["new_pool_for_device()<br/>[ggml-cann.cpp:766-781]"]
    CheckEnv{"GGML_CANN_MEM_POOL<br/>== 'prio'?"}
    CheckVMM{"VMM supported<br/>AND env != 'leg'?"}
    
    UsePrio["ggml_cann_pool_buf_prio<br/>[ggml-cann.cpp:200-391]"]
    UseVMM["ggml_cann_pool_vmm<br/>[ggml-cann.cpp:600-756]"]
    UseLegacy["ggml_cann_pool_buf<br/>[ggml-cann.cpp:398-592]"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| UsePrio
    CheckEnv -->|No| CheckVMM
    CheckVMM -->|Yes| UseVMM
    CheckVMM -->|No| UseLegacy
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:766-781](), [ggml/src/ggml-cann/common.h:112-137]()

### Segment Buffer Pool (`ggml_cann_pool_buf`)

The segment buffer pool maintains a fixed-size array of pre-allocated buffers with reuse logic [ggml/src/ggml-cann/ggml-cann.cpp:398-592]().

| Parameter | Value | Description |
|-----------|-------|-------------|
| `MAX_BUFFERS` | 256 | Maximum number of buffer slots |
| `alignment` | 128 bytes | Buffer alignment requirement |
| `max_reuse_margin` | 4 MB | Maximum size difference for reuse |
| `min_free_margin` | 1 MB | Minimum size for cleanup eligibility |

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:398-592]()

### Priority Queue Buffer Pool (`ggml_cann_pool_buf_prio`)

This pool uses a priority queue to efficiently manage buffer reuse based on size, implementing the `ggml_cann_pool` interface [ggml/src/ggml-cann/common.h:112-137]().

Title: "Priority Pool Structure"
```mermaid
graph LR
    subgraph "PoolState"
        BufferPool["buffer_pool<br/>unordered_map&lt;void*, size_t&gt;"]
        FreeBuffers["free_buffers<br/>priority_queue"]
    end
    
    Alloc["alloc(size)<br/>[ggml-cann.cpp:248]"]
    Free["free(ptr)<br/>[ggml-cann.cpp:333]"]
    
    Alloc --> FreeBuffers
    Free --> FreeBuffers
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:200-391](), [ggml/src/ggml-cann/common.h:112-137]()

### Virtual Memory Management Pool (`ggml_cann_pool_vmm`)

When supported by the device, the VMM pool uses virtual memory addressing for efficient address space management [ggml/src/ggml-cann/ggml-cann.cpp:600-756]().

Title: "VMM Pool Architecture"
```mermaid
graph TB
    VirtualSpace["VirtualAddressSpace<br/>(max_size = total_vram)<br/>[ggml-cann.cpp:604]"]
    PhysicalMem["PhysicalMemoryHandles<br/>vector&lt;aclrtDrvMemHandle&gt;<br/>[ggml-cann.cpp:634]"]
    
    ReserveAddr["aclrtReserveMemAddress()<br/>[ggml-cann.cpp:707]"]
    MallocPhys["aclrtMallocPhysical()<br/>[ggml-cann.cpp:703]"]
    MapMem["aclrtMapMem()<br/>[ggml-cann.cpp:711]"]
    
    VirtualSpace --> ReserveAddr
    PhysicalMem --> MallocPhys
    
    ReserveAddr --> VirtualSpace
    MallocPhys --> PhysicalMem
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:600-756]()

## Tensor Representation & NZ Weight Layouts

The CANN backend uses ACL tensors (`aclTensor`) wrapped via RAII (`acl_tensor_ptr`) to represent GGML tensors [ggml/src/ggml-cann/acl_tensor.h:48-56]().

Title: "Type Mapping Architecture"
```mermaid
graph LR
    subgraph "GGMLTypes"
        F32["GGML_TYPE_F32"]
        F16["GGML_TYPE_F16"]
        BF16["GGML_TYPE_BF16"]
        Q4_0["GGML_TYPE_Q4_0"]
        Q8_0["GGML_TYPE_Q8_0"]
        I32["GGML_TYPE_I32"]
    end
    
    subgraph "ACLTypes"
        ACL_F32["ACL_FLOAT"]
        ACL_F16["ACL_FLOAT16"]
        ACL_BF16["ACL_BF16"]
        ACL_I4["ACL_INT4"]
        ACL_I8["ACL_INT8"]
        ACL_I32["ACL_INT32"]
    end
    
    TypeMap["ggml_cann_type_mapping()<br/>[acl_tensor.cpp:28-51]"]
    
    F32 --> TypeMap
    F16 --> TypeMap
    BF16 --> TypeMap
    Q4_0 --> TypeMap
    Q8_0 --> TypeMap
    I32 --> TypeMap
    
    TypeMap --> ACL_F32
    TypeMap --> ACL_F16
    TypeMap --> ACL_BF16
    TypeMap --> ACL_I4
    TypeMap --> ACL_I8
    TypeMap --> ACL_I32
```

Sources: [ggml/src/ggml-cann/acl_tensor.cpp:28-51](), [ggml/src/ggml-cann/acl_tensor.h:48-56]()

### Tensor Creation and Weight Layouts (NZ Format)

The `ggml_cann_create_tensor()` function converts GGML tensors to ACL tensors, handling dimension reversal and stride calculation [ggml/src/ggml-cann/acl_tensor.cpp:53-93]():
1. Extract dimensions (`ne`) and strides (`nb`) [ggml/src/ggml-cann/acl_tensor.cpp:64-68]().
2. Convert strides from bytes to elements [ggml/src/ggml-cann/acl_tensor.cpp:67]().
3. Reverse dimension and stride arrays to match ACL's expected ordering [ggml/src/ggml-cann/acl_tensor.cpp:86-87]().
4. Create `aclTensor` via `aclCreateTensor()` [ggml/src/ggml-cann/acl_tensor.cpp:89]().

For high-performance matrix multiplication on Ascend NPUs, weights are repacked into specialized blocked formats such as **NZ weight layouts** using `aclnnTransMatMulWeight` [ggml/src/ggml-cann/ggml-cann.cpp:32](). This layout optimizes memory access patterns for the DaVinci matrix multiplication units (Cube units).

Sources: [ggml/src/ggml-cann/acl_tensor.cpp:53-93](), [ggml/src/ggml-cann/ggml-cann.cpp:32]()

## Quantization Support

The CANN backend supports Q4_0 and Q8_0 quantization formats with specific transformation functions [ggml/src/ggml-cann/ggml-cann.cpp:863-1029]().

Title: "Quantization Transformation Pipeline"
```mermaid
graph LR
    subgraph "Q4Format"
        GGML_Q4_0["GGML block_q4_0"]
        CANN_Q4_0["CANNFormat (INT4)"]
    end
    
    subgraph "Q8Format"
        GGML_Q8_0["GGML block_q8_0"]
        CANN_Q8_0["CANNFormat (INT8)"]
    end
    
    Transform["ggml_backend_cann_transform()<br/>[ggml-cann.cpp:1018-1029]"]
    
    Q4Transform["ggml_backend_cann_transform_q4_0()<br/>[ggml-cann.cpp:863-895]"]
    Q8Transform["ggml_backend_cann_transform_q8_0()<br/>[ggml-cann.cpp:957-973]"]
    
    GGML_Q4_0 --> Transform
    Transform --> Q4Transform
    Q4Transform --> CANN_Q4_0
    
    GGML_Q8_0 --> Transform
    Transform --> Q8Transform
    Q8Transform --> CANN_Q8_0
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:863-1029]()

## Operation Execution

The CANN backend implements GGML operations using the ACLNN API [ggml/src/ggml-cann/aclnn_ops.cpp:29-88](). Operations are dispatched through `ggml_backend_cann_graph_compute()` [ggml/src/ggml-cann/ggml-cann.cpp:1985-2290]().

Title: "Operation Dispatch Flow"
```mermaid
graph TD
    GraphCompute["ggml_backend_cann_graph_compute()<br/>[ggml-cann.cpp:1985-2290]"]
    OpSwitch{"OperationType"}
    
    MatMul["ggml_cann_mul_mat()<br/>[aclnn_ops.cpp:1547-1913]"]
    RMSNorm["ggml_cann_rms_norm()<br/>[aclnn_ops.cpp:1150-1236]"]
    Softmax["ggml_cann_softmax()<br/>[aclnn_ops.cpp:1251-1325]"]
    
    GraphCompute --> OpSwitch
    OpSwitch -->|"GGML_OP_MUL_MAT"| MatMul
    OpSwitch -->|"GGML_OP_RMS_NORM"| RMSNorm
    OpSwitch -->|"GGML_OP_SOFT_MAX"| Softmax
```

Sources: [ggml/src/ggml-cann/ggml-cann.cpp:1985-2290](), [ggml/src/ggml-cann/aclnn_ops.cpp:29-88]()

### Matrix Multiplication

Matrix multiplication supports multiple data types and quantization formats, utilizing `aclnnMatmul` or `aclnnWeightQuantBatchMatmulV2` [ggml/src/ggml-cann/aclnn_ops.cpp:1547-1913]().

| Input Type | Weight Type | Operation | Source |
|------------|-------------|-----------|--------|
| F32/F16 | F32/F16 | `aclnnMatmul()` | [ggml/src/ggml-cann/aclnn_ops.cpp:1816-1854]() |
| F32/F16 | Q8_0 | `aclnnWeightQuantBatchMatmulV2()` | [ggml/src/ggml-cann/aclnn_ops.cpp:1765-1813]() |

Sources: [ggml/src/ggml-cann/aclnn_ops.cpp:1547-1913]()

## Graph Execution Mode

When compiled with `USE_ACL_GRAPH`, the backend supports graph-based execution. ACL graph mode allows recording execution graphs and replaying them with low host overhead, bypassing per-node dispatch bottlenecks on Ascend NPUs [ggml/src/ggml-cann/CMakeLists.txt:34-40]().

Title: "ACL Graph Execution Architecture"
```mermaid
graph TB
    subgraph "GraphCompilation"
        CGRaph["ggml_cgraph"]
        Properties["ggml_graph_node_properties<br/>[common.h:218-286]"]
        CANNGraph["ggml_cann_graph<br/>[common.h:288-371]"]
    end
    
    subgraph "GraphCache"
        LRUCache["ggml_cann_graph_lru_cache<br/>[common.h:380-438]"]
    end
    
    CGRaph --> Properties
    Properties --> CANNGraph
    CANNGraph --> LRUCache
```

Sources: [ggml/src/ggml-cann/common.h:217-438](), [ggml/src/ggml-cann/CMakeLists.txt:34-40]()

## Build Configuration

The CANN backend requires Huawei's CANN toolkit and supports automatic SoC type detection via `npu-smi` [ggml/src/ggml-cann/CMakeLists.txt:1-40]().

Title: "Build System Architecture"
```mermaid
graph TB
    CMakeLists["CMakeLists.txt<br/>[CMakeLists.txt:1-90]"]
    DetectSOC["detect_ascend_soc_type()<br/>[CMakeLists.txt:8-19]"]
    NPUSmi["npu-smi info"]
    
    Backend["ggml-cann library"]
    
    CMakeLists --> DetectSOC
    DetectSOC --> NPUSmi
    NPUSmi --> Backend
```

Sources: [ggml/src/ggml-cann/CMakeLists.txt:1-89]()

---

