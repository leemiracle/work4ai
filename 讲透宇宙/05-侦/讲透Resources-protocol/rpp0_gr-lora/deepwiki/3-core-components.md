<!-- source: DeepWiki mcp.deepwiki.com · repo rpp0/gr-lora · page 3 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/lora/CMakeLists.txt](include/lora/CMakeLists.txt)
- [include/lora/channelizer.h](include/lora/channelizer.h)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/channelizer_impl.cc](lib/channelizer_impl.cc)
- [lib/channelizer_impl.h](lib/channelizer_impl.h)
- [lib/decoder_impl.cc](lib/decoder_impl.cc)
- [lib/decoder_impl.h](lib/decoder_impl.h)

</details>



This page provides an overview of the main C++ components that form the signal processing pipeline in gr-lora. These components implement the core LoRa demodulation, frequency isolation, and input/output operations. For detailed implementation details of each component, refer to the following pages:
- Decoder implementation details: [LoRa Decoder](#3.1)
- Channelizer implementation details: [Channelizer](#3.2)
- Message I/O implementation details: [Message I/O Blocks](#3.3)

## System Architecture

The gr-lora module is built around three primary C++ components that work together to receive and decode LoRa signals. The following diagram illustrates the complete component architecture and data flow:

**Component Architecture and Data Flow**

```mermaid
graph TB
    subgraph "Input Stage"
        SDR["SDR/File Source<br/>(GNU Radio)"]
    end
    
    subgraph "gr-lora Core Components"
        CHAN["channelizer_impl<br/>lib/channelizer_impl.cc"]
        DEC["decoder_impl<br/>lib/decoder_impl.cc"]
        CTRL["controller_impl<br/>lib/controller_impl.cc"]
        
        subgraph "Message Output"
            MSOCK_SINK["message_socket_sink_impl<br/>lib/message_socket_sink_impl.cc"]
            MFILE_SINK["message_file_sink_impl<br/>lib/message_file_sink_impl.cc"]
            MSOCK_SRC["message_socket_source_impl<br/>lib/message_socket_source_impl.cc"]
        end
    end
    
    subgraph "Supporting Libraries"
        FIR["freq_xlating_fir_filter_ccf<br/>GNU Radio Filter"]
        LIQUID["liquid-dsp<br/>FFT and FEC"]
        VOLK["VOLK<br/>SIMD Operations"]
    end
    
    SDR -->|"Complex IQ samples"| CHAN
    CHAN -->|"Decimated samples"| DEC
    DEC -->|"CFO feedback (PMT)"| CTRL
    CTRL -->|"apply_cfo(float)"| CHAN
    DEC -->|"Decoded frames (PMT)"| MSOCK_SINK
    DEC -->|"Decoded frames (PMT)"| MFILE_SINK
    MSOCK_SRC -->|"UDP packets (PMT)"| CHAN
    
    CHAN -.uses.-> FIR
    DEC -.uses.-> LIQUID
    DEC -.uses.-> VOLK
```

Sources: [lib/CMakeLists.txt:25-33](), [lib/decoder_impl.cc:38-122](), [lib/channelizer_impl.cc:28-60]()

## Component Summary

The following table summarizes the core components, their primary responsibilities, and key implementation files:

| Component | Implementation Class | Primary Responsibility | Key Dependencies |
|-----------|---------------------|------------------------|------------------|
| **Decoder** | `decoder_impl` | State machine for LoRa demodulation and decoding | liquid-dsp, VOLK |
| **Channelizer** | `channelizer_impl` | Frequency isolation and CFO correction | GNU Radio Filter |
| **Controller** | `controller_impl` | Control message routing between components | GNU Radio Runtime |
| **Message Socket Sink** | `message_socket_sink_impl` | UDP output of decoded frames | Boost ASIO |
| **Message File Sink** | `message_file_sink_impl` | Binary file output of decoded frames | C++ fstream |
| **Message Socket Source** | `message_socket_source_impl` | UDP input for control messages | Boost ASIO |

Sources: [lib/CMakeLists.txt:25-33](), [lib/decoder_impl.h:68-456](), [lib/channelizer_impl.h:33-48]()

## LoRa Decoder

The `decoder_impl` class ([lib/decoder_impl.cc:49-122]()) is the central component of the signal processing pipeline. It implements a finite state machine that transitions through multiple stages to detect, synchronize, and decode LoRa frames.

### State Machine

```mermaid
stateDiagram-v2
    [*] --> DETECT
    DETECT --> SYNC: "detect_preamble_autocorr() >= 0.90"
    SYNC --> FIND_SFD: "detect_upchirp() completes"
    FIND_SFD --> PAUSE: "detect_downchirp() > 0.96"
    FIND_SFD --> DETECT: "correlation fails > 4 times"
    PAUSE --> DECODE_HEADER: "delay_after_sync elapsed"
    DECODE_HEADER --> DECODE_PAYLOAD: "demodulate(is_header=true) complete"
    DECODE_PAYLOAD --> DETECT: "demodulate(is_header=false) complete"
    DECODE_PAYLOAD --> [*]: "msg_lora_frame() published"
```

Sources: [lib/decoder_impl.h:40-48](), [lib/decoder_impl.cc:740-889]()

### Key Member Variables

The decoder maintains several critical state variables defined in [lib/decoder_impl.h:69-123]():

| Variable | Type | Purpose |
|----------|------|---------|
| `d_state` | `DecoderState` | Current state machine state |
| `d_sf` | `uint8_t` | Spreading factor (6-12) |
| `d_samples_per_symbol` | `uint32_t` | Samples in one LoRa symbol |
| `d_number_of_bins` | `uint32_t` | FFT bins (2^SF) |
| `d_downchirp` | `std::vector<gr_complex>` | Ideal downchirp reference |
| `d_upchirp` | `std::vector<gr_complex>` | Ideal upchirp reference |
| `d_words` | `std::vector<uint32_t>` | Demodulated symbols |
| `d_demodulated` | `std::vector<uint8_t>` | Deinterleaved data |
| `d_phdr` | `loraphy_header_t` | Decoded PHY header |

### Core Processing Methods

The decoder implements several key processing stages:

**Detection and Synchronization:**
- `detect_preamble_autocorr()` - Schmidl-Cox autocorrelation for preamble detection ([lib/decoder_impl.cc:340-366]())
- `detect_upchirp()` - Sliding correlation to find upchirp start ([lib/decoder_impl.cc:392-413]())
- `detect_downchirp()` - Correlation to detect SFD ([lib/decoder_impl.cc:385-390]())
- `fine_sync()` - Sub-sample clock drift correction ([lib/decoder_impl.cc:300-338]())

**Demodulation:**
- `demodulate()` - Extract symbol values from samples ([lib/decoder_impl.cc:493-529]())
- `max_frequency_gradient_idx()` - Symbol demodulation via frequency gradient ([lib/decoder_impl.cc:466-491]())
- `get_shift_fft()` - Alternative FFT-based demodulation ([lib/decoder_impl.cc:430-464]())

**Decoding Pipeline:**
- `deinterleave()` - Reverse diagonal interleaving ([lib/decoder_impl.cc:535-565]())
- `deshuffle()` - Bit position reordering ([lib/decoder_impl.cc:611-637]())
- `dewhiten()` - XOR with PRNG sequence ([lib/decoder_impl.cc:639-652]())
- `hamming_decode()` - Forward error correction ([lib/decoder_impl.cc:654-675]())

Sources: [lib/decoder_impl.h:125-407](), [lib/decoder_impl.cc:224-706]()

## Channelizer

The `channelizer_impl` class ([lib/channelizer_impl.cc:40-60]()) is a GNU Radio hierarchical block that performs frequency isolation and dynamic center frequency offset (CFO) correction.

### Component Structure

```mermaid
graph LR
    IN["Input<br/>Complex IQ"] --> XLATE["freq_xlating_fir_filter_ccf<br/>d_xlating_fir_filter"]
    XLATE --> OUT["Output<br/>Decimated IQ"]
    CTRL_MSG["Control Messages<br/>(PMT)"] --> CONTROLLER["controller_impl<br/>d_controller"]
    CONTROLLER -->|"apply_cfo(float)"| XLATE
```

Sources: [lib/channelizer_impl.cc:40-60](), [lib/channelizer_impl.h:33-48]()

### Key Features

**Frequency Translation:**
- Uses `freq_xlating_fir_filter_ccf` from GNU Radio's filter library
- Low-pass filter with Hamming window: `bandwidth/2 + 15000` Hz passband ([lib/channelizer_impl.cc:46]())
- Configurable decimation factor for sample rate reduction

**Dynamic CFO Correction:**
- Accumulates CFO adjustments in `d_cfo` member variable ([lib/channelizer_impl.h:38]())
- `apply_cfo()` method adjusts center frequency dynamically ([lib/channelizer_impl.cc:68-71]())
- Receives control messages from decoder via `controller_impl`

### Constructor Parameters

The channelizer is instantiated with the following parameters ([lib/channelizer_impl.cc:40]()):

| Parameter | Type | Purpose |
|-----------|------|---------|
| `samp_rate` | `float` | Input sample rate in Hz |
| `center_freq` | `float` | SDR center frequency in Hz |
| `channel_list` | `std::vector<float>` | List of channel frequencies to isolate |
| `bandwidth` | `uint32_t` | LoRa bandwidth (typically 125 kHz) |
| `decimation` | `uint32_t` | Decimation factor for sample rate reduction |

Sources: [lib/channelizer_impl.h:43](), [lib/channelizer_impl.cc:40-60]()

## Controller

The `controller_impl` component acts as a message router, mediating control messages between the decoder and channelizer. While the implementation file is not provided in detail, its role can be inferred from the channelizer code:

- Registered as a message port handler ([lib/channelizer_impl.cc:49]())
- Receives control messages on the `"control"` port ([lib/channelizer_impl.cc:59]())
- Invokes `apply_cfo()` on the parent channelizer to adjust frequency offset

Sources: [lib/channelizer_impl.cc:49-59](), [lib/CMakeLists.txt:30]()

## Message I/O Blocks

The gr-lora module provides three message-based I/O blocks for interfacing with external systems:

### Message Socket Sink

`message_socket_sink_impl` ([lib/CMakeLists.txt:28]()) outputs decoded LoRa frames via UDP sockets. This is the primary output mechanism for real-time applications.

**Typical Usage:**
- Listens for PMT messages on GNU Radio message port
- Serializes frame data to binary format
- Sends UDP packets to specified host:port (typically `localhost:40868`)

### Message File Sink

`message_file_sink_impl` ([lib/CMakeLists.txt:27]()) writes decoded frames to binary files for offline analysis.

**Typical Usage:**
- Receives PMT messages containing decoded frames
- Appends frame data to specified file path
- Useful for batch processing and archival

### Message Socket Source

`message_socket_source_impl` ([lib/CMakeLists.txt:32]()) receives control messages via UDP for dynamic configuration.

**Typical Usage:**
- Listens on UDP socket for incoming control messages
- Parses messages and forwards as PMT to connected blocks
- Enables external control of decoder parameters

Sources: [lib/CMakeLists.txt:25-33]()

## Build System Integration

All core components are compiled into a single shared library `libgnuradio-lora.so`. The build configuration is defined in [lib/CMakeLists.txt:25-60]().

### Source Files

The complete list of C++ source files:

```
decoder_impl.cc
message_file_sink_impl.cc
message_socket_sink_impl.cc
channelizer_impl.cc
controller_impl.cc
debugger.cc
message_socket_source_impl.cc
```

### Link Dependencies

The library links against ([lib/CMakeLists.txt:42]()):
- `gnuradio::gnuradio-runtime` - GNU Radio core runtime
- `gnuradio::gnuradio-blocks` - Basic GNU Radio blocks
- `gnuradio::gnuradio-filter` - Filter implementations (FIR, resampler)
- `liquid` - liquid-dsp for FFT and FEC operations
- `log4cpp` - Logging infrastructure

### Public Headers

Public API headers are installed to `include/lora/` ([include/lora/CMakeLists.txt:23-34]()):
- `decoder.h` - Decoder public interface
- `channelizer.h` - Channelizer public interface
- `controller.h` - Controller public interface
- `message_file_sink.h` - File sink public interface
- `message_socket_sink.h` - Socket sink public interface
- `message_socket_source.h` - Socket source public interface
- `utilities.h` - Helper functions
- `loratap.h` - LoRaTap header format
- `loraphy.h` - LoRa PHY header structures

Sources: [lib/CMakeLists.txt:20-60](), [include/lora/CMakeLists.txt:20-35]()

## Component Interaction Sequence

The following diagram illustrates a typical processing sequence when a LoRa frame is received:

**Frame Reception Sequence**

```mermaid
sequenceDiagram
    participant Input as "SDR/File Source"
    participant Chan as "channelizer_impl"
    participant Dec as "decoder_impl"
    participant Ctrl as "controller_impl"
    participant Out as "message_socket_sink_impl"
    
    Input->>Chan: "Complex IQ samples"
    Chan->>Chan: "freq_xlating_fir_filter_ccf::work()"
    Chan->>Dec: "Decimated samples"
    
    Note over Dec: "State: DETECT"
    Dec->>Dec: "detect_preamble_autocorr()"
    
    Note over Dec: "State: SYNC"
    Dec->>Dec: "detect_upchirp()"
    
    Note over Dec: "State: FIND_SFD"
    Dec->>Dec: "detect_downchirp()"
    
    Note over Dec: "State: DECODE_HEADER"
    Dec->>Dec: "demodulate(is_header=true)"
    Dec->>Dec: "decode(is_header=true)"
    
    Note over Dec: "State: DECODE_PAYLOAD"
    Dec->>Dec: "demodulate(is_header=false)"
    Dec->>Dec: "decode(is_header=false)"
    
    Dec->>Dec: "msg_lora_frame()"
    Dec->>Out: "PMT message (frames port)"
    Out->>Out: "Serialize and send UDP"
    
    Dec->>Ctrl: "PMT message (control port)"
    Ctrl->>Chan: "apply_cfo(cfo_correction)"
    Chan->>Chan: "set_center_freq(offset + cfo)"
```

Sources: [lib/decoder_impl.cc:740-889](), [lib/channelizer_impl.cc:68-71]()

## Configuration Parameters

Core components accept the following configuration parameters:

### decoder_impl Constructor

```cpp
decoder_impl(float samp_rate, uint32_t bandwidth, uint8_t sf, 
             bool implicit, uint8_t cr, bool crc, 
             bool reduced_rate, bool disable_drift_correction)
```

| Parameter | Range/Type | Description |
|-----------|------------|-------------|
| `samp_rate` | `float` | Input sample rate (typically 1 MHz for SF7-9) |
| `bandwidth` | `uint32_t` | LoRa bandwidth in Hz (typically 125000) |
| `sf` | `uint8_t` | Spreading factor (6-12, typically 7-12) |
| `implicit` | `bool` | Implicit header mode flag |
| `cr` | `uint8_t` | Coding rate (1-4, maps to 4/5-4/8) |
| `crc` | `bool` | Payload CRC presence flag |
| `reduced_rate` | `bool` | Reduced data rate mode (DE=1) |
| `disable_drift_correction` | `bool` | Disable fine synchronization |

### channelizer_impl Constructor

```cpp
channelizer_impl(float samp_rate, float center_freq, 
                 std::vector<float> channel_list, 
                 uint32_t bandwidth, uint32_t decimation)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `samp_rate` | `float` | Input sample rate from SDR |
| `center_freq` | `float` | SDR center frequency |
| `channel_list` | `std::vector<float>` | Target channel frequencies |
| `bandwidth` | `uint32_t` | LoRa signal bandwidth |
| `decimation` | `uint32_t` | Decimation factor (samples_per_symbol / bins) |

Sources: [lib/decoder_impl.cc:49](), [lib/channelizer_impl.cc:40](), [lib/decoder_impl.h:418]()

---

