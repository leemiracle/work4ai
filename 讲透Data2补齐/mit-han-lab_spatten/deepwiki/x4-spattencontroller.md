<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/spatten · extra page SpAttenController · fetched 2026-11-22 -->

# SpAttenController

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala](spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala)

</details>



## Purpose and Scope

The `SpAttenController` is the top-level orchestrator for the SpAtten hardware accelerator pipeline. It coordinates the complete attention computation workflow from request input through token selection and final output generation. This component instantiates and wires together all specialized units (matrix fetchers, compute engines, buffers, TopK selector) and implements the multi-stage pipeline logic including progressive quantization and requantization feedback loops.

For details on individual compute units coordinated by this controller, see [Compute Units](#4.2.4). For the TopK selection engine, see [TopK Engine](#4.2.2). For buffer management implementation, see [Buffer Management](#4.2.5).

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:1-790]()

---

## Architecture Overview

The `SpAttenController` implements a **streaming multi-stage pipeline** using SpinalHDL's `Stageable` pattern. It processes attention requests sequentially through distinct pipeline stages, with each stage performing a specific task and passing results to the next stage via Stream interfaces.

### Component Hierarchy

```mermaid
graph TB
    SpAttenController["SpAttenController<br/>(Top-Level Orchestrator)"]
    
    subgraph "Memory Management"
        KeyBufMgr["keybuf_alloc_inst<br/>BufferManager"]
        ValBufMgr["valbuf_alloc_inst<br/>BufferManager"]
        KeyBuf["buffer_key<br/>Buffer[SInt, BufferTag]"]
        ValBuf["buffer_val<br/>Buffer[SInt, BufferTag]"]
    end
    
    subgraph "Data Movement"
        MatFetch["mat_fetcher_inst<br/>MatrixFetcher"]
        ScoreBuf["score_buf<br/>MultiPortRAMFactory"]
    end
    
    subgraph "Compute Engines"
        DotProd["dotproduct_inst<br/>DotProduct"]
        Softmax["softmax_inst<br/>Softmax"]
        MultVal["multvalue_inst<br/>MultiplyValue"]
    end
    
    subgraph "Selection & Decision"
        TopK["topk_inst<br/>TopK or TopKDummy"]
        RequantDec["requant_inst<br/>RequantDecision"]
    end
    
    SpAttenController --> KeyBufMgr
    SpAttenController --> ValBufMgr
    SpAttenController --> KeyBuf
    SpAttenController --> ValBuf
    SpAttenController --> MatFetch
    SpAttenController --> ScoreBuf
    SpAttenController --> DotProd
    SpAttenController --> Softmax
    SpAttenController --> MultVal
    SpAttenController --> TopK
    SpAttenController --> RequantDec
    
    MatFetch -.AXI4 Read.-> DRAM["io.bus<br/>(DRAM Interface)"]
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-47]()

### I/O Interface

The controller exposes three main interfaces:

| Port | Direction | Type | Purpose |
|------|-----------|------|---------|
| `io.bus` | Master | `Vec[Axi4ReadOnly]` | AXI4 read channels for DRAM access (size: `numMatrixFetcherChannel`) |
| `io.req` | Slave | `Stream[Fragment[SpAttenRequest]]` | Input stream of attention requests |
| `io.resp` | Master | `Stream[SpAttenResponse]` | Output stream of attention results |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:14-18]()

---

## Pipeline Stages

The pipeline consists of **15 named stages** that process requests from input to output. The stages are implemented using SpinalHDL's `StageComponent` pattern, which provides automatic flow control and backpressure management.

### Stage Flow Diagram

```mermaid
graph LR
    Input["io.req<br/>(Input)"]
    
    S1["stageAllocKeyBuffer<br/>Allocate Key Buffer"]
    S2["stageRequantizeOrRelease<br/>Requant Decision"]
    S3["stagePrepareWriteKeyBuffer<br/>Setup Key Write"]
    S4["areaFetchKeyMat<br/>Fetch Keys from DRAM"]
    S5["stagePrepareReadKeyBuffer<br/>Setup Key Read"]
    S6["stageDotProduct<br/>Q*K Computation"]
    S7["stageSoftmax<br/>Score Normalization"]
    S8["stageRequantDecision<br/>Check Confidence"]
    S9["stageRequantBuffer<br/>Buffer Requant Requests"]
    S10["stageRebatch<br/>Adjust Batch IDs"]
    S11["areaReloadIndexes<br/>Restore Index Info"]
    S12["stageAdjustFragmentLen<br/>Adjust Fragment Length"]
    S13["stageTopK<br/>Select Top-K Tokens"]
    S14["stageAllocValBuffer<br/>Allocate Value Buffer"]
    S15["stagePrepareWriteValBuffer<br/>Setup Value Write"]
    S16["stageFetchValMat<br/>Fetch Values from DRAM"]
    S17["stagePrepareReadValBuffer<br/>Setup Value Read"]
    S18["stageMultiplyValue<br/>Attention*Value"]
    
    Output["io.resp<br/>(Output)"]
    
    Input --> S1
    S1 --> S2
    S2 --> S3
    S2 --> S4
    S2 --> S5
    S2 --> S6
    S4 --> KeyBuf["Key Buffer Write"]
    KeyBuf --> S6
    S6 --> S7
    S7 --> S8
    S8 -.Requant Feedback.-> S2
    S8 --> S9
    S9 --> S10
    S10 --> S11
    S11 --> S12
    S12 --> S13
    S13 --> S14
    S14 --> S15
    S14 --> S16
    S14 --> S17
    S14 --> S18
    S16 --> ValBuf["Value Buffer Write"]
    ValBuf --> S18
    S18 --> Output
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:76-787]()

