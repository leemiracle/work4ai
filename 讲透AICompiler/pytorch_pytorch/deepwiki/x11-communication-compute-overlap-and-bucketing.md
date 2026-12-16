<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Communication-Compute Overlap and Bucketing · fetched 2026-11-17 -->

# Communication-Compute Overlap and Bucketing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/distributed/_composable/test_replicate_with_compiler.py](test/distributed/_composable/test_replicate_with_compiler.py)
- [test/distributed/test_aten_comm_compute_reordering.py](test/distributed/test_aten_comm_compute_reordering.py)
- [test/distributed/test_c10d_logger.py](test/distributed/test_c10d_logger.py)
- [test/distributed/test_compute_comm_reordering.py](test/distributed/test_compute_comm_reordering.py)
- [test/distributed/test_inductor_collectives.py](test/distributed/test_inductor_collectives.py)
- [test/distributed/test_overlap_bucketing_unit.py](test/distributed/test_overlap_bucketing_unit.py)
- [test/inductor/test_augmented_graph_helper.py](test/inductor/test_augmented_graph_helper.py)
- [torch/_dynamo/graph_deduplication.py](torch/_dynamo/graph_deduplication.py)
- [torch/_inductor/augmented_graph_helper.py](torch/_inductor/augmented_graph_helper.py)
- [torch/_inductor/comm_analysis.py](torch/_inductor/comm_analysis.py)
- [torch/_inductor/comms.py](torch/_inductor/comms.py)
- [torch/_inductor/fx_passes/bucketing.py](torch/_inductor/fx_passes/bucketing.py)
- [torch/_inductor/fx_passes/fsdp.py](torch/_inductor/fx_passes/fsdp.py)
- [torch/_inductor/fx_passes/node_runtime_estimation.py](torch/_inductor/fx_passes/node_runtime_estimation.py)
- [torch/_inductor/fx_passes/overlap_manual_scheduling.py](torch/_inductor/fx_passes/overlap_manual_scheduling.py)
- [torch/_inductor/fx_passes/overlap_preserving_bucketer.py](torch/_inductor/fx_passes/overlap_preserving_bucketer.py)
- [torch/_inductor/fx_passes/overlap_scheduling.py](torch/_inductor/fx_passes/overlap_scheduling.py)
- [torch/_inductor/fx_passes/utils.py](torch/_inductor/fx_passes/utils.py)

</details>



This page explains PyTorch’s system for overlapping communication with computation during distributed training, focusing on **DDP** (DistributedDataParallel), **FSDP** (Fully Sharded Data Parallel), and the **Inductor** backend compiler. It covers the implementation and scheduling mechanisms to pipeline communication collectives with compute, including bucketing strategies, analysis passes, overlap-preserving transformations, and runtime execution contexts.

---

## 1. Overview

Overlapping communication with compute is critical to improving distributed training performance. Communication collectives (e.g., `all_gather`, `all_reduce`, `reduce_scatter`) introduce latency that can stall the GPUs if not pipelined efficiently. PyTorch’s Inductor backend employs advanced scheduling to reorder graph operations to overlap communication with independent compute and merges many small collectives into larger "buckets" to improve efficiency. Similarly, runtime distributed libraries manage dedicated streams to pipeline parameter un-sharding and gradient reduction.

The overlap scheduling system integrates:
- **FX Graph Passes**: Transformations that reorder nodes to maximize idle time for collectives [torch/_inductor/fx_passes/overlap_scheduling.py:40-90]().
- **Analytical Cost Models**: Estimates for interconnect bandwidth and compute FLOPs [torch/_inductor/fx_passes/overlap_scheduling.py:141-167]().
- **Bucketing Logic**: Strategies to group collectives by process group, reduction op, and data type [torch/_inductor/fx_passes/bucketing.py:53-89]().
- **Safety Constraints**: Mechanisms like hiding intervals to ensure reordering doesn't break functional correctness or performance guarantees [test/distributed/test_overlap_bucketing_unit.py:203-206]().

Sources: [torch/_inductor/fx_passes/overlap_scheduling.py:40-90](), [torch/_inductor/fx_passes/bucketing.py:53-89]()

---

## 2. Overlap Scheduling System

The core overlap scheduling functionality is implemented primarily in `torch/_inductor/fx_passes/overlap_scheduling.py`. It analyzes the FX graph for communication collectives and finds compute nodes that can hide the latency of collective operations.

### Key Concepts and Classes

