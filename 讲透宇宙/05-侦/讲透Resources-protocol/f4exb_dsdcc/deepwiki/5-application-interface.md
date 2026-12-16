<!-- source: DeepWiki mcp.deepwiki.com · repo f4exb/dsdcc · page 5 Application Interface · fetched 2026-11-16 -->

# Application Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsd_decoder.h](dsd_decoder.h)
- [dsd_main.cpp](dsd_main.cpp)
- [dsd_opts.cpp](dsd_opts.cpp)
- [dsd_opts.h](dsd_opts.h)

</details>



This document describes how to use dsdcc for digital radio signal decoding, covering both the command-line tool interface and the programmatic library API. The dsdcc system provides two primary interfaces: the `dsdccx` executable for standalone operation and the `libdsdcc` library for integration into other applications.

For detailed command-line usage and options, see [Command-Line Tool (dsdccx)](#5.1). For programmatic integration examples and API reference, see [Library Integration](#5.2).

## Interface Architecture

The dsdcc application interface is built around a layered architecture that separates the core decoding engine from the user interfaces:

```mermaid
graph TB
    subgraph "Application Interfaces"
        CLI["dsdccx Command-Line Tool<br/>dsd_main.cpp"]
        API["Library API<br/>DSDDecoder Class"]
    end
    
    subgraph "Core Library (libdsdcc)"
        DECODER["DSDDecoder<br/>Central Processing Engine"]
        OPTS["DSDOpts<br/>Configuration Management"]
        STATE["DSDState<br/>Runtime State"]
    end
    
    subgraph "Input/Output Systems"
        AUDIO_IN["Audio Input<br/>Raw S16LE Samples"]
        AUDIO_OUT["Audio Output<br/>Decoded PCM Audio"]
        LOGGING["Logging System<br/>DSDLogger"]
        STATUS["Status Output<br/>Frame Information"]
    end
    
    subgraph "External Dependencies"
        MBELIB["mbelib<br/>Voice Codec"]
        SERIALDV["SerialDV<br/>Hardware AMBE"]
    end
    
    CLI --> DECODER
    API --> DECODER
    CLI --> OPTS
    API --> OPTS
    
    DECODER --> AUDIO_IN
    DECODER --> AUDIO_OUT
    DECODER --> LOGGING
    DECODER --> STATUS
    DECODER --> STATE
    
    DECODER -.-> MBELIB
    DECODER -.-> SERIALDV
```

Sources: [dsd_main.cpp:1-631](), [dsd_decoder.h:17-341](), [dsd_opts.h:17-63]()

## Core API Components

The primary interface to dsdcc functionality is through the `DSDDecoder` class, which provides a unified API for all digital radio protocols:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `DSDDecoder` | Main processing engine | `run()`, `getAudio1()`, `resetAudio1()` |
| `DSDOpts` | Configuration management | Constructor sets defaults |
| Audio Processing | Voice output handling | `getAudio1()`, `getAudio2()`, `resetAudio1()` |
| Protocol Decoders | Format-specific processing | `getDMRDecoder()`, `getDStarDecoder()` |
| Status Reporting | Runtime information | `getSyncType()`, `getFrameTypeText()` |

Sources: [dsd_decoder.h:38-273](), [dsd_opts.h:25-59]()

## Basic Usage Patterns

### Command-Line Tool Operation

The `dsdccx` executable provides a complete digital radio decoding solution:

```mermaid
flowchart LR
    INPUT["Audio Input<br/>File or stdin"]
    DSDCCX["dsdccx Process<br/>Command-line Options"]
    OUTPUT["Audio Output<br/>File or stdout"]
    STATUS["Status Information<br/>stderr/log files"]
    
    INPUT --> DSDCCX
    DSDCCX --> OUTPUT
    DSDCCX --> STATUS
    
    subgraph "Internal Processing"
        SAMPLE["Sample Processing<br/>dsdDecoder.run()"]
        DECODE["Protocol Decoding<br/>Auto-detection"]
        AUDIO["Audio Generation<br/>MBE/AMBE decode"]
    end
    
    DSDCCX --> SAMPLE
    SAMPLE --> DECODE
    DECODE --> AUDIO
```

Sources: [dsd_main.cpp:167-631](), [dsd_main.cpp:85-159]()

### Library Integration Pattern

Applications can integrate `libdsdcc` by creating a `DSDDecoder` instance and feeding it audio samples:

```mermaid
sequenceDiagram
    participant APP as "Host Application"
    participant DEC as "DSDDecoder"
    participant MBE as "MBE Decoder"
    participant OUT as "Audio Output"
    
    APP->>DEC: "new DSDDecoder()"
    APP->>DEC: "setDecodeMode()"
    APP->>DEC: "setAudioGain()"
    
    loop "For each audio sample"
        APP->>DEC: "run(sample)"
        DEC->>MBE: "Process voice frames"
        DEC->>APP: "getAudio1(nbSamples)"
        APP->>OUT: "Write audio data"
        APP->>DEC: "resetAudio1()"
    end
```

Sources: [dsd_main.cpp:485](), [dsd_main.cpp:529-550](), [dsd_decoder.h:187-205]()

## Configuration and Control

The dsdcc interfaces support extensive configuration through the `DSDOpts` class and `DSDDecoder` methods:

### Decode Mode Configuration

| Mode | Description | API Method |
|------|-------------|------------|
| Auto-detect | Automatic protocol detection | `setDecodeMode(DSDDecodeAuto, true)` |
| DMR | DMR/MOTOTRBO only | `setDecodeMode(DSDDecodeDMR, true)` |
| D-Star | D-Star protocol only | `setDecodeMode(DSDDecodeDStar, true)` |
| NXDN | NXDN 48/96 protocols | `setDecodeMode(DSDDecodeNXDN48/96, true)` |
| YSF | Yaesu System Fusion | `setDecodeMode(DSDDecodeYSF, true)` |
| dPMR | Digital PMR | `setDecodeMode(DSDDecodeDPMR, true)` |

Sources: [dsd_main.cpp:315-355](), [dsd_decoder.h:49-62]()

### Audio Processing Options

The audio subsystem provides multiple output methods and processing options:

```mermaid
graph TB
    subgraph "Audio Processing Chain"
        VOICE["Voice Frames<br/>MBE/AMBE Data"]
        MBELIB_DEC["mbelib Decoder<br/>Software Processing"]
        SERIALDV_DEC["SerialDV Decoder<br/>Hardware AMBE3000"]
        UPSAMPLE["Upsampling Engine<br/>8kHz to 48kHz"]
        OUTPUT["PCM Audio Output<br/>S16LE Format"]
    end
    
    VOICE --> MBELIB_DEC
    VOICE --> SERIALDV_DEC
    MBELIB_DEC --> UPSAMPLE
    SERIALDV_DEC --> UPSAMPLE
    UPSAMPLE --> OUTPUT
    
    subgraph "Configuration Options"
        GAIN["Audio Gain<br/>setAudioGain()"]
        UPSAMP_FACTOR["Upsampling Factor<br/>setUpsampling()"]
        HP_FILTER["High-pass Filter<br/>useHPMbelib()"]
    end
    
    GAIN --> MBELIB_DEC
    UPSAMP_FACTOR --> UPSAMPLE
    HP_FILTER --> MBELIB_DEC
```

Sources: [dsd_main.cpp:487-523](), [dsd_decoder.h:249-272](), [dsd_main.cpp:283-288]()

## Status and Monitoring

Both interfaces provide comprehensive status information about the decoding process:

### Runtime Status Information

| Information Type | API Access | Description |
|------------------|------------|-------------|
| Sync Status | `getSyncType()` | Current synchronization state |
| Frame Type | `getFrameTypeText()` | Decoded frame type string |
| Audio Levels | `getInLevel()` | Input signal level |
| Symbol Quality | `getSymbolSyncQuality()` | Symbol timing quality |
| Voice Activity | `getVoice1On()`, `getVoice2On()` | Voice channel status |
| Protocol Info | `getDMRDecoder()`, etc. | Protocol-specific decoders |

Sources: [dsd_decoder.h:214-238](), [dsd_main.cpp:601-602]()

The application interfaces provide flexible access to dsdcc's digital radio decoding capabilities, supporting both simple command-line usage and complex programmatic integration scenarios.

---

