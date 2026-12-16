<!-- source: DeepWiki mcp.deepwiki.com · repo OISF/suricata · page 5 Application Layer Parsing · fetched 2026-11-19 -->

# Application Layer Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [configure.ac](configure.ac)
- [requirements.txt](requirements.txt)
- [rules/http-events.rules](rules/http-events.rules)
- [rules/smtp-events.rules](rules/smtp-events.rules)
- [rust/Cargo.lock.in](rust/Cargo.lock.in)
- [rust/Cargo.toml.in](rust/Cargo.toml.in)
- [rust/Makefile.am](rust/Makefile.am)
- [rust/src/applayer.rs](rust/src/applayer.rs)
- [rust/sys/src/sys.rs](rust/sys/src/sys.rs)
- [scripts/bundle.sh](scripts/bundle.sh)
- [src/app-layer-ftp.c](src/app-layer-ftp.c)
- [src/app-layer-ftp.h](src/app-layer-ftp.h)
- [src/app-layer-htp.c](src/app-layer-htp.c)
- [src/app-layer-htp.h](src/app-layer-htp.h)
- [src/app-layer-parser.c](src/app-layer-parser.c)
- [src/app-layer-parser.h](src/app-layer-parser.h)
- [src/app-layer-register.c](src/app-layer-register.c)
- [src/app-layer-register.h](src/app-layer-register.h)
- [src/app-layer-smtp.c](src/app-layer-smtp.c)
- [src/app-layer-smtp.h](src/app-layer-smtp.h)
- [src/bindgen.h](src/bindgen.h)
- [src/output-json-email-common.c](src/output-json-email-common.c)
- [src/output-json-ftp.c](src/output-json-ftp.c)
- [src/output-json-ftp.h](src/output-json-ftp.h)
- [src/output-tx.c](src/output-tx.c)

</details>



## Purpose and Scope

This document covers Suricata's application layer parser framework, which extracts protocol-specific information from reassembled TCP streams and UDP datagrams for deep packet inspection. The parser framework provides a common API for protocol dissection, transaction management, and integration with the detection engine.

For information about the detection engine's use of parsed data, see [Detection Engine](#4). For details on TCP stream reassembly that feeds into parsers, see [TCP Stream Reassembly](#3.4). For output and logging of parsed protocol data, see [Output and Logging System](#6).

## Framework Overview

The application layer parser framework sits between TCP stream reassembly and the detection engine. It accepts reassembled stream data as input and produces structured protocol information organized into "transactions" representing logical protocol units (e.g., HTTP request/response pairs, DNS queries/answers, SMTP commands/replies).

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `AppLayerParserCtx` | Global Context | Stores per-protocol parser configurations |
| `AppLayerParserState` | Per-Flow State | Tracks parsing state for each flow |
| `AppLayerParserThreadCtx` | Per-Thread Context | Thread-local parser storage |
| `StreamSlice` | Input Structure | Encapsulates reassembled stream data |
| `AppLayerResult` | Return Value | Indicates parsing success/failure/incomplete |

**Parser Architecture Overview**

