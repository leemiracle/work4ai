<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/spatten · extra page TopK Engine · fetched 2026-11-22 -->

# TopK Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala](spatten_hardware/hardware/src/main/scala/spatten/TopK.scala)

</details>



## Purpose and Scope

The TopK Engine is a hardware component that dynamically selects the top-k most important elements from a stream of data based on their scores. In the SpAtten architecture, it determines which tokens and heads should be retained during attention computation, implementing the cascade pruning strategy in hardware. This page documents the implementation, configuration, and internal architecture of the TopK module.

For information about how TopK fits into the overall attention pipeline, see [Pipeline Overview](#4.1). For details on the QuickSelect algorithm used internally, see [Utility Components](#4.5).

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:1-226](), [README.md:98-98]()

---

## Overview

The TopK Engine receives a stream of scored elements (e.g., attention probabilities) and outputs only the top-k elements based on a comparison function. Unlike traditional sorting, TopK uses a selection algorithm to find the k-th largest element efficiently, then filters all elements based on this threshold. This approach is more hardware-efficient than full sorting when k << n.

### Key Characteristics

| Property | Description |
|----------|-------------|
| **Algorithm** | QuickSelect-based selection + PrefixSum-based filtering |
| **Parallelism** | Configurable parallel processing width |
| **Latency Model** | Supports both dummy (cycle-accurate) and real implementation |
| **Data Flow** | Streaming interface with fragmented transactions |
| **Capacity** | Handles data sets larger than parallelism via streaming |

The TopK engine is critical for implementing SpAtten's dynamic token and head pruning, where attention scores are computed for all tokens/heads first, then only the most important ones are selected for subsequent computation stages.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:6-25](), [README.md:98-99]()

---

## System Architecture

```mermaid
graph TB
    subgraph "TopK Engine Architecture"
        INPUT["Input Stream<br/>(Fragment[Request])"]
        
        subgraph "TopKDummy Variant"
            DUMMY_FIFO["StreamFifo<br/>(capacity/parallelism)"]
            DUMMY_CYCLE["Cycle Counter<br/>(funcGetCycle)"]
            DUMMY_FILTER["Filter & Truncate<br/>(based on target)"]
        end
        
        subgraph "TopK Real Implementation"
            FORK["StreamFork<br/>(3-way)"]
            
            subgraph "Path 1: K-th Element Selection"
                QS["QuickSelect<br/>(finds k-th element)"]
            end
            
            subgraph "Path 2: Data Buffering"
                DATA_FIFO["Data FIFO<br/>(capacity/parallelism)"]
            end
            
            subgraph "Path 3: Context Preservation"
                CTX_FIFO["Context FIFO<br/>(depth=2)"]
            end
            
            COMPARE["Compare with K<br/>(funcComp, funcEqual)"]
            PSUM["PrefixSum<br/>(equal elements)"]
            ZE["ZeroEliminator<br/>(compact output)"]
        end
        
        OUTPUT["Output Stream<br/>(Fragment[Response])"]
    end
    
    INPUT --> DUMMY_FIFO
    DUMMY_FIFO --> DUMMY_CYCLE
    DUMMY_CYCLE --> DUMMY_FILTER
    DUMMY_FILTER --> OUTPUT
    
    INPUT --> FORK
    FORK --> QS
    FORK --> DATA_FIFO
    FORK --> CTX_FIFO
    
    QS --> COMPARE
    DATA_FIFO --> COMPARE
    COMPARE --> PSUM
    PSUM --> ZE
    CTX_FIFO --> ZE
    ZE --> OUTPUT
    
    style QS fill:#f9f9f9
    style PSUM fill:#f9f9f9
    style ZE fill:#f9f9f9
```

The TopK engine has two implementation variants:

1. **TopKDummy**: A simplified implementation that uses precomputed cycle counts to model TopK latency without performing actual selection. Used for fast simulation when cycle-accurate TopK behavior is not critical.

2. **TopK**: The full implementation that performs actual top-k selection using a multi-stage pipeline involving QuickSelect, comparison, prefix sum, and zero elimination.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:35-88](), [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:91-226]()

---

## Configuration and Interfaces

### Configuration

The TopK engine is configured via the `TopK.Config` case class:

```scala
case class Config[T <: Data, TContext <: Data](
    genT: HardType[T],           // Element data type
    genContext: HardType[TContext], // Context data type
    parallelism: Int,             // Parallel processing width
    capacity: Int,                // Maximum dataset size
    funcComp: (T, T) => Bool,     // Comparison function (greater-than)
    funcEqual: (T, T) => Bool     // Equality function
)
```

| Parameter | Purpose |
|-----------|---------|
| `genT` | Hardware type for scored elements (e.g., attention probabilities) |
| `genContext` | Hardware type for associated context data passed through pipeline |
| `parallelism` | Number of elements processed per cycle |
| `capacity` | Maximum total elements across all fragments |
| `funcComp` | Function defining "greater than" relationship |
| `funcEqual` | Function defining equality between elements |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:7-13]()

### Request Interface

