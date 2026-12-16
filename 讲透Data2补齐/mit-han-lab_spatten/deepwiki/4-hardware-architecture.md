<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/spatten · page 4 Hardware Architecture · fetched 2026-11-22 -->

# Hardware Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala](spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the SpAtten hardware accelerator architecture. It describes the high-level design principles, component organization, and pipeline structure of the RTL implementation. The hardware is designed to efficiently execute sparse attention computation with dynamic token pruning, head pruning, and progressive quantization for large language models.

For step-by-step instructions on running hardware simulations, see [Simulation and Testing](#5). For detailed documentation of individual components and their implementations, see [Core Components](#4.2). For understanding the software algorithms that inspired this hardware design, see [Software Guide](#3).

## Overview

The SpAtten hardware accelerator is implemented in Scala using SpinalHDL, a hardware description library that generates Verilog for simulation and synthesis. The design is centered around the `SpAttenController` class [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-790](), which orchestrates a multi-stage pipeline that processes attention computation requests.

### Design Philosophy

The hardware architecture is driven by three core principles:

1. **Memory-Centric Optimization**: Minimize DRAM bandwidth consumption through selective fetching of Key/Value tokens based on attention scores
2. **Progressive Refinement**: Use MSB-first computation with optional LSB fetching to trade computation for memory access
3. **Dynamic Adaptation**: Support runtime-determined pruning decisions through specialized TopK selection hardware

### System Configuration

The hardware is parameterized through the `SpAttenConfig` object, which controls key architectural parameters:

| Parameter | Configuration Field | Description |
|-----------|-------------------|-------------|
| Matrix Dimensions | `sizeD`, `maxNumKey` | Dimension size (typically 64) and maximum sequence length |
| Parallelism | `numMultipliers`, `numSoftMaxUnit` | Number of parallel multipliers and softmax units |
| Memory | `numBufferLines`, `numMatrixFetcherChannel` | On-chip buffer capacity and DRAM access parallelism |
| Quantization | `widthQuantValue`, `maxFusedMatrix` | Bit-width for quantized values and matrix fusion degree |

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-13](), [README.md:91-96]()

## High-Level Architecture

The following diagram shows the major hardware subsystems and their relationships:

```mermaid
graph TB
    subgraph "SpAtten Hardware Accelerator"
        CTRL["SpAttenController<br/>(Main Orchestrator)"]
        
        subgraph "Memory Subsystem"
            KEYBUF["buffer_key<br/>(Key Buffer)"]
            VALBUF["buffer_val<br/>(Value Buffer)"]
            KEYMGR["keybuf_alloc_inst<br/>(BufferManager)"]
            VALMGR["valbuf_alloc_inst<br/>(BufferManager)"]
            MATFETCH["mat_fetcher_inst<br/>(MatrixFetcher)"]
        end
        
        subgraph "Computation Subsystem"
            DOTPROD["dotproduct_inst<br/>(DotProduct - Q*K)"]
            SOFTMAX["softmax_inst<br/>(Softmax)"]
            MULTVAL["multvalue_inst<br/>(MultiplyValue - Prob*V)"]
        end
        
        subgraph "Selection Subsystem"
            TOPK["topk_inst<br/>(TopK)"]
            REQUANT["requant_inst<br/>(RequantDecision)"]
        end
        
        subgraph "External Interface"
            DRAMBUS["io.bus<br/>(AXI4 Read Channels)"]
            REQ["io.req<br/>(Request Stream)"]
            RESP["io.resp<br/>(Response Stream)"]
        end
    end
    
    REQ --> CTRL
    CTRL --> RESP
    
    CTRL --> KEYMGR
    CTRL --> VALMGR
    CTRL --> KEYBUF
    CTRL --> VALBUF
    CTRL --> MATFETCH
    CTRL --> DOTPROD
    CTRL --> SOFTMAX
    CTRL --> MULTVAL
    CTRL --> TOPK
    CTRL --> REQUANT
    
    MATFETCH --> DRAMBUS
    
    KEYMGR --> KEYBUF
    VALMGR --> VALBUF
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:11-48](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:353-789]()

## Component Organization

### Hierarchical Structure

The SpAtten hardware follows a hierarchical component organization. The `SpAttenController` instantiates and coordinates specialized functional units:

```mermaid
graph TD
    SPATTEN["SpAttenController"]
    
    BUFMGR_K["keybuf_alloc_inst<br/>(BufferManager)"]
    BUFMGR_V["valbuf_alloc_inst<br/>(BufferManager)"]
    BUF_K["buffer_key<br/>(Buffer)"]
    BUF_V["buffer_val<br/>(Buffer)"]
    
    MATFETCH["mat_fetcher_inst<br/>(MatrixFetcher)"]
    DOTPROD["dotproduct_inst<br/>(DotProduct)"]
    MULTVAL["multvalue_inst<br/>(MultiplyValue)"]
    SOFTMAX["softmax_inst<br/>(Softmax)"]
    TOPK["topk_inst<br/>(TopK)"]
    REQUANT["requant_inst<br/>(RequantDecision)"]
    
    SCOREBUF["score_buf<br/>(MultiPortRAMFactory)"]
    
    SPATTEN --> BUFMGR_K
    SPATTEN --> BUFMGR_V
    SPATTEN --> BUF_K
    SPATTEN --> BUF_V
    SPATTEN --> MATFETCH
    SPATTEN --> DOTPROD
    SPATTEN --> MULTVAL
    SPATTEN --> SOFTMAX
    SPATTEN --> TOPK
    SPATTEN --> REQUANT
    SPATTEN --> SCOREBUF