```mermaid
graph TB
    subgraph "Stream Reassembly Layer"
        TCPREASM["TCP Stream Reassembly<br/>StreamingBuffer"]
        UDPINPUT["UDP Packets"]
    end
    
    subgraph "Parser Framework Core"
        ALPARSER["AppLayerParserParse()<br/>src/app-layer-parser.c"]
        PARSERCTX["AppLayerParserCtx<br/>(global parser table)"]
        THREADCTX["AppLayerParserThreadCtx<br/>(thread-local storage)"]
    end
    
    subgraph "Protocol Detection"
        PROBE["Protocol Probing<br/>ProbeTS/ProbeTC callbacks"]
        PROTODET["AppLayerProtoDetectGetProto()"]
    end
    
    subgraph "Parser Implementations"
        HTTPPARSER["HTTP Parser<br/>HTPHandleRequestData()<br/>HTPHandleResponseData()"]
        SMTPPARSER["SMTP Parser<br/>SMTPParseRequest()<br/>SMTPParseResponse()"]
        FTPPARSER["FTP Parser<br/>FTPParseRequest()<br/>FTPParseResponse()"]
        RUSTPARSERS["Rust Parsers<br/>RustParser trait<br/>SMB, QUIC, SSH, DNP3"]
    end
    
    subgraph "Transaction Management"
        TXCREATE["Transaction Creation<br/>StateAlloc callback"]
        TXDATA["AppLayerTxData<br/>(per-tx metadata)"]
        TXPROGRESS["Progress Tracking<br/>StateGetProgress callback"]
    end
    
    subgraph "Detection Engine Interface"
        DETECTINSPECT["Transaction Inspection<br/>StateGetTx callback"]
        BUFFERS["Sticky Buffers<br/>(protocol-specific data)"]
    end
    
    TCPREASM --> ALPARSER
    UDPINPUT --> ALPARSER
    
    ALPARSER --> PROTODET
    PROTODET --> PROBE
    PROBE --> PARSERCTX
    
    PARSERCTX --> HTTPPARSER
    PARSERCTX --> SMTPPARSER
    PARSERCTX --> FTPPARSER
    PARSERCTX --> RUSTPARSERS
    
    HTTPPARSER --> TXCREATE
    SMTPPARSER --> TXCREATE
    FTPPARSER --> TXCREATE
    RUSTPARSERS --> TXCREATE
    
    TXCREATE --> TXDATA
    TXDATA --> TXPROGRESS
    TXPROGRESS --> DETECTINSPECT
    DETECTINSPECT --> BUFFERS
    
    THREADCTX -.thread-local data.-> HTTPPARSER
    THREADCTX -.thread-local data.-> SMTPPARSER
```

Sources: [src/app-layer-parser.c:1-854](), [src/app-layer-parser.h:1-466](), [rust/src/applayer.rs:1-464]()

## Parser Registration and Lifecycle

Parsers register themselves during Suricata initialization by calling registration functions that populate the global `AppLayerParserCtx` structure. Both C and Rust parsers use the same registration API, with Rust parsers using FFI bridges.

### Registration Flow

**Parser Registration Process**

```mermaid
flowchart TB
    START["Suricata Initialization"]
    
    subgraph "Protocol Detection Registration"
        PROTOREGC["C Parser:<br/>SCAppLayerRegisterProtocolDetection()"]
        PROTOREGR["Rust Parser:<br/>applayer_register_protocol_detection()"]
        PROTOSTORE["Store in AppLayerProtoDetect"]
    end
    
    subgraph "Parser Registration"
        PARSERREGC["C Parser:<br/>AppLayerParserRegisterParser()"]
        PARSERREGR["Rust Parser:<br/>AppLayerRegisterParser()"]
        CALLBACKS["Set Callbacks:<br/>- ParseTS/ParseTC<br/>- StateAlloc/StateFree<br/>- GetTxCount/GetTx<br/>- StateGetProgress"]
    end
    
    subgraph "Additional Registration"
        STATEFUNCS["AppLayerParserRegisterStateFuncs()"]
        TXFUNCS["AppLayerParserRegisterTxFreeFunc()"]
        GETFILES["AppLayerParserRegisterGetTxFilesFunc()"]
        LOGGER["SCAppLayerParserRegisterLogger()"]
    end
    
    subgraph "Global Context"
        PARSERCTX["alp_ctx.ctxs[ALPROTO][IPPROTO]<br/>AppLayerParserProtoCtx"]
        PROTOARRAY["Array indexed by:<br/>- Protocol (HTTP, SMTP, etc)<br/>- IP Protocol (TCP, UDP)"]
    end
    
    START --> PROTOREGC
    START --> PROTOREGR
    PROTOREGC --> PROTOSTORE
    PROTOREGR --> PROTOSTORE
    
    PROTOSTORE --> PARSERREGC
    PROTOSTORE --> PARSERREGR
    
    PARSERREGC --> CALLBACKS
    PARSERREGR --> CALLBACKS
    
    CALLBACKS --> STATEFUNCS
    STATEFUNCS --> TXFUNCS
    TXFUNCS --> GETFILES
    GETFILES --> LOGGER
    
    LOGGER --> PARSERCTX
    PARSERCTX --> PROTOARRAY
```

