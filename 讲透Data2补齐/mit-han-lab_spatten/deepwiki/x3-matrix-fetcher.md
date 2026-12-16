<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/spatten · extra page Matrix Fetcher · fetched 2026-11-22 -->

# Matrix Fetcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala](spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala)

</details>



## Purpose and Scope

The `MatrixFetcher` component is responsible for loading key and value matrices from DRAM and preparing them for computation in the SpAtten pipeline. It handles bitwidth conversion, data alignment, and supports multiple quantization profiles for progressive quantization. This document covers the internal architecture of the MatrixFetcher component, including its multi-stage pipeline and data transformation logic.

For information about how the MatrixFetcher integrates into the overall SpAtten pipeline, see [Pipeline Overview](#4.1). For details on the progressive quantization strategy that drives MSB/LSB fetching, see [Progressive Quantization](#4.4). For AXI4 bus configuration and DRAM timing simulation, see [Memory System](#4.3).

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:1-364](), [README.md:99-99]()

---

## Overview

The `MatrixFetcher` is a complex, multi-stage streaming component that transforms DRAM-aligned data into computation-aligned vectors. It processes requests that specify DRAM addresses, quantization profiles, and context information, then outputs matrices formatted for the `DotProduct` or `MultiplyValue` units.

The component addresses several key challenges:
- **Variable bitwidth**: Keys and values may be quantized to 4-bit, 6-bit, or 8-bit, with potential MSB-only or full-precision fetches
- **Alignment mismatch**: DRAM transactions are 32-byte aligned, but computation requires specific bit alignments based on quantization profile
- **Parallel channels**: Multiple DRAM channels operate concurrently to maximize bandwidth
- **Request fragmentation**: Large matrices may need splitting into multiple DRAM transactions

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:27-52](), [README.md:99-99]()

---

## Architecture

The MatrixFetcher implements a four-stage pipeline:

```mermaid
graph LR
    REQ["Request Input<br/>(addr, size_d, profile)"]
    
    SPLIT["Stage 1:<br/>StageSplitRequest<br/>Fragment large requests"]
    LOAD["Stage 2:<br/>StageLoadData<br/>AXI4 DRAM reads"]
    REALIGN["Stage 3:<br/>StageRealign<br/>Unaligned pop FIFO"]
    CONVERT["Stage 4:<br/>StageBitwidthConvert<br/>Quantization unpacking"]
    
    RESP["Response Output<br/>(data vectors)"]
    
    REQ --> SPLIT
    SPLIT --> LOAD
    LOAD --> REALIGN
    REALIGN --> CONVERT
    CONVERT --> RESP
    
    DRAM[("DRAM<br/>(HBM2)")]
    LOAD <--> DRAM
```

Each stage handles a specific aspect of data transformation, connected via SpinalHDL `Stream(Fragment(...))` interfaces for pipelined operation with flow control.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:63-363]()

---

## Request and Response Interface

### Request Bundle

The `MatrixFetcher.Request` bundle specifies what data to fetch:

| Field | Type | Description |
|-------|------|-------------|
| `addr` | `Vec[UInt]` | DRAM addresses for each channel (up to `numMatrixFetcherChannel`) |
| `num_addr` | `UInt` | Number of valid addresses in this request (≤ `numMatrixFetcherChannel`) |
| `high_bits` | `Bool` | True if fetching MSBs (for progressive quantization), false for LSBs |
| `size_d` | `UInt` | Dimension size (number of elements to fetch per address) |
| `profile` | `QuantProfile` | Quantization configuration (`bit_count`, `fused_mat`) |
| `context` | Generic | User-defined context passed through pipeline |

The request uses a fragmented stream protocol where `last=true` indicates the final fragment of a logical request. Multiple addresses can be fetched in parallel across channels, with `num_addr` indicating how many are valid.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:8-17]()

### Response Bundle

The `MatrixFetcher.Response` bundle contains fetched data:

