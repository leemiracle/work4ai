<!-- source: DeepWiki mcp.deepwiki.com · repo tinygrad/tinygrad · page 8 Multi-Device and Distributed Computing · fetched 2026-11-19 -->

# Multi-Device and Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/tinyspec.pdf](spec/tinyspec.pdf)
- [spec/tinyspec.tex](spec/tinyspec.tex)
- [tinygrad/function.py](tinygrad/function.py)
- [tinygrad/mixin/gradient.py](tinygrad/mixin/gradient.py)
- [tinygrad/schedule/__init__.py](tinygrad/schedule/__init__.py)
- [tinygrad/schedule/multi.py](tinygrad/schedule/multi.py)
- [tinygrad/schedule/prepare.py](tinygrad/schedule/prepare.py)

</details>



## Purpose and Scope

Multi-device and distributed computing in tinygrad enable tensor computations to be executed across multiple hardware units such as GPUs or CPUs. This functionality facilitates both data parallelism (splitting tensors across batches) and model parallelism (splitting tensors along specific axes). The system abstracts tensor partitioning through sharding mechanisms and manages efficient inter-device communication via collective operations like AllReduce.

At the core of this system is the transformation of multi-device tensor operations into device-specific execution schedules with embedded communication primitives, primarily orchestrated by the `multi_pm` pattern matcher in `tinygrad/schedule/multi.py` [tinygrad/schedule/multi.py:28-45]().