```scala
case class Request[T <: Data, TContext <: Data](config: Config[T, TContext]) extends Bundle {
    val data    = Vec(config.genT(), config.parallelism)      // Parallel data elements
    val len     = UInt(log2Up(config.parallelism + 1) bits)   // Valid elements in this fragment
    val target  = UInt(log2Up(config.capacity) bits)          // Number of elements to keep (k)
    val context = config.genContext()                          // User context
}
```

The request is sent as a `Stream[Fragment[Request]]`, where:
- Multiple fragments can be sent to process datasets larger than `parallelism`
- `len` specifies how many elements in `data` are valid (≤ parallelism)
- `target` specifies k (the number of top elements to select)
- `last` signal in Fragment indicates the final fragment of a dataset

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:14-19]()

### Response Interface

```scala
case class Response[T <: Data, TContext <: Data](config: Config[T, TContext]) extends Bundle {
    val data    = Vec(config.genT(), config.parallelism)      // Selected elements
    val len     = UInt(log2Up(config.parallelism + 1) bits)   // Valid elements in this fragment
    val context = config.genContext()                          // Echoed user context
}
```

The response is sent as a `Stream[Fragment[Response]]`, containing only the top-k elements:
- Elements are output in fragments of up to `parallelism` elements each
- Total number of elements across all fragments equals `target` (or less if input had fewer)
- Elements are not necessarily sorted, only filtered

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:20-24]()

---

## TopKDummy Implementation

The `TopKDummy` class provides a cycle-accurate behavioral model without implementing actual selection logic. This is useful for system-level simulations where TopK latency matters but internal behavior does not.

```mermaid
graph LR
    INPUT["io.req<br/>(Fragment[Request])"]
    FIFO["StreamFifo<br/>(depth=capacity/parallelism)"]
    CYCLE["Cycle Counter<br/>(halts until funcGetCycle)"]
    TRUNC["Truncate Logic<br/>(sum_len vs target)"]
    OUTPUT["io.resp<br/>(Fragment[Response])"]
    
    INPUT --> FIFO
    FIFO --> CYCLE
    CYCLE --> TRUNC
    TRUNC --> OUTPUT
```

### Operation

1. **Buffering**: All request fragments are stored in a FIFO [TopK.scala:49-55]()
2. **Latency Modeling**: On first fragment, waits for `funcGetCycle(context)` cycles before producing output [TopK.scala:67-75]()
3. **Truncation**: Accumulates `len` across fragments in `sum_len` and truncates output when `sum_len >= target + 1` [TopK.scala:57-86]()
4. **Passthrough**: Data passes through unchanged; no actual selection is performed

The `funcGetCycle` parameter is typically derived from software profiling or analytical models of QuickSelect latency.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:37-88]()

---

## TopK Real Implementation

The full `TopK` class implements actual top-k selection using a four-stage pipeline.

### Stage Breakdown

```mermaid
graph TB
    subgraph "Stage 1: Fork and QuickSelect"
        INPUT["Input Request"]
        FORK["3-way StreamFork"]
        QS["QuickSelect<br/>(finds k-th element)"]
        DFIFO["Data FIFO"]
        CFIFO["Context FIFO"]
        
        INPUT --> FORK
        FORK -->|"Path 1"| QS
        FORK -->|"Path 2"| DFIFO
        FORK -->|"Path 3"| CFIFO
    end
    
    subgraph "Stage 2: Compare with K"
        WAIT["Wait for QuickSelect<br/>result"]
        COMP["Compare each element:<br/>less_than_k, equal_to_k"]
        
        DFIFO --> WAIT
        QS --> COMP
        WAIT --> COMP
    end
    
    subgraph "Stage 3: Prefix Sum"
        PSUM["PrefixSum on<br/>equal_to_k flags"]
        
        COMP --> PSUM
    end
    
    subgraph "Stage 4: Zero Elimination"
        KEEP["Calculate keep_data:<br/>less_than_k OR<br/>(equal_to_k AND psum <= keep_equal_num)"]
        ZE["ZeroEliminator<br/>(compact data)"]
        MERGE["Merge with context"]
        OUTPUT["Output Response"]
        
        PSUM --> KEEP
        KEEP --> ZE
        CFIFO --> MERGE
        ZE --> MERGE
        MERGE --> OUTPUT
    end
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:123-224]()

### Stage 1: Fork and QuickSelect

The input stream is forked into three paths [TopK.scala:123-146]():

| Path | Destination | Purpose |
|------|-------------|---------|
| 0 | QuickSelect | Find k-th largest element |
| 1 | Data FIFO | Buffer data until QuickSelect completes |
| 2 | Context FIFO | Preserve context for output |

The QuickSelect instance is configured with:
```scala
val quickSelectConfig = QuickSelect.Config(
    genT, 
    parallelism, 
    capacity, 
    parallelism * 2,  // Internal buffer depth
    funcComp          // Comparison function
)
```

QuickSelect processes all input fragments and outputs:
- `result`: The k-th largest element value
- `num_less`: Count of elements strictly less than result
- `target`: Echo of input target parameter

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:113-146]()

### Stage 2: Compare with K

Data from the FIFO is compared against the k-th element from QuickSelect [TopK.scala:148-166]():

```scala
to.fragment.less_than_k(i) := funcComp(from.fragment.data(i), quickselect_inst.io.resp.result) && in_range
to.fragment.equal_to_k(i)  := funcEqual(from.fragment.data(i), quickselect_inst.io.resp.result) && in_range
```

For each element, two boolean flags are generated:
- `less_than_k`: Element is strictly greater than k-th element (using `funcComp`)
- `equal_to_k`: Element equals k-th element (using `funcEqual`)

The stage also computes `keep_equal_num = target - num_less`, which determines how many elements equal to k should be kept to exactly reach the target count.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:148-166]()

### Stage 3: Prefix Sum

A PrefixSum module computes cumulative counts of elements equal to k [TopK.scala:168-188]():

```scala
prefixsum_inst.io.req << input.translateInto(...) { (to, from) => 
    to.data := Vec(from.fragment.equal_to_k.map(_.asUInt.resize(log2Up(parallelism + 1))))
    to.context := from
}
```

For each position i, `equal_prefix_sum(i)` contains the count of equal elements from position 0 to i (inclusive). This is used to determine which of the equal elements to keep.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:168-188]()

### Stage 4: Zero Elimination

The final stage uses ZeroEliminator to compact the output [TopK.scala:190-224]():

```scala
to.fragment.keep_data(i) := 
    from.fragment.less_than_k(i) || 
    (from.fragment.equal_to_k(i) && from.fragment.equal_prefix_sum(i) + cnt_equal_to_k <= from.fragment.keep_equal_num)