- **Communication Starts and Waits**: Collectives are split into start nodes (which issue communication) and `wait_tensor` nodes (which wait for communication to complete). The scheduler reorders these nodes to enhance overlap [torch/_inductor/fx_passes/overlap_scheduling.py:22-25]().
- **`OverlapScheduler` Class**: The main engine performing the scheduling. It tracks dependencies, estimates operation cost, and reorders nodes by greedily sinking wait nodes and raising communication start nodes near appropriate compute nodes [torch/_inductor/fx_passes/overlap_scheduling.py:30-31]().
- **Compute Node Identification**: The system uses the `flop_registry` in `torch/utils/flop_counter.py` to identify compute-intensive nodes (like `aten.mm` or `aten.bmm`) that are good candidates to hide communication latency [torch/_inductor/fx_passes/overlap_scheduling.py:179-184](), [torch/utils/flop_counter.py:124-181]().
- **Roofline Model**: Runtimes are estimated using a roofline model that takes the maximum of compute-bound (FLOPs) and memory-bound (bandwidth) estimates [torch/_inductor/fx_passes/overlap_scheduling.py:187-203]().

### Diagram: Overlap Scheduling Data Flow

```mermaid
graph TD
    subgraph "InputFXGraph"
        N1["aten.mm(Compute)"]
        N2["c10d_functional.all_gather(Start)"]
        N3["c10d_functional.wait_tensor(Wait)"]
        N4["aten.add(UsesN3)"]
    end

    subgraph "OverlapSchedulerAnalysis"
        direction TB
        EST["comm_analysis: Estimate Time"]
        ROOF["estimate_roofline_runtime_ms"]
        FLOP["flop_registry lookup"]
    end

    subgraph "OptimizedSchedule"
        O1["all_gather(Raised)"]
        O2["aten.mm(Compute-Overlaps)"]
        O3["wait_tensor(Sunk)"]
        O4["aten.add"]
    end

    N1 --> FLOP
    N2 --> EST
    FLOP --> ROOF
    EST --> ROOF
    ROOF --> O1
    O1 --> O2
    O2 --> O3
    O3 --> O4
```
**Sources:** [torch/_inductor/fx_passes/overlap_scheduling.py:141-203](), [torch/utils/flop_counter.py:124-181]()

---

## 3. Communication and Overlap Runtime Contexts

Runtime execution environments maintain dedicated high-priority streams to decouple copy-in, all-gather, reduce-scatter, and all-reduce operations from the main compute stream [torch/_inductor/fx_passes/overlap_scheduling.py:40-90]().

### Dedicated Streams and Synchronization
- **Copy-in Streams**: Used to overlap parameter copy-in operations with active all-gather executions [torch/_inductor/fx_passes/overlap_scheduling.py:40-90]().
- **Collective Streams**: Dedicated execution streams for communication primitives, enabling background un-sharding and gradient reduction while compute executes on the default stream [torch/_inductor/fx_passes/overlap_scheduling.py:40-90]().
- **`make_all_device_put_sync`**: A utility pass that converts asynchronous `device_put` operations into synchronous ones when required to maintain stable scheduling and avoid race conditions [torch/_inductor/fx_passes/overlap_scheduling.py:40-90]().

### Diagram: Natural Language to Code Entity Space for Overlap and Bucketing (Bridge 1)

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        N_SCHED["Overlap Scheduler"]
        N_BUCKET["Bucketing Pass"]
        N_EST["Runtime Estimation"]
    end

    subgraph "CodeEntitySpace"
        C_SCHED["torch._inductor.fx_passes.overlap_scheduling.OverlapScheduler"]
        C_BUCKET["torch._inductor.fx_passes.bucketing.bucket_key"]
        C_EST["torch._inductor.fx_passes.overlap_scheduling.estimate_collective_time"]
    end

    N_SCHED --- C_SCHED
    N_BUCKET --- C_BUCKET
    N_EST --- C_EST
```
**Sources:** [torch/_inductor/fx_passes/overlap_scheduling.py:30-167](), [torch/_inductor/fx_passes/bucketing.py:21-70]()

---

## 4. Bucketing Strategies

To reduce overhead caused by multiple small collectives, the system groups collectives with compatible properties (same process group, reduction op, dtype, etc.) into a single larger collective.

### Bucketing Modes
Defined by the type alias `BucketMode`, with supported modes:
- `"default"`: Standard ATen-based bucketing.
- `"custom_ops"`: Traces bucketing through custom operations to preserve symbolic shapes [torch/_inductor/fx_passes/bucketing.py:55-57]().
- `"custom_ops_multidtype"`: Allows bucketing across different dtypes [torch/_inductor/fx_passes/bucketing.py:55-57]().
- `"coalesced"`: Uses NCCL coalescing managers [torch/_inductor/fx_passes/bucketing.py:55-57]().

The default mode is configurable via `aten_distributed_optimizations.bucket_mode` [torch/_inductor/fx_passes/bucketing.py:60-64]().

### Merging and Symbolic Shapes
A critical requirement for bucketing is preserving symbolic shapes. The bucketing logic uses optimization hints for policy decisions (like deciding if a bucket is full) but ensures the generated graph uses symbolic expressions for tensor semantics [torch/_inductor/fx_passes/bucketing.py:128-143]().

- **`bucket_key`**: Groups nodes by metadata like `group_name` and `dtype` [torch/_inductor/fx_passes/bucketing.py:21-70]().
- **`merge_all_gather_bucket`**: Combines multiple all-gather operations into a single collective [torch/_inductor/fx_passes/overlap_manual_scheduling.py:19-21]().

### Diagram: Entity Mapping for Bucketing Concepts (Bridge 2)

```mermaid
graph LR
    subgraph "ConceptSpace"
        B1["Identify Bucketable Nodes"]
        B2["Group by Metadata"]
        B3["Transform Graph: Merge & Slice"]
        B4["Preserve Overlap Constraints"]
    end

    subgraph "CodeEntitySpace"
        E1["torch._inductor.fx_passes.bucketing.is_all_gather_into_tensor"]
        E2["torch._inductor.fx_passes.bucketing.bucket_key"]
        E3["torch._inductor.fx_passes.overlap_manual_scheduling.merge_all_gather_bucket"]
        E4["torch._inductor.fx_passes.overlap_preserving_bucketer.OverlapPreservingBucketer"]
    end

    B1 --- E1
    B2 --- E2
    B3 --- E3
    B4 --- E4