```

**Component Instantiation Locations**:
- `keybuf_alloc_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:45]()
- `mat_fetcher_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:46]()
- `buffer_key`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:197]()
- `buffer_val`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:655]()
- `dotproduct_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:353]()
- `softmax_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:371]()
- `requant_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:386]()
- `topk_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:511-523]()
- `multvalue_inst`: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:765]()

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:45-46](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:197](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:353-765]()

### Stage-Based Pipeline

The controller organizes computation into stages using the `Stage` abstraction. Each stage represents a pipeline stage with defined input/output streams:

| Stage Class | Purpose | Key Component |
|------------|---------|---------------|
| `stageAllocKeyBuffer` | Allocate buffer space for incoming keys | `keybuf_alloc_inst` |
| `stageRequantizeOrRelease` | Handle requantization requests or release buffers | Request FIFO |
| `stagePrepareWriteKeyBuffer` | Configure buffer write operations | `buffer_key` write ports |
| `stagePrepareReadKeyBuffer` | Configure buffer read operations | `buffer_key` read port |
| `stageDotProduct` | Compute Q*K attention scores | `dotproduct_inst` |
| `stageSoftmax` | Normalize attention scores | `softmax_inst` |
| `stageRequantDecision` | Decide if LSB fetching needed | `requant_inst` |
| `stageRequantBuffer` | Buffer requests during requantization | Request FIFO |
| `stageRebatch` | Adjust batching for value processing | Part ID counter |
| `stageTopK` | Select top-K tokens/heads | `topk_inst` |
| `stageAllocValBuffer` | Allocate buffer space for values | `valbuf_alloc_inst` |
| `stagePrepareWriteValBuffer` | Configure value buffer writes | `buffer_val` write ports |
| `stageFetchValMat` | Fetch value matrix from DRAM | `mat_fetcher_inst` |
| `stagePrepareReadValBuffer` | Configure value buffer reads | `buffer_val` read port |
| `stageMultiplyValue` | Compute final attention output | `multvalue_inst` |

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:79-129](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:140-175](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:245-786]()

## Pipeline Data Flow

The following diagram illustrates the complete data flow through the SpAtten pipeline, showing how a request transforms through each stage:

```mermaid
graph TB
    START["io.req<br/>(SpAttenRequest)"]
    
    ALLOC_KEY["stageAllocKeyBuffer<br/>Allocate Key Buffer Space"]
    REQUANT_OR_REL["stageRequantizeOrRelease<br/>Handle Requantization Loop"]
    
    FORK1["StreamFork(4)"]
    
    PREP_WRITE_KEY["stagePrepareWriteKeyBuffer<br/>Configure Write Ports"]
    FETCH_KEY["areaFetchKeyMat<br/>Fetch Keys from DRAM"]
    PREP_READ_KEY["stagePrepareReadKeyBuffer<br/>Configure Read Port"]
    DOTPROD_STAGE["stageDotProduct<br/>Compute Q*K Scores"]
    
    SOFTMAX_STAGE["stageSoftmax<br/>Normalize Scores"]
    REQUANT_DEC["stageRequantDecision<br/>Check Confidence"]
    REQUANT_BUF["stageRequantBuffer<br/>Buffer During Requant"]
    REBATCH["stageRebatch<br/>Adjust Batching"]
    
    RELOAD_IDX["areaReloadIndexes<br/>Restore Token Indices"]
    ADJ_LEN["stageAdjustFragmentLen<br/>Adjust Fragment Length"]
    TOPK_STAGE["stageTopK<br/>Select Top-K Tokens"]
    
    ALLOC_VAL["stageAllocValBuffer<br/>Allocate Value Buffer"]
    FORK2["StreamFork(4)"]
    
    PREP_WRITE_VAL["stagePrepareWriteValBuffer<br/>Configure Write Ports"]
    FETCH_VAL["stageFetchValMat<br/>Fetch Values from DRAM"]
    PREP_READ_VAL["stagePrepareReadValBuffer<br/>Configure Read Port"]
    MULTVAL_STAGE["stageMultiplyValue<br/>Compute Prob*V"]
    
    END["io.resp<br/>(SpAttenResponse)"]
    
    START --> ALLOC_KEY
    ALLOC_KEY --> REQUANT_OR_REL
    REQUANT_OR_REL --> FORK1
    
    FORK1 --> PREP_WRITE_KEY
    FORK1 --> FETCH_KEY
    FORK1 --> PREP_READ_KEY
    FORK1 --> DOTPROD_STAGE
    
    FETCH_KEY -.Write.-> PREP_WRITE_KEY
    PREP_READ_KEY -.Read.-> DOTPROD_STAGE
    
    DOTPROD_STAGE --> SOFTMAX_STAGE
    SOFTMAX_STAGE --> REQUANT_DEC
    
    REQUANT_DEC -.Requant Needed.-> REQUANT_OR_REL
    
    REQUANT_DEC --> REQUANT_BUF
    REQUANT_BUF --> REBATCH
    REBATCH --> RELOAD_IDX
    RELOAD_IDX --> ADJ_LEN
    ADJ_LEN --> TOPK_STAGE
    
    TOPK_STAGE --> ALLOC_VAL
    ALLOC_VAL --> FORK2
    
    FORK2 --> PREP_WRITE_VAL
    FORK2 --> FETCH_VAL
    FORK2 --> PREP_READ_VAL
    FORK2 --> MULTVAL_STAGE
    
    FETCH_VAL -.Write.-> PREP_WRITE_VAL
    PREP_READ_VAL -.Read.-> MULTVAL_STAGE
    
    MULTVAL_STAGE --> END
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:79-789](), [README.md:91-102]()