Sources: [src/app-layer-register.c:1-243](), [src/app-layer-parser.c:402-630](), [rust/src/applayer.rs:393-451]()

### Parser Callbacks

Each registered parser provides a set of callback functions stored in `AppLayerParserProtoCtx`:

| Callback | Type | Purpose |
|----------|------|---------|
| `ParseTS` / `ParseTC` | `ParseFn` | Parse data in ToServer/ToClient direction |
| `StateAlloc` | `StateAllocFn` | Allocate protocol state for new flow |
| `StateFree` | `StateFreeFn` | Free protocol state when flow ends |
| `StateGetTxCnt` | `StateGetTxCntFn` | Get count of transactions in state |
| `StateGetTx` | `StateGetTxFn` | Get transaction by ID |
| `StateTransactionFree` | `StateTxFreeFn` | Free individual transaction |
| `StateGetProgress` | `StateGetProgressFn` | Get parsing progress for transaction |
| `ProbeTS` / `ProbeTC` | `ProbeFn` | Probe for protocol during detection |
| `GetTxFiles` | `GetTxFilesFn` | Get file container for transaction |

Sources: [src/app-layer-parser.c:68-128](), [src/app-layer-register.h:29-73]()

### C vs Rust Parser Registration

**C Parser Example (HTTP):**
```c
// From app-layer-htp.c
void RegisterHTPParsers(void) {
    SCAppLayerRegisterParser(...);
    AppLayerParserRegisterStateFuncs(..., HTPStateAlloc, HTPStateFree);
    AppLayerParserRegisterParser(..., HTPHandleRequestData, STREAM_TOSERVER);
    AppLayerParserRegisterParser(..., HTPHandleResponseData, STREAM_TOCLIENT);
    // ... additional registrations
}
```

**Rust Parser Example (from Rust trait):**
```rust
// From rust/src/applayer.rs
pub struct RustParser {
    pub name: *const c_char,
    pub default_port: *const c_char,
    pub ipproto: u8,
    pub probe_ts: Option<ProbeFn>,
    pub probe_tc: Option<ProbeFn>,
    pub state_new: StateAllocFn,
    pub state_free: StateFreeFn,
    pub parse_ts: ParseFn,
    pub parse_tc: ParseFn,
    // ... more fields
}
```

Sources: [src/app-layer-htp.c:3673-3908](), [rust/src/applayer.rs:266-339]()

## Protocol Detection and Probing

Before parsing can begin, Suricata must identify which application protocol is being used. This occurs through probing functions that examine initial packet data.

**Protocol Detection Flow**

```mermaid
flowchart LR
    NEWFLOW["New Flow Detected"]
    STREAMDATA["Stream Data Available"]
    
    subgraph "Protocol Detection"
        GETPROTO["AppLayerProtoDetectGetProto()"]
        PROBETS["ProbeTS(data, len) → AppProto"]
        PROBETC["ProbeTC(data, len) → AppProto"]
        CHECKDEPTH["Check min_depth/max_depth"]
    end
    
    subgraph "Results"
        IDENTIFIED["Protocol Identified:<br/>ALPROTO_HTTP,<br/>ALPROTO_SMTP, etc"]
        FAILED["ALPROTO_FAILED<br/>(detection failed)"]
        UNKNOWN["ALPROTO_UNKNOWN<br/>(need more data)"]
    end
    
    subgraph "Parser Selection"
        SELECTPARSER["alp_ctx.ctxs[alproto][ipproto]"]
        ALLOCSTATE["StateAlloc() callback"]
        BEGINPARSING["Begin Parsing"]
    end
    
    NEWFLOW --> STREAMDATA
    STREAMDATA --> GETPROTO
    GETPROTO --> CHECKDEPTH
    CHECKDEPTH --> PROBETS
    CHECKDEPTH --> PROBETC
    
    PROBETS --> IDENTIFIED
    PROBETS --> FAILED
    PROBETS --> UNKNOWN
    PROBETC --> IDENTIFIED
    PROBETC --> FAILED
    PROBETC --> UNKNOWN
    
    IDENTIFIED --> SELECTPARSER
    SELECTPARSER --> ALLOCSTATE
    ALLOCSTATE --> BEGINPARSING
    
    UNKNOWN --> STREAMDATA
```