| Field | Type | Description |
|-------|------|-------------|
| `data` | `Vec[Vec[SFix]]` | Matrix data organized as [maxFusedMatrix][numMultipliers] |
| `high_bits` | `Bool` | Indicates if this is MSB or LSB data |
| `profile` | `QuantProfile` | Quantization profile used |
| `context` | Generic | Original context from request |

The data is organized to match the computation unit's requirements: up to `maxFusedMatrix` matrices, each with `numMultipliers` parallel elements.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:18-24]()

---

## Pipeline Stage Details

### Stage 1: Request Splitting

The `stageSplitRequest` stage handles requests that exceed the DRAM transaction size by fragmenting them into multiple sub-requests.

```mermaid
graph TB
    INPUT["Input Request<br/>size_d elements"]
    
    CALC["Calculate num_fragments<br/>based on profile"]
    GENERATE["Generate Fragments<br/>Adjust addresses"]
    
    FRAG1["Fragment 0<br/>addr[k]"]
    FRAG2["Fragment 1<br/>addr[k] + 32B"]
    FRAGN["Fragment N-1<br/>addr[k] + (N-1)*32B"]
    
    INPUT --> CALC
    CALC --> GENERATE
    GENERATE --> FRAG1
    GENERATE --> FRAG2
    GENERATE --> FRAGN
    
    OUTPUT["Fragmented Requests<br/>Each fits in 1 transaction"]
    
    FRAG1 --> OUTPUT
    FRAG2 --> OUTPUT
    FRAGN --> OUTPUT
```

The fragmentation calculation depends on the quantization profile:

```
num_fragments = (bit_count * fused_mat * size_d) / (transaction_length * 8)
```

Where `transaction_length = 32 bytes`. For example, a request with 8-bit quantization, 1 fused matrix, and `size_d=64` requires `8 * 1 * 64 / 256 = 2` fragments.

Address computation for fragment `j` of channel `k`:
```
new_addr[k] = original_addr[(k + j * numChannel) / num_fragments] + 
              transaction_length * ((k + j * numChannel) % num_fragments)
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:63-172]()

### Stage 2: Data Loading

The `stageLoadData` stage performs actual DRAM reads using `AXIDataLoader` instances, one per channel:

```mermaid
graph TB
    INPUT["Split Request<br/>Fragmented"]
    
    ADDRFIFO0["Address FIFO 0<br/>Depth 16"]
    ADDRFIFO1["Address FIFO 1"]
    ADDRFIFO2["Address FIFO 2"]
    ADDRFIFO3["Address FIFO 3"]
    
    LOADER0["AXIDataLoader 0"]
    LOADER1["AXIDataLoader 1"]
    LOADER2["AXIDataLoader 2"]
    LOADER3["AXIDataLoader 3"]
    
    RESPFIFO0["Response FIFO 0<br/>Depth 64"]
    RESPFIFO1["Response FIFO 1<br/>Depth 64"]
    RESPFIFO2["Response FIFO 2<br/>Depth 64"]
    RESPFIFO3["Response FIFO 3<br/>Depth 64"]
    
    SYNC["Synchronize Responses"]
    OUTPUT["LoadDataResults<br/>256-bit data[4]"]
    
    INPUT --> ADDRFIFO0
    INPUT --> ADDRFIFO1
    INPUT --> ADDRFIFO2
    INPUT --> ADDRFIFO3
    
    ADDRFIFO0 --> LOADER0
    ADDRFIFO1 --> LOADER1
    ADDRFIFO2 --> LOADER2
    ADDRFIFO3 --> LOADER3
    
    LOADER0 --> RESPFIFO0
    LOADER1 --> RESPFIFO1
    LOADER2 --> RESPFIFO2
    LOADER3 --> RESPFIFO3
    
    RESPFIFO0 --> SYNC
    RESPFIFO1 --> SYNC
    RESPFIFO2 --> SYNC
    RESPFIFO3 --> SYNC
    
    SYNC --> OUTPUT
    
    AXI["AXI4 Read Bus<br/>to DRAM"]
    LOADER0 -.-> AXI
    LOADER1 -.-> AXI
    LOADER2 -.-> AXI
    LOADER3 -.-> AXI