```

Elements are kept if:
1. They are strictly greater than k-th element, OR
2. They equal k-th element AND their cumulative position is within `keep_equal_num`

A register `cnt_equal_to_k` tracks the cumulative count of equal elements across fragments. The ZeroEliminator compacts the sparse vector into a dense output with no gaps.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:190-224]()

---

## Integration with SpAttenController

The TopK engine is instantiated in the SpAttenController to select important tokens after attention scores are computed. Here's how it's used:

```mermaid
graph LR
    SOFTMAX["Softmax<br/>(attention scores)"]
    REBATCH["Rebatch<br/>(adjust part_id)"]
    TOPK["TopK Engine<br/>(select top-k tokens)"]
    VALBUF["Value Buffer<br/>Allocation"]
    
    SOFTMAX --> REBATCH
    REBATCH --> TOPK
    TOPK --> VALBUF
    
    Note["TopK filters tokens<br/>based on attention<br/>probabilities"]
    TOPK -.-> Note
```

### Typical Configuration in SpAtten

| Parameter | Typical Value | Notes |
|-----------|---------------|-------|
| Element Type | `SInt(16 bits)` | Fixed-point attention scores |
| Parallelism | 16-64 | Matches memory bus width |
| Capacity | 2048-8192 | Maximum sequence length |
| Comparison | `(a, b) => a > b` | Select highest scores |

The TopK output determines which value vectors to fetch from DRAM, implementing the sparse attention pattern that gives SpAtten its efficiency.

**Sources:** [README.md:98-99](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala]()

---

## Performance Considerations

### Latency

| Stage | Latency |
|-------|---------|
| QuickSelect | O(n) average, varies with data distribution |
| Compare | 1 cycle (pipelined) |
| PrefixSum | log₂(parallelism) cycles |
| ZeroEliminator | 1-2 cycles (pipelined) |

Total latency depends primarily on QuickSelect, which uses a randomized algorithm with average O(n) comparisons but worst-case O(n²). The TopKDummy variant allows modeling different latency profiles.

### Throughput

Once the pipeline is full, the TopK engine can process one fragment per cycle (after initial QuickSelect latency). The ZeroEliminator may produce multiple output fragments from a single input fragment if the output density is high.

### Resource Utilization

- **FIFO Depth**: `capacity/parallelism` fragments for data, 2 entries for context
- **QuickSelect**: Dominates resource usage with internal buffers of `parallelism * 2` elements
- **PrefixSum**: Requires log₂(parallelism) adder stages
- **ZeroEliminator**: Parallel routing network scaled by parallelism

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:49](), [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:113-118]()

---

## Summary

The TopK Engine is a critical component for implementing dynamic sparsity in SpAtten. Its key design features include:

1. **Streaming Interface**: Handles datasets larger than available parallelism via fragmented transactions
2. **Selection Algorithm**: Uses QuickSelect for O(n) average-case k-th element finding
3. **Exact Semantics**: Handles ties correctly via prefix sum and counting
4. **Dual Implementation**: Supports both behavioral (TopKDummy) and structural (TopK) variants
5. **Pipeline Architecture**: Four-stage design enables high throughput after initial latency

The module's generic design (parameterized by type T and comparison functions) makes it reusable for different data types and selection criteria beyond attention scores.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/TopK.scala:1-226](), [README.md:98-99]()

---