## Request and Response Format

### Input Request Structure

The hardware receives requests through the `io.req` stream interface. Each request is wrapped in a `Fragment` to support transaction boundaries:

**`SpAttenRequest` Bundle** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:16]():
- `query`: Query vector (Q) for attention computation
- `metadata`: `SpAttenRequestMetadata` containing:
  - `key_base_addr`, `val_base_addr`: DRAM addresses for Key and Value matrices
  - `key_requant_base_addr`: DRAM address for LSB bits of keys (progressive quantization)
  - `key_fetch_num`, `val_fetch_num`: Number of tokens to fetch
  - `size_d`: Dimension size (head dimension)
  - `profile_key`, `profile_val`: Quantization profiles (`QuantProfile` with `bit_count` and `fused_mat`)
  - `thres_requantize`: Confidence threshold for requantization decision
  - `topk_latency`: Latency parameter for TopK operation

The `Fragment` wrapper includes a `last` signal to indicate the final fragment of a multi-part request.

### Output Response Structure

The hardware produces results through the `io.resp` stream interface:

**`SpAttenResponse` Bundle** [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:17]():
- `results`: Computed attention output vector (weighted sum of Values)
- `metadata`: Echo back of request metadata for tracking

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:14-18]()

## Key Architectural Features

### 1. Dynamic Buffer Management

The hardware uses two separate buffer managers (`BufferManager`) for Key and Value storage. These managers implement dynamic allocation and deallocation:

- **Allocation**: When a request arrives, the manager allocates contiguous buffer lines
- **Release**: After computation completes, buffer space is freed for reuse
- **Batching**: Multiple requests can be in-flight, with `batch_id` preventing conflicts

