<!-- source: DeepWiki mcp.deepwiki.com · repo f4exb/dsdcc · page 3 Digital Radio Protocols · fetched 2026-11-16 -->

# Digital Radio Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dmr.cpp](dmr.cpp)
- [dmr.h](dmr.h)
- [dsd_decoder.cpp](dsd_decoder.cpp)
- [nxdn.cpp](nxdn.cpp)
- [nxdn.h](nxdn.h)
- [nxdnmessage.cpp](nxdnmessage.cpp)
- [nxdnmessage.h](nxdnmessage.h)

</details>



This page provides an overview of the digital radio protocols supported by dsdcc and their common characteristics. dsdcc implements decoders for five major digital radio standards, each with distinct frame structures, sync patterns, and voice encoding methods.

For detailed implementation specifics of individual protocols, see [DMR](#3.1), [NXDN](#3.2), [dPMR](#3.3), [D-Star](#3.4), and [YSF](#3.5). For information about the central orchestration logic, see [Core Architecture](#2).

## Supported Protocol Overview

dsdcc supports five primary digital radio protocols, each implemented as a dedicated processor class within the decoder architecture:

| Protocol | Class | Data Rate | Voice Codec | Primary Use |
|----------|-------|-----------|-------------|-------------|
| DMR | `DSDDMR` | 4800 baud | AMBE+2 | Trunked, Conventional |
| NXDN | `DSDNXDN` | 2400/4800 baud | AMBE+2 | Trunked, Conventional |
| dPMR | `DSDdPMR` | 2400 baud | AMBE+2 | PMR, Conventional |
| D-Star | `DSDDstar` | 4800 baud | AMBE | Amateur Radio |
| YSF | `DSDYSF` | 4800 baud | AMBE+/IMBE | Amateur Radio |

Sources: [dsd_decoder.cpp:111-220](), [dmr.h:56](), [nxdn.h:30]()

## Protocol Detection Architecture

The `DSDDecoder` class orchestrates protocol detection through a finite state machine that searches for sync patterns and initializes the appropriate protocol processor:

```mermaid
graph TD
    DSDLookForSync["DSDLookForSync<br/>State Machine Entry"]
    getFrameSync["getFrameSync()<br/>Pattern Matching"]
    SyncFound["DSDSyncFound<br/>Protocol Identified"]
    processFrameInit["processFrameInit()<br/>Protocol Initialization"]
    
    DMRProcessor["DSDDMR<br/>DMR Protocol"]
    NXDNProcessor["DSDNXDN<br/>NXDN Protocol"]
    DPMRProcessor["DSDdPMR<br/>dPMR Protocol"]
    DStarProcessor["DSDDstar<br/>D-Star Protocol"]
    YSFProcessor["DSDYSF<br/>YSF Protocol"]
    
    DSDLookForSync --> getFrameSync
    getFrameSync --> SyncFound
    SyncFound --> processFrameInit
    
    processFrameInit --> DMRProcessor
    processFrameInit --> NXDNProcessor
    processFrameInit --> DPMRProcessor
    processFrameInit --> DStarProcessor
    processFrameInit --> YSFProcessor
```

Sources: [dsd_decoder.cpp:361-424](), [dsd_decoder.cpp:600-631](), [dsd_decoder.cpp:426-598]()

## Sync Pattern Detection

Each protocol uses distinct sync patterns for frame identification. The `getFrameSync()` method implements pattern matching for all supported protocols:

```mermaid
graph LR
    SyncBuffer["m_dsdSymbol<br/>Symbol Buffer"]
    SyncEngine["DSDSync<br/>Pattern Matcher"]
    
    DMRSync["DMR Sync<br/>DSDSyncDMRDataBS<br/>DSDSyncDMRVoiceBS"]
    NXDNSync["NXDN Sync<br/>DSDSyncNXDNRDCHFull<br/>DSDSyncNXDNRDCHFSW"]
    DPMRSync["dPMR Sync<br/>DSDSyncDPMRFS1"]
    DStarSync["D-Star Sync<br/>DSDSyncDStar<br/>DSDSyncDStarHeader"]
    YSFSync["YSF Sync<br/>DSDSyncYSF"]
    
    SyncBuffer --> SyncEngine
    SyncEngine --> DMRSync
    SyncEngine --> NXDNSync
    SyncEngine --> DPMRSync
    SyncEngine --> DStarSync
    SyncEngine --> YSFSync
```

Sources: [dsd_decoder.cpp:638-1131](), [dsd_decoder.cpp:771-856](), [dsd_decoder.cpp:894-1041]()

## Common Frame Structure Elements

Despite protocol differences, all supported protocols share certain structural elements that enable unified processing:

### Voice Frame Processing
All protocols utilize similar AMBE voice processing through the `DSDMBEDecoder` class:

```mermaid
graph TD
    SymbolInput["Digital Symbols<br/>FSK Demodulated"]
    ProtocolDecoder["Protocol Decoder<br/>DSDDMR/DSDNXDN/etc"]
    MBEFrames["AMBE Frame Data<br/>ambe_fr[4][24]"]
    MBEDecoder["DSDMBEDecoder<br/>Voice Synthesis"]
    AudioOutput["PCM Audio Output"]
    
    SymbolInput --> ProtocolDecoder
    ProtocolDecoder --> MBEFrames
    MBEFrames --> MBEDecoder
    MBEDecoder --> AudioOutput
```

Sources: [dmr.cpp:724-749](), [nxdn.cpp:915-925](), [dsd_decoder.cpp:28-50]()

### Data Rate Configuration
The decoder adjusts symbol timing based on protocol requirements through `setDataRate()`:

| Data Rate | Samples/Symbol | Protocols |
|-----------|----------------|-----------|
| 2400 baud | 20 samples | NXDN48, dPMR |
| 4800 baud | 10 samples | DMR, NXDN96, D-Star, YSF |
| 9600 baud | 5 samples | ProVoice |

Sources: [dsd_decoder.cpp:314-333](), [dsd_decoder.cpp:184-210]()

## Protocol State Management

Each protocol implements its own state machine for frame processing, but follows common patterns:

### DMR TDMA Slot Management
DMR uniquely implements Time Division Multiple Access with dual slot processing:

```mermaid
stateDiagram-v2
    [*] --> DMRInit: "initVoice()/initData()"
    DMRInit --> ProcessSlot1: "m_slot = DSDDMRSlot1"
    DMRInit --> ProcessSlot2: "m_slot = DSDDMRSlot2"
    
    ProcessSlot1 --> SyncOrSkip: "processVoice()/processData()"
    ProcessSlot2 --> SyncOrSkip: "processVoice()/processData()"
    
    SyncOrSkip --> ProcessSlot1: "Slot alternation"
    SyncOrSkip --> ProcessSlot2: "Slot alternation"
    SyncOrSkip --> [*]: "Frame complete"
```

Sources: [dmr.cpp:305-440](), [dmr.h:69-75]()

### NXDN Frame Synchronization
NXDN implements frame sync tracking with drift correction:

```mermaid
stateDiagram-v2
    [*] --> NXDNFrame: "init()"
    NXDNFrame --> ProcessLICH: "LICH bits 0-7"
    ProcessLICH --> ProcessChannel: "Channel bits 8-181"
    ProcessChannel --> NXDNPostFrame: "Look for next sync"
    
    NXDNPostFrame --> FSWCheck: "processFSW()"
    FSWCheck --> NXDNFrame: "Sync found"
    FSWCheck --> NXDNSwallow: "Timing adjustment"
    FSWCheck --> [*]: "Sync lost"
    
    NXDNSwallow --> NXDNFrame: "Timing corrected"
```

Sources: [nxdn.cpp:299-318](), [nxdn.cpp:403-489]()

## Voice Encoding Characteristics

All protocols use variants of the AMBE (Advanced Multi-Band Excitation) voice codec with different rates and configurations:

| Protocol | MBE Rate | Frame Size | Interleaving |
|----------|----------|------------|-------------|
| DMR | 3600x2450 | 72 bits | `rW`, `rX`, `rY`, `rZ` arrays |
| NXDN | 3600x2450/7200x4400 | 36 symbols | Protocol-specific |
| dPMR | 3600x2450 | 72 bits | Similar to DMR |
| D-Star | 3600x2400 | 72 bits | FEC + Interleaving |
| YSF | Variable | Variable | FICH-dependent |

Sources: [dmr.cpp:65-100](), [nxdn.cpp:31-66](), [dsd_decoder.cpp:31-44]()

## Error Correction Integration

All protocols integrate with the dsdcc error correction subsystem through common interfaces:

```mermaid
graph LR
    RawBits["Raw Channel Bits"]
    Deinterleave["Protocol Deinterleaving"]
    ViterbiDecoder["Viterbi Decoder"]
    CRCCheck["CRC Validation"]
    DecodedData["Validated Data"]
    
    RawBits --> Deinterleave
    Deinterleave --> ViterbiDecoder
    ViterbiDecoder --> CRCCheck
    CRCCheck --> DecodedData
```

This common error correction pattern is implemented across all protocol decoders, with protocol-specific interleaving patterns and polynomial configurations. For detailed information about the error correction implementations, see [Error Correction and Forward Error Correction](#2.2).

Sources: [dmr.cpp:568-641](), [nxdn.cpp:594-708]()

---