---

## Key Data Structures

### RequestEx

The `RequestEx` bundle extends the base `SpAttenRequest` with additional pipeline metadata:

```scala
case class RequestEx() extends Bundle {
    val req               = SpAttenRequest(config)
    val is_last_in_batch  = Bool
    val is_requantize     = Bool
    val buf_addr          = genBufAddr()
    val alloc_handle      = cloneOf(keybuf_alloc_inst.io.alloc_resp.handle)
    val batch_id          = genBatchId()
    val part_id           = genPartId()
}
```

| Field | Type | Purpose |
|-------|------|---------|
| `req` | `SpAttenRequest` | Original request with query vector and metadata |
| `is_last_in_batch` | `Bool` | Indicates last fragment when `fused_mat > 1` |
| `is_requantize` | `Bool` | Marks requests that are re-executing with higher precision |
| `buf_addr` | Buffer address | Starting address in key/value buffer |
| `alloc_handle` | Allocation handle | Handle for buffer deallocation |
| `batch_id` | Counter | Unique ID to track requests through pipeline |
| `part_id` | Counter | Part index when matrix is split across multiple batches |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:66-74]()

### BufferTag

The `BufferTag` is attached to buffer lines to track ownership:

```scala
case class BufferTag() extends Bundle {
    val batch_id      = genBatchId()
    val is_requantize = Bool
}
```

This tag enables correct matching of read operations to previously written data, especially important when multiple requests are in-flight.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:177-180]()

### ScoreBufferLine

The score buffer stores pruned token indexes for each request:

```scala
case class ScoreBufferLine() extends Bundle {
    val indexes   = Vec(UInt(log2Up(maxNumKey) bits), numMatrixFetcherChannel)
    val num_index = UInt(log2Up(numMatrixFetcherChannel + 1) bits)
}
```

This buffer is initialized with shuffled sequences and read during key/value matrix fetching to determine which specific tokens to load from DRAM.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:20-33]()

---

## Detailed Stage Descriptions

### Stage 1: stageAllocKeyBuffer

**Purpose:** Allocate buffer space for the key matrix and assign batch/part IDs to requests.

**Key Logic:**
- Calculates required buffer lines using `keymatNumLines()` helper function
- Only allocates space for first fragment in a batch (`input.isFirst`)
- Assigns monotonically increasing `batch_id` counters
- Tracks `part_id` for multi-part batches when `fused_mat > 1`

```mermaid
graph LR
    Input["io.req<br/>(SpAttenRequest)"]
    Alloc["BufferManager<br/>Allocation"]
    Counter1["batch_id<br/>Counter"]
    Counter2["part_id<br/>Counter"]
    Output["RequestEx<br/>(with buf_addr)"]
    
    Input --> Alloc
    Alloc --> Counter1
    Alloc --> Counter2
    Counter1 --> Output
    Counter2 --> Output
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:79-129]()

### Stage 2: stageRequantizeOrRelease

**Purpose:** Handle requantization feedback and buffer deallocation using a FIFO to manage request ordering.

**Key Logic:**
- Uses a `StreamFifo` with depth 16 to buffer requests
- Joins FIFO output with `requantize_report` stream from later stage
- Demultiplexes to either release buffer or requantize
- Released buffers are only deallocated when `is_last_in_batch` is true
- Requantize requests loop back into the pipeline with `is_requantize = True`

**Requantization Feedback Loop:**
```mermaid
graph TB
    NewReq["New Requests<br/>(from stageAllocKeyBuffer)"]
    FIFO["StreamFifo<br/>(depth=16)"]
    Report["requantize_report<br/>(from stageRequantDecision)"]
    Join["StreamJoin"]
    Demux["StreamDemux<br/>(need_requantize)"]
    Release["Release Buffer<br/>(to BufferManager)"]
    Requant["Requantize Path<br/>(loop back)"]
    Output["To stagePrepareWriteKeyBuffer"]
    
    NewReq --> FIFO
    FIFO --> Join
    Report --> Join
    Join --> Demux
    Demux -->|0| Release
    Demux -->|1| Requant
    Requant --> NewReq
    Demux --> Output
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:140-175]()