The `BufferManager` configuration [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:45]():
```scala
new BufferManager(
    BufferManager.Config(numBufferLines, 16),  // Total lines, max in-flight allocations
    Fragment(SpAttenRequest(config)),          // Context type
    NoData                                      // No additional metadata
)
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:45](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:621]()

### 2. Score Buffer for Index Tracking

The `score_buf` is a multi-port RAM that stores token indices after matrix fetching [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:20-33]():

```scala
case class ScoreBufferLine() extends Bundle {
    val indexes   = Vec(UInt(log2Up(maxNumKey) bits), numMatrixFetcherChannel)
    val num_index = UInt(log2Up(numMatrixFetcherChannel + 1) bits)
}
val score_buf = new MultiPortRAMFactory(ScoreBufferLine(), numBufferLines)
```

This buffer solves a critical problem: after fetching pruned tokens from DRAM, the hardware needs to remember which token indices were fetched to properly associate attention scores with value vectors during the TopK selection phase.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:20-33](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:526-559]()

### 3. Progressive Quantization Loop

The hardware implements a feedback loop for progressive quantization [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:137-175]():

1. Initially fetch only MSBs of keys (high bits) [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:303]()
2. Compute Q*K with MSBs only
3. `RequantDecision` checks if confidence exceeds threshold [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:383-406]()
4. If confidence is low, fetch LSBs (low bits) and recompute
5. Requantization requests have `is_requantize` flag set to `True`

The requantization profile uses only 4 bits [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:35-39]():
```scala
val requantBitCount = 4
val requant_profile = QuantProfile(config)
requant_profile.bit_count := requantBitCount
requant_profile.fused_mat := 1
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:35-39](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:137-175](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:383-406](), [README.md:21]()

### 4. Matrix Fusion for Bandwidth Efficiency

The hardware supports "fused matrix" mode where multiple lower-bit-width matrices are fetched in parallel using multiple buffer write ports [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:219-236]():

```scala
when (getProfile(from.req.metadata).fused_mat =/= 1) {
    to.start_addr := (from.buf_addr + numLines(from.req.metadata) * portId).resized
    to.addr_inc   := 1
    to.size       := numLines(from.req.metadata).resized
}
```

This allows the hardware to fetch, for example, two 4-bit matrices in parallel instead of one 8-bit matrix, improving DRAM bandwidth utilization.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:201-242]()

### 5. Stream-Based Data Flow

The entire pipeline uses SpinalHDL's `Stream` abstraction for data flow control. Key stream operations include:

- **Fork**: `StreamFork` splits a stream into multiple consumers [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:199]()
- **Arbiter**: `StreamArbiterFactory` merges multiple streams with priority [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:147]()
- **Demux**: `StreamDemux` routes stream to different paths [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:151-155]()
- **Join**: `StreamJoin` synchronizes multiple streams [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:767]()
- **Transform**: `.translateInto()` converts stream payload types [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:85-92]()

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:85-92](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:147](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:151-155](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:199]()

## Memory Interface

The hardware interfaces with external DRAM through multiple AXI4 read-only channels:

```scala
val io = new Bundle {
    val bus  = Vec(master(Axi4ReadOnly(dramBusConfig)), numMatrixFetcherChannel)
    val req  = slave Stream(Fragment(SpAttenRequest(config)))
    val resp = master Stream(SpAttenResponse(config))
}
```

The `MatrixFetcher` component [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:46]() manages all DRAM accesses:
- Converts token indices to DRAM addresses
- Handles bit-width conversion (fetching only MSBs or full precision)
- Issues parallel requests across multiple AXI4 channels
- Interfaces with Ramulator2 memory simulator via DPI for cycle-accurate timing

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:14-18](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:46-47](), [README.md:79-89]()

## Configuration Modes

### TopK Engine Selection

The hardware supports two TopK implementations [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:511-523]():

1. **Production Mode** (`useDummyTopK = false`): Uses full `TopK` with `QuickSelect` algorithm
2. **Dummy Mode** (`useDummyTopK = true`): Uses `TopKDummy` with configurable latency for testing

The dummy mode allows fast functional verification without the complexity of the full selection algorithm.

### Softmax Implementation

The current implementation uses a passthrough Softmax [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:371]() due to Verilator limitations with floating-point IP. The module interface is preserved for future implementation with proper normalization.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:368-381](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:511-523]()

## Summary

The SpAtten hardware architecture implements a sophisticated multi-stage pipeline optimized for sparse attention computation in LLMs. Key innovations include:

1. **Dynamic memory management** with separate Key/Value buffer managers
2. **Progressive quantization** with confidence-based LSB fetching
3. **Hardware TopK selection** for dynamic token pruning
4. **Matrix fusion** for bandwidth-efficient quantized operations
5. **Stream-based composition** for clean pipeline structure

The architecture is fully parameterized through `SpAttenConfig`, allowing exploration of different design points for various model sizes and hardware constraints. All components are described in Scala using SpinalHDL, generating synthesizable Verilog with cycle-accurate simulation through Verilator and Ramulator2.

For details on individual components, see [Core Components](#4.2). For information on the pipeline stages and data flow, see [Pipeline Overview](#4.1). For memory system details, see [Memory System](#4.3).

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala:1-790](), [README.md:57-102]()

---