Sources: [src/app-layer-detect-proto.c](), [src/app-layer-parser.c:228-233]()

## Parsing Data Flow

Once a protocol is detected, the parser receives reassembled stream data through `StreamSlice` structures. The parser processes this data incrementally, creating and updating transactions as protocol messages are decoded.

**Data Parsing Pipeline**

```mermaid
flowchart TB
    subgraph "Input Layer"
        REASSEMBLY["TCP Stream Reassembly<br/>StreamingBuffer"]
        STREAMSLICE["StreamSlice {<br/>  input: *u8<br/>  input_len: u32<br/>  flags: u8<br/>  offset: u64<br/>}"]
    end
    
    subgraph "Parser Invocation"
        PARSERTS["ParseTS Callback<br/>(ToServer direction)"]
        PARSERTC["ParseTC Callback<br/>(ToClient direction)"]
        PSTATE["AppLayerParserState<br/>(per-flow state)"]
        ALSTATE["Protocol State<br/>(HtpState, SMTPState, etc)"]
    end
    
    subgraph "Parser Logic"
        GETLINE["Extract Lines/Messages"]
        PARSEHEADERS["Parse Headers/Commands"]
        PARSEBODY["Parse Body/Payload"]
        CREATETX["Create/Update Transaction"]
    end
    
    subgraph "Transaction Data"
        TX["Protocol Transaction<br/>(HtpTxUserData, SMTPTransaction, etc)"]
        TXDATA["AppLayerTxData {<br/>  detect_progress_ts: u8<br/>  detect_progress_tc: u8<br/>  events: *Events<br/>  files_opened: u32<br/>  flags: u8<br/>}"]
        FILECONTAINER["FileContainer<br/>(extracted files)"]
    end
    
    subgraph "Parser Result"
        OK["APP_LAYER_OK<br/>(all data consumed)"]
        INCOMPLETE["APP_LAYER_INCOMPLETE<br/>(need more data)"]
        ERROR["APP_LAYER_ERROR<br/>(unrecoverable error)"]
    end
    
    REASSEMBLY --> STREAMSLICE
    STREAMSLICE --> PARSERTS
    STREAMSLICE --> PARSERTC
    
    PARSERTS --> PSTATE
    PARSERTC --> PSTATE
    PSTATE --> ALSTATE
    
    ALSTATE --> GETLINE
    GETLINE --> PARSEHEADERS
    PARSEHEADERS --> PARSEBODY
    PARSEBODY --> CREATETX
    
    CREATETX --> TX
    TX --> TXDATA
    TX --> FILECONTAINER
    
    CREATETX --> OK
    CREATETX --> INCOMPLETE
    CREATETX --> ERROR
```

Sources: [src/app-layer-parser.c:918-1161](), [src/app-layer-parser.h:125-148](), [rust/src/applayer.rs:50-98]()

### StreamSlice Structure

The `StreamSlice` structure encapsulates reassembled stream data passed to parsers:

| Field | Type | Purpose |
|-------|------|---------|
| `input` | `const uint8_t*` | Pointer to reassembled data |
| `input_len` | `uint32_t` | Length of data in bytes |
| `flags` | `uint8_t` | Stream flags (EOF, GAP, etc) |
| `offset` | `uint64_t` | Offset in stream |

Parsers return `AppLayerResult` with three possible statuses:

| Result | Meaning |
|--------|---------|
| `APP_LAYER_OK` | Successfully parsed all input data |
| `APP_LAYER_INCOMPLETE(consumed, needed)` | Need more data; consumed N bytes, need M more |
| `APP_LAYER_ERROR` | Unrecoverable parsing error |

Sources: [src/app-layer-parser.h:131-137](), [rust/src/applayer.rs:214-262]()

## Transaction Management

Transactions represent logical protocol units (request/response pairs, query/answer pairs, commands/replies). Each transaction has associated metadata tracked in `AppLayerTxData` and is identified by a unique transaction ID within the flow.

