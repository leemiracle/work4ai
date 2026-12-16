<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/pulseview · page 6 Protocol Decoding · fetched 2026-11-16 -->

# Protocol Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pv/data/decode/annotation.cpp](pv/data/decode/annotation.cpp)
- [pv/data/decode/annotation.hpp](pv/data/decode/annotation.hpp)
- [pv/data/decode/decoder.cpp](pv/data/decode/decoder.cpp)
- [pv/data/decode/decoder.hpp](pv/data/decode/decoder.hpp)
- [pv/data/decode/row.cpp](pv/data/decode/row.cpp)
- [pv/data/decode/row.hpp](pv/data/decode/row.hpp)
- [pv/data/decode/rowdata.cpp](pv/data/decode/rowdata.cpp)
- [pv/data/decode/rowdata.hpp](pv/data/decode/rowdata.hpp)
- [pv/data/decodesignal.cpp](pv/data/decodesignal.cpp)
- [pv/data/decodesignal.hpp](pv/data/decodesignal.hpp)
- [pv/views/trace/decodetrace.cpp](pv/views/trace/decodetrace.cpp)
- [pv/views/trace/decodetrace.hpp](pv/views/trace/decodetrace.hpp)

</details>



## Purpose and Scope

This document describes the protocol decoding subsystem in PulseView, which integrates with libsigrokdecode to analyze captured logic signals and extract higher-level protocol information. The decoder system transforms raw digital samples into human-readable annotations, supporting decoder stacking for layered protocols (e.g., SPI data → SD card commands).