### Stage 3-4: Key Matrix Fetching Pipeline

**Stage 3: stagePrepareWriteKeyBuffer**
- Configures write ports for the key buffer
- Sets up addressing based on whether it's initial fetch or requantization
- For requantization: writes to interleaved addresses with `addr_inc = maxFusedMatrix`
- For normal: writes sequentially or in fused batches depending on `fused_mat`

**Stage 4: areaFetchKeyMat**
- Reads pruned indexes from `score_buf` using a counter
- Converts indexes to DRAM addresses: `index * key_vector_size + base_addr`
- Handles both initial fetch (`high_bits = True`) and requantization (`high_bits = False`)
- Streams fetched data directly to key buffer write ports

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:201-249](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:269-318]()

### Stage 5-6: Dot Product Computation

**Stage 5: stagePrepareReadKeyBuffer**
- Configures read port for key buffer based on `buf_addr` and `part_id`
- Reads entire key matrix sequentially

**Stage 6: stageDotProduct**
- Instantiates `DotProduct` component
- Streams key vectors from buffer and pairs with query vector
- Computes `Q * K^T` for all key vectors
- Produces stream of attention scores

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:340-366]()

### Stage 7-8: Softmax and Requantization Decision

**Stage 7: stageSoftmax**
- Currently a **passthrough** (dummy implementation) due to Verilator floating-point limitations
- In full implementation, would normalize scores using softmax function

**Stage 8: stageRequantDecision**
- Uses `RequantDecision` component to check confidence of attention scores
- Compares scores against `thres_requantize` threshold
- Generates `requantize_report` with `need_requantize` flag
- Reports only for head of transaction (`throwWhen(isTail)`)
- Prevents re-requantization by checking `!context.is_requantize`

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:368-406]()

### Stage 9: stageRequantBuffer

**Purpose:** Manage requests that are waiting for earlier requantization operations to complete.

**Complex Ordering Logic:**
- Maintains two counters: `need_requant_counter` and `finish_requant_counter`
- Buffers normal requests in FIFO when requantization is pending
- Each buffered request stores `num_requant_before_this` to track ordering
- FIFO output is halted until all preceding requantizations complete
- Ensures **correct ordering** when mixing requantized and normal requests