```

Key aspects:
- **Parallel channels**: Typically 4 channels (`numMatrixFetcherChannel=4`) for bandwidth
- **Deep response FIFOs**: 64-entry depth accommodates DRAM latency variations
- **Synchronization**: All channel responses must arrive before proceeding
- **Padding handling**: Channels beyond `num_addr` are marked as padding

The `context_fifo` (depth 16) stores request metadata separately, pushed only on the first fragment (`isFirst=true`) to avoid duplication across fragments.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:192-260]()

### Stage 3: Realignment

The `stageRealign` stage uses `FIFOUnalignedPop` to handle width mismatch between DRAM transaction width and computation requirements:

```mermaid
graph LR
    WRITE["Push Side<br/>256 bits/cycle<br/>(32B * 8 / gcdRWWidth per element)"]
    
    UFIFO["FIFOUnalignedPop<br/>Variable pop width"]
    
    READ["Pop Side<br/>Variable width<br/>(profile-dependent)"]
    
    WRITE --> UFIFO
    UFIFO --> READ
    
    PROFILE["Quantization Profile<br/>determines pop width"]
    PROFILE -.-> UFIFO
```

The GCD (greatest common divisor) of all possible read/write widths is computed to determine the element granularity:

```scala
gcdRWWidth = gcd(all possible read widths, write width)
```

For supported profiles (4-bit/1-fused, 6-bit/2-fused, 8-bit/1-fused) and `numMultipliers=16`, `maxFusedMatrix=8`:
- Possible read widths: 512 bits, 768 bits, 1024 bits
- Write width: 1024 bits (4 channels × 256 bits)
- `gcdRWWidth = 256 bits`

The pop width is set based on the profile:
```
num_pop = (bit_count * numMultipliers * maxFusedMatrix) / gcdRWWidth
```

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:262-331]()

### Stage 4: Bitwidth Conversion

The `stageBitwidthConvert` stage unpacks quantized data and positions bits correctly based on whether MSBs or LSBs are being fetched:

```mermaid
graph TB
    INPUT["Realigned Data<br/>Packed bits"]
    
    EXTRACT["Extract Elements<br/>Per profile layout"]
    
    BRANCH{"high_bits?"}
    
    MSB["Position as MSBs<br/>resizeLeft"]
    LSB["Position as LSBs<br/>resize"]
    
    OUTPUT["Response<br/>SFix vectors"]
    
    INPUT --> EXTRACT
    EXTRACT --> BRANCH
    BRANCH -->|True| MSB
    BRANCH -->|False| LSB
    MSB --> OUTPUT
    LSB --> OUTPUT
```

Element extraction follows a specific indexing pattern to account for fused matrices:

```
idxFrom = j * fused_mat + 
          (i / fused_mat) * (numMultipliers * fused_mat) + 
          (i % fused_mat)