**Transaction Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> TxCreated: Parser creates transaction
    
    state TxCreated {
        [*] --> InitializeTxData
        InitializeTxData --> SetDirection: Mark ToServer/ToClient
        SetDirection --> [*]
    }
    
    TxCreated --> ParsingRequest: ParseTS receives data
    
    state ParsingRequest {
        [*] --> ParseHeaders
        ParseHeaders --> ParseBody
        ParseBody --> UpdateProgress: Set detect_progress_ts
        UpdateProgress --> [*]
    }
    
    ParsingRequest --> RequestComplete: Request fully parsed
    
    RequestComplete --> ParsingResponse: ParseTC receives data
    
    state ParsingResponse {
        [*] --> ParseStatusLine
        ParseStatusLine --> ParseRespHeaders
        ParseRespHeaders --> ParseRespBody
        ParseRespBody --> UpdateProgressTC: Set detect_progress_tc
        UpdateProgressTC --> [*]
    }
    
    ParsingResponse --> ResponseComplete: Response fully parsed
    
    ResponseComplete --> DetectionInspect: Detection engine inspects
    
    state DetectionInspect {
        [*] --> InspectTS: Check ToServer rules
        InspectTS --> InspectTC: Check ToClient rules
        InspectTC --> MarkInspected: Set APP_LAYER_TX_INSPECTED flags
        MarkInspected --> [*]
    }
    
    DetectionInspect --> Logging: Output loggers run
    
    state Logging {
        [*] --> CheckLogged: Check txd.logged bits
        CheckLogged --> LogTx: Call tx loggers
        LogTx --> MarkLogged: Set logger bits
        MarkLogged --> [*]
    }
    
    Logging --> TxFreeable: All processing complete
    TxFreeable --> [*]: StateTransactionFree()
```

Sources: [src/app-layer-parser.c:760-863](), [src/output-tx.c:1-314](), [rust/src/applayer.rs:100-161]()

### AppLayerTxData Structure

Each transaction contains an `AppLayerTxData` structure with metadata for detection and logging:

| Field | Type | Purpose |
|-------|------|---------|
| `detect_progress_ts` | `uint8_t` | Detection progress ToServer |
| `detect_progress_tc` | `uint8_t` | Detection progress ToClient |
| `logged` | `uint32_t` | Bitmap of which loggers have logged this tx |
| `files_opened` | `uint32_t` | Count of files opened in this tx |
| `flags` | `uint8_t` | TX flags (skip inspect, inspected, etc) |
| `events` | `AppLayerDecoderEvents*` | Protocol anomaly events |
| `de_state` | `DetectEngineState*` | Detection engine state |

Sources: [src/app-layer-parser.h:1-466](), [rust/src/applayer.rs:100-161]()

## C-Rust Parser Integration

Suricata supports parsers written in both C and Rust. Rust parsers use a trait-based abstraction that maps to the same callback structure as C parsers through FFI.

**FFI Integration Architecture**

```mermaid
graph TB
    subgraph "Rust Parser Implementation"
        RUSTPARSER["Rust Parser Struct<br/>implements parsing logic"]
        RUSTREGISTER["RustParser registration struct<br/>line 266-339"]
        RUSTTRAITS["Trait implementations:<br/>- StreamSliceRust<br/>- AppLayerResultRust"]
    end
    
    subgraph "FFI Bridge Layer"
        CBINDGEN["cbindgen<br/>generates rust-bindings.h"]
        BINDGEN["bindgen<br/>generates sys.rs"]
        EXPORTMACROS["export_tx_data_get!<br/>export_state_data_get!"]
    end
    
    subgraph "C Parser Framework"
        APPLAYERPARSER["AppLayerParser struct<br/>line 390-434 (sys.rs)"]
        REGISTERFUNC["SCAppLayerRegisterParser()"]
        PARSERCTX["AppLayerParserProtoCtx<br/>stores callbacks"]
    end
    
    subgraph "Runtime Callbacks"
        CTORUST["C calls Rust:<br/>extern C fn parse_ts()<br/>extern C fn parse_tc()"]
        RUSTTOC["Rust calls C:<br/>SCAppLayerDecoderEventsSetEventRaw()<br/>SCTxDataUpdateFileFlags()"]
    end
    
    RUSTPARSER --> RUSTREGISTER
    RUSTPARSER --> RUSTTRAITS
    RUSTREGISTER --> CBINDGEN
    
    CBINDGEN --> APPLAYERPARSER
    BINDGEN --> RUSTTRAITS
    
    APPLAYERPARSER --> REGISTERFUNC
    REGISTERFUNC --> PARSERCTX
    
    PARSERCTX --> CTORUST
    CTORUST --> RUSTPARSER
    RUSTPARSER --> RUSTTOC
    
    EXPORTMACROS --> CTORUST