```mermaid
graph TB
    Input["Input Stream"]
    NeedReq["need_requant_counter<br/>(increments on requant)"]
    FIFO["StreamFifo<br/>(sizeRequantBuffer)"]
    FinishReq["finish_requant_counter<br/>(increments when requant completes)"]
    Arb["StreamArbiter<br/>(prioritize requant)"]
    Output["Output Stream"]
    
    Input --> NeedReq
    Input -->|Normal Requests| FIFO
    Input -->|Requant Requests| Arb
    FIFO -->|Halt until counter matches| Arb
    FinishReq -.Controls FIFO halt.-> FIFO
    Arb --> Output
    Output --> FinishReq
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:409-462]()

### Stage 10: stageRebatch

**Purpose:** Adjust `part_id` and `is_last_in_batch` flags for value matrix processing when quantization profiles differ between keys and values.

**Key Logic:**
- Uses a `part_id` counter that cycles based on `profile_val.fused_mat`
- In BERT mode (both profiles have `fused_mat = 1`), preserves original batch info
- In other modes, recomputes batch boundaries based on value matrix splitting

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:472-507]()

### Stages 11-13: TopK Selection Pipeline

**Stage 11: areaReloadIndexes**
- Reloads token indexes from `score_buf` (lost during earlier matrix fetch)
- Pairs each score with its corresponding token index
- Uses nested counters to track position within score buffer

**Stage 12: stageAdjustFragmentLen**
- Adjusts fragment length (`len`) to not exceed `key_fetch_num`
- Marks final fragment as `last = True`
- Filters out fragments beyond valid data range

**Stage 13: stageTopK**
- Instantiates TopK engine (either `TopK` or `TopKDummy` based on `useDummyTopK` flag)
- Handles special case where `val_fetch_num >= key_fetch_num` (skip TopK)
- Tracks in-flight transactions to prevent ordering issues
- Produces stream of top-K scored token indexes

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:526-613]()

### Stages 14-17: Value Matrix Processing

**Stage 14: stageAllocValBuffer**
- Allocates buffer space for value matrix
- Only allocates on first fragment with `part_id = 0`
- Reuses allocation handle across multiple parts
- Accepts release requests from final stage

**Stage 15: stagePrepareWriteValBuffer**
- Configures write ports for value buffer (similar to key buffer)

**Stage 16: stageFetchValMat**
- Implements "slowdown" mechanism because TopK produces `numSoftMaxUnit` indexes per cycle but MatrixFetcher needs `numMatrixFetcherChannel` addresses
- Accumulates indexes across multiple cycles before issuing fetch
- Converts indexes to DRAM addresses for value vectors
- Streams fetched data to value buffer

**Stage 17: stagePrepareReadValBuffer**
- Configures read port for value buffer

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:617-747]()

### Stage 18: stageMultiplyValue

**Purpose:** Final stage that computes `Attention_Scores * Value_Matrix` and produces output.

**Key Logic:**
- Joins TopK output (scores) with value buffer output (value vectors)
- Instantiates `MultiplyValue` component
- Forks response to generate buffer release request
- Translates internal `RequestEx` format to output `SpAttenResponse` format

**Synchronization:**
- Uses `StreamJoin.arg()` to ensure scores and values arrive together
- Includes queue with depth `numMatrixFetcherChannel / numSoftMaxUnit * maxFusedMatrix * 8` for buffering

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:749-787]()

---

## Component Instantiation and Configuration

### Matrix Fetcher

The controller instantiates a single `MatrixFetcher` shared between key and value fetches:

```scala
val mat_fetcher_inst = new MatrixFetcher(MatrixFetcherContext())(config)
(mat_fetcher_inst.io.bus, io.bus).zipped.foreach { _ >> _ }
```

Context includes `is_value_req` flag to distinguish request types. The `stageMatFetcherManager` stage multiplexes and demultiplexes requests/responses.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:46-266]()

### Buffer Components

Two `Buffer` instances are created with identical configuration but separate tags:

| Buffer | Purpose | Tag Comparison |
|--------|---------|----------------|
| `buffer_key` | Store key matrix | Exact match on `BufferTag` |
| `buffer_val` | Store value matrix | Match only `batch_id` field |

Buffer configuration parameters:
- `sizeLine`: `numMultipliers` (elements per line)
- `numLines`: `numBufferLines` (total capacity)
- `numWritePorts`: `maxFusedMatrix` (parallel write channels)
- `numReadPorts`: 1 (single read port)
- `numBanks`: `maxFusedMatrix` (banking for conflict-free access)

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:182-197](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:655]()

### TopK Engine Selection

The controller supports two TopK implementations via compile-time flag:

```scala
val topk_inst = if (useDummyTopK) { 
    new TopKDummy(TopK.Config(...))
} else {
    new TopK(TopK.Config(...))
}
```

Configuration specifies:
- Element type: `TopKElement()` (score + index)
- Context type: `RequestEx()`
- Array dimensions: `numSoftMaxUnit` × `maxNumKey`
- Comparison functions for sorting

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:509-523]()

---

## Helper Functions and Utilities

### Buffer Size Calculation

Two helper functions compute required buffer lines:

```scala
private def keymatNumLines(metadata: SpAttenRequestMetadata) = {
    val num_vector_per_buf_line = numMultipliers / sizeD
    val num_lines_raw = (metadata.key_fetch_num + num_vector_per_buf_line - 1) / num_vector_per_buf_line
    (num_lines_raw + maxFusedMatrix - 1) / maxFusedMatrix * maxFusedMatrix
}
```

Logic:
1. Calculate vectors per line based on buffer width and dimension
2. Compute raw line count with ceiling division
3. Round up to multiple of `maxFusedMatrix` for alignment

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:55-64]()

### Reusable Buffer Preparation

The `prepareWriteBuffer()` and `prepareReadBuffer()` functions are **higher-order** functions that generate buffer configuration logic:

```scala
private def prepareWriteBuffer(
    self: StageImplementation,
    input: Stream[RequestEx], 
    buffer: Buffer[SInt, BufferTag, NoData, NoData],
    numLines: (SpAttenRequestMetadata) => UInt,
    getProfile: (SpAttenRequestMetadata) => QuantProfile) = new Area { ... }
