<!-- source: DeepWiki mcp.deepwiki.com · repo f4exb/dsdcc · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dsd_decoder.cpp](dsd_decoder.cpp)
- [dsd_decoder.h](dsd_decoder.h)
- [dsd_state.cpp](dsd_state.cpp)
- [dsd_state.h](dsd_state.h)

</details>



## Purpose and Scope

This document details the central orchestration layer of the dsdcc system, focusing on the `DSDDecoder` class that coordinates all digital signal decoding operations. The `DSDDecoder` serves as the main entry point and state machine controller that manages the entire decoding pipeline from raw audio samples to protocol-specific processing.

For information about signal processing details, see [Signal Processing Pipeline](#2.1). For protocol-specific decoding implementations, see [Digital Radio Protocols](#3).

## Central DSDDecoder Class

The `DSDDecoder` class in [dsd_decoder.h:38-337]() is the core orchestrator that implements a finite state machine to coordinate all decoding operations. It maintains instances of all protocol decoders and manages the overall system state.

### Key Responsibilities

| Component | Purpose | Code Location |
|-----------|---------|---------------|
| **State Machine** | Controls decoding flow through FSM states | [dsd_decoder.cpp:361-422]() |
| **Sync Detection** | Identifies frame sync patterns for different protocols | [dsd_decoder.cpp:600-1131]() |
| **Protocol Routing** | Dispatches processing to appropriate protocol decoder | [dsd_decoder.cpp:426-598]() |
| **Audio Management** | Coordinates MBE voice decoding for output | [dsd_decoder.h:314-316]() |
| **Configuration** | Manages decode modes, data rates, and options | [dsd_decoder.cpp:111-220]() |

```mermaid
graph TB
    subgraph "DSDDecoder Core"
        FSM["DSDFSMState m_fsmState<br/>State Machine Controller"]
        SYNC["getFrameSync()<br/>Sync Pattern Detection"]
        INIT["processFrameInit()<br/>Protocol Dispatcher"]
        RUN["run(short sample)<br/>Main Processing Loop"]
    end
    
    subgraph "Protocol Decoders"
        DMR["DSDDMR m_dsdDMR"]
        NXDN["DSDNXDN m_dsdNXDN"]
        DSTAR["DSDDstar m_dsdDstar"]
        YSF["DSDYSF m_dsdYSF"]
        DPMR["DSDdPMR m_dsdDPMR"]
    end
    
    subgraph "Support Systems"
        SYMBOL["DSDSymbol m_dsdSymbol<br/>Sample Processing"]
        STATE["DSDState m_state<br/>System State"]
        LOGGER["DSDLogger m_dsdLogger<br/>Logging System"]
        MBE1["DSDMBEDecoder m_mbeDecoder1"]
        MBE2["DSDMBEDecoder m_mbeDecoder2"]
    end
    
    RUN --> FSM
    FSM --> SYNC
    SYNC --> INIT
    INIT --> DMR
    INIT --> NXDN
    INIT --> DSTAR
    INIT --> YSF
    INIT --> DPMR
    
    RUN --> SYMBOL
    FSM --> STATE
    FSM --> LOGGER
    INIT --> MBE1
    INIT --> MBE2
```

**Sources:** [dsd_decoder.h:38-337](), [dsd_decoder.cpp:28-50]()

## Finite State Machine Architecture

The decoder implements a comprehensive FSM with states defined in the `DSDFSMState` enumeration [dsd_decoder.h:79-101](). The main processing loop in `run()` [dsd_decoder.cpp:335-424]() orchestrates state transitions based on sync detection and protocol-specific processing requirements.

### State Machine Flow

```mermaid
stateDiagram-v2
    [*] --> DSDLookForSync : "Initial State"
    
    DSDLookForSync --> DSDLookForSync : "getFrameSync() returns -2<br/>(still searching)"
    DSDLookForSync --> DSDLookForSync : "getFrameSync() returns -1<br/>(invalid sync, reset)"
    DSDLookForSync --> DSDSyncFound : "getFrameSync() returns >=0<br/>(valid sync found)"
    
    DSDSyncFound --> DSDprocessDMRvoice : "DMR Voice Sync<br/>processFrameInit()"
    DSDSyncFound --> DSDprocessDMRdata : "DMR Data Sync"
    DSDSyncFound --> DSDprocessDMRvoiceMS : "DMR Voice MS Sync"
    DSDSyncFound --> DSDprocessDMRdataMS : "DMR Data MS Sync"
    DSDSyncFound --> DSDprocessDSTAR : "D-Star Voice Sync"
    DSDSyncFound --> DSDprocessDSTAR_HD : "D-Star Header Sync"
    DSDSyncFound --> DSDprocessNXDN : "NXDN Sync"
    DSDSyncFound --> DSDprocessDPMR : "dPMR Sync"
    DSDSyncFound --> DSDprocessYSF : "YSF Sync"
    
    DSDprocessDMRvoice --> DSDprocessDMRvoice : "Continue Processing"
    DSDprocessDMRdata --> DSDprocessDMRdata : "Continue Processing"
    DSDprocessDMRvoiceMS --> DSDprocessDMRvoiceMS : "Continue Processing"
    DSDprocessDMRdataMS --> DSDprocessDMRdataMS : "Continue Processing"
    DSDprocessDSTAR --> DSDprocessDSTAR : "Continue Processing"
    DSDprocessDSTAR_HD --> DSDprocessDSTAR_HD : "Continue Processing"
    DSDprocessNXDN --> DSDprocessNXDN : "Continue Processing"
    DSDprocessDPMR --> DSDprocessDPMR : "Continue Processing"
    DSDprocessYSF --> DSDprocessYSF : "Continue Processing"
    
    DSDprocessDMRvoice --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessDMRdata --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessDMRvoiceMS --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessDMRdataMS --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessDSTAR --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessDSTAR_HD --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessNXDN --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessDPMR --> DSDLookForSync : "Frame Complete/Timeout"
    DSDprocessYSF --> DSDLookForSync : "Frame Complete/Timeout"
```

**Sources:** [dsd_decoder.cpp:361-422](), [dsd_decoder.h:79-101]()

### Sync Detection Process

The `getFrameSync()` method [dsd_decoder.cpp:600-1131]() implements a comprehensive sync pattern matching system that identifies different digital radio protocols:

| Sync Type | Code Reference | Protocol |
|-----------|----------------|----------|
| `DSDSyncDMRDataP/MS` | [dsd_decoder.cpp:773-813]() | DMR Data Frames |
| `DSDSyncDMRVoiceP/MS` | [dsd_decoder.cpp:815-855]() | DMR Voice Frames |
| `DSDSyncDStarP/N` | [dsd_decoder.cpp:1044-1075]() | D-Star Voice |
| `DSDSyncDStarHeaderP/N` | [dsd_decoder.cpp:1076-1107]() | D-Star Headers |
| `DSDSyncNXDNP/N` | [dsd_decoder.cpp:896-1021]() | NXDN Protocol |
| `DSDSyncDPMR` | [dsd_decoder.cpp:1025-1040]() | dPMR Protocol |
| `DSDSyncYSF` | [dsd_decoder.cpp:754-769]() | YSF Protocol |

**Sources:** [dsd_decoder.cpp:600-1131](), [dsd_decoder.h:103-131]()

## State Management System

The `DSDState` class [dsd_state.h:30-71]() maintains the runtime state of the decoder, including current frame information, protocol-specific data, and processing buffers.

### State Components

```mermaid
graph TB
    subgraph "DSDState Members"
        FRAME["Frame State<br/>ftype[16], fsubtype[16]<br/>symbolcnt, carrier"]
        PROTOCOL["Protocol Data<br/>lasttg, lastsrc, nac<br/>currentslot"]
        BUFFERS["Processing Buffers<br/>maxbuf[1024], minbuf[1024]<br/>output_buffer"]
        CRYPTO["Encryption Info<br/>algid[9], keyid[17]<br/>p25kid"]
        DISPLAY["Display Data<br/>slot0light[27], slot1light[27]"]
    end
    
    subgraph "DSDDecoder State Control"
        RESET["resetFrameSync()<br/>State Reset"]
        NOCARRIER["noCarrier()<br/>Idle State"]
        FORMAT["formatStatusText()<br/>Status Display"]
    end
    
    RESET --> FRAME
    RESET --> PROTOCOL
    NOCARRIER --> FRAME
    NOCARRIER --> PROTOCOL
    NOCARRIER --> DISPLAY
    FORMAT --> DISPLAY
    FORMAT --> PROTOCOL
```

**Sources:** [dsd_state.h:30-71](), [dsd_decoder.cpp:1133-1210]()

## Configuration and Control Interface

The `DSDDecoder` provides comprehensive configuration through methods that control decoding behavior, audio processing, and protocol selection:

### Decode Mode Configuration

The `setDecodeMode()` method [dsd_decoder.cpp:111-220]() enables/disables specific protocol decoders and automatically configures appropriate data rates:

| Mode | Data Rate | Enabled Protocols |
|------|-----------|-------------------|
| `DSDDecodeAuto` | Variable | All protocols based on detected rate |
| `DSDDecodeDMR` | 4800 baud | DMR/MOTOTRBO |
| `DSDDecodeNXDN48` | 2400 baud | NXDN 2400 baud |
| `DSDDecodeNXDN96` | 4800 baud | NXDN 4800 baud |
| `DSDDecodeDPMR` | 2400 baud | dPMR Tier 1/2 |
| `DSDDecodeYSF` | 4800 baud | Yaesu System Fusion |

### Audio and Processing Control

| Configuration Method | Purpose | Code Reference |
|---------------------|---------|----------------|
| `setAudioGain()` | Configure MBE decoder gain | [dsd_decoder.cpp:222-250]() |
| `setUpsampling()` | Set audio upsampling factor | [dsd_decoder.cpp:265-278]() |
| `setStereo()` | Enable stereo audio output | [dsd_decoder.cpp:280-284]() |
| `setTDMAStereo()` | Configure TDMA slot stereo separation | [dsd_decoder.cpp:1198-1210]() |
| `enableCosineFiltering()` | Enable/disable filtering | [dsd_decoder.cpp:292-296]() |

**Sources:** [dsd_decoder.cpp:111-333](), [dsd_decoder.h:241-261]()

## Integration Architecture

The `DSDDecoder` integrates with the broader system through well-defined interfaces:

```mermaid
graph TB
    subgraph "External Interface"
        APP["Application Layer<br/>dsdccx main()"]
        SAMPLES["Audio Samples<br/>short sample"]
        CONFIG["Configuration<br/>Command Line Options"]
    end
    
    subgraph "DSDDecoder Core"
        RUN["run(short sample)<br/>Main Entry Point"]
        GETTERS["Status Getters<br/>getSyncType(), getFrameTypeText()"]
        AUDIO_OUT["Audio Output<br/>getAudio1(), getAudio2()<br/>getMbeDVFrame1/2()"]
    end
    
    subgraph "Internal Components"
        SYMBOL_PROC["DSDSymbol<br/>Symbol Processing"]
        PROTOCOL_DEC["Protocol Decoders<br/>DMR, NXDN, D-Star, etc"]
        MBE_DEC["MBE Decoders<br/>Voice Processing"]
    end
    
    APP --> CONFIG
    APP --> SAMPLES
    CONFIG --> RUN
    SAMPLES --> RUN
    RUN --> GETTERS
    RUN --> AUDIO_OUT
    
    RUN --> SYMBOL_PROC
    RUN --> PROTOCOL_DEC
    RUN --> MBE_DEC
    
    GETTERS --> APP
    AUDIO_OUT --> APP
```

**Sources:** [dsd_decoder.h:155-273](), [dsd_decoder.cpp:335-424]()

---

