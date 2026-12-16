<!-- source: DeepWiki mcp.deepwiki.com · repo OISF/suricata · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [configure.ac](configure.ac)
- [etc/schema.json](etc/schema.json)
- [examples/lib/simple/main.c](examples/lib/simple/main.c)
- [plugins/napatech/util-napatech.c](plugins/napatech/util-napatech.c)
- [plugins/pfring/source-pfring.c](plugins/pfring/source-pfring.c)
- [requirements.txt](requirements.txt)
- [rust/Cargo.lock.in](rust/Cargo.lock.in)
- [rust/Cargo.toml.in](rust/Cargo.toml.in)
- [rust/Makefile.am](rust/Makefile.am)
- [rust/src/applayer.rs](rust/src/applayer.rs)
- [rust/sys/src/sys.rs](rust/sys/src/sys.rs)
- [scripts/bundle.sh](scripts/bundle.sh)
- [src/app-layer-parser.c](src/app-layer-parser.c)
- [src/app-layer-parser.h](src/app-layer-parser.h)
- [src/app-layer-register.c](src/app-layer-register.c)
- [src/app-layer-register.h](src/app-layer-register.h)
- [src/bindgen.h](src/bindgen.h)
- [src/counters.c](src/counters.c)
- [src/counters.h](src/counters.h)
- [src/decode.c](src/decode.c)
- [src/decode.h](src/decode.h)
- [src/detect-engine-alert.c](src/detect-engine-alert.c)
- [src/detect-engine-alert.h](src/detect-engine-alert.h)
- [src/detect-engine-analyzer.c](src/detect-engine-analyzer.c)
- [src/detect-engine-analyzer.h](src/detect-engine-analyzer.h)
- [src/detect-engine-build.c](src/detect-engine-build.c)
- [src/detect-engine-loader.c](src/detect-engine-loader.c)
- [src/detect-engine-mpm.c](src/detect-engine-mpm.c)
- [src/detect-engine-mpm.h](src/detect-engine-mpm.h)
- [src/detect-engine-prefilter.c](src/detect-engine-prefilter.c)
- [src/detect-engine-prefilter.h](src/detect-engine-prefilter.h)
- [src/detect-engine-siggroup.c](src/detect-engine-siggroup.c)
- [src/detect-engine-tag.h](src/detect-engine-tag.h)
- [src/detect-engine.c](src/detect-engine.c)
- [src/detect-engine.h](src/detect-engine.h)
- [src/detect-parse.c](src/detect-parse.c)
- [src/detect.c](src/detect.c)
- [src/detect.h](src/detect.h)
- [src/flow-hash.c](src/flow-hash.c)
- [src/flow-hash.h](src/flow-hash.h)
- [src/flow-manager.c](src/flow-manager.c)
- [src/flow-util.c](src/flow-util.c)
- [src/flow-util.h](src/flow-util.h)
- [src/flow-worker.c](src/flow-worker.c)
- [src/flow.c](src/flow.c)
- [src/flow.h](src/flow.h)
- [src/main.c](src/main.c)
- [src/output-tx.c](src/output-tx.c)
- [src/runmodes.c](src/runmodes.c)
- [src/runmodes.h](src/runmodes.h)
- [src/source-af-xdp.c](src/source-af-xdp.c)
- [src/suricata.c](src/suricata.c)
- [src/suricata.h](src/suricata.h)
- [src/tests/detect-engine-alert.c](src/tests/detect-engine-alert.c)
- [src/tm-modules.c](src/tm-modules.c)
- [src/tm-threads-common.h](src/tm-threads-common.h)
- [src/util-running-modes.c](src/util-running-modes.c)
- [src/util-running-modes.h](src/util-running-modes.h)

</details>



Suricata is a high-performance network Intrusion Detection System (IDS), Intrusion Prevention System (IPS), and Network Security Monitoring (NSM) engine. It inspects network traffic using a powerful rule-based detection language, protocol identification, and deep packet inspection to identify threats, suspicious activity, and protocol violations. Suricata processes packets through a multi-stage pipeline: packet capture, protocol decoding, flow tracking, stream reassembly, application layer parsing, and signature-based detection, ultimately generating alerts and detailed logging output in EVE JSON format.

