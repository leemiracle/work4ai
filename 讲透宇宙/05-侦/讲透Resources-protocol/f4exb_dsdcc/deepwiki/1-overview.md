<!-- source: DeepWiki mcp.deepwiki.com · repo f4exb/dsdcc · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [debian/manpage.xml.ex](debian/manpage.xml.ex)
- [debian/watch.ex](debian/watch.ex)
- [dsd_decoder.cpp](dsd_decoder.cpp)
- [dsd_main.cpp](dsd_main.cpp)
- [dsd_opts.cpp](dsd_opts.cpp)
- [dsd_opts.h](dsd_opts.h)
- [messagefile.md](messagefile.md)

</details>



## Purpose and Scope

DSDcc is a C++ library and command-line tool for decoding digital radio signals. It provides a complete rewrite of the original DSD (Digital Speech Decoder) project with a focus on modular design and library integration. The system can decode multiple digital radio protocols including DMR/MOTOTRBO, D-Star, dPMR, YSF (Yaesu System Fusion), and NXDN.

This document covers the high-level architecture and core components of the dsdcc system. For details about specific protocols, see [Digital Radio Protocols](#3). For information about using the command-line tool, see [Command-Line Tool (dsdccx)](#5.1). For library integration guidance, see [Library Integration](#5.2).

## System Architecture

The dsdcc system follows a layered architecture with the `DSDDecoder` class serving as the central orchestrator. The system processes raw audio samples through a pipeline that includes synchronization, protocol detection, frame decoding, and audio output.

```mermaid
graph TB
    subgraph "Application Layer"
        dsdccx["dsdccx Executable"]
        CLI["Command Line Interface<br/>File I/O, Options"]
    end
    
    subgraph "Core Library (libdsdcc)"
        DSDDecoder["DSDDecoder<br/>Central Orchestrator"]
        DSDSymbol["DSDSymbol<br/>Sample Processing"]
        DSDState["DSDState<br/>Runtime State"]
        DSDOpts["DSDOpts<br/>Configuration"]
        DSDLogger["DSDLogger<br/>Logging System"]
    end
    
    subgraph "Protocol Decoders"
        DSDDMR["DSDDMR<br/>DMR Protocol"]
        DSDNXDN["DSDNXDN<br/>NXDN Protocol"]
        DSDdPMR["DSDdPMR<br/>dPMR Protocol"]
        DSDDstar["DSDDstar<br/>D-Star Protocol"]
        DSDYSF["DSDYSF<br/>YSF Protocol"]
    end
    
    subgraph "Signal Processing"
        DSDFilters["DSDFilters<br/>Digital Filters"]
        DSDSync["DSDSync<br/>Sync Detection"]
        Viterbi["Viterbi Decoders<br/>Error Correction"]
    end
    
    subgraph "Audio Output"
        DSDMBEDecoder["DSDMBEDecoder<br/>Voice Decoder"]
        DSDUpsampler["DSDUpsampler<br/>Audio Processing"]
    end
    
    dsdccx --> CLI
    CLI --> DSDDecoder
    DSDDecoder --> DSDSymbol
    DSDDecoder --> DSDState
    DSDDecoder --> DSDOpts
    DSDDecoder --> DSDLogger
    
    DSDDecoder --> DSDDMR
    DSDDecoder --> DSDNXDN
    DSDDecoder --> DSDdPMR
    DSDDecoder --> DSDDstar
    DSDDecoder --> DSDYSF
    
    DSDSymbol --> DSDFilters
    DSDSymbol --> DSDSync
    
    DSDDMR --> Viterbi
    DSDNXDN --> Viterbi
    DSDdPMR --> Viterbi
    DSDDstar --> Viterbi
    DSDYSF --> Viterbi
    
    DSDDecoder --> DSDMBEDecoder
    DSDMBEDecoder --> DSDUpsampler
```

Sources: [dsd_decoder.cpp:28-54](), [dsd_main.cpp:174-175](), [Readme.md:88-99]()

## Core Components

### DSDDecoder Class

The `DSDDecoder` class is the central component that orchestrates the entire decoding process. It implements a finite state machine that transitions between different processing states based on detected synchronization patterns.

```mermaid
stateDiagram-v2
    [*] --> DSDLookForSync
    
    DSDLookForSync --> DSDSyncFound : "Sync Pattern Detected"
    DSDSyncFound --> DSDprocessDMRvoice : "DMR Voice Sync"
    DSDSyncFound --> DSDprocessDMRdata : "DMR Data Sync"
    DSDSyncFound --> DSDprocessDSTAR : "D-Star Sync"
    DSDSyncFound --> DSDprocessNXDN : "NXDN Sync"
    DSDSyncFound --> DSDprocessDPMR : "dPMR Sync"
    DSDSyncFound --> DSDprocessYSF : "YSF Sync"
    
    DSDprocessDMRvoice --> DSDLookForSync : "Frame Complete"
    DSDprocessDMRdata --> DSDLookForSync : "Frame Complete"
    DSDprocessDSTAR --> DSDLookForSync : "Frame Complete"
    DSDprocessNXDN --> DSDLookForSync : "Frame Complete"
    DSDprocessDPMR --> DSDLookForSync : "Frame Complete"
    DSDprocessYSF --> DSDLookForSync : "Frame Complete"
    
    DSDLookForSync --> DSDLookForSync : "Continue Searching"
```

The decoder maintains key state information including current FSM state, synchronization type, data rate, and signal format. Key methods include:

- `run(short sample)` - Main processing method that accepts new samples
- `getFrameSync()` - Detects and identifies sync patterns for different protocols
- `processFrameInit()` - Initializes protocol-specific processing based on detected sync
- `resetFrameSync()` - Resets the sync detection engine

Sources: [dsd_decoder.cpp:28-50](), [dsd_decoder.cpp:335-424](), [dsd_decoder.cpp:600-631]()

### Signal Processing Pipeline

The signal processing begins with the `DSDSymbol` class, which converts raw audio samples into digital symbols through filtering, synchronization, and digitization.

```mermaid
flowchart LR
    RawSamples["Raw Audio Samples<br/>S16LE @ 48kS/s"] --> DSDSymbol["DSDSymbol::pushSample()"]
    DSDSymbol --> Filtering["Digital Filtering<br/>DSDFilters"]
    Filtering --> Sync["Symbol Synchronization<br/>PLL & Zero Crossing"]
    Sync --> Digitize["Symbol Digitization<br/>FSK Demodulation"]
    Digitize --> DSDDecoder["DSDDecoder::run()"]
    DSDDecoder --> ProtocolDecode["Protocol-Specific<br/>Frame Processing"]
    ProtocolDecode --> VoiceFrames["Voice Frames<br/>MBE/AMBE Data"]
    ProtocolDecode --> ControlData["Control Data<br/>IDs, Status, GPS"]
    VoiceFrames --> DSDMBEDecoder["DSDMBEDecoder"]
    DSDMBEDecoder --> AudioOutput["PCM Audio Output<br/>8kS/s or 48kS/s"]
```

The `DSDSymbol` class processes samples at different rates based on the configured data rate:
- 2400 baud: 20 samples per symbol
- 4800 baud: 10 samples per symbol  
- 9600 baud: 5 samples per symbol

Sources: [dsd_decoder.cpp:310-333](), [dsd_decoder.cpp:359-423]()

## Protocol Support

DSDcc supports multiple digital radio protocols through dedicated decoder classes. Each protocol decoder inherits common functionality while implementing protocol-specific frame processing logic.

| Protocol | Class | Data Rate | Description |
|----------|-------|-----------|-------------|
| DMR/MOTOTRBO | `DSDDMR` | 4800 baud | ETSI two-slot TDMA standard |
| D-Star | `DSDDstar` | 4800 baud | Icom digital voice standard |
| dPMR | `DSDdPMR` | 2400 baud | ETSI narrowband FDMA standard |
| YSF | `DSDYSF` | 4800 baud | Yaesu System Fusion |
| NXDN | `DSDNXDN` | 2400/4800 baud | NXDN48/NXDN96 protocols |

The protocol selection is controlled through the `DSDOpts` configuration object, which contains frame type enable flags such as `frame_dmr`, `frame_dstar`, `frame_dpmr`, etc.

Sources: [dsd_decoder.cpp:129-173](), [dsd_opts.h:45-53](), [Readme.md:34-38]()

## Audio Processing

Audio output is handled by the `DSDMBEDecoder` class, which processes MBE (Multi-Band Excitation) voice frames into PCM audio. The system supports multiple output configurations:

- **mbelib Integration**: Software-based voice decoding using the mbelib library
- **SerialDV Support**: Hardware-based decoding using DVSI AMBE3000 devices (e.g., ThumbDV)
- **Raw MBE Output**: Export of raw MBE frames for external processing

The `DSDUpsampler` class provides optional upsampling from the native 8kS/s rate to 48kS/s for compatibility with audio systems that require higher sample rates.

Sources: [dsd_main.cpp:439-450](), [dsd_decoder.cpp:222-250](), [Readme.md:23-26]()

## Integration Points

### Library Interface

The libdsdcc library is designed for integration into larger applications through a push-based sample processing model. Key integration points include:

- **Sample Input**: `DSDDecoder::run(short sample)` method accepts S16LE samples at 48kS/s
- **Audio Output**: `getAudio1()` and `getAudio2()` methods provide decoded audio buffers
- **Status Information**: `formatStatusText()` provides protocol-specific status information
- **Configuration**: `DSDOpts` object controls decoder behavior and protocol selection

### Command-Line Tool

The `dsdccx` executable provides a file-based interface for integration with shell commands and scripts. It supports:

- Input from files, stdin, or named pipes
- Output to files, stdout, or named pipes  
- Configurable protocol selection and decoder options
- Status message logging to files for monitoring and analysis

Sources: [dsd_main.cpp:167-631](), [Readme.md:104-123]()

---