```

Sources: [rust/src/applayer.rs:1-464](), [rust/sys/src/sys.rs:1-100](), [src/app-layer-register.c:29-243]()

### Rust Parser Registration Example

Rust parsers use the `RustParser` struct to define all callbacks, then register via FFI:

```rust
// From rust/src/applayer.rs:266-339
pub struct RustParser {
    pub name: *const c_char,           // Protocol name
    pub default_port: *const c_char,   // Default port string
    pub ipproto: u8,                   // IPPROTO_TCP or IPPROTO_UDP
    pub probe_ts: Option<ProbeFn>,     // ToServer probing function
    pub probe_tc: Option<ProbeFn>,     // ToClient probing function
    pub min_depth: u16,                // Minimum probing depth
    pub max_depth: u16,                // Maximum probing depth
    pub state_new: StateAllocFn,       // State allocation
    pub state_free: StateFreeFn,       // State deallocation
    pub parse_ts: ParseFn,             // ToServer parsing
    pub parse_tc: ParseFn,             // ToClient parsing
    pub get_tx_count: StateGetTxCntFn, // Transaction count
    pub get_tx: StateGetTxFn,          // Get transaction by ID
    pub tx_free: StateTxFreeFn,        // Free transaction
    // ... more fields
}

// Registration (line 393)
pub fn AppLayerRegisterParser(parser: &RustParser, alproto: AppProto) -> c_int {
    // Converts RustParser to AppLayerParser and calls SCAppLayerRegisterParser
}
```

Sources: [rust/src/applayer.rs:266-436]()

## Parser Examples

### HTTP Parser (C + libhtp)

The HTTP parser uses the external libhtp library and implements the full parser callback interface:

- **State Structure**: `HtpState` contains `htp_connp_t*` connection parser
- **Parsing Functions**: 
  - [src/app-layer-htp.c:793-844]() - `HTPHandleRequestData()` 
  - [src/app-layer-htp.c:846-905]() - `HTPHandleResponseData()`
- **Transactions**: `htp_tx_t` from libhtp + `HtpTxUserData` for Suricata metadata
- **File Extraction**: Integrated via `HtpBody` structures
- **Configuration**: Per-server personalities via `HTPCfgRec`

Sources: [src/app-layer-htp.c:1-3908](), [src/app-layer-htp.h:1-400]()

### SMTP Parser (C)

The SMTP parser handles email protocol with MIME decoding:

- **State Structure**: `SMTPState` with transaction list and MIME state
- **Parsing Functions**:
  - [src/app-layer-smtp.c:412-708]() - `SMTPParseRequest()`
  - [src/app-layer-smtp.c:710-1002]() - `SMTPParseResponse()`
- **Line Processing**: `SMTPGetLineForDirection()` extracts command/response lines
- **MIME Handling**: `SCMimeStateParse()` for email body decoding
- **File Extraction**: Email attachments via `FileContainer`

Sources: [src/app-layer-smtp.c:1-5695](), [src/app-layer-smtp.h:1-179]()

### FTP Parser (C + Rust)

FTP uses a hybrid approach with core logic in C and command definitions in Rust:

- **State Structure**: `FtpState` tracks commands and data transfer state
- **Parsing Functions**:
  - [src/app-layer-ftp.c:412-541]() - `FTPParseRequest()`
  - [src/app-layer-ftp.c:543-687]() - `FTPParseResponse()`
- **Command Detection**: MPM matching against FTP command keywords
- **Data Channel**: Separate flow for FTP data transfers
- **Transaction Model**: One transaction per command-response pair

Sources: [src/app-layer-ftp.c:1-2138](), [src/app-layer-ftp.h:1-170]()

## Integration with Detection Engine

Parsers provide the detection engine with access to parsed protocol data through several mechanisms:

1. **Transaction Iterator**: `StateGetTxIterator` provides efficient iteration over transactions
2. **Sticky Buffers**: Protocol-specific keywords extract data into inspection buffers
3. **Progress Tracking**: `StateGetProgress` indicates which parts of transaction are complete
4. **Event Generation**: Parsers generate decoder events for protocol anomalies

**Detection Integration Points**

```mermaid
flowchart LR
    subgraph "Parser Layer"
        TX["Transaction<br/>(parsed protocol data)"]
        TXDATA["AppLayerTxData"]
        BUFFERS["Protocol Buffers<br/>(URIs, headers, etc)"]
    end
    
    subgraph "Detection Access"
        GETTX["StateGetTx(tx_id)"]
        ITERATOR["StateGetTxIterator()"]
        PROGRESS["StateGetProgress(direction)"]
        GETBUFFER["GetBuffer(tx, buffer_id)"]
    end
    
    subgraph "Detection Engine"
        INSPECT["DetectEngineInspect()"]
        MPM["Multi-Pattern Matching"]
        KEYWORDS["Keyword Matching"]
        FILEDET["File Magic Detection"]
    end
    
    subgraph "Actions"
        ALERT["Generate Alert"]
        DROP["Drop Packet"]
        SETFLAGS["Set TX Flags"]
    end
    
    TX --> GETTX
    TX --> ITERATOR
    TXDATA --> PROGRESS
    BUFFERS --> GETBUFFER
    
    GETTX --> INSPECT
    ITERATOR --> INSPECT
    PROGRESS --> INSPECT
    GETBUFFER --> MPM
    
    INSPECT --> MPM
    INSPECT --> KEYWORDS
    INSPECT --> FILEDET
    
    MPM --> ALERT
    KEYWORDS --> ALERT
    MPM --> DROP
    KEYWORDS --> DROP
    
    ALERT --> SETFLAGS
    DROP --> SETFLAGS
