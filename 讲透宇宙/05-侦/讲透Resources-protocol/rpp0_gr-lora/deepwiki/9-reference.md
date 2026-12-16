<!-- source: DeepWiki mcp.deepwiki.com · repo rpp0/gr-lora · page 9 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grc/CMakeLists.txt](grc/CMakeLists.txt)
- [include/lora/CMakeLists.txt](include/lora/CMakeLists.txt)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/decoder_impl.cc](lib/decoder_impl.cc)
- [lib/decoder_impl.h](lib/decoder_impl.h)

</details>



This section provides a complete API reference for all gr-lora components. It catalogs all available GNU Radio Companion blocks, C++ classes, Python modules, and utility functions.

For step-by-step usage examples, see [Getting Started](#2). For detailed architectural explanations, see [Core Components](#3) and [Signal Processing Details](#4).

**Organization:**
- [GRC Blocks](#9.1) - Visual programming blocks for GNU Radio Companion
- [C++ API](#9.2) - Core signal processing implementation classes
- [Python API](#9.3) - High-level interfaces and utilities

---

## Component Architecture

The gr-lora module provides three layers of interfaces:

```mermaid
graph TB
    subgraph "User Interface Layer"
        GRC_BLOCKS["GRC Block Definitions<br/>.block.yml files"]
        PY_APPS["Python Applications<br/>lora_receive_*.py"]
    end
    
    subgraph "Python Binding Layer"
        LORA_RECEIVER["lora_receiver.py<br/>Hierarchical Block"]
        LORACONFIG["loraconfig.py<br/>LoRaConfig"]
        LORASOCKET["lorasocket.py<br/>LoRaUDPServer"]
    end
    
    subgraph "C++ Core Layer"
        DECODER["decoder_impl<br/>lora::decoder"]
        CHANNELIZER["channelizer_impl<br/>lora::channelizer"]
        CONTROLLER["controller_impl<br/>lora::controller"]
        MSG_SINK["message_socket_sink_impl<br/>lora::message_socket_sink"]
        MSG_SOURCE["message_socket_source_impl<br/>lora::message_socket_source"]
        FILE_SINK["message_file_sink_impl<br/>lora::message_file_sink"]
    end
    
    subgraph "Data Structures"
        LORATAP["loratap_header_t<br/>Metadata Header"]
        LORAPHY["loraphy_header_t<br/>PHY Layer Header"]
        UTILITIES["utilities.h<br/>Helper Functions"]
    end
    
    GRC_BLOCKS --> LORA_RECEIVER
    GRC_BLOCKS --> DECODER
    GRC_BLOCKS --> CHANNELIZER
    GRC_BLOCKS --> CONTROLLER
    GRC_BLOCKS --> MSG_SINK
    GRC_BLOCKS --> MSG_SOURCE
    GRC_BLOCKS --> FILE_SINK
    
    PY_APPS --> LORA_RECEIVER
    PY_APPS --> LORACONFIG
    PY_APPS --> LORASOCKET
    
    LORA_RECEIVER --> DECODER
    LORA_RECEIVER --> CHANNELIZER
    LORA_RECEIVER --> CONTROLLER
    
    DECODER --> LORATAP
    DECODER --> LORAPHY
    DECODER --> UTILITIES
```

**Sources:** [lib/decoder_impl.cc:1-140](), [python/lora_receiver.py](), [grc/lora_receiver.block.yml]()

---

## GNU Radio Companion Blocks

GRC blocks provide the visual programming interface. Each block wraps a C++ implementation or Python hierarchical block.

| Block Name | Block ID | Implementation | Purpose |
|------------|----------|----------------|---------|
| LoRa Receiver | `lora_receiver` | Python hierarchical | Complete LoRa reception pipeline |
| LoRa Decoder | `lora_decoder` | `decoder_impl` | Core demodulation and decoding |
| LoRa Channelizer | `lora_channelizer` | `channelizer_impl` | Frequency isolation and decimation |
| LoRa Controller | `lora_controller` | `controller_impl` | Control message handling |
| Message Socket Sink | `lora_message_socket_sink` | `message_socket_sink_impl` | UDP output |
| Message Socket Source | `lora_message_socket_source` | `message_socket_source_impl` | UDP input |
| Message File Sink | `lora_message_file_sink` | `message_file_sink_impl` | Binary file output |
| Message MongoDB Sink | `lora_message_mongodb_sink` | `message_mongodb_sink_impl` | Database storage (optional) |

**Sources:** [grc/CMakeLists.txt:20-32](), [grc/lora_receiver.block.yml](), [grc/lora_controller.block.yml]()

---

## C++ Core Classes

### Signal Processing Blocks

```mermaid
graph LR
    subgraph "gr::lora Namespace"
        DECODER["decoder<br/>Base: gr::sync_block"]
        DECODER_IMPL["decoder_impl<br/>Implementation"]
        
        CHANNELIZER["channelizer<br/>Base: gr::sync_decimator"]
        CHANNELIZER_IMPL["channelizer_impl<br/>Implementation"]
        
        CONTROLLER["controller<br/>Base: gr::block"]
        CONTROLLER_IMPL["controller_impl<br/>Implementation"]
    end
    
    DECODER --> DECODER_IMPL
    CHANNELIZER --> CHANNELIZER_IMPL
    CONTROLLER --> CONTROLLER_IMPL
```

| Class | Header | Implementation | Base Class | Purpose |
|-------|--------|----------------|------------|---------|
| `decoder` | `include/lora/decoder.h` | `lib/decoder_impl.cc` | `gr::sync_block` | LoRa PHY demodulation and decoding |
| `channelizer` | `include/lora/channelizer.h` | `lib/channelizer_impl.cc` | `gr::sync_decimator` | Frequency isolation and CFO correction |
| `controller` | `include/lora/controller.h` | `lib/controller_impl.cc` | `gr::block` | Control message processing |
| `message_socket_sink` | `include/lora/message_socket_sink.h` | `lib/message_socket_sink_impl.cc` | `gr::block` | UDP message output |
| `message_socket_source` | `include/lora/message_socket_source.h` | `lib/message_socket_source_impl.cc` | `gr::block` | UDP message input |
| `message_file_sink` | `include/lora/message_file_sink.h` | `lib/message_file_sink_impl.cc` | `gr::block` | Binary file message output |

**Sources:** [include/lora/CMakeLists.txt:23-35](), [lib/CMakeLists.txt:25-33]()

### Decoder State Machine

The `decoder_impl` class implements a finite state machine for LoRa frame reception:

```mermaid
stateDiagram-v2
    [*] --> DETECT
    DETECT --> SYNC: Preamble autocorr >= 0.90
    SYNC --> FIND_SFD: Upchirp detected
    FIND_SFD --> PAUSE: Downchirp detected (c > 0.96)
    FIND_SFD --> DETECT: Correlation fails > 4
    PAUSE --> DECODE_HEADER
    DECODE_HEADER --> DECODE_PAYLOAD: Header decoded
    DECODE_PAYLOAD --> DETECT: Payload complete
    DECODE_PAYLOAD --> DECODE_PAYLOAD: More symbols needed
```

| State | Enum Value | Purpose |
|-------|------------|---------|
| `DETECT` | `DecoderState::DETECT` | Preamble detection via autocorrelation |
| `SYNC` | `DecoderState::SYNC` | Upchirp synchronization |
| `FIND_SFD` | `DecoderState::FIND_SFD` | Start-of-frame delimiter detection |
| `PAUSE` | `DecoderState::PAUSE` | Delay after sync before header |
| `DECODE_HEADER` | `DecoderState::DECODE_HEADER` | Header demodulation and decoding |
| `DECODE_PAYLOAD` | `DecoderState::DECODE_PAYLOAD` | Payload demodulation and decoding |
| `STOP` | `DecoderState::STOP` | Halt processing (unused) |

**Sources:** [lib/decoder_impl.h:40-48](), [lib/decoder_impl.cc:751-883]()

---

## Data Structures

### LoRa Protocol Headers

```mermaid
graph TB
    subgraph "Frame Structure"
        LORATAP["loratap_header_t<br/>Metadata<br/>SNR, RSSI"]
        LORAPHY["loraphy_header_t<br/>PHY Header<br/>length, CR, CRC flag"]
        PAYLOAD["Payload Bytes<br/>Decoded user data"]
    end
    
    LORATAP --> LORAPHY
    LORAPHY --> PAYLOAD
```

| Structure | Header File | Size | Purpose |
|-----------|-------------|------|---------|
| `loratap_header_t` | `include/lora/loratap.h` | Variable | Metadata (SNR, RSSI, etc.) |
| `loraphy_header_t` | `include/lora/loraphy.h` | 3 bytes | PHY layer header (length, CR, CRC) |

**Key Fields:**

**`loraphy_header_t`:**
- `length` (uint8_t): Payload length in bytes
- `cr` (uint8_t): Coding rate (1-4 for CR 4/5 to 4/8)
- `has_mac_crc` (bool): Whether MAC CRC is present

**Sources:** [include/lora/loratap.h](), [include/lora/loraphy.h](), [lib/decoder_impl.cc:588-609]()

---

## Python API

### Module Organization

```mermaid
graph TB
    subgraph "python/ Directory"
        RECEIVER["lora_receiver.py<br/>class lora_receiver<br/>Hierarchical Block"]
        CONFIG["loraconfig.py<br/>class LoRaConfig<br/>Parameter Container"]
        SOCKET["lorasocket.py<br/>class LoRaUDPServer<br/>UDP Receiver"]
        
        RECEIVER --> CONFIG
    end
    
    subgraph "Usage"
        APP["User Application"]
        APP --> RECEIVER
        APP --> SOCKET
    end
```

| Module | Class | Purpose |
|--------|-------|---------|
| `lora_receiver` | `lora_receiver` | Hierarchical block combining channelizer, decoder, and controller |
| `loraconfig` | `LoRaConfig` | Configuration parameter container |
| `lorasocket` | `LoRaUDPServer` | UDP server for receiving decoded frames |

**Sources:** [python/lora_receiver.py](), [python/loraconfig.py](), [python/lorasocket.py]()

---

## Utility Functions

The `utilities.h` header provides helper functions used throughout the codebase:

| Function Category | Purpose | Key Functions |
|-------------------|---------|---------------|
| Bit Manipulation | Gray coding, rotation, bit shuffling | `rotl()`, `to_bin()`, `select_bits()` |
| Hamming Coding | FEC encoding/decoding | `hamming_decode_soft_byte()`, `swap_nibbles()` |
| Vector Operations | Printing, formatting | `print_vector_hex()`, `print_vector_bin()` |
| Packet Building | Frame assembly | `build_packet()` |

**Sources:** [include/lora/utilities.h](), [lib/decoder_impl.cc:32]()

---

## Message Interfaces

### Message Port Architecture

```mermaid
graph LR
    subgraph "decoder_impl"
        DECODER["work()<br/>Processing Loop"]
        FRAMES_OUT["Message Port<br/>'frames'"]
        CONTROL_OUT["Message Port<br/>'control'"]
    end
    
    subgraph "Output Sinks"
        SOCK_SINK["message_socket_sink<br/>UDP:40868"]
        FILE_SINK["message_file_sink<br/>Binary File"]
        MONGO_SINK["message_mongodb_sink<br/>Database"]
    end
    
    subgraph "Control Feedback"
        CONTROLLER["controller_impl"]
        CHANNELIZER["channelizer_impl"]
    end
    
    DECODER --> FRAMES_OUT
    DECODER --> CONTROL_OUT
    
    FRAMES_OUT --> SOCK_SINK
    FRAMES_OUT --> FILE_SINK
    FRAMES_OUT --> MONGO_SINK
    
    CONTROL_OUT --> CONTROLLER
    CONTROLLER --> CHANNELIZER
```

**Message Ports:**

| Port Name | Direction | Data Type | Purpose |
|-----------|-----------|-----------|---------|
| `frames` | Output | PMT blob | Decoded LoRa frames with headers |
| `control` | Output | PMT dictionary | CFO correction feedback |

**Message Format (frames):**
```
[loratap_header_t][loraphy_header_t][payload bytes]
```

**Sources:** [lib/decoder_impl.cc:120-121](), [lib/decoder_impl.cc:588-609](), [lib/message_socket_sink_impl.cc]()

---

## Decoder Internal Vectors

The `decoder_impl` class maintains several internal data structures during processing:

| Vector | Type | Purpose | Cleared After |
|--------|------|---------|---------------|
| `d_words` | `std::vector<uint32_t>` | Raw demodulated symbols | Deinterleaving |
| `d_demodulated` | `std::vector<uint8_t>` | Deinterleaved data | Decoding |
| `d_words_deshuffled` | `std::vector<uint8_t>` | After bit deshuffling | Dewhitening |
| `d_words_dewhitened` | `std::vector<uint8_t>` | After XOR with PRNG | Hamming decode |
| `d_decoded` | `std::vector<uint8_t>` | Final decoded payload | Frame output |

**Processing Pipeline:**
1. Demodulate → `d_words`
2. Deinterleave → `d_demodulated`
3. Deshuffle → `d_words_deshuffled`
4. Dewhiten → `d_words_dewhitened`
5. Hamming decode → `d_decoded`

**Sources:** [lib/decoder_impl.h:106-110](), [lib/decoder_impl.cc:517-586]()

---

## Build System Components

The CMake build system organizes the project into installable components:

| CMakeLists.txt | Builds | Installs |
|----------------|--------|----------|
| `lib/CMakeLists.txt` | `libgnuradio-lora.so` | Shared library |
| `include/lora/CMakeLists.txt` | N/A | Public headers |
| `grc/CMakeLists.txt` | N/A | GRC block definitions |
| `python/CMakeLists.txt` | N/A | Python modules |

**Build Options:**
- `GRLORA_DEBUG`: Enable debug logging and file output
- `HAS_MONGODB`: Build MongoDB sink block

**Dependencies:**
- GNU Radio 3.8+ (`gnuradio-runtime`, `gnuradio-blocks`, `gnuradio-filter`)
- `liquid-dsp`: DSP primitives and FEC
- `volk`: SIMD-optimized operations
- `log4cpp`: Logging framework

**Sources:** [lib/CMakeLists.txt:1-89](), [grc/CMakeLists.txt:1-33](), [include/lora/CMakeLists.txt:1-36]()

---

## Detailed API Documentation

For complete API documentation with parameters, methods, and usage examples:

- **[GNU Radio Companion Blocks](#9.1)** - Block parameters, connections, and GRC usage
- **[C++ API Reference](#9.2)** - Class methods, member variables, and implementation details  
- **[Python API Reference](#9.3)** - Python module interfaces and examples

---

## Quick Reference Tables

### Decoder Parameters

| Parameter | Type | Valid Range | Default | Description |
|-----------|------|-------------|---------|-------------|
| `samp_rate` | float | > 0 | - | Sample rate (Hz) |
| `bandwidth` | uint32_t | 125000 | 125000 | Receiver bandwidth (Hz) |
| `sf` | uint8_t | 6-12 | - | Spreading factor |
| `implicit` | bool | - | false | Implicit header mode |
| `cr` | uint8_t | 1-4 | 1 | Coding rate (implicit mode) |
| `crc` | bool | - | false | MAC CRC present (implicit mode) |
| `reduced_rate` | bool | - | false | Low data rate optimization |
| `disable_drift_correction` | bool | - | false | Disable fine synchronization |

**Sources:** [lib/decoder_impl.cc:41-43](), [lib/decoder_impl.cc:49-122]()

### Channelizer Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `samp_rate` | float | Input sample rate (Hz) |
| `bandwidth` | uint32_t | LoRa bandwidth (typically 125 kHz) |
| `sf` | uint8_t | Spreading factor (6-12) |
| `center_freq` | float | Center frequency for channelization |

**Sources:** [lib/channelizer_impl.cc]()

### Message Socket Sink Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `ip` | string | Destination IP address |
| `port` | int | Destination UDP port (default: 40868) |
| `layer` | int | Protocol layer indicator |

**Sources:** [lib/message_socket_sink_impl.cc]()

---

## Code Entity Cross-Reference

This table maps high-level concepts to specific code entities:

| Concept | GRC Block | C++ Class | Python Module | Header File |
|---------|-----------|-----------|---------------|-------------|
| Complete receiver | `lora_receiver` | - | `lora_receiver.py` | - |
| Demodulation | `lora_decoder` | `decoder_impl` | - | `decoder.h` |
| Frequency isolation | `lora_channelizer` | `channelizer_impl` | - | `channelizer.h` |
| CFO correction | `lora_controller` | `controller_impl` | - | `controller.h` |
| UDP output | `lora_message_socket_sink` | `message_socket_sink_impl` | - | `message_socket_sink.h` |
| File output | `lora_message_file_sink` | `message_file_sink_impl` | - | `message_file_sink.h` |
| Configuration | - | - | `loraconfig.py` | - |
| UDP reception | - | - | `lorasocket.py` | - |
| PHY header | - | - | - | `loraphy.h` |
| Metadata | - | - | - | `loratap.h` |
| Utilities | - | - | - | `utilities.h` |

**Sources:** All component files referenced above

---