For information about the underlying signal data model, see [Data Layer](#5). For details on how decoded annotations are rendered, see [DecodeTrace Rendering](#7.3) and [Tabular Decoder View](#7.4).

## System Architecture

The protocol decoding system consists of three major subsystems:

1. **DecodeSignal** - Coordinates the decoding process, manages decoder stack, and executes decoding threads
2. **Decoder Management** - Handles decoder instances, channel assignments, and options
3. **Annotation System** - Stores and provides access to decoded protocol data

### Core Components

```mermaid
graph TB
    subgraph "Signal Layer"
        SB1["SignalBase<br/>(Logic Channel)"]
        SB2["SignalBase<br/>(Logic Channel)"]
        LSEG["LogicSegment<br/>(Sample Data)"]
    end
    
    subgraph "DecodeSignal Coordination"
        DS["DecodeSignal<br/>(SignalBase subclass)"]
        CHANNELS["channels_<br/>vector&lt;DecodeChannel&gt;"]
        STACK["stack_<br/>vector&lt;shared_ptr&lt;Decoder&gt;&gt;"]
    end
    
    subgraph "Threading"
        LMUX["logic_mux_thread_<br/>Combines input signals"]
        DECODE["decode_thread_<br/>Runs libsigrokdecode"]
        LMDATA["logic_mux_data_<br/>Combined Logic"]
    end
    
    subgraph "libsigrokdecode Integration"
        SRDSESS["srd_session_<br/>(libsigrokdecode session)"]
        DECINST1["srd_decoder_inst*<br/>(Decoder 1)"]
        DECINST2["srd_decoder_inst*<br/>(Decoder 2)"]
    end
    
    subgraph "Output Storage"
        SEGMENTS["segments_<br/>deque&lt;DecodeSegment&gt;"]
        ANNROWS["annotation_rows<br/>map&lt;Row*, RowData&gt;"]
        ANNOTATIONS["annotations_<br/>deque&lt;Annotation&gt;"]
    end
    
    subgraph "Visualization"
        DTRACE["DecodeTrace<br/>(Trace subclass)"]
    end
    
    SB1 --> DS
    SB2 --> DS
    SB1 --> LSEG
    
    DS --> CHANNELS
    DS --> STACK
    DS --> LMUX
    DS --> DECODE
    
    CHANNELS --> LMUX
    LSEG --> LMUX
    LMUX --> LMDATA
    LMDATA --> DECODE
    
    STACK --> DECINST1
    STACK --> DECINST2
    
    DECODE --> SRDSESS
    SRDSESS --> DECINST1
    DECINST1 --> DECINST2
    
    DECINST1 --> SEGMENTS
    DECINST2 --> SEGMENTS
    SEGMENTS --> ANNROWS
    ANNROWS --> ANNOTATIONS
    
    DS --> DTRACE
    SEGMENTS --> DTRACE
```

Sources: [pv/data/decodesignal.hpp:93-280](), [pv/data/decodesignal.cpp:59-269]()

## DecodeSignal Class

`DecodeSignal` is a subclass of `SignalBase` that orchestrates the entire decoding process. It manages decoder instances, input channel assignments, threading, and output storage.

### Key Members

| Member | Type | Purpose |
|--------|------|---------|
| `stack_` | `vector<shared_ptr<Decoder>>` | Decoder stack (decoders execute in order) |
| `channels_` | `vector<DecodeChannel>` | Maps decoder input channels to signals |
| `srd_session_` | `srd_session*` | libsigrokdecode session handle |
| `logic_mux_data_` | `shared_ptr<Logic>` | Combined logic data for all assigned channels |
| `segments_` | `deque<DecodeSegment>` | Decoded output organized by segment |
| `decode_thread_` | `std::thread` | Background thread running libsigrokdecode |
| `logic_mux_thread_` | `std::thread` | Background thread combining input signals |

Sources: [pv/data/decodesignal.hpp:251-280]()

### Decoder Stacking

Decoders can be stacked such that the output of one decoder becomes the input to the next. This enables hierarchical protocol analysis (e.g., I²C → EEPROM data).

```mermaid
graph LR
    subgraph "Input Signals"
        SCL["SCL Signal"]
        SDA["SDA Signal"]
    end
    
    subgraph "Decoder Stack"
        DEC1["Decoder 1<br/>I²C Protocol"]
        DEC2["Decoder 2<br/>EEPROM<br/>(stacked on I²C)"]
    end
    
    subgraph "Output"
        ANN1["I²C Annotations<br/>(START, STOP, ACK)"]
        ANN2["EEPROM Annotations<br/>(READ, WRITE, Address)"]
    end
    
    SCL --> DEC1
    SDA --> DEC1
    DEC1 --> ANN1
    DEC1 -->|"I²C output stream"| DEC2
    DEC2 --> ANN2
```

Sources: [pv/data/decodesignal.cpp:95-124](), [pv/data/decodesignal.cpp:126-146]()

The `stack_decoder()` method adds a decoder to the stack:

```
void DecodeSignal::stack_decoder(const srd_decoder *decoder, bool restart_decode)
```

This method:
1. Creates a new `Decoder` instance wrapping the `srd_decoder`
2. Adds it to `stack_` vector
3. Updates channel list with the decoder's input channels
4. Attempts auto-assignment of signals to channels
5. Optionally restarts the decode process

Sources: [pv/data/decodesignal.cpp:95-124]()

## Channel Assignment System

Before decoding can begin, decoder input channels must be assigned to actual logic signals from the capture.

### DecodeChannel Structure

```mermaid
classDiagram
    class DecodeChannel {
        +uint16_t id
        +uint16_t bit_id
        +bool is_optional
        +shared_ptr~SignalBase~ assigned_signal
        +QString name
        +QString desc
        +int initial_pin_state
        +shared_ptr~Decoder~ decoder_
        +srd_channel* pdch_
    }
    
    class SignalBase {
        +logic_data()
    }
    
    class Decoder {
        +get_srd_decoder()
    }
    
    DecodeChannel --> SignalBase : assigned_signal
    DecodeChannel --> Decoder : decoder_
```

Sources: [pv/data/decode/decoder.hpp:80-90]()

### Auto-Assignment Algorithm

The `auto_assign_signals()` method attempts to automatically map decoder channels to available signals by name matching:

**Algorithm Steps:**
1. For each decoder channel without an assigned signal
2. Normalize channel name (lowercase, remove `-_.`)
3. Search all available signals for name matches
4. Select signal with best name match (most characters matched)
5. Ensure signal not already assigned to another channel

Sources: [pv/data/decodesignal.cpp:295-365]()

### Manual Assignment

Users can manually assign signals via `assign_signal()`:

```
void DecodeSignal::assign_signal(uint16_t channel_id, shared_ptr<const SignalBase> signal)
```

This triggers:
- Channel list update
- Logic mux data invalidation (requires re-muxing)
- Decode restart

Sources: [pv/data/decodesignal.cpp:367-385]()

## Threading Architecture

Protocol decoding uses a two-thread architecture to separate data preparation from actual decoding.

### Thread Communication

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Mux as logic_mux_thread_
    participant Dec as decode_thread_
    participant SRD as libsigrokdecode
    
    Main->>Mux: begin_decode()
    Main->>Dec: begin_decode()
    
    loop Until input exhausted
        Mux->>Mux: mux_logic_samples()
        Mux->>Mux: Combine channels into<br/>logic_mux_data_
        Mux-->>Dec: decode_input_cond_.notify_one()
        
        Dec->>Dec: Wait for new data
        Dec->>Dec: decode_data()
        Dec->>SRD: srd_session_send()
        SRD-->>Dec: annotation_callback()
        Dec->>Dec: Store to segments_
    end
    
    Mux->>Mux: Mark segment complete
    Dec->>Dec: Finalize decoding
    Dec-->>Main: decode_finished()
```

Sources: [pv/data/decodesignal.cpp:206-269](), [pv/data/decodesignal.cpp:1208-1290]()

### Logic Mux Thread

The `logic_mux_proc()` method runs in `logic_mux_thread_` and combines multiple input signals into a single unified logic stream.

**Purpose:** Each assigned signal may have samples stored separately (different `LogicSegment` instances). The mux thread combines them into a single `Logic` object where each sample contains bits from all channels.

**Process:**
1. Wait for input data availability
2. Create output `LogicSegment` with appropriate unit size
3. For each chunk of samples (256KB chunks):
   - Extract samples from each input signal
   - Bit-pack them into output format
   - Append to `logic_mux_data_`
4. Notify decode thread of new data

Sources: [pv/data/decodesignal.cpp:1208-1290](), [pv/data/decodesignal.cpp:1119-1206]()

### Decode Thread

The `decode_proc()` method runs in `decode_thread_` and feeds data to libsigrokdecode.

**Process:**
1. Wait for muxed logic data
2. Create/configure `srd_session` and decoder instances
3. For each chunk of decoded data:
   - Call `decode_data()` to feed samples to libsigrokdecode
   - libsigrokdecode calls annotation callbacks
   - Callbacks store annotations in `DecodeSegment`
4. Handle segment transitions
5. Signal decode completion

Sources: [pv/data/decodesignal.cpp:1293-1424](), [pv/data/decodesignal.cpp:1450-1596]()

### Synchronization Primitives

| Primitive | Purpose |
|-----------|---------|
| `decode_interrupt_` | Atomic flag to stop decode thread |
| `logic_mux_interrupt_` | Atomic flag to stop mux thread |
| `decode_input_cond_` | Notifies decode thread of new mux data |
| `decode_pause_cond_` | Implements pause/resume functionality |
| `output_mutex_` | Protects `segments_` during annotation storage |

Sources: [pv/data/decodesignal.hpp:268-273]()

## libsigrokdecode Integration

PulseView interfaces with libsigrokdecode through the `srd_session` API.

### Session Management

```mermaid
graph TB
    DS["DecodeSignal"]
    
    subgraph "Session Lifecycle"
        START["start_srd_session()"]
        RUN["decode_proc()"]
        TERM["terminate_srd_session()"]
        STOP["stop_srd_session()"]
    end
    
    subgraph "libsigrokdecode"
        CREATE["srd_session_new()"]
        INST["srd_inst_new()"]
        SEND["srd_session_send()"]
        DESTROY["srd_session_destroy()"]
    end
    
    DS --> START
    START --> CREATE
    START --> INST
    
    START --> RUN
    RUN --> SEND
    SEND -->|callbacks| DS
    
    DS --> TERM
    TERM --> DESTROY
    
    DS --> STOP
    STOP --> DESTROY
```

Sources: [pv/data/decodesignal.cpp:1426-1448](), [pv/data/decodesignal.cpp:1598-1620](), [pv/data/decodesignal.cpp:1622-1637]()

### Callback Registration

libsigrokdecode invokes callbacks when decoders produce output:

**Annotation Callback:**
```
static void annotation_callback(srd_proto_data *pdata, void *decode_signal)
```

Called when a decoder outputs an annotation. The callback:
1. Extracts annotation data from `pdata`
2. Creates `Annotation` object
3. Stores in appropriate `RowData` within `DecodeSegment`
4. Emits `new_annotations()` signal

Sources: [pv/data/decodesignal.cpp:1639-1710]()

**Binary Callback:**
```
static void binary_callback(srd_proto_data *pdata, void *decode_signal)
```

Called when a decoder outputs binary data. Stores data chunks in `DecodeBinaryClass` structures.

Sources: [pv/data/decodesignal.cpp:1712-1768]()

**Logic Output Callback:**
```
static void logic_output_callback(srd_proto_data *pdata, void *decode_signal)
```

Called when a decoder produces logic output (for feeding to stacked decoders or creating output signals).

Sources: [pv/data/decodesignal.cpp:1770-1851]()

## Decoder Class Hierarchy

The `Decoder` class wraps `srd_decoder` instances from libsigrokdecode and manages their configuration and output.

```mermaid
classDiagram
    class Decoder {
        -srd_decoder* srd_decoder_
        -uint8_t stack_level_
        -bool visible_
        -vector~DecodeChannel*~ channels_
        -deque~Row~ rows_
        -deque~AnnotationClass~ ann_classes_
        -map~string,GVariant*~ options_
        -srd_decoder_inst* decoder_inst_
        
        +get_srd_decoder()
        +get_stack_level()
        +visible()
        +channels()
        +set_channels()
        +options()
        +set_option()
        +have_required_channels()
        +create_decoder_inst()
        +get_rows()
        +ann_classes()
    }
    
    class Row {
        -uint32_t index_
        -Decoder* decoder_
        -srd_decoder_annotation_row* srd_row_
        -bool visible_
        -QColor color_
        
        +title()
        +visible()
        +ann_classes()
        +get_class_color()
    }
    
    class AnnotationClass {
        +size_t id
        +char* name
        +char* description
        +Row* row
        -bool visible_
        
        +visible()
        +set_visible()
    }
    
    Decoder "1" *-- "*" Row : rows_
    Decoder "1" *-- "*" AnnotationClass : ann_classes_
    AnnotationClass --> Row : row
```

Sources: [pv/data/decode/decoder.hpp:106-170](), [pv/data/decode/row.hpp:45-91](), [pv/data/decode/decoder.hpp:57-78]()

### Decoder Initialization

When a `Decoder` is constructed, it queries the `srd_decoder` for its annotation classes, rows, and binary output classes:

**Annotation Classes:** Each decoder defines annotation types (e.g., "start-bit", "data", "stop-bit"). These are queried from `dec->annotations`.

**Rows:** Decoders organize annotation classes into rows for display. Queried from `dec->annotation_rows`. If no rows are defined, a fallback row containing all classes is created.

**Binary Classes:** Output types for binary data, queried from `dec->binary`.

Sources: [pv/data/decode/decoder.cpp:61-109]()

### Decoder Instance Creation

The `create_decoder_inst()` method instantiates an `srd_decoder_inst` within a libsigrokdecode session:

**Steps:**
1. Convert options map to GHashTable
2. Call `srd_inst_new()` to create instance
3. Map channels using `srd_inst_channel_set_all()`
4. Set initial pin states with `srd_inst_initial_pins_set_all()`

Sources: [pv/data/decode/decoder.cpp:197-245]()

## Annotation Storage System

Decoded annotations are stored in a hierarchical structure: `DecodeSegment` → `RowData` → `Annotation`.

### Storage Hierarchy

```mermaid
graph TB
    subgraph "DecodeSignal"
        SEGMENTS["segments_<br/>deque&lt;DecodeSegment&gt;"]
    end
    
    subgraph "DecodeSegment [segment_id]"
        ANNROWS["annotation_rows<br/>map&lt;const Row*, RowData&gt;"]
        BINCLASS["binary_classes<br/>vector&lt;DecodeBinaryClass&gt;"]
        ALLANN["all_annotations<br/>deque&lt;const Annotation*&gt;"]
        SAMPLERATE["samplerate"]
        STARTTIME["start_time"]
    end
    
    subgraph "RowData (per Row)"
        ANNS["annotations_<br/>deque&lt;Annotation&gt;"]
        TEXTS["ann_texts_<br/>unordered_map&lt;QString,vector&lt;QString&gt;&gt;"]
    end
    
    subgraph "Annotation"
        STARTSAMP["start_sample_"]
        ENDSAMP["end_sample_"]
        TEXTPTR["texts_*"]
        CLASSID["ann_class_id_"]
    end
    
    SEGMENTS --> ANNROWS
    SEGMENTS --> BINCLASS
    SEGMENTS --> ALLANN
    ANNROWS --> ANNS
    ANNS --> STARTSAMP
    ANNS --> ENDSAMP
    ANNS --> TEXTPTR
    ANNS --> CLASSID
    TEXTPTR --> TEXTS
```

Sources: [pv/data/decodesignal.hpp:78-91](), [pv/data/decode/rowdata.hpp:53-81](), [pv/data/decode/annotation.hpp:41-77]()

### DecodeSegment Structure

Each capture segment (continuous acquisition period) has a corresponding `DecodeSegment`:

```cpp
struct DecodeSegment {
    map<const Row*, RowData> annotation_rows;
    pv::util::Timestamp start_time;
    double samplerate;
    int64_t samples_decoded_incl, samples_decoded_excl;
    vector<DecodeBinaryClass> binary_classes;
    deque<const Annotation*> all_annotations;
};
```

Sources: [pv/data/decodesignal.hpp:78-91]()

### RowData Class

`RowData` manages annotations for a single row within a segment. It maintains:

- `annotations_`: Sorted deque of `Annotation` objects
- `ann_texts_`: Deduplicated storage for annotation text strings

The `emplace_annotation()` method handles annotation insertion while maintaining sort order by start sample.

Sources: [pv/data/decode/rowdata.cpp:103-155]()

### Annotation Class

The `Annotation` class represents a single decoded protocol element:

```cpp
class Annotation {
    uint64_t start_sample_;
    uint64_t end_sample_;
    const vector<QString>* texts_;  // Pointer into RowData::ann_texts_
    uint32_t ann_class_id_;
    const RowData* data_;
};
```

**Text Storage:** Instead of duplicating text strings, annotations point to deduplicated strings in `RowData::ann_texts_`. The longest text is used as the deduplication key.

Sources: [pv/data/decode/annotation.hpp:41-77](), [pv/data/decode/annotation.cpp:35-65]()

## Annotation Retrieval

The `get_annotation_subset()` methods provide filtered access to annotations:

```
void get_annotation_subset(deque<const Annotation*> &dest, 
                           const Row* row,
                           uint32_t segment_id,
                           uint64_t start_sample, 
                           uint64_t end_sample) const
```

**Filtering:**
1. Sample range: Only annotations overlapping `[start_sample, end_sample]`
2. Row visibility: Respects `Row::visible()` setting
3. Class visibility: Respects `AnnotationClass::visible()` setting

Sources: [pv/data/decodesignal.cpp:582-609](), [pv/data/decode/rowdata.cpp:56-96]()

## Decode State Management

The decoding process can be controlled with several methods:

| Method | Purpose |
|--------|---------|
| `begin_decode()` | Start/restart decoding from beginning |
| `reset_decode()` | Stop all threads, clear segments |
| `pause_decode()` | Temporarily suspend decoding |
| `resume_decode()` | Continue paused decoding |

Sources: [pv/data/decodesignal.cpp:206-269](), [pv/data/decodesignal.cpp:166-204](), [pv/data/decodesignal.cpp:271-283]()

### Decode Progress Tracking

Two key metrics track decode progress:

**Working Sample Count:**
```
int64_t get_working_sample_count(uint32_t segment_id)
```
Returns the number of samples available for decoding (minimum across all assigned input signals).

Sources: [pv/data/decodesignal.cpp:483-512]()

**Decoded Sample Count:**
```
int64_t get_decoded_sample_count(uint32_t segment_id, bool include_processing)
```
Returns number of samples processed by decoders. If `include_processing=true`, includes samples currently being decoded.

Sources: [pv/data/decodesignal.cpp:514-530]()

## Settings Persistence

DecodeSignal can save and restore its configuration to QSettings.

### Saved State

- Decoder stack (decoder IDs, visibility, stack order)
- Decoder options (only non-default values)
- Row visibility per decoder
- Annotation class visibility per decoder
- Channel assignments (by signal name)
- Initial pin states

Sources: [pv/data/decodesignal.cpp:750-828](), [pv/data/decodesignal.cpp:831-938]()

### Restoration Process

1. Load decoder list from settings
2. Create `Decoder` instances for each saved decoder
3. Restore decoder options
4. Restore row/class visibility
5. Restore channel assignments by matching signal names
6. Trigger decode start

Sources: [pv/data/decodesignal.cpp:831-938]()

---