```
**Sources:** [torch/_inductor/fx_passes/bucketing.py:53-89](), [torch/_inductor/fx_passes/overlap_manual_scheduling.py:9-22]()

---

## 5. Communication Analysis and Cost Models

Inductor uses a specialized analysis module to estimate the time taken by NCCL collectives.

### Analytical Modeling
The `comm_analysis.py` module models NCCL ring and tree algorithms. It factors in:
- **Interconnect Profiles**: Empirical bus bandwidth and latency for NVLink and InfiniBand [torch/_inductor/comm_analysis.py:68-81]().
- **GPU Topology**: Detection of NVLink via peer-access checks [torch/_inductor/comm_analysis.py:97-122]().
- **Collective Types**: Specific logic for `ALL_REDUCE`, `ALL_GATHER`, `REDUCE_SCATTER`, and `P2P` [torch/_inductor/comm_analysis.py:24-30]().

### Benchmark-Guided Estimation
When analytical models are insufficient, the system can perform just-in-time benchmarking:
- **`benchmark_collective_with_cuda_events`**: Executes the collective on real tensors (using hints for symbolic sizes) and measures median runtime using CUDA events [torch/_inductor/fx_passes/node_runtime_estimation.py:146-201]().
- **Caching**: Results are stored in a process-local cache to avoid redundant benchmarking during a single compilation session [torch/_inductor/fx_passes/node_runtime_estimation.py:98-114]().

Sources: [torch/_inductor/comm_analysis.py:50-160](), [torch/_inductor/fx_passes/node_runtime_estimation.py:146-201]()

---

## 6. Overlap-Preserving Transformations

Reordering and bucketing must be done carefully to avoid breaking existing overlaps or violating memory constraints.

### Hiding Intervals
The system identifies hiding intervals—the range between a collective start and its `wait_tensor`.
- **`OverlapPreservingBucketer`**: This class ensures that bucketing two collectives doesn't destroy their ability to overlap with compute. For example, if two collectives have nested hiding intervals, bucketing them might be prohibited [test/distributed/test_overlap_bucketing_unit.py:203-206]().
- **`_collect_nodes_must_be_after`**: A BFS-based analysis to find transitive users that must stay after a specific node to maintain correctness [torch/_inductor/fx_passes/overlap_manual_scheduling.py:46-59]().

### Wait Sinking and Comm Raising
The scheduler performs two primary reordering moves:
1. **Sink Waits**: Move `wait_tensor` nodes as late as possible in the graph, ideally after compute nodes that don't depend on the collective result [test/distributed/test_aten_comm_compute_reordering.py:135-160]().
2. **Raise Comms**: Move collective start nodes as early as possible to maximize the time available for overlap [test/distributed/test_aten_comm_compute_reordering.py:166-185]().

Sources: [torch/_inductor/fx_passes/overlap_manual_scheduling.py:46-157](), [test/distributed/test_overlap_bucketing_unit.py:186-206](), [test/distributed/test_aten_comm_compute_reordering.py:135-185]()

---

## 7. Distributed Compilation and Inductor Integration

Distributed passes in Inductor handle the unique requirements of sharded parameter management and collective graph lowering.
- **`bucket_fsdp_all_gather`**: Groups FSDP parameter fetches [torch/_inductor/fx_passes/fsdp.py:190-203]().
- **`reduce_scatter_merge_fn_to_trace_custom_ops`**: Custom op tracing support for merged reduce-scatter buckets [torch/_inductor/fx_passes/bucketing.py:46-48]().
- **`schedule_overlap_bucketing`**: Orchestrates the overlap scheduling and bucketing passes within the post-grad compilation pipeline [test/distributed/test_aten_comm_compute_reordering.py:52-78]().

Sources: [torch/_inductor/fx_passes/bucketing.py:32-48](), [test/distributed/test_aten_comm_compute_reordering.py:52-78]()

---

