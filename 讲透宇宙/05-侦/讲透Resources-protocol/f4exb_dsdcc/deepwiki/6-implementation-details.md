<!-- source: DeepWiki mcp.deepwiki.com · repo f4exb/dsdcc · page 6 Implementation Details · fetched 2026-11-16 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crc.cpp](crc.cpp)
- [crc.h](crc.h)
- [dsd_symbol.cpp](dsd_symbol.cpp)
- [testfec/crc.cpp](testfec/crc.cpp)
- [viterbi.cpp](viterbi.cpp)
- [viterbi.h](viterbi.h)

</details>



This page provides technical details for developers working on the dsdcc codebase itself, covering internal data structures, algorithms, and implementation patterns. This material focuses on the core signal processing pipeline, error correction systems, and memory management strategies used throughout the library.

For information about using the dsdcc library in applications, see [Library Integration](#5.2). For protocol-specific decoding details, see [Digital Radio Protocols](#3).

## Core Signal Processing Pipeline

The signal processing pipeline in dsdcc follows a multi-stage approach that transforms raw audio samples into digital symbols suitable for protocol decoding. The central orchestrator for this process is the `DSDSymbol` class.

### Symbol Processing Architecture

```mermaid
flowchart TD
    RAW_SAMPLES["Raw Audio Samples<br/>16-bit PCM @ 48kS/s"] --> DSDSYMBOL["DSDSymbol::pushSample()"]
    
    DSDSYMBOL --> MATCHED_FILTER["Matched Filter<br/>dmr_filter() / nxdn_filter()"]
    MATCHED_FILTER --> RINGING_FILTER["Ringing Filter<br/>m_ringingFilter.run()"]
    
    RINGING_FILTER --> SYNC_CHOICE{Synchronization Method}
    SYNC_CHOICE -->|PLL Enabled| PLL_SYNC["PLL Synchronization<br/>m_pll.process()"]
    SYNC_CHOICE -->|PLL Disabled| ZERO_CROSSING["Zero Crossing Detection<br/>Zero Crossing Slope Analysis"]
    
    PLL_SYNC --> SYMBOL_TIMING["Symbol Timing Recovery<br/>m_sampleIndex Management"]
    ZERO_CROSSING --> SYMBOL_TIMING
    
    SYMBOL_TIMING --> SYMBOL_ESTIMATION["Symbol Value Estimation<br/>m_sum / m_count"]
    SYMBOL_ESTIMATION --> DIGITIZATION["Symbol Digitization<br/>digitize() / digitizeIntoBinaryBuffer()"]
    
    DIGITIZATION --> BIN_BUFFER["Binary Symbol Buffer<br/>m_binSymbolBuffer"]
    DIGITIZATION --> SYNC_BUFFER["Sync Symbol Buffer<br/>m_syncSymbolBuffer"]
    
    BIN_BUFFER --> PROTOCOL_DECODER["Protocol Decoders<br/>DMR, NXDN, dPMR, etc."]
```

**Sources:** [dsd_symbol.cpp:99-311]()

### Sampling Rate Configurations

The `DSDSymbol` class supports three primary sampling configurations, each optimized for different baud rates:

| Baud Rate | Samples Per Symbol | Zero Crossing Profile | Ringing Filter Freq | PLL Configuration |
|-----------|-------------------|----------------------|-------------------|------------------|
| 2400      | 20                | `m_zeroCrossingCorrectionProfile2400` | 2400.0 Hz | α=0.05, β=0.003 |
| 4800      | 10                | `m_zeroCrossingCorrectionProfile4800` | 4800.0 Hz | α=0.1, β=0.003 |
| 9600      | 5                 | `m_zeroCrossingCorrectionProfile9600` | 9600.0 Hz | α=0.2, β=0.003 |

**Sources:** [dsd_symbol.cpp:27-30](), [dsd_symbol.cpp:357-397]()

### Symbol Synchronization Implementation

```mermaid
stateDiagram-v2
    [*] --> SAMPLE_PROCESSING : "pushSample()"
    
    SAMPLE_PROCESSING --> FILTER_STAGE : "Apply Matched Filter"
    FILTER_STAGE --> SYNC_DETECTION : "Ringing Filter"
    
    SYNC_DETECTION --> PLL_SYNC : "PLL Enabled"
    SYNC_DETECTION --> ZERO_CROSS_SYNC : "PLL Disabled"
    
    PLL_SYNC --> TIMING_CORRECTION : "m_pll.process()"
    ZERO_CROSS_SYNC --> TIMING_CORRECTION : "Zero Crossing Analysis"
    
    TIMING_CORRECTION --> SYMBOL_READY : "m_sampleIndex == m_samplesPerSymbol - 1"
    TIMING_CORRECTION --> SAMPLE_PROCESSING : "Continue Sampling"
    
    SYMBOL_READY --> DIGITIZE : "digitizeIntoBinaryBuffer()"
    DIGITIZE --> BUFFER_UPDATE : "Update Circular Buffers"
    BUFFER_UPDATE --> [*] : "Return true"
```

**Sources:** [dsd_symbol.cpp:122-174](), [dsd_symbol.cpp:458-465]()

## Error Correction Systems

The dsdcc library implements two primary error correction mechanisms: Viterbi decoding for Forward Error Correction (FEC) and Cyclic Redundancy Check (CRC) for error detection.

### Viterbi Decoder Architecture

```mermaid
classDiagram
    class Viterbi {
        -uint m_k
        -int m_n
        -uint* m_polys
        -bool m_msbFirst
        -uint32_t* m_pathMetrics
        -uchar* m_traceback
        -uchar* m_branchCodes
        -uchar* m_predA
        -uchar* m_predB
        +encodeToSymbols()
        +encodeToBits()
        +decodeFromSymbols()
        +decodeFromBits()
        -initCodes()
        -initTreillis()
    }
    
    class ViterbiPolynomials {
        +Poly23[] : "MIT lecture example"
        +Poly23a[] : "D-Star"
        +Poly24[]
        +Poly25[]
        +Poly25a[]
        +Poly25y[] : "YSF/NXDN SACCH"
    }
    
    Viterbi --> ViterbiPolynomials : "Uses predefined polynomials"
    
    class ViterbiMemory {
        +m_pathMetrics : "Path metrics storage"
        +m_traceback : "Traceback matrix"
        +m_symbols : "Symbol buffer"
        +m_branchCodes : "Branch code LUT"
    }
    
    Viterbi --> ViterbiMemory : "Manages dynamic memory"
```

**Sources:** [viterbi.h:29-106](), [viterbi.cpp:114-131]()

### Viterbi Decoding Process

The Viterbi decoder implements a trellis-based maximum likelihood sequence estimation algorithm:

```mermaid
flowchart TD
    INPUT_SYMBOLS["Input Symbols<br/>unsigned char* symbols"] --> INIT_METRICS["Initialize Path Metrics<br/>m_pathMetrics[startstate] = 0"]
    
    INIT_METRICS --> SYMBOL_LOOP["For each symbol<br/>is = 0 to nbSymbols-1"]
    
    SYMBOL_LOOP --> BRANCH_LOOP["For each branch<br/>ib = 0 to (1<<(m_k-1))-1"]
    
    BRANCH_LOOP --> COMPUTE_PATHS["Compute Path Metrics<br/>predA = m_predA[ib]<br/>predB = m_predB[ib]"]
    
    COMPUTE_PATHS --> BRANCH_METRICS["Calculate Branch Metrics<br/>bmA = NbOnes[codeA ^ symbols[is]]<br/>bmB = NbOnes[codeB ^ symbols[is]]"]
    
    BRANCH_METRICS --> PATH_DECISION["Path Decision<br/>Select minimum metric path"]
    
    PATH_DECISION --> UPDATE_TRACEBACK["Update Traceback<br/>m_traceback[ib + is*(1<<(m_k-1))] = pred"]
    
    UPDATE_TRACEBACK --> NEXT_BRANCH["Next Branch"]
    NEXT_BRANCH --> BRANCH_LOOP
    NEXT_BRANCH --> NEXT_SYMBOL["Next Symbol"]
    NEXT_SYMBOL --> SYMBOL_LOOP
    
    NEXT_SYMBOL --> TRACEBACK_PHASE["Traceback Phase<br/>Reconstruct data bits"]
    TRACEBACK_PHASE --> OUTPUT_BITS["Output Data Bits<br/>unsigned char* dataBits"]
```

**Sources:** [viterbi.cpp:251-392]()

### CRC Implementation Architecture

```mermaid
classDiagram
    class CRC {
        -uint m_order
        -ulong m_poly
        -int m_direct
        -ulong m_crcinit
        -ulong m_crcxor
        -int m_refin
        -int m_refout
        -ulong m_crctab[256]
        +crctable()
        +crctablefast()
        +crcbitbybit()
        +crcbitbybitfast()
        -generate_crc_table()
        -reflect()
    }
    
    class DStarCRC {
        -uint crc
        +check_crc()
        +compute_crc()
        -fcsbit()
        -bitRead()
    }
    
    class CRCPolynomials {
        +PolyCCITT16 : "0x1021"
        +PolyDStar16 : "0x8408"
    }
    
    CRC --> CRCPolynomials : "Uses standard polynomials"
    DStarCRC -.-> CRC : "Specialized implementation"
```

**Sources:** [crc.h:27-136](), [crc.cpp:287-359]()

## Memory Management and Data Structures

### Circular Buffer Implementation

The dsdcc library uses several circular buffers for efficient symbol and sample management:

```mermaid
classDiagram
    class CircularBuffers {
        +m_binSymbolBuffer : "Binary symbols (1024 elements)"
        +m_syncSymbolBuffer : "Sync symbols (64 elements)"
        +m_nonInvertedSyncSymbolBuffer : "Non-inverted sync (64 elements)"
        +m_lmmSamples : "Min/Max samples (variable size)"
    }
    
    class DSDSymbol {
        -int m_sampleIndex
        -int m_symbol
        -int m_sum
        -int m_count
        -bool m_noSignal
        -int m_samplesPerSymbol
        -int m_zeroCrossing
        -bool m_zeroCrossingInCycle
        +pushSample()
        +digitizeIntoBinaryBuffer()
        +getDibit()
    }
    
    DSDSymbol --> CircularBuffers : "Manages circular buffers"
    
    class DynamicMemory {
        +m_pathMetrics : "Viterbi path metrics"
        +m_traceback : "Viterbi traceback matrix"
        +m_symbols : "Symbol conversion buffer"
        +m_branchCodes : "Branch code lookup"
    }
    
    class Viterbi {
        -uint m_nbSymbolsMax
        -uint m_nbBitsMax
        +~Viterbi()
    }
    
    Viterbi --> DynamicMemory : "Dynamic allocation based on input size"
```

**Sources:** [dsd_symbol.cpp:32-59](), [viterbi.cpp:258-271]()

### Symbol Processing State Management

The `DSDSymbol` class maintains several critical state variables for symbol processing:

| State Variable | Purpose | Type | Reset Condition |
|---------------|---------|------|-----------------|
| `m_sampleIndex` | Current position within symbol | `int` | At symbol boundary |
| `m_symbol` | Current symbol value | `int` | After digitization |
| `m_sum` / `m_count` | Symbol accumulation | `int` | At symbol boundary |
| `m_zeroCrossing` | Zero crossing offset | `int` | Per symbol cycle |
| `m_zeroCrossingInCycle` | Zero crossing detected | `bool` | Per symbol cycle |
| `m_numflips` | Synchronization quality | `int` | Every 100 symbols |

**Sources:** [dsd_symbol.cpp:79-91](), [dsd_symbol.cpp:263-290]()

## Algorithm Implementation Details

### Zero Crossing Correction Profiles

The library uses empirically-derived correction profiles for different baud rates to maintain symbol synchronization:

```mermaid
graph TD
    ZERO_DETECT["Zero Crossing Detection<br/>Rising edge with sufficient slope"] --> POSITION_CALC["Calculate Target Position<br/>targetZero = (m_sampleIndex - T/4) % T"]
    
    POSITION_CALC --> LAG_CHECK{targetZero < T/2}
    LAG_CHECK -->|Yes| LAG_CORRECTION["Lag Correction<br/>m_zeroCrossing = -targetZero"]
    LAG_CHECK -->|No| LEAD_CORRECTION["Lead Correction<br/>m_zeroCrossing = T - targetZero"]
    
    LAG_CORRECTION --> APPLY_PROFILE["Apply Correction Profile<br/>m_sampleIndex -= profile[-m_zeroCrossing]"]
    LEAD_CORRECTION --> APPLY_PROFILE_LEAD["Apply Correction Profile<br/>m_sampleIndex += profile[m_zeroCrossing]"]
    
    APPLY_PROFILE --> SYNC_COMPLETE["Synchronization Complete"]
    APPLY_PROFILE_LEAD --> SYNC_COMPLETE
```

**Sources:** [dsd_symbol.cpp:245-261]()

### FSK Symbol Digitization

The digitization process converts analog symbol values to digital symbols based on configurable FSK parameters:

```mermaid
flowchart TD
    SYMBOL_INPUT["Symbol Value<br/>int symbol"] --> FSK_CHECK{FSK Type}
    
    FSK_CHECK -->|2FSK| BINARY_DIGITIZE["Binary Digitization<br/>symbol > center ? 0 : 1"]
    FSK_CHECK -->|4FSK| QUATERNARY_DIGITIZE["Quaternary Digitization<br/>Four-level comparison"]
    
    BINARY_DIGITIZE --> INVERT_CHECK{Inverted FSK?}
    QUATERNARY_DIGITIZE --> INVERT_CHECK_4["Invert Check<br/>Apply inversion if needed"]
    
    INVERT_CHECK -->|Yes| INVERT_BINARY["Return inverted bit"]
    INVERT_CHECK -->|No| RETURN_BINARY["Return bit as-is"]
    
    INVERT_CHECK_4 --> QUATERNARY_LEVELS["Level Comparison<br/>umid/center/lmid thresholds"]
    QUATERNARY_LEVELS --> RETURN_DIBIT["Return 2-bit dibit"]
    
    INVERT_BINARY --> BUFFER_UPDATE["Update Symbol Buffers"]
    RETURN_BINARY --> BUFFER_UPDATE
    RETURN_DIBIT --> BUFFER_UPDATE
```

**Sources:** [dsd_symbol.cpp:408-456](), [dsd_symbol.cpp:458-465]()

### Adaptive Level Tracking

The library implements adaptive level tracking to handle varying signal conditions:

```mermaid
stateDiagram-v2
    [*] --> SAMPLE_COLLECTION : "Collect samples"
    
    SAMPLE_COLLECTION --> MIN_MAX_UPDATE : "m_lmmSamples.update()"
    MIN_MAX_UPDATE --> LEVEL_CALC : "24 samples collected"
    
    LEVEL_CALC --> ALPHA_FILTER : "Apply α=0.25 filter"
    ALPHA_FILTER --> RECALIBRATE : "Update center/umid/lmid"
    
    RECALIBRATE --> SAMPLE_COLLECTION : "Continue sampling"
    
    note right of ALPHA_FILTER : "m_max = m_max + (new_max - m_max) / 4"
    note right of RECALIBRATE : "m_center = (m_max + m_min) / 2"
```

**Sources:** [dsd_symbol.cpp:329-337]()

---

