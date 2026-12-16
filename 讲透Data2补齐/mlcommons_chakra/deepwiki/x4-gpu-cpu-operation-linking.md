<!-- source: DeepWiki mcp.deepwiki.com · repo mlcommons/chakra · extra page GPU-CPU Operation Linking · fetched 2026-11-22 -->

# GPU-CPU Operation Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/trace_link/kineto_operator.py](src/trace_link/kineto_operator.py)
- [src/trace_link/trace_linker.py](src/trace_link/trace_linker.py)
- [src/trace_link/unique_id_assigner.py](src/trace_link/unique_id_assigner.py)
- [tests/trace_link/test_kineto_operator.py](tests/trace_link/test_kineto_operator.py)
- [tests/trace_link/test_trace_linker.py](tests/trace_link/test_trace_linker.py)

</details>



## Purpose and Scope

This document explains the correlation mechanism between CPU launchers and GPU kernels in the Chakra trace linking system. GPU operations are executed asynchronously after being launched by CPU code, and this subsystem establishes the linkage between GPU kernel executions and their originating CPU operations. 

For information about overall dependency resolution and inter-thread ordering, see [Dependency Resolution](#4.1.2). For the broader trace linking workflow, see [Trace Linking System](#4.1).

**Sources:** [src/trace_link/trace_linker.py:592-742]()

## Overview

GPU operations in Kineto traces do not directly reference their CPU launchers. Instead, they use an indirect correlation mechanism through CUDA runtime operators. The linking process establishes parent-child relationships between CPU operators and GPU kernels using correlation IDs, timestamps, thread IDs, and external IDs.

### Key Concepts

| Concept | Description | Attribute |
|---------|-------------|-----------|
| Correlation ID | Links GPU kernel to CUDA runtime operation | `correlation` |
| External ID | Unique identifier for CPU operations | `external_id` |
| Thread ID | Thread where operation executed | `tid` |
| Timestamp | Start time in microseconds | `timestamp` |
| Record Function ID | PyTorch execution trace identifier | `rf_id` |

**Sources:** [src/trace_link/kineto_operator.py:1-181]()

## Correlation Flow Architecture

```mermaid
graph TB
    subgraph "CPU Space"
        CPU_OP["CPU Operator<br/>(KinetoOperator)<br/>category='cpu_op'"]
        CUDA_RT["CUDA Runtime Op<br/>(KinetoOperator)<br/>category='cuda_runtime'<br/>name='cudaLaunchKernel'"]
    end
    
    subgraph "Correlation Layer"
        CORR_ID["Correlation ID<br/>(int)"]
    end
    
    subgraph "GPU Space"
        GPU_OP["GPU Kernel<br/>(KinetoOperator)<br/>category='kernel'"]
    end
    
    CPU_OP -->|"launches"| CUDA_RT
    CUDA_RT -->|"correlation ID"| CORR_ID
    GPU_OP -->|"correlation ID"| CORR_ID
    CORR_ID -->|"find_parent_cpu_op"| CPU_OP
    
    CPU_OP -->|"external_id<br/>timestamp<br/>tid"| MATCH["Matching<br/>Attributes"]
    GPU_OP -->|"external_id<br/>timestamp<br/>tid"| MATCH
```

**Diagram: GPU-CPU Correlation Architecture**

The correlation flow involves three key components:
1. **CPU Operator**: The high-level PyTorch operation (e.g., `aten::matmul`)
2. **CUDA Runtime Operator**: The CUDA API call that launches the kernel (e.g., `cudaLaunchKernel`)
3. **GPU Kernel**: The actual GPU execution (e.g., `volta_sgemm_128x64_tn`)

**Sources:** [src/trace_link/trace_linker.py:642-699](), [src/trace_link/kineto_operator.py:131-159]()

## The find_parent_cpu_op Algorithm

The `find_parent_cpu_op` method is the core algorithm that links GPU operators to their parent CPU operations. It operates in two phases:

### Phase 1: CUDA Runtime Lookup

```mermaid
graph LR
    GPU["GPU Operator"] -->|"correlation"| MAP["kineto_correlation_cuda_runtime_map"]
    MAP -->|"lookup"| RUNTIME["CUDA Runtime Operator"]
    RUNTIME -->|"timestamp, tid"| SEARCH["Search for CPU Parent"]
```

**Diagram: Phase 1 - CUDA Runtime Correlation**

The method first looks up the CUDA runtime operator using the GPU operator's correlation ID from `kineto_correlation_cuda_runtime_map`. This map is populated during device trace loading with kernel-launching operations like `cudaLaunchKernel`, `cudaMemcpyAsync`, etc.

**Sources:** [src/trace_link/trace_linker.py:642-686](), [src/trace_link/kineto_operator.py:131-159]()

### Phase 2: CPU Parent Discovery

```mermaid
graph TB
    START["find_parent_cpu_op"] --> CHECK_CORR{"correlation in<br/>correlation_map?"}
    CHECK_CORR -->|"No"| WARN["Log Warning:<br/>Missing CUDA runtime"]
    CHECK_CORR -->|"Yes"| GET_RT["Get CUDA Runtime Op"]
    
    GET_RT --> COPY_TID["Copy tid from<br/>runtime to GPU op"]
    COPY_TID --> FIND["find_closest_op<br/>(GPU op, sorted_cpu_ops,<br/>sorted_cpu_op_ts,<br/>runtime.timestamp)"]
    
    FIND --> RESULT{"Parent found?"}
    RESULT -->|"Yes"| RETURN["Return parent CPU op"]
    RESULT -->|"No"| WARN2["Log Warning:<br/>No parent found"]
    
    WARN --> END["Return None"]
    WARN2 --> END
    RETURN --> END
```

**Diagram: Phase 2 Algorithm Flow**

**Sources:** [src/trace_link/trace_linker.py:642-699]()

### Implementation Details

The `find_parent_cpu_op` implementation at [src/trace_link/trace_linker.py:642-699]():

```python
def find_parent_cpu_op(
    self,
    kineto_gpu_op: KinetoOperator,
    kineto_correlation_cuda_runtime_map: Dict[int, KinetoOperator],
    sorted_kineto_cpu_ops: List[KinetoOperator],
    sorted_kineto_cpu_op_ts: List[int],
) -> Optional[KinetoOperator]
```

Key steps:
1. **Validate correlation**: Check if GPU operator's correlation ID exists in the runtime map (lines 669-680)
2. **Retrieve CUDA runtime operator**: Get the runtime operator that launched the kernel (line 682)
3. **Copy thread ID**: Transfer thread ID from runtime to GPU operator for matching (line 683)
4. **Find closest CPU operator**: Use `find_closest_op` with runtime's timestamp (lines 689-691)
5. **Log result**: Warn if no parent found (lines 692-697)

**Sources:** [src/trace_link/trace_linker.py:642-699]()

## The find_closest_op Algorithm

The `find_closest_op` method performs a temporal and thread-aware search to find the CPU operator that launched a GPU kernel.

### Search Strategy

```mermaid
graph TB
    START["find_closest_op<br/>(gpu_op, sorted_cpu_ops,<br/>sorted_cpu_op_ts, timestamp)"]
    
    START --> BISECT["bisect_left(sorted_cpu_op_ts, timestamp)"]
    BISECT --> CHECK_IDX{"index == 0?"}
    CHECK_IDX -->|"Yes"| NONE["Return None<br/>(no earlier ops)"]
    
    CHECK_IDX -->|"No"| ITER["Iterate backwards<br/>from index-1 to 0"]
    
    ITER --> CHECK_NCCL{"GPU op is NCCL<br/>and op name is<br/>'nccl:coalesced'?"}
    CHECK_NCCL -->|"Yes"| SKIP["Skip this op"]
    
    CHECK_NCCL -->|"No"| CHECK_FULL{"op.tid == gpu_op.tid<br/>AND<br/>op.external_id == gpu_op.external_id?"}
    
    CHECK_FULL -->|"Yes"| RETURN_FULL["Return op<br/>(full match)"]
    
    CHECK_FULL -->|"No"| CHECK_TID{"tid_only_match == None<br/>AND<br/>op.tid == gpu_op.tid?"}
    
    CHECK_TID -->|"Yes"| SAVE["tid_only_match = op"]
    CHECK_TID -->|"No"| CONTINUE["Continue iteration"]
    
    SAVE --> CONTINUE
    SKIP --> CONTINUE
    CONTINUE --> MORE{"More ops<br/>to check?"}
    MORE -->|"Yes"| CHECK_NCCL
    MORE -->|"No"| RETURN_TID["Return tid_only_match<br/>(or None)"]
```

**Diagram: find_closest_op Search Algorithm**

**Sources:** [src/trace_link/trace_linker.py:701-742]()

### Matching Priority

The algorithm uses a two-tier matching strategy:

| Priority | Match Criteria | Return Condition |
|----------|---------------|------------------|
| 1 (Highest) | `tid` **and** `external_id` match | Return immediately |
| 2 (Fallback) | `tid` match only | Return if no full match found |
| 3 (None) | No match | Return `None` |

This prioritization ensures accurate linkage while providing fallback for edge cases where external IDs may not be synchronized.

**Sources:** [src/trace_link/trace_linker.py:720-742]()

### Binary Search Optimization

The method uses `bisect_left` on `sorted_kineto_cpu_op_ts` (line 721) to efficiently locate the insertion point for the given timestamp. This reduces the search space from O(n) to O(log n) for the initial positioning.

```python
index = bisect.bisect_left(sorted_kineto_cpu_op_ts, ts)
```

From this index, it searches backwards to find the most recent CPU operator before the timestamp that matches the thread ID and (ideally) external ID.

**Sources:** [src/trace_link/trace_linker.py:721]()

### Special Case: NCCL Operations

For NCCL collective communication operations, the algorithm explicitly skips operators named `"nccl:coalesced"` (lines 731-733):

```python
if "nccl" in kineto_gpu_op.name.lower() and op.name == "nccl:coalesced":
    continue
```

This prevents linking NCCL GPU kernels to the generic coalesced wrapper, instead linking them to the specific collective operation (e.g., `nccl:all_reduce`).

**Sources:** [src/trace_link/trace_linker.py:731-733]()

## Grouping GPU Operations by CPU Launchers

After identifying parent CPU operators, GPU operations are grouped by their CPU launcher's external ID using `group_gpu_ops_by_cpu_launchers`.

### Grouping Algorithm

```mermaid
graph TB
    START["group_gpu_ops_by_cpu_launchers<br/>(gpu_ops, correlation_map,<br/>sorted_cpu_ops, sorted_cpu_op_ts)"]
    
    START --> INIT["cpu_external_id_to_gpu_ops_map = {}"]
    
    INIT --> LOOP["For each gpu_op in gpu_ops"]
    
    LOOP --> FIND["parent_cpu_op = find_parent_cpu_op(gpu_op)"]
    
    FIND --> CHECK_PARENT{"parent_cpu_op<br/>exists?"}
    
    CHECK_PARENT -->|"No"| WARN1["Log Warning:<br/>Orphaned GPU operator"]
    CHECK_PARENT -->|"Yes"| CHECK_EXT{"parent_cpu_op.external_id<br/>!= ''?"}
    
    CHECK_EXT -->|"No"| WARN2["Log Warning:<br/>Missing external_id"]
    CHECK_EXT -->|"Yes"| ADD["cpu_external_id_to_gpu_ops_map<br/>[parent_cpu_op.external_id]<br/>.append(gpu_op)"]
    
    ADD --> NEXT["Next gpu_op"]
    WARN1 --> NEXT
    WARN2 --> NEXT
    NEXT --> MORE{"More gpu_ops?"}
    MORE -->|"Yes"| LOOP
    MORE -->|"No"| RETURN["Return<br/>cpu_external_id_to_gpu_ops_map"]
```

**Diagram: GPU Operations Grouping Flow**

**Sources:** [src/trace_link/trace_linker.py:592-640]()

### Data Structure

The resulting `cpu_external_id_to_gpu_ops_map` has the structure:

```
{
    external_id_1: [gpu_op_1, gpu_op_2, ...],
    external_id_2: [gpu_op_3, gpu_op_4, ...],
    ...
}
```

This map is used by `link_ops` method at [src/trace_link/trace_linker.py:744-782]() to associate all GPU kernels launched by a specific CPU operation with the corresponding Chakra host operator.

**Sources:** [src/trace_link/trace_linker.py:592-640](), [src/trace_link/trace_linker.py:744-782]()

## Integration with Trace Linking

The GPU-CPU linking integrates into the broader trace linking workflow through `map_host_to_device_ops`:

```mermaid
sequenceDiagram
    participant TraceLinker
    participant group_gpu_ops
    participant map_host_to_device
    participant link_ops
    
    TraceLinker->>group_gpu_ops: group_gpu_ops_by_cpu_launchers<br/>(gpu_ops, correlation_map, ...)
    group_gpu_ops->>group_gpu_ops: For each gpu_op:<br/>find_parent_cpu_op
    group_gpu_ops-->>TraceLinker: cpu_external_id_to_gpu_ops_map
    
    TraceLinker->>map_host_to_device: map_host_to_device_ops<br/>(host_ops, ...)
    
    loop For each host_op
        map_host_to_device->>link_ops: link_ops(host_op, kineto_op, ...)
        link_ops->>link_ops: Get gpu_ops from<br/>cpu_external_id_to_gpu_ops_map
        link_ops->>link_ops: link_gpu_ops(host_op, gpu_ops)
        link_ops-->>map_host_to_device: (gpu_ops, durations, timestamp, deps)
    end
    
    map_host_to_device-->>TraceLinker: host_op_id_to_kineto_ops_map
```

**Diagram: Integration Sequence**

**Sources:** [src/trace_link/trace_linker.py:531-590](), [src/trace_link/trace_linker.py:744-782]()

## Kernel Launch Operations

The system identifies kernel-launching CUDA operations through `KinetoOperator.is_kernel_launch_op()`:

### CUDA Launch Operations

| Operation Category | Example Operations |
|-------------------|-------------------|
| CUDA Kernel Launch | `cudaLaunchKernel`, `cudaLaunchKernelExC`, `cudaLaunchCooperativeKernel` |
| CUDA Driver Launch | `cuLaunchKernel`, `cuLaunchKernelEx` |
| Memory Operations | `cudaMemcpy`, `cudaMemcpyAsync`, `cudaMemcpyFromSymbol`, `cudaMemcpyToSymbol` |
| HIP Launch | `hipLaunchKernel`, `hipExtLaunchKernel`, `hipModuleLaunchKernel` |
| HIP Memory | `hipMemcpyWithStream`, `hipMemcpyAsync` |

The complete list is defined at [src/trace_link/kineto_operator.py:131-159]().

**Sources:** [src/trace_link/kineto_operator.py:131-159]()

## Error Handling and Edge Cases

### Missing Correlation

When a GPU operator's correlation ID is not found in the CUDA runtime map:

```
Warning: No CUDA runtime operator found for correlation ID {correlation}. 
This is not a common case, and there should be a corresponding CUDA runtime 
operator for a given GPU kernel operator.
```

This typically indicates:
- Incomplete map in `is_kernel_launch_op` (missing CUDA operation types)
- Trace collection issues where CUDA runtime events were dropped
- Mismatched trace boundaries

**Sources:** [src/trace_link/trace_linker.py:669-680]()

### Missing Parent CPU Operator

When no CPU operator is found before a CUDA runtime timestamp:

```
Warning: No parent CPU operator found for GPU operator '{gpu_op.name}' 
linked to CUDA runtime operation '{runtime_op.name}' (ts: {runtime_op.timestamp}).
```

This indicates the GPU kernel launched outside the profiling window or timing misalignment.

**Sources:** [src/trace_link/trace_linker.py:692-697]()

### Missing External ID

When a parent CPU operator lacks an external ID:

```
Warning: Missing 'external_id' for CPU operator {parent_cpu_op.name}. 
Cannot link GPU op {gpu_op.name} to {parent_cpu_op.name}.
```

This prevents proper grouping and indicates incomplete operator metadata.

**Sources:** [src/trace_link/trace_linker.py:628-634]()

## Test Coverage

The linking mechanism is validated through comprehensive tests:

### find_parent_cpu_op Tests

[tests/trace_link/test_trace_linker.py:412-437]() validates:
- Successful parent lookup via correlation map
- Correct invocation of `find_closest_op` with runtime timestamp
- Thread ID copying from runtime to GPU operator

### find_closest_op Tests

[tests/trace_link/test_trace_linker.py:440-516]() covers:
- Matching with both `tid` and `external_id` (full match priority)
- Fallback to `tid`-only matching
- Edge cases: no GPU ops, empty maps, orphaned operators

### group_gpu_ops_by_cpu_launchers Tests

[tests/trace_link/test_trace_linker.py:370-409]() verifies:
- Correct grouping by CPU launcher's external ID
- Multiple GPU ops per CPU launcher
- Parent finding for multiple GPU operators

**Sources:** [tests/trace_link/test_trace_linker.py:370-437](), [tests/trace_link/test_trace_linker.py:440-516]()

---