```

Sources: [src/app-layer-parser.c:666-699](), [src/detect.c](), [src/detect-engine.c]()

## Configuration and Tuning

Parsers can be configured through `suricata.yaml`:

```yaml
app-layer:
  protocols:
    http:
      enabled: yes
      libhtp:
        default-config:
          personality: IDS
          request-body-limit: 100kb
          response-body-limit: 100kb
    
    smtp:
      enabled: yes
      raw-extraction: no
      mime:
        decode-mime: yes
        decode-base64: yes
        header-value-depth: 2000
    
    ftp:
      enabled: yes
      memcap: 64mb
```

Configuration affects:
- Whether parser is enabled (protocol detection won't register if disabled)
- Body inspection limits (how much data to buffer for detection)
- Parser-specific options (personalities, decoding options, etc)
- Memory limits (memcap for parser state)

Sources: [src/app-layer-parser.c:346-398](), [configure.ac:1-7677]()

## Summary

The application layer parser framework provides a unified interface for protocol dissection in Suricata. Key characteristics:

- **Modular Design**: Parsers register callbacks for protocol-specific logic
- **Transaction Model**: Logical protocol units tracked through full lifecycle
- **Hybrid C-Rust**: Both C and Rust parsers supported through FFI
- **Detection Integration**: Seamless connection to detection engine via transactions and buffers
- **Incremental Parsing**: Handles reassembled stream data with incomplete/error handling
- **File Extraction**: Built-in support for extracting files from protocols

For specific parser implementations, see [HTTP, SMTP, and FTP Parsers](#5.2), [TLS/SSL Protocol Handling](#5.3), [SMB Protocol Suite](#5.4), [Modern Protocols](#5.5), and [Industrial Control Systems](#5.6).

---

