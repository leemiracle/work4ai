<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/pulseview · page 5 Data Layer · fetched 2026-11-16 -->

# Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/analog.cpp](pv/data/analog.cpp)
- [pv/data/analog.hpp](pv/data/analog.hpp)
- [pv/data/analogsegment.cpp](pv/data/analogsegment.cpp)
- [pv/data/analogsegment.hpp](pv/data/analogsegment.hpp)
- [pv/data/logic.cpp](pv/data/logic.cpp)
- [pv/data/logic.hpp](pv/data/logic.hpp)
- [pv/data/logicsegment.cpp](pv/data/logicsegment.cpp)
- [pv/data/logicsegment.hpp](pv/data/logicsegment.hpp)
- [pv/data/segment.cpp](pv/data/segment.cpp)
- [pv/data/segment.hpp](pv/data/segment.hpp)
- [pv/data/signalbase.cpp](pv/data/signalbase.cpp)
- [pv/data/signalbase.hpp](pv/data/signalbase.hpp)
- [pv/data/signaldata.hpp](pv/data/signaldata.hpp)

</details>



## Purpose and Scope

The Data Layer manages all signal data acquisition, storage, and processing in PulseView. It provides abstractions for different signal types (logic, analog, protocol decode, and math), implements efficient storage mechanisms with optimized data structures for visualization, and handles signal transformations such as analog-to-logic conversion.