```

Where:
- `i` indexes `maxFusedMatrix` (0-7)
- `j` indexes `numMultipliers` (0-15)

For `high_bits=true`, data is left-aligned (MSBs) using `resizeLeft`. For `high_bits=false`, data is right-aligned (LSBs) using `resize`.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:333-363]()

---

## Supported Quantization Profiles

The MatrixFetcher supports specific quantization configurations optimized for hardware efficiency:

| bit_count | fused_mat | Description | Total bits | Transaction usage |
|-----------|-----------|-------------|------------|-------------------|
| 4 | 1 | 4-bit single matrix | 512 bits | 2 elements per 256-bit |
| 6 | 2 | 6-bit dual-fused | 768 bits | 3 elements per 256-bit |
| 8 | 1 | 8-bit single matrix | 1024 bits | 4 elements per 256-bit |

These profiles are defined in `supportedProfiles` array. The hardware asserts if an unsupported profile is used.

**Fused matrices**: Multiple matrices are interleaved in memory for efficient access when computing attention across multiple heads simultaneously. The `fused_mat` parameter indicates how many matrices are packed together.

**Progressive quantization flow**:
1. Initial fetch: `high_bits=true`, `bit_count=4` (MSBs only)
2. If confidence low: `high_bits=false`, `bit_count=4` (LSBs)
3. Combined result: 8-bit precision

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:36-52](), [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:84-103]()

---

## Data Flow Example

Consider a request with profile `(8, 1)`, `size_d=32`, 4 channels:

```mermaid
graph TB
    REQ["Request:<br/>4 addresses<br/>size_d=32<br/>8-bit, 1-fused"]
    
    SPLIT["No splitting needed<br/>(8*1*32 = 256 bytes = 1 txn)"]
    
    LOAD0["AXI Load Ch0:<br/>32B @ addr[0]"]
    LOAD1["AXI Load Ch1:<br/>32B @ addr[1]"]
    LOAD2["AXI Load Ch2:<br/>32B @ addr[2]"]
    LOAD3["AXI Load Ch3:<br/>32B @ addr[3]"]
    
    COMBINE["Combine:<br/>128B total<br/>1024 bits"]
    
    REALIGN["Realign:<br/>Pop 1024 bits<br/>(4 * 256-bit elements)"]
    
    UNPACK["Unpack 8-bit values:<br/>128 elements<br/>(16 multipliers * 8 matrices)"]
    
    RESP["Response:<br/>data[8][16]"]
    
    REQ --> SPLIT
    SPLIT --> LOAD0
    SPLIT --> LOAD1
    SPLIT --> LOAD2
    SPLIT --> LOAD3
    
    LOAD0 --> COMBINE
    LOAD1 --> COMBINE
    LOAD2 --> COMBINE
    LOAD3 --> COMBINE
    
    COMBINE --> REALIGN
    REALIGN --> UNPACK
    UNPACK --> RESP
```

The 128 bytes from DRAM are reorganized into a `[8][16]` array where:
- First index `[i]` represents fused matrix (0-7, though only index 0 used for single matrix)
- Second index `[j]` represents parallel multiplier (0-15)

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:27-363]()

---

## Integration Points

### SpAttenController Integration

The MatrixFetcher is instantiated twice in `SpAttenController`:
- `key_fetcher`: Loads key matrices for attention score computation
- `value_fetcher`: Loads value matrices for final attention output

**Sources**: [README.md:96-101]()

### AXI4 Bus Interface

Each MatrixFetcher channel uses an `Axi4ReadOnly` bus configured via `config.dramBusConfig`. The buses connect to the DRAM simulation layer (Ramulator2 via DPI) during testing.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:31-31]()

### Context Flow

The generic `TContext` type allows upstream components to thread arbitrary metadata through the MatrixFetcher. This enables correlation of responses with original requests without external tracking.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:8-8](), [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:174-182]()

---

## Performance Characteristics

### Throughput

Maximum throughput achieved when:
- All channels active (`num_addr = numMatrixFetcherChannel`)
- Requests don't require splitting
- DRAM can sustain 4 × 32B per cycle (128 GB/s at 250 MHz)

### Latency

Total latency breakdown:
- **Request splitting**: 1 cycle (combinational)
- **Address FIFO**: Variable (typically 1 cycle when not full)
- **AXI transaction**: ~100-300 cycles (DRAM latency dependent)
- **Response FIFO**: 1 cycle
- **Realignment**: 1-2 cycles
- **Bitwidth conversion**: 1 cycle (combinational)

Deep FIFOs (16 for addresses, 64 for responses) allow pipelining multiple requests to hide latency.

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:203-204]()

---

## Component Dependencies

The MatrixFetcher uses several utility components:

| Component | Purpose | Reference |
|-----------|---------|-----------|
| `AXIDataLoader` | AXI4 read transaction generator | See [Memory System](#4.3) |
| `FIFOUnalignedPop` | Variable-width FIFO | See [Utility Components](#4.5) |
| `StreamFifo` | Standard streaming FIFO | SpinalHDL library |
| `QuantProfile` | Quantization parameters bundle | Configuration System |

**Sources**: [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:197-197](), [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala:288-288]()

---

