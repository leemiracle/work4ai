<!-- source: DeepWiki mcp.deepwiki.com · repo rpp0/gr-lora · page 5 Python Interface · fetched 2026-11-16 -->

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/grlora_analyze.py](apps/grlora_analyze.py)
- [apps/lora_receive_file_nogui.py](apps/lora_receive_file_nogui.py)
- [include/lora/debugger.h](include/lora/debugger.h)
- [include/lora/decoder.h](include/lora/decoder.h)
- [lib/debugger.cc](lib/debugger.cc)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/lora_receiver.py](python/lora_receiver.py)
- [python/loraconfig.py](python/loraconfig.py)
- [python/lorasocket.py](python/lorasocket.py)

</details>



## Purpose and Scope

This document provides an overview of the Python interface layer in gr-lora, which bridges user applications with the high-performance C++ signal processing core. The Python interface consists of hierarchical blocks, configuration utilities, and helper classes that simplify LoRa reception tasks.

For detailed documentation on specific Python components, see:
- [lora_receiver Hierarchical Block](#5.1) - In-depth coverage of the main reception block
- [Configuration and Utilities](#5.2) - Details on LoRaConfig, LoRaUDPServer, and helper classes
- [Python API Reference](#9.3) - Complete API documentation for all Python classes

## Architecture Overview

The gr-lora Python interface follows GNU Radio's standard out-of-tree (OOT) module architecture, providing Python bindings to C++ blocks via pybind11. This layered design separates performance-critical signal processing (C++) from convenience APIs and application logic (Python).

### Python-C++ Integration Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        APP["Python Applications<br/>lora_receive_file_nogui.py<br/>lora_receive_realtime.py"]
        HIER["lora_receiver.py<br/>Hierarchical Block"]
        CONFIG["loraconfig.py<br/>LoRaConfig"]
        SOCKET["lorasocket.py<br/>LoRaUDPServer"]
        ANALYZE["grlora_analyze.py<br/>Signal Analyzer"]
    end
    
    subgraph "Bindings Layer"
        PYBIND["pybind11 Bindings<br/>python/bindings/"]
    end
    
    subgraph "C++ Core"
        DECODER_CPP["lora.decoder<br/>decoder_impl.cc"]
        CHAN_CPP["lora.channelizer<br/>channelizer_impl.cc"]
        CTRL_CPP["lora.controller<br/>controller_impl.cc"]
        MSG_CPP["lora.message_socket_sink<br/>message_socket_sink_impl.cc"]
    end
    
    APP --> HIER
    APP --> CONFIG
    APP --> SOCKET
    ANALYZE -.->|Unix Socket| DECODER_CPP
    
    HIER --> CONFIG
    HIER --> PYBIND
    
    PYBIND --> DECODER_CPP
    PYBIND --> CHAN_CPP
    PYBIND --> CTRL_CPP
    PYBIND --> MSG_CPP
    
    DECODER_CPP -->|PMT Messages| MSG_CPP
    MSG_CPP -->|UDP| SOCKET
```

**Sources:** [python/lora_receiver.py:1-90](), [apps/lora_receive_file_nogui.py:1-104](), [apps/grlora_analyze.py:1-152]()

The architecture consists of three layers:

1. **Python Layer**: User-facing applications and hierarchical blocks
2. **Bindings Layer**: pybind11-generated interfaces exposing C++ classes to Python
3. **C++ Core**: High-performance signal processing implementations

## Python Module Structure

The gr-lora Python package provides four primary modules, each serving a distinct role in the LoRa reception workflow:

| Module | File Path | Primary Classes | Purpose |
|--------|-----------|----------------|---------|
| **Hierarchical Block** | `python/lora_receiver.py` | `lora_receiver` | Combines channelizer, decoder, and controller into a single reusable block |
| **Configuration** | `python/loraconfig.py` | `LoRaConfig` | Encapsulates LoRa PHY parameters (SF, CR, BW, etc.) |
| **Socket Interface** | `python/lorasocket.py` | `LoRaUDPServer` | Receives decoded payloads via UDP socket |
| **MongoDB Sink** | `python/message_mongodb_sink.py` | `message_mongodb_sink` | Stores decoded frames in MongoDB (optional) |

**Sources:** [python/CMakeLists.txt:22-37]()

### Module Installation

The CMake build system installs Python modules to the GNU Radio Python directory structure:

```
${GR_PYTHON_DIR}/lora/
├── __init__.py
├── lora_receiver.py
├── loraconfig.py
├── lorasocket.py
└── message_mongodb_sink.py  (if HAS_MONGODB=ON)
```

**Sources:** [python/CMakeLists.txt:22-37]()

## Hierarchical Block Pattern

The `lora_receiver` class demonstrates GNU Radio's hierarchical block pattern, which encapsulates multiple primitive blocks into a single reusable component. This pattern simplifies flowgraph construction and promotes modularity.

### lora_receiver Block Architecture

```mermaid
graph LR
    INPUT["Complex Input<br/>IQ Samples"]
    
    subgraph "lora_receiver Hierarchical Block"
        CONJ["blocks.conjugate_cc<br/>(optional)"]
        CHOICE{{"Channelization<br/>Enabled?"}}
        CHAN["lora.channelizer"]
        RESAMP["filter.fractional_resampler_cc"]
        DEC["lora.decoder"]
    end
    
    OUTPUT["PMT Output<br/>'frames' port"]
    
    INPUT --> CHOICE
    CHOICE -->|Yes| CHAN
    CHOICE -->|No| RESAMP
    CHAN --> CONJ
    RESAMP --> CONJ
    CONJ --> DEC
    DEC --> OUTPUT
    DEC -.->|CFO feedback| CHAN
```

**Sources:** [python/lora_receiver.py:26-90]()

The hierarchical block provides:

- **Input Processing**: Optional complex conjugation for inverted spectrum signals ([python/lora_receiver.py:46-47](), [python/lora_receiver.py:70-75]())
- **Frequency Isolation**: Channelizer for multi-channel reception or resampler for single-channel bypass ([python/lora_receiver.py:59-65]())
- **Decoding**: Core LoRa decoder with configurable parameters ([python/lora_receiver.py:53]())
- **Feedback Loop**: CFO correction messages from decoder to channelizer ([python/lora_receiver.py:66]())

### Key Parameters

The `lora_receiver.__init__()` method accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `samp_rate` | float | Input sample rate (Hz) |
| `center_freq` | float | SDR center frequency (Hz) |
| `channel_list` | list | Target frequencies for channelizer (Hz) |
| `bandwidth` | int | LoRa bandwidth (125000, 250000, or 500000 Hz) |
| `sf` | int | Spreading factor (7-12) |
| `implicit` | bool | Implicit header mode |
| `cr` | int | Coding rate index (1-4 for CR 4/5 to 4/8) |
| `crc` | bool | CRC enabled in transmitted packets |
| `reduced_rate` | bool | Reduced rate optimization (default: False) |
| `conj` | bool | Apply complex conjugation (default: False) |
| `decimation` | int | Decimation factor (default: 1) |
| `disable_channelization` | bool | Bypass channelizer (default: False) |
| `disable_drift_correction` | bool | Disable CFO correction (default: False) |

**Sources:** [python/lora_receiver.py:30-48]()

## C++ Block Bindings

Python applications access C++ blocks through automatically generated pybind11 bindings. The binding generation process is managed by GNU Radio's module template system.

### Available C++ Blocks in Python

The following C++ blocks are exposed to Python:

```python
import lora

# Core processing blocks
decoder = lora.decoder(samp_rate, bandwidth, sf, implicit, cr, crc, reduced_rate, disable_drift_correction)
channelizer = lora.channelizer(samp_rate, center_freq, channel_list, bandwidth, decimation)
controller = lora.controller()

# Message I/O blocks
socket_sink = lora.message_socket_sink(ip, port, layer)
socket_source = lora.message_socket_source(ip, port, layer)
file_sink = lora.message_file_sink(path, append)
```

**Sources:** [python/lora_receiver.py:52-53](), [apps/lora_receive_file_nogui.py:30-31]()

Each C++ block's public methods become accessible as Python methods through pybind11. For example, the decoder's `set_sf()` method can be called from Python:

```python
decoder.set_sf(8)  # Change spreading factor to SF8
```

**Sources:** [python/lora_receiver.py:80-82]()

## Message Flow Architecture

GNU Radio uses Polymorphic Types (PMT) for asynchronous message passing between blocks. The gr-lora system employs this mechanism for decoded frames and control messages.

### Message Flow Diagram

```mermaid
sequenceDiagram
    participant App as Python Application
    participant LoRaRx as lora_receiver
    participant Dec as lora.decoder<br/>(C++)
    participant Sink as message_socket_sink<br/>(C++)
    participant UDP as UDP Socket<br/>127.0.0.1:40868
    participant Server as LoRaUDPServer
    
    App->>LoRaRx: Start flowgraph
    LoRaRx->>Dec: Process IQ samples
    
    Dec->>Dec: Decode LoRa frame
    Dec->>Sink: PMT message on 'frames' port
    Note over Dec,Sink: Message contains:<br/>- Decoded payload<br/>- SNR, RSSI<br/>- CRC status
    
    Sink->>UDP: Send as UDP datagram
    UDP->>Server: Datagram received
    Server->>App: Return payload via get_payloads()
    
    App->>App: Compare with expected
```

**Sources:** [python/lora_receiver.py:68](), [apps/lora_receive_file_nogui.py:38](), [python/lorasocket.py:18-34]()

### Message Port Connections

The hierarchical block exposes a message output port named `'frames'`:

```python
# Register hierarchical output port
self.message_port_register_hier_out('frames')

# Connect internal decoder to hierarchical output
self.msg_connect((self.decoder, 'frames'), (self, 'frames'))
```

**Sources:** [python/lora_receiver.py:56](), [python/lora_receiver.py:68]()

Applications connect to this port to receive decoded frames:

```python
# In application flowgraph
self.msg_connect((self.lora_receiver, 'frames'), (self.message_socket_sink, 'in'))
```

**Sources:** [apps/lora_receive_file_nogui.py:38]()

## Configuration Management

The `LoRaConfig` class provides a structured container for LoRa PHY parameters, simplifying parameter passing between application components.

### LoRaConfig Class Structure

```mermaid
classDiagram
    class LoRaConfig {
        +float freq
        +int sf
        +string cr
        +int cr_num
        +float bw
        +int prlen
        +bool crc
        +bool implicit
        +__init__(freq, sf, cr, bw, prlen, crc, implicit)
        +file_repr() string
        +string_repr() string
    }
    
    class Application {
        +LoRaConfig lora_config
        +parse_sigmf_metadata()
        +create_receiver()
    }
    
    Application --> LoRaConfig : uses
```

**Sources:** [python/loraconfig.py:1-31]()

### LoRaConfig Usage Pattern

The typical usage pattern in applications:

```python
from lora.loraconfig import LoRaConfig

# Create configuration object
lora_config = LoRaConfig(
    freq=868.1e6,      # Frequency in Hz
    sf=7,              # Spreading factor
    cr="4/5",          # Coding rate as string
    bw=125e3,          # Bandwidth in Hz
    prlen=8,           # Preamble length
    crc=True,          # CRC enabled
    implicit=False     # Explicit header mode
)

# Access computed values
cr_num = lora_config.cr_num  # Converts "4/5" to 1

# Generate formatted strings
filename = lora_config.file_repr()  # "868.1-sf7-cr1-bw125-crc"
description = lora_config.string_repr()  # Human-readable format
```

**Sources:** [apps/lora_receive_file_nogui.py:89-90](), [python/loraconfig.py:1-31]()

The `cr_num` attribute automatically extracts the denominator offset from the coding rate string (e.g., "4/5" → 1, "4/8" → 4), matching the decoder's internal representation.

**Sources:** [python/loraconfig.py:6]()

## UDP Socket Interface

The `LoRaUDPServer` class provides a simple interface for receiving decoded LoRa payloads from the `message_socket_sink` block via UDP.

### Socket Communication Pattern

```mermaid
graph LR
    DEC["lora.decoder<br/>(C++ Block)"]
    SINK["message_socket_sink<br/>(C++ Block)"]
    UDP["UDP Socket<br/>127.0.0.1:40868"]
    SERVER["LoRaUDPServer<br/>(Python)"]
    APP["Application<br/>Test/Validation"]
    
    DEC -->|"PMT Message<br/>'frames' port"| SINK
    SINK -->|"UDP Datagram<br/>Binary Payload"| UDP
    UDP --> SERVER
    SERVER -->|"get_payloads()<br/>Hex Strings"| APP
```

**Sources:** [python/lorasocket.py:1-35](), [apps/lora_receive_file_nogui.py:30]()

### LoRaUDPServer API

The class provides a blocking interface for payload collection:

```python
from lora.lorasocket import LoRaUDPServer

# Create server (binds to socket)
server = LoRaUDPServer(ip="127.0.0.1", port=40868, timeout=10)

# Receive specified number of payloads
payloads = server.get_payloads(number_of_payloads=5)

# Returns list of hex-encoded byte strings
# Example: [b'48656c6c6f', b'576f726c64']
```

**Sources:** [python/lorasocket.py:4-34]()

The server automatically converts binary UDP datagrams to hexadecimal strings for easier comparison with expected test values.

**Sources:** [python/lorasocket.py:29]()

## Signal Analysis Integration

The `grlora_analyze.py` tool demonstrates advanced Python-C++ integration via Unix domain sockets, enabling real-time signal visualization during decoding.

### Analysis Tool Architecture

```mermaid
graph TB
    subgraph "GNU Radio C++ Block"
        DEC_CPP["decoder_impl.cc"]
        DBG["debugger.cc<br/>store_samples()"]
    end
    
    subgraph "Unix Domain Socket"
        SOCK["/tmp/gr_lora.sock"]
    end
    
    subgraph "Python Analysis Tool"
        PLOTTER["grlora_analyze.py<br/>Plotter Thread"]
        MPL["matplotlib<br/>Real-time Plot"]
    end
    
    DEC_CPP -->|"gr_complex samples"| DBG
    DBG -->|"Binary stream<br/>[len|data]"| SOCK
    SOCK --> PLOTTER
    PLOTTER -->|"Parse & visualize"| MPL
```

**Sources:** [apps/grlora_analyze.py:44-121](), [lib/debugger.cc:1-84](), [include/lora/debugger.h:1-56]()

The analyzer operates as a separate process, receiving raw signal samples from the decoder for visualization:

1. C++ decoder stores samples via `debugger::store_samples()` ([include/lora/debugger.h:40]())
2. Samples are sent over Unix socket when `debugger::analyze_samples()` is called ([lib/debugger.cc:51-75]())
3. Python tool receives binary data and renders I/Q and frequency plots ([apps/grlora_analyze.py:96-112]())

This architecture enables debugging without modifying the main signal processing pipeline.

**Sources:** [apps/grlora_analyze.py:1-152](), [lib/debugger.cc:1-84]()

## Application Examples

The `apps/` directory contains Python applications demonstrating practical usage of the Python interface.

### File-Based Reception Example

The `lora_receive_file_nogui.py` script demonstrates offline signal processing:

```python
class lora_receive_file_nogui(gr.top_block):
    def __init__(self, sample_file, sample_rate, capture_freq, lc):
        gr.top_block.__init__(self, "Lora Receive File, No GUI")
        
        # Create blocks
        self.message_socket_sink = lora.message_socket_sink('127.0.0.1', 40868, 1)
        self.lora_receiver = lora.lora_receiver(
            sample_rate, capture_freq, ([lc.freq]), 
            lc.bw, lc.sf, lc.implicit, lc.cr_num, lc.crc, 
            reduced_rate=False, decimation=self.decimation
        )
        self.blocks_throttle = blocks.throttle(gr.sizeof_gr_complex, sample_rate, True)
        self.blocks_file_source = blocks.file_source(gr.sizeof_gr_complex, sample_file, False)
        
        # Make connections
        self.msg_connect((self.lora_receiver, 'frames'), (self.message_socket_sink, 'in'))
        self.connect((self.blocks_file_source, 0), (self.blocks_throttle, 0))
        self.connect((self.blocks_throttle, 0), (self.lora_receiver, 0))
```

**Sources:** [apps/lora_receive_file_nogui.py:19-40]()

The application demonstrates:
- **Automatic Configuration**: Parsing LoRa parameters from SigMF metadata ([apps/lora_receive_file_nogui.py:74-89]())
- **Throttle Control**: Rate-limiting file playback to real-time speed ([apps/lora_receive_file_nogui.py:32]())
- **Message Extraction**: Using UDP socket to retrieve decoded payloads

**Sources:** [apps/lora_receive_file_nogui.py:1-104]()

## Summary

The gr-lora Python interface provides a clean abstraction layer over the C++ signal processing core, enabling:

1. **Hierarchical Composition**: `lora_receiver` encapsulates complex multi-block processing chains
2. **Structured Configuration**: `LoRaConfig` provides type-safe parameter management
3. **Flexible Output**: Multiple sink options (UDP, file, MongoDB) for decoded frames
4. **Debugging Support**: Unix socket-based real-time signal visualization
5. **Application Simplicity**: High-level APIs reduce boilerplate in user applications

The architecture balances performance (C++ for DSP) with usability (Python for applications), following GNU Radio best practices for out-of-tree modules.

**Sources:** [python/lora_receiver.py:1-90](), [python/loraconfig.py:1-31](), [python/lorasocket.py:1-35](), [apps/lora_receive_file_nogui.py:1-104](), [apps/grlora_analyze.py:1-152]()

---