For information about:
- Specific signal types and properties, see [Signal Data Model](#5.1)
- Storage implementation and optimization techniques, see [Data Storage and Segments](#5.2)
- Analog-to-logic conversion mechanisms, see [Signal Processing](#5.3)
- Math signal expression evaluation, see [Math Signals](#5.4)

## Architecture Overview

The data layer is structured around three primary abstractions: `SignalBase` (representing individual channels), `SignalData` (containing the actual sample data), and `Segment` (managing memory-efficient storage).

```mermaid
graph TB
    subgraph "Signal Abstraction Layer"
        SB["SignalBase<br/>pv::data::SignalBase"]
        SG["SignalGroup<br/>Organizes signals"]
    end
    
    subgraph "Data Container Layer"
        SD["SignalData<br/>Abstract base"]
        LOGIC["Logic<br/>num_channels_<br/>logic_segments_"]
        ANALOG["Analog<br/>analog_segments_<br/>min/max tracking"]
    end
    
    subgraph "Storage Layer"
        SEG["Segment<br/>Chunked allocation<br/>data_chunks_"]
        LSEG["LogicSegment<br/>mip_map_[10]<br/>unit_size_"]
        ASEG["AnalogSegment<br/>envelope_levels_[10]<br/>min_value_/max_value_"]
    end
    
    SB -->|"data_"| SD
    SB -->|"converted_data_"| SD
    SG -->|"signals_"| SB
    
    SD <|-- LOGIC
    SD <|-- ANALOG
    
    LOGIC -->|"segments_"| LSEG
    ANALOG -->|"segments_"| ASEG
    
    SEG <|-- LSEG
    SEG <|-- ASEG
```

**Sources:** [pv/data/signalbase.hpp:87-427](), [pv/data/signaldata.hpp:37-60](), [pv/data/logic.hpp:39-81](), [pv/data/analog.hpp:40-82](), [pv/data/segment.hpp:59-126](), [pv/data/logicsegment.hpp:51-153](), [pv/data/analogsegment.hpp:42-107]()

## Core Data Components

### SignalBase: Universal Signal Abstraction

`SignalBase` is the primary abstraction for all signal types in PulseView. It provides a unified interface regardless of whether the signal originates from hardware, protocol decoding, or mathematical operations.

| Component | Class | Key Members | Purpose |
|-----------|-------|-------------|---------|
| Signal Abstraction | `SignalBase` | `channel_`, `data_`, `converted_data_` | Unified signal interface |
| Logic Container | `Logic` | `num_channels_`, `segments_` | Multi-channel logic data |
| Analog Container | `Analog` | `segments_`, `min_value_`, `max_value_` | Single-channel analog data |
| Storage Unit | `Segment` | `data_chunks_`, `sample_count_` | Chunked memory allocation |

**Channel Types:**

```mermaid
graph LR
    SB["SignalBase<br/>ChannelType enum"]
    
    SB --> AC["AnalogChannel<br/>type = 1"]
    SB --> LC["LogicChannel<br/>type = 2"]
    SB --> DC["DecodeChannel<br/>type = 3"]
    SB --> MC["MathChannel<br/>type = 4"]
    
    AC --> AD["Analog data_<br/>AnalogSegment storage"]
    LC --> LD["Logic data_<br/>LogicSegment storage"]
    DC --> DD["DecodeSignal<br/>See section 6"]
    MC --> MD["MathSignal<br/>See section 5.4"]
```

**Sources:** [pv/data/signalbase.hpp:93-98](), [pv/data/signalbase.cpp:120-146]()

### SignalData Hierarchy

The `SignalData` abstract base class defines the interface for data containers. Two concrete implementations exist:

```mermaid
classDiagram
    class SignalData {
        <<abstract>>
        +segments() vector~Segment~
        +get_segment_count() uint32_t
        +clear() void
        +max_sample_count() uint64_t
        +get_samplerate() double
        +set_samplerate(double) void
    }
    
    class Logic {
        -samplerate_ double
        -num_channels_ uint
        -segments_ deque~LogicSegment~
        +push_segment(LogicSegment&)
        +logic_segments() deque~LogicSegment~
        +notify_samples_added()
    }
    
    class Analog {
        -samplerate_ double
        -segments_ deque~AnalogSegment~
        +push_segment(AnalogSegment&)
        +analog_segments() deque~AnalogSegment~
        +notify_min_max_changed(float, float)
    }
    
    SignalData <|-- Logic
    SignalData <|-- Analog
```

**Sources:** [pv/data/signaldata.hpp:37-60](), [pv/data/logic.hpp:39-81](), [pv/data/analog.hpp:40-82]()

## Data Storage Architecture

### Chunked Memory Allocation

All signal data is stored in `Segment` objects using a chunked allocation strategy to handle arbitrarily large captures efficiently. Each segment contains multiple fixed-size chunks (up to 10MB each) allocated on demand.

```mermaid
graph TB
    subgraph "Segment Memory Layout"
        SEG["Segment<br/>sample_count_: 15M samples<br/>unit_size_: 4 bytes"]
        
        C0["Chunk 0<br/>10 MB<br/>(2.5M samples)"]
        C1["Chunk 1<br/>10 MB<br/>(2.5M samples)"]
        C2["Chunk 2<br/>10 MB<br/>(2.5M samples)"]
        C3["Chunk 3<br/>10 MB<br/>(2.5M samples)"]
        C4["Chunk 4<br/>10 MB<br/>(2.5M samples)"]
        C5["Chunk 5<br/>10 MB<br/>(2.5M samples)"]
        
        SEG --> C0
        SEG --> C1
        SEG --> C2
        SEG --> C3
        SEG --> C4
        SEG --> C5
    end
    
    subgraph "Chunk Access"
        ITER["SegmentDataIterator<br/>sample_index<br/>chunk_num<br/>chunk_offs<br/>chunk*"]
    end
    
    ITER -->|"Points into"| C2
```

**Key characteristics:**
- **MaxChunkSize**: 10 MB per chunk ([pv/data/segment.cpp:37]())
- **Dynamic allocation**: Chunks created on demand as samples arrive
- **Iterator pattern**: `SegmentDataIterator` provides efficient sequential access across chunk boundaries
- **Memory optimization**: Unused memory freed when segment marked complete

**Sources:** [pv/data/segment.hpp:59-126](), [pv/data/segment.cpp:39-68](), [pv/data/segment.cpp:156-212]()

### Multi-Level Mip-Maps for Logic Data

`LogicSegment` implements a 10-level mip-map hierarchy for efficient rendering at any zoom level. Each level represents samples at progressively lower resolution.

```mermaid
graph TB
    subgraph "Mip-Map Hierarchy"
        L0["Level 0<br/>MipMapScaleFactor: 16<br/>Base data downsampled"]
        L1["Level 1<br/>16x from Level 0<br/>256x from raw"]
        L2["Level 2<br/>16x from Level 1<br/>4096x from raw"]
        L3["Level 3<br/>..."]
        L9["Level 9<br/>Highest reduction"]
        
        RAW["Raw Sample Data<br/>get_raw_samples()"]
        
        RAW -->|downsampleT| L0
        L0 --> L1
        L1 --> L2
        L2 --> L3
        L3 --> L9
    end
    
    subgraph "MipMapLevel Structure"
        MML["MipMapLevel<br/>length: uint64_t<br/>data_length: uint64_t<br/>data: void*"]
    end
    
    LSEG["LogicSegment<br/>mip_map_[10]"]
    LSEG --> MML
```

**Mip-map properties:**
- **ScaleStepCount**: 10 levels ([pv/data/logicsegment.hpp:58]())
- **MipMapScaleFactor**: 16 samples per mip-map sample ([pv/data/logicsegment.cpp:48]())
- **Algorithm**: OR of transitions between consecutive samples ([pv/data/logicsegment.cpp:85-93]())
- **Purpose**: Enables constant-time edge detection at any zoom level

**Sources:** [pv/data/logicsegment.hpp:51-153](), [pv/data/logicsegment.cpp:47-50](), [pv/data/logicsegment.cpp:631-715]()

### Envelope Levels for Analog Data

`AnalogSegment` maintains 10 envelope levels, where each level stores min/max pairs representing signal bounds at progressively coarser time scales.

```mermaid
graph TB
    subgraph "Envelope Structure"
        E0["Level 0<br/>EnvelopeScaleFactor: 16<br/>{min, max} per 16 samples"]
        E1["Level 1<br/>16x from Level 0<br/>{min, max} per 256 samples"]
        E2["Level 2<br/>16x from Level 1<br/>{min, max} per 4096 samples"]
        E9["Level 9<br/>Highest reduction"]
        
        RAW["Raw Analog Samples<br/>float values"]
        
        RAW -->|"min_element()<br/>max_element()"| E0
        E0 -->|"min/max of 16 pairs"| E1
        E1 --> E2
        E2 --> E9
    end
    
    subgraph "EnvelopeSample"
        ES["struct EnvelopeSample<br/>min: float<br/>max: float"]
    end
    
    ASEG["AnalogSegment<br/>envelope_levels_[10]<br/>min_value_<br/>max_value_"]
    ASEG --> ES
```

**Envelope characteristics:**
- **ScaleStepCount**: 10 levels ([pv/data/analogsegment.hpp:70]())
- **EnvelopeScaleFactor**: 16 samples per envelope sample ([pv/data/analogsegment.cpp:47]())
- **Storage**: Min/max pairs at each level ([pv/data/analogsegment.hpp:47-51]())
- **Global tracking**: Segment-wide `min_value_` and `max_value_` updated incrementally

**Sources:** [pv/data/analogsegment.hpp:42-107](), [pv/data/analogsegment.cpp:46-49](), [pv/data/analogsegment.cpp:171-267]()

## Signal Processing Pipeline

### Analog-to-Logic Conversion

`SignalBase` implements on-demand analog-to-logic conversion in a separate thread, allowing analog signals to be used as inputs to protocol decoders.

```mermaid
graph LR
    subgraph "Conversion Types"
        CT["ConversionType enum"]
        CT --> NC["NoConversion = 0"]
        CT --> THR["A2LConversionByThreshold = 1"]
        CT --> SCH["A2LConversionBySchmittTrigger = 2"]
    end
    
    subgraph "Data Flow"
        ASEG["AnalogSegment<br/>analog_data_"]
        CONV["conversion_thread_proc()<br/>convert_single_segment()"]
        LSEG["LogicSegment<br/>converted_data_"]
        
        ASEG -->|"Read samples"| CONV
        CONV -->|"append_payload()"| LSEG
    end
    
    subgraph "Threshold Configuration"
        OPT["conversion_options_<br/>map<QString, QVariant>"]
        PRE["ConversionPreset<br/>DynamicPreset<br/>TTL, CMOS presets"]
        
        OPT --> PRE
        PRE --> CONV
    end
```

**Conversion process:**
1. **Thread creation**: Spawned in `start_conversion()` ([pv/data/signalbase.cpp:849-865]())
2. **Block processing**: Converts `ConversionBlockSize` (4096) samples at a time ([pv/data/signalbase.cpp:632-733]())
3. **Threshold application**: Uses libsigrok's `get_logic_via_threshold()` or `get_logic_via_schmitt_trigger()` ([pv/data/signalbase.cpp:662-723]())
4. **Progressive output**: Emits `samples_added` signals as conversion progresses

**Sources:** [pv/data/signalbase.hpp:100-104](), [pv/data/signalbase.cpp:771-847](), [pv/data/signalbase.cpp:632-733]()

## Signal Organization

### SignalGroup

Signals can be organized into named groups for UI presentation:

```mermaid
graph TB
    SG["SignalGroup<br/>name_: QString<br/>signals_: deque<SignalBase>"]
    
    SG --> SB1["SignalBase<br/>group_ pointer"]
    SG --> SB2["SignalBase<br/>group_ pointer"]
    SG --> SB3["SignalBase<br/>group_ pointer"]
    
    SB1 -->|"set_group()"| SG
    SB2 -->|"set_group()"| SG
    SB3 -->|"set_group()"| SG
```

**Sources:** [pv/data/signalbase.hpp:67-84](), [pv/data/signalbase.cpp:77-117]()

## Data Flow Example

The following diagram illustrates how data flows from acquisition through storage to conversion:

```mermaid
sequenceDiagram
    participant Session
    participant SignalBase
    participant Analog
    participant AnalogSegment
    participant Logic
    participant LogicSegment
    
    Session->>SignalBase: set_data(analog_data)
    Session->>Analog: push_segment(asegment)
    Analog->>AnalogSegment: append_interleaved_samples()
    AnalogSegment->>AnalogSegment: append_payload_to_envelope_levels()
    AnalogSegment->>Analog: notify_samples_added()
    Analog->>SignalBase: samples_added signal
    
    SignalBase->>SignalBase: on_samples_added()
    SignalBase->>SignalBase: start_conversion()
    SignalBase->>SignalBase: conversion_thread_proc()
    
    loop Conversion Loop
        SignalBase->>AnalogSegment: get_samples()
        SignalBase->>SignalBase: convert_single_segment_range()
        SignalBase->>LogicSegment: append_payload()
        LogicSegment->>LogicSegment: append_payload_to_mipmap()
        SignalBase->>SignalBase: samples_added signal
    end
```

**Sources:** [pv/data/signalbase.cpp:271-298](), [pv/data/analogsegment.cpp:68-97](), [pv/data/signalbase.cpp:771-847](), [pv/data/logicsegment.cpp:335-364]()

## Performance Optimizations

The data layer implements several key optimizations:

| Optimization | Implementation | Purpose |
|--------------|----------------|---------|
| **Chunked allocation** | Fixed 10MB chunks | Avoids large realloc operations |
| **Mip-maps** | 10-level hierarchy, 16x scaling | O(1) edge queries at any zoom |
| **Envelopes** | 10-level min/max pairs | Fast analog waveform rendering |
| **Lazy conversion** | Delayed start with 1s timer | Avoids conversion churn during acquisition |
| **Block processing** | 4096-sample blocks | Efficient libsigrok API usage |
| **Iterator pattern** | Sequential chunk access | Eliminates per-sample bounds checks |

**Sources:** [pv/data/segment.cpp:37](), [pv/data/logicsegment.cpp:47-50](), [pv/data/analogsegment.cpp:46-49](), [pv/data/signalbase.cpp:73-74](), [pv/data/segment.cpp:258-272]()

## Thread Safety

Signal data is accessed from multiple threads:
- **Acquisition thread**: Appends samples to segments
- **Conversion thread**: Reads analog data, writes logic data
- **UI thread**: Reads data for rendering

Protection mechanisms:
- All `Segment` operations protected by `recursive_mutex` ([pv/data/segment.hpp:103]())
- `SignalBase` conversion uses `conversion_input_mutex_` and condition variables ([pv/data/signalbase.hpp:418-419]())
- Segments emit `completed()` signal when acquisition finishes ([pv/data/segment.cpp:100-105]())

**Sources:** [pv/data/segment.hpp:103](), [pv/data/signalbase.hpp:418-419](), [pv/data/segment.cpp:100-105]()

## Related Systems

- **Session Management** ([Section 4.1](#4.1)): Creates and manages `SignalBase` instances
- **Protocol Decoding** ([Section 6](#6)): Consumes logic data from `SignalBase`
- **Visualization** ([Section 7](#7)): Reads segment data through mip-maps/envelopes
- **Device Management** ([Section 4.2](#4.2)): Provides channels wrapped by `SignalBase`

---