- For detailed mechanisms of tensor sharding, axis tracking, and buffer management, see the child page **[Tensor Sharding and Distribution](#8.1)**.
- For comprehensive descriptions of collective communication algorithms, context variables controlling communication strategies, and benchmarking, see **[AllReduce and Communication](#8.2)**.

Sources: [tinygrad/schedule/multi.py:28-45](), [tinygrad/uop/ops.py:2-5](), [tinygrad/schedule/allreduce.py:1-5]()

---

## System Overview

tinygrad represents multi-device tensors in its Unified Operation (UOp) graph using `Ops.MSELECT` for selecting device shards and `Ops.MSTACK` for combining per-device tensors into a distributed tensor [tinygrad/uop/ops.py:2-5](). These operations work with a tuple of device strings that identify the physical devices involved (e.g., `("CUDA:0", "CUDA:1")`).

The logical sharding of tensors is controlled by the user-facing APIs `shard` and `shard_`, which partition tensors along specified axes, introducing an additional device axis annotated with `AxisType.DEVICE` to mark the distributed dimension [tinygrad/uop/ops.py:2-5](). The multi-device execution pipeline rewrites these high-level multi-device UOps into per-device schedules interleaved with efficient inter-device communication operations.

### Multi-Device Execution Pipeline

```mermaid
graph TD
    T["Tensor.shard(axis=0)"]
    U["UOp(Ops.MSTACK / Ops.MSELECT)\n(Multi-device Tensor UOps)"]
    PM["multi_pm\n(Pattern Matcher in tinygrad/schedule/multi.py)"]
    COMM["Communication Ops\n(e.g. Ops.ALLREDUCE, Ops.COPY)"]
    LOC["Per-Device UOps\n(ALU, REDUCE, VIEW)"]
    SCHED["ScheduleItem\n(Device-Specific Execution)"]
    RUN["run_linear / TinyJit Execution"]

    T --> U
    U --> PM
    PM -->|Rewrites| COMM
    PM -->|Rewrites| LOC
    COMM & LOC --> SCHED
    SCHED --> RUN
```

This pipeline works as follows:

1. **Tensor Sharding:** High-level APIs convert tensors into multi-device UOps with `MSTACK` and `MSELECT`, annotating the device splits [tinygrad/uop/ops.py:2-5]().
2. **Pattern Matching:** The `multi_pm` pattern matcher rewrites these multi-device ops into device-local kernel graphs augmented with communication ops such as `ALLREDUCE` for synchronization [tinygrad/schedule/multi.py:28-49]().
3. **Communication:** Primitive collective operations, including AllReduce, are inserted where needed to combine data across devices [tinygrad/schedule/multi.py:47-49]().
4. **Scheduling & Execution:** Device-specific schedules are generated and executed via run_linear or JIT to perform physical computation and communication [tinygrad/schedule/__init__.py:31-79]().

Sources: [tinygrad/schedule/multi.py:28-49](), [tinygrad/uop/ops.py:2-5](), [tinygrad/schedule/__init__.py:31-79]()

---

## Core Abstractions

### Tensor Sharding and Distribution

Tensor sharding partitions a tensor along a designated axis, distributing slices across multiple devices. This transformation embeds a logical device axis using `AxisType.DEVICE` so the system tracks data locality explicitly [tinygrad/uop/ops.py:2-3]().

Key UOps and Concepts:

```mermaid
graph TD
  subgraph "UOp Primitives (tinygrad/uop/ops.py)"
    MSELECT["Ops.MSELECT\n(Select device shard)"]
    MSTACK["Ops.MSTACK\n(Stack device shards)"]
    ALLREDUCE["Ops.ALLREDUCE\n(Collective reduce operation)"]
    UNSHARD["Ops.UNSHARD\n(Represents sharded tensor)"]
  end

  subgraph "Scheduling & Rewrite Logic (tinygrad/schedule/multi.py)"
    PM["multi_pm Pattern Matcher"]
    ALU_MULTI["alu_multi\n(ALU ops on multi-device)"]
    REDUCE_MULTI["reduce_multi\n(Reduce ops)"]
    RESHAPE_MULTI["reshape_multi"]
    SHARD_SRCS["shard_srcs\n(Shard normalization)"]
  end

  MSELECT --> PM
  MSTACK --> PM
  UNSHARD --> PM

  PM --> ALU_MULTI
  PM --> REDUCE_MULTI
  PM --> RESHAPE_MULTI
  ALU_MULTI --> SHARD_SRCS
```

- `Ops.MSTACK` combines tensors from multiple devices into one multi-device tensor [tinygrad/uop/ops.py:2-5]().
- `Ops.MSELECT` extracts the tensor shard for a specific device [tinygrad/uop/ops.py:2-5]().
- `Ops.UNSHARD` labels tensors that are split along a device axis [tinygrad/uop/ops.py:2-5]().
- The `multi_pm` pattern matcher handles the rewriting of these multi-device primitives into per-device operations and communication instructions [tinygrad/schedule/multi.py:28-45]().

Higher-level APIs facilitate applying sharding semantics, enabling tensors to be partitioned seamlessly across hardware [tinygrad/schedule/multi.py:54-76]().

For a comprehensive explanation of the underlying mechanisms, refer to **[Tensor Sharding and Distribution](#8.1)**.

Sources: [tinygrad/schedule/multi.py:28-76](), [tinygrad/uop/ops.py:2-5]()

---

### AllReduce and Collective Communication

Collective communication operations synchronize computations involving sharded tensors, especially reductions across device partitions. The collective AllReduce operation is a fundamental primitive to combine data from multiple devices efficiently.

This is embodied by `Ops.ALLREDUCE` in the UOp graph [tinygrad/uop/ops.py:2-3](). tinygrad implements multiple AllReduce algorithms, selected dynamically based on tensor sizes and device topology. The key implementation function is `handle_allreduce` in `schedule/allreduce.py` [tinygrad/schedule/multi.py:47-49]():

```mermaid
graph LR
  subgraph "AllReduce Logic (schedule/allreduce.py)"
    HA["handle_allreduce(buf: UOp, red: UOp)"]
  end

  subgraph "Config Context Variables"
    RING["RING"]
    ALL2ALL["ALL2ALL"]
  end

  RING --> HA
  ALL2ALL --> HA

  HA --> NAIVE["Naive Implementation\n(Elementwise copy and sum)"]
  HA --> RING_STRAT["Ring Algorithm\n(Bandwidth-efficient token ring)"]
  HA --> ALL2ALL_STRAT["All-to-All Algorithm\n(Direct chunk exchanges)"]
```

Details of communication strategies:

- **Naive:** Simple, direct copies and reductions across devices. Suitable for small tensors or debugging [tinygrad/schedule/multi.py:24-35]().
- **Ring:** Implements a ring-based token passing protocol, reducing peak bandwidth demand for large tensor reductions.
- **All-to-All:** Permits direct chunks exchanges among all devices, reducing latency.

The efficient collective operations are crucial to maintain performance scaling when training large models across multiple GPUs or devices.

A detailed explanation with benchmarks and strategy comparisons is provided in **[AllReduce and Communication](#8.2)**.

Sources: [tinygrad/schedule/multi.py:24-49](), [tinygrad/uop/ops.py:2-3]()

---

## Multi-Device Memory Management and Optimizations

tinygrad's multi-device infrastructure carefully manages memory utilization and correctness across shards:

- **Gradient Computation:** Ensures that gradients propagate correctly across shards without duplication or missing contributions [tinygrad/mixin/gradient.py:90-91]().
- **`mstack_early_shrink`:** An optimization that moves shrinking (`Ops.SHRINK`) operations earlier in the multi-device stacking pipeline to minimize data movement between devices [tinygrad/schedule/multi.py:14-22]().
- **`ALLREDUCE_CAST`:** A runtime configuration allowing allreduce operations to perform intermediate copies in lower precision types (e.g., bfloat16) before accumulating in full precision float32, reducing communication bandwidth [tinygrad/schedule/multi.py:115-118]().
- **Hardware-Level Optimizations:** Support for peer-to-peer transfers and remote direct memory access enables efficient cross-device communication across networked nodes.

These optimizations synergize with the scheduling and communication layers to minimize memory usage and latency in distributed workflows.

Sources: [tinygrad/schedule/multi.py:14-22](), [tinygrad/schedule/multi.py:115-118](), [tinygrad/mixin/gradient.py:90-91]()

---

## Child Pages

- **[Tensor Sharding and Distribution](#8.1):** Detailed presentation of MSTACK/MSELECT UOps, the `multi_pm` rewriting engine inside `schedule/multi.py`, sharding semantics, multi-device buffer lifetimes, and tensor slicing APIs.
- **[AllReduce and Communication](#8.2):** In-depth coverage of collective algorithm implementations (naive, ring, all-to-all), context variables controlling communication patterns, multi-device synchronization mechanisms, RDMA backend integration, and thorough benchmarking.

---

## Summary Table of Key Entities

| Topic                         | Code Location                                  | Description                                        |
|-------------------------------|------------------------------------------------|---------------------------------------------------|
| Multi-device Tensor Ops        | `Ops.MSELECT`, `Ops.MSTACK`, `Ops.ALLREDUCE` <br> [tinygrad/uop/ops.py:2-5]() | UOp primitives representing sharded tensors      |
| Multi-device Pattern Matcher   | `multi_pm` PatternMatcher <br> [tinygrad/schedule/multi.py:28-45]()             | Core rewriting engine transforming multi-device graphs |
| ALU and Reduce Multi Rewrites  | `alu_multi`, `reduce_multi` <br> [tinygrad/schedule/multi.py:87-123]()           | Logic for sharded ALU and reduction ops           |
| Collective Operations          | `handle_allreduce` <br> [tinygrad/schedule/multi.py:47-49]()                  | Implementation of collective communication        |
| Shard Source Normalization     | `shard_srcs` <br> [tinygrad/schedule/multi.py:54-76]()                         | Helper logic for shard layout alignment           |

Sources: [tinygrad/schedule/multi.py:28-123](), [tinygrad/uop/ops.py:2-5]()

---

# End of Section 8: Multi-Device and Distributed Computing

---