**Related Pages:**
- For detailed information about the detection engine mechanics, see [Detection Engine](#4)
- For application layer protocol parsing details, see [Application Layer Parsing](#5)
- For packet capture methods and configuration, see [Packet Capture Methods](#3.1)
- For output formats and logging, see [Output and Logging System](#6)

---

## System Architecture

Suricata implements a hybrid C and Rust architecture where performance-critical packet processing and detection logic is implemented in C, while newer protocol parsers and safety-critical components are implemented in Rust. The codebase is organized around a pipeline architecture where packets flow through distinct processing stages.

**Core Architecture Diagram**

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["main()<br/>src/suricata.c:1944"]
        POSTCMD["PostConfLoadedSetup()<br/>src/suricata.c:1593"]
    end
    
    subgraph "Initialization"
        PREINIT["PreRunInit()<br/>src/suricata.c:1324"]
        POSTINIT["PostConfLoadedDetectSetup()<br/>src/suricata.c:1648"]
        CONFLOAD["ConfYamlLoadFile()<br/>src/conf-yaml-loader.c"]
    end
    
    subgraph "Packet Acquisition"
        PCAP["PcapFile/PcapLive<br/>src/source-pcap.c"]
        AFPACKET["AF_PACKET<br/>src/source-af-packet.c"]
        DPDK["DPDK<br/>src/source-dpdk.c"]
        NFQ["NFQUEUE<br/>src/source-nfq.c"]
    end
    
    subgraph "Packet Processing"
        DECODE["Decode*()<br/>src/decode-*.c"]
        DEFRAG["DefragHash<br/>src/defrag-hash.c"]
        FLOW["FlowGetFlowFromHash()<br/>src/flow-hash.c:359"]
        STREAM["StreamTcpReassemble()<br/>src/stream-tcp-reassemble.c"]
    end
    
    subgraph "Protocol Analysis"
        APPLAYER["AppLayerParserParse()<br/>src/app-layer-parser.c:1463"]
        HTTPPARSER["HTPState<br/>src/app-layer-htp.c"]
        RUSTPARSERS["Rust Parsers<br/>rust/src/*/mod.rs"]
    end
    
    subgraph "Detection & Alert"
        DETECT["Detect()<br/>src/detect.c:1923"]
        DETECTENG["DetectEngineCtx<br/>src/detect-engine.c:5773"]
        SIGMATCH["SigMatch/Signature<br/>src/detect.h:354,614"]
    end
    
    subgraph "Output"
        OUTPUT["OutputLoggerLog()<br/>src/output.c"]
        JSONEVE["OutputJsonLog()<br/>src/output-json.c"]
        ALERT["AlertQueue<br/>src/alert-queue.c"]
    end
    
    MAIN --> PREINIT
    PREINIT --> CONFLOAD
    CONFLOAD --> POSTINIT
    POSTINIT --> POSTCMD
    
    POSTCMD --> PCAP
    POSTCMD --> AFPACKET
    POSTCMD --> DPDK
    POSTCMD --> NFQ
    
    PCAP --> DECODE
    AFPACKET --> DECODE
    DPDK --> DECODE
    NFQ --> DECODE
    
    DECODE --> DEFRAG
    DEFRAG --> FLOW
    FLOW --> STREAM
    
    STREAM --> APPLAYER
    APPLAYER --> HTTPPARSER
    APPLAYER --> RUSTPARSERS
    
    FLOW --> DETECT
    APPLAYER --> DETECT
    DETECT --> DETECTENG
    DETECTENG --> SIGMATCH
    
    SIGMATCH --> ALERT
    ALERT --> OUTPUT
    OUTPUT --> JSONEVE
```

**Sources:** [src/suricata.c:1-2000](), [src/decode.c:1-200](), [src/flow-hash.c:1-100](), [src/detect.c:1-250]()

---

## Major Components

### Packet Capture Layer

Suricata supports multiple packet acquisition methods through a modular capture interface. Each method is implemented as a source module that feeds packets into the decode pipeline.

| Capture Method | File | Key Function | Description |
|----------------|------|--------------|-------------|
| AF_PACKET | `src/source-af-packet.c` | `ReceiveAFP()` | High-speed Linux packet capture using TPACKET_V2/V3 ring buffers |
| PCAP | `src/source-pcap.c` | `ReceivePcapFile()` | libpcap-based capture for live/offline analysis |
| DPDK | `src/source-dpdk.c` | `ReceiveDPDK()` | Data Plane Development Kit for userspace packet I/O |
| NFQUEUE | `src/source-nfq.c` | `NFQRecvPkt()` | Linux netfilter queue for inline IPS mode |
| eBPF/XDP | `src/source-af-xdp.c` | `ReceiveAFXDP()` | Express Data Path for kernel bypass |

**Sources:** [src/source-af-packet.c:1-100](), [src/source-pcap.c:1-100](), [src/source-dpdk.c:1-100]()

### Packet Decode and Flow Management

The decode layer processes raw packets to extract protocol headers. The `Packet` structure ([src/decode.h:532-750]()) is the central data structure representing a decoded packet, containing pointers to protocol headers, flow association, and processing metadata.

```mermaid
graph LR
    subgraph "Decode Pipeline"
        PKT["Packet structure<br/>src/decode.h:532"]
        DECODEETH["DecodeEthernet()<br/>src/decode-ethernet.c"]
        DECODEIPV4["DecodeIPV4()<br/>src/decode-ipv4.c"]
        DECODETCP["DecodeTCP()<br/>src/decode-tcp.c"]
    end
    
    subgraph "Flow Tracking"
        FLOWHASH["flow_hash<br/>FlowBucket array<br/>src/flow-hash.c:61"]
        FLOWSTRUCT["Flow structure<br/>src/flow.h:239"]
        FLOWGET["FlowGetFlowFromHash()<br/>src/flow-hash.c:359"]
    end
    
    PKT --> DECODEETH
    DECODEETH --> DECODEIPV4
    DECODEIPV4 --> DECODETCP
    
    DECODETCP --> FLOWGET
    FLOWGET --> FLOWHASH
    FLOWGET --> FLOWSTRUCT
    FLOWSTRUCT --> PKT
```

**Key Data Structures:**
- `Packet`: Main packet structure containing decoded headers and metadata ([src/decode.h:532-750]())
- `Flow`: Bidirectional flow state tracking connection-level information ([src/flow.h:239-475]())
- `FlowBucket`: Hash table bucket for flow lookup ([src/flow-hash.c:61-68]())

**Sources:** [src/decode.c:84-200](), [src/decode.h:532-750](), [src/flow-hash.c:50-400](), [src/flow.h:239-475]()

### Stream Reassembly

TCP stream reassembly is handled by the `StreamTcp` module, which reconstructs in-order data streams from TCP segments. The `TcpSession` structure ([src/stream-tcp-private.h]()) maintains per-flow TCP state including sequence numbers, window tracking, and reassembled data.

**Key Components:**
- `StreamTcpReassemble()`: Main reassembly function ([src/stream-tcp-reassemble.c:1-100]())
- `StreamingBuffer`: Efficient buffer for storing reassembled data ([src/util-streaming-buffer.h]())
- `TcpSegment`: Individual TCP segment tracking structure

**Sources:** [src/stream-tcp-reassemble.c:1-200](), [src/stream-tcp.c:1-100]()

---

## Detection Engine Architecture

The detection engine is the core of Suricata's IDS/IPS functionality. It consists of a rule parser, signature grouping system, multi-pattern matcher, and inspection engines.

**Detection Engine Components**

```mermaid
graph TB
    subgraph "Rule Loading"
        RULEFILE["*.rules files"]
        RULEPARSER["DetectLoadSigFile()<br/>src/detect-engine-loader.c:470"]
        SIGPARSE["SigParse()<br/>src/detect-parse.c:1848"]
        SIGSTRUCT["Signature structure<br/>src/detect.h:614"]
    end
    
    subgraph "Signature Grouping"
        SIGGROUP["SigGroupHeadBuildMatchArray()<br/>src/detect-engine-siggroup.c"]
        SGH["SigGroupHead<br/>src/detect.h:1438"]
        PORTGROUP["DetectPort<br/>src/detect.h:219"]
    end
    
    subgraph "Pattern Matching"
        MPMCTX["MpmCtx<br/>src/util-mpm.h"]
        PREFILTER["Prefilter()<br/>src/detect-engine-prefilter.c"]
        HYPERSCAN["Hyperscan MPM<br/>src/util-mpm-hs.c"]
    end
    
    subgraph "Inspection"
        DETECTRUN["DetectRun()<br/>src/detect.c:110"]
        PKTRULES["DetectRulePacketRules()<br/>src/detect.c:93"]
        DETECTTX["DetectRunTx()<br/>src/detect.c:96"]
        SIGMATCH["sigmatch_table[]<br/>src/detect-parse.c:79"]
    end
    
    RULEFILE --> RULEPARSER
    RULEPARSER --> SIGPARSE
    SIGPARSE --> SIGSTRUCT
    
    SIGSTRUCT --> SIGGROUP
    SIGGROUP --> SGH
    SGH --> PORTGROUP
    
    SGH --> MPMCTX
    MPMCTX --> PREFILTER
    PREFILTER --> HYPERSCAN
    
    DETECTRUN --> PKTRULES
    DETECTRUN --> DETECTTX
    PKTRULES --> SIGMATCH
    DETECTTX --> SIGMATCH
```

**Core Detection Structures:**

| Structure | File | Purpose |
|-----------|------|---------|
| `Signature` | [src/detect.h:614]() | Represents a single rule with match conditions and actions |
| `SigGroupHead` | [src/detect.h:1438]() | Group of signatures optimized for specific traffic patterns |
| `DetectEngineCtx` | [src/detect-engine.h:777]() | Global detection engine context with all loaded rules |
| `DetectEngineThreadCtx` | [src/detect.h:1176]() | Per-thread detection state and buffers |
| `SigMatch` | [src/detect.h:355]() | Individual match condition in a signature |

**Detection Flow:**
1. **Rule Parsing**: `DetectLoadSigFile()` reads rule files and calls `SigParse()` to create `Signature` structures
2. **Signature Grouping**: Rules are organized into `SigGroupHead` objects by protocol, port, and direction using `SigGroupHeadBuildMatchArray()`
3. **Prefiltering**: `Prefilter()` uses Multi-Pattern Matching (MPM) to quickly identify candidate signatures
4. **Inspection**: `DetectRun()` evaluates candidate signatures against packets/transactions using inspection engines
5. **Action**: Matching signatures trigger actions (alert, drop, pass) via `PacketAlertAppend()`

**Sources:** [src/detect.c:110-250](), [src/detect-engine.c:1-200](), [src/detect-parse.c:79-400](), [src/detect-engine-loader.c:470-550]()

---

## Application Layer Parser Framework

Application layer parsing extracts protocol-specific information from reassembled streams. Suricata supports both C-based parsers (HTTP via libhtp) and Rust-based parsers (SMB, QUIC, SSH).

**Parser Registration and Dispatch**

```mermaid
graph TB
    subgraph "Parser Registration"
        APPLAYERREG["AppLayerParserRegisterParser()<br/>src/app-layer-parser.c:2070"]
        RUSTREG["Rust parser traits<br/>rust/src/applayer.rs:250"]
        PARSERCTX["AppLayerParserProtoCtx<br/>src/app-layer-parser.c:68"]
    end
    
    subgraph "Protocol Detection"
        PROTODETECT["AppLayerProtoDetectGetProto()<br/>src/app-layer-detect-proto.c"]
        PROBINGPARSER["Probing parsers"]
    end
    
    subgraph "Parsing Dispatch"
        PARSE["AppLayerParserParse()<br/>src/app-layer-parser.c:1463"]
        CTABLE["alp_ctx.ctxs[][]<br/>src/app-layer-parser.c:226"]
    end
    
    subgraph "C Parsers"
        HTTP["HTPState<br/>src/app-layer-htp.c"]
        SMTP["SMTPState<br/>src/app-layer-smtp.c"]
    end
    
    subgraph "Rust Parsers"
        SMB["SMBState<br/>rust/src/smb/smb.rs"]
        QUIC["QUICState<br/>rust/src/quic/quic.rs"]
        SSH["SSHState<br/>rust/src/ssh/ssh.rs"]
    end
    
    APPLAYERREG --> PARSERCTX
    RUSTREG --> PARSERCTX
    PARSERCTX --> CTABLE
    
    PROTODETECT --> PROBINGPARSER
    PROBINGPARSER --> PARSE
    
    PARSE --> CTABLE
    CTABLE --> HTTP
    CTABLE --> SMTP
    CTABLE --> SMB
    CTABLE --> QUIC
    CTABLE --> SSH
```

**Parser Lifecycle:**

1. **Registration**: Parsers register via `AppLayerParserRegisterParser()` with callbacks:
   - `StateAlloc`: Allocate parser state
   - `StateFree`: Free parser state  
   - `ParseTs`/`ParseTc`: Parse to-server/to-client data
   - `StateGetTx`: Retrieve transactions
   - `GetTxFiles`: Access file extraction interface

2. **Protocol Detection**: `AppLayerProtoDetectGetProto()` uses probing parsers to identify the application protocol from initial data

3. **Parsing**: `AppLayerParserParse()` dispatches data to the appropriate parser based on detected protocol, creating transactions for protocol-level logical units (e.g., HTTP request/response pairs)

4. **Transaction Management**: Each parser creates `AppLayerTxData` structures representing inspectable protocol transactions

**Sources:** [src/app-layer-parser.c:1463-1600](), [src/app-layer-parser.c:2070-2150](), [rust/src/applayer.rs:1-300]()

---

## C-Rust Integration

Suricata uses a hybrid architecture where Rust code is statically linked with C code through Foreign Function Interface (FFI) bindings.

**Build System Integration**

```mermaid
graph LR
    subgraph "Configuration"
        AUTOCONF["configure.ac<br/>lines 1-100"]
        AUTOHEADER["src/autoconf.h<br/>Generated"]
    end
    
    subgraph "C Build"
        CMAKEFILE["src/Makefile.am"]
        CSOURCES["C sources<br/>~600 files"]
        CLIBOUT["libsuricata_c.a"]
    end
    
    subgraph "Rust Build"
        CARGOTOML["rust/Cargo.toml.in<br/>lines 1-96"]
        CARGOLOCK["rust/Cargo.lock.in"]
        RUSTMAKE["rust/Makefile.am<br/>lines 1-150"]
        RUSTSOURCES["Rust sources<br/>rust/src/"]
        RUSTLIBOUT["libsuricata_rust.a"]
    end
    
    subgraph "FFI Bindings"
        BINDGENH["src/bindgen.h<br/>C headers for Rust"]
        BINDGEN["bindgen tool"]
        SYSRS["rust/sys/src/sys.rs<br/>Generated C bindings"]
        
        CBINDGEN["cbindgen tool"]
        RUSTH["gen/rust-bindings.h<br/>Generated Rust bindings"]
    end
    
    subgraph "Linking"
        LINKER["Linker with --start-group"]
        SURICATA["suricata binary"]
    end
    
    AUTOCONF --> AUTOHEADER
    AUTOHEADER --> CMAKEFILE
    AUTOHEADER --> CARGOTOML
    
    CMAKEFILE --> CSOURCES
    CSOURCES --> CLIBOUT
    
    CARGOTOML --> RUSTMAKE
    RUSTMAKE --> RUSTSOURCES
    RUSTSOURCES --> RUSTLIBOUT
    
    BINDGENH --> BINDGEN
    BINDGEN --> SYSRS
    SYSRS --> RUSTLIBOUT
    
    RUSTSOURCES --> CBINDGEN
    CBINDGEN --> RUSTH
    RUSTH --> CLIBOUT
    
    CLIBOUT --> LINKER
    RUSTLIBOUT --> LINKER
    LINKER --> SURICATA
```

**FFI Mechanism:**

1. **C → Rust**: `bindgen` reads [src/bindgen.h]() to generate Rust FFI declarations in [rust/sys/src/sys.rs:1-70000]()
2. **Rust → C**: `cbindgen` reads Rust sources to generate C header declarations in `gen/rust-bindings.h`
3. **Linking**: Both static libraries are linked with `--start-group`/`--end-group` to handle circular dependencies

**Key Rust Components:**
- Protocol Parsers: [rust/src/smb/](), [rust/src/quic/](), [rust/src/ssh/]()
- Parser Framework: [rust/src/applayer.rs:1-500]()
- Utilities: [rust/src/core.rs](), [rust/src/common.rs]()

**Sources:** [configure.ac:1-300](), [rust/Cargo.toml.in:1-96](), [rust/Makefile.am:1-150](), [rust/sys/src/sys.rs:1-200]()

---

## Packet Processing Pipeline

The complete packet processing flow from capture to output follows this path:

```mermaid
flowchart TD
    START["Packet arrives at interface"]
    CAPTURE["Packet captured by source module<br/>src/source-*.c"]
    POOL["Packet allocated from pool<br/>PacketPoolGetPacket()<br/>src/tmqh-packetpool.c"]
    
    DECODE["Packet decoded<br/>Decode*() functions<br/>src/decode-*.c"]
    DEFRAG["IP Defragmentation if needed<br/>DefragHashGetFlow()<br/>src/defrag-hash.c"]
    
    FLOWHASH["Flow hash lookup<br/>FlowGetFlowFromHash()<br/>src/flow-hash.c:359"]
    FLOWEXIST{"Flow exists?"}
    FLOWNEW["Create new flow<br/>FlowInitFromPacket()"]
    
    TCPCHECK{"TCP packet?"}
    REASSEMBLE["Stream reassembly<br/>StreamTcpReassemble()<br/>src/stream-tcp-reassemble.c"]
    
    PROTODET["Protocol detection<br/>AppLayerProtoDetectGetProto()<br/>src/app-layer-detect-proto.c"]
    PARSE["Application parsing<br/>AppLayerParserParse()<br/>src/app-layer-parser.c:1463"]
    
    IPONLY["IP-only detection<br/>DetectRunInspectIPOnly()<br/>src/detect-engine-iponly.c"]
    GETSGH["Get SigGroupHead<br/>SigMatchSignaturesGetSgh()<br/>src/detect.c:282"]
    PREFILTER["Prefiltering<br/>DetectRunPrefilterPkt()<br/>src/detect.c:91"]
    
    PKTRULES["Packet rule matching<br/>DetectRulePacketRules()<br/>src/detect.c:93"]
    TXRULES["Transaction rule matching<br/>DetectRunTx()<br/>src/detect.c:96"]
    
    ALERT["Generate alerts<br/>PacketAlertAppend()<br/>src/detect-engine-alert.c"]
    OUTPUT["Output processing<br/>OutputLoggerLog()<br/>src/output.c"]
    EVE["EVE JSON output<br/>OutputJsonLog()<br/>src/output-json.c"]
    
    START --> CAPTURE
    CAPTURE --> POOL
    POOL --> DECODE
    DECODE --> DEFRAG
    DEFRAG --> FLOWHASH
    
    FLOWHASH --> FLOWEXIST
    FLOWEXIST -->|No| FLOWNEW
    FLOWEXIST -->|Yes| TCPCHECK
    FLOWNEW --> TCPCHECK
    
    TCPCHECK -->|Yes| REASSEMBLE
    TCPCHECK -->|No| IPONLY
    REASSEMBLE --> PROTODET
    PROTODET --> PARSE
    
    PARSE --> IPONLY
    IPONLY --> GETSGH
    GETSGH --> PREFILTER
    PREFILTER --> PKTRULES
    
    PKTRULES --> TXRULES
    TXRULES --> ALERT
    ALERT --> OUTPUT
    OUTPUT --> EVE
```

**Sources:** [src/decode.c:84-500](), [src/flow-hash.c:359-450](), [src/stream-tcp-reassemble.c:1-200](), [src/app-layer-parser.c:1463-1600](), [src/detect.c:110-250](), [src/output.c:1-200]()

---

## Configuration and Initialization

Suricata uses YAML for configuration ([etc/suricata.yaml]()) and follows a structured initialization sequence:

**Initialization Sequence:**

1. **Pre-configuration**: `GlobalsInitPreConfig()` - Initialize global state ([src/suricata.c:386-392]())
2. **Configuration Loading**: `ConfYamlLoadFile()` - Parse YAML configuration ([src/conf-yaml-loader.c]())
3. **Post-configuration Setup**: `PostConfLoadedSetup()` - Initialize components based on config ([src/suricata.c:1593-1700]())
4. **Detection Engine Initialization**: `DetectEngineCtxInit()` - Create detection engine context ([src/detect-engine.c:2503-2600]())
5. **Rule Loading**: `DetectLoadSigFile()` - Load and parse signature files ([src/detect-engine-loader.c:470-550]())
6. **Thread Initialization**: Thread modules spawn and initialize per-thread contexts
7. **Runmode Start**: Capture threads begin processing packets

**Key Configuration Structures:**
- Global config: Accessed via `ConfGet*()` functions ([src/conf.h]())
- Detection engine config: `DetectEngineCtx` ([src/detect-engine.h:777]())
- Thread variables: `ThreadVars` ([src/threadvars.h]())

**Sources:** [src/suricata.c:386-1700](), [src/conf-yaml-loader.c:1-100](), [src/detect-engine.c:2503-2700]()

---

## Output and Logging

Suricata generates structured output in EVE (Extensible Event) JSON format, documenting alerts, protocol transactions, and flow metadata.

**Output Architecture:**

| Component | File | Purpose |
|-----------|------|---------|
| Output framework | [src/output.c]() | Manages registered output modules and dispatches events |
| EVE JSON | [src/output-json.c]() | Generates JSON output for all event types |
| Alert queue | [src/alert-queue.c]() | Queues alerts for output processing |
| Transaction logger | [src/output-tx.c]() | Logs application layer transactions |
| Schema | [etc/schema.json:1-500]() | Defines EVE JSON output format |

**EVE JSON Event Types:**
- `alert`: IDS/IPS alerts with matched signature details
- `flow`: Flow start/end with metadata
- `http`: HTTP transactions
- `dns`: DNS queries/responses
- `tls`: TLS handshake information
- `smb`: SMB transactions
- `fileinfo`: Extracted file metadata

**Sources:** [src/output.c:1-200](), [src/output-json.c:1-200](), [src/output-tx.c:1-200](), [etc/schema.json:1-500]()

---

## Threading Model

Suricata uses a thread module (TM) architecture where different processing stages run in dedicated thread types:

**Thread Types:**
- **Receive threads**: Capture packets from network interfaces
- **Decode threads**: Decode packets and perform initial processing
- **Flow worker threads**: Handle flow management, reassembly, detection
- **Management threads**: Flow manager, flow recycler, counter stats
- **Output threads**: Process alerts and logging

**Key Threading Structures:**
- `ThreadVars`: Per-thread context ([src/threadvars.h]())
- `TmModule`: Thread module definition ([src/tm-modules.h]())
- `TmSlot`: Processing slot in thread pipeline ([src/tm-modules.h]())

**Sources:** [src/threadvars.h:1-200](), [src/tm-threads.c:1-200](), [src/flow-worker.c:1-200]()

---

## Key Data Structures Summary

| Structure | File | Description |
|-----------|------|-------------|
| `Packet` | [src/decode.h:532]() | Decoded packet with protocol headers and metadata |
| `Flow` | [src/flow.h:239]() | Bidirectional flow state and tracking |
| `Signature` | [src/detect.h:614]() | Detection rule with match conditions |
| `DetectEngineCtx` | [src/detect-engine.h:777]() | Global detection engine context |
| `AppLayerParserState` | [src/app-layer-parser.c:135]() | Application layer parser state |
| `ThreadVars` | [src/threadvars.h]() | Per-thread context and state |
| `SigGroupHead` | [src/detect.h:1438]() | Group of signatures for efficient matching |

**Sources:** [src/decode.h:532-750](), [src/flow.h:239-475](), [src/detect.h:614-1500](), [src/detect-engine.h:777-1000](), [src/app-layer-parser.c:135-155]()

---