```

These functions abstract the pattern of:
1. Forking input stream across write ports
2. Computing addresses based on requantization mode
3. Setting write masks for selective bit updates
4. Consuming write responses

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:201-242](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:320-337]()

---

## Stream Flow Control Patterns

### StreamFork and StreamDemux

The controller extensively uses stream utilities:

```scala
val output_alloc_key_forked = StreamFork(stageRequantizeOrRelease.output, 4)
```

This creates **4 independent streams** from single source:
- Fork 0 → `stagePrepareWriteKeyBuffer`
- Fork 1 → `areaFetchKeyMat`
- Fork 2 → `stagePrepareReadKeyBuffer`
- Fork 3 → `stageDotProduct`

All forks must be ready before source advances.

**StreamDemux** routes based on condition:
```scala
val input_demuxed = StreamDemux(input, input_should_skip_topk.asUInt, 2)
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:199](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:592]()

### StreamArbiter for Priority Merging

Arbiters combine multiple streams with priority policies:

```scala
val input = StreamArbiterFactory.lowerFirst.transactionLock.onArgs(input_requantize, input_new)
```

- `lowerFirst`: Lower index has priority
- `transactionLock`: Lock arbiter during multi-cycle transactions
- Used for requantization feedback (prioritize requant over new requests)

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:147]()

---

## Configuration Parameters

The `SpAttenController` uses implicit `SpAttenConfig` for parameterization:

| Parameter | Usage |
|-----------|-------|
| `numMatrixFetcherChannel` | Number of parallel DRAM read channels, size of AXI4 bus vector |
| `numBufferLines` | Capacity of key/value buffers |
| `numMultipliers` | Width of buffer lines, compute array width |
| `maxFusedMatrix` | Maximum batch size for fused matrix operations |
| `numSoftMaxUnit` | Width of softmax processing array |
| `sizeD` | Default attention head dimension |
| `maxNumKey` | Maximum number of key tokens |
| `maxBatchSize` | Maximum number of parts when matrix is split |
| `widthQuantValue` | Bit width of quantized values |
| `dramBusConfig` | AXI4 bus configuration |
| `useDummyTopK` | Boolean flag to select TopK implementation |

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-12]()

---

## Debugging and Assertions

The controller includes numerous assertions for correctness:

- Buffer overflow detection: `assert(!need_requant_counter.willOverflow)`
- Dimension validation: `assert(!input.valid || input.metadata.size_d === sizeD)`
- Batch consistency: `assert(fused_mat === 1 || fused_mat === part_id.value + 1)`
- Synchronization: `assert(input.last === input_buffer.last)`
- Counter validity: `assert(num_onfly_transaction =/= num_onfly_transaction.maxValue)`

These assertions fire during simulation if invariants are violated.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:83](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:104](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:425-426](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:759](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:605]()

---

## Performance Considerations

### Pipeline Parallelism

The controller achieves high throughput through:
1. **Multiple in-flight requests**: Each stage can process different requests simultaneously
2. **Forked streams**: Independent paths process same data for different purposes
3. **Buffer banking**: `maxFusedMatrix` banks enable parallel writes without conflicts

### Backpressure Handling

The `haltWhen()` construct provides **explicit backpressure**:
- `input_new.haltWhen(req_fifo.io.availability < depthReqFIFO / 2)` prevents FIFO overflow
- `requant_fifo.io.pop.haltWhen(num_requant_before_this > finish_requant_counter)` enforces ordering

### Memory Bandwidth Optimization

The progressive quantization scheme reduces memory traffic:
1. Initial fetch loads only MSBs (high bits) of quantized values
2. If confidence is low, requantization fetches LSBs
3. Selective write with `mask` updates only needed bits

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:144](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:450](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:230-232]()

---

## Summary

The `SpAttenController` implements a sophisticated 18-stage pipeline that:
- Manages buffer allocation/deallocation for key and value matrices
- Implements progressive quantization with requantization feedback
- Coordinates matrix fetching, dot product, softmax, and TopK selection
- Handles complex ordering requirements when mixing normal and requantized requests
- Provides extensive configurability through implicit config parameters
- Uses SpinalHDL stream abstractions for clean pipeline composition

The controller serves as the central orchestrator that connects all specialized hardware units into a cohesive attention computation engine optimized for token-pruned inference.

---

