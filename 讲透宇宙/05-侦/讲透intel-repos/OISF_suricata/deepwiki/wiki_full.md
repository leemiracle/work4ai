# Page: Overview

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

# Page: Core Engine Architecture

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/userguide/capture-hardware/ebpf-xdp.rst](doc/userguide/capture-hardware/ebpf-xdp.rst)
- [doc/userguide/configuration/suricata-yaml.rst](doc/userguide/configuration/suricata-yaml.rst)
- [doc/userguide/performance/high-performance-config.rst](doc/userguide/performance/high-performance-config.rst)
- [doc/userguide/performance/ignoring-traffic.rst](doc/userguide/performance/ignoring-traffic.rst)
- [doc/userguide/performance/tuning-considerations.rst](doc/userguide/performance/tuning-considerations.rst)
- [doc/userguide/upgrade.rst](doc/userguide/upgrade.rst)
- [examples/lib/simple/main.c](examples/lib/simple/main.c)
- [rules/dnp3-events.rules](rules/dnp3-events.rules)
- [src/app-layer-dnp3.c](src/app-layer-dnp3.c)
- [src/app-layer-dnp3.h](src/app-layer-dnp3.h)
- [src/main.c](src/main.c)
- [src/runmodes.c](src/runmodes.c)
- [src/runmodes.h](src/runmodes.h)
- [src/suricata.c](src/suricata.c)
- [src/suricata.h](src/suricata.h)
- [src/tm-modules.c](src/tm-modules.c)
- [src/tm-threads-common.h](src/tm-threads-common.h)
- [src/util-running-modes.c](src/util-running-modes.c)
- [src/util-running-modes.h](src/util-running-modes.h)
- [suricata.yaml.in](suricata.yaml.in)

</details>



This document describes Suricata's fundamental engine architecture, including initialization sequences, thread management, core data structures, and the integration framework that connects major subsystems. For information about specific packet processing pipelines, see [Packet Processing Pipeline](#3). For details about the detection engine internals, see [Detection Engine](#4). For application layer parsing architecture, see [Application Layer Parsing](#5).

## Engine Initialization and Lifecycle

Suricata follows a structured initialization sequence managed by the core engine. The main initialization flow is orchestrated through several key functions that establish the runtime environment.

```mermaid
flowchart TD
    SuricataPreInit["SuricataPreInit()"]
    SCParseCommandLine["SCParseCommandLine()"]
    SCFinalizeRunMode["SCFinalizeRunMode()"]
    SCLoadYamlConfig["SCLoadYamlConfig()"]
    SuricataInit["SuricataInit()"]
    SuricataPostInit["SuricataPostInit()"]
    SuricataMainLoop["SuricataMainLoop()"]
    SuricataShutdown["SuricataShutdown()"]
    
    SuricataPreInit --> SCParseCommandLine
    SCParseCommandLine --> SCFinalizeRunMode
    SCFinalizeRunMode --> SCLoadYamlConfig
    SCLoadYamlConfig --> SuricataInit
    SuricataInit --> SuricataPostInit
    SuricataPostInit --> SuricataMainLoop
    SuricataMainLoop --> SuricataShutdown
```

**Engine Initialization Sequence**

The engine maintains global state through the `SCInstance` structure, which contains configuration parameters, runtime settings, and operational flags. The initialization process progresses through distinct phases controlled by the `engine_stage` atomic variable.

| Phase | Stage | Function | Purpose |
|-------|--------|----------|---------|
| Pre-Init | `SURICATA_INIT` | `SuricataPreInit()` | Initialize global variables and context |
| Configuration | `SURICATA_INIT` | `SCLoadYamlConfig()` | Load and parse configuration files |
| Initialization | `SURICATA_INIT` | `SuricataInit()` | Initialize subsystems and drop privileges |
| Post-Init | `SURICATA_RUNTIME` | `SuricataPostInit()` | Spawn threads and prepare for packet processing |
| Runtime | `SURICATA_RUNTIME` | `SuricataMainLoop()` | Main processing loop |
| Shutdown | `SURICATA_DEINIT` | `SuricataShutdown()` | Clean shutdown of all subsystems |

Sources: [src/suricata.c:1220-1280](), [src/main.c:20-70](), [src/suricata.h:99-103]()

## Engine Modes and Operational Context

Suricata operates in different modes depending on its deployment context. The engine mode determines packet handling behavior and feature availability.

```mermaid
stateDiagram-v2
    [*] --> ENGINE_MODE_UNKNOWN
    ENGINE_MODE_UNKNOWN --> ENGINE_MODE_IDS : EngineModeSetIDS()
    ENGINE_MODE_UNKNOWN --> ENGINE_MODE_IPS : EngineModeSetIPS()
    ENGINE_MODE_UNKNOWN --> ENGINE_MODE_FIREWALL : EngineModeSetFirewall()
    
    ENGINE_MODE_IDS : Detection Only
    ENGINE_MODE_IPS : Detection + Inline
    ENGINE_MODE_FIREWALL : Detection + Inline + NAT
    
    note right of ENGINE_MODE_IPS : EngineModeIsIPS() returns true
    note right of ENGINE_MODE_FIREWALL : EngineModeIsIPS() returns true
```

**Engine Mode Configuration**

The global variable `g_engine_mode` maintains the current operational mode, with corresponding helper functions providing mode-specific behavior:

- `EngineModeIsIDS()` - Returns true for detection-only mode
- `EngineModeIsIPS()` - Returns true for inline processing modes
- `EngineModeIsFirewall()` - Returns true for firewall mode with NAT capabilities

Sources: [src/suricata.c:176-267](), [src/suricata.h:105-122]()

## Core Data Structures and Global State

The engine maintains several critical data structures that coordinate system-wide operation. The primary structure is `SCInstance`, which serves as the central configuration and state repository.

```mermaid
classDiagram
    class SCInstance {
        +SCRunMode run_mode
        +char pcap_dev[128]
        +char* sig_file
        +char* conf_filename
        +bool daemon
        +bool offline
        +int verbose
        +timeval start_time
        +InitializeSubsystems()
    }
    
    class EngineMode {
        <<enumeration>>
        ENGINE_MODE_UNKNOWN
        ENGINE_MODE_IDS
        ENGINE_MODE_IPS
        ENGINE_MODE_FIREWALL
    }
    
    class SCRunMode {
        <<enumeration>>
        RUNMODE_PCAP_DEV
        RUNMODE_PCAP_FILE
        RUNMODE_AFP_DEV
        RUNMODE_NFQ
        RUNMODE_UNIX_SOCKET
    }
    
    SCInstance --> EngineMode : engine_mode
    SCInstance --> SCRunMode : run_mode
```

**Global State Management**

Key global variables coordinate engine-wide behavior:

- `suricata` - Main `SCInstance` containing configuration and runtime state
- `suricata_ctl_flags` - Control flags for engine shutdown and state transitions
- `engine_stage` - Atomic variable tracking initialization phase
- `g_detect_disabled` - Global flag controlling detection engine activation

Sources: [src/suricata.c:166-224](), [src/suricata.h:133-183]()

## Thread Management and Run Modes

Suricata's multi-threaded architecture is managed through the run mode system, which defines how threads are organized and how they interact. Each run mode implements a specific threading model optimized for different deployment scenarios.

```mermaid
flowchart LR
    RunModeDispatch["RunModeDispatch()"]
    RunModeGetCustomMode["RunModeGetCustomMode()"]
    TmValidateQueueState["TmValidateQueueState()"]
    
    subgraph "Thread Management"
        FlowManagerThreadSpawn["FlowManagerThreadSpawn()"]
        FlowRecyclerThreadSpawn["FlowRecyclerThreadSpawn()"]
        StatsSpawnThreads["StatsSpawnThreads()"]
        LogFlushThreads["LogFlushThreads()"]
    end
    
    RunModeDispatch --> RunModeGetCustomMode
    RunModeGetCustomMode --> TmValidateQueueState
    TmValidateQueueState --> FlowManagerThreadSpawn
    FlowManagerThreadSpawn --> FlowRecyclerThreadSpawn
    FlowRecyclerThreadSpawn --> StatsSpawnThreads
    StatsSpawnThreads --> LogFlushThreads
```

**Run Mode Architecture**

The run mode system provides different threading models:

| Run Mode | Description | Thread Model |
|----------|-------------|--------------|
| `workers` | Worker threads handle complete packet processing | Multiple independent workers |
| `autofp` | Auto flow pinned with dedicated receive/decode threads | Specialized thread roles |
| `single` | Single-threaded processing | All processing in one thread |

The `RunMode` structure defines each mode's characteristics:

- `RunModeFunc` - Function implementing the threading model
- `RunModeIsIPSEnabled` - Function determining IPS capability
- `name` - String identifier for the run mode
- `description` - Human-readable description

Sources: [src/runmodes.c:82-95](), [src/runmodes.c:409-461]()

## Subsystem Integration Framework

The core engine provides integration points for major subsystems through standardized interfaces and initialization hooks. This framework ensures consistent initialization ordering and proper resource management.

```mermaid
flowchart TD
    subgraph "Core Integration"
        GlobalsInitPreConfig["GlobalsInitPreConfig()"]
        RegisterAllModules["RegisterAllModules()"]
        InitGlobal["InitGlobal()"]
        PostConfLoadedSetup["PostConfLoadedSetup()"]
    end
    
    subgraph "Subsystem Registration"
        AppLayerSetup["AppLayerSetup()"]
        DetectEngineCtxInit["DetectEngineCtxInit()"]
        OutputRegisterLoggers["OutputRegisterLoggers()"]
        RunModeInitializeOutputs["RunModeInitializeOutputs()"]
    end
    
    GlobalsInitPreConfig --> RegisterAllModules
    RegisterAllModules --> InitGlobal
    InitGlobal --> PostConfLoadedSetup
    PostConfLoadedSetup --> AppLayerSetup
    PostConfLoadedSetup --> DetectEngineCtxInit
    PostConfLoadedSetup --> OutputRegisterLoggers
    PostConfLoadedSetup --> RunModeInitializeOutputs
```

**Module Registration System**

The engine uses a module registration system to manage thread modules (`TmModule`), output modules, and application layer parsers. Key registration functions include:

- `RegisterAllModules()` - Registers all thread modules for packet processing
- `OutputRegisterLoggers()` - Registers output and logging modules
- `AppLayerParserRegister()` - Registers application layer protocol parsers

The `TmModule` structure defines thread module interfaces:
- `Func` - Main processing function
- `ThreadInit` - Per-thread initialization
- `ThreadDeinit` - Per-thread cleanup

Sources: [src/suricata.c:947-1010](), [src/tm-modules.c:29-42](), [src/output.c:157-186]()

## Configuration and Control Flow

The engine integrates with Suricata's YAML-based configuration system and provides runtime control mechanisms through signals and control flags.

```mermaid
stateDiagram-v2
    [*] --> ConfigLoad : SCLoadYamlConfig()
    ConfigLoad --> ValidationMode : -T flag
    ConfigLoad --> NormalMode : Normal startup
    
    ValidationMode --> ConfigTest : Test configuration
    ConfigTest --> [*] : Exit after validation
    
    NormalMode --> RuntimeControl : suricata_ctl_flags
    RuntimeControl --> Shutdown : SURICATA_STOP
    RuntimeControl --> Reload : SIGHUP
    RuntimeControl --> Stats : SIGUSR2
```

**Control Flag Management**

The `suricata_ctl_flags` variable provides runtime control:

- `SURICATA_STOP` - Initiates graceful shutdown
- `SURICATA_DONE` - Indicates packet capture completion

Signal handlers update these flags to coordinate shutdown and operational state changes between threads.

Sources: [src/suricata.c:156-172](), [src/suricata.c:1012-1034](), [src/suricata.c:302-380]()

## Memory Management and Resource Allocation

The core engine implements centralized memory management patterns and resource allocation strategies that are used throughout the system.

```mermaid
flowchart LR
    subgraph "Memory Management"
        SCMalloc["SCMalloc()"]
        SCCalloc["SCCalloc()"]
        SCRealloc["SCRealloc()"] 
        SCFree["SCFree()"]
    end
    
    subgraph "Resource Pools"
        PacketPool["Packet Pool"]
        FlowPool["Flow Pool"]
        AppLayerTxPool["Transaction Pool"]
    end
    
    subgraph "Cleanup"
        GlobalsDestroy["GlobalsDestroy()"]
        OutputFreeList["OutputFreeList()"]
    end
    
    SCMalloc --> PacketPool
    SCCalloc --> FlowPool
    SCRealloc --> AppLayerTxPool
    GlobalsDestroy --> OutputFreeList
```

**Resource Management Patterns**

The engine establishes patterns for resource management that subsystems follow:

- Centralized allocation through `SC*` memory functions
- Pool-based allocation for high-frequency objects
- Standardized cleanup through `*Destroy()` functions
- Thread-local storage for per-thread resources

The `GlobalsDestroy()` function coordinates system-wide cleanup, ensuring proper resource deallocation across all subsystems.

Sources: [src/suricata.c:390-451](), [src/runmodes.c:527-597]()

---

# Page: Application Lifecycle and Run Modes

# Application Lifecycle and Run Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lib/simple/main.c](examples/lib/simple/main.c)
- [src/main.c](src/main.c)
- [src/runmodes.c](src/runmodes.c)
- [src/runmodes.h](src/runmodes.h)
- [src/suricata.c](src/suricata.c)
- [src/suricata.h](src/suricata.h)
- [src/tm-modules.c](src/tm-modules.c)
- [src/tm-threads-common.h](src/tm-threads-common.h)
- [src/util-running-modes.c](src/util-running-modes.c)
- [src/util-running-modes.h](src/util-running-modes.h)

</details>



## Purpose and Scope

This document explains Suricata's application lifecycle from startup to shutdown, the runmode dispatch system that configures different deployment scenarios, and the thread module (TM) architecture that organizes packet processing threads. 

For details on the YAML configuration system that runmodes use, see [Configuration System](#2.2). For thread management specifics including CPU affinity and parallel processing, see [Thread Management and TM Modules](#2.3).

---

## Application Lifecycle Overview

Suricata's lifecycle consists of five distinct phases that execute sequentially. The main entry point in [src/main.c:20-69]() demonstrates this flow:

```mermaid
flowchart TD
    START["main()"] --> PREINIT["SuricataPreInit()"]
    PREINIT --> PARSECMD["SCParseCommandLine()"]
    PARSECMD --> FINALIZE["SCFinalizeRunMode()"]
    FINALIZE --> INTERNAL["SCStartInternalRunMode()"]
    INTERNAL --> LOADYAML["SCLoadYamlConfig()"]
    LOADYAML --> INIT["SuricataInit()"]
    INIT --> POSTINIT["SuricataPostInit()"]
    POSTINIT --> MAINLOOP["SuricataMainLoop()"]
    MAINLOOP --> SHUTDOWN["SuricataShutdown()"]
    SHUTDOWN --> DESTROY["GlobalsDestroy()"]
    DESTROY --> END["exit()"]
    
    INTERNAL -->|"DONE/FAILED"| EARLYEXIT["Early Exit"]
```

**Sources:** [src/main.c:20-69](), [examples/lib/simple/main.c:20-65]()

### Engine Stages

The engine tracks its current stage using an atomic variable declared in [src/suricata.c:167]():

| Stage | Value | Description |
|-------|-------|-------------|
| `SURICATA_INIT` | 0 | Initialization phase - setup and configuration |
| `SURICATA_RUNTIME` | 1 | Normal operation - processing packets |
| `SURICATA_DEINIT` | 2 | Shutdown phase - cleanup and finalization |

**Sources:** [src/suricata.h:99-103](), [src/suricata.c:167]()

---

## Lifecycle Phases

### Phase 1: Pre-Initialization (`SuricataPreInit`)

The pre-initialization phase sets up the global `SCInstance` structure and initializes fundamental subsystems before any configuration is loaded.

```mermaid
flowchart LR
    PREINIT["SuricataPreInit()"] --> INITINSTANCE["SCInstanceInit()"]
    INITINSTANCE --> INITGLOBALS["GlobalsInitPreConfig()"]
    INITGLOBALS --> REGMODS["RegisterAllModules()"]
    
    INITINSTANCE --> SURI["SCInstance suricata<br/>Global instance"]
    INITGLOBALS --> TIME["TimeInit()"]
    INITGLOBALS --> THRESH["SCThresholdConfGlobalInit()"]
    INITGLOBALS --> PROTO["SCProtoNameInit()"]
    
    REGMODS --> TMREG["TmModule Registration"]
    TMREG --> NFQMOD["TmModuleReceiveNFQRegister()"]
    TMREG --> AFPMOD["TmModuleReceiveAFPRegister()"]
    TMREG --> PCAPMOD["TmModuleReceivePcapRegister()"]
    TMREG --> OTHER["... 20+ more modules"]
```

Key data structure initialized:

```c
// SCInstance structure from src/suricata.h:133-183
typedef struct SCInstance_ {
    enum SCRunModes run_mode;        // Selected runmode
    char pcap_dev[128];              // Capture device
    char *sig_file;                  // Signature file path
    char *pid_filename;              // PID file location
    bool daemon;                     // Daemon mode flag
    bool offline;                    // Offline mode flag
    // ... additional fields
} SCInstance;
```

**Sources:** [src/suricata.c:1139-1173](), [src/suricata.c:386-392](), [src/suricata.c:957-1020]()

### Phase 2: Command Line Parsing (`SCParseCommandLine`)

This phase processes command-line arguments to determine the runmode, configuration file location, and operational parameters. The function is implemented in [src/suricata.c:1651-2067]().

**Key Parameters Parsed:**

| Option | Runmode Set | Description |
|--------|-------------|-------------|
| `-r <file>` | `RUNMODE_PCAP_FILE` | Read from pcap file |
| `-i <dev>` | `RUNMODE_PCAP_DEV` | Capture from interface (pcap) |
| `--af-packet` | `RUNMODE_AFP_DEV` | AF_PACKET capture mode |
| `--af-xdp` | `RUNMODE_AFXDP_DEV` | AF_XDP capture mode |
| `-q <qid>` | `RUNMODE_NFQ` | NETFILTER_QUEUE IPS mode |
| `--dpdk` | `RUNMODE_DPDK` | DPDK high-performance mode |
| `--unix-socket` | `RUNMODE_UNIX_SOCKET` | Unix socket control mode |
| `-c <config>` | - | Configuration file path |
| `--runmode <mode>` | - | Custom runmode (workers, autofp) |

**Sources:** [src/suricata.c:1651-2067]()

### Phase 3: Runmode Finalization (`SCFinalizeRunMode`)

This phase validates the selected runmode and determines the engine mode (IDS vs IPS). Implementation is in [src/suricata.c:2226-2278]().

```mermaid
flowchart TD
    FINALIZE["SCFinalizeRunMode()"] --> CHECKMODE{"Run mode<br/>selected?"}
    CHECKMODE -->|"No"| ERROR["Return FAILED"]
    CHECKMODE -->|"Yes"| CHECKIPS["RunModeEngineIsIPS()"]
    
    CHECKIPS --> IPSCHECK{"IPS enabled?"}
    IPSCHECK -->|"Yes"| SETIPS["EngineModeSetIPS()"]
    IPSCHECK -->|"No"| SETIDS["EngineModeSetIDS()"]
    
    SETIPS --> CHECKFIREWALL{"Firewall mode?"}
    CHECKFIREWALL -->|"Yes"| SETFIREWALL["EngineModeSetFirewall()"]
    CHECKFIREWALL -->|"No"| SUCCESS
    SETIDS --> SUCCESS["Return OK"]
    SETFIREWALL --> SUCCESS
```

**Engine Modes** (from [src/suricata.h:106-112]()):
- `ENGINE_MODE_IDS`: Detection only, no packet manipulation
- `ENGINE_MODE_IPS`: Inline prevention, can drop packets
- `ENGINE_MODE_FIREWALL`: Superset of IPS mode with firewall capabilities

**Sources:** [src/suricata.c:2226-2278](), [src/runmodes.c:379-405](), [src/suricata.h:106-112]()

### Phase 4: Configuration Loading (`SCLoadYamlConfig`)

Loads the YAML configuration file and any additional configuration includes. Implemented in [src/suricata.c:1022-1044]().

```mermaid
flowchart LR
    LOAD["SCLoadYamlConfig()"] --> MAINCONF["SCConfYamlLoadFile()<br/>Main config"]
    MAINCONF --> ADDITIONAL{"Additional<br/>configs?"}
    ADDITIONAL -->|"Yes"| INCLUDES["SCConfYamlHandleInclude()<br/>Load includes"]
    ADDITIONAL -->|"No"| DONE["Return OK"]
    INCLUDES --> DONE
```

Default configuration path: `/etc/suricata/suricata.yaml` (defined in [src/suricata.h:84]())

**Sources:** [src/suricata.c:1022-1044](), [src/suricata.h:84]()

### Phase 5: Main Initialization (`SuricataInit`)

The main initialization phase performs extensive setup including loading rules, initializing the detection engine, setting up output modules, and configuring threads. Key steps from [src/suricata.c:2280-2606]():

```mermaid
flowchart TD
    INIT["SuricataInit()"] --> POSTCONF["PostConfLoadedSetup()"]
    POSTCONF --> LOADRULES["PostConfLoadedDetectSetup()"]
    
    POSTCONF --> OUTPUTS["RunModeInitializeOutputs()"]
    POSTCONF --> APPLAYER["AppLayerSetup()"]
    POSTCONF --> FLOW["FlowInitConfig()"]
    POSTCONF --> STREAM["StreamTcpInitConfig()"]
    
    LOADRULES --> DETECTCTX["DetectEngineCtxInit()"]
    DETECTCTX --> SIGREG["SigTableSetup()<br/>Register keywords"]
    DETECTCTX --> SIGLOAD["SigLoadSignatures()<br/>Load rule files"]
    SIGLOAD --> SIGGROUP["SigGroupBuild()<br/>Build signature groups"]
    
    OUTPUTS --> EVEOUT["EVE JSON Output"]
    OUTPUTS --> ALERTS["Alert Logging"]
    OUTPUTS --> FILEOUT["File Extraction"]
```

**Sources:** [src/suricata.c:2280-2606](), [src/suricata.c:2069-2164](), [src/suricata.c:2166-2224]()

### Phase 6: Post-Initialization (`SuricataPostInit`)

This phase spawns threads, waits for them to initialize, and signals readiness. Implementation in [src/suricata.c:2608-2708]():

```mermaid
flowchart TD
    POSTINIT["SuricataPostInit()"] --> DISPATCH["RunModeDispatch()<br/>Start runmode"]
    DISPATCH --> SPAWNMGMT["Spawn Management Threads"]
    
    SPAWNMGMT --> FLOWMGR["FlowManagerThreadSpawn()"]
    SPAWNMGMT --> FLOWREC["FlowRecyclerThreadSpawn()"]
    SPAWNMGMT --> BYPASS["BypassedFlowManagerThreadSpawn()"]
    SPAWNMGMT --> STATS["StatsSpawnThreads()"]
    
    FLOWMGR --> WAITREADY["TmThreadWaitOnThreadInit()<br/>Wait for threads"]
    FLOWREC --> WAITREADY
    BYPASS --> WAITREADY
    STATS --> WAITREADY
    
    WAITREADY --> NOTIFY["OnNotifyRunning()<br/>Notify systemd"]
    NOTIFY --> SETSTAGE["Set SURICATA_RUNTIME"]
```

**Sources:** [src/suricata.c:2608-2708](), [src/runmodes.c:409-461]()

### Phase 7: Main Loop (`SuricataMainLoop`)

The main loop monitors for control signals while worker threads process packets. Implemented in [src/suricata.c:2710-2779]():

```mermaid
stateDiagram-v2
    [*] --> Running
    Running --> CheckSignals: Every 100ms
    CheckSignals --> Running: No signals
    CheckSignals --> Reload: SIGHUP received
    CheckSignals --> Stop: SIGINT/SIGTERM
    CheckSignals --> DumpStats: SIGUSR2 received
    
    Reload --> DetectReload: Load new rules
    DetectReload --> Running
    
    DumpStats --> StatsOutput: Output statistics
    StatsOutput --> Running
    
    Stop --> [*]: suricata_ctl_flags & SURICATA_STOP
```

**Control Flags** (from [src/suricata.h:94-96]()):
- `SURICATA_STOP`: Gracefully stop engine after processing outstanding packets
- `SURICATA_DONE`: Packet capture has ended

**Sources:** [src/suricata.c:2710-2779](), [src/suricata.c:157-160](), [src/suricata.h:94-96]()

### Phase 8: Shutdown (`SuricataShutdown` and `GlobalsDestroy`)

Shutdown proceeds in reverse order, cleaning up all initialized subsystems:

```mermaid
flowchart TD
    SHUTDOWN["SuricataShutdown()"] --> STAGE["Set SURICATA_DEINIT"]
    STAGE --> STOP["TmThreadsStop()"]
    STOP --> CLEANUP["Thread Cleanup"]
    
    CLEANUP --> DESTROY["GlobalsDestroy()"]
    DESTROY --> THRESH["ThresholdDestroy()"]
    DESTROY --> HOST["HostShutdown()"]
    DESTROY --> HTP["HTPFreeConfig()"]
    DESTROY --> DETECT["DetectEngineClearMaster()"]
    DESTROY --> APPLAYER["AppLayerDeSetup()"]
    DESTROY --> DATASETS["DatasetsDestroy()"]
    DESTROY --> OUTPUT["OutputDeregisterAll()"]
    DESTROY --> PROTO["SCProtoNameRelease()"]
    DESTROY --> CONF["SCConfDeInit()"]
```

**Sources:** [src/suricata.c:2781-2859](), [src/suricata.c:394-455]()

---

## Runmode System

### Runmode Enumeration

Suricata supports multiple runmodes for different deployment scenarios. The `SCRunMode` enum is defined in [src/runmodes.h:27-66]():

| Runmode | Value | Description | Capture Method |
|---------|-------|-------------|----------------|
| `RUNMODE_PCAP_DEV` | 1 | Live pcap capture | libpcap |
| `RUNMODE_PCAP_FILE` | 2 | Offline pcap file | libpcap file reading |
| `RUNMODE_NFQ` | 3 | Linux NETFILTER_QUEUE | NFQ inline |
| `RUNMODE_NFLOG` | 4 | Linux NFLOG | NFLOG packet logging |
| `RUNMODE_IPFW` | 5 | FreeBSD IPFW divert | IPFW inline |
| `RUNMODE_ERF_FILE` | 6 | Endace ERF file | ERF file reading |
| `RUNMODE_DAG` | 7 | Endace DAG card | DAG hardware |
| `RUNMODE_AFP_DEV` | 8 | AF_PACKET capture | Linux AF_PACKET |
| `RUNMODE_AFXDP_DEV` | 9 | AF_XDP capture | Linux eBPF/XDP |
| `RUNMODE_NETMAP` | 10 | Netmap capture | Netmap framework |
| `RUNMODE_DPDK` | 11 | DPDK capture | DPDK poll-mode |
| `RUNMODE_LIB` | 12 | Library mode | Programmatic API |
| `RUNMODE_UNITTEST` | 13 | Unit tests | Test framework |
| `RUNMODE_UNIX_SOCKET` | 14 | Unix socket control | Command interface |
| `RUNMODE_WINDIVERT` | 15 | Windows WinDivert | Windows inline |
| `RUNMODE_PLUGIN` | 16 | Plugin-based | Custom plugin |

**Non-Capture Runmodes:**
- `RUNMODE_LIST_*`: Information display modes
- `RUNMODE_CONF_TEST`: Configuration validation
- `RUNMODE_ENGINE_ANALYSIS`: Engine analysis reports
- `RUNMODE_DUMP_*`: Configuration/feature dumps

**Sources:** [src/runmodes.h:27-66]()

### Runmode Registration and Dispatch

Runmodes are registered during initialization and dispatched based on configuration. The registration system is in [src/runmodes.c:231-252]():

```mermaid
flowchart TD
    REG["RunModeRegisterRunModes()"] --> PCAP["RunModeIdsPcapRegister()"]
    REG --> FILE["RunModeFilePcapRegister()"]
    REG --> NFQ["RunModeIpsNFQRegister()"]
    REG --> AFP["RunModeIdsAFPRegister()"]
    REG --> AFXDP["RunModeIdsAFXDPRegister()"]
    REG --> DPDK["RunModeDpdkRegister()"]
    REG --> OTHER["... other runmodes"]
    
    PCAP --> CUSTOM1["workers mode"]
    PCAP --> CUSTOM2["autofp mode"]
    PCAP --> CUSTOM3["single mode"]
    
    AFP --> CUSTOM4["workers mode"]
    AFP --> CUSTOM5["autofp mode"]
```

**Custom Modes per Runmode:**

Each runmode can have multiple "custom modes" that define threading strategies. Common custom modes:
- `workers`: Flow-based worker threads (default for most modes)
- `autofp`: Automatic flow pinning with dedicated receive threads
- `single`: Single-threaded processing (deprecated)

**Sources:** [src/runmodes.c:231-252](), [src/runmodes.c:486-519]()

### Runmode Dispatch Flow

```mermaid
sequenceDiagram
    participant Main as SuricataPostInit()
    participant Dispatch as RunModeDispatch()
    participant GetMode as RunModeGetCustomMode()
    participant RunFunc as RunModeFunc()
    participant Spawn as Thread Spawning
    
    Main->>Dispatch: runmode, custom_mode
    Dispatch->>GetMode: Lookup registered mode
    GetMode-->>Dispatch: RunMode struct
    
    Dispatch->>Dispatch: active_runmode = custom_mode
    Dispatch->>RunFunc: mode->RunModeFunc()
    
    Note over RunFunc: Setup packet acquisition<br/>Create thread modules<br/>Configure thread vars
    
    Dispatch->>Spawn: FlowManagerThreadSpawn()
    Dispatch->>Spawn: FlowRecyclerThreadSpawn()
    Dispatch->>Spawn: BypassedFlowManagerThreadSpawn()
    Dispatch->>Spawn: StatsSpawnThreads()
    Dispatch->>Spawn: TmThreadsSealThreads()
```

The dispatch function is implemented in [src/runmodes.c:409-461]().

**Sources:** [src/runmodes.c:409-461](), [src/runmodes.c:180-189](), [src/runmodes.c:296-377]()

### Determining IPS Mode

Each runmode can indicate whether it operates in IPS mode (inline packet manipulation):

```mermaid
flowchart TD
    CHECK["RunModeEngineIsIPS()"] --> GETMODE["RunModeGetCustomMode()"]
    GETMODE --> HASCHECK{"RunModeIsIPSEnabled<br/>function exists?"}
    
    HASCHECK -->|"Yes"| CALL["mode->RunModeIsIPSEnabled()"]
    HASCHECK -->|"No"| NOTIPS["Return 0 (IDS mode)"]
    
    CALL --> ISENABLED{"Returns 1?"}
    ISENABLED -->|"Yes"| DISABLEMASK["g_livedev_mask = 0<br/>Disable livedev tracking"]
    ISENABLED -->|"No"| NOTIPS
    
    DISABLEMASK --> RETIPS["Return 1 (IPS mode)"]
```

IPS-capable runmodes:
- `RUNMODE_NFQ`: Linux NETFILTER_QUEUE
- `RUNMODE_IPFW`: FreeBSD IPFW divert  
- `RUNMODE_WINDIVERT`: Windows WinDivert
- `RUNMODE_AFP_DEV`: AF_PACKET (when configured with IPS)

**Sources:** [src/runmodes.c:379-405]()

---

## Thread Module Architecture

### TmModule Structure

Thread Modules (TM) are the building blocks of Suricata's threading system. Each module represents a specific packet processing task. The `TmModule` structure is defined in [src/tm-modules.h:48-80]() (not in provided files, but referenced).

```mermaid
classDiagram
    class TmModule {
        +char *name
        +TmEcode (*Init)()
        +TmEcode (*Func)(ThreadVars*, Packet*, void*)
        +TmEcode (*ThreadInit)(ThreadVars*, void*, void**)
        +void (*ThreadDeinit)(ThreadVars*, void*)
        +TmEcode (*DeInit)()
        +void (*RegisterTests)()
    }
    
    class ThreadVars {
        +char *name
        +uint8_t type
        +TmModule *tmm
        +void *thread_data
    }
    
    TmModule "1" --> "*" ThreadVars : instantiated_by
```

### Module Registration

Thread modules are registered in [src/suricata.c:957-1020]():

```mermaid
flowchart LR
    REG["RegisterAllModules()"] --> MGR["Management Modules"]
    REG --> CAPTURE["Capture Modules"]
    REG --> DECODE["Decode Modules"]
    REG --> WORKER["Worker Modules"]
    REG --> OUTPUT["Output Modules"]
    
    MGR --> FM["TmModuleFlowManagerRegister()"]
    MGR --> FR["TmModuleFlowRecyclerRegister()"]
    MGR --> UNIX["TmModuleUnixManagerRegister()"]
    
    CAPTURE --> NFQ["TmModuleReceiveNFQRegister()"]
    CAPTURE --> AFP["TmModuleReceiveAFPRegister()"]
    CAPTURE --> PCAP["TmModuleReceivePcapRegister()"]
    CAPTURE --> DPDK["TmModuleReceiveDPDKRegister()"]
    
    DECODE --> DECNFQ["TmModuleDecodeNFQRegister()"]
    DECODE --> DECAFP["TmModuleDecodeAFPRegister()"]
    
    WORKER --> FW["TmModuleFlowWorkerRegister()"]
    
    OUTPUT --> LOGGER["TmModuleLoggerRegister()"]
    OUTPUT --> STATS["TmModuleStatsLoggerRegister()"]
```

**Sources:** [src/suricata.c:957-1020]()

### Thread Module IDs

Each registered module receives a unique ID from the `TmmId` enum in [src/tm-threads-common.h:33-77]():

| TmmId | Module Name | Purpose |
|-------|-------------|---------|
| `TMM_FLOWWORKER` | FlowWorker | Combined receive, decode, detect, output |
| `TMM_RECEIVENFQ` | ReceiveNFQ | Receive from NETFILTER_QUEUE |
| `TMM_RECEIVEAFP` | ReceiveAFP | Receive from AF_PACKET |
| `TMM_RECEIVEDPDK` | ReceiveDPDK | Receive from DPDK |
| `TMM_DECODEAFP` | DecodeAFP | Decode AF_PACKET packets |
| `TMM_FLOWMANAGER` | FlowManager | Flow timeout and cleanup |
| `TMM_FLOWRECYCLER` | FlowRecycler | Flow memory recycling |
| `TMM_STATSLOGGER` | StatsLogger | Statistics output |
| `TMM_UNIXMANAGER` | UnixManager | Unix socket command interface |

**Sources:** [src/tm-threads-common.h:33-77]()

### Module Initialization and Access

```mermaid
sequenceDiagram
    participant Init as TmModuleRunInit()
    participant Array as tmm_modules[TMM_SIZE]
    participant Module as Individual TmModule
    
    Init->>Array: Iterate all modules
    loop For each module
        Array->>Module: Check if Init != NULL
        Module-->>Init: Call module->Init()
    end
    
    Note over Init: Later, modules accessed by:
    Init->>Array: TmModuleGetByName(name)
    Array-->>Init: Return TmModule*
    Init->>Array: TmModuleGetById(id)
    Array-->>Init: Return TmModule*
```

Key functions in [src/tm-modules.c:46-132]():
- `TmModuleGetByName()`: Lookup module by name string
- `TmModuleGetById()`: Lookup module by TmmId
- `TmModuleRunInit()`: Initialize all registered modules
- `TmModuleRunDeInit()`: Deinitialize all modules

**Sources:** [src/tm-modules.c:46-132](), [src/tm-modules.c:29]()

### Thread Module Types

Modules can be categorized by their role in the packet processing pipeline:

| Type | Examples | Description |
|------|----------|-------------|
| **Capture** | ReceiveNFQ, ReceiveAFP, ReceivePCAP | Acquire packets from source |
| **Decode** | DecodeNFQ, DecodeAFP, DecodePCAP | Parse packet headers and layers |
| **Worker** | FlowWorker | Combined processing (decode + detect + output) |
| **Management** | FlowManager, FlowRecycler | Background maintenance tasks |
| **Verdict** | VerdictNFQ, VerdictIPFW | Send verdict for IPS mode |
| **Output** | Logger, StatsLogger | Write alerts and statistics |

**Sources:** [src/tm-threads-common.h:33-77]()

---

## Engine Control and Signaling

### Control Flags

The global variable `suricata_ctl_flags` (defined in [src/suricata.c:176]()) controls engine behavior:

```c
// Control flag bits from src/suricata.h:94-96
#define SURICATA_STOP    (1 << 0)   // Graceful stop
#define SURICATA_DONE    (1 << 2)   // Capture ended
```

Functions to manipulate control:
- `EngineStop()` [src/suricata.c:474-477](): Sets `SURICATA_STOP` flag
- `EngineDone()` [src/suricata.c:485-488](): Sets `SURICATA_DONE` flag

### Signal Handlers

Suricata installs signal handlers for graceful operation. Definitions in [src/suricata.c:306-383]():

```mermaid
stateDiagram-v2
    [*] --> Running
    
    Running --> SIGINTHandler: SIGINT (Ctrl+C)
    SIGINTHandler --> IncrementCount: sigint_count++
    IncrementCount --> Running: Continue processing
    
    Running --> SIGTERMHandler: SIGTERM
    SIGTERMHandler --> SetTermFlag: sigterm_count = 1
    SetTermFlag --> Running
    
    Running --> SIGHUPHandler: SIGHUP (Unix only)
    SIGHUPHandler --> SetReloadFlag: sighup_count = 1
    SetReloadFlag --> Running
    
    Running --> SIGUSR2Handler: SIGUSR2 (Unix only)
    SIGUSR2Handler --> IncrementUSR2: sigusr2_count++
    IncrementUSR2 --> Running
    
    Running --> CheckSignals: Main loop check
    CheckSignals --> [*]: Stop if flags set
```

Signal counter variables (from [src/suricata.c:157-160]()):
- `volatile sig_atomic_t sigint_count`: Interrupt count
- `volatile sig_atomic_t sighup_count`: Reload signal count
- `volatile sig_atomic_t sigterm_count`: Termination signal count
- `volatile sig_atomic_t sigusr2_count`: User signal count (stat dump)

**Sources:** [src/suricata.c:157-160](), [src/suricata.c:306-383]()

### Library Mode

Suricata can be used as a library, allowing programmatic control without main(). Example from [examples/lib/simple/main.c:20-65]():

```mermaid
flowchart TD
    START["Custom main()"] --> PREINIT["SuricataPreInit(argv[0])"]
    PREINIT --> PARSE["SCParseCommandLine(argc, argv)"]
    PARSE --> FINALIZE["SCFinalizeRunMode()"]
    FINALIZE --> INTERNAL["SCStartInternalRunMode()"]
    INTERNAL --> LOADCONF["SCLoadYamlConfig()"]
    LOADCONF --> SIGNALS["SCEnableDefaultSignalHandlers()"]
    SIGNALS --> INIT["SuricataInit()"]
    INIT --> POST["SuricataPostInit()"]
    POST --> LOOP["SuricataMainLoop()"]
    LOOP --> SHUTDOWN["SuricataShutdown()"]
    SHUTDOWN --> DESTROY["GlobalsDestroy()"]
    DESTROY --> EXIT["Custom cleanup & exit"]
```

**Key Differences in Library Mode:**
- Host application controls `main()`
- Can skip signal handler installation
- Can substitute custom configuration loading
- Allows integration with other event loops

**Sources:** [examples/lib/simple/main.c:20-65](), [src/suricata.h:226-238]()

---

## Special Runmodes

### Information Display Runmodes

Several runmodes exit immediately after displaying information, implemented in [src/util-running-modes.c:34-174]():

| Runmode | Function | Output |
|---------|----------|--------|
| `RUNMODE_LIST_KEYWORDS` | `ListKeywords()` | Available detection keywords |
| `RUNMODE_LIST_APP_LAYERS` | `ListAppLayerProtocols()` | Supported app-layer protocols |
| `RUNMODE_LIST_RULE_PROTOS` | `ListRuleProtocols()` | Protocols usable in rules |
| `RUNMODE_LIST_APP_LAYER_HOOKS` | `ListAppLayerHooks()` | Available app-layer hooks |
| `RUNMODE_LIST_APP_LAYER_FRAMES` | `ListAppLayerFrames()` | Available frame types |
| `RUNMODE_LIST_RUNMODES` | `RunModeListRunmodes()` | Available runmodes and custom modes |

These runmodes follow a pattern:
1. Set engine mode to IDS: `EngineModeSetIDS()`
2. Load minimal configuration
3. Initialize required subsystems (MpmTableSetup, AppLayerSetup, SigTableSetup)
4. Output requested information
5. Return `TM_ECODE_DONE`

**Sources:** [src/util-running-modes.c:34-174](), [src/runmodes.c:257-294]()

### Unix Socket Mode

`RUNMODE_UNIX_SOCKET` enables runtime control without packet capture. It starts the Unix socket command interface thread but skips spawning management threads initially. These are spawned dynamically when a pcap file or interface is specified via socket commands.

**Sources:** [src/runmodes.c:450-460]()

---

## Summary

The application lifecycle follows a strictly ordered sequence from pre-initialization through shutdown, with clear separation between configuration loading, subsystem initialization, runtime operation, and cleanup. The runmode system provides flexibility in deployment scenarios while maintaining a consistent thread module architecture. Control flow is managed through atomic stage variables and signal-safe flag variables, enabling graceful shutdown and runtime reconfiguration.

**Sources:** [src/suricata.c:1-2859](), [src/runmodes.c:1-1066](), [src/suricata.h:1-256](), [src/runmodes.h:1-113](), [src/main.c:1-70](), [examples/lib/simple/main.c:1-66](), [src/tm-modules.c:1-218](), [src/tm-threads-common.h:1-95](), [src/util-running-modes.c:1-175]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/userguide/capture-hardware/ebpf-xdp.rst](doc/userguide/capture-hardware/ebpf-xdp.rst)
- [doc/userguide/configuration/suricata-yaml.rst](doc/userguide/configuration/suricata-yaml.rst)
- [doc/userguide/performance/high-performance-config.rst](doc/userguide/performance/high-performance-config.rst)
- [doc/userguide/performance/ignoring-traffic.rst](doc/userguide/performance/ignoring-traffic.rst)
- [doc/userguide/performance/tuning-considerations.rst](doc/userguide/performance/tuning-considerations.rst)
- [doc/userguide/upgrade.rst](doc/userguide/upgrade.rst)
- [rules/dnp3-events.rules](rules/dnp3-events.rules)
- [src/app-layer-dnp3.c](src/app-layer-dnp3.c)
- [src/app-layer-dnp3.h](src/app-layer-dnp3.h)
- [suricata.yaml.in](suricata.yaml.in)

</details>



Suricata uses a YAML-based configuration system centered around `suricata.yaml`. This document covers the structure of the configuration file, network variables, capture settings, protocol configurations, detection engine tuning, and configuration processing.

## Configuration File Structure

The `suricata.yaml` file is the main configuration file, generated from `suricata.yaml.in` during the build process with variable substitution (e.g., `@e_logdir@`, `@PACKAGE_VERSION@`).

**Main Configuration File Structure**

```mermaid
graph TB
    subgraph "suricata.yaml.in Template"
        TEMPLATE["Template Variables<br/>@e_logdir@, @PACKAGE_VERSION@<br/>@pfring_comment@"]
        VERSION["suricata-version: @MAJOR_MINOR@"]
    end
    
    subgraph "Core Sections"
        VARS["vars:<br/>address-groups<br/>port-groups"]
        GLOBAL["Global Settings<br/>default-log-dir<br/>max-pending-packets<br/>default-packet-size"]
        STATS_CONF["stats:<br/>enabled, interval<br/>decoder-events, stream-events"]
        PLUGINS["plugins:<br/>pfring.so, napatech.so<br/>ndpi.so"]
    end
    
    subgraph "Operational Sections"
        OUTPUTS["outputs:<br/>fast, eve-log, pcap-log<br/>alert-debug, stats<br/>file-store, tls-store"]
        LOGGING["logging:<br/>default-log-level<br/>default-log-format<br/>outputs: console, file, syslog"]
        CAPTURE["Capture Configuration<br/>af-packet, af-xdp<br/>dpdk, pcap"]
        DETECT_CONF["detect:<br/>profile, custom-values<br/>sgh-mpm-context<br/>inspection-recursion-limit"]
    end
    
    subgraph "Protocol Configuration"
        APP_LAYER["app-layer:<br/>protocols section<br/>DNP3, HTTP, TLS, SSH"]
        STREAM["stream:<br/>memcap, bypass<br/>reassembly settings"]
        FLOW["flow:<br/>memcap, hash-size<br/>prealloc, emergency-recovery"]
    end
    
    TEMPLATE --> VERSION
    VERSION --> VARS
    VERSION --> GLOBAL
    VERSION --> STATS_CONF
    VERSION --> PLUGINS
    
    GLOBAL --> OUTPUTS
    GLOBAL --> LOGGING
    GLOBAL --> CAPTURE
    GLOBAL --> DETECT_CONF
    
    DETECT_CONF --> APP_LAYER
    DETECT_CONF --> STREAM
    DETECT_CONF --> FLOW
```

**Key Configuration Components**

| Component | Location | Purpose |
|-----------|----------|---------|
| `vars` | Lines 15-53 | Network address and port group definitions |
| `default-log-dir` | Line 62 | Base directory for all log output |
| `stats` | Lines 65-79 | Global statistics collection settings |
| `plugins` | Lines 82-86 | Dynamically loaded capture plugins |
| `outputs` | Lines 89-591 | Alert and event logging configuration |
| `logging` | Lines 605-650 | Engine operational logging |
| `af-packet` | Lines 661-746 | Linux AF_PACKET capture settings |
| `detect` | Lines 684-746 | Detection engine parameters |

Sources: [suricata.yaml.in:1-100](), [suricata.yaml.in:8-10](), [doc/userguide/configuration/suricata-yaml.rst:1-50]()

## Network Variables and Address Groups

The `vars` section defines network address groups and port groups used in rule matching. These variables are referenced in rules using the `$VARIABLE` syntax.

**Network Variable Configuration**

```yaml
vars:
  address-groups:
    HOME_NET: "[192.168.0.0/16,10.0.0.0/8,172.16.0.0/12]"
    EXTERNAL_NET: "!$HOME_NET"
    HTTP_SERVERS: "$HOME_NET"
    SMTP_SERVERS: "$HOME_NET"
    SQL_SERVERS: "$HOME_NET"
    DNS_SERVERS: "$HOME_NET"
    TELNET_SERVERS: "$HOME_NET"
    AIM_SERVERS: "$EXTERNAL_NET"
    DC_SERVERS: "$HOME_NET"
    DNP3_SERVER: "$HOME_NET"
    DNP3_CLIENT: "$HOME_NET"
    MODBUS_CLIENT: "$HOME_NET"
    MODBUS_SERVER: "$HOME_NET"
    ENIP_CLIENT: "$HOME_NET"
    ENIP_SERVER: "$HOME_NET"
  
  port-groups:
    HTTP_PORTS: "80"
    SHELLCODE_PORTS: "!80"
    ORACLE_PORTS: 1521
    SSH_PORTS: 22
    DNP3_PORTS: 20000
    MODBUS_PORTS: 502
    FILE_DATA_PORTS: "[$HTTP_PORTS,110,143]"
    FTP_PORTS: 21
    GENEVE_PORTS: 6081
    VXLAN_PORTS: 4789
    TEREDO_PORTS: 3544
    SIP_PORTS: "[5060, 5061]"
```

Address groups support CIDR notation, negation (`!`), and variable references (`$`). Port groups can be single ports, lists (`[80,443]`), or ranges.

**Industrial Protocol Variables**

Industrial control system (ICS) protocols have dedicated address and port variables:

| Protocol | Server Variable | Client Variable | Port Variable | Default Port |
|----------|----------------|----------------|---------------|--------------|
| DNP3 | `DNP3_SERVER` | `DNP3_CLIENT` | `DNP3_PORTS` | 20000 |
| Modbus | `MODBUS_SERVER` | `MODBUS_CLIENT` | `MODBUS_PORTS` | 502 |
| ENIP | `ENIP_SERVER` | `ENIP_CLIENT` | N/A | 44818 |

Sources: [suricata.yaml.in:15-53](), [doc/userguide/configuration/suricata-yaml.rst:14-53]()

## Global Engine Settings

**Performance and Memory Settings**

```yaml
max-pending-packets: 1024
default-packet-size: 1514
default-log-dir: @e_logdir@

run-as:
  user: suri
  group: suri

pid-file: /var/run/suricata.pid

action-order:
  - pass
  - drop
  - reject
  - alert
```

| Setting | Purpose | Default | Tuning Guidance |
|---------|---------|---------|-----------------|
| `max-pending-packets` | Simultaneous packet processing limit | 1024 | Set to 10000+ for high throughput. Memory usage: `threads × max-pending-packets × (packet-size + 750 bytes)` |
| `default-packet-size` | Expected packet size | 1514 | Set to MTU + headers. Larger packets reduce performance |
| `action-order` | Rule action priority | pass, drop, reject, alert | Controls which action takes precedence |
| `packet-alert-max` | Maximum alerts per packet | 15 | Increase if seeing `alert_queue_overflow` |

Sources: [suricata.yaml.in:11-163](), [doc/userguide/configuration/suricata-yaml.rst:11-163](), [doc/userguide/performance/tuning-considerations.rst:1-50]()

## Statistics Configuration

The global `stats` section controls counter collection, interval, and exception policy tracking.

```yaml
stats:
  enabled: yes
  interval: 8
  decoder-events: true
  decoder-events-prefix: "decoder.event"
  stream-events: false
  exception-policy:
    per-app-proto-errors: false
```

**Statistics Output Locations**

- `stats.log` - Text file with counter values at configured interval
- `eve.json` - JSON `stats` event type when enabled in outputs
- Unix socket - Via `iface-stat` and `iface-bypassed-stats` commands

The `decoder-events` setting creates separate counters for each decoder event type (e.g., `decoder.event.ipv4.pkt_too_small`). The `decoder-events-prefix` changed from `decoder` to `decoder.event` in Suricata 5.0 to avoid naming conflicts.

Sources: [suricata.yaml.in:65-79](), [doc/userguide/configuration/suricata-yaml.rst:297-351]()

## Capture Configuration

Suricata supports multiple packet capture methods, each with distinct configuration sections.

**AF_PACKET Configuration (Linux)**

```yaml
af-packet:
  - interface: eth0
    threads: auto
    cluster-id: 99
    cluster-type: cluster_flow
    defrag: yes
    mmap-locked: yes
    tpacket-v3: yes
    ring-size: 200000
    block-size: 1048576
    use-emergency-flush: yes
    buffer-size: 32768
    disable-promisc: no
    checksum-checks: kernel
    bpf-filter: port 80 or udp
    copy-mode: ips
    copy-iface: eth1
    ebpf-filter-file: /usr/libexec/suricata/ebpf/bypass_filter.bpf
    bypass: yes
    xdp-mode: driver
    xdp-filter-file: /usr/libexec/suricata/ebpf/xdp_filter.bpf
```

**AF_PACKET Parameters**

| Parameter | Purpose | Values | Performance Impact |
|-----------|---------|--------|-------------------|
| `cluster-type` | Load balancing method | `cluster_flow`, `cluster_cpu`, `cluster_qm`, `cluster_ebpf` | Critical for multi-threading |
| `tpacket-v3` | Packet capture version | `yes`/`no` | v3 recommended for IDS, v2 for IPS |
| `ring-size` | Buffer size per thread | Integer (packets) | Memory: `threads × ring-size × (packet-size + 750)` |
| `block-size` | TPACKET_V3 block size | Bytes (power of 2) | Default 131072, must contain full defragmented packets |
| `defrag` | Kernel-level defragmentation | `yes`/`no` | Not recommended for inline with `cluster_flow` |

**XDP/eBPF Integration**

```yaml
af-packet:
  - interface: eth0
    xdp-mode: driver
    xdp-filter-file: /usr/libexec/suricata/ebpf/xdp_filter.bpf
    xdp-cpu-redirect: ["1-17"]
    bypass: yes
    use-percpu-hash: no
    pinned-maps: true
    pinned-maps-name: ipv4_drop
```

XDP modes: `driver` (NIC driver), `hw` (hardware offload), `soft` (software/kernel). Hardware bypass requires NIC support (e.g., Netronome).

Sources: [suricata.yaml.in:661-746](), [doc/userguide/capture-hardware/ebpf-xdp.rst:1-100](), [doc/userguide/performance/high-performance-config.rst:23-133]()

**AF_XDP Configuration**

```yaml
af-xdp:
  - interface: default
    threads: auto
    disable-promisc: false
    force-xdp-mode: none
    force-bind-mode: none
    mem-unaligned: no
    enable-busy-poll: yes
    busy-poll-time: 20
    busy-poll-budget: 64
    gro-flush-timeout: 2000000
    napi-defer-hard-irq: 2
```

AF_XDP provides zero-copy packet capture with XDP integration. Requires Linux 4.18+.

Sources: [suricata.yaml.in:748-796]()

**DPDK Configuration**

```yaml
dpdk:
  eal-params:
    proc-type: primary
  
  interfaces:
    - interface: 0000:3b:00.0
      threads: auto
      promisc: true
      multicast: true
      checksum-checks: true
      checksum-checks-offload: true
      mtu: 1500
      vlan-strip-offload: false
      mempool-size: auto
      mempool-cache-size: auto
      rx-descriptors: auto
      tx-descriptors: auto
      copy-mode: none
      copy-iface: none
```

DPDK uses PCIe addresses for interface identification. The `auto` settings (new in 8.0) automatically calculate memory pool and descriptor sizes based on available resources.

Sources: [suricata.yaml.in:798-834](), [doc/userguide/upgrade.rst:191-206]()

## Detection Engine Configuration

The `detect` section controls signature grouping, pattern matching, and inspection behavior.

**Detection Engine Settings**

```yaml
detect:
  profile: medium
  custom-values:
    toclient-groups: 3
    toserver-groups: 25
  sgh-mpm-context: auto
  inspection-recursion-limit: 3000
  stream-tx-log-limit: 4
  guess-applayer-tx: no
  prefilter:
    default: mpm
  grouping:
    tcp-priority-ports: 53, 80, 139, 443, 445, 1433, 3306, 3389, 6666, 6667, 8080
    udp-priority-ports: 53, 135, 5060
```

**Detection Profiles**

| Profile | Description | Memory | Performance | Default Group Sizes |
|---------|-------------|--------|-------------|---------------------|
| `low` | Minimal memory usage | Low | Lower | Small groups, more merging |
| `medium` | Balanced (default) | Medium | Good | Balanced grouping |
| `high` | Best performance | Higher | Best | Larger groups (75 default) |
| `custom` | User-defined | Variable | Variable | Set via `custom-values` |

**Pattern Matcher Configuration**

```yaml
mpm-algo: ac
detect:
  sgh-mpm-context: auto
```

| Algorithm | Description | Use Case | `sgh-mpm-context` Default |
|-----------|-------------|----------|---------------------------|
| `ac` | Aho-Corasick | Basic pattern matching | `single` |
| `ac-ks` | AC Ken Steele variant | Better than `ac` on commodity hardware | `single` |
| `hs` | Hyperscan | Best performance (Intel/AMD x86-64) | `single` |

Setting `sgh-mpm-context: full` gives each signature group its own MPM context. This improves performance with `ac`/`ac-ks` but not recommended for `hs` (increases startup time).

**Prefilter Engine Configuration**

```yaml
detect:
  prefilter:
    default: mpm
```

Values: `mpm` (MPM only), `auto` (engine selects), or specific keyword. Prefiltering reduces inspection by early elimination of non-matching signatures.

Sources: [doc/userguide/configuration/suricata-yaml.rst:654-803](), [doc/userguide/performance/tuning-considerations.rst:20-63]()

## Protocol Configuration

Application layer protocols are configured in the `app-layer` section with per-protocol settings.

**Protocol Configuration Structure**

```yaml
app-layer:
  protocols:
    http:
      enabled: yes
      memcap: 64mb
    tls:
      enabled: yes
      detection-ports:
        dp: 443
      encryption-handling: default
    ssh:
      enabled: yes
      encryption-handling: default
      hassh: yes
    dns:
      enabled: yes
      tcp:
        enabled: yes
      udp:
        enabled: yes
    dnp3:
      enabled: yes
      detection-ports:
        dp: 20000
      max-tx: 32
      max-points: 16384
      max-objects: 2048
```

**DNP3 Protocol Configuration**

DNP3 is an industrial control system (ICS) protocol with specific configuration options:

```yaml
app-layer:
  protocols:
    dnp3:
      enabled: no
      detection-ports:
        dp: 20000
      max-tx: 32
      max-points: 16384
      max-objects: 2048
```

| Setting | Purpose | Default | Range |
|---------|---------|---------|-------|
| `max-tx` | Maximum unreplied requests | 32 | 1-65535 |
| `max-points` | Maximum points per message | 16384 | 1-∞ |
| `max-objects` | Maximum objects per message | 2048 | 1-∞ |

The DNP3 parser generates decoder events for protocol violations:

- `DNP3_DECODER_EVENT_FLOODED` - Request flood detected (exceeds `max-tx`)
- `DNP3_DECODER_EVENT_TOO_MANY_POINTS` - Message exceeds `max-points`
- `DNP3_DECODER_EVENT_TOO_MANY_OBJECTS` - Message exceeds `max-objects`
- `DNP3_DECODER_EVENT_BAD_LINK_CRC` - Invalid link layer CRC
- `DNP3_DECODER_EVENT_BAD_TRANSPORT_CRC` - Invalid transport CRC

Sources: [src/app-layer-dnp3.c:86-111](), [src/app-layer-dnp3.h:106-115](), [rules/dnp3-events.rules:1-39]()

**Encryption Handling**

```yaml
app-layer:
  protocols:
    tls:
      encryption-handling: bypass
    ssh:
      encryption-handling: bypass
    quic:
      encryption-handling: bypass
```

Values: `default` (track but continue), `bypass` (stop processing after handshake), `full` (inspect encrypted data). Bypass reduces CPU usage for encrypted traffic.

Sources: [doc/userguide/upgrade.rst:42-44](), [doc/userguide/upgrade.rst:207-214](), [doc/userguide/performance/ignoring-traffic.rst:73-85]()

## JSON Schema and Event Structure

The EVE JSON output follows a strict schema definition that ensures consistent event structure across all event types and facilitates integration with external tools.

**EVE JSON Event Schema Structure**

```mermaid
graph TB
    subgraph "Common Event Fields"
        TIMESTAMP["timestamp<br/>ISO 8601 format"]
        FLOW_ID["flow_id<br/>Flow correlation ID"]
        EVENT_TYPE["event_type<br/>alert, http, dns, etc."]
        NET_TUPLE["Network Tuple<br/>src_ip, dest_ip, src_port, dest_port"]
    end
    
    subgraph "Alert Event Schema"
        ALERT_ACTION["action<br/>allowed, blocked"]
        ALERT_SIG["signature_id, gid, rev<br/>Rule identification"]
        ALERT_META["metadata<br/>Rule metadata fields"]
        ALERT_CAT["category, severity<br/>Classification info"]
    end
    
    subgraph "HTTP Event Schema"  
        HTTP_HOST["hostname<br/>HTTP Host header"]
        HTTP_METHOD["http_method<br/>GET, POST, etc."]
        HTTP_URL["url<br/>Request URI"]
        HTTP_STATUS["status<br/>Response code"]
        HTTP_HEADERS["request_headers, response_headers<br/>Header arrays"]
    end
    
    subgraph "DNS Event Schema"
        DNS_QUERY["query<br/>Domain name queried"]
        DNS_QTYPE["qtype<br/>Query type (A, AAAA, etc.)"]
        DNS_RESPONSE["response<br/>Answer records"]
        DNS_RCODE["rcode<br/>Response code"]
    end
    
    subgraph "Schema Validation"
        JSON_VALIDATOR["JSON Schema Validator<br/>schema.json compliance"]
        TYPE_CHECKER["Type Checker<br/>String, integer, boolean"]
        REQUIRED_FIELDS["Required Fields Check<br/>timestamp, event_type"]
        OPTIONAL_FIELDS["Optional Fields Check<br/>Conditional validation"]
    end
    
    TIMESTAMP --> JSON_VALIDATOR
    FLOW_ID --> JSON_VALIDATOR
    EVENT_TYPE --> JSON_VALIDATOR
    NET_TUPLE --> JSON_VALIDATOR
    
    ALERT_ACTION --> TYPE_CHECKER
    ALERT_SIG --> TYPE_CHECKER
    HTTP_HOST --> TYPE_CHECKER
    HTTP_METHOD --> TYPE_CHECKER
    DNS_QUERY --> TYPE_CHECKER
    DNS_QTYPE --> TYPE_CHECKER
    
    JSON_VALIDATOR --> REQUIRED_FIELDS
    TYPE_CHECKER --> OPTIONAL_FIELDS
    
    REQUIRED_FIELDS --> OPTIONAL_FIELDS
```

**Core Schema Elements**

The JSON schema defines required and optional fields for each event type:

| Field Category | Required | Purpose |
|----------------|----------|---------|
| `timestamp` | Yes | Event occurrence time in ISO 8601 format |
| `flow_id` | Yes | 64-bit flow correlation identifier |
| `event_type` | Yes | Event classification (alert, http, dns, etc.) |
| `src_ip`, `dest_ip` | Conditional | Network addressing (when applicable) |
| `app_proto` | Optional | Application layer protocol detected |

**Alert Schema Validation**

Alert events follow a strict schema with validation rules:

```json
"alert": {
  "type": "object",
  "properties": {
    "action": {"type": "string"},
    "gid": {"type": "integer"},
    "signature_id": {"type": "integer"},
    "rev": {"type": "integer"},
    "signature": {"type": "string"},
    "category": {"type": "string"},
    "severity": {"type": "integer"},
    "metadata": {
      "type": "object",
      "additionalProperties": true
    }
  }
}
```

**Configuration Schema Integration**

The schema validation system integrates with the configuration system to ensure output consistency and enable validation of custom field configurations.

Sources: [etc/schema.json:1-500](), [doc/userguide/output/eve/eve-json-format.rst:1-100](), [suricata.yaml.in:180-400]()

---

# Page: Thread Management and TM Modules

# Thread Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lib/simple/main.c](examples/lib/simple/main.c)
- [src/main.c](src/main.c)
- [src/runmodes.c](src/runmodes.c)
- [src/runmodes.h](src/runmodes.h)
- [src/suricata.c](src/suricata.c)
- [src/suricata.h](src/suricata.h)
- [src/tm-modules.c](src/tm-modules.c)
- [src/tm-threads-common.h](src/tm-threads-common.h)
- [src/util-running-modes.c](src/util-running-modes.c)
- [src/util-running-modes.h](src/util-running-modes.h)

</details>



This document covers Suricata's thread management system, including thread creation, lifecycle management, CPU affinity, packet processing pipelines, and thread-local resource management. The TmThreads framework provides the foundation for Suricata's concurrent architecture.

For information about packet processing pipelines, see [Packet Processing Pipeline](#3). For configuration of thread-related settings, see [Configuration System](#2.1).

## Overview

Suricata's thread management system provides a multi-layered architecture that coordinates packet processing, management tasks, and system control through runmodes, thread modules (TMM), and the ThreadVars framework. The system determines threading architecture through runmodes, registers processing functions through thread modules, and manages execution through ThreadVars structures.

**Multi-Threaded Architecture Overview**

```mermaid
graph TB
    subgraph "Runmode Layer"
        RunModeDispatch["RunModeDispatch()"] --> RunModeFunc["RunModeFunc()"]
        RunModeFunc --> ThreadSpawn["Thread Spawning"]
    end
    
    subgraph "Thread Module Layer"
        RegisterAllModules["RegisterAllModules()"] --> TMM_MODULES["tmm_modules[]"]
        TMM_MODULES --> TmModuleGetByName["TmModuleGetByName()"]
    end
    
    subgraph "Thread Execution Layer"
        ThreadVars["ThreadVars"] --> TmSlots["TmSlot Pipeline"]
        ThreadVars --> PacketLoop["Packet Processing Loop"]
        ThreadVars --> MgmtLoop["Management Loop"]
    end
    
    subgraph "Management Threads"
        FlowManagerThreadSpawn["FlowManagerThreadSpawn()"]
        FlowRecyclerThreadSpawn["FlowRecyclerThreadSpawn()"]
        StatsSpawnThreads["StatsSpawnThreads()"]
    end
    
    RunModeDispatch --> RegisterAllModules
    ThreadSpawn --> ThreadVars
    TmModuleGetByName --> TmSlots
    ThreadSpawn --> FlowManagerThreadSpawn
    ThreadSpawn --> FlowRecyclerThreadSpawn
    ThreadSpawn --> StatsSpawnThreads
```

Sources: [src/runmodes.c:409-461](), [src/suricata.c:947-1010](), [src/tm-modules.c:29-80]()

## ThreadVars Structure

The `ThreadVars` structure is the central data structure for thread management, containing all thread-specific state and configuration.

### Core Thread Properties

| Field | Type | Purpose |
|-------|------|---------|
| `t` | `pthread_t` | POSIX thread handle |
| `tm_func` | `void *(*)(void *)` | Thread function pointer |
| `name` | `char[16]` | Thread name identifier |
| `type` | `uint8_t` | Thread type (TVT_PPT, TVT_MGMT, TVT_CMD) |
| `id` | `int` | Unique thread ID |
| `flags` | `SC_ATOMIC_DECLARE(uint32_t)` | Thread state flags |

### Thread Processing Pipeline

```mermaid
graph LR
    subgraph "ThreadVars Pipeline"
        INQ["inq<br/>Input Queue"] --> TMQH_IN["tmqh_in<br/>Input Handler"]
        TMQH_IN --> SLOTS["tm_slots<br/>Processing Slots"]
        SLOTS --> TMQH_OUT["tmqh_out<br/>Output Handler"]
        TMQH_OUT --> OUTQ["outq<br/>Output Queue"]
    end
    
    subgraph "TmSlot Chain"
        SLOT1["TmSlot"] --> SLOT2["TmSlot"]
        SLOT2 --> SLOT3["TmSlot"]
    end
    
    SLOTS --> SLOT1
    
    subgraph "Special Queues"
        DECODE_PQ["decode_pq<br/>Decode Queue"]
        STREAM_PQ["stream_pq<br/>Stream Queue"]
        FLOW_QUEUE["flow_queue<br/>Flow Queue"]
    end
    
    SLOTS --> DECODE_PQ
    SLOTS --> STREAM_PQ
    SLOTS --> FLOW_QUEUE
```

Sources: [src/threadvars.h:90-118](), [src/tm-threads.h:53-79]()

## Runmodes and Threading Architecture

Runmodes determine Suricata's threading architecture by defining how packet capture, processing, and output are organized across threads. The runmode system controls thread creation patterns and processing pipelines.

### Runmode Types and Threading Models

| Runmode | Threading Model | Description |
|---------|-----------------|-------------|
| `RUNMODE_PCAP_DEV` | Live capture modes | Packet capture from network interfaces |
| `RUNMODE_PCAP_FILE` | Offline processing | File-based packet processing |
| `RUNMODE_AFP_DEV` | AF_PACKET capture | High-performance Linux packet capture |
| `RUNMODE_NFQ` | Netfilter queue | Inline IPS processing |
| `RUNMODE_UNIX_SOCKET` | Control interface | Management and control operations |

### Runmode Dispatch and Thread Creation

```mermaid
graph TD
    subgraph "Runmode Selection"
        SCRunmodeGet["SCRunmodeGet()"] --> RunModeGetConfOrDefault["RunModeGetConfOrDefault()"]
        RunModeGetConfOrDefault --> RunModeGetCustomMode["RunModeGetCustomMode()"]
    end
    
    subgraph "Thread Architecture Setup"
        RunModeDispatch["RunModeDispatch()"] --> RunModeFunc["mode->RunModeFunc()"]
        RunModeFunc --> TmValidateQueueState["TmValidateQueueState()"]
    end
    
    subgraph "Management Thread Spawning"
        TmValidateQueueState --> FlowManagerThreadSpawn["FlowManagerThreadSpawn()"]
        FlowManagerThreadSpawn --> FlowRecyclerThreadSpawn["FlowRecyclerThreadSpawn()"]
        FlowRecyclerThreadSpawn --> StatsSpawnThreads["StatsSpawnThreads()"]
        StatsSpawnThreads --> TmThreadsSealThreads["TmThreadsSealThreads()"]
    end
    
    subgraph "Custom Modes"
        workers["workers"] --> WorkersMode["Multi-threaded workers"]
        autofp["autofp"] --> AutofpMode["Auto flow pinning"]
        single["single"] --> SingleMode["Single threaded"]
    end
    
    RunModeGetCustomMode --> workers
    RunModeGetCustomMode --> autofp
    RunModeGetCustomMode --> single
```

Sources: [src/runmodes.c:296-376](), [src/runmodes.c:409-461](), [src/runmodes.h:27-64]()

## Thread Module System

The Thread Module (TMM) system provides a registry of processing functions that can be dynamically assigned to threads based on runmode requirements.

### Thread Module Registration

```c
// Thread Module IDs from tm-threads-common.h
typedef enum {
    TMM_FLOWWORKER,           // Flow processing worker
    TMM_RECEIVENFQ,           // NFQ packet receiver  
    TMM_VERDICTNFQ,           // NFQ verdict sender
    TMM_RECEIVEPCAP,          // PCAP packet receiver
    TMM_DECODEPCAP,           // PCAP packet decoder
    TMM_RECEIVEAFP,           // AF_PACKET receiver
    TMM_DECODEAFP,            // AF_PACKET decoder
    TMM_FLOWMANAGER,          // Flow lifecycle manager
    TMM_FLOWRECYCLER,         // Flow memory recycler
    TMM_STATSLOGGER,          // Statistics logger
    TMM_SIZE                  // Total module count
} TmmId;
```

### Thread Module Registration Process

```mermaid
graph TD
    subgraph "Module Registration"
        RegisterAllModules["RegisterAllModules()"] --> TmModuleReceiveNFQRegister["TmModuleReceiveNFQRegister()"]
        RegisterAllModules --> TmModuleFlowManagerRegister["TmModuleFlowManagerRegister()"]
        RegisterAllModules --> TmModuleReceiveAFPRegister["TmModuleReceiveAFPRegister()"]
        RegisterAllModules --> TmModuleFlowWorkerRegister["TmModuleFlowWorkerRegister()"]
    end
    
    subgraph "Module Storage"
        TmModuleReceiveNFQRegister --> tmm_modules["tmm_modules[TMM_RECEIVENFQ]"]
        TmModuleFlowManagerRegister --> tmm_modules2["tmm_modules[TMM_FLOWMANAGER]"]
        TmModuleReceiveAFPRegister --> tmm_modules3["tmm_modules[TMM_RECEIVEAFP]"]
        TmModuleFlowWorkerRegister --> tmm_modules4["tmm_modules[TMM_FLOWWORKER]"]
    end
    
    subgraph "Module Lookup"
        TmModuleGetByName["TmModuleGetByName()"] --> tmm_modules
        TmModuleGetById["TmModuleGetById()"] --> tmm_modules
    end
    
    subgraph "Thread Creation"
        TmModuleGetByName --> TmThreadCreatePacketHandler["TmThreadCreatePacketHandler()"]
        TmModuleGetByName --> TmThreadCreateMgmtThreadByName["TmThreadCreateMgmtThreadByName()"]
    end
```

Sources: [src/suricata.c:947-1010](), [src/tm-modules.c:46-101](), [src/tm-threads-common.h:33-77]()

## Thread Types and Creation

Suricata supports multiple thread types, each with specific creation functions and purposes determined by the runmode and thread module system.

### Thread Type Definitions

```c
// Thread types from tm-threads-common.h
TVT_PPT    // Packet Processing Thread
TVT_MGMT   // Management Thread  
TVT_CMD    // Command Thread
```

### Thread Creation Functions

| Function | Purpose | Thread Type |
|----------|---------|-------------|
| `TmThreadCreatePacketHandler` | Creates packet processing threads | TVT_PPT |
| `TmThreadCreateMgmtThread` | Creates management threads | TVT_MGMT |
| `TmThreadCreateMgmtThreadByName` | Creates management threads by module name | TVT_MGMT |
| `TmThreadCreateCmdThreadByName` | Creates command threads by module name | TVT_CMD |

### Management Thread Spawning

```mermaid
graph TD
    subgraph "Engine Initialization"
        SuricataPostInit["SuricataPostInit()"] --> RunModeDispatch["RunModeDispatch()"]
        RunModeDispatch --> RunModeFunc["Runmode Function"]
    end
    
    subgraph "Core Management Threads"
        RunModeFunc --> FlowManagerThreadSpawn["FlowManagerThreadSpawn()"]
        FlowManagerThreadSpawn --> FlowRecyclerThreadSpawn["FlowRecyclerThreadSpawn()"]
        FlowRecyclerThreadSpawn --> BypassedFlowManagerThreadSpawn["BypassedFlowManagerThreadSpawn()"]
    end
    
    subgraph "Statistics and Logging"
        BypassedFlowManagerThreadSpawn --> StatsSpawnThreads["StatsSpawnThreads()"]
        StatsSpawnThreads --> LogFlushThreads["LogFlushThreads()"]
    end
    
    subgraph "Thread Names"
        FlowManagerThreadSpawn --> thread_name_flow_mgr["thread_name_flow_mgr: 'FM'"]
        FlowRecyclerThreadSpawn --> thread_name_flow_rec["thread_name_flow_rec: 'FR'"]
        StatsSpawnThreads --> thread_name_counter_stats["thread_name_counter_stats: 'CS'"]
    end
```

Sources: [src/runmodes.c:450-460](), [src/runmodes.h:66-78]()

## Thread State Management

Thread states are managed through atomic flags that control thread lifecycle and behavior.

### Thread State Flags

| Flag | Value | Purpose |
|------|-------|---------|
| `THV_INIT_DONE` | BIT_U32(1) | Thread initialization completed |
| `THV_PAUSE` | BIT_U32(2) | Request thread to pause |
| `THV_PAUSED` | BIT_U32(3) | Thread is currently paused |
| `THV_KILL` | BIT_U32(4) | Request thread shutdown |
| `THV_FAILED` | BIT_U32(5) | Thread encountered error |
| `THV_CLOSED` | BIT_U32(6) | Thread cleanup completed |
| `THV_RUNNING` | BIT_U32(13) | Thread is actively running |

### Thread State Transitions

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Initializing : spawn
    Initializing --> Paused : THV_PAUSE
    Paused --> Running : unpause
    Initializing --> Running : THV_INIT_DONE
    Running --> Paused : THV_PAUSE
    Running --> ShuttingDown : THV_KILL
    ShuttingDown --> DeInit : THV_RUNNING_DONE
    DeInit --> Closed : THV_CLOSED
    Closed --> [*]
    
    Running --> Failed : THV_FAILED
    Failed --> ShuttingDown
```

Sources: [src/threadvars.h:35-56](), [src/tm-threads.c:93-112]()

## TmSlot Processing Pipeline

The `TmSlot` structure represents individual processing stages within a thread's pipeline.

### TmSlot Structure

```c
typedef struct TmSlot_ {
    union {
        TmSlotFunc SlotFunc;                    // Packet processing function
        TmEcode (*PktAcqLoop)(ThreadVars *, void *, void *);  // Acquisition loop
        TmEcode (*Management)(ThreadVars *, void *);          // Management function
    };
    struct TmSlot_ *slot_next;                  // Next slot in pipeline
    SC_ATOMIC_DECLARE(void *, slot_data);       // Slot-specific data
    uint8_t tm_flags;                           // Module flags
    int tm_id;                                  // Module ID
    
    // Lifecycle functions
    TmEcode (*SlotThreadInit)(ThreadVars *, const void *, void **);
    void (*SlotThreadExitPrintStats)(ThreadVars *, void *);
    TmEcode (*SlotThreadDeinit)(ThreadVars *, void *);
} TmSlot;
```

### Slot Processing Flow

```mermaid
graph LR
    subgraph "TmSlot Pipeline Processing"
        PACKET["Packet Input"] --> SLOT1["TmSlot 1<br/>SlotFunc"]
        SLOT1 --> SLOT2["TmSlot 2<br/>SlotFunc"]
        SLOT2 --> SLOT3["TmSlot 3<br/>SlotFunc"]
        SLOT3 --> OUTPUT["Packet Output"]
    end
    
    subgraph "Slot Lifecycle"
        INIT["SlotThreadInit"] --> PROCESS["SlotFunc Loop"]
        PROCESS --> STATS["SlotThreadExitPrintStats"]
        STATS --> DEINIT["SlotThreadDeinit"]
    end
    
    subgraph "Error Handling"
        SLOT2 --> ERROR["TM_ECODE_FAILED"]
        ERROR --> CLEANUP["TmThreadsSlotProcessPktFail"]
    end
```

Sources: [src/tm-threads.h:53-79](), [src/tm-threads.c:133-156]()

## Packet Pool Management

The packet pool system provides thread-local packet allocation and cross-thread packet return mechanisms.

### PktPool Structure

```c
typedef struct PktPool_ {
    Packet *head;                    // Local packet stack
    uint32_t cnt;                    // Local packet count
    
    // Cross-thread return management
    struct PktPool_ *pending_pool;   // Pool for pending returns
    Packet *pending_head;            // Head of pending list
    Packet *pending_tail;            // Tail of pending list
    uint32_t pending_count;          // Count of pending packets
    
    PktPoolLockedStack return_stack; // Thread-safe return stack
} PktPool;
```

### Packet Pool Operation Flow

```mermaid
graph TD
    subgraph "Packet Allocation"
        GET["PacketPoolGetPacket"] --> LOCAL_CHECK["Check Local Stack"]
        LOCAL_CHECK --> LOCAL_AVAIL["Local Available?"]
        LOCAL_AVAIL -->|Yes| RETURN_LOCAL["Return Local Packet"]
        LOCAL_AVAIL -->|No| CHECK_RETURN["Check Return Stack"]
        CHECK_RETURN --> MOVE_PACKETS["Move Return Stack to Local"]
        MOVE_PACKETS --> RETURN_LOCAL
    end
    
    subgraph "Packet Return"
        RETURN_PKT["PacketPoolReturnPacket"] --> SAME_THREAD["Same Thread?"]
        SAME_THREAD -->|Yes| LOCAL_RETURN["Return to Local Stack"]
        SAME_THREAD -->|No| PENDING_CHECK["Check Pending Pool"]
        PENDING_CHECK --> ACCUMULATE["Accumulate in Pending"]
        ACCUMULATE --> THRESHOLD["Threshold Reached?"]
        THRESHOLD -->|Yes| BULK_RETURN["Bulk Return to Owner"]
        THRESHOLD -->|No| WAIT["Wait for More Packets"]
    end
    
    subgraph "Synchronization"
        BULK_RETURN --> MUTEX_LOCK["SCMutexLock"]
        MUTEX_LOCK --> UPDATE_RETURN["Update Return Stack"]
        UPDATE_RETURN --> SIGNAL["SCCondSignal"]
        SIGNAL --> MUTEX_UNLOCK["SCMutexUnlock"]
    end
```

Sources: [src/tmqh-packetpool.h:43-73](), [src/tmqh-packetpool.c:118-233]()

## Threading Configuration and Settings

The thread management system provides configuration options for CPU affinity, thread priorities, and stack sizes through both YAML configuration and runtime settings.

### Threading Configuration Variables

| Variable | Purpose | Source |
|----------|---------|---------|
| `threading_set_cpu_affinity` | Enable CPU affinity setting | `runmodes.c` |
| `threading_set_stack_size` | Thread stack size in bytes | `runmodes.c` |
| `threading_detect_ratio` | Detection thread ratio | `runmodes.h` |

### Thread Name Constants

The system defines standard thread names for identification and debugging:

```c
// Global thread names from runmodes.h
const char *thread_name_autofp = "RX";        // Receive threads
const char *thread_name_workers = "W";        // Worker threads  
const char *thread_name_verdict = "TX";       // Verdict threads
const char *thread_name_flow_mgr = "FM";      // Flow manager
const char *thread_name_flow_rec = "FR";      // Flow recycler
const char *thread_name_flow_bypass = "FB";   // Flow bypass manager
const char *thread_name_counter_stats = "CS"; // Counter statistics
const char *thread_name_heartbeat = "HB";     // Heartbeat thread
```

### Thread Configuration Flow

```mermaid
graph TD
    subgraph "Configuration Loading"
        SCConfGet["SCConfGet('threading')"] --> ParseConfig["Parse Threading Config"]
        ParseConfig --> threading_set_cpu_affinity["threading_set_cpu_affinity"]
        ParseConfig --> threading_set_stack_size["threading_set_stack_size"]
    end
    
    subgraph "Thread Creation"
        TmThreadCreate["Thread Creation"] --> CheckAffinity["Check CPU Affinity"]
        CheckAffinity --> SetAffinity["Set CPU Affinity"]
        TmThreadCreate --> CheckStackSize["Check Stack Size"]
        CheckStackSize --> SetStackSize["pthread_attr_setstacksize"]
    end
    
    subgraph "Runmode-Specific Settings"
        RunmodeIsWorkers["RunmodeIsWorkers()"] --> WorkerConfig["Worker Thread Config"]
        RunmodeIsAutofp["RunmodeIsAutofp()"] --> AutofpConfig["Autofp Thread Config"]
        TmqhFlowPrintAutofpHandler["TmqhFlowPrintAutofpHandler()"] --> AutofpConfig
    end
```

Sources: [src/runmodes.c:62-63](), [src/runmodes.h:66-78](), [src/runmodes.c:438-440]()

## Thread Loop Functions

Different thread types use specialized loop functions for their specific processing requirements.

### Main Thread Loop Types

| Function | Purpose | Thread Type |
|----------|---------|-------------|
| `TmThreadsSlotPktAcqLoop` | Packet acquisition and processing | Receive/Capture |
| `TmThreadsSlotVar` | Variable slot packet processing | Worker/Decode |
| `TmThreadsManagement` | Management tasks | Management |
| `TmThreadTimeoutLoop` | Flow timeout processing | All types |

### Packet Acquisition Loop

```mermaid
graph TD
    subgraph "TmThreadsSlotPktAcqLoop"
        INIT["TmThreadsSlotPktAcqLoopInit"] --> WAIT_UNPAUSE["TmThreadsWaitForUnpause"]
        WAIT_UNPAUSE --> MAIN_LOOP["Main Processing Loop"]
        MAIN_LOOP --> PKT_ACQ["s->PktAcqLoop()"]
        PKT_ACQ --> CHECK_RESULT["Check Result"]
        CHECK_RESULT --> FAILED["TM_ECODE_FAILED?"]
        FAILED -->|Yes| SET_FAILED["Set THV_FAILED"]
        CHECK_RESULT --> CHECK_FLAGS["Check Control Flags"]
        CHECK_FLAGS --> CONTINUE["Continue Loop?"]
        CONTINUE -->|Yes| MAIN_LOOP
        CONTINUE -->|No| FINISH["SCTmThreadsSlotPacketLoopFinish"]
    end
    
    subgraph "Loop Termination Conditions"
        FINISH --> TIMEOUT_LOOP["TmThreadTimeoutLoop"]
        TIMEOUT_LOOP --> CLEANUP["Cleanup Resources"]
        CLEANUP --> EXIT["pthread_exit"]
    end
```

### Variable Slot Processing Loop

```mermaid
graph TD
    subgraph "TmThreadsSlotVar"
        SLOT_INIT["Initialize Slots"] --> WAIT_UNPAUSE["Wait for Unpause"]
        WAIT_UNPAUSE --> INPUT["Get Input Packet"]
        INPUT --> NULL_CHECK["Packet NULL?"]
        NULL_CHECK -->|Yes| HOUSEKEEPING["Check Housekeeping"]
        NULL_CHECK -->|No| PROCESS["TmThreadsSlotVarRun"]
        
        HOUSEKEEPING --> FLOW_QUEUE["Check Flow Queue"]
        FLOW_QUEUE --> PSEUDO_PKT["Create Pseudo Packet"]
        PSEUDO_PKT --> PROCESS
        
        PROCESS --> OUTPUT["Output Packet"]
        OUTPUT --> INJECTED["Handle Injected Packets"]
        INJECTED --> CHECK_KILL["Check Kill Flag"]
        CHECK_KILL -->|Continue| INPUT
        CHECK_KILL -->|Kill| FINISH["Finish Processing"]
    end
```

Sources: [src/tm-threads.c:310-358](), [src/tm-threads.c:410-536]()

## Thread Synchronization and Control

The thread management system provides comprehensive synchronization mechanisms for coordinating thread operations.

### Thread Control Functions

| Function | Purpose |
|----------|---------|
| `TmThreadsSetFlag` | Set thread control flag |
| `TmThreadsCheckFlag` | Check thread flag state |
| `TmThreadWaitForFlag` | Wait for specific flag |
| `TmThreadsWaitForUnpause` | Wait for unpause signal |

### Thread Lifecycle Synchronization

```mermaid
graph TD
    subgraph "Thread Synchronization"
        MAIN_THREAD["Main Thread"] --> SET_PAUSE["Set THV_PAUSE"]
        SET_PAUSE --> WORKER_THREAD["Worker Thread"]
        WORKER_THREAD --> CHECK_PAUSE["Check THV_PAUSE"]
        CHECK_PAUSE --> SET_PAUSED["Set THV_PAUSED"]
        SET_PAUSED --> WAIT_LOOP["Wait Loop"]
        
        MAIN_THREAD --> CLEAR_PAUSE["Clear THV_PAUSE"]
        CLEAR_PAUSE --> WORKER_THREAD
        WAIT_LOOP --> CHECK_PAUSE
        CHECK_PAUSE --> CLEAR_PAUSED["Clear THV_PAUSED"]
        CLEAR_PAUSED --> RESUME["Resume Processing"]
    end
    
    subgraph "Shutdown Synchronization"
        MAIN_THREAD --> SET_KILL["Set THV_KILL"]
        SET_KILL --> WORKER_THREAD
        WORKER_THREAD --> CLEANUP["Cleanup Resources"]
        CLEANUP --> SET_RUNNING_DONE["Set THV_RUNNING_DONE"]
        SET_RUNNING_DONE --> WAIT_DEINIT["Wait for THV_DEINIT"]
        MAIN_THREAD --> SET_DEINIT["Set THV_DEINIT"]
        SET_DEINIT --> FINAL_CLEANUP["Final Cleanup"]
        FINAL_CLEANUP --> SET_CLOSED["Set THV_CLOSED"]
    end
```

Sources: [src/tm-threads.c:363-379](), [src/tm-threads.c:1212-1340]()

---

# Page: Packet Processing Pipeline

# Packet Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/schema.json](etc/schema.json)
- [plugins/napatech/util-napatech.c](plugins/napatech/util-napatech.c)
- [plugins/pfring/source-pfring.c](plugins/pfring/source-pfring.c)
- [src/app-layer-htp-body.c](src/app-layer-htp-body.c)
- [src/app-layer-htp-body.h](src/app-layer-htp-body.h)
- [src/app-layer.c](src/app-layer.c)
- [src/app-layer.h](src/app-layer.h)
- [src/counters.c](src/counters.c)
- [src/counters.h](src/counters.h)
- [src/decode.c](src/decode.c)
- [src/decode.h](src/decode.h)
- [src/flow-bypass.c](src/flow-bypass.c)
- [src/flow-bypass.h](src/flow-bypass.h)
- [src/flow-hash.c](src/flow-hash.c)
- [src/flow-hash.h](src/flow-hash.h)
- [src/flow-manager.c](src/flow-manager.c)
- [src/flow-util.c](src/flow-util.c)
- [src/flow-util.h](src/flow-util.h)
- [src/flow-worker.c](src/flow-worker.c)
- [src/flow.c](src/flow.c)
- [src/flow.h](src/flow.h)
- [src/runmode-af-packet.c](src/runmode-af-packet.c)
- [src/source-af-packet.c](src/source-af-packet.c)
- [src/source-af-packet.h](src/source-af-packet.h)
- [src/source-af-xdp.c](src/source-af-xdp.c)
- [src/stream-tcp-list.c](src/stream-tcp-list.c)
- [src/stream-tcp-private.h](src/stream-tcp-private.h)
- [src/stream-tcp-reassemble.c](src/stream-tcp-reassemble.c)
- [src/stream-tcp-reassemble.h](src/stream-tcp-reassemble.h)
- [src/stream-tcp-sack.c](src/stream-tcp-sack.c)
- [src/stream-tcp-sack.h](src/stream-tcp-sack.h)
- [src/stream-tcp-util.c](src/stream-tcp-util.c)
- [src/stream-tcp.c](src/stream-tcp.c)
- [src/stream-tcp.h](src/stream-tcp.h)
- [src/tests/stream-tcp-reassemble.c](src/tests/stream-tcp-reassemble.c)
- [src/tests/stream-tcp.c](src/tests/stream-tcp.c)
- [src/util-ebpf.c](src/util-ebpf.c)
- [src/util-ebpf.h](src/util-ebpf.h)
- [src/util-streaming-buffer.c](src/util-streaming-buffer.c)
- [src/util-streaming-buffer.h](src/util-streaming-buffer.h)

</details>



## Purpose and Scope

This document describes the complete packet processing pipeline in Suricata, from the moment a packet is captured from the network interface until it reaches the detection engine. The pipeline consists of several sequential stages: packet capture, decoding, flow management, defragmentation, TCP stream reassembly, and application layer parsing.

For details on specific packet capture methods (AF_PACKET, DPDK, XDP), see [Packet Capture Methods](#3.1). For information about the detection engine that processes packets after this pipeline, see [Detection Engine Framework](#4.1). For application layer protocol parsers, see [Application Layer Parsing](#5).

## Pipeline Overview

The packet processing pipeline transforms raw network data into structured protocol information that the detection engine can inspect. Each packet traverses multiple stages:

1. **Packet Capture**: Raw packet data is acquired from network interfaces
2. **Packet Decoding**: Protocol headers are parsed (Ethernet → IP → TCP/UDP)
3. **Flow Lookup**: Packet is associated with an existing flow or a new flow is created
4. **Defragmentation**: IP fragments are reassembled (if needed)
5. **TCP Reassembly**: TCP segments are reordered and reassembled into streams
6. **Application Layer**: Protocol detection and parsing extracts application data
7. **Detection Handoff**: Processed packet/flow data is passed to detection engine

Sources: [src/decode.c:1-100](), [src/flow-hash.c:1-100](), [src/stream-tcp.c:1-100](), [src/app-layer.c:1-100]()

## Complete Pipeline Flow

```mermaid
flowchart TB
    START["Network Interface"]
    
    subgraph CAPTURE["Packet Capture Stage"]
        AFPACKET["AF_PACKET<br/>TPACKET_V3 Ring"]
        XDP["XDP/eBPF<br/>Kernel Bypass"]
        DPDK["DPDK<br/>Poll Mode"]
        PCAP["libpcap<br/>Standard"]
    end
    
    subgraph POOL["Memory Management"]
        PKTPOOL["PacketPoolGetPacket()<br/>Packet allocation"]
        PKTINIT["PacketInit()<br/>Structure setup"]
    end
    
    subgraph DECODE["Packet Decode Stage"]
        L2DEC["DecodeEthernet()<br/>Layer 2 parsing"]
        L3DEC["DecodeIPV4()/DecodeIPV6()<br/>Layer 3 parsing"]
        L4DEC["DecodeTCP()/DecodeUDP()<br/>Layer 4 parsing"]
    end
    
    subgraph FLOW["Flow Management Stage"]
        FLOWHASH["FlowGetFromFlowKey()<br/>5-tuple hash lookup"]
        FLOWCREATE["FlowGetUsedFlow()<br/>Create new flow"]
        FLOWUPDATE["Flow update<br/>timestamps, flags"]
    end
    
    subgraph DEFRAG["IP Defragmentation"]
        FRAGCHECK{"Fragmented?"}
        DEFRAGDO["DefragInsertFrag()<br/>Reassemble fragments"]
    end
    
    subgraph STREAM["TCP Stream Stage"]
        TCPCHECK{"TCP Protocol?"}
        STREAMTCP["StreamTcp()<br/>Main TCP handler"]
        REASSEMBLE["StreamTcpReassembleHandleSegment()<br/>Segment ordering"]
        STREAMINGBUF["StreamingBuffer<br/>Data storage"]
    end
    
    subgraph APPLAYER["Application Layer Stage"]
        PROTODETECT["AppLayerProtoDetectGetProto()<br/>Protocol detection"]
        PARSERINVOKE["AppLayerParserParse()<br/>Parser invocation"]
        TXCREATE["Transaction creation<br/>AppLayerTxData"]
    end
    
    subgraph DETECT["Detection Handoff"]
        DETECTENG["Detect()<br/>Detection engine"]
    end
    
    START --> CAPTURE
    CAPTURE --> PKTPOOL
    PKTPOOL --> PKTINIT
    PKTINIT --> L2DEC
    
    L2DEC --> L3DEC
    L3DEC --> FRAGCHECK
    FRAGCHECK -->|Yes| DEFRAGDO
    FRAGCHECK -->|No| L4DEC
    DEFRAGDO --> L4DEC
    
    L4DEC --> FLOWHASH
    FLOWHASH -->|Found| FLOWUPDATE
    FLOWHASH -->|Not Found| FLOWCREATE
    FLOWCREATE --> FLOWUPDATE
    
    FLOWUPDATE --> TCPCHECK
    TCPCHECK -->|Yes| STREAMTCP
    TCPCHECK -->|No| DETECTENG
    
    STREAMTCP --> REASSEMBLE
    REASSEMBLE --> STREAMINGBUF
    STREAMINGBUF --> PROTODETECT
    
    PROTODETECT --> PARSERINVOKE
    PARSERINVOKE --> TXCREATE
    TXCREATE --> DETECTENG
```

**Pipeline Flow Diagram**: Shows the complete packet processing path from network interface through detection engine handoff, with major function calls and data structures.

Sources: [src/decode.c:186-218](), [src/flow-hash.c:161-280](), [src/stream-tcp.c:1-100](), [src/stream-tcp-reassemble.c:744-848](), [src/app-layer.c:137-232]()

## Key Data Structures

### Packet Structure

The `Packet` structure [src/decode.h:500-686]() is the central data container throughout the pipeline. It contains:

- Source/destination addresses and ports (lines 505-522)
- Protocol layer pointers: `PacketL2`, `PacketL3`, `PacketL4` (lines 599-601)
- Flow pointer (line 546)
- Payload data pointer and length (lines 605-606)
- Flags, timestamps, and metadata (lines 544, 555, 643)
- Thread profiling data (line 669)

```mermaid
graph LR
    subgraph PacketStructure["Packet (decode.h:500)"]
        ADDRS["src/dst<br/>Address"]
        PORTS["sp/dp<br/>Port"]
        L2["l2<br/>PacketL2"]
        L3["l3<br/>PacketL3"]
        L4["l4<br/>PacketL4"]
        FLOW["flow<br/>Flow*"]
        PAYLOAD["payload<br/>uint8_t*"]
        FLAGS["flags<br/>uint32_t"]
    end
    
    L2 --> ETHH["ethh<br/>EthernetHdr*"]
    L3 --> IPH["ip4h/ip6h<br/>IPV4Hdr*/IPV6Hdr*"]
    L4 --> TCPH["tcph/udph<br/>TCPHdr*/UDPHdr*"]
    FLOW --> FLOWSTRUCT["Flow structure<br/>session state"]
```

**Packet Structure Components**: Core packet structure and its relationships to protocol headers and flow state.

Sources: [src/decode.h:500-686](), [src/decode.h:414-482]()

### Flow Structure

The `Flow` structure [src/flow.h:1-686]() maintains bidirectional session state:

- 5-tuple keys (addresses, ports, protocol)
- Flow timestamps: `lastts`, `startts`
- Protocol context pointer: `protoctx` (points to `TcpSession` for TCP)
- Application layer parser state: `alparser`
- Flow state: `flow_state` (NEW, ESTABLISHED, CLOSED, etc.)
- Flow flags for tracking detection, bypass, timeouts

Sources: [src/flow.h:1-300](), [src/flow.c:1-100]()

### TCP Session Structure

The `TcpSession` structure [src/stream-tcp-private.h:1-500]() manages TCP connection state:

- Client and server `TcpStream` structures
- TCP state machine state
- Reassembly configuration and depth settings
- Application layer protocol information

The `TcpStream` structure contains:
- `StreamingBuffer sb` for reassembled data
- Segment tree: `seg_tree` (Red-Black tree of `TcpSegment`)
- Sequence tracking: `base_seq`, `last_ack`, `next_seq`
- Stream flags for detection, reassembly status

Sources: [src/stream-tcp-private.h:1-500]()

## Pipeline Stage Details

### Stage 1: Packet Capture

Packets enter Suricata through various capture mechanisms (detailed in [Packet Capture Methods](#3.1)). The capture thread acquires raw packet data and obtains a `Packet` structure from the packet pool:

```mermaid
sequenceDiagram
    participant CAP as Capture Thread
    participant POOL as PacketPool
    participant RING as Ring Buffer
    participant DEC as Decode Thread
    
    CAP->>RING: Poll for packets
    RING-->>CAP: Raw packet data
    CAP->>POOL: PacketPoolGetPacket()
    POOL-->>CAP: Packet structure
    CAP->>CAP: Copy packet data
    CAP->>CAP: Set timestamp, datalink
    CAP->>DEC: Enqueue packet
```

**Capture to Decode Flow**: Packet acquisition and initial setup before decoding.

For AF_PACKET capture, the main loop is in `ReceiveAFPLoop()` [src/source-af-packet.c:364]():
- Polls the TPACKET ring buffer
- Obtains packets from `PacketPoolGetPacket()`
- Copies packet data into the `Packet` structure
- Sets metadata (timestamp, interface, datalink type)
- Passes to decode thread

Sources: [src/source-af-packet.c:360-390](), [src/tmqh-packetpool.h:1-50]()

### Stage 2: Packet Decoding

The decode stage parses protocol headers in layers. Entry point is the capture-method-specific decode function (e.g., `DecodeAFP()` [src/source-af-packet.c:366]() for AF_PACKET).

**Layer 2 Decoding**: `DecodeEthernet()` [src/decode-ethernet.c]()
- Parses Ethernet header (14 bytes)
- Handles VLAN tags (802.1Q, QinQ)
- Sets `p->l2.type = PACKET_L2_ETHERNET`
- Sets `p->l2.hdrs.ethh` pointer
- Calls layer 3 decoder based on EtherType

**Layer 3 Decoding**: `DecodeIPV4()` / `DecodeIPV6()` [src/decode-ipv4.c](), [src/decode-ipv6.c]()
- Validates IP header length and checksum
- Extracts source/destination addresses
- Handles IP options and extension headers
- Sets `p->l3.type` and `p->l3.hdrs.ip4h/ip6h`
- Processes fragmentation flags
- Calls layer 4 decoder based on protocol field

**Layer 4 Decoding**: `DecodeTCP()` / `DecodeUDP()` [src/decode-tcp.c](), [src/decode-udp.c]()
- Parses transport header
- Validates checksum (if enabled)
- Extracts ports
- Sets `p->l4.type` and `p->l4.hdrs.tcph/udph`
- For TCP: parses TCP options, flags
- Sets payload pointer and length

After all decoding: `PacketDecodeFinalize()` [src/decode.c:236-241]() updates statistics.

Sources: [src/decode.c:186-218](), [src/decode-ethernet.c](), [src/decode-ipv4.c](), [src/decode-tcp.c]()

### Stage 3: Flow Management

Every packet is associated with a flow using a 5-tuple hash lookup. The main function is `FlowGetFromFlowKey()` [src/flow-hash.c:161-280]().

**Flow Hash Calculation**:
- Computes hash from addresses, ports, protocol, VLAN, recursion level
- For IPv4: uses `FlowHashKey4` structure [src/flow-hash.c:87-100]()
- For IPv6: uses `FlowHashKey6` structure [src/flow-hash.c:102-115]()
- Hash function: `hashword()` from lookup3 algorithm
- Hash is modulo'd to bucket count

**Flow Lookup Process**:
```mermaid
flowchart TB
    PKT["Packet with<br/>5-tuple"]
    HASH["Compute flow hash<br/>FlowGetIpPairProtoHash()"]
    BUCKET["Get flow bucket<br/>flow_hash[hash]"]
    LOCK["Acquire bucket lock<br/>FBLOCK_LOCK()"]
    
    SEARCH["Search bucket list<br/>Compare 5-tuple"]
    
    FOUND{"Flow found?"}
    UPDATE["Update flow<br/>lastts, flags"]
    CREATE["FlowGetUsedFlow()<br/>Allocate new flow"]
    INIT["FlowInit()<br/>Initialize flow"]
    INSERT["Insert in bucket"]
    
    PKT --> HASH
    HASH --> BUCKET
    BUCKET --> LOCK
    LOCK --> SEARCH
    SEARCH --> FOUND
    FOUND -->|Yes| UPDATE
    FOUND -->|No| CREATE
    CREATE --> INIT
    INIT --> INSERT
    UPDATE --> UNLOCK["Release lock"]
    INSERT --> UNLOCK
```

**Flow Lookup and Creation**: Hash-based flow table lookup and new flow allocation.

**Flow Creation** [src/flow-hash.c:332-499]():
- Attempts to get flow from spare pool
- If pool empty, may evict least-recently-used flow
- Initializes flow with packet 5-tuple
- Sets flow state to `FLOW_STATE_NEW`
- Calls `FlowInitConfig()` to set timeouts

**Flow Update**:
- Updates `lastts` with packet timestamp
- Sets direction flags: `FLOW_TO_SRC_SEEN`, `FLOW_TO_DST_SEEN`
- Updates packet counts, byte counts

Sources: [src/flow-hash.c:161-280](), [src/flow-hash.c:87-115](), [src/flow.c:200-350]()

### Stage 4: IP Defragmentation

If an IPv4 packet is fragmented (MF flag set or fragment offset != 0), it enters the defragmentation engine [src/defrag-hash.c]().

**Defragmentation Process**:
- `Defrag()` [src/defrag.c:400-500]() is the main entry point
- Fragments are stored in a hash table keyed by (src, dst, IP ID, protocol)
- `DefragInsertFrag()` adds fragment to reassembly buffer
- When all fragments arrive, `DefragReassemblePacket()` creates reassembled packet
- Reassembled packet continues through pipeline

For non-fragmented packets or after reassembly, processing continues to Layer 4 handling.

Sources: [src/defrag-hash.c](), [src/defrag.c:400-500]()

### Stage 5: TCP Stream Reassembly

TCP packets require special handling to maintain connection state and reassemble the byte stream. This is one of the most complex stages.

**TCP Processing Entry Point**: `StreamTcp()` [src/stream-tcp.c:5957-6800]()

This function:
1. Gets or creates `TcpSession` from `p->flow->protoctx`
2. Updates TCP metrics and timestamps
3. Validates TCP checksum (if enabled)
4. Validates sequence/acknowledgment numbers
5. Calls state-specific handler via `StreamTcpStateDispatch()` [src/stream-tcp.c:215-216]()
6. Processes TCP options (timestamps, SACK, window scaling)

**TCP State Machine**:
The state machine handles connection establishment, data transfer, and teardown:
- `TCP_NONE`: Initial state
- `TCP_SYN_SENT`: After SYN sent
- `TCP_SYN_RECV`: After SYN received
- `TCP_ESTABLISHED`: Connection established
- `TCP_FIN_WAIT1`, `TCP_FIN_WAIT2`, `TCP_CLOSING`, `TCP_CLOSE_WAIT`: Connection closing
- `TCP_LAST_ACK`, `TCP_TIME_WAIT`, `TCP_CLOSED`: Final states

Each state has a handler function (e.g., `StreamTcpPacketStateEstablished()` [src/stream-tcp.c:3500-4000]()).

**Segment Reassembly**: `StreamTcpReassembleHandleSegment()` [src/stream-tcp-reassemble.c:744-1000]()

```mermaid
flowchart TB
    SEG["TCP Segment<br/>with payload"]
    
    CHECK1["Check reassembly depth<br/>StreamTcpReassembleCheckDepth()"]
    GETSEQ["Normalize sequence number<br/>Adjust for base_seq"]
    
    CHECK2["Check for overlap<br/>with existing segments"]
    
    INSERT["Insert into segment tree<br/>RB_INSERT(TCPSEG)"]
    SBBUF["Store data in StreamingBuffer<br/>StreamingBufferAppend()"]
    
    APPCALL{"App layer<br/>enabled?"}
    APPPARSE["AppLayerHandleTCPData()<br/>Parse application data"]
    
    SEG --> CHECK1
    CHECK1 --> GETSEQ
    GETSEQ --> CHECK2
    CHECK2 --> INSERT
    INSERT --> SBBUF
    SBBUF --> APPCALL
    APPCALL -->|Yes| APPPARSE
    APPCALL -->|No| DONE["Done"]
    APPPARSE --> DONE
```

**TCP Reassembly Process**: Segment insertion and application layer invocation.

The reassembly engine:
1. Gets a `TcpSegment` from the pool [src/stream-tcp-reassemble.c:845]()
2. Validates segment against reassembly depth limits
3. Handles sequence number wrapping
4. Detects and handles overlapping segments
5. Inserts segment into Red-Black tree (`seg_tree`) ordered by sequence number
6. Stores data in `StreamingBuffer` [src/util-streaming-buffer.c]()
7. Invokes application layer parser if data is available

**StreamingBuffer** [src/util-streaming-buffer.c:1-200]():
- Manages reassembled stream data
- Uses regions for efficient gap handling
- Supports sliding window for memory efficiency
- Provides consecutive data ranges for parsing

Sources: [src/stream-tcp.c:5957-6800](), [src/stream-tcp.c:215-216](), [src/stream-tcp-reassemble.c:744-1000](), [src/util-streaming-buffer.c:1-200]()

### Stage 6: Application Layer Processing

Once TCP streams are reassembled, application layer protocols are detected and parsed. Entry point is `AppLayerHandleTCPData()` [src/app-layer.c:1000-1200]().

**Protocol Detection**: `AppLayerProtoDetectGetProto()` [src/app-layer-detect-proto.c]()
- Examines initial bytes of stream
- Uses pattern matching and port-based heuristics
- Supports both ToServer and ToClient directions
- Once detected, stores protocol in `f->alproto`

**Parser Invocation**: `AppLayerParserParse()` [src/app-layer-parser.c:1200-1400]()
- Looks up parser for detected protocol
- Calls protocol-specific parsing function
- Creates transactions (e.g., HTTP request/response pairs)
- Updates `AppLayerParserState` with parse progress

**Transaction Management**:
- Each protocol parser creates `AppLayerTxData` structures
- Transactions represent logical protocol units
- Detection engine inspects transactions for rule matching
- Transactions tracked for logging and detection state

```mermaid
graph TB
    subgraph Detection["Protocol Detection"]
        PROBESTART["Check if detection needed"]
        PROBETS["ProbeTS()<br/>ToServer data"]
        PROBETC["ProbeTC()<br/>ToClient data"]
        DETECTED["Store alproto in flow"]
    end
    
    subgraph Parsing["Protocol Parsing"]
        GETPARSER["Get parser functions<br/>AppLayerParserGetFunctions()"]
        PARSEINVOKE["Invoke ParseTS/ParseTC"]
        STATEUPDATE["Update parser state"]
    end
    
    subgraph Transaction["Transaction Management"]
        TXALLOC["Allocate transaction"]
        TXDATA["Create AppLayerTxData"]
        TXFLAGS["Set tx flags, log flags"]
    end
    
    PROBESTART --> PROBETS
    PROBESTART --> PROBETC
    PROBETS --> DETECTED
    PROBETC --> DETECTED
    DETECTED --> GETPARSER
    
    GETPARSER --> PARSEINVOKE
    PARSEINVOKE --> STATEUPDATE
    STATEUPDATE --> TXALLOC
    
    TXALLOC --> TXDATA
    TXDATA --> TXFLAGS
```

**Application Layer Processing Flow**: Protocol detection, parsing, and transaction creation.

Common parsers include:
- HTTP: `HTPState` [src/app-layer-htp.c]() using libhtp library
- TLS: TLS certificate and handshake parsing [src/app-layer-ssl.c]()
- DNS: Query/response parsing [src/app-layer-dns-common.c]()
- SMB: SMB protocol (Rust implementation) [rust/src/smb/]()
- QUIC: QUIC decryption and parsing (Rust) [rust/src/quic/]()

Sources: [src/app-layer.c:1000-1200](), [src/app-layer-parser.c:1200-1400](), [src/app-layer-detect-proto.c]()

## Memory Management in the Pipeline

Memory efficiency is critical for high-performance packet processing:

**Packet Pool** [src/tmqh-packetpool.c]():
- Pre-allocated pool of `Packet` structures
- Thread-local caching for lock-free access
- Packets recycled after processing

**Flow Pool** [src/flow-spare-pool.c]():
- Spare pool of `Flow` structures
- Reduces allocation overhead
- Emergency mode evicts flows under memory pressure

**TCP Segment Pool** [src/stream-tcp-reassemble.c:260-308]():
- Pool of `TcpSegment` structures
- Thread-specific pools via `PoolThread`
- Allocation function: `TcpSegmentPoolAlloc()` [src/stream-tcp-reassemble.c:260-308]()

**StreamingBuffer** [src/util-streaming-buffer.c]():
- Configurable memory callbacks: `Calloc`, `Realloc`, `Free`
- Memory cap enforcement: `StreamTcpReassembleCheckMemcap()` [src/stream-tcp-reassemble.c:163-177]()
- Sliding window for bounded memory usage

```mermaid
graph TB
    subgraph Pools["Memory Pools"]
        PKTPOOL["Packet Pool<br/>PacketPool"]
        FLOWPOOL["Flow Spare Pool<br/>FlowSparePool"]
        SEGPOOL["Segment Pool<br/>PoolThread"]
    end
    
    subgraph Allocation["Allocation Path"]
        REQ["Processing thread<br/>needs object"]
        CACHE["Check thread cache"]
        GETPOOL["Get from pool"]
        ALLOC["SCMalloc()<br/>if pool empty"]
    end
    
    subgraph MemCap["Memory Cap Enforcement"]
        CHECK["Check memcap<br/>StreamTcpCheckMemcap()"]
        EMERGENCY["Enter emergency mode<br/>if exceeded"]
        EVICT["Evict flows<br/>FlowForceReassemblyForHash()"]
    end
    
    REQ --> CACHE
    CACHE -->|Miss| GETPOOL
    GETPOOL -->|Empty| ALLOC
    ALLOC --> CHECK
    CHECK -->|Exceeded| EMERGENCY
    EMERGENCY --> EVICT
```

**Memory Management Architecture**: Pool-based allocation with memory cap enforcement.

Memory caps configured in `suricata.yaml`:
- `stream.memcap`: Total TCP session memory
- `stream.reassembly.memcap`: TCP reassembly memory
- `flow.memcap`: Flow table memory

Sources: [src/tmqh-packetpool.c:1-100](), [src/flow-spare-pool.c:1-100](), [src/stream-tcp-reassemble.c:104-203](), [src/stream-tcp.c:268-306]()

## Threading and Parallelism

The pipeline supports multiple threading models:

**Thread Module (TM) Architecture**:
- Each stage can run in separate threads
- Queues connect stages: `PacketQueue` [src/packet-queue.h]()
- Thread types: capture, decode, stream, detect, output

**Workers Mode** (most common):
- Single worker thread processes all stages for assigned packets
- Worker owns flows via flow hash partitioning
- Minimizes thread synchronization
- Function: `FlowWorkerThreadFunc()` [src/flow-worker.c:400-600]()

**Autofp Mode**:
- Separate capture/decode and detect threads
- Flows distributed to workers based on hash
- More flexible CPU assignment

Sources: [src/tm-threads.c](), [src/flow-worker.c:1-100]()

## Performance Optimizations

**Zero-Copy Packet Capture**:
- AF_PACKET TPACKET_V3 uses memory-mapped ring buffer
- Kernel writes directly to userspace memory
- No memcpy in capture path

**Flow Hash Optimization**:
- Hash precomputed and stored in `p->flow_hash`
- Symmetric hashing ensures bidirectional packets hash same
- Lock striping: separate locks per hash bucket

**Bypass Mechanisms**:
- eBPF/XDP flow bypass at kernel level [src/util-ebpf.c]()
- Offload established flows to avoid repeated processing
- Function: `FlowBypassedTimeout()` [src/flow-manager.c:224-274]()

**Segment Tree**:
- Red-Black tree for efficient segment lookup
- O(log n) insertion and search
- Handles out-of-order segments efficiently

Sources: [src/source-af-packet.c:612-700](), [src/flow-hash.c:118-160](), [src/util-ebpf.c:1-100]()

## Exception Handling and Error Policies

The pipeline implements exception policies for error conditions:

**Stream Memory Cap** [src/stream-tcp.c:274-280]():
- Policy: pass-flow, bypass-flow, drop-packet, reject
- Applied when `StreamTcpCheckMemcap()` fails
- Prevents memory exhaustion

**Reassembly Memory Cap** [src/stream-tcp-reassemble.c:163-177]():
- Separate cap for reassembly data
- Can trigger flow timeout or packet drop

**Midstream Pickup** [src/stream-tcp.c:552-566]():
- Policy for handling flows not seen from start
- Can pass, drop, or reject based on configuration

Exception policy configuration in `suricata.yaml`:
```yaml
exception-policy:
  stream:
    memcap: pass-flow
    reassembly-memcap: pass-flow
    midstream: pass-flow
```

Sources: [src/stream-tcp.c:274-280](), [src/stream-tcp-reassemble.c:163-177](), [src/util-exception-policy.c]()

## Key Configuration Parameters

Pipeline behavior is controlled by `suricata.yaml`:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `max-pending-packets` | Queue depth between stages | 1024 |
| `stream.memcap` | TCP session memory limit | 64 MB |
| `stream.reassembly.memcap` | Reassembly memory limit | 256 MB |
| `stream.reassembly.depth` | Max bytes to reassemble per flow | 1 MB |
| `stream.checksum-validation` | Validate TCP checksums | enabled |
| `stream.midstream` | Allow midstream pickup | true |
| `stream.async-oneside` | Process one-way flows | false |
| `af-packet.ring-size` | Packet ring buffer size | varies |

Sources: [src/stream-tcp.c:496-865](), [src/source-af-packet.c:1-200](), [suricata.yaml.in]()

## Pipeline Statistics and Counters

The pipeline maintains extensive statistics [src/counters.c]():

**Capture Statistics**:
- `capture.kernel_packets`: Packets received by kernel
- `capture.kernel_drops`: Packets dropped by kernel
- `capture.errors`: Capture errors

**Decoder Statistics**:
- `decoder.pkts`: Total packets decoded
- `decoder.bytes`: Total bytes processed
- `decoder.invalid`: Invalid packets
- `decoder.ipv4`, `decoder.ipv6`, `decoder.tcp`, `decoder.udp`: Protocol counts

**Flow Statistics**:
- `flow.memuse`: Current flow memory usage
- `flow.emerg_mode_entered`: Emergency mode activations
- `flow.tcp`, `flow.udp`: Flows by protocol

**TCP Statistics**:
- `tcp.sessions`: Active TCP sessions
- `tcp.ssn_memcap_drop`: Sessions dropped due to memcap
- `tcp.reassembly_memuse`: Reassembly memory usage
- `tcp.segment_memcap_drop`: Segments dropped due to memcap

Statistics accessed via:
- Unix socket: `suricatasc -c dump-counters`
- EVE stats log: `eve-log.stats`
- Prometheus exporter (if enabled)

Sources: [src/counters.c:1-200](), [src/decode.c:236-255](), [src/stream-tcp.c:228-266]()

---

# Page: Packet Capture Methods

# Packet Capture Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/flow-bypass.c](src/flow-bypass.c)
- [src/flow-bypass.h](src/flow-bypass.h)
- [src/runmode-af-packet.c](src/runmode-af-packet.c)
- [src/source-af-packet.c](src/source-af-packet.c)
- [src/source-af-packet.h](src/source-af-packet.h)
- [src/util-ebpf.c](src/util-ebpf.c)
- [src/util-ebpf.h](src/util-ebpf.h)

</details>



## Purpose and Scope

This document describes the packet acquisition layer in Suricata, detailing how raw network packets are captured from network interfaces before entering the decode pipeline. It covers the primary capture mechanism (AF_PACKET on Linux), alternative methods (PCAP, DPDK), and kernel bypass technologies (eBPF/XDP).

For information about packet decoding after capture, see [Packet Decoding and Statistics](#3.2). For thread management and run modes, see [Thread Management and TM Modules](#2.3).

---

## Overview of Capture Methods

Suricata supports multiple packet capture mechanisms, optimized for different deployment scenarios and performance requirements. The capture layer sits at the entry point of the packet processing pipeline and is responsible for acquiring raw packet data from network interfaces.

### Supported Capture Methods

| Method | Platform | Use Case | Key Features |
|--------|----------|----------|--------------|
| **AF_PACKET** | Linux | Production deployments | TPACKET_V2/V3 ring buffers, zero-copy, cluster modes |
| **eBPF/XDP** | Linux 4.8+ | High-performance bypass | Kernel-level filtering, flow bypass, hardware offload |
| **DPDK** | Linux | Extreme performance | Poll-mode drivers, userspace packet processing |
| **PCAP** | Cross-platform | Development, compatibility | Standard libpcap interface, broad hardware support |

### Capture Method Selection

```mermaid
graph TB
    START["Network Interface"] --> DETECT{"Platform & Requirements"}
    
    DETECT -->|"Linux + High Performance"| AFP["AF_PACKET"]
    DETECT -->|"Linux + Flow Bypass"| XDP["eBPF/XDP"]
    DETECT -->|"Extreme Performance"| DPDK["DPDK"]
    DETECT -->|"Cross-platform / Testing"| PCAP["PCAP"]
    
    AFP --> CONFIG_AFP["Configure Ring Buffers<br/>TPACKET_V2/V3"]
    XDP --> CONFIG_XDP["Load XDP Program<br/>Configure Maps"]
    DPDK --> CONFIG_DPDK["Poll Mode Drivers"]
    PCAP --> CONFIG_PCAP["Standard libpcap"]
    
    CONFIG_AFP --> DECODE["Packet Decode Layer"]
    CONFIG_XDP --> DECODE
    CONFIG_DPDK --> DECODE
    CONFIG_PCAP --> DECODE
    
    DECODE --> FLOW["Flow Management"]
```

**Sources:** [src/source-af-packet.c:1-119](), [Diagram 2 from system overview]

---

## AF_PACKET: Linux High-Speed Capture

AF_PACKET is the primary packet capture mechanism for Linux deployments. It uses memory-mapped ring buffers (`TPACKET_V2` or `TPACKET_V3`) to achieve zero-copy packet transfer from kernel to userspace.

### Thread Module Registration

The AF_PACKET capture is implemented as Thread Modules (TM) that register packet acquisition and decode functions:

- **ReceiveAFP**: `TmModuleReceiveAFPRegister()` - Registers packet acquisition loop
- **DecodeAFP**: `TmModuleDecodeAFPRegister()` - Registers packet decode function

[src/source-af-packet.c:381-393]() shows the registration of the receive module:

```c
void TmModuleReceiveAFPRegister (void)
{
    tmm_modules[TMM_RECEIVEAFP].name = "ReceiveAFP";
    tmm_modules[TMM_RECEIVEAFP].ThreadInit = ReceiveAFPThreadInit;
    tmm_modules[TMM_RECEIVEAFP].PktAcqLoop = ReceiveAFPLoop;
    tmm_modules[TMM_RECEIVEAFP].ThreadExitPrintStats = ReceiveAFPThreadExitStats;
    tmm_modules[TMM_RECEIVEAFP].ThreadDeinit = ReceiveAFPThreadDeinit;
    tmm_modules[TMM_RECEIVEAFP].cap_flags = SC_CAP_NET_RAW;
    tmm_modules[TMM_RECEIVEAFP].flags = TM_FLAG_RECEIVE_TM;
}
```

### AF_PACKET Thread Architecture

```mermaid
graph TB
    subgraph "Per-Interface Thread Structure"
        AFPTV["AFPThreadVars<br/>Per-thread state"]
        SOCKET["Raw Socket<br/>AF_PACKET socket fd"]
        RING["Ring Buffer<br/>ring.v2 or ring.v3"]
        PEER["AFPPeer<br/>IPS mode peer info"]
    end
    
    AFPTV --> SOCKET
    AFPTV --> RING
    AFPTV --> PEER
    
    subgraph "Ring Buffer Details"
        RING --> V2["TPACKET_V2<br/>Frame-based"]
        RING --> V3["TPACKET_V3<br/>Block-based"]
        
        V2 --> V2FRAMES["v2 frames array<br/>union thdr **"]
        V3 --> V3BLOCKS["v3 blocks array<br/>struct iovec *"]
    end
    
    subgraph "Cluster Configuration"
        CLUSTER["Cluster Settings"]
        CLUSTER --> CLUSTERID["cluster_id<br/>uint16_t"]
        CLUSTER --> CLUSTERTYPE["cluster_type<br/>FANOUT_HASH/LB/CPU/QM"]
    end
    
    AFPTV --> CLUSTER
    
    subgraph "Statistics Tracking"
        STATS["Counters"]
        STATS --> KPKTS["capture_kernel_packets"]
        STATS --> KDROPS["capture_kernel_drops"]
        STATS --> POLL["capture_afp_poll_*"]
    end
    
    AFPTV --> STATS
```

**Sources:** [src/source-af-packet.c:261-359](), [src/source-af-packet.h:88-126]()

### Ring Buffer Operation

AF_PACKET uses memory-mapped ring buffers for efficient packet transfer. The `AFPThreadVars` structure maintains ring buffer state:

```mermaid
sequenceDiagram
    participant Kernel
    participant RingBuffer as "Ring Buffer<br/>(mmap'd memory)"
    participant AFP as "AF_PACKET Thread"
    participant Decode as "Decode Pipeline"
    
    Note over Kernel,RingBuffer: Kernel writes packets to ring
    Kernel->>RingBuffer: Write packet<br/>Set TP_STATUS_USER
    
    AFP->>RingBuffer: poll() for packets
    RingBuffer-->>AFP: Data available
    
    AFP->>RingBuffer: Check tp_status
    RingBuffer-->>AFP: TP_STATUS_USER
    
    AFP->>RingBuffer: Read packet data
    AFP->>AFP: Setup Packet struct
    AFP->>AFP: Set TP_STATUS_USER_BUSY
    
    AFP->>Decode: TmThreadsSlotProcessPkt(p)
    
    Note over Decode: Packet processing
    
    Decode->>Decode: AFPReleasePacket()
    Decode->>RingBuffer: Set TP_STATUS_KERNEL
    
    Note over RingBuffer: Frame available for kernel
```

**Sources:** [src/source-af-packet.c:888-951](), [src/source-af-packet.c:1060-1091]()

### TPACKET Versions

#### TPACKET_V2 (Frame-Based)

TPACKET_V2 uses individual frame buffers. Each frame has its own header (`tpacket2_hdr`) with status flags.

Key functions:
- `AFPReadFromRing()` [src/source-af-packet.c:888-951]() - Reads frames from V2 ring
- `AFPReadFromRingSetupPacket()` [src/source-af-packet.c:761-820]() - Prepares packet structure

Status flags in `tp_status` field:
- `TP_STATUS_KERNEL` (0): Frame owned by kernel
- `TP_STATUS_USER`: Frame available for userspace
- `TP_STATUS_USER_BUSY`: Custom flag indicating frame in processing
- `TP_STATUS_VLAN_VALID`: VLAN information present
- `TP_STATUS_CSUMNOTREADY`: Checksum not validated

[src/source-af-packet.c:176-233]() defines these status constants.

#### TPACKET_V3 (Block-Based)

TPACKET_V3 groups multiple packets into blocks, reducing system call overhead and improving cache locality. Recommended for high-throughput scenarios.

Key functions:
- `AFPReadFromRingV3()` [src/source-af-packet.c:1060-1091]() - Reads blocks from V3 ring
- `AFPWalkBlock()` [src/source-af-packet.c:1020-1049]() - Iterates packets in block
- `AFPParsePacketV3()` [src/source-af-packet.c:958-1018]() - Parses individual packet

Configuration: Enabled via `tpacket-v3: yes` in YAML configuration. Default for passive IDS mode.

**Sources:** [src/source-af-packet.c:958-1091](), [src/runmode-af-packet.c:311-330]()

### Cluster Modes

AF_PACKET supports packet fanout across multiple threads using cluster modes. The cluster distributes packets using different strategies:

| Cluster Type | Constant | Distribution Strategy |
|--------------|----------|----------------------|
| Hash (flow) | `PACKET_FANOUT_HASH` | 5-tuple hash - keeps flows together |
| Round Robin | `PACKET_FANOUT_LB` | Sequential distribution |
| CPU | `PACKET_FANOUT_CPU` | Based on CPU receiving packet |
| Queue Mapping | `PACKET_FANOUT_QM` | Based on NIC queue |
| Random | `PACKET_FANOUT_RND` | Random distribution |
| eBPF | `PACKET_FANOUT_EBPF` | Custom eBPF program |

Configuration in [src/runmode-af-packet.c:346-402]() parses the `cluster-type` setting. The `cluster_flow` mode can enable defragmentation at kernel level using `PACKET_FANOUT_FLAG_DEFRAG`.

**Sources:** [src/source-af-packet.h:27-43](), [src/runmode-af-packet.c:346-402]()

### IPS Mode and Packet Peering

For inline (IPS) deployments, AF_PACKET can forward packets between interface pairs. The `AFPPeer` structure [src/source-af-packet.h:133-145]() manages peer relationships:

```mermaid
graph LR
    subgraph "Interface eth0"
        AFP0["AFPThreadVars"]
        PEER0["AFPPeer<br/>socket, if_idx"]
    end
    
    subgraph "Interface eth1"
        AFP1["AFPThreadVars"]
        PEER1["AFPPeer<br/>socket, if_idx"]
    end
    
    AFP0 --> PEER0
    AFP1 --> PEER1
    
    PEER0 -.peer.-> PEER1
    PEER1 -.peer.-> PEER0
    
    PKT["Packet from eth0"]
    PKT --> AFP0
    AFP0 --> |"Not DROP"| PEER1
    PEER1 --> |sendto()| OUT["eth1 output"]
```

The `AFPWritePacket()` function [src/source-af-packet.c:648-686]() handles packet forwarding:
- Checks for `ACTION_DROP` flag (IPS mode)
- Uses peer socket to send via `sendto()`
- Tracks send errors per peer

The `AFPPeersList` [src/source-af-packet.c:408-414]() maintains all peer relationships globally.

**Sources:** [src/source-af-packet.c:408-589](), [src/source-af-packet.c:648-686]()

---

## eBPF and XDP Integration

eBPF (Extended Berkeley Packet Filter) and XDP (eXpress Data Path) provide kernel-level programmability for high-performance packet filtering and flow bypass.

### eBPF Architecture Overview

```mermaid
graph TB
    subgraph "User Space"
        SURICATA["Suricata Process"]
        EBPFLOAD["EBPFLoadFile()"]
        MAPFD["Map File Descriptors"]
    end
    
    subgraph "Kernel Space"
        XDP["XDP Program<br/>(attached to NIC)"]
        EBPFPROG["eBPF Socket Filter"]
        MAPS["BPF Maps"]
        
        subgraph "BPF Maps"
            V4MAP["flow_table_v4"]
            V6MAP["flow_table_v6"]
            CPUMAP["cpu_map"]
            TXPEER["tx_peer"]
        end
    end
    
    subgraph "Hardware"
        NIC["Network Interface Card"]
    end
    
    SURICATA --> EBPFLOAD
    EBPFLOAD --> |"bpf_object__open()"| EBPFPROG
    EBPFLOAD --> |"bpf_object__load()"| XDP
    EBPFLOAD --> |"bpf_map__fd()"| MAPFD
    
    MAPFD --> |"bpf_map_lookup_elem()"| MAPS
    
    NIC --> XDP
    XDP --> |"XDP_PASS"| EBPFPROG
    XDP --> |"XDP_DROP"| DROP["Bypass/Drop"]
    XDP --> |"XDP_TX/REDIRECT"| REDIRECT["Redirect to peer"]
    
    XDP --> V4MAP
    XDP --> V6MAP
    XDP --> CPUMAP
    XDP --> TXPEER
```

**Sources:** [src/util-ebpf.c:286-463](), [src/util-ebpf.h:75-79]()

### eBPF Loading Process

The `EBPFLoadFile()` function [src/util-ebpf.c:298-463]() manages eBPF program loading:

1. **Open BPF Object**: `bpf_object__open(path)` parses the ELF file
2. **Configure Program Type**: Set as `BPF_PROG_TYPE_SOCKET_FILTER` or `BPF_PROG_TYPE_XDP`
3. **Load into Kernel**: `bpf_object__load()` verifies and loads bytecode
4. **Extract Map FDs**: Store file descriptors for each BPF map
5. **Pin Maps** (optional): Pin maps to `/sys/fs/bpf/` for persistence

```c
// Simplified from src/util-ebpf.c:298-463
int EBPFLoadFile(const char *iface, const char *path, const char *section,
                 int *val, struct ebpf_timeout_config *config)
{
    struct bpf_object *bpfobj = bpf_object__open(path);
    
    // Find section and set program type
    bpf_object__for_each_program(bpfprog, bpfobj) {
        if (strcmp(section_name, section) == 0) {
            if (config->flags & EBPF_SOCKET_FILTER)
                bpf_program__set_type(bpfprog, BPF_PROG_TYPE_SOCKET_FILTER);
            else
                bpf_program__set_type(bpfprog, BPF_PROG_TYPE_XDP);
        }
    }
    
    // Load into kernel
    bpf_object__load(bpfobj);
    
    // Store map file descriptors
    bpf_map__for_each(map, bpfobj) {
        bpf_map_data->array[i].fd = bpf_map__fd(map);
        bpf_map_data->array[i].name = bpf_map__name(map);
    }
    
    *val = bpf_program__fd(bpfprog);
    return 0;
}
```

**Sources:** [src/util-ebpf.c:286-463]()

### XDP Setup and Modes

XDP programs attach directly to network interfaces for early packet processing. `EBPFSetupXDP()` [src/util-ebpf.c:473-495]() attaches the program:

```c
int EBPFSetupXDP(const char *iface, int fd, uint8_t flags)
{
    unsigned int ifindex = if_nametoindex(iface);
    int err = bpf_xdp_attach(ifindex, fd, flags, NULL);
    return err;
}
```

XDP modes (configured via `xdp-mode` in YAML):

- **Soft/SKB Mode** (`XDP_FLAGS_SKB_MODE`): Generic XDP, works on all NICs
- **Driver Mode** (`XDP_FLAGS_DRV_MODE`): Native XDP, requires driver support
- **Hardware Mode** (`XDP_FLAGS_HW_MODE`): Offloaded to NIC hardware

[src/runmode-af-packet.c:527-541]() configures the XDP mode.

**Sources:** [src/util-ebpf.c:473-495](), [src/runmode-af-packet.c:497-597](), [src/util-ebpf.h:32-36]()

### Flow Bypass with BPF Maps

eBPF maps store flow state for bypass decisions. The `flowv4_keys` and `flowv6_keys` structures [src/util-ebpf.h:38-62]() define the flow tuple:

```c
struct flowv4_keys {
    __be32 src;
    __be32 dst;
    union {
        __be32 ports;
        __be16 port16[2];
    };
    __u8 ip_proto:1;
    __u16 vlan0:15;
    __u16 vlan1;
    __u16 vlan2;
};
```

The `pair` structure [src/util-ebpf.h:64-67]() stores packet/byte counters per flow.

Flow bypass lifecycle:

1. **Flow Creation**: `EBPFCreateFlowForKey()` [src/util-ebpf.c:502-577]() adds flow to bypass table
2. **Update Check**: `EBPFBypassUpdate()` [src/util-ebpf.c:644-667]() verifies activity
3. **Deletion**: `EBPFDeleteKey()` [src/util-ebpf.c:124-130]() removes inactive flows

The `BypassedFlowManager` thread [src/flow-bypass.c:68-132]() periodically checks bypass maps and updates flow timestamps.

**Sources:** [src/util-ebpf.c:502-577](), [src/util-ebpf.c:644-667](), [src/util-ebpf.h:38-67](), [src/flow-bypass.c:68-132]()

### BPF Map Access

```mermaid
graph TB
    subgraph "Suricata Flow Manager"
        FLOWMGR["BypassedFlowManager<br/>Thread"]
        FOREACH["EBPFForEachFlowV4Table()"]
        UPDATE["EBPFBypassUpdate()"]
    end
    
    subgraph "BPF Map Operations"
        GETNEXT["bpf_map_get_next_key()"]
        LOOKUP["bpf_map_lookup_elem()"]
        DELETE["bpf_map_delete_elem()"]
    end
    
    subgraph "Flow Table"
        FLOW["Flow Structure"]
        BYPASSDATA["EBPFBypassData"]
    end
    
    FLOWMGR --> FOREACH
    FOREACH --> GETNEXT
    GETNEXT --> |"Iterate keys"| LOOKUP
    LOOKUP --> |"Read counters"| UPDATE
    UPDATE --> |"No activity"| DELETE
    UPDATE --> |"Activity detected"| FLOW
    
    FLOW --> BYPASSDATA
    BYPASSDATA --> |"key[0], key[1]"| LOOKUP
    BYPASSDATA --> |"mapfd, cpus_count"| DELETE
```

**Sources:** [src/util-ebpf.c:684-783](), [src/util-ebpf.c:791-897]()

---

## Configuration

AF_PACKET configuration is parsed from the `af-packet` section of `suricata.yaml`. The `ParseAFPConfig()` function [src/runmode-af-packet.c:174-765]() constructs an `AFPIfaceConfig` structure.

### Configuration Structure Mapping

```mermaid
graph LR
    subgraph "YAML Configuration"
        YAML["af-packet:<br/>  - interface: eth0"]
        YAML --> THREADS["threads: auto"]
        YAML --> CLUSTER["cluster-type: cluster_flow"]
        YAML --> RINGSIZE["ring-size: 2048"]
        YAML --> BLOCKSIZE["block-size: 32768"]
        YAML --> BPF["bpf-filter: 'not port 22'"]
        YAML --> EBPF["ebpf-filter-file: filter.bpf"]
        YAML --> XDP["xdp-filter-file: xdp.bpf"]
        YAML --> COPYMODE["copy-mode: ips"]
        YAML --> COPYIFACE["copy-iface: eth1"]
    end
    
    subgraph "AFPIfaceConfig Structure"
        CONFIG["AFPIfaceConfig"]
        CONFIG --> CTHREADS["threads: uint16_t"]
        CONFIG --> CCLUSTER["cluster_id: uint16_t<br/>cluster_type: int"]
        CONFIG --> CRING["ring_size: int<br/>block_size: int"]
        CONFIG --> CBPF["bpf_filter: char*"]
        CONFIG --> CEBPF["ebpf_filter_file: char*<br/>ebpf_filter_fd: int"]
        CONFIG --> CXDP["xdp_filter_file: char*<br/>xdp_filter_fd: int"]
        CONFIG --> CCOPY["copy_mode: uint8_t<br/>out_iface: char*"]
    end
    
    THREADS --> CTHREADS
    CLUSTER --> CCLUSTER
    RINGSIZE --> CRING
    BLOCKSIZE --> CRING
    BPF --> CBPF
    EBPF --> CEBPF
    XDP --> CXDP
    COPYMODE --> CCOPY
    COPYIFACE --> CCOPY
```

**Sources:** [src/runmode-af-packet.c:174-765](), [src/source-af-packet.h:88-126]()

### Key Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `threads` | uint16_t | auto (0) | Number of capture threads per interface |
| `cluster-id` | uint16_t | auto-increment | Cluster identifier for fanout |
| `cluster-type` | string | cluster_flow | Distribution mode (hash/lb/cpu/qm/ebpf) |
| `ring-size` | int | - | Number of frames/blocks in ring |
| `block-size` | int | page_size << 5 | Size of each block (must be page-aligned) |
| `block-timeout` | int | 10 | Block timeout in milliseconds (V3 only) |
| `tpacket-v3` | bool | true (IDS) | Enable TPACKET_V3 block mode |
| `buffer-size` | int | - | Socket receive buffer size |
| `copy-mode` | string | none | IPS/TAP mode (none/ips/tap) |
| `copy-iface` | string | - | Output interface for IPS/TAP |
| `bpf-filter` | string | - | BPF filter expression |
| `ebpf-lb-file` | string | - | eBPF load balancer program |
| `ebpf-filter-file` | string | - | eBPF bypass filter program |
| `xdp-filter-file` | string | - | XDP filter program |
| `xdp-mode` | string | soft | XDP mode (soft/driver/hw) |
| `bypass` | bool | false | Enable flow bypass |
| `pinned-maps` | bool | false | Use pinned BPF maps |

**Sources:** [src/runmode-af-packet.c:174-765]()

### Example Configuration

```yaml
af-packet:
  - interface: eth0
    threads: 4
    cluster-type: cluster_flow
    cluster-id: 99
    defrag: yes
    ring-size: 2048
    block-size: 32768
    block-timeout: 10
    tpacket-v3: yes
    use-mmap: yes
    mmap-locked: yes
    buffer-size: 32768
    
    # IPS mode
    copy-mode: ips
    copy-iface: eth1
    
    # BPF filtering
    bpf-filter: "not port 22"
    
    # XDP bypass
    xdp-filter-file: /usr/lib/suricata/ebpf/xdp_filter.bpf
    xdp-mode: driver
    bypass: yes
    pinned-maps: yes
```

**Sources:** [src/runmode-af-packet.c:174-765]()

---

## Packet Acquisition Flow

### Main Receive Loop

The `ReceiveAFPLoop()` function orchestrates packet acquisition. Here's the control flow:

```mermaid
flowchart TD
    START["ReceiveAFPLoop()"] --> SYNC["AFPSynchronizeStart()<br/>Wait for all threads"]
    SYNC --> POLL["poll() on socket fd<br/>POLL_TIMEOUT=100ms"]
    
    POLL --> CHECKPOLL{"poll() result"}
    CHECKPOLL -->|"< 0 (error)"| CHECKERR{"errno?"}
    CHECKPOLL -->|"= 0 (timeout)"| COUNTERS["Update counters<br/>Check for shutdown"]
    CHECKPOLL -->|"> 0 (data)"| VERSION{"TPACKET version?"}
    
    CHECKERR -->|EINTR| COUNTERS
    CHECKERR -->|Other| ERROR["Handle error"]
    
    VERSION -->|V2| READV2["AFPReadFromRing()"]
    VERSION -->|V3| READV3["AFPReadFromRingV3()"]
    
    READV2 --> PROCESS["Process packets"]
    READV3 --> PROCESS
    
    PROCESS --> COUNTERS
    COUNTERS --> CHECK["TmThreadsCheckFlag(THV_KILL)"]
    CHECK -->|No| POLL
    CHECK -->|Yes| END["Exit loop"]
```

**Sources:** [src/source-af-packet.c:1234-1478]()

### Packet Setup and Release

When a packet is read from the ring buffer, `AFPReadFromRingSetupPacket()` [src/source-af-packet.c:761-820]() initializes the `Packet` structure:

1. **Set packet source**: `PKT_SET_SRC(p, PKT_SRC_WIRE)`
2. **Mark frame busy**: `h.h2->tp_status |= TP_STATUS_USER_BUSY`
3. **Extract VLAN**: Parse VLAN TCI if `TP_STATUS_VLAN_VALID` is set
4. **Set packet data**: `PacketSetData(p, raw + tp_mac, tp_snaplen)`
5. **Set release callback**: `p->ReleasePacket = AFPReleasePacket`
6. **Store ring pointer**: `p->afp_v.relptr = h.raw` for later release
7. **Configure bypass**: Set bypass callback if eBPF/XDP enabled
8. **Set timestamp**: Extract from `tp_sec`/`tp_nsec`

After processing completes, `AFPReleasePacket()` [src/source-af-packet.c:721-725]() returns the frame to the kernel:

```c
static void AFPReleasePacket(Packet *p)
{
    AFPReleaseDataFromRing(p);  // Sets tp_status = TP_STATUS_KERNEL
    PacketFreeOrRelease(p);
}
```

**Sources:** [src/source-af-packet.c:761-820](), [src/source-af-packet.c:689-725]()

---

## Run Modes

AF_PACKET supports three run modes configured at startup:

### Workers Mode

Each thread captures, decodes, and processes packets independently. This is the default and recommended mode.

- Threads: Multiple per interface (configurable)
- Load balancing: Via cluster fanout
- Advantages: Best performance, simple architecture
- Configuration: `runmode: workers` or default

### AutoFP Mode

Capture threads receive packets and distribute to flow-based processing threads.

- Threads: Capture threads + flow worker threads
- Load balancing: Flow-based distribution
- Advantages: Better CPU utilization for complex detection
- Configuration: `runmode: autofp`

In autofp mode, the `TP_STATUS_USER_BUSY` flag [src/source-af-packet.c:215-233]() prevents capture threads from reusing frames still being processed by workers.

### Single Mode

Single-threaded capture and processing (mainly for testing).

- Threads: 1
- Configuration: `runmode: single`

**Sources:** [src/runmode-af-packet.c:133-146](), [src/source-af-packet.c:215-233]()

---

## Performance Considerations

### Ring Buffer Sizing

Proper ring buffer sizing is critical for performance. The buffer must be large enough to handle packet bursts without dropping.

**TPACKET_V2 calculation**:
```
buffer_size = ring_size × frame_size
frame_size = TPACKET_ALIGN(tp_snaplen + tp_hdrlen + sizeof(sockaddr_ll))
```

**TPACKET_V3 calculation**:
```
buffer_size = block_size × block_nr
block_size must be multiple of page_size (typically 4KB)
```

Default block size: `page_size << 5` (128 KB on 4KB pages) [src/source-af-packet.h:75-78]()

### Memory Locking

The `mmap-locked` option [src/runmode-af-packet.c:281-285]() prevents ring buffer pages from being swapped, improving latency at the cost of physical memory.

### Emergency Flush

The `use-emergency-flush` option [src/runmode-af-packet.c:287-291]() enables aggressive ring flushing when `TP_STATUS_LOSING` is detected, trading accuracy for throughput during overload.

### Cluster Defragmentation

The `defrag` option with `cluster_flow` mode enables kernel-level IP defragmentation, reducing CPU overhead for fragmented traffic. Enabled by default for IDS mode.

[src/runmode-af-packet.c:365-379]() shows defrag configuration.

### Checksum Validation

AF_PACKET can offload checksum validation to hardware. The `checksum-checks` option [src/runmode-af-packet.c:646-673]() controls validation:

- `auto`: Dynamically disable if NIC validates checksums
- `yes`: Always validate in software
- `no`: Skip validation (trust hardware)

The `TP_STATUS_CSUMNOTREADY` flag [src/source-af-packet.c:816-819]() indicates when checksums need validation.

**Sources:** [src/source-af-packet.c:806-819](), [src/runmode-af-packet.c:646-673](), [src/runmode-af-packet.c:365-379]()

---

## Statistics and Monitoring

AF_PACKET provides extensive statistics through the `AFPThreadVars` counters:

| Counter | Purpose |
|---------|---------|
| `capture_kernel_packets` | Packets seen by kernel |
| `capture_kernel_drops` | Packets dropped by kernel |
| `capture_errors` | Socket errors |
| `afpacket_spin` | Busy-wait iterations |
| `capture_afp_poll` | poll() calls |
| `capture_afp_poll_timeout` | poll() timeouts |
| `capture_afp_poll_data` | poll() with data |
| `capture_afp_poll_err` | poll() errors |
| `capture_afp_send_err` | Packet send errors (IPS mode) |

The `AFPDumpCounters()` function [src/source-af-packet.c:612-635]() retrieves kernel statistics using `getsockopt(SOL_PACKET, PACKET_STATISTICS)` and updates Suricata's stats subsystem.

**Sources:** [src/source-af-packet.c:268-301](), [src/source-af-packet.c:612-635]()

---

## Integration Points

### Packet Structure Population

After capture, packets enter the decode pipeline. The AF_PACKET layer sets these `Packet` fields:

- `PKT_SRC_WIRE`: Source flag
- `livedev`: Pointer to `LiveDevice` structure
- `datalink`: Link layer type (typically Ethernet)
- `vlan_id[]`, `vlan_idx`: VLAN tags
- `ts`: Timestamp from ring buffer
- `flags`: Including `PKT_IGNORE_CHECKSUM` if needed
- `afp_v`: AF_PACKET-specific data (`AFPPacketVars`)

[src/source-af-packet.c:764-804]() shows packet field initialization.

### Bypass Callbacks

When eBPF/XDP bypass is enabled, `AFPReadApplyBypass()` [src/source-af-packet.c:740-756]() sets bypass callbacks:

```c
if (ptv->flags & AFP_BYPASS) {
    p->BypassPacketsFlow = AFPBypassCallback;
    p->afp_v.v4_map_fd = ptv->v4_map_fd;
    p->afp_v.v6_map_fd = ptv->v6_map_fd;
}
```

The bypass callback is invoked during flow processing to add flows to the bypass table.

**Sources:** [src/source-af-packet.c:740-756](), [src/source-af-packet.c:764-804]()

---

This document covers the packet capture layer implementation in Suricata. For information about packet decoding and protocol analysis after capture, see [Packet Decoding and Statistics](#3.2). For flow management and tracking, see [Flow Management and Tracking](#3.3).

---

# Page: Packet Decoding and Statistics

# Packet Decoding and Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/schema.json](etc/schema.json)
- [plugins/napatech/util-napatech.c](plugins/napatech/util-napatech.c)
- [plugins/pfring/source-pfring.c](plugins/pfring/source-pfring.c)
- [src/counters.c](src/counters.c)
- [src/counters.h](src/counters.h)
- [src/decode.c](src/decode.c)
- [src/decode.h](src/decode.h)
- [src/flow-hash.c](src/flow-hash.c)
- [src/flow-hash.h](src/flow-hash.h)
- [src/flow-manager.c](src/flow-manager.c)
- [src/flow-util.c](src/flow-util.c)
- [src/flow-util.h](src/flow-util.h)
- [src/flow-worker.c](src/flow-worker.c)
- [src/flow.c](src/flow.c)
- [src/flow.h](src/flow.h)
- [src/source-af-xdp.c](src/source-af-xdp.c)

</details>



This page documents Suricata's packet decoding subsystem and statistics collection mechanisms. Packet decoding extracts protocol layer information from raw packet data and populates the `Packet` structure with parsed headers and metadata. The statistics system tracks performance metrics, decoder events, and operational counters across all threads.

For information about packet capture methods before decoding, see [Packet Capture Methods](#3.1). For flow management after decoding, see [Flow Management and Tracking](#3.3).

## Overview

Packet decoding is the process of parsing raw network data into structured protocol layers. The decode subsystem:

- Extracts Ethernet, IP, TCP/UDP/ICMP headers from raw bytes
- Validates protocol fields and checksums
- Detects anomalies and protocol violations
- Populates the `Packet` structure for downstream processing
- Tracks decoder statistics and events

The statistics system provides:

- Per-thread performance counters
- Decoder event tracking
- Flow and protocol statistics
- Periodic aggregation and output

## Packet Structure and Layer Organization

### Packet Structure Layout

The `Packet` structure is the central data container for decoded packet information. It uses a layered approach to organize protocol headers.

```mermaid
graph TB
    subgraph "Packet Structure"
        PKT["Packet<br/>(Packet_)"]
        
        subgraph "Address & Flow Key"
            ADDR["src/dst: Address<br/>sp/dp: Port<br/>proto: uint8_t"]
        end
        
        subgraph "Layer 2"
            L2["l2: PacketL2"]
            L2TYPE["type: enum PacketL2Types"]
            L2HDR["hdrs.ethh: EthernetHdr*"]
        end
        
        subgraph "Layer 3"
            L3["l3: PacketL3"]
            L3TYPE["type: enum PacketL3Types"]
            L3HDR["hdrs: union<br/>ip4h, ip6h, arph"]
            L3VARS["vars: union<br/>IPv4Vars, IPv6Vars"]
        end
        
        subgraph "Layer 4"
            L4["l4: PacketL4"]
            L4TYPE["type: enum PacketL4Types"]
            L4HDR["hdrs: union<br/>tcph, udph, icmpv4h, etc."]
            L4VARS["vars: union<br/>TCPVars, ICMPV4Vars, etc."]
        end
        
        subgraph "Flow & Detection"
            FLOW["flow: Flow*"]
            FLAGS["flags: uint32_t"]
            ALERTS["alerts: PacketAlerts"]
        end
        
        subgraph "Payload & Data"
            PAYLOAD["payload: uint8_t*<br/>payload_len: uint16_t"]
            PKTDATA["pkt_data: uint8_t[]<br/>ext_pkt: uint8_t*"]
        end
    end
    
    PKT --> ADDR
    PKT --> L2
    PKT --> L3
    PKT --> L4
    PKT --> FLOW
    PKT --> PAYLOAD
    
    L2 --> L2TYPE
    L2 --> L2HDR
    
    L3 --> L3TYPE
    L3 --> L3HDR
    L3 --> L3VARS
    
    L4 --> L4TYPE
    L4 --> L4HDR
    L4 --> L4VARS
```

**Sources:** [src/decode.h:500-686]()

The `Packet` structure contains:

| Field | Type | Description |
|-------|------|-------------|
| `src`, `dst` | `Address` | Source and destination IP addresses |
| `sp`, `dp` | `Port` (uint16_t) | Source and destination ports |
| `proto` | `uint8_t` | IP protocol number |
| `l2` | `PacketL2` | Layer 2 (Ethernet) information |
| `l3` | `PacketL3` | Layer 3 (IP) information |
| `l4` | `PacketL4` | Layer 4 (TCP/UDP/ICMP) information |
| `payload` | `uint8_t*` | Pointer to application layer data |
| `flow` | `Flow*` | Associated flow |
| `flags` | `uint32_t` | Packet flags (PKT_IS_IPV4, etc.) |
| `events` | `PacketEngineEvents` | Decoder anomaly events |

### Layer Type Enumerations

Each protocol layer has an enumeration defining supported types:

```c
// Layer 2 types (src/decode.h:414-417)
enum PacketL2Types {
    PACKET_L2_UNKNOWN = 0,
    PACKET_L2_ETHERNET,
};

// Layer 3 types (src/decode.h:426-431)
enum PacketL3Types {
    PACKET_L3_UNKNOWN = 0,
    PACKET_L3_IPV4,
    PACKET_L3_IPV6,
    PACKET_L3_ARP,
};

// Layer 4 types (src/decode.h:453-462)
enum PacketL4Types {
    PACKET_L4_UNKNOWN = 0,
    PACKET_L4_TCP,
    PACKET_L4_UDP,
    PACKET_L4_ICMPV4,
    PACKET_L4_ICMPV6,
    PACKET_L4_SCTP,
    PACKET_L4_GRE,
    PACKET_L4_ESP,
};
```

**Sources:** [src/decode.h:414-462]()

## Packet Decoding Process

### Decoding Pipeline

Packets are decoded layer-by-layer, with each decoder function parsing its protocol and calling the next layer's decoder.

```mermaid
flowchart TD
    START["Raw Packet Buffer"] --> ENTRY["Decode Entry Point<br/>(DecodeEthernet, etc.)"]
    
    ENTRY --> L2DEC["Layer 2 Decode"]
    L2DEC --> ETHCHECK{"Valid Ethernet<br/>Header?"}
    ETHCHECK -->|No| INVALID["Set PKT_IS_INVALID<br/>ENGINE_SET_INVALID_EVENT"]
    ETHCHECK -->|Yes| SETETH["PacketSetEthernet()<br/>p->l2.type = PACKET_L2_ETHERNET"]
    
    SETETH --> ETHTYPE{"EtherType?"}
    ETHTYPE -->|0x0800| IPV4["DecodeIPV4()"]
    ETHTYPE -->|0x86DD| IPV6["DecodeIPV6()"]
    ETHTYPE -->|0x0806| ARP["DecodeARP()"]
    ETHTYPE -->|0x8100| VLAN["DecodeVLAN()"]
    
    IPV4 --> IPV4CHECK{"Valid IPv4?"}
    IPV4CHECK -->|No| INVALID
    IPV4CHECK -->|Yes| SETIPV4["PacketSetIPV4()<br/>p->l3.type = PACKET_L3_IPV4<br/>Extract src/dst addresses"]
    
    IPV6 --> IPV6CHECK{"Valid IPv6?"}
    IPV6CHECK -->|No| INVALID
    IPV6CHECK -->|Yes| SETIPV6["PacketSetIPV6()<br/>p->l3.type = PACKET_L3_IPV6<br/>Extract src/dst addresses"]
    
    SETIPV4 --> PROTO{"IP Protocol?"}
    SETIPV6 --> PROTO
    
    PROTO -->|6 TCP| TCP["DecodeTCP()<br/>PacketSetTCP()"]
    PROTO -->|17 UDP| UDP["DecodeUDP()<br/>PacketSetUDP()"]
    PROTO -->|1 ICMP| ICMPV4["DecodeICMPV4()<br/>PacketSetICMPv4()"]
    PROTO -->|58 ICMPv6| ICMPV6["DecodeICMPV6()<br/>PacketSetICMPv6()"]
    PROTO -->|132 SCTP| SCTP["DecodeSCTP()<br/>PacketSetSCTP()"]
    
    TCP --> SETL4["Set p->l4.type<br/>Parse ports/flags<br/>Set p->sp, p->dp"]
    UDP --> SETL4
    ICMPV4 --> SETL4
    ICMPV6 --> SETL4
    SCTP --> SETL4
    
    SETL4 --> PAYLOAD["Set payload pointer<br/>p->payload = data<br/>p->payload_len = len"]
    
    PAYLOAD --> FINALIZE["PacketDecodeFinalize()<br/>Update counters"]
    INVALID --> FINALIZE
    
    FINALIZE --> UPDATEEV["PacketUpdateEngineEventCounters()<br/>Update decoder event stats"]
    
    UPDATEEV --> END["Packet Ready"]
```

**Sources:** [src/decode.c:186-218](), [src/decode.c:236-255]()

### Key Decoder Functions

| Function | Purpose | Source |
|----------|---------|--------|
| `DecodeEthernet` | Parse Ethernet header, dispatch by EtherType | [src/decode-ethernet.c]() |
| `DecodeIPV4` | Parse IPv4 header, validate, extract addresses | [src/decode-ipv4.c]() |
| `DecodeIPV6` | Parse IPv6 header, handle extension headers | [src/decode-ipv6.c]() |
| `DecodeTCP` | Parse TCP header, extract ports and flags | [src/decode-tcp.c]() |
| `DecodeUDP` | Parse UDP header, extract ports | [src/decode-udp.c]() |
| `PacketSetIPV4` | Set L3 type and IPv4 header pointer | [src/decode.h:712-718]() |
| `PacketSetTCP` | Set L4 type and TCP header pointer | [src/decode.h:798-804]() |
| `PacketDecodeFinalize` | Finalize decoding, update counters | [src/decode.c:236-241]() |

### Decoder Thread Variables

The `DecodeThreadVars` structure maintains per-thread decoding state and statistics counters.

```mermaid
graph TB
    subgraph "DecodeThreadVars"
        DTV["DecodeThreadVars"]
        
        subgraph "App Layer Context"
            APPTCTX["app_tctx: AppLayerThreadCtx*"]
        end
        
        subgraph "Basic Counters"
            CPKTS["counter_pkts: StatsCounterId"]
            CBYTES["counter_bytes: StatsCounterId"]
            CINVALID["counter_invalid: StatsCounterId"]
        end
        
        subgraph "Protocol Counters"
            CETH["counter_eth: StatsCounterId"]
            CIPV4["counter_ipv4: StatsCounterId"]
            CIPV6["counter_ipv6: StatsCounterId"]
            CTCP["counter_tcp: StatsCounterId"]
            CUDP["counter_udp: StatsCounterId"]
            CICMP["counter_icmpv4/v6"]
        end
        
        subgraph "TCP Flags"
            CSYN["counter_tcp_syn"]
            CSYNACK["counter_tcp_synack"]
            CRST["counter_tcp_rst"]
        end
        
        subgraph "Defrag Stats"
            CDEFRAG["counter_defrag_ipv4_fragments<br/>counter_defrag_ipv4_reassembled<br/>counter_defrag_ipv6_fragments"]
        end
        
        subgraph "Flow Stats"
            CFLOW["counter_flow_memcap<br/>counter_flow_total<br/>counter_flow_active<br/>counter_tcp_active_sessions"]
        end
        
        subgraph "Engine Events"
            CEVENTS["counter_engine_events[DECODE_EVENT_MAX]"]
        end
    end
    
    DTV --> APPTCTX
    DTV --> CPKTS
    DTV --> CETH
    DTV --> CTCP
    DTV --> CSYN
    DTV --> CDEFRAG
    DTV --> CFLOW
    DTV --> CEVENTS
```

**Sources:** [src/decode.h:958-1058]()

The decoder registers counters during initialization:

```c
// From src/decode.c:632-695
void DecodeRegisterPerfCounters(DecodeThreadVars *dtv, ThreadVars *tv)
{
    dtv->counter_pkts = StatsRegisterCounter("decoder.pkts", &tv->stats);
    dtv->counter_bytes = StatsRegisterCounter("decoder.bytes", &tv->stats);
    dtv->counter_invalid = StatsRegisterCounter("decoder.invalid", &tv->stats);
    dtv->counter_ipv4 = StatsRegisterCounter("decoder.ipv4", &tv->stats);
    dtv->counter_ipv6 = StatsRegisterCounter("decoder.ipv6", &tv->stats);
    dtv->counter_eth = StatsRegisterCounter("decoder.ethernet", &tv->stats);
    dtv->counter_tcp = StatsRegisterCounter("decoder.tcp", &tv->stats);
    dtv->counter_udp = StatsRegisterCounter("decoder.udp", &tv->stats);
    // ... many more counters
}
```

**Sources:** [src/decode.c:632-695]()

## Statistics and Counter System

### Counter Architecture

The statistics system uses a two-level architecture: thread-local private counters for fast updates, and synchronized public counters for aggregation and output.

```mermaid
graph TB
    subgraph "Thread-Local (Fast Path)"
        THREAD1["Worker Thread 1<br/>StatsThreadContext"]
        PRIV1["StatsPrivateThreadContext<br/>priv"]
        LOCAL1["StatsLocalCounter[] head<br/>Fast increment/update"]
        
        THREAD2["Worker Thread 2<br/>StatsThreadContext"]
        PRIV2["StatsPrivateThreadContext<br/>priv"]
        LOCAL2["StatsLocalCounter[] head<br/>Fast increment/update"]
    end
    
    THREAD1 --> PRIV1
    PRIV1 --> LOCAL1
    THREAD2 --> PRIV2
    PRIV2 --> LOCAL2
    
    subgraph "Synchronized (Aggregation)"
        PUB1["StatsPublicThreadContext<br/>pub"]
        COUNTERS1["StatsCounter* head<br/>Counter metadata"]
        COPY1["copy_of_private<br/>Snapshot"]
        
        PUB2["StatsPublicThreadContext<br/>pub"]
        COUNTERS2["StatsCounter* head"]
        COPY2["copy_of_private<br/>Snapshot"]
    end
    
    THREAD1 --> PUB1
    PUB1 --> COUNTERS1
    PUB1 --> COPY1
    
    THREAD2 --> PUB2
    PUB2 --> COUNTERS2
    PUB2 --> COPY2
    
    subgraph "Global Context"
        STATSCTX["StatsGlobalContext"]
        STS["StatsThreadStore* sts<br/>List of all thread stores"]
        GLOBALCTX["global_counter_ctx<br/>Global counters"]
    end
    
    STATSCTX --> STS
    STATSCTX --> GLOBALCTX
    STS -.Link.-> PUB1
    STS -.Link.-> PUB2
    
    subgraph "Management Threads"
        WAKEUP["StatsWakeupThread<br/>Signals sync every 3s"]
        MGMT["StatsMgmtThread<br/>Outputs stats every 8s"]
    end
    
    WAKEUP -.Signal.-> PUB1
    WAKEUP -.Signal.-> PUB2
    MGMT -.Read.-> COPY1
    MGMT -.Read.-> COPY2
    
    LOCAL1 -.Sync.-> COPY1
    LOCAL2 -.Sync.-> COPY2
```

**Sources:** [src/counters.c:79-88](), [src/counters.h:90-134]()

### Counter Types

Suricata supports several counter types:

| Type | ID Type | Description | Registration Function |
|------|---------|-------------|----------------------|
| Normal | `StatsCounterId` | Simple increment/add counter | `StatsRegisterCounter` |
| Average | `StatsCounterAvgId` | Tracks value sum and count | `StatsRegisterAvgCounter` |
| Maximum | `StatsCounterMaxId` | Tracks maximum observed value | `StatsRegisterMaxCounter` |
| Global | `StatsCounterGlobalId` | Function-based, no per-thread storage | `StatsRegisterGlobalCounter` |
| Derive | `StatsCounterDeriveId` | Computed from two other counters | `StatsRegisterDeriveDivCounter` |

**Sources:** [src/counters.c:54-62](), [src/counters.h:30-50]()

### Counter Operations

Counter updates use inline functions for performance:

```c
// Increment counter by 1 (src/counters.c:166-177)
void StatsCounterIncr(StatsThreadContext *stats, StatsCounterId id)
{
    StatsPrivateThreadContext *pca = &stats->priv;
    pca->head[id.id].v++;
}

// Add arbitrary value (src/counters.c:147-158)
void StatsCounterAddI64(StatsThreadContext *stats, StatsCounterId id, int64_t x)
{
    StatsPrivateThreadContext *pca = &stats->priv;
    pca->head[id.id].v += x;
}

// Set absolute value (src/counters.c:205-216)
void StatsCounterSetI64(StatsThreadContext *stats, StatsCounterId id, int64_t x)
{
    StatsPrivateThreadContext *pca = &stats->priv;
    pca->head[id.id].v = x;
}

// Update maximum (src/counters.c:225-239)
void StatsCounterMaxUpdateI64(StatsThreadContext *stats, StatsCounterMaxId id, int64_t x)
{
    StatsPrivateThreadContext *pca = &stats->priv;
    if ((int64_t)x > pca->head[id.id].v) {
        pca->head[id.id].v = x;
    }
}
```

**Sources:** [src/counters.c:147-254]()

### Counter Synchronization Flow

```mermaid
sequenceDiagram
    participant WT as Worker Thread
    participant Priv as Private Context
    participant Pub as Public Context
    participant Wakeup as StatsWakeupThread
    participant Mgmt as StatsMgmtThread
    
    Note over WT,Priv: Fast Path (No Locks)
    WT->>Priv: StatsCounterIncr(counter_id)
    WT->>Priv: StatsCounterAddI64(counter_id, value)
    Note over Priv: Local array update:<br/>priv.head[id].v++
    
    Note over Wakeup: Every 3 seconds
    Wakeup->>Pub: Set sync_now = true
    Wakeup->>WT: Signal (via packet queue)
    
    Note over WT,Pub: Sync Path (Locked)
    WT->>WT: StatsSyncCountersIfSignalled()
    WT->>Pub: Lock pub.lock
    WT->>Pub: Copy priv.head[] to pub.copy_of_private[]
    WT->>Pub: Unlock pub.lock
    
    Note over Mgmt: Every 8 seconds
    Mgmt->>Pub: Lock pub.lock
    Mgmt->>Pub: Read pub.copy_of_private[]
    Mgmt->>Pub: Unlock pub.lock
    Mgmt->>Mgmt: Aggregate all threads
    Mgmt->>Mgmt: Output to logs/EVE
```

**Sources:** [src/counters.c:404-585](), [src/counters.c:479-489]()

### Counter Registration and Usage Example

```c
// Register counters during thread init
StatsCounterId pkts_counter = StatsRegisterCounter("decoder.pkts", &tv->stats);
StatsCounterId bytes_counter = StatsRegisterCounter("decoder.bytes", &tv->stats);

// Fast updates in packet processing loop
StatsCounterIncr(&tv->stats, pkts_counter);
StatsCounterAddI64(&tv->stats, bytes_counter, GET_PKT_LEN(p));

// Periodic sync (called automatically)
StatsSyncCountersIfSignalled(&tv->stats);
```

**Sources:** [src/counters.c:613-869]()

## EVE Event Schema

### EVE JSON Format

EVE (Extensible Event Format) is Suricata's JSON-based output format. The schema defines the structure for all event types.

```mermaid
graph TB
    subgraph "EVE Event Structure"
        ROOT["Root Event Object"]
        
        subgraph "Required Fields"
            TS["timestamp: ISO8601"]
            ETYPE["event_type: string"]
        end
        
        subgraph "Network Context"
            SRCIP["src_ip: string"]
            DSTIP["dest_ip: string"]
            SRCPORT["src_port: integer"]
            DSTPORT["dest_port: integer"]
            PROTO["proto: string"]
            APPP["app_proto: string"]
        end
        
        subgraph "Event Type Objects"
            ALERT["alert: object<br/>signature, severity, etc."]
            FLOW["flow: object<br/>pkts, bytes, age, etc."]
            HTTP["http: object<br/>method, uri, headers, etc."]
            DNS["dns: object<br/>query, answers, etc."]
            TLS["tls: object<br/>sni, certs, JA3, etc."]
            ANOMALY["anomaly: object<br/>layer, event, code"]
        end
        
        subgraph "Additional Context"
            VLAN["vlan: array<br/>VLAN IDs"]
            COMMUNITY["community_id: string<br/>Flow hash"]
            TENANT["tenant_id: integer"]
        end
    end
    
    ROOT --> TS
    ROOT --> ETYPE
    ROOT --> SRCIP
    ROOT --> SRCPORT
    ROOT --> PROTO
    ROOT --> ALERT
    ROOT --> FLOW
    ROOT --> HTTP
    ROOT --> VLAN
```

**Sources:** [etc/schema.json:1-217]()

### Common EVE Fields

All EVE events share these base fields:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `timestamp` | string | Yes | ISO8601 timestamp |
| `event_type` | string | Yes | Type of event (alert, flow, http, etc.) |
| `src_ip` | string | No | Source IP address |
| `dest_ip` | string | No | Destination IP address |
| `src_port` | integer | No | Source port |
| `dest_port` | integer | No | Destination port |
| `proto` | string | No | IP protocol (TCP, UDP, ICMP) |
| `app_proto` | string | No | Application layer protocol |
| `community_id` | string | No | Community ID flow hash |
| `vlan` | array | No | VLAN tag IDs |

**Sources:** [etc/schema.json:8-569]()

### Alert Event Structure

Alert events contain signature match information:

```json
{
  "timestamp": "2024-01-15T10:30:45.123456+0000",
  "event_type": "alert",
  "src_ip": "192.168.1.100",
  "dest_ip": "10.0.0.50",
  "src_port": 54321,
  "dest_port": 80,
  "proto": "TCP",
  "app_proto": "http",
  "alert": {
    "action": "allowed",
    "gid": 1,
    "signature_id": 2025123,
    "rev": 2,
    "signature": "ET MALWARE Suspicious User-Agent",
    "category": "Malware",
    "severity": 1,
    "metadata": {
      "attack_target": ["Client"],
      "created_at": ["2024_01_01"]
    }
  }
}
```

**Schema Definition:** [etc/schema.json:9-152]()

### Flow Event Structure

Flow events track connection statistics:

```json
{
  "timestamp": "2024-01-15T10:30:45.123456+0000",
  "event_type": "flow",
  "src_ip": "192.168.1.100",
  "dest_ip": "10.0.0.50",
  "src_port": 54321,
  "dest_port": 443,
  "proto": "TCP",
  "app_proto": "tls",
  "flow": {
    "pkts_toserver": 42,
    "pkts_toclient": 38,
    "bytes_toserver": 5120,
    "bytes_toclient": 102400,
    "start": "2024-01-15T10:30:40.000000+0000",
    "end": "2024-01-15T10:30:45.000000+0000",
    "age": 5,
    "state": "closed",
    "reason": "timeout",
    "alerted": false
  }
}
```

**Sources:** [etc/schema.json:1477-1637]()

### Anomaly Event Structure

Decoder and stream anomalies are reported as anomaly events:

```json
{
  "timestamp": "2024-01-15T10:30:45.123456+0000",
  "event_type": "anomaly",
  "src_ip": "192.168.1.100",
  "dest_ip": "10.0.0.50",
  "proto": "TCP",
  "anomaly": {
    "type": "decode",
    "layer": "ipv4",
    "event": "IPV4_OPT_INVALID",
    "code": 42
  }
}
```

**Sources:** [etc/schema.json:154-173]()

## Decoder Statistics in Practice

### Flow Manager Integration

The flow manager tracks decoder and flow statistics for operational monitoring:

```mermaid
graph LR
    subgraph "Packet Path"
        PKT["Packet Arrives"]
        DECODE["Decode<br/>Update decoder.* counters"]
        FLOW["Flow Lookup<br/>Update flow.* counters"]
    end
    
    subgraph "DecodeThreadVars Counters"
        DPKTS["decoder.pkts<br/>decoder.bytes"]
        DPROTO["decoder.ipv4<br/>decoder.tcp<br/>decoder.udp"]
        DEVENTS["decoder.event.*<br/>Anomalies"]
        DFLOW["flow.memcap<br/>flow.total<br/>flow.active"]
    end
    
    subgraph "Flow Manager Counters"
        FMGR["flow.mgr.*"]
        FCHECKED["flow.mgr.flows_checked"]
        FTIMEOUT["flow.mgr.flows_timeout"]
        FEVICT["flow.mgr.flows_evicted"]
    end
    
    PKT --> DECODE
    DECODE --> DPKTS
    DECODE --> DPROTO
    DECODE --> DEVENTS
    
    DECODE --> FLOW
    FLOW --> DFLOW
    
    FLOW --> FMGR
    FMGR --> FCHECKED
    FMGR --> FTIMEOUT
    FMGR --> FEVICT
```

**Sources:** [src/decode.h:963-1052](), [src/flow-manager.c:644-703]()

### Decoder Event Tracking

Decoder events are tracked per-packet and aggregated as counters:

```c
// Decoder event structure per packet (src/decode.h:306-309)
typedef struct PacketEngineEvents_ {
    uint8_t cnt;
    uint8_t events[PACKET_ENGINE_EVENT_MAX]; // Max 15 events
} PacketEngineEvents;

// Event counter array in DecodeThreadVars (src/decode.h:1052)
StatsCounterId counter_engine_events[DECODE_EVENT_MAX];

// Update function (src/decode.c:243-255)
void PacketUpdateEngineEventCounters(ThreadVars *tv,
        DecodeThreadVars *dtv, Packet *p)
{
    for (uint8_t i = 0; i < p->events.cnt; i++) {
        const uint8_t e = p->events.events[i];
        
        if (e <= DECODE_EVENT_PACKET_MAX && !stats_decoder_events)
            continue;
        else if (e > DECODE_EVENT_PACKET_MAX && !stats_stream_events)
            continue;
        StatsCounterIncr(&tv->stats, dtv->counter_engine_events[e]);
    }
}
```

**Sources:** [src/decode.c:243-255](), [src/decode.h:306-309]()

### Statistics Output

Statistics are output through multiple mechanisms:

1. **EVE JSON Stats** - Periodic JSON output with all counters
2. **stats.log** - Traditional log format
3. **Unix Socket** - Real-time queries via command socket

The stats table is built periodically and passed to output modules:

```c
// Stats table structure (src/counters.c:111)
static StatsTable stats_table = { NULL, NULL, 0, 0, 0, {0, 0}};

// Stats management thread outputs at configured interval (src/counters.c:404-476)
static void *StatsMgmtThread(void *arg)
{
    while (run) {
        // Wait for stats_tts seconds (default 8)
        // ...
        
        SCMutexLock(&stats_table_mutex);
        StatsOutput(tv_local);  // Build and output stats
        SCMutexUnlock(&stats_table_mutex);
    }
}
```

**Sources:** [src/counters.c:404-476](), [src/counters.c:111]()

## Summary

The packet decoding and statistics subsystem provides:

- **Layer-by-layer decoding** of network protocols into the `Packet` structure
- **Protocol validation** and anomaly detection with decoder events
- **Efficient statistics** collection via thread-local counters
- **Periodic aggregation** and output through EVE JSON format
- **Operational visibility** into decoder performance and flow statistics

The design prioritizes fast-path performance by using lockless thread-local counters for updates, with periodic synchronization for aggregation and output. The EVE schema provides a standardized JSON format for all event types, enabling integration with external analysis tools.

---

# Page: Flow Management and Tracking

# Flow Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/schema.json](etc/schema.json)
- [plugins/napatech/util-napatech.c](plugins/napatech/util-napatech.c)
- [plugins/pfring/source-pfring.c](plugins/pfring/source-pfring.c)
- [src/counters.c](src/counters.c)
- [src/counters.h](src/counters.h)
- [src/decode.c](src/decode.c)
- [src/decode.h](src/decode.h)
- [src/flow-hash.c](src/flow-hash.c)
- [src/flow-hash.h](src/flow-hash.h)
- [src/flow-manager.c](src/flow-manager.c)
- [src/flow-util.c](src/flow-util.c)
- [src/flow-util.h](src/flow-util.h)
- [src/flow-worker.c](src/flow-worker.c)
- [src/flow.c](src/flow.c)
- [src/flow.h](src/flow.h)
- [src/source-af-xdp.c](src/source-af-xdp.c)

</details>



This document covers Suricata's flow management system, which tracks network connections and maintains state for packet processing, detection, and application layer parsing. Flow management includes flow creation, hash table operations, lifecycle management, timeout handling, and memory management.

For information about TCP stream reassembly within flows, see [TCP Stream Reassembly](#3.4). For application layer parsing that operates on flows, see [Application Layer Parsing](#5).

## Flow Data Structure and Lifecycle

The `Flow` structure serves as the central data container for connection state in Suricata. Each flow represents a bidirectional network connection identified by a 5-tuple (source IP, destination IP, source port, destination port, protocol).

### Flow Creation and Initialization

```mermaid
flowchart TD
    PacketCapture["Packet Capture"] --> FlowSetup["FlowSetupPacket()"]
    FlowSetup --> HashCalc["FlowGetHash()"]
    HashCalc --> Lookup["FlowHandlePacket()"]
    Lookup --> NewFlow{{"Flow Exists?"}}
    NewFlow -->|No| GetNew["FlowGetNew()"]
    NewFlow -->|Yes| Update["FlowHandlePacketUpdate()"]
    GetNew --> SparePool["FlowQueuePrivateGetFromTop()"]
    SparePool --> EmptyPool{{"Spare Available?"}}
    EmptyPool -->|No| Emergency["FLOW_EMERGENCY mode"]
    EmptyPool -->|Yes| FlowInit["FlowInit()"]
    Emergency --> GetUsed["FlowGetUsedFlow()"]
    GetUsed --> FlowInit
    FlowInit --> HashInsert["Insert into flow_hash"]
    Update --> Processing["Packet Processing"]
    HashInsert --> Processing
```

**Flow States and Transitions**

The flow progresses through several states managed by `FlowUpdateState()`:

| State | Description | Transitions |
|-------|-------------|-------------|
| `FLOW_STATE_NEW` | Initial state for new flows | → ESTABLISHED when bidirectional traffic seen |
| `FLOW_STATE_ESTABLISHED` | Active bidirectional communication | → CLOSED on connection termination |
| `FLOW_STATE_CLOSED` | Connection terminated | → (recycled) |
| `FLOW_STATE_LOCAL_BYPASSED` | Flow bypassed locally | → (recycled) |
| `FLOW_STATE_CAPTURE_BYPASSED` | Flow bypassed at capture level | → LOCAL_BYPASSED or (recycled) |

Sources: [src/flow.h:495-508](), [src/flow.c:402-519](), [src/flow-util.c:147-218](), [src/flow-hash.c:693-770]()

## Flow Hash Table and Lookup

### Hash Table Architecture

```mermaid
graph TB
    subgraph "Flow Hash Table"
        Hash["flow_hash[hash_size]"] --> Bucket0["FlowBucket[0]"]
        Hash --> Bucket1["FlowBucket[1]"]  
        Hash --> BucketN["FlowBucket[N]"]
    end
    
    subgraph "FlowBucket Structure"
        Bucket0 --> Head["head: Flow*"]
        Bucket0 --> Evicted["evicted: Flow*"]
        Bucket0 --> Lock["SCMutex m"]
        Bucket0 --> NextTs["SC_ATOMIC next_ts"]
    end
    
    subgraph "Flow Chain"
        Head --> Flow1["Flow 1"]
        Flow1 --> Flow2["Flow 2"] 
        Flow2 --> FlowN["Flow N"]
        FlowN --> NULL["NULL"]
    end
    
    subgraph "Evicted Chain"
        Evicted --> EvictedFlow1["Evicted Flow 1"]
        EvictedFlow1 --> EvictedFlow2["Evicted Flow 2"]
    end
```

### Flow Lookup Process

The flow lookup uses a hash-based approach with collision chaining:

```mermaid
sequenceDiagram
    participant P as "Packet"
    participant FH as "FlowGetFlowFromHash()"
    participant FB as "FlowBucket"
    participant FC as "Flow Compare"
    
    P->>FH: "FlowSetupPacket()"
    FH->>FH: "FlowGetHash() -> hash"
    FH->>FB: "FBLOCK_LOCK(flow_hash[hash])"
    FB->>FC: "Walk bucket->head chain"
    
    loop "For each flow in bucket"
        FC->>FC: "FlowCompare(flow, packet)"
        alt "Match found"
            FC-->>FH: "Return existing flow"
        else "No match"
            FC->>FC: "Continue to next flow"
        end
    end
    
    alt "No existing flow found"
        FH->>FH: "FlowGetNew()"
        FH->>FB: "Insert at bucket head"
    end
    
    FB->>FH: "FBLOCK_UNLOCK()"
    FH-->>P: "Return flow (locked)"
```

**Hash Key Calculation**

The hash calculation in `FlowGetHash()` uses different strategies based on protocol:

- **TCP/UDP**: Uses 5-tuple with port normalization
- **ICMP Error**: Uses embedded packet headers
- **Other ICMP**: Uses type/code instead of ports
- **ESP**: Uses SPI (Security Parameters Index)

Sources: [src/flow-hash.h:43-62](), [src/flow-hash.c:194-304](), [src/flow-hash.c:539-547]()

## Flow Manager Thread System

### Flow Manager Architecture

```mermaid
graph TB
    subgraph "Flow Manager Threads"
        FM1["FlowManager#01<br/>FlowManagerThreadData"]
        FM2["FlowManager#02<br/>FlowManagerThreadData"] 
        FMN["FlowManager#N<br/>FlowManagerThreadData"]
    end
    
    subgraph "Hash Table Partitioning"
        FM1 --> Range1["Hash Range: 0 to N/3"]
        FM2 --> Range2["Hash Range: N/3 to 2N/3"]
        FMN --> RangeN["Hash Range: 2N/3 to N"]
    end
    
    subgraph "Timeout Processing"
        Range1 --> Timeout1["FlowTimeoutHash()"]
        Range2 --> Timeout2["FlowTimeoutHash()"]
        RangeN --> TimeoutN["FlowTimeoutHash()"]
    end
    
    subgraph "Flow Recycling"
        Timeout1 --> AsideQueue1["AsideQueue"]
        Timeout2 --> AsideQueue2["AsideQueue"]
        TimeoutN --> AsideQueueN["AsideQueue"]
        
        AsideQueue1 --> Recycler["FlowRecycler Thread"]
        AsideQueue2 --> Recycler
        AsideQueueN --> Recycler
    end
```

### Flow Timeout and Emergency Mode

The flow manager implements adaptive timeout handling based on memory pressure:

**Normal vs Emergency Timeouts**

| Protocol | Normal New | Normal Est | Emergency New | Emergency Est |
|----------|------------|------------|---------------|---------------|
| TCP | 30s | 300s | 10s | 100s |
| UDP | 30s | 300s | 10s | 100s |
| ICMP | 30s | 300s | 10s | 100s |
| Default | 30s | 300s | 10s | 100s |

```mermaid
stateDiagram-v2
    [*] --> Normal: "System Start"
    Normal --> Emergency: "memcap exceeded<br/>SC_ATOMIC_OR(flow_flags, FLOW_EMERGENCY)"
    Emergency --> Emergency: "Aggressive timeout<br/>full hash pass"
    Emergency --> Normal: "spare_pool > emergency_recovery%<br/>SC_ATOMIC_AND(flow_flags, ~FLOW_EMERGENCY)"
    
    Normal: Normal Mode<br/>- Partial hash scanning<br/>- Normal timeouts<br/>- Sleep between cycles
    Emergency: Emergency Mode<br/>- Full hash scanning<br/>- Aggressive timeouts<br/>- Minimal sleep
```

**Flow Manager Work Unit Sizing**

The flow manager dynamically adjusts its work load based on memory pressure:

```c
// Simplified logic from GetWorkUnitSizing()
const uint32_t emp = MAX(mp, 10);  // minimum busy score 10
const uint32_t rows_per_sec = (uint32_t)((float)rows * (float)((float)emp / (float)100));
const uint32_t sleep_per_unit = MAX(250, 1000 - work_per_unit);
```

Sources: [src/flow-manager.c:816-997](), [src/flow-manager.c:785-808](), [src/flow-private.h:40-64]()

## Flow Worker Thread Processing

### Flow Worker Pipeline

```mermaid
flowchart TD
    Packet["Packet Input"] --> FlowLookup["FlowHandlePacket()"]
    FlowLookup --> FlowUpdate["FlowUpdate()"]
    FlowUpdate --> Bypassed{{"Flow Bypassed?"}}
    
    Bypassed -->|Yes| Stats["Update bypass stats"]
    Stats --> Return["Return TM_ECODE_DONE"]
    
    Bypassed -->|No| StreamTCP["FlowWorkerStreamTCPUpdate()"]
    StreamTCP --> AppLayer["App Layer Processing"]
    AppLayer --> Detection["Detect()"]
    Detection --> Output["OutputLoggerLog()"]
    Output --> TCPPrune["StreamTcpPruneSession()"]
    TCPPrune --> Cleanup["AppLayerParserTransactionsCleanup()"]
    
    subgraph "Injected Flow Processing"
        InjectedFlows["FlowWorkerProcessInjectedFlows()"] 
        LocalFlows["FlowWorkerProcessLocalFlows()"]
        WorkQueue["CheckWorkQueue()"]
    end
    
    Cleanup --> InjectedFlows
    InjectedFlows --> LocalFlows
    LocalFlows --> WorkQueue
```

**Flow Worker Thread Data Structure**

The `FlowWorkerThreadData` contains per-thread resources:

- `DecodeThreadVars *dtv` - Decode counters and configuration
- `StreamTcpThread *stream_thread` - TCP stream processing context  
- `DetectEngineThreadCtx *detect_thread` - Detection engine context
- `FlowLookupStruct fls` - Flow lookup state with spare queue
- `PacketQueueNoLock pq` - Queue for pseudo packets from stream engine

### Flow State Updates and Direction Handling

```mermaid
sequenceDiagram
    participant P as "Packet"
    participant FW as "FlowWorker"
    participant F as "Flow"
    participant ST as "StreamTCP"
    
    P->>FW: "Process packet"
    FW->>F: "FlowHandlePacketUpdate()"
    F->>F: "FlowGetPacketDirection()"
    
    alt "Packet to server"
        F->>F: "f->todstpktcnt++"
        F->>F: "f->todstbytecnt += len"
        F->>P: "p->flowflags = FLOW_PKT_TOSERVER"
    else "Packet to client"
        F->>F: "f->tosrcpktcnt++"  
        F->>F: "f->tosrcbytecnt += len"
        F->>P: "p->flowflags = FLOW_PKT_TOCLIENT"
    end
    
    F->>ST: "FlowWorkerStreamTCPUpdate()"
    ST->>FW: "Generate pseudo packets in pq"
    
    loop "Process pseudo packets"
        FW->>FW: "Detect() on pseudo packet"
        FW->>FW: "OutputLoggerLog()"
    end
```

Sources: [src/flow-worker.c:557-700](), [src/flow-worker.c:216-243](), [src/flow-worker.c:156-210]()

## Flow Recycling and Memory Management

### Flow Lifecycle and Memory Management

```mermaid
graph TB
    subgraph "Flow Creation"
        NewPacket["New Packet"] --> SpareQueue["FlowQueuePrivateGetFromTop()"]
        SpareQueue --> Available{{"Spare Available?"}}
        Available -->|Yes| UseSpare["Use Spare Flow"]
        Available -->|No| SyncPool["FlowSpareSync()"]
        SyncPool --> GlobalPool["FlowSpareGetFromPool()"]
        GlobalPool --> StillEmpty{{"Still Empty?"}}
        StillEmpty -->|Yes| Memcap{{"Memcap OK?"}}
        StillEmpty -->|No| UseSpare
        Memcap -->|Yes| FlowAlloc["FlowAlloc()"]
        Memcap -->|No| GetUsed["FlowGetUsedFlow()"]
        FlowAlloc --> UseSpare
        GetUsed --> UseSpare
    end
    
    subgraph "Flow Usage"
        UseSpare --> Active["Active Flow"]
        Active --> Processing["Packet Processing"]
        Processing --> Timeout{{"Timeout?"}}
    end
    
    subgraph "Flow Cleanup"
        Timeout -->|Yes| AsideQueue["Move to AsideQueue"]
        AsideQueue --> NeedsWork{{"Needs Reassembly?"}}
        NeedsWork -->|Yes| SendToWorker["FlowSendToLocalThread()"]
        NeedsWork -->|No| RecycleQueue["flow_recycle_q"]
        SendToWorker --> RecycleQueue
        RecycleQueue --> FlowRecycler["FlowRecycler Thread"]
        FlowRecycler --> FlowClear["FlowClearMemory()"]
        FlowClear --> ReturnSpare["Return to Spare Pool"]
    end
```

### Flow Memory Accounting

Suricata tracks flow memory usage through atomic counters and enforces limits:

```c
// Memory check macro from flow-util.c
#define FLOW_CHECK_MEMCAP(size) \
    ((uint64_t)SC_ATOMIC_GET(flow_memuse) + (size) <= SC_ATOMIC_GET(flow_config.memcap))

// Memory operations
SC_ATOMIC_ADD(flow_memuse, size);        // On allocation
SC_ATOMIC_SUB(flow_memuse, size);        // On deallocation
```

**Flow Recycler Thread Operations**

The `FlowRecycler` thread processes flows that have been evicted from the hash table:

1. **Flow Logging**: Calls `OutputFlowLog()` for final flow output
2. **State Cleanup**: Calls `FlowClearMemory()` to clean protocol contexts  
3. **Counter Updates**: Updates flow end state counters via `FlowEndCountersUpdate()`
4. **Memory Return**: Returns cleaned flows to spare pool or global pool

### Spare Pool Management

```mermaid
graph LR
    subgraph "Global Spare Pool"
        GSP["FlowSparePool<br/>FLOW_SPARE_POOL_BLOCK_SIZE flows"]
    end
    
    subgraph "Worker Thread 1"
        W1Q["spare_queue<br/>FlowQueuePrivate"]
    end
    
    subgraph "Worker Thread N"  
        WNQ["spare_queue<br/>FlowQueuePrivate"]
    end
    
    GSP -->|"FlowSpareGetFromPool()"| W1Q
    GSP -->|"FlowSpareGetFromPool()"| WNQ
    W1Q -->|"FlowSparePoolReturnFlows()"| GSP
    WNQ -->|"FlowSparePoolReturnFlows()"| GSP
```

Sources: [src/flow-manager.c:1042-1187](), [src/flow-util.c:56-91](), [src/flow-worker.c:156-210](), [src/flow-hash.c:612-659]()

## Emergency Mode and Performance Adaptation

When Suricata approaches memory limits, the flow management system enters emergency mode with several adaptations:

### Emergency Mode Triggers and Recovery

```mermaid
stateDiagram-v2
    [*] --> Monitoring: "Monitor memcap and spare pool"
    Monitoring --> Emergency: "!FLOW_CHECK_MEMCAP() ||<br/>spare_pool exhausted"
    Emergency --> Aggressive: "SC_ATOMIC_OR(flow_flags, FLOW_EMERGENCY)"
    
    Aggressive: Emergency Processing<br/>- FlowTimeoutsEmergency()<br/>- Full hash table scan<br/>- Aggressive timeouts<br/>- TCP SYN-only flow creation
    
    Aggressive --> Recovery: "spare_pool > emergency_recovery%<br/>(30 consecutive checks)"
    Recovery --> Normal: "SC_ATOMIC_AND(flow_flags, ~FLOW_EMERGENCY)"
    Normal --> Monitoring: "FlowTimeoutsReset()"
```

**Emergency Mode Behavioral Changes**

1. **Flow Creation Restrictions**: Only TCP SYN packets create new flows
2. **Timeout Acceleration**: Uses `flow_timeouts_emerg` instead of `flow_timeouts_normal`  
3. **Hash Scanning**: Full table scan per cycle instead of incremental
4. **Spare Pool Sync**: Limited to once per second to reduce contention

Sources: [src/flow-manager.c:849-931](), [src/flow-hash.c:560-583](), [src/flow-private.h:54-64]()

---

# Page: TCP Stream Reassembly

# TCP Stream Reassembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app-layer-htp-body.c](src/app-layer-htp-body.c)
- [src/app-layer-htp-body.h](src/app-layer-htp-body.h)
- [src/app-layer.c](src/app-layer.c)
- [src/app-layer.h](src/app-layer.h)
- [src/stream-tcp-list.c](src/stream-tcp-list.c)
- [src/stream-tcp-private.h](src/stream-tcp-private.h)
- [src/stream-tcp-reassemble.c](src/stream-tcp-reassemble.c)
- [src/stream-tcp-reassemble.h](src/stream-tcp-reassemble.h)
- [src/stream-tcp-sack.c](src/stream-tcp-sack.c)
- [src/stream-tcp-sack.h](src/stream-tcp-sack.h)
- [src/stream-tcp-util.c](src/stream-tcp-util.c)
- [src/stream-tcp.c](src/stream-tcp.c)
- [src/stream-tcp.h](src/stream-tcp.h)
- [src/tests/stream-tcp-reassemble.c](src/tests/stream-tcp-reassemble.c)
- [src/tests/stream-tcp.c](src/tests/stream-tcp.c)
- [src/util-streaming-buffer.c](src/util-streaming-buffer.c)
- [src/util-streaming-buffer.h](src/util-streaming-buffer.h)

</details>



## Purpose and Scope

The TCP Stream Reassembly subsystem tracks TCP connections, handles out-of-order packet delivery, and reassembles application layer data streams. Core responsibilities include:

- **Connection State Management**: Tracking TCP sessions through `TcpSession` structures with full state machine support
- **Segment Ordering**: Managing TCP segments in red-black trees (`TCPSEG`) for efficient sequence-based access
- **Overlap Resolution**: Applying OS-specific policies to handle overlapping segments
- **Data Storage**: Using `StreamingBuffer` for efficient memory management and progressive data consumption
- **Application Layer Integration**: Providing reassembled data to protocol parsers through callback interfaces

The system processes segments through [src/stream-tcp-reassemble.c]() with segment insertion logic in [src/stream-tcp-list.c]() and storage in [src/util-streaming-buffer.c](). Session management occurs in [src/stream-tcp.c]().

For application layer protocol parsing that consumes reassembled streams, see [Application Layer Parsing](#5). For the broader packet processing pipeline, see [Packet Processing Pipeline](#3).

## Core Architecture

The TCP stream reassembly system consists of several interconnected components that work together to maintain TCP connection state and provide reassembled data streams.

```mermaid
graph TB
    subgraph "Session Management"
        TcpSession["TcpSession<br/>stream-tcp-private.h:283"]
        SessionPool["Session Pool<br/>ssn_pool"]
        SessionCache["Session Cache<br/>StreamTcpThreadCache"]
    end
    
    subgraph "Stream Tracking" 
        ClientStream["TcpStream client<br/>stream-tcp-private.h:106"]
        ServerStream["TcpStream server<br/>stream-tcp-private.h:106"]
        SegmentTree["Segment RB Tree<br/>TCPSEG seg_tree"]
        StreamBuffer["StreamingBuffer sb<br/>util-streaming-buffer"]
    end
    
    subgraph "Segment Management"
        TcpSegment["TcpSegment<br/>stream-tcp-private.h:72"]
        SegmentPool["Segment Pool<br/>segment_thread_pool"]
        SegmentCache["Segment Cache<br/>StreamTcpThreadCache"]
    end
    
    subgraph "Processing Logic"
        StreamTcpPacket["StreamTcpPacket()<br/>stream-tcp.c"]
        HandleSegment["StreamTcpReassembleHandleSegment()<br/>stream-tcp-reassemble.c"]
        InsertSegment["StreamTcpReassembleInsertSegment()<br/>stream-tcp-list.c"]
        OverlapHandler["DoHandleData()<br/>stream-tcp-list.c"]
    end
    
    SessionPool --> TcpSession
    TcpSession --> ClientStream
    TcpSession --> ServerStream
    ClientStream --> SegmentTree
    ServerStream --> SegmentTree
    SegmentTree --> TcpSegment
    SegmentPool --> TcpSegment
    ClientStream --> StreamBuffer
    ServerStream --> StreamBuffer
    
    StreamTcpPacket --> HandleSegment
    HandleSegment --> InsertSegment
    InsertSegment --> OverlapHandler
    OverlapHandler --> SegmentTree
    
    style TcpSession fill:#e1f5fe
    style TcpSegment fill:#f3e5f5
    style StreamTcpPacket fill:#fff3e0
```

**TCP Stream Reassembly Architecture**

Sources: [src/stream-tcp-private.h:283-299](), [src/stream-tcp.c:923-986](), [src/stream-tcp-reassemble.c:746-879](), [src/stream-tcp-list.c:634-695]()

## Data Structure Relationships

The reassembly system uses a hierarchical structure of data types to maintain connection state and segment ordering.

```mermaid
graph TB
    subgraph "Session Level"
        TcpSession["TcpSession"]
        SessionState["state: TCP_ESTABLISHED<br/>flags: STREAMTCP_FLAG_*<br/>reassembly_depth: uint32_t"]
    end
    
    subgraph "Stream Level" 
        ClientStream["TcpStream client"]
        ServerStream["TcpStream server"]
        StreamState["next_seq: uint32_t<br/>last_ack: uint32_t<br/>base_seq: uint32_t<br/>os_policy: uint8_t"]
    end
    
    subgraph "Segment Storage"
        SegTree["TCPSEG seg_tree<br/>(Red-Black Tree)"]
        StreamingBuf["StreamingBuffer sb"]
        TcpSeg1["TcpSegment"]
        TcpSeg2["TcpSegment"] 
        TcpSeg3["TcpSegment"]
        SegmentData["seq: uint32_t<br/>payload_len: uint16_t<br/>sbseg: StreamingBufferSegment"]
    end
    
    subgraph "SACK Support"
        SackTree["TCPSACK sack_tree<br/>(Red-Black Tree)"]
        SackRecord["StreamTcpSackRecord<br/>le/re: uint32_t"]
    end
    
    TcpSession --> SessionState
    TcpSession --> ClientStream
    TcpSession --> ServerStream
    ClientStream --> StreamState
    ServerStream --> StreamState
    ClientStream --> SegTree
    ServerStream --> SegTree
    ClientStream --> StreamingBuf
    ServerStream --> StreamingBuf
    ClientStream --> SackTree
    ServerStream --> SackTree
    
    SegTree --> TcpSeg1
    SegTree --> TcpSeg2  
    SegTree --> TcpSeg3
    TcpSeg1 --> SegmentData
    SackTree --> SackRecord
```

**TCP Stream Data Structure Hierarchy**

Sources: [src/stream-tcp-private.h:283-299](), [src/stream-tcp-private.h:106-142](), [src/stream-tcp-private.h:72-79](), [src/stream-tcp-private.h:46-50]()

## Session Lifecycle Management

TCP sessions are managed through a pool-based allocation system with caching for performance. The lifecycle includes creation, state tracking, and cleanup phases.

### Session Creation and Allocation

Sessions are allocated from a thread-local pool when new TCP connections are detected:

| Function | Purpose | Location |
|----------|---------|----------|
| `StreamTcpNewSession()` | Allocates new session from pool/cache | [src/stream-tcp.c:923-986]() |
| `StreamTcpThreadCacheGetSession()` | Fast allocation from thread cache | Referenced in stream-tcp.c |
| `StreamTcpSessionPoolAlloc()` | Pool-based session allocation | [src/stream-tcp.c:397-409]() |
| `StreamTcpSessionClear()` | Returns session to pool | [src/stream-tcp.c:351-373]() |

### Configuration and Initialization

The system supports extensive configuration through `TcpStreamCnf`:

```mermaid
graph LR
    subgraph "Configuration"
        StreamConfig["stream_config<br/>TcpStreamCnf"]
        Memcap["memcap: 64MB default<br/>reassembly_memcap: 256MB"]
        ChunkSizes["toserver_chunk_size: 2560<br/>toclient_chunk_size: 2560"]
        Policies["midstream: bool<br/>checksum_validation: bool<br/>urgent_policy: enum"]
    end
    
    subgraph "Runtime State"
        SessionPools["Session Pools<br/>ssn_pool"]
        SegmentPools["Segment Pools<br/>segment_thread_pool"]
        MemTracking["Memory Usage<br/>SC_ATOMIC st_memuse"]
    end
    
    StreamConfig --> Memcap
    StreamConfig --> ChunkSizes  
    StreamConfig --> Policies
    StreamConfig --> SessionPools
    StreamConfig --> SegmentPools
    StreamConfig --> MemTracking
```

**Configuration and Runtime State Management**

Sources: [src/stream-tcp.h:54-90](), [src/stream-tcp.c:488-857](), [src/stream-tcp.c:85-91]()

## TCP State Tracking

The system implements a comprehensive TCP state machine that tracks connection establishment, data transfer, and teardown phases.

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> TCP_NONE
    TCP_NONE --> TCP_SYN_SENT: "SYN packet"
    TCP_SYN_SENT --> TCP_SYN_RECV: "SYN/ACK response"
    TCP_SYN_RECV --> TCP_ESTABLISHED: "ACK completion"
    TCP_NONE --> TCP_ESTABLISHED: "Midstream pickup"
    
    TCP_ESTABLISHED --> TCP_FIN_WAIT1: "FIN from client"
    TCP_ESTABLISHED --> TCP_CLOSE_WAIT: "FIN from server"
    TCP_FIN_WAIT1 --> TCP_FIN_WAIT2: "ACK received"
    TCP_FIN_WAIT1 --> TCP_CLOSING: "FIN received"
    TCP_FIN_WAIT2 --> TCP_TIME_WAIT: "FIN received"
    TCP_CLOSE_WAIT --> TCP_LAST_ACK: "FIN sent"
    TCP_CLOSING --> TCP_TIME_WAIT: "ACK received"
    TCP_LAST_ACK --> TCP_CLOSED: "ACK received"
    TCP_TIME_WAIT --> TCP_CLOSED: "Timeout"
    
    TCP_ESTABLISHED --> TCP_CLOSED: "RST packet"
    TCP_SYN_SENT --> TCP_CLOSED: "RST packet" 
    TCP_SYN_RECV --> TCP_CLOSED: "RST packet"
```

**TCP State Machine Transitions**

### State Management Functions

The state transitions are handled by several key functions that validate packets and update connection state:

| Function | Purpose | Key Validations |
|----------|---------|-----------------|
| `StreamTcpPacketSetState()` | Updates session state | Flow state synchronization |
| `StreamTcpValidateAck()` | Validates ACK sequences | Sequence number bounds checking |
| `StreamTcpValidateRst()` | Validates RST packets | RST sequence validation |
| `StreamTcpStateDispatch()` | Routes packets by state | State-specific processing |

Sources: [src/stream-tcp-private.h:150-163](), [src/stream-tcp.c:988-1013](), [src/stream-tcp.c:205-208]()

## Segment Processing Workflow

Individual TCP segments undergo a multi-stage processing workflow that handles sequence validation, overlap detection, and data insertion.

```mermaid
flowchart TD
    PacketIn["TCP Packet Input"]
    HandleSegment["StreamTcpReassembleHandleSegment()<br/>stream-tcp-reassemble.c"]
    HandleData["StreamTcpReassembleHandleSegmentHandleData()<br/>stream-tcp-reassemble.c:746"]
    CheckDepth["StreamTcpReassembleCheckDepth()<br/>stream-tcp-reassemble.c:652<br/>Check reassembly_depth"]
    GetSegment["StreamTcpGetSegment()<br/>stream-tcp-reassemble.c:101<br/>Allocate from pool/cache"]
    
    subgraph "Segment Insertion"
        InsertSegment["StreamTcpReassembleInsertSegment()<br/>stream-tcp-list.c"]
        DoInsert["DoInsertSegment()<br/>stream-tcp-list.c:165<br/>Insert into seg_tree RB-Tree"]
        CheckOverlap["CheckOverlap()<br/>stream-tcp-list.c:124<br/>TCPSEG_RB_NEXT/PREV"]
        HandleBackward["DoHandleDataCheckBackwards()<br/>stream-tcp-list.c:416"]
        HandleForward["DoHandleDataCheckForward()<br/>stream-tcp-list.c:461"]
    end
    
    subgraph "Data Storage"
        InsertData["InsertSegmentDataCustom()<br/>stream-tcp-list.c:76<br/>StreamingBufferInsertAt()"]
        UpdateSBB["Update StreamingBufferBlock<br/>if gaps exist"]
    end
    
    PacketIn --> HandleSegment
    HandleSegment --> HandleData
    HandleData --> CheckDepth
    CheckDepth --> GetSegment
    GetSegment --> InsertSegment
    InsertSegment --> DoInsert
    DoInsert --> CheckOverlap
    CheckOverlap --> HandleBackward
    CheckOverlap --> HandleForward
    HandleBackward --> InsertData
    HandleForward --> InsertData
    InsertData --> UpdateSBB
    
    CheckDepth -->|"STREAMTCP_STREAM_FLAG_DEPTH_REACHED"| Drop["Set depth flag<br/>Return 0"]
    GetSegment -->|"segment_pool empty"| MemcapError["STREAM_REASSEMBLY_NO_SEGMENT<br/>Return -1"]
```

**Segment Processing Workflow with Code Entity Mapping**

The workflow begins when `StreamTcpReassembleHandleSegment()` is called from the main TCP packet handler. The system first checks reassembly depth limits using `StreamTcpReassembleCheckDepth()` which compares against `ssn->reassembly_depth`. If depth is not exceeded, a `TcpSegment` is allocated from the thread pool.

Segment insertion uses `DoInsertSegment()` to place the segment in the `seg_tree` red-black tree ordered by sequence number. The `CheckOverlap()` function walks the tree using `TCPSEG_RB_NEXT()` and `TCPSEG_RB_PREV()` to detect overlaps. When overlaps are found, `DoHandleDataCheckBackwards()` and `DoHandleDataCheckForward()` apply OS-specific policies by calling `DoHandleDataOverlap()`.

Sources: [src/stream-tcp-reassemble.c:746-879](), [src/stream-tcp-reassemble.c:652-719](), [src/stream-tcp-list.c:165-201](), [src/stream-tcp-list.c:124-154](), [src/stream-tcp-list.c:76-117](), [src/stream-tcp-list.c:416-450](), [src/stream-tcp-list.c:461-543]()

## Overlap Handling and OS Policies

The system implements OS-specific policies for handling overlapping TCP segments, which is critical for accurate traffic analysis and evasion detection.

### OS Policy Implementation

Different operating systems handle overlapping TCP segments differently. Suricata implements these policies to match the target OS behavior:

```mermaid
graph TB
    subgraph "Overlap Detection"
        NewSeg["New Segment<br/>seq: 100-110"]
        ExistingSeg["Existing Segment<br/>seq: 105-115"] 
        OverlapRegion["Overlap: 105-110"]
    end
    
    subgraph "OS Policies"
        Linux["OS_POLICY_LINUX<br/>Favor new data"]
        BSD["OS_POLICY_BSD<br/>Favor old data"]
        Windows["OS_POLICY_WINDOWS<br/>Favor old data"]
        Solaris["OS_POLICY_SOLARIS<br/>Context dependent"]
    end
    
    subgraph "Policy Application"
        DoHandleDataOverlap["DoHandleDataOverlap()<br/>Apply policy to buffer"]
        UpdateBuffer["Update segment buffer<br/>with policy result"]
        SetEvent["Set STREAM_REASSEMBLY_<br/>OVERLAP_DIFFERENT_DATA"]
    end
    
    NewSeg --> OverlapRegion
    ExistingSeg --> OverlapRegion
    OverlapRegion --> Linux
    OverlapRegion --> BSD
    OverlapRegion --> Windows
    OverlapRegion --> Solaris
    
    Linux --> DoHandleDataOverlap
    BSD --> DoHandleDataOverlap
    Windows --> DoHandleDataOverlap
    Solaris --> DoHandleDataOverlap
    DoHandleDataOverlap --> UpdateBuffer
    DoHandleDataOverlap --> SetEvent
```

**Overlap Handling with OS-Specific Policies**

### Policy Decision Logic

The overlap handling logic in `DoHandleDataOverlap()` implements complex decision trees based on segment positioning and OS policies:

| Overlap Type | OS Policy Behavior | Implementation |
|--------------|-------------------|----------------|
| Same start position | LINUX/SOLARIS: Use new data<br/>BSD/WINDOWS: Use old data | [src/stream-tcp-list.c:267-295]() |
| New starts before old | Most policies: Use new data<br/>Exception handling varies | [src/stream-tcp-list.c:298-334]() |
| New starts after old | SOLARIS/HPUX11: Use new data<br/>Others: Use old data | [src/stream-tcp-list.c:336-357]() |

Sources: [src/stream-tcp-reassemble.h:34-52](), [src/stream-tcp-list.c:221-408](), [src/stream-tcp-list.c:40-43]()

## Memory Management

The TCP stream reassembly system implements comprehensive memory management with configurable limits (memcaps) and usage tracking.

### Memory Allocation Architecture

```mermaid
graph TB
    subgraph "Memory Limits"
        StreamMemcap["Stream Memcap<br/>64MB default<br/>TcpSession allocation"]
        ReassemblyMemcap["Reassembly Memcap<br/>256MB default<br/>TcpSegment + data"]
    end
    
    subgraph "Allocation Tracking"
        StreamCounter["st_memuse<br/>SC_ATOMIC counter"]
        ReassemblyCounter["ra_memuse<br/>SC_ATOMIC counter"]
    end
    
    subgraph "Pool Management"
        SessionPool["Session Pool<br/>PoolThread ssn_pool"]
        SegmentPool["Segment Pool<br/>PoolThread segment_thread_pool"]
        ThreadCache["Thread Cache<br/>Fast allocation path"]
    end
    
    subgraph "Memory Functions"
        CheckMemcap["StreamTcpCheckMemcap()<br/>Pre-allocation check"]
        IncrMemuse["StreamTcpIncrMemuse()<br/>Usage increment"]
        DecrMemuse["StreamTcpDecrMemuse()<br/>Usage decrement"]
    end
    
    StreamMemcap --> StreamCounter
    ReassemblyMemcap --> ReassemblyCounter
    StreamCounter --> CheckMemcap
    ReassemblyCounter --> CheckMemcap
    SessionPool --> ThreadCache
    SegmentPool --> ThreadCache
    CheckMemcap --> IncrMemuse
    IncrMemuse --> DecrMemuse
```

**Memory Management Architecture**

### Exception Policy Handling

When memory limits are reached, the system applies configurable exception policies:

| Policy | IDS Mode Behavior | IPS Mode Behavior |
|--------|------------------|------------------|
| `EXCEPTION_POLICY_PASS_PACKET` | Continue processing | Continue processing |
| `EXCEPTION_POLICY_PASS_FLOW` | Skip flow processing | Skip flow processing |
| `EXCEPTION_POLICY_BYPASS_FLOW` | Mark flow bypass | Mark flow bypass |
| `EXCEPTION_POLICY_DROP_PACKET` | N/A (IDS) | Drop packet |
| `EXCEPTION_POLICY_DROP_FLOW` | N/A (IDS) | Drop flow |

Sources: [src/stream-tcp.c:85-91](), [src/stream-tcp.c:223-298](), [src/stream-tcp-reassemble.c:86-204](), [src/stream-tcp.c:95-142]()

## StreamingBuffer Architecture

The reassembly system uses the `StreamingBuffer` framework for efficient storage and progressive consumption of reassembled data. The buffer supports non-contiguous data (gaps), multi-region allocation, and sliding window management.

### Buffer Structure

```mermaid
graph TB
    subgraph "TcpStream"
        Stream["TcpStream client/server"]
        StreamSB["StreamingBuffer sb"]
        BaseSeq["base_seq: uint32_t<br/>SEQ at stream_offset"]
    end
    
    subgraph "StreamingBuffer"
        Region["StreamingBufferRegion region<br/>Primary buffer"]
        RegionNext["region.next<br/>Additional regions"]
        SBBTree["struct SBB sbb_tree<br/>Red-Black Tree"]
        Head["head: StreamingBufferBlock*<br/>RB_MIN of tree"]
    end
    
    subgraph "Buffer Regions"
        Buf["region.buf: uint8_t*<br/>Allocated memory"]
        BufSize["region.buf_size: uint32_t<br/>Allocation size"]
        BufOffset["region.buf_offset: uint32_t<br/>Data written"]
        StreamOffset["region.stream_offset: uint64_t<br/>Absolute offset"]
    end
    
    subgraph "StreamingBufferBlock"
        SBB["StreamingBufferBlock<br/>Tracks data blocks"]
        SBBOffset["offset: uint64_t"]
        SBBLen["len: uint32_t"]
        SBBCompare["SBBCompare()<br/>RB tree comparator"]
    end
    
    Stream --> StreamSB
    Stream --> BaseSeq
    StreamSB --> Region
    StreamSB --> SBBTree
    Region --> Buf
    Region --> BufSize
    Region --> BufOffset
    Region --> StreamOffset
    Region --> RegionNext
    SBBTree --> Head
    SBBTree --> SBB
    SBB --> SBBOffset
    SBB --> SBBLen
    SBB --> SBBCompare
```

**StreamingBuffer Data Structure**

### Buffer Operations

The buffer provides four main operations for managing reassembled data:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Insert | `StreamingBufferInsertAt(sb, cfg, seg, data, data_len, offset)` | Insert data at absolute offset, handles gaps |
| Retrieve | `StreamingBufferGetDataAtOffset(sb, &data, &data_len, offset)` | Get contiguous data from offset |
| Slide | `StreamingBufferSlideToOffset(sb, cfg, offset)` | Free data before offset, advance base |
| Query | `StreamingBufferGetConsecutiveDataRightEdge(sb)` | Get offset of last contiguous byte |

### Gap Handling with StreamingBufferBlock

When segments arrive out-of-order creating gaps, the system uses `StreamingBufferBlock` (SBB) structures in a red-black tree to track data blocks:

```mermaid
graph TB
    subgraph "Contiguous Data"
        RegionData["region.buf_offset: 1000<br/>region.stream_offset: 0"]
        NoGaps["sbb_tree: EMPTY<br/>All data contiguous"]
    end
    
    subgraph "Data With Gaps"
        RegionGap["region.buf_offset: 1000<br/>region.stream_offset: 0"]
        SBBTree["sbb_tree: Contains blocks"]
        SBB1["SBB1: offset=0, len=500"]
        SBB2["SBB2: offset=800, len=200"]
        Gap1["Gap: 500-800 (300 bytes)"]
    end
    
    RegionData --> NoGaps
    RegionGap --> SBBTree
    SBBTree --> SBB1
    SBBTree --> Gap1
    SBBTree --> SBB2
```

**Gap Representation with StreamingBufferBlock**

The buffer initializes SBB tracking in two scenarios:
1. `SBBInit()` - When first gap is created between existing and new data (called from [src/util-streaming-buffer.c:323-360]())
2. `SBBInitLeadingGap()` - When new data arrives before any existing data (called from [src/util-streaming-buffer.c:366-387]())

### Memory Configuration

Buffer memory is managed through `StreamingBufferConfig`:

```c
typedef struct StreamingBufferConfig_ {
    uint32_t buf_size;           // Initial buffer size (default: 2048)
    uint16_t max_regions;        // Max concurrent regions (0 = unlimited)
    uint32_t region_gap;         // Max gap before new region (default: 262144)
    void *(*Calloc)(size_t n, size_t size);
    void *(*Realloc)(void *ptr, size_t orig_size, size_t size);
    void (*Free)(void *ptr, size_t size);
} StreamingBufferConfig;
```

For TCP reassembly, the config is initialized in [src/stream-tcp-reassemble.c:471-520]() with custom memory functions that respect the reassembly memcap.

Sources: [src/util-streaming-buffer.h:108-118](), [src/util-streaming-buffer.h:84-90](), [src/util-streaming-buffer.h:95-99](), [src/util-streaming-buffer.c:323-360](), [src/util-streaming-buffer.c:366-387](), [src/stream-tcp-reassemble.c:471-520](), [src/util-streaming-buffer.h:65-72]()

## Application Layer Integration

The TCP stream reassembly system provides reassembled data to application layer parsers through a callback-based interface managed by the app-layer framework.

### App Layer Data Flow

```mermaid
flowchart TB
    subgraph "Reassembly Layer"
        HandleSegment["StreamTcpReassembleHandleSegment()<br/>stream-tcp-reassemble.c"]
        AppLayerCall["StreamTcpReassembleAppLayer()<br/>stream-tcp-reassemble.c:1020"]
        CheckLimits["StreamTcpReassembleRawCheckLimit()<br/>stream-tcp-reassemble.c:918<br/>Check min_inspect_depth"]
    end
    
    subgraph "App Layer Framework"
        TCPProtoDetect["TCPProtoDetect()<br/>app-layer.c:390<br/>Protocol detection"]
        HandleTCPData["AppLayerHandleTCPData()<br/>app-layer.c<br/>Main entry point"]
        ParserParse["AppLayerParserParse()<br/>app-layer-parser.c<br/>Invoke protocol parser"]
    end
    
    subgraph "Stream Buffer"
        StreamingBuffer["StreamingBuffer sb<br/>TcpStream structure"]
        GetData["StreamingBufferGetDataAtOffset()<br/>util-streaming-buffer.c"]
        SlideBuffer["StreamingBufferSlideToOffset()<br/>util-streaming-buffer.c<br/>Advance base offset"]
    end
    
    HandleSegment --> AppLayerCall
    AppLayerCall --> CheckLimits
    CheckLimits -->|"Has enough data"| HandleTCPData
    HandleTCPData --> TCPProtoDetect
    TCPProtoDetect -->|"f->alproto detected"| ParserParse
    ParserParse --> GetData
    GetData --> StreamingBuffer
    ParserParse -->|"Updates"| ProgressUpdate["app_progress_rel<br/>stream->app_progress_rel"]
    ProgressUpdate --> SlideBuffer
```

**Application Layer Integration Data Flow**

### Progress Tracking and Buffer Management

The system maintains multiple progress pointers in `TcpStream` to track different types of data consumption:

| Progress Field | Purpose | Updated By | Storage Offset |
|---------------|---------|------------|----------------|
| `app_progress_rel` | Application layer parsing | Protocol parsers via `StreamTcpUpdateAppLayerProgress()` | Relative to `base_seq` |
| `raw_progress_rel` | Raw reassembly progress | Detection engine | Relative to `base_seq` |
| `log_progress_rel` | Logging/output progress | Log output via `StreamReassembleLog()` | Relative to `base_seq` |
| `base_seq` | Base sequence number | Stream reassembly | Absolute TCP SEQ |

The absolute stream offset is calculated as `STREAM_BASE_OFFSET(stream) + progress_rel`, where `STREAM_BASE_OFFSET` returns `stream->sb.region.stream_offset`.

### Callback Interface

Application layer parsers receive data through `AppLayerParserParse()` which calls protocol-specific callbacks:

```mermaid
graph LR
    AppLayerParse["AppLayerParserParse()<br/>ThreadVars, alp_tctx, Flow"]
    GetParser["AppLayerParserGetParser()<br/>Get protocol parser"]
    ParserTS["Parser->StateParseTS()<br/>STREAM_TOSERVER"]
    ParserTC["Parser->StateParseTC()<br/>STREAM_TOCLIENT"]
    
    AppLayerParse --> GetParser
    GetParser --> ParserTS
    GetParser --> ParserTC
    ParserTS --> UpdateProgress["Update stream->app_progress_rel"]
    ParserTC --> UpdateProgress
```

**Parser Callback Invocation**

Sources: [src/stream-tcp-reassemble.c:1020-1297](), [src/stream-tcp-reassemble.c:918-951](), [src/app-layer.c:390-580](), [src/stream-tcp-private.h:127-133](), [src/stream-tcp.c:1068-1101]()

## Configuration

The TCP stream reassembly system supports extensive configuration through the `stream` section of `suricata.yaml`.

### Key Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `stream.memcap` | 64MB | Memory limit for TCP sessions |
| `stream.reassembly.memcap` | 256MB | Memory limit for reassembly segments |
| `stream.reassembly.depth` | 0 (unlimited) | Maximum reassembly depth per stream |
| `stream.reassembly.toserver-chunk-size` | 2560 | Data chunk size to server |
| `stream.reassembly.toclient-chunk-size` | 2560 | Data chunk size to client |
| `stream.midstream` | true | Allow midstream session pickup |
| `stream.checksum-validation` | true | Validate TCP checksums |

### Advanced Configuration Options

```mermaid
graph TB
    subgraph "Reassembly Control"
        DepthConfig["reassembly.depth<br/>Limit per-stream depth"]
        ChunkConfig["chunk-size<br/>Control output chunks"]
        RawConfig["reassembly.raw<br/>Enable/disable raw output"]
    end
    
    subgraph "Exception Policies"
        MemcapPolicy["memcap-policy<br/>Handle memory exhaustion"]
        ReassemblyPolicy["reassembly.memcap-policy<br/>Handle reassembly limits"]
        MidstreamPolicy["midstream-policy<br/>Handle midstream pickups"]
    end
    
    subgraph "Protocol Handling"
        UrgentPolicy["reassembly.urgent.policy<br/>Handle URG data<br/>inline|drop|oob|gap"]
        ChecksumValidation["checksum-validation<br/>Validate packet integrity"]
        AsyncOneside["async-oneside<br/>Handle asymmetric flows"]
    end
    
    DepthConfig --> MemcapPolicy
    ChunkConfig --> ReassemblyPolicy
    RawConfig --> MidstreamPolicy
    UrgentPolicy --> ChecksumValidation
    ChecksumValidation --> AsyncOneside
```

**Configuration Categories and Dependencies**

Sources: [src/stream-tcp.c:488-857](), [src/stream-tcp.h:45-51](), [src/stream-tcp.h:80-84]()

---

# Page: Detection Engine

# Detection Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/src/encryption.rs](rust/src/encryption.rs)
- [rust/src/quic/detect.rs](rust/src/quic/detect.rs)
- [rust/src/quic/quic.rs](rust/src/quic/quic.rs)
- [rust/src/ssh/detect.rs](rust/src/ssh/detect.rs)
- [src/Makefile.am](src/Makefile.am)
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
- [src/detect-engine-register.c](src/detect-engine-register.c)
- [src/detect-engine-register.h](src/detect-engine-register.h)
- [src/detect-engine-siggroup.c](src/detect-engine-siggroup.c)
- [src/detect-engine-tag.h](src/detect-engine-tag.h)
- [src/detect-engine.c](src/detect-engine.c)
- [src/detect-engine.h](src/detect-engine.h)
- [src/detect-parse.c](src/detect-parse.c)
- [src/detect.c](src/detect.c)
- [src/detect.h](src/detect.h)
- [src/runmode-unittests.c](src/runmode-unittests.c)
- [src/tests/detect-engine-alert.c](src/tests/detect-engine-alert.c)
- [src/util-lua-ssh.c](src/util-lua-ssh.c)

</details>



The Detection Engine is Suricata's core IDS/IPS component responsible for evaluating packets and application layer transactions against loaded rules (signatures) to generate alerts or apply actions. It implements a multi-stage pipeline that optimizes performance through signature grouping, prefiltering, and multi-pattern matching.

**Related Pages:**
- For details on the detection pipeline execution and inspection engines, see [Detection Engine Framework](#4.1)
- For information on the signature table and keyword registration system, see [Signature Registration and Management](#4.2)
- For rule syntax and keyword documentation, see [Rule Language and Keywords](#4.3)
- For packet processing flow before detection, see [Packet Processing Pipeline](#3)
- For application layer parsing that feeds detection, see [Application Layer Parsing](#5)

## Architecture Overview

The Detection Engine consists of several interconnected subsystems that work together to efficiently match rules against network traffic.

```mermaid
graph TB
    subgraph "Rule Loading"
        RULEFILE["Rule Files<br/>(*.rules)"]
        PARSER["Rule Parser<br/>SigParse"]
        SIGTABLE["Signature Table<br/>sigmatch_table[]"]
        SIGLIST["Signature List<br/>DetectEngineCtx->sig_list"]
    end
    
    subgraph "Engine Build Phase"
        ANALYZER["Rule Analyzer<br/>EngineAnalysisCtx"]
        BUILDER["Signature Builder<br/>SigGroupBuild2"]
        IPONLY["IP-Only Engine<br/>IPOnlyCIDRItem"]
        GROUPING["Signature Grouping<br/>SigGroupHead"]
        MPM["MPM Initialization<br/>MpmCtx"]
        PREFILTER["Prefilter Setup<br/>PrefilterEngine"]
    end
    
    subgraph "Runtime Detection"
        PACKET["Packet Input<br/>Packet *p"]
        IPCHECK["IP-Only Check<br/>IPOnlyMatchPacket"]
        GETSGH["Get SigGroupHead<br/>SigMatchSignaturesGetSgh"]
        RUNPREFILTER["Run Prefilters<br/>DetectRunPrefilterPkt"]
        PKTRULES["Packet Rules<br/>DetectRulePacketRules"]
        TXRULES["Transaction Rules<br/>DetectRunTx"]
        ALERT["Alert Generation<br/>PacketAlertAppend"]
    end
    
    RULEFILE --> PARSER
    PARSER --> SIGLIST
    SIGTABLE --> PARSER
    
    SIGLIST --> ANALYZER
    ANALYZER --> BUILDER
    BUILDER --> IPONLY
    BUILDER --> GROUPING
    BUILDER --> MPM
    BUILDER --> PREFILTER
    
    PACKET --> IPCHECK
    IPCHECK --> GETSGH
    GETSGH --> RUNPREFILTER
    RUNPREFILTER --> PKTRULES
    PKTRULES --> TXRULES
    TXRULES --> ALERT
    
    IPONLY -.used by.-> IPCHECK
    GROUPING -.used by.-> GETSGH
    MPM -.used by.-> RUNPREFILTER
    PREFILTER -.used by.-> RUNPREFILTER
```

**Sources:** [src/detect-engine.c:1-300](), [src/detect.c:1-250](), [src/detect-engine-build.c:1-100]()

### Core Data Structures

The Detection Engine's primary data structures organize rules for efficient matching:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `DetectEngineCtx` | Global detection engine context containing all rules and configuration | [src/detect.h:850-1050]() |
| `Signature` | Individual rule representation with match conditions and metadata | [src/detect.h:668-751]() |
| `SigGroupHead` | Group of signatures sharing protocol/port/direction characteristics | [src/detect.h:1308-1388]() |
| `SigTableElmt` | Keyword registration entry in the signature table | [src/detect.h:1422-1470]() |
| `SigMatch` | Single match condition within a signature (linked list) | [src/detect.h:355-361]() |
| `DetectEngineThreadCtx` | Per-thread detection state and match queue | [src/detect.h:1089-1194]() |

**Sources:** [src/detect.h:668-1470](), [src/detect-engine.h:1-100]()

## Detection Pipeline

The detection pipeline processes packets through multiple stages, applying optimizations to avoid unnecessary rule evaluation.

```mermaid
flowchart TB
    START["Packet Arrives<br/>DetectRun()"]
    
    SETUP["Setup Scratchpad<br/>DetectRunSetup()"]
    START --> SETUP
    
    IPONLY["IP-Only Rules Check<br/>DetectRunInspectIPOnly()"]
    SETUP --> IPONLY
    
    GETSGH["Get Signature Group<br/>DetectRunGetRuleGroup()"]
    IPONLY --> GETSGH
    
    CHECKSGH{SigGroupHead<br/>Found?}
    GETSGH --> CHECKSGH
    
    CHECKSGH -->|No| END["Cleanup & Return<br/>DetectRunCleanup()"]
    
    PREFILTER["Run Prefilters<br/>DetectRunPrefilterPkt()"]
    CHECKSGH -->|Yes| PREFILTER
    
    PMQ["Populate Match Queue<br/>PrefilterMatchQueue"]
    PREFILTER --> PMQ
    
    PKTRULES["Packet Rule Inspection<br/>DetectRulePacketRules()"]
    PMQ --> PKTRULES
    
    CHECKPOLICY{Packet Policy<br/>Drop/Accept?}
    PKTRULES --> CHECKPOLICY
    
    CHECKPOLICY -->|Yes| POSTMATCH
    
    CHECKFLOW{Has Flow &<br/>AppLayer State?}
    CHECKPOLICY -->|No| CHECKFLOW
    
    CHECKFLOW -->|No| POSTMATCH
    
    FRAMES["Frame Inspection<br/>DetectRunFrames()"]
    CHECKFLOW -->|Yes| FRAMES
    
    TXINSPECT["Transaction Inspection<br/>DetectRunTx()"]
    FRAMES --> TXINSPECT
    
    POSTMATCH["Post-Match Processing<br/>DetectRunPostRules()"]
    TXINSPECT --> POSTMATCH
    
    POSTMATCH --> END
```

**Sources:** [src/detect.c:110-250](), [src/detect.c:431-503]()

### Pipeline Stages

#### 1. Setup Phase

The setup phase initializes per-packet detection context:

```c
// Simplified from src/detect.c:84-86
static DetectRunScratchpad DetectRunSetup(const DetectEngineCtx *de_ctx,
        DetectEngineThreadCtx *det_ctx, Packet *const p, Flow *const pflow,
        const uint8_t default_action);
```

This determines:
- Application protocol (`alproto`)
- Flow flags (stream state, direction)
- Default action policy (drop vs accept)
- Decoder events presence

**Sources:** [src/detect.c:84-86]()

#### 2. IP-Only Fast Path

IP-only rules are evaluated first for packets at the start of flows:

```c
// From src/detect.c:483-502
static void DetectRunInspectIPOnly(ThreadVars *tv, const DetectEngineCtx *de_ctx,
        DetectEngineThreadCtx *det_ctx, Flow * const pflow, Packet * const p)
{
    if (pflow) {
        if (p->flowflags & (FLOW_PKT_TOSERVER_FIRST | FLOW_PKT_TOCLIENT_FIRST)) {
            IPOnlyMatchPacket(tv, de_ctx, det_ctx, &de_ctx->io_ctx, p);
        }
    } else {
        IPOnlyMatchPacket(tv, de_ctx, det_ctx, &de_ctx->io_ctx, p);
    }
}
```

IP-only rules contain no payload or application layer inspection and can match on addresses, ports, and basic packet properties alone. These are optimized in a separate CIDR tree structure.

**Sources:** [src/detect.c:483-502](), [src/detect-engine-iponly.h:1-50]()

#### 3. Signature Group Selection

Based on packet characteristics (protocol, ports, direction), the appropriate `SigGroupHead` is selected:

```c
// From src/detect.c:282-327
const SigGroupHead *SigMatchSignaturesGetSgh(const DetectEngineCtx *de_ctx,
        const Packet *p)
{
    // Select based on protocol
    int proto = PacketGetIPProto(p);
    const int dir = (p->flowflags & FLOW_PKT_TOCLIENT) == 0;
    
    if (proto == IPPROTO_TCP) {
        DetectPort *list = de_ctx->flow_gh[dir].tcp;
        const uint16_t port = dir ? p->dp : p->sp;
        DetectPort *sghport = DetectPortLookupGroup(list, port);
        if (sghport != NULL)
            sgh = sghport->sh;
    }
    // ... UDP, other protocols
}
```

The signature group head is cached in the flow for subsequent packets.

**Sources:** [src/detect.c:282-327](), [src/detect.c:431-481]()

#### 4. Prefiltering

Prefilters narrow down candidate signatures before full inspection:

```mermaid
graph LR
    PREFILTER_START["Prefilter Engines"]
    
    MPM["MPM Prefilter<br/>Fast Pattern Match"]
    FLOWBITS["Flowbits Prefilter<br/>Check Required Bits"]
    DSIZE["Dsize Prefilter<br/>Packet Size Check"]
    PROTO["Protocol Prefilter<br/>App Proto Check"]
    
    PMQ["PrefilterMatchQueue<br/>Candidate Signatures"]
    
    MATCHARRAY["Build match_array<br/>From PMQ + sig_array"]
    
    PREFILTER_START --> MPM
    PREFILTER_START --> FLOWBITS
    PREFILTER_START --> DSIZE
    PREFILTER_START --> PROTO
    
    MPM --> PMQ
    FLOWBITS --> PMQ
    DSIZE --> PMQ
    PROTO --> PMQ
    
    PMQ --> MATCHARRAY
```

Each prefilter engine adds matching signature IDs to the `PrefilterMatchQueue`. The queue is then deduplicated and converted to a signature pointer array for inspection.

**Sources:** [src/detect.c:329-351](), [src/detect-engine-prefilter.c:1-100]()

#### 5. Rule Inspection

Candidate signatures are inspected through multiple engines:

- **Packet Engines:** Inspect packet headers and payload
- **Application Layer Engines:** Inspect parsed protocol buffers
- **Frame Engines:** Inspect protocol-specific frame data

Each signature contains inspection engines organized by buffer type:

```c
// From src/detect.h:668-751
typedef struct Signature_ {
    // ... metadata fields ...
    
    DetectEngineAppInspectionEngine *app_inspect;
    DetectEnginePktInspectionEngine *pkt_inspect;
    DetectEngineFrameInspectionEngine *frame_inspect;
    
    SigMatchData *sm_arrays[DETECT_SM_LIST_MAX];
} Signature;
```

**Sources:** [src/detect.h:668-751](), [src/detect.c:508-700]()

## Signature Structure

A `Signature` represents a single detection rule in memory after parsing and initialization.

```mermaid
graph TB
    SIG["Signature<br/>struct Signature_"]
    
    META["Metadata<br/>sid, gid, rev, msg<br/>priority, classtype"]
    PROTO["Protocol Match<br/>DetectProto<br/>src/dst addresses<br/>src/dst ports"]
    FLAGS["Flags<br/>SIG_FLAG_TOSERVER<br/>SIG_FLAG_APPLAYER<br/>SIG_FLAG_REQUIRE_STREAM"]
    INIT["Init Data<br/>SignatureInitData<br/>Build-time info"]
    
    ENGINES["Inspection Engines"]
    PKT_ENG["Packet Engines<br/>DetectEnginePktInspectionEngine"]
    APP_ENG["App Layer Engines<br/>DetectEngineAppInspectionEngine"]
    FRAME_ENG["Frame Engines<br/>DetectEngineFrameInspectionEngine"]
    
    SMARRAYS["SigMatch Arrays<br/>sm_arrays[DETECT_SM_LIST_MAX]"]
    MATCH["DETECT_SM_LIST_MATCH<br/>Packet-level matches"]
    PMATCH["DETECT_SM_LIST_PMATCH<br/>Payload matches"]
    POSTMATCH["DETECT_SM_LIST_POSTMATCH<br/>Post-match actions"]
    
    SIG --> META
    SIG --> PROTO
    SIG --> FLAGS
    SIG --> INIT
    SIG --> ENGINES
    SIG --> SMARRAYS
    
    ENGINES --> PKT_ENG
    ENGINES --> APP_ENG
    ENGINES --> FRAME_ENG
    
    SMARRAYS --> MATCH
    SMARRAYS --> PMATCH
    SMARRAYS --> POSTMATCH
```

**Sources:** [src/detect.h:668-751]()

### Signature Types

Rules are classified by type to optimize inspection:

```c
// From src/detect.h:64-80
enum SignatureType {
    SIG_TYPE_NOT_SET = 0,
    SIG_TYPE_IPONLY,       // IP address/port only
    SIG_TYPE_LIKE_IPONLY,  // Packet engine, IP-only effects
    SIG_TYPE_PDONLY,       // Protocol detection only
    SIG_TYPE_DEONLY,       // Decoder event only
    SIG_TYPE_PKT,          // Packet inspection
    SIG_TYPE_PKT_STREAM,   // Packet + stream inspection
    SIG_TYPE_STREAM,       // Stream-only inspection
    SIG_TYPE_APPLAYER,     // App-layer (non-transaction)
    SIG_TYPE_APP_TX,       // Transaction-based
    SIG_TYPE_MAX,
};
```

The type determines which detection table the rule is added to and when it is evaluated.

**Sources:** [src/detect.h:64-80](), [src/detect-engine.h:1-30]()

### Detection Tables

Signatures are organized into detection tables for efficient evaluation:

```c
// From src/detect.h:552-567
enum DetectTable {
    DETECT_TABLE_NOT_SET = 0,
    DETECT_TABLE_PACKET_PRE_FLOW,    // Before flow establishment
    DETECT_TABLE_PACKET_PRE_STREAM,  // Before stream reassembly
    DETECT_TABLE_PACKET_FILTER,      // Packet filtering rules
    DETECT_TABLE_PACKET_TD,          // Packet with threat detection
    DETECT_TABLE_APP_FILTER,         // App-layer filtering
    DETECT_TABLE_APP_TD,             // App-layer threat detection
};
```

**Sources:** [src/detect.h:552-567](), [src/detect-engine.c:131-151]()

## Signature Grouping

Signature grouping organizes rules by common characteristics to minimize the number of rules evaluated per packet.

```mermaid
graph TB
    subgraph "Grouping Hierarchy"
        DIRECTION["Flow Direction<br/>ToServer / ToClient"]
        
        PROTO_TCP["Protocol: TCP"]
        PROTO_UDP["Protocol: UDP"]
        PROTO_OTHER["Protocol: Other"]
        
        PORT_80["Port 80"]
        PORT_443["Port 443"]
        PORT_ANY["Port ANY"]
        
        SGH_80["SigGroupHead<br/>TCP:80:ToServer"]
        SGH_443["SigGroupHead<br/>TCP:443:ToServer"]
        SGH_ANY["SigGroupHead<br/>TCP:ANY:ToServer"]
    end
    
    DIRECTION --> PROTO_TCP
    DIRECTION --> PROTO_UDP
    DIRECTION --> PROTO_OTHER
    
    PROTO_TCP --> PORT_80
    PROTO_TCP --> PORT_443
    PROTO_TCP --> PORT_ANY
    
    PORT_80 --> SGH_80
    PORT_443 --> SGH_443
    PORT_ANY --> SGH_ANY
    
    SGH_80 --> SIG_ARRAY["sig_array<br/>Bitarray of sigs"]
    SGH_80 --> MPM_CTX["mpm_ctx<br/>Multi-Pattern Matcher"]
    SGH_80 --> PREFILTERS["prefilter_engines<br/>Prefilter list"]
    SGH_80 --> MATCH_ARRAY["match_array<br/>Sorted sig pointers"]
```

**Sources:** [src/detect-engine-siggroup.c:1-100](), [src/detect.h:1308-1388]()

### SigGroupHead Structure

The `SigGroupHead` is the central structure for signature grouping:

```c
// From src/detect.h:1308-1388
typedef struct SigGroupHead_ {
    uint16_t sig_cnt;           // Number of sigs in group
    uint32_t flags;             // Group characteristics
    
    // Signature membership
    BitArray *sig_array;        // Which signatures are in this group
    
    // Multi-Pattern Matching
    MpmCtx *mpm_ctx;            // MPM context for fast patterns
    
    // Prefiltering
    PrefilterEngine *prefilter_engines;
    
    // Final signature list for inspection
    Signature **match_array;    // Sorted array of signature pointers
    uint32_t match_array_cnt;
    
    // Statistics
    uint32_t filestore_cnt;     // Filestore keyword count
} SigGroupHead;
```

**Sources:** [src/detect.h:1308-1388]()

### Building Signature Groups

Signature groups are built during the engine initialization:

```c
// From src/detect-engine-build.c
int SigGroupBuild2(DetectEngineCtx *de_ctx)
{
    // 1. Create DetectPort structures for each unique port/range
    // 2. For each port, determine which signatures apply
    // 3. Create SigGroupHead for each unique signature set
    // 4. Initialize MPM contexts in each SigGroupHead
    // 5. Set up prefilter engines
    // 6. Build match_array for efficient iteration
}
```

The algorithm groups signatures with identical protocol/port/direction characteristics to avoid redundant MPM and prefilter initialization.

**Sources:** [src/detect-engine-build.c:1-200](), [src/detect-engine-siggroup.c:100-500]()

## Multi-Pattern Matching (MPM)

The MPM subsystem provides fast pattern matching across all signatures in a group.

```mermaid
graph TB
    EXTRACT["Extract Fast Patterns<br/>DetectMpmPreparePatterns"]
    
    CONTENT["Content Keywords<br/>Longest/most specific"]
    
    MPM_INIT["Initialize MPM<br/>MpmFactoryRegisterMpmCtxProfile"]
    
    ALGO{MPM Algorithm}
    
    AC["Aho-Corasick<br/>util-mpm-ac.c"]
    HS["Hyperscan<br/>util-mpm-hs.c"]
    
    ADD_PATTERNS["Add Patterns<br/>MpmAddPatternCI/CS"]
    
    PREPARE["Prepare MPM<br/>MpmPreparePatterns"]
    
    RUNTIME["Runtime Search<br/>MpmSearch"]
    
    CALLBACKS["Pattern Callbacks<br/>Add to PrefilterMatchQueue"]
    
    EXTRACT --> CONTENT
    CONTENT --> MPM_INIT
    
    MPM_INIT --> ALGO
    
    ALGO --> AC
    ALGO --> HS
    
    AC --> ADD_PATTERNS
    HS --> ADD_PATTERNS
    
    ADD_PATTERNS --> PREPARE
    
    PREPARE --> RUNTIME
    RUNTIME --> CALLBACKS
```

**Sources:** [src/detect-engine-mpm.c:1-150](), [src/util-mpm.h:1-100]()

### Fast Pattern Selection

Each signature can specify a fast pattern using the `fast_pattern` keyword, or the engine automatically selects one:

```c
// From src/detect-engine-mpm.c
static int DetectMpmPreparePatterns(DetectEngineCtx *de_ctx, Signature *s)
{
    // 1. Look for explicit fast_pattern keyword
    // 2. If not found, select longest content match
    // 3. Prefer case-sensitive over case-insensitive
    // 4. Prefer patterns without modifiers (depth, offset, etc)
    // 5. Store selected pattern in s->init_data->mpm_sm
}
```

**Sources:** [src/detect-fast-pattern.c:1-100](), [src/detect-engine-mpm.c:150-300]()

### MPM Context Types

Different MPM contexts are created for different buffer types:

| Context | Purpose | Location |
|---------|---------|----------|
| Packet payload | TCP/UDP payload inspection | [src/detect-engine-mpm.c:400-500]() |
| HTTP URI | HTTP URI buffer inspection | [src/detect-engine-mpm.c:500-600]() |
| HTTP headers | HTTP header buffer inspection | [src/detect-engine-mpm.c:600-700]() |
| DNS query | DNS query name inspection | [src/detect-engine-mpm.c:700-800]() |
| TLS SNI | TLS Server Name Indication | [src/detect-engine-mpm.c:800-900]() |

Each buffer type can have its own MPM configuration and algorithm selection.

**Sources:** [src/detect-engine-mpm.c:66-76]()

## Inspection Engines

Inspection engines implement the actual matching logic for different keyword types.

```mermaid
graph LR
    subgraph "Packet Inspection"
        PKT_BUF["Packet Buffer<br/>InspectionBufferPktInspectFunc"]
        PKT_HDR["Header Fields<br/>ttl, flags, etc"]
    end
    
    subgraph "Application Layer Inspection"
        APP_BUF["App Layer Buffer<br/>InspectionBufferGetDataPtr"]
        HTTP_URI["http.uri"]
        HTTP_HEADER["http.header"]
        DNS_QUERY["dns.query"]
        TLS_SNI["tls.sni"]
    end
    
    subgraph "Frame Inspection"
        FRAME_BUF["Frame Buffer<br/>InspectionBufferFrameInspectFunc"]
        HTTP2_FRAME["HTTP/2 Frames"]
        SMB_FRAME["SMB Frames"]
    end
    
    subgraph "Inspection Functions"
        CONTENT_MATCH["Content Match<br/>DetectEngineContentInspection"]
        PCRE_MATCH["PCRE Match<br/>DetectPcrePayloadMatch"]
        BYTE_TEST["Byte Test<br/>DetectBytetestDoMatch"]
    end
    
    PKT_BUF --> CONTENT_MATCH
    APP_BUF --> CONTENT_MATCH
    FRAME_BUF --> CONTENT_MATCH
    
    PKT_BUF --> PCRE_MATCH
    APP_BUF --> PCRE_MATCH
    
    PKT_BUF --> BYTE_TEST
    APP_BUF --> BYTE_TEST
```

**Sources:** [src/detect.h:396-522](), [src/detect-engine.c:156-192]()

### Inspection Engine Registration

Inspection engines are registered at startup for each buffer type:

```c
// Packet inspection engine registration
void DetectPktInspectEngineRegister(const char *name,
        InspectionBufferGetPktDataPtr GetPktData,
        InspectionBufferPktInspectFunc Callback);

// App-layer inspection engine registration  
void DetectAppLayerInspectEngineRegister(const char *name, AppProto alproto,
        uint32_t dir, int progress,
        InspectEngineFuncPtr Callback,
        InspectionBufferGetDataPtr GetData);

// Frame inspection engine registration
void DetectEngineFrameInspectEngineRegister(DetectEngineCtx *de_ctx,
        const char *name, int dir,
        InspectionBufferFrameInspectFunc Callback,
        AppProto alproto, uint8_t type);
```

**Sources:** [src/detect-engine.c:156-192](), [src/detect-engine.c:196-316](), [src/detect-engine.c:451-492]()

### Generic Inspection Functions

The engine provides generic inspection functions that work across buffer types:

```c
// Generic buffer inspection
uint8_t DetectEngineInspectBufferGeneric(
        DetectEngineCtx *de_ctx, DetectEngineThreadCtx *det_ctx,
        const DetectEngineAppInspectionEngine *engine,
        const Signature *s, Flow *f, uint8_t flags,
        void *alstate, void *txv, uint64_t tx_id);

// Multi-buffer inspection (for buffers with multiple instances)
uint8_t DetectEngineInspectMultiBufferGeneric(
        DetectEngineCtx *de_ctx, DetectEngineThreadCtx *det_ctx,
        const DetectEngineAppInspectionEngine *engine,
        const Signature *s, Flow *f, uint8_t flags,
        void *alstate, void *txv, uint64_t tx_id);
```

These functions retrieve the buffer data and execute the registered `SigMatchData` for each keyword.

**Sources:** [src/detect-engine-content-inspection.c:1-200]()

## Alert Generation

When a signature matches, the detection engine generates alerts and applies rule actions.

```mermaid
flowchart TB
    MATCH["Signature Match"]
    
    THRESHOLD["Check Thresholds<br/>PacketAlertThreshold"]
    MATCH --> THRESHOLD
    
    SUPPRESS{Suppressed?}
    THRESHOLD --> SUPPRESS
    
    SUPPRESS -->|Yes| SKIP["Skip Alert<br/>Apply Action Only"]
    
    APPEND["Append Alert<br/>PacketAlertAppend"]
    SUPPRESS -->|No| APPEND
    
    PA["Create PacketAlert<br/>action, s, tx_id"]
    APPEND --> PA
    
    CHECKDUP{Duplicate?}
    PA --> CHECKDUP
    
    CHECKDUP -->|Yes| MERGE["Merge or Skip"]
    
    STORE["Store in p->alerts[]"]
    CHECKDUP -->|No| STORE
    
    POSTMATCH["Post-Match Processing<br/>DetectRunPostMatch"]
    STORE --> POSTMATCH
    
    FLOWBITS["Set Flowbits<br/>FlowbitSet"]
    TAG["Apply Tags<br/>DetectTagPacket"]
    FILESTORE["File Storage<br/>DetectFilestorePostMatch"]
    
    POSTMATCH --> FLOWBITS
    POSTMATCH --> TAG
    POSTMATCH --> FILESTORE
    
    FINALIZE["Finalize Alerts<br/>PacketAlertFinalize"]
    FLOWBITS --> FINALIZE
    TAG --> FINALIZE
    FILESTORE --> FINALIZE
    
    ACTION["Apply Actions<br/>Pass/Drop/Reject"]
    FINALIZE --> ACTION
```

**Sources:** [src/detect-engine-alert.c:1-150](), [src/detect.c:252-272]()

### PacketAlert Structure

Each alert is stored in a `PacketAlert` structure:

```c
// From src/packet.h
typedef struct PacketAlert_ {
    SigIntId num;              // Signature internal ID
    uint8_t action;            // ACTION_ALERT, ACTION_DROP, etc
    uint8_t flags;             // PACKET_ALERT_FLAG_*
    const Signature *s;        // Pointer to signature
    uint64_t tx_id;            // Transaction ID (or PACKET_ALERT_NOTX)
    int64_t frame_id;          // Frame ID (if frame-based)
} PacketAlert;
```

Alerts are stored in the packet's `alerts[]` array and later processed by output modules.

**Sources:** [src/packet.h:300-350]()

### Threshold and Suppression

Thresholds control alert frequency:

- **threshold:** Alert after N matches within T seconds
- **limit:** Alert at most N times within T seconds  
- **both:** Combination of threshold and limit
- **suppress:** Completely suppress alerts matching criteria

```c
// From src/detect-engine-alert.c:73-131
static int PacketAlertHandle(const DetectEngineCtx *de_ctx,
        DetectEngineThreadCtx *det_ctx, const Signature *s,
        Packet *p, PacketAlert *pa)
{
    // Check suppressions first
    if (s->sm_arrays[DETECT_SM_LIST_SUPPRESS] != NULL) {
        // Returns 0 to suppress, 1 to alert, 2 to apply action only
        ret = PacketAlertThreshold(de_ctx, det_ctx, td, p, s, pa);
    }
    
    // Then check thresholds
    if (s->sm_arrays[DETECT_SM_LIST_THRESHOLD] != NULL) {
        ret = PacketAlertThreshold(de_ctx, det_ctx, td, p, s, pa);
    }
}
```

**Sources:** [src/detect-engine-alert.c:73-131](), [src/detect-engine-threshold.c:1-200]()

## Performance Optimization Techniques

The Detection Engine employs several strategies to maximize throughput:

### 1. IP-Only Fast Path

Rules with only IP/port conditions skip the full pipeline:
- Evaluated once per flow direction
- Stored in CIDR tree for O(log n) lookup
- No payload or app-layer inspection

**Sources:** [src/detect-engine-iponly.c:1-100](), [src/detect-engine-build.c:184-254]()

### 2. Signature Grouping

Groups signatures with identical protocol/port/direction:
- Reduces MPM initialization overhead
- Shares prefilter engines across signatures
- Minimizes per-packet decision tree traversal

**Sources:** [src/detect-engine-siggroup.c:1-100]()

### 3. Prefiltering

Eliminates signatures before expensive inspection:
- MPM prefilter: Only inspect sigs with pattern matches
- Flowbits prefilter: Skip sigs requiring unset flowbits
- Dsize prefilter: Skip sigs with mismatched size constraints
- Protocol prefilter: Skip sigs for wrong app protocol

**Sources:** [src/detect-engine-prefilter.c:1-100]()

### 4. Match Array Optimization

The `match_array` in `SigGroupHead` is pre-sorted by priority:
- Allows early termination on critical matches
- Avoids iterating entire signature list
- Cache-friendly sequential access pattern

**Sources:** [src/detect-engine-siggroup.c:500-700]()

### 5. Flow-Based Caching

Per-flow caching avoids repeated lookups:
- `SigGroupHead` cached in flow after first packet
- Application protocol detection cached
- File tracking flags cached

**Sources:** [src/detect.c:395-429]()

### 6. Stateful Detection

Transaction and flow state tracking enables:
- Skip rules already matched for this transaction
- Track partial matches across packets
- Avoid re-inspection of acknowledged stream data

**Sources:** [src/detect-engine-state.c:1-100]()

## Rule Analyzer

The rule analyzer provides insights into detection engine efficiency:

```c
// From src/detect-engine-analyzer.c
typedef struct EngineAnalysisCtx_ {
    FILE *rule_engine_analysis_fp;  // Rule analysis output
    FILE *fp_engine_analysis_fp;    // Fast pattern analysis output
    
    DetectEngineAnalyzerItems *analyzer_items;  // Per-buffer tracking
    FpPatternStats fp_pattern_stats[DETECT_SM_LIST_MAX];
} EngineAnalysisCtx;
```

Generates reports showing:
- Fast pattern selection per rule
- Buffer usage statistics
- MPM pattern length distribution
- Signature grouping effectiveness

Enabled with:
```
suricata --engine-analysis
```

**Sources:** [src/detect-engine-analyzer.c:1-150](), [src/detect-engine-analyzer.h:1-50]()

---

**Primary Sources:**
- [src/detect.h:1-1470]()
- [src/detect.c:1-700]()
- [src/detect-engine.h:1-200]()
- [src/detect-engine.c:1-1000]()
- [src/detect-parse.c:1-500]()
- [src/detect-engine-build.c:1-500]()
- [src/detect-engine-mpm.c:1-300]()
- [src/detect-engine-prefilter.c:1-200]()
- [src/detect-engine-siggroup.c:1-500]()
- [src/detect-engine-alert.c:1-150]()
- [src/detect-engine-analyzer.c:1-150]()

---

# Page: Detection Engine Framework

## Alert Generation and Finalization

When a signature matches, the detection engine generates alerts through a multi-stage process involving queueing, thresholding, and finalization.

### Alert Queue

The `DetectEngineThreadCtx` maintains an alert queue for alerts pending finalization:

**Alert Queue Structure**

```mermaid
graph TD
    DETCTX["DetectEngineThreadCtx"]
    
    ALERTQUEUE["alert_queue<br/>PacketAlert*"]
    ALERTQSIZE["alert_queue_size<br/>uint16_t"]
    
    PA["PacketAlert structure"]
    
    ACTION["action<br/>uint8_t"]
    SIG["s<br/>Signature*"]
    TXID["tx_id<br/>uint64_t"]
    FLAGS["flags<br/>uint8_t"]
    
    DETCTX --> ALERTQUEUE
    DETCTX --> ALERTQSIZE
    ALERTQUEUE --> PA
    PA --> ACTION
    PA --> SIG
    PA --> TXID
    PA --> FLAGS
```

Sources: [src/detect.h:1238-1448]()

### Alert Generation Flow

**AlertQueueAppend to PacketAlertFinalize**

```mermaid
graph TD
    MATCH["Rule matches"]
    
    ALERTAPPEND["AlertQueueAppend<br/>src/detect-engine-alert.c:392-419"]
    
    CREATEPA["Create PacketAlert<br/>Set s, action, tx_id, flags"]
    
    ADDQUEUE["Add to det_ctx->alert_queue[]"]
    
    POSTMATCH["DetectRunPostMatch<br/>Execute POSTMATCH keywords"]
    
    FINALIZE["PacketAlertFinalize<br/>src/detect-engine-alert.c:245-390"]
    
    HANDLELOOP["Loop through alert_queue"]
    
    THRESHOLD["PacketAlertHandle<br/>Check suppress/threshold<br/>src/detect-engine-alert.c:73-131"]
    
    RATEFILTER["Rate filter callback<br/>if configured"]
    
    APPENDPKT["Append to p->alerts.alerts[]<br/>if not suppressed"]
    
    APPLYACTION["PacketApplySignatureActions<br/>Apply DROP/PASS/ACCEPT<br/>src/detect-engine-alert.c:188-243"]
    
    MATCH --> ALERTAPPEND
    ALERTAPPEND --> CREATEPA
    CREATEPA --> ADDQUEUE
    ADDQUEUE --> POSTMATCH
    POSTMATCH --> FINALIZE
    FINALIZE --> HANDLELOOP
    HANDLELOOP --> THRESHOLD
    THRESHOLD --> RATEFILTER
    RATEFILTER --> APPENDPKT
    APPENDPKT --> APPLYACTION
```

Sources: [src/detect-engine-alert.c:245-390](), [src/detect-engine-alert.c:73-131](), [src/detect-engine-alert.c:188-243]()

### Threshold and Suppress Processing

The `PacketAlertHandle` function processes threshold and suppress keywords:

**Threshold Processing**

| Keyword | Processing |
|---------|------------|
| `suppress` | Check if alert should be completely suppressed based on IP/track |
| `threshold` | Check if alert count/time thresholds are met |

The function returns:
- `1` - Alert should be generated
- `0` - Alert is suppressed, no action applied
- `2` - Alert is suppressed, but rule actions should still be applied

Sources: [src/detect-engine-alert.c:73-131](), [src/detect-engine-threshold.h]()

### Rule Actions

Rule actions are applied to packets based on signature matches:

**PacketApplySignatureActions Implementation**

| Action | Effect on Packet | Effect on Flow |
|--------|------------------|----------------|
| `ACTION_DROP` | Set `p->action \|= ACTION_DROP` | Set `f->flags \|= FLOW_ACTION_DROP` |
| `ACTION_REJECT_ANY` | Set `p->action \|= ACTION_REJECT*` | Set `f->flags \|= FLOW_ACTION_DROP` |
| `ACTION_PASS` | No packet action | Set `f->flags \|= FLOW_ACTION_PASS` |
| `ACTION_ACCEPT` | Set `p->action \|= ACTION_ACCEPT` | Set `f->flags \|= FLOW_ACTION_ACCEPT` |
| `ACTION_ALERT` | No action, just alert | No flow action |

The `PACKET_ALERT_FLAG_APPLY_ACTION_TO_FLOW` flag determines whether actions affect only the packet or the entire flow.

Sources: [src/detect-engine-alert.c:188-243](), [src/detect-engine-alert.c:156-181]()

### PacketAlert Structure

The final alert stored in the packet:

| Field | Type | Description |
|-------|------|-------------|
| `s` | `Signature*` | Pointer to matched signature |
| `iid` | `SigIntId` | Internal signature ID |
| `action` | `uint8_t` | Action after thresholding/rate_filter |
| `flags` | `uint8_t` | PACKET_ALERT_FLAG_* flags |
| `tx_id` | `uint64_t` | Transaction ID (or PACKET_ALERT_NOTX) |

These alerts are then processed by output modules for logging (EVE JSON, fast.log, etc.).

Sources: [src/decode.h](), [src/detect-engine-alert.c]()

## Thread Context

Each detection thread maintains a `DetectEngineThreadCtx` structure:

**Key DetectEngineThreadCtx Fields**

| Field | Description |
|-------|-------------|
| `pmq` | `PrefilterRuleStore` - Stores prefilter match candidates |
| `match_array` | `Signature**` - Array of signatures to inspect |
| `match_array_cnt` | Number of signatures in match_array |
| `alert_queue` | Queue of pending alerts |
| `inspect_buffers` | Array of `InspectionBuffer` for buffer inspection |
| `mt_det_ctxs_cnt` | Multi-tenant context count |

Sources: [src/detect.h:1238-1448]()
# Detection Engine Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [src/tests/detect-engine-alert.c](src/tests/detect-engine-alert.c)

</details>



## Purpose and Scope

This document covers the core detection pipeline in Suricata, which executes signature-based detection rules against network traffic. The detection engine coordinates multiple stages of rule matching, from fast IP-only checks through prefiltering to full inspection engines, ultimately generating alerts when rules match.

The detection pipeline processes packets through the following stages:
1. **IP-only matching** - Fast path for address/port-only rules
2. **Signature group selection** - Choose relevant rule subset based on packet properties
3. **Prefiltering** - MPM and other fast screening mechanisms
4. **Rule inspection** - Full signature matching via inspection engines
5. **Alert generation** - Create and finalize alerts with thresholding

For information about rule parsing and signature registration, see [Signature Registration and Management](#4.2). For rule language syntax and keywords, see [Rule Language and Keywords](#4.3). For details on application layer parsing that feeds into detection, see [Parser Framework and Registration](#5.1).

## Detection Pipeline Overview

The detection engine executes a multi-stage pipeline for each packet, optimizing performance through early filtering:

**Detection Pipeline Flow**

```mermaid
graph TD
    PACKET["Packet Arrives"]
    
    SETUP["DetectRunSetup<br/>Create DetectRunScratchpad<br/>src/detect.c:84-86"]
    
    IPONLY["DetectRunInspectIPOnly<br/>IP-Only Engine<br/>src/detect.c:483-503"]
    
    GETSGH["DetectRunGetRuleGroup<br/>Select SigGroupHead<br/>src/detect.c:431-481"]
    
    PREFILTER["DetectRunPrefilterPkt<br/>Run Prefilter Engines<br/>src/detect.c:592-610"]
    
    PKTRULES["DetectRulePacketRules<br/>Packet Rule Matching<br/>src/detect.c:653-796"]
    
    TXRULES["DetectRunTx<br/>Transaction Rule Matching<br/>src/detect.c:96-98"]
    
    FRAMES["DetectRunFrames<br/>Frame Rule Matching<br/>src/detect.c:99-100"]
    
    POSTRULES["DetectRunPostRules<br/>Post-Match Processing<br/>src/detect.c:101-103"]
    
    ALERTFINALIZE["PacketAlertFinalize<br/>Finalize Alerts<br/>src/detect-engine-alert.c:245-390"]
    
    CLEANUP["DetectRunCleanup<br/>src/detect.c:104-105"]
    
    PACKET --> SETUP
    SETUP --> IPONLY
    IPONLY --> GETSGH
    GETSGH --> PREFILTER
    PREFILTER --> PKTRULES
    PKTRULES --> TXRULES
    TXRULES --> FRAMES
    FRAMES --> POSTRULES
    POSTRULES --> ALERTFINALIZE
    ALERTFINALIZE --> CLEANUP
```

Sources: [src/detect.c:110-207](), [src/detect.c:483-503](), [src/detect.c:431-481](), [src/detect.c:592-610](), [src/detect.c:653-796](), [src/detect-engine-alert.c:245-390]()

## Key Data Structures

### DetectRunScratchpad

The `DetectRunScratchpad` structure holds per-packet detection state during the detection pipeline:

```mermaid
graph TD
    SCRATCH["DetectRunScratchpad<br/>src/detect.c:69-81"]
    
    ALPROTO["alproto<br/>AppProto protocol"]
    FLOWFLAGS["flow_flags<br/>STREAM_* flags"]
    DECODER["app_decoder_events<br/>bool"]
    DEFACTION["default_action<br/>ACTION_DROP/ACCEPT"]
    SGH["sgh<br/>SigGroupHead*"]
    
    SCRATCH --> ALPROTO
    SCRATCH --> FLOWFLAGS
    SCRATCH --> DECODER
    SCRATCH --> DEFACTION
    SCRATCH --> SGH
```

This structure is initialized by `DetectRunSetup()` and used throughout the detection pipeline to pass packet-specific context.

Sources: [src/detect.c:69-81](), [src/detect.c:84-86]()

### SigGroupHead

The `SigGroupHead` structure organizes signatures into groups for efficient matching:

**SigGroupHead Structure**

```mermaid
graph TD
    SGH["SigGroupHead<br/>src/detect.h:1115-1230"]
    
    INITDATA["init<br/>SigGroupHeadInitData*"]
    MPMS["mpm_ctx array<br/>MpmCtx contexts"]
    MATCHARRAY["match_array<br/>Signature** sorted"]
    
    PKTENGINES["pkt_engines<br/>PrefilterEngine*"]
    TXENGINES["tx_engines<br/>PrefilterEngine*"]
    PAYLOADENGINES["payload_engines<br/>PrefilterEngine*"]
    FRAMEENGINES["frame_engines<br/>PrefilterEngine*"]
    
    FLAGS["filestore_cnt<br/>file flags<br/>SIG_GROUP_HEAD_*"]
    
    SGH --> INITDATA
    SGH --> MPMS
    SGH --> MATCHARRAY
    SGH --> PKTENGINES
    SGH --> TXENGINES
    SGH --> PAYLOADENGINES
    SGH --> FRAMEENGINES
    SGH --> FLAGS
```

Sources: [src/detect.h:1115-1230](), [src/detect-engine-siggroup.c:109-130]()

### Signature Types and Processing

| Signature Type | Description | Processing Path |
|----------------|-------------|-----------------|
| `SIG_TYPE_IPONLY` | IP address/port matching only | IP-Only engine (radix trees) |
| `SIG_TYPE_LIKE_IPONLY` | Simple packet checks | Packet engine fast path |
| `SIG_TYPE_PDONLY` | Protocol detection only | Protocol detection hook |
| `SIG_TYPE_PKT` | Packet-level inspection | Packet inspection engines |
| `SIG_TYPE_STREAM` | Stream reassembly required | Stream + payload engines |
| `SIG_TYPE_APP_TX` | Application layer transaction | App layer inspection engines |

Sources: [src/detect.h:64-81](), [src/detect-engine.c:116-127](), [src/detect-engine-build.c:191-254]()

## IP-Only Engine

The IP-Only engine provides an optimized fast path for signatures that only match on IP addresses, ports, and protocol without inspecting packet payload or application layer data.

### IP-Only Detection Flow

**IPOnlyMatchPacket Execution**

```mermaid
graph TD
    DETECTRUN["DetectRunInspectIPOnly<br/>src/detect.c:483-503"]
    
    CHECK["Check if first packet<br/>in flow direction"]
    
    IPONLY["IPOnlyMatchPacket<br/>src/detect-engine-iponly.c"]
    
    RADIXV4["SCRadix4TreeFindBestMatch<br/>IPv4 radix tree lookup"]
    
    RADIXV6["SCRadix6TreeFindBestMatch<br/>IPv6 radix tree lookup"]
    
    BITARRAY["Check sig_array bitarray<br/>for matching signatures"]
    
    RULEMATCH["PacketAlertAppend<br/>Add alerts"]
    
    DETECTRUN --> CHECK
    CHECK -->|Yes| IPONLY
    CHECK -->|No| SKIP["Skip IP-only"]
    IPONLY --> RADIXV4
    IPONLY --> RADIXV6
    RADIXV4 --> BITARRAY
    RADIXV6 --> BITARRAY
    BITARRAY --> RULEMATCH
```

### IP-Only Signature Identification

A signature qualifies as IP-only when:
- It has no payload matching (`DETECT_SM_LIST_PMATCH` is empty)
- It has no application layer keywords
- It only contains keywords compatible with `SIGMATCH_IPONLY_COMPAT` flag
- Address/port matching only (no negation in addresses for pure IP-only)

The function `SignatureIsIPOnly()` determines if a signature qualifies:

Sources: [src/detect.c:483-503](), [src/detect-engine-build.c:191-254](), [src/detect-engine-iponly.c]()

### DetectEngineIPOnlyCtx Structure

```mermaid
graph TD
    IPCTX["DetectEngineIPOnlyCtx<br/>src/detect.h:847-860"]
    
    TREE4SRC["tree_ipv4src<br/>SCRadix4Tree"]
    TREE4DST["tree_ipv4dst<br/>SCRadix4Tree"]
    TREE6SRC["tree_ipv6src<br/>SCRadix6Tree"]
    TREE6DST["tree_ipv6dst<br/>SCRadix6Tree"]
    
    CIDR["cidr_src/cidr_dst<br/>IPOnlyCIDRItem*"]
    MAPPING["sig_mapping<br/>uint32_t*"]
    
    IPCTX --> TREE4SRC
    IPCTX --> TREE4DST
    IPCTX --> TREE6SRC
    IPCTX --> TREE6DST
    IPCTX --> CIDR
    IPCTX --> MAPPING
```

The radix trees enable O(log n) lookups based on IP address, with signature bitarrays stored at tree nodes for matching rules.

Sources: [src/detect.h:847-860](), [src/detect-engine-iponly.c]()

## Signature Group Selection

Before running prefilters and inspection engines, the detection engine selects the appropriate `SigGroupHead` based on packet properties.

### SigGroupHead Selection Flow

**SigMatchSignaturesGetSgh Implementation**

```mermaid
graph TD
    GETRULEGROUP["DetectRunGetRuleGroup<br/>src/detect.c:431-481"]
    
    CHECKFLOW["Check if flow exists"]
    
    FLOWSGH["Use cached SGH<br/>from flow->sgh_toserver<br/>or flow->sgh_toclient"]
    
    GETSGH["SigMatchSignaturesGetSgh<br/>src/detect.c:282-327"]
    
    CHECKPROTO["Check packet protocol"]
    
    TCPLOOKUP["TCP: DetectPortLookupGroup<br/>on de_ctx->flow_gh[dir].tcp"]
    
    UDPLOOKUP["UDP: DetectPortLookupGroup<br/>on de_ctx->flow_gh[dir].udp"]
    
    OTHERLOOKUP["Other: de_ctx->flow_gh[dir].sgh[proto]"]
    
    CACHEFLOW["Cache SGH in flow<br/>flow->sgh_toserver/toclient"]
    
    SETSGH["Set scratch->sgh<br/>DetectRunScratchpad"]
    
    GETRULEGROUP --> CHECKFLOW
    CHECKFLOW -->|Flow exists & cached| FLOWSGH
    CHECKFLOW -->|Not cached| GETSGH
    GETSGH --> CHECKPROTO
    CHECKPROTO -->|IPPROTO_TCP| TCPLOOKUP
    CHECKPROTO -->|IPPROTO_UDP| UDPLOOKUP
    CHECKPROTO -->|Other| OTHERLOOKUP
    TCPLOOKUP --> CACHEFLOW
    UDPLOOKUP --> CACHEFLOW
    OTHERLOOKUP --> CACHEFLOW
    FLOWSGH --> SETSGH
    CACHEFLOW --> SETSGH
```

Sources: [src/detect.c:282-327](), [src/detect.c:431-481]()

### Port-Based Grouping

The detection engine uses `DetectPort` structures to organize signatures by port ranges:

**DetectPort Structure**

| Field | Type | Description |
|-------|------|-------------|
| `port` | `uint16_t` | Start of port range |
| `port2` | `uint16_t` | End of port range |
| `sh` | `SigGroupHead*` | Signature group for this port range |
| `next` | `DetectPort*` | Next port range in list |

The `DetectPortLookupGroup()` function performs binary search through port ranges to find the matching `SigGroupHead`.

Sources: [src/detect.h:219-235](), [src/detect.c:303-324]()

### Flow Direction Groups

The `DetectEngineLookupFlow` structure maintains separate rule groups for each flow direction:

```mermaid
graph TD
    FLOWGH["DetectEngineLookupFlow<br/>de_ctx->flow_gh[]<br/>src/detect.h:862-866"]
    
    TCP["tcp<br/>DetectPort*"]
    UDP["udp<br/>DetectPort*"]
    SGH["sgh[256]<br/>SigGroupHead*[]"]
    
    FLOWGH --> TCP
    FLOWGH --> UDP
    FLOWGH --> SGH
```

The array has two elements: `[0]` for TOCLIENT and `[1]` for TOSERVER direction.

Sources: [src/detect.h:862-866](), [src/detect.c:299-324]()

## Prefiltering

Prefiltering reduces the number of signatures that require full inspection by running fast screening checks. The main prefilter mechanism is Multi-Pattern Matching (MPM), but other prefilters can also be registered.

### Prefilter Execution Flow

**Prefilter Function (src/detect-engine-prefilter.c)**

```mermaid
graph TD
    PREFILTERRUN["DetectRunPrefilterPkt<br/>src/detect.c:592-610"]
    
    CREATEMASK["PacketCreateMask<br/>Create sig_mask based on<br/>packet properties<br/>src/detect-engine-build.c:400-438"]
    
    PREFILTER["Prefilter<br/>src/detect-engine-prefilter.c"]
    
    PKTENGINES["Run sgh->pkt_engines<br/>PrefilterEngine list"]
    
    PMQ["Add rule IDs to<br/>det_ctx->pmq.rule_id_array"]
    
    DEDUP["DetectPrefilterCopyDeDup<br/>Sort and deduplicate<br/>src/detect.c:329-351"]
    
    MATCHARRAY["Build det_ctx->match_array<br/>Signature** for inspection"]
    
    PREFILTERRUN --> CREATEMASK
    CREATEMASK --> PREFILTER
    PREFILTER --> PKTENGINES
    PKTENGINES --> PMQ
    PMQ --> DEDUP
    DEDUP --> MATCHARRAY
```

Sources: [src/detect.c:592-610](), [src/detect-engine-prefilter.c](), [src/detect.c:329-351](), [src/detect-engine-build.c:400-438]()

### Signature Mask

The signature mask (`SignatureMask`) is a bitmask indicating packet properties:

| Mask Flag | Description |
|-----------|-------------|
| `SIG_MASK_REQUIRE_PAYLOAD` | Packet has payload data |
| `SIG_MASK_REQUIRE_NO_PAYLOAD` | Packet has no payload |
| `SIG_MASK_REQUIRE_FLOW` | Packet has associated flow |
| `SIG_MASK_REQUIRE_FLAGS_INITDEINIT` | TCP SYN/FIN/RST flags |
| `SIG_MASK_REQUIRE_FLAGS_UNUSUAL` | TCP URG/ECN/CWR flags |
| `SIG_MASK_REQUIRE_ENGINE_EVENT` | Packet or flow has decoder events |
| `SIG_MASK_REQUIRE_REAL_PKT` | Not a pseudo packet |

The mask is used by prefilter engines to quickly exclude signatures that can't match based on packet properties.

Sources: [src/detect.h:310-317](), [src/detect-engine-build.c:400-438]()

### PrefilterEngine Structure

**PrefilterEngine Linked List**

```mermaid
graph TD
    SGH["SigGroupHead"]
    
    PKTENG["pkt_engines<br/>PrefilterEngine*"]
    TXENG["tx_engines<br/>PrefilterEngine*"]
    PAYLOADENG["payload_engines<br/>PrefilterEngine*"]
    FRAMEENG["frame_engines<br/>PrefilterEngine*"]
    
    PREFILTERFN["Prefilter Callback<br/>PrefilterPktFn/<br/>PrefilterTxFn/<br/>PrefilterFrameFn"]
    
    PECTX["pectx<br/>Engine-specific context"]
    
    MASK["sig_mask<br/>SignatureMask"]
    
    SGH --> PKTENG
    SGH --> TXENG
    SGH --> PAYLOADENG
    SGH --> FRAMEENG
    
    PKTENG --> PREFILTERFN
    PREFILTERFN --> PECTX
    PREFILTERFN --> MASK
```

Each `PrefilterEngine` in the list has a callback function that runs the prefilter logic and populates the `PrefilterRuleStore` (PMQ) with matching signature IDs.

Sources: [src/detect.h:1115-1230](), [src/detect-engine-prefilter.h:47-51]()

### MPM Prefiltering

Multi-Pattern Matching is the primary prefilter mechanism, using algorithms like Aho-Corasick or Hyperscan:

**MPM Prefilter Execution**

```mermaid
graph TD
    MPMENGINE["MPM Prefilter Engine"]
    
    GETBUFFER["Get inspection buffer<br/>GetData callback"]
    
    MPMSEARCH["mpm_table[].Search<br/>Run pattern matcher"]
    
    MATCHES["Pattern matches<br/>MpmThreadCtx"]
    
    ADDPMQ["Add signature IDs<br/>to PMQ"]
    
    MPMENGINE --> GETBUFFER
    GETBUFFER --> MPMSEARCH
    MPMSEARCH --> MATCHES
    MATCHES --> ADDPMQ
```

The MPM engine stores `MpmCtx` contexts in the `SigGroupHead` for different buffer types (packet payload, HTTP URI, DNS query, etc.).

Sources: [src/detect-engine-mpm.c](), [src/detect-engine-prefilter.c]()

## Signature Grouping

### SigGroupHead Organization

Signatures are organized into groups (`SigGroupHead`) for efficient processing based on network properties:

```mermaid
graph TD
    subgraph "Grouping Hierarchy"
        FLOW["Flow Direction<br/>TOSERVER/TOCLIENT"]
        PROTO["Protocol<br/>TCP/UDP/Other"]
        PORT["Port Groups<br/>DetectPort"]
        SGH["SigGroupHead<br/>Final rule group"]
    end
    
    subgraph "SigGroupHead Contents"
        SGHSIGS["Signature List<br/>match_array"]
        SGHMPMS["MPM Contexts<br/>mpm_ctx"]
        SGHPREFILTER["Prefilter Engines<br/>tx_engines, pkt_engines"]
        SGHFLAGS["Group Flags<br/>filestore_cnt, etc."]
    end
    
    subgraph "Group Selection"
        GETSGH["SigMatchSignaturesGetSgh<br/>detect.c:282"]
        FLOWLOOKUP["Flow-based lookup"]
        PORTLOOKUP["DetectPortLookupGroup"] 
        PROTOLOOKUP["Protocol-based lookup"]
    end
    
    FLOW --> PROTO
    PROTO --> PORT  
    PORT --> SGH
    SGH --> SGHSIGS
    SGH --> SGHMPMS
    SGH --> SGHPREFILTER
    SGH --> SGHFLAGS
    GETSGH --> FLOWLOOKUP
    FLOWLOOKUP --> PORTLOOKUP
    PORTLOOKUP --> PROTOLOOKUP
    PROTOLOOKUP --> SGH
```

Sources: [src/detect.c:282-327](), [src/detect-engine-siggroup.c:141-200](), [src/detect.h:959-967]()

### Rule Group Building Process

```mermaid
graph TD
    subgraph "Group Building"
        BUILD["SigGroupBuild<br/>detect-engine-build.c"]
        SIGLOOP["Iterate signatures"]
        ADDRTREE["Build address tree"]
        PORTTREE["Build port tree"] 
        SGHCREATE["Create SigGroupHead"]
    end
    
    subgraph "Group Optimization"
        MPMSETUP["MPM setup per group"]  
        PREFILTERSETUP["PrefilterSetupRuleGroup"]
        INSPECT["Inspection engine assignment"]
        THRESHOLD["Threshold setup"]
    end
    
    BUILD --> SIGLOOP
    SIGLOOP --> ADDRTREE
    ADDRTREE --> PORTTREE
    PORTTREE --> SGHCREATE
    SGHCREATE --> MPMSETUP
    MPMSETUP --> PREFILTERSETUP
    PREFILTERSETUP --> INSPECT
    INSPECT --> THRESHOLD
```

Sources: [src/detect-engine-build.c:2009-2100](), [src/detect-engine-prefilter.c:1507-1600](), [src/detect-engine.c:801-850]()

---

# Page: Signature Registration and Management

# Signature Registration and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/src/encryption.rs](rust/src/encryption.rs)
- [rust/src/quic/detect.rs](rust/src/quic/detect.rs)
- [rust/src/quic/quic.rs](rust/src/quic/quic.rs)
- [rust/src/ssh/detect.rs](rust/src/ssh/detect.rs)
- [src/Makefile.am](src/Makefile.am)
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
- [src/detect-engine-register.c](src/detect-engine-register.c)
- [src/detect-engine-register.h](src/detect-engine-register.h)
- [src/detect-engine-siggroup.c](src/detect-engine-siggroup.c)
- [src/detect-engine-tag.h](src/detect-engine-tag.h)
- [src/detect-engine.c](src/detect-engine.c)
- [src/detect-engine.h](src/detect-engine.h)
- [src/detect-parse.c](src/detect-parse.c)
- [src/detect.c](src/detect.c)
- [src/detect.h](src/detect.h)
- [src/runmode-unittests.c](src/runmode-unittests.c)
- [src/tests/detect-engine-alert.c](src/tests/detect-engine-alert.c)
- [src/util-lua-ssh.c](src/util-lua-ssh.c)

</details>



This page explains the signature registration and management system in Suricata, covering how detection keywords are registered at startup, how inspection engines are registered for different protocols and buffers, and how individual rules are parsed and initialized into executable signature structures.

For information about the runtime detection pipeline (rule matching against packets), see [Detection Engine Framework](#4.1). For details on the rule language syntax and specific keyword semantics, see [Rule Language and Keywords](#4.3).

## Overview

Suricata's detection engine uses a registration-based architecture where:

1. **Keywords** (like `content`, `pcre`, `http.uri`) are registered into a global table (`sigmatch_table`) at engine startup
2. **Detection buffers** (like packet payload, HTTP headers, TLS SNI) are registered and assigned numeric IDs
3. **Inspection engines** are registered to specify how to inspect specific buffers for specific protocols
4. **Rules** are parsed at runtime, creating `Signature` structures with linked lists of `SigMatch` instances

This separation allows the core detection engine to remain generic while individual keywords and protocol parsers can register their specific inspection logic.

**Sources:** [src/detect.h:1-1443](), [src/detect-parse.c:1-3780](), [src/detect-engine-register.c:1-1095]()

## Signature Match Table Architecture

### The Global Signature Table

The core of the registration system is the `sigmatch_table`, a dynamically-sized array of `SigTableElmt` structures. Each element describes one detection keyword:

```mermaid
graph TB
    subgraph "Global Registration (Engine Startup)"
        MAIN["main()"]
        SETUP["SigTableSetup()"]
        INIT["SigTableInit()"]
        REGISTER["Individual Registration Functions"]
        
        MAIN --> INIT
        INIT --> ALLOC["Allocate sigmatch_table[]<br/>Initial size: DETECT_TBLSIZE_STATIC"]
        ALLOC --> SETUP
        SETUP --> REGISTER
        
        REGISTER --> REG1["DetectSidRegister()"]
        REGISTER --> REG2["DetectContentRegister()"]
        REGISTER --> REG3["DetectPcreRegister()"]
        REGISTER --> REG4["DetectHttpUriRegister()"]
        REGISTER --> REGN["... ~200+ keywords"]
    end
    
    subgraph "sigmatch_table Array"
        TABLE["sigmatch_table[DETECT_TBLSIZE]"]
        
        ELEM0["[0] DETECT_SID<br/>SigTableElmt"]
        ELEM1["[1] DETECT_PRIORITY<br/>SigTableElmt"]
        ELEM2["[2] DETECT_REV<br/>SigTableElmt"]
        ELEM68["[68] DETECT_CONTENT<br/>SigTableElmt"]
        ELEM69["[69] DETECT_URICONTENT<br/>SigTableElmt"]
        ELEMN["[N] Dynamic Keyword<br/>SigTableElmt"]
        
        TABLE --> ELEM0
        TABLE --> ELEM1
        TABLE --> ELEM2
        TABLE --> ELEM68
        TABLE --> ELEM69
        TABLE --> ELEMN
    end
    
    subgraph "SigTableElmt Structure"
        ELMT["SigTableElmt"]
        NAME["name: const char*<br/>e.g. 'content'"]
        ALIAS["alias: const char*<br/>Alternative name"]
        DESC["desc: const char*<br/>Description"]
        SETUP["Setup: Function*<br/>Parse & setup context"]
        MATCH["Match: Function*<br/>Runtime matching"]
        FREE["Free: Function*<br/>Cleanup context"]
        FLAGS["flags: uint16_t<br/>SIGMATCH_* flags"]
        
        ELMT --> NAME
        ELMT --> ALIAS
        ELMT --> DESC
        ELMT --> SETUP
        ELMT --> MATCH
        ELMT --> FREE
        ELMT --> FLAGS
    end
    
    REG1 -.registers.-> ELEM0
    REG2 -.registers.-> ELEM68
    REG4 -.registers.-> ELEM69
```

**Sources:** [src/detect-parse.c:78-79](), [src/detect-engine-register.c:276-277](), [src/detect.h:842-890]()

### SigTableElmt Structure

Each keyword is described by a `SigTableElmt` with function pointers and metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `const char*` | Primary keyword name (e.g., "content", "pcre") |
| `alias` | `const char*` | Alternative name for backward compatibility |
| `desc` | `const char*` | Human-readable description |
| `url` | `const char*` | Documentation URL fragment |
| `Setup` | Function pointer | Parse keyword argument and create context |
| `Match` | Function pointer | Runtime matching function (for non-inspect engines) |
| `Free` | Function pointer | Free allocated context |
| `RegisterTests` | Function pointer | Register unit tests |
| `flags` | `uint16_t` | Capability flags (SIGMATCH_NOOPT, SIGMATCH_IPONLY_COMPAT, etc.) |
| `SupportsPrefilter` | Function pointer | Optional prefilter setup |
| `Transform` | `int` | If non-zero, this is a transform keyword |

**Sources:** [src/detect.h:842-890]()

### Keyword Registration Process

At startup, `SigTableSetup()` calls individual registration functions for each keyword:

```c
// src/detect-engine-register.c:453-700
void SigTableSetup(void) {
    DetectSidRegister();
    DetectPriorityRegister();
    DetectRevRegister();
    DetectContentRegister();
    DetectPcreRegister();
    // ... 200+ more registrations
}
```

Each registration function populates a `SigTableElmt` entry:

```c
// Example from detect-content.c
void DetectContentRegister(void) {
    sigmatch_table[DETECT_CONTENT].name = "content";
    sigmatch_table[DETECT_CONTENT].desc = "match on payload content";
    sigmatch_table[DETECT_CONTENT].url = "/rules/payload-keywords.html#content";
    sigmatch_table[DETECT_CONTENT].Setup = DetectContentSetup;
    sigmatch_table[DETECT_CONTENT].Match = DetectEngineContentInspection;
    sigmatch_table[DETECT_CONTENT].Free = DetectContentFree;
    sigmatch_table[DETECT_CONTENT].flags = SIGMATCH_NOOPT;
}
```

**Sources:** [src/detect-engine-register.c:453-700](), [src/detect-content.c]() (conceptual example)

## Detection Buffer Registration

### Buffer Type System

Detection buffers represent different inspection targets (packet payload, HTTP URI, DNS query name, etc.). Each buffer is registered and assigned a numeric ID:

```mermaid
graph TB
    subgraph "Buffer Type Registration"
        BUILTIN["Built-in Buffer Lists"]
        DYNAMIC["Dynamic Buffer Registration"]
        
        BUILTIN --> PMATCH["DETECT_SM_LIST_PMATCH<br/>Payload match"]
        BUILTIN --> MATCH["DETECT_SM_LIST_MATCH<br/>Packet match"]
        BUILTIN --> BASE64["DETECT_SM_LIST_BASE64_DATA"]
        BUILTIN --> POST["DETECT_SM_LIST_POSTMATCH<br/>Post-match actions"]
        
        DYNAMIC --> REGISTER["DetectBufferTypeRegister(name)"]
        REGISTER --> HASH["g_buffer_type_hash<br/>HashListTable"]
        HASH --> ASSIGN["Assign numeric ID"]
        ASSIGN --> DETBUF["DetectBufferType"]
    end
    
    subgraph "DetectBufferType Structure"
        DBT["DetectBufferType"]
        DNAME["name: char[64]"]
        DDESC["description: char[128]"]
        DID["id: int<br/>Numeric buffer ID"]
        DPARENT["parent_id: int<br/>For transformed buffers"]
        DMPM["mpm: bool<br/>Supports MPM"]
        DPKT["packet: bool<br/>Packet buffer"]
        DFRAME["frame: bool<br/>Frame buffer"]
        DMULTI["multi_instance: bool<br/>Multiple per TX"]
        DSETUP["SetupCallback: Function*"]
        DVALIDATE["ValidateCallback: Function*"]
        DTRANSFORMS["transforms: DetectEngineTransforms"]
        
        DBT --> DNAME
        DBT --> DDESC
        DBT --> DID
        DBT --> DPARENT
        DBT --> DMPM
        DBT --> DPKT
        DBT --> DFRAME
        DBT --> DMULTI
        DBT --> DSETUP
        DBT --> DVALIDATE
        DBT --> DTRANSFORMS
    end
    
    subgraph "Example Registrations"
        HTTPURI["DetectBufferTypeRegister('http.uri')"]
        TLSSNI["DetectBufferTypeRegister('tls.sni')"]
        DNSQUERY["DetectBufferTypeRegister('dns.query')"]
        
        HTTPURI --> HASH
        TLSSNI --> HASH
        DNSQUERY --> HASH
    end
```

**Sources:** [src/detect-engine.c:1519-1622](), [src/detect.h:448-464]()

### Buffer Registration API

Buffers are registered using these functions:

| Function | Purpose |
|----------|---------|
| `DetectBufferTypeRegister(name)` | Register a new buffer type globally |
| `DetectBufferTypeGetByName(name)` | Look up buffer ID by name |
| `DetectBufferTypeSupportsMpm(name)` | Mark buffer as supporting MPM (multi-pattern matching) |
| `DetectBufferTypeSupportsPacket(name)` | Mark buffer as packet-level (vs transaction-level) |
| `DetectBufferTypeSupportsFrames(name)` | Mark buffer as supporting frame inspection |
| `DetectBufferTypeSupportsTransformations(name)` | Mark buffer as supporting transforms |
| `DetectBufferTypeSupportsMultiInstance(name)` | Mark buffer as multi-instance (multiple per transaction) |

**Sources:** [src/detect-engine.c:1519-1670]()

## Inspection Engine Registration

Inspection engines specify HOW to inspect specific buffers. There are three types: **App-layer** (transaction-based), **Packet** (packet-based), and **Frame** (frame-based).

### App-Layer Inspection Engine Registration

```mermaid
graph LR
    subgraph "App-Layer Engine Registration"
        KEYWORD["Keyword Registration<br/>e.g., http.uri"]
        KEYWORD --> BUFFTYPE["DetectBufferTypeRegister('http.uri')"]
        KEYWORD --> MPPREG["DetectAppLayerMpmRegister(...)"]
        
        MPPREG --> REG["RegisterInternal()"]
        REG --> LISTENTRY["Create DetectBufferMpmRegistry"]
        LISTENTRY --> GLIST["Add to g_mpm_list[APP]"]
        
        KEYWORD --> INSPREG["DetectAppLayerInspectEngineRegister(...)"]
        INSPREG --> ENGCREATE["Create DetectEngineAppInspectionEngine"]
        ENGCREATE --> GENGLIST["Add to g_app_inspect_engines"]
    end
    
    subgraph "DetectBufferMpmRegistry"
        MPPRENTRY["DetectBufferMpmRegistry"]
        MPPNAME["name: const char*<br/>Buffer name"]
        MPPDIR["direction: int<br/>TOSERVER/TOCLIENT"]
        MPPLIST["sm_list: int16_t<br/>Buffer ID"]
        MPPPRIO["priority: int<br/>Prefilter priority"]
        MPPTYPE["type: DETECT_BUFFER_MPM_TYPE_APP"]
        MPPPREG["PrefilterRegisterWithListId: Function*"]
        MPPGET["app_v2.GetData: Function*<br/>OR GetDataSingle/GetMultiData"]
        MPPALPROTO["app_v2.alproto: AppProto<br/>Protocol"]
        MPPPROG["app_v2.tx_min_progress: int<br/>Min TX progress"]
        
        MPPRENTRY --> MPPNAME
        MPPRENTRY --> MPPDIR
        MPPRENTRY --> MPPLIST
        MPPRENTRY --> MPPPRIO
        MPPRENTRY --> MPPTYPE
        MPPRENTRY --> MPPPREG
        MPPRENTRY --> MPPGET
        MPPRENTRY --> MPPALPROTO
        MPPRENTRY --> MPPPROG
    end
    
    subgraph "DetectEngineAppInspectionEngine"
        APPENG["DetectEngineAppInspectionEngine"]
        APPALP["alproto: AppProto"]
        APPDIR["dir: uint8_t<br/>0=TOSERVER, 1=TOCLIENT"]
        APPLIST["sm_list: uint16_t<br/>Buffer ID"]
        APPBASE["sm_list_base: uint16_t"]
        APPMPM["mpm: bool"]
        APPPROG["progress: int16_t"]
        APPCB["v2.Callback: InspectEngineFuncPtr"]
        APPGET["v2.GetData: Function*<br/>OR GetDataSingle/GetMultiData"]
        APPSMD["smd: SigMatchData*<br/>Sigmatch instances"]
        
        APPENG --> APPALP
        APPENG --> APPDIR
        APPENG --> APPLIST
        APPENG --> APPBASE
        APPENG --> APPMPM
        APPENG --> APPPROG
        APPENG --> APPCB
        APPENG --> APPGET
        APPENG --> APPSMD
    end
```

**Example registration calls:**

```c
// Register HTTP URI buffer
DetectBufferTypeRegister("http.uri");
DetectAppLayerMpmRegister("http.uri", SIG_FLAG_TOSERVER, 2,
    PrefilterGenericMpmRegister, GetHttpUriData,
    ALPROTO_HTTP1, HTTP_URI_PROGRESS);
DetectAppLayerInspectEngineRegister("http.uri", ALPROTO_HTTP1, SIG_FLAG_TOSERVER,
    HTTP_URI_PROGRESS, DetectEngineInspectBufferGeneric, GetHttpUriData);
```

**Sources:** [src/detect-engine.c:152-293](), [src/detect-engine-mpm.c:86-174]()

### Packet Inspection Engine Registration

For packet-level buffers (not transaction-based):

```c
// Register packet buffer
DetectBufferTypeRegister("tcp.hdr");
DetectPktInspectEngineRegister("tcp.hdr", GetTcpHdrData, InspectTcpHdrCallback);
```

Creates a `DetectEnginePktInspectionEngine` added to `g_pkt_inspect_engines`.

**Sources:** [src/detect-engine.c:156-192](), [src/detect-engine-mpm.c:246-328]()

### Frame Inspection Engine Registration

For frame-based inspection (e.g., HTTP/2 frames, DNS messages):

```c
DetectEngineFrameInspectEngineRegister(de_ctx, "http2.frame_data",
    SIG_FLAG_TOSERVER, InspectHttp2FrameCallback, ALPROTO_HTTP2, HTTP2_FRAME_TYPE_DATA);
```

Creates a `DetectEngineFrameInspectionEngine` in the DetectEngineCtx.

**Sources:** [src/detect-engine.c:451-492]()

## Signature Initialization Process

### Rule Parsing Flow

When a rule is loaded, it goes through multiple stages to create a `Signature` structure:

```mermaid
graph TB
    subgraph "Rule Loading"
        RULEFILE["Rule File<br/>*.rules"]
        LOAD["DetectLoadSigFile()"]
        PARSE["SigInit()"]
        
        RULEFILE --> LOAD
        LOAD --> PARSE
    end
    
    subgraph "Rule Parsing Stages"
        PARSE --> PARSESTR["Parse rule string"]
        PARSESTR --> SPLITPARTS["Split into parts:<br/>action, proto, addrs, ports, options"]
        
        SPLITPARTS --> SIGALLOC["Allocate Signature"]
        SIGALLOC --> INITDATA["Allocate SignatureInitData"]
        
        INITDATA --> PARSEACTION["Parse action<br/>(alert/drop/pass)"]
        PARSEACTION --> PARSEPROTO["Parse protocol<br/>(tcp/udp/icmp/ip)"]
        PARSEPROTO --> PARSEADDR["Parse addresses<br/>(src/dst)"]
        PARSEADDR --> PARSEPORT["Parse ports<br/>(sp/dp)"]
        PARSEPORT --> PARSEOPTS["Parse options<br/>(keyword pairs)"]
    end
    
    subgraph "Option Parsing"
        PARSEOPTS --> OPTSPLIT["Split options by ';'"]
        OPTSPLIT --> LOOP["For each option"]
        
        LOOP --> LOOKUP["SigTableGet(keyword)"]
        LOOKUP --> FOUND{Found?}
        FOUND -->|No| ERROR["Parse Error"]
        FOUND -->|Yes| SETUPFUNC["Call Setup function"]
        
        SETUPFUNC --> CREATECTX["Create keyword context"]
        CREATECTX --> CREATESM["Create SigMatch"]
        CREATESM --> APPENDSM["SCSigMatchAppendSMToList()"]
        APPENDSM --> LOOP
    end
    
    subgraph "Post-Processing"
        PARSEOPTS --> POSTINIT["SigInitSignature()"]
        POSTINIT --> ADDRPREP["DetectAddressPrepare()"]
        POSTINIT --> PORTPREP["DetectPortPrepare()"]
        POSTINIT --> MPMINIT["DetectMpmInitializeAppMpms()"]
        POSTINIT --> BUILDINSPECT["Build inspection engines"]
        
        BUILDINSPECT --> COMPLETE["Signature ready"]
    end
```

**Sources:** [src/detect-parse.c:1480-2100](), [src/detect-engine-loader.c:300-550]()

### Signature Structure

A parsed rule becomes a `Signature` with these key components:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | `uint32_t` | Signature ID (sid) |
| `gid` | `uint32_t` | Generator ID |
| `rev` | `uint32_t` | Revision |
| `prio` | `int` | Priority |
| `action` | `uint8_t` | Action (alert/drop/pass/reject) |
| `proto` | `DetectProto` | Protocol filter |
| `flags` | `uint32_t` | SIG_FLAG_* flags |
| `alproto` | `AppProto` | Application protocol |
| `sp` | `DetectPort*` | Source port(s) |
| `dp` | `DetectPort*` | Destination port(s) |
| `addr_src_match4/6` | Array | IPv4/IPv6 source address matches |
| `addr_dst_match4/6` | Array | IPv4/IPv6 destination address matches |
| `sm_arrays[DETECT_SM_LIST_MAX]` | `SigMatchData*` | Built-in sigmatch lists (runtime) |
| `app_inspect` | `DetectEngineAppInspectionEngine*` | App-layer inspection engines |
| `pkt_inspect` | `DetectEnginePktInspectionEngine*` | Packet inspection engines |
| `frame_inspect` | `DetectEngineFrameInspectionEngine*` | Frame inspection engines |
| `init_data` | `SignatureInitData*` | Initialization-time data |

**Sources:** [src/detect.h:668-751]()

### SigMatch Instances

Each keyword occurrence in a rule creates a `SigMatch` instance:

```mermaid
graph LR
    subgraph "SigMatch Structure"
        SM["SigMatch"]
        SMTYPE["type: uint16_t<br/>DETECT_CONTENT, DETECT_PCRE, etc."]
        SMIDX["idx: uint16_t<br/>Position in signature"]
        SMCTX["ctx: SigMatchCtx*<br/>Keyword-specific context"]
        SMPREV["prev: SigMatch*"]
        SMNEXT["next: SigMatch*"]
        
        SM --> SMTYPE
        SM --> SMIDX
        SM --> SMCTX
        SM --> SMPREV
        SM --> SMNEXT
    end
    
    subgraph "Example: Content Keyword"
        CONTCTX["DetectContentData"]
        CONTPAT["content: uint8_t*<br/>Pattern bytes"]
        CONTLEN["content_len: uint16_t"]
        CONTFLAGS["flags: uint32_t<br/>NOCASE, OFFSET, etc."]
        CONTDEPTH["depth: uint16_t"]
        CONTOFFSET["offset: uint16_t"]
        
        CONTCTX --> CONTPAT
        CONTCTX --> CONTLEN
        CONTCTX --> CONTFLAGS
        CONTCTX --> CONTDEPTH
        CONTCTX --> CONTOFFSET
    end
    
    SMCTX -.points to.-> CONTCTX
```

**Sources:** [src/detect.h:350-361](), [src/detect-content.h]() (conceptual)

## SigMatch List Management

### Built-in Lists

Signatures organize SigMatch instances into lists based on when/where they're evaluated:

| List ID | Name | Purpose |
|---------|------|---------|
| `DETECT_SM_LIST_MATCH` | Packet match | Non-payload packet matches (ttl, flags, etc.) |
| `DETECT_SM_LIST_PMATCH` | Payload match | Payload/stream matches |
| `DETECT_SM_LIST_BASE64_DATA` | Base64 data | After base64 decode |
| `DETECT_SM_LIST_POSTMATCH` | Post-match | Actions after match (flowbit set, tag) |
| `DETECT_SM_LIST_TMATCH` | Tag match | Post-detection tagging |
| `DETECT_SM_LIST_SUPPRESS` | Suppress | Suppress conditions |
| `DETECT_SM_LIST_THRESHOLD` | Threshold | Threshold/rate_filter |

**Dynamic lists** (starting at `DETECT_SM_LIST_DYNAMIC_START`) represent registered buffers like `http.uri`, `tls.sni`, etc.

**Sources:** [src/detect.h:115-139](), [src/detect-parse.c:112-143]()

### List Append Process

When a keyword is parsed, its SigMatch is appended to the appropriate list:

```mermaid
graph TB
    subgraph "Appending SigMatch to List"
        SETUP["Keyword Setup function"]
        ALLOC["SigMatchAlloc()"]
        SETTYPE["Set sm->type = DETECT_*"]
        SETCTX["Set sm->ctx = context"]
        
        SETUP --> ALLOC
        ALLOC --> SETTYPE
        SETTYPE --> SETCTX
        
        SETCTX --> DETERLIST{Determine List}
        DETERLIST --> BUILTIN["Built-in list<br/>(MATCH/PMATCH/etc.)"]
        DETERLIST --> DYNAMIC["Dynamic list<br/>(http.uri, tls.sni, etc.)"]
        
        BUILTIN --> APPEND1["Append to s->init_data->smlists[list]"]
        DYNAMIC --> CHECKBUF{Buffer exists?}
        CHECKBUF -->|No| CREATEBUF["Create SignatureInitDataBuffer"]
        CHECKBUF -->|Yes| REUSEBUF["Reuse buffer"]
        CREATEBUF --> APPEND2["Append to buffer->head/tail"]
        REUSEBUF --> APPEND2
        
        APPEND1 --> LINKUPDATE["Update prev/next pointers"]
        APPEND2 --> LINKUPDATE
        LINKUPDATE --> IDXSET["Set sm->idx = s->init_data->sm_cnt++"]
    end
    
    subgraph "Example Rule"
        RULE["alert tcp any any -> any 80<br/>(content:'GET'; http.uri;<br/>pcre:'/admin/'; sid:1;)"]
        RULE --> SM1["SigMatch 1<br/>type=DETECT_CONTENT<br/>list=PMATCH"]
        RULE --> SM2["SigMatch 2<br/>type=http.uri sticky<br/>list=http.uri"]
        RULE --> SM3["SigMatch 3<br/>type=DETECT_CONTENT<br/>list=http.uri"]
        RULE --> SM4["SigMatch 4<br/>type=DETECT_PCRE<br/>list=http.uri"]
        RULE --> SM5["SigMatch 5<br/>type=DETECT_SID<br/>list=MATCH"]
    end
```

**Sources:** [src/detect-parse.c:387-477](), [src/detect-parse.c:83-85]()

### SignatureInitData Buffer Management

During signature initialization, buffers are tracked in `SignatureInitData`:

```c
// src/detect.h:524-536
typedef struct SignatureInitDataBuffer_ {
    uint32_t id;              // Buffer ID
    bool sm_init;             // Initialized by sigmatch
    bool multi_capable;       // Multi-instance buffer
    bool only_tc;             // ToClient only
    bool only_ts;             // ToServer only
    SigMatch *head;           // First SigMatch in buffer
    SigMatch *tail;           // Last SigMatch in buffer
} SignatureInitDataBuffer;

// In SignatureInitData:
SignatureInitDataBuffer *buffers;    // Array of buffers
uint32_t buffer_index;               // Current buffer count
uint32_t buffers_size;               // Allocated buffer array size
SignatureInitDataBuffer *curbuf;     // Current active buffer
```

**Sources:** [src/detect.h:524-665]()

## Signature Finalization and Compilation

After all rules are loaded, the engine finalizes signatures:

```mermaid
graph TB
    subgraph "Signature Finalization"
        ALLSIGS["All Signatures Loaded"]
        ALLSIGS --> ANALYZE["DetectEngineAnalyzeSigs()"]
        
        ANALYZE --> TYPESET["Determine signature type<br/>(IP-only, PD-only, App-layer, etc.)"]
        TYPESET --> MPMBUILD["Build MPM contexts"]
        MPMBUILD --> BUILDGROUPS["Build signature groups<br/>(SigGroupHead)"]
        
        BUILDGROUPS --> ADDRSGROUP["Group by addresses"]
        ADDRSGROUP --> PORTSGROUP["Group by ports/protocols"]
        PORTSGROUP --> SGHINIT["Initialize SigGroupHead"]
        
        SGHINIT --> SGHMPM["Add MPM contexts to SGH"]
        SGHINIT --> SGHPREFILTER["Add prefilter engines to SGH"]
        SGHINIT --> SGHARRAY["Create sig_array[] of pointers"]
        
        SGHMPM --> OPTIMIZE["Optimize MPM patterns"]
        OPTIMIZE --> COMPILE["Compile MPM state machine"]
        
        COMPILE --> READY["Detection Engine Ready"]
    end
    
    subgraph "SigMatch Compilation"
        INITDATA["SignatureInitData (parse-time)"]
        INITDATA --> CONVERT["Convert to SigMatchData[]<br/>(runtime)"]
        
        CONVERT --> SMDARRAY["SigMatchData sm_arrays[DETECT_SM_LIST_MAX]"]
        SMDARRAY --> ELEM1["[0] type, is_last, ctx"]
        SMDARRAY --> ELEM2["[1] type, is_last, ctx"]
        SMDARRAY --> ELEM3["[2] type, is_last, ctx"]
        
        INITDATA --> ENGINES["Build inspection engines"]
        ENGINES --> APPENG["app_inspect list"]
        ENGINES --> PKTENG["pkt_inspect list"]
        ENGINES --> FRAMEENG["frame_inspect list"]
    end
```

The compilation process:
1. **Analyzes** each signature to determine its type (IP-only, protocol detection only, app-layer, etc.)
2. **Groups** signatures by addresses and ports into `SigGroupHead` structures
3. **Builds** MPM contexts for fast pattern matching
4. **Converts** parse-time `SigMatch` linked lists into runtime `SigMatchData` arrays
5. **Creates** inspection engine lists for efficient runtime evaluation

**Sources:** [src/detect-engine-build.c:1-3000](), [src/detect-engine-siggroup.c:1-2500](), [src/detect-engine-mpm.c:1-4000]()

## Registration Lifecycle Summary

```mermaid
sequenceDiagram
    participant Main as main()
    participant Table as SigTableSetup()
    participant Keywords as Keyword Registration
    participant Buffers as Buffer Registration
    participant Engines as Engine Registration
    participant Rules as Rule Loading
    participant Build as Rule Compilation
    
    Main->>Table: Initialize sigmatch_table
    Table->>Keywords: Call DetectXxxRegister() for each keyword
    Keywords->>Table: Populate sigmatch_table[N]
    
    Keywords->>Buffers: DetectBufferTypeRegister("buffer.name")
    Buffers->>Buffers: Assign buffer ID
    
    Keywords->>Engines: DetectAppLayerMpmRegister(...)
    Engines->>Engines: Create MPM registry entry
    Keywords->>Engines: DetectAppLayerInspectEngineRegister(...)
    Engines->>Engines: Create inspection engine entry
    
    Main->>Rules: Load rule files
    Rules->>Rules: Parse each rule
    Rules->>Table: Look up keywords in sigmatch_table
    Rules->>Rules: Create Signature + SigMatch instances
    
    Rules->>Build: Compile all signatures
    Build->>Build: Group signatures (SigGroupHead)
    Build->>Build: Build MPM state machines
    Build->>Build: Convert to runtime structures
    Build->>Main: Detection engine ready
```

**Sources:** [src/detect-engine-register.c:453-700](), [src/detect-engine.c:1-4000](), [src/detect-engine-build.c:1-3000]()

---

This registration and management system provides a flexible, extensible framework where new keywords and protocols can be added without modifying core detection logic. Each component (keywords, buffers, engines) registers independently, and the engine automatically integrates them into the detection pipeline.

---

# Page: Rule Language and Keywords

# Rule Language and Keywords

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/userguide/file-extraction/file-extraction.rst](doc/userguide/file-extraction/file-extraction.rst)
- [doc/userguide/rules/dataset-examples/detect-unique-tlds.png](doc/userguide/rules/dataset-examples/detect-unique-tlds.png)
- [doc/userguide/rules/datasets.rst](doc/userguide/rules/datasets.rst)
- [doc/userguide/rules/differences-from-snort.rst](doc/userguide/rules/differences-from-snort.rst)
- [doc/userguide/rules/file-keywords.rst](doc/userguide/rules/file-keywords.rst)
- [doc/userguide/rules/http-keywords.rst](doc/userguide/rules/http-keywords.rst)
- [doc/userguide/rules/http2-keywords.rst](doc/userguide/rules/http2-keywords.rst)
- [doc/userguide/rules/ike-keywords.rst](doc/userguide/rules/ike-keywords.rst)
- [doc/userguide/rules/ipaddr.rst](doc/userguide/rules/ipaddr.rst)
- [doc/userguide/rules/mqtt-keywords.rst](doc/userguide/rules/mqtt-keywords.rst)
- [doc/userguide/rules/payload-keywords.rst](doc/userguide/rules/payload-keywords.rst)
- [doc/userguide/rules/tls-keywords.rst](doc/userguide/rules/tls-keywords.rst)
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
- [src/detect-ssl-version.c](src/detect-ssl-version.c)
- [src/detect-ssl-version.h](src/detect-ssl-version.h)
- [src/detect.c](src/detect.c)
- [src/detect.h](src/detect.h)
- [src/tests/detect-engine-alert.c](src/tests/detect-engine-alert.c)
- [src/tests/detect-ssl-version.c](src/tests/detect-ssl-version.c)

</details>



This document describes Suricata's rule language syntax, the keyword system architecture, and how rules are parsed and matched. It covers the structure of signature rules, the registration and organization of detection keywords, sticky buffers, content matching, and protocol-specific keywords.

For information about the detection engine's runtime execution (prefiltering, signature grouping, inspection engines), see [Detection Engine Framework](#4.1). For details on how keywords are registered during engine initialization, see [Signature Registration and Management](#4.2).

## Rule Syntax Overview

Suricata rules follow a structured format that defines what traffic to match and what actions to take. The general syntax is:

```
action proto src_addr src_port direction dst_addr dst_port (options;)
```

### Rule Components

A rule consists of:

| Component | Description | Example |
|-----------|-------------|---------|
| **Action** | What to do when matched | `alert`, `drop`, `pass`, `reject` |
| **Protocol** | Network protocol | `tcp`, `udp`, `icmp`, `ip`, `http`, `dns`, `tls` |
| **Source** | Source IP/network and port | `$HOME_NET any` or `192.168.0.0/16 80` |
| **Direction** | Traffic direction | `->` (to server), `<>` (bidirectional) |
| **Destination** | Destination IP/network and port | `$EXTERNAL_NET 443` |
| **Options** | Detection keywords and metadata | `(msg:"..."; content:"..."; sid:1;)` |

Example rule:
```
alert http $HOME_NET any -> $EXTERNAL_NET any (msg:"HTTP request"; http.method; content:"GET"; sid:1;)
```

**Sources:** [doc/userguide/rules/http-keywords.rst:1-97](), [src/detect-parse.c:100-110]()

---

## Signature Data Structures

### Core Signature Structure

```mermaid
graph TB
    subgraph "Signature Structure"
        SIG["Signature<br/>(src/detect.h:668-751)"]
        INIT["SignatureInitData<br/>(src/detect.h:589-665)"]
        SIGMATCH["SigMatch List<br/>(src/detect.h:355-361)"]
        SIGMATCHDATA["SigMatchData Arrays<br/>(src/detect.h:364-368)"]
    end
    
    subgraph "Rule Components"
        ACTION["action: uint8_t<br/>alert/drop/pass/reject"]
        PROTO["proto: DetectProto<br/>TCP/UDP/HTTP/etc"]
        ADDRS["addr_src/dst_match4/6<br/>IP address matching"]
        PORTS["sp/dp: DetectPort<br/>Port matching"]
        FLAGS["flags: uint32_t<br/>SIG_FLAG_*"]
        TYPE["type: enum SignatureType<br/>SIG_TYPE_*"]
    end
    
    subgraph "Match Lists"
        PMATCH["DETECT_SM_LIST_PMATCH<br/>Payload matches"]
        MATCH["DETECT_SM_LIST_MATCH<br/>Packet matches"]
        POSTMATCH["DETECT_SM_LIST_POSTMATCH<br/>Post-match actions"]
        BUFFERS["Dynamic Buffers<br/>http.uri, dns.query, etc"]
    end
    
    SIG --> INIT
    SIG --> ACTION
    SIG --> PROTO
    SIG --> ADDRS
    SIG --> PORTS
    SIG --> FLAGS
    SIG --> TYPE
    
    INIT --> SIGMATCH
    SIG --> SIGMATCHDATA
    
    SIGMATCH --> PMATCH
    SIGMATCH --> MATCH
    SIGMATCH --> POSTMATCH
    SIGMATCH --> BUFFERS
    
    SIGMATCHDATA -.runtime.-> PMATCH
    SIGMATCHDATA -.runtime.-> MATCH
```

The `Signature` structure represents a single rule in memory. It contains:
- **Metadata**: `id` (sid), `gid`, `rev`, `prio`, `msg`
- **Protocol/Network**: `proto`, address/port match arrays, `alproto` (application protocol)
- **Flags**: `flags` field indicating rule properties (e.g., `SIG_FLAG_TOSERVER`)
- **Type**: `type` field classifying rule behavior (`SIG_TYPE_IPONLY`, `SIG_TYPE_APP_TX`, etc.)
- **Init Data**: `init_data` pointer to initialization-time structures
- **Match Data**: `sm_arrays[]` containing runtime match data
- **Inspection Engines**: `app_inspect`, `pkt_inspect`, `frame_inspect` linked lists

**Sources:** [src/detect.h:668-751](), [src/detect.h:589-665](), [src/detect.h:115-139]()

---

### SigMatch Linked Lists

During rule parsing, keywords are stored in `SigMatch` linked lists:

```mermaid
graph LR
    RULE["Rule Options"] --> SM1["SigMatch 1<br/>type: DETECT_CONTENT<br/>ctx: DetectContentData"]
    SM1 --> SM2["SigMatch 2<br/>type: DETECT_NOCASE<br/>ctx: NULL"]
    SM2 --> SM3["SigMatch 3<br/>type: DETECT_PCRE<br/>ctx: DetectPcreData"]
    SM3 --> NULL["NULL"]
    
    SM1 -.ctx.-> CD1["DetectContentData<br/>content: 'malware'<br/>content_len: 7"]
    SM3 -.ctx.-> PD["DetectPcreData<br/>regex pattern"]
```

Each `SigMatch` node contains:
- `type`: Keyword type ID (index into `sigmatch_table`)
- `idx`: Position in signature for ordering
- `ctx`: Pointer to keyword-specific context data
- `next`/`prev`: Doubly-linked list pointers

**Sources:** [src/detect.h:355-361](), [src/detect-parse.c:274-283]()

---

### Rule Lists and Match Lists

Rules organize keywords into different match lists based on when/where they should be evaluated:

| List ID | Name | Purpose | Example Keywords |
|---------|------|---------|------------------|
| `DETECT_SM_LIST_MATCH` | Packet matches | Per-packet inspection (non-payload) | `ttl`, `flags`, `flow` |
| `DETECT_SM_LIST_PMATCH` | Payload matches | Payload/stream inspection | `content`, `pcre` |
| `DETECT_SM_LIST_BASE64_DATA` | Base64 data | After base64 decoding | `content` (after `base64_decode`) |
| `DETECT_SM_LIST_POSTMATCH` | Post-match | Actions after match | `flowbits: set` |
| `DETECT_SM_LIST_TMATCH` | Tagging | Post-detection tagging | `tag` |
| `DETECT_SM_LIST_THRESHOLD` | Thresholding | Rate limiting | `threshold`, `detection_filter` |
| `DETECT_SM_LIST_DYNAMIC_START` | Dynamic buffers | Protocol-specific buffers | `http.uri`, `dns.query` |

**Sources:** [src/detect.h:115-139](), [src/detect-parse.c:112-143]()

---

## Keyword System Architecture

### Keyword Registration Table

All detection keywords register themselves into the global `sigmatch_table[]` array:

```mermaid
graph TB
    subgraph "Keyword Registration"
        TABLE["sigmatch_table[]<br/>Global SigTableElmt array<br/>(src/detect-parse.c:79)"]
        ELEM1["SigTableElmt[DETECT_CONTENT]"]
        ELEM2["SigTableElmt[DETECT_PCRE]"]
        ELEM3["SigTableElmt[DETECT_HTTP_URI]"]
        ELEM4["SigTableElmt[...]"]
    end
    
    subgraph "SigTableElmt Fields"
        NAME["name: 'content'"]
        DESC["desc: description"]
        SETUP["Setup: DetectContentSetup"]
        MATCH["Match: DetectEngineContentInspection"]
        FREE["Free: DetectContentFree"]
        FLAGS["flags: SIGMATCH_*"]
        REGFUNC["RegisterFunc: function pointer"]
    end
    
    TABLE --> ELEM1
    TABLE --> ELEM2
    TABLE --> ELEM3
    TABLE --> ELEM4
    
    ELEM1 --> NAME
    ELEM1 --> DESC
    ELEM1 --> SETUP
    ELEM1 --> MATCH
    ELEM1 --> FREE
    ELEM1 --> FLAGS
    ELEM1 --> REGFUNC
```

The `SigTableElmt` structure defines the interface for each keyword:

| Field | Purpose |
|-------|---------|
| `name` | Keyword name as used in rules (e.g., "content") |
| `alias` | Optional alternative name |
| `desc` | Human-readable description |
| `Setup` | Function to parse and validate keyword arguments |
| `Match` | Runtime matching function |
| `Free` | Function to free keyword context data |
| `flags` | Capability flags (e.g., `SIGMATCH_IPONLY_COMPAT`) |

**Sources:** [src/detect-parse.c:79](), [src/detect-parse.c:302-328]()

---

### Keyword Setup Flow

```mermaid
sequenceDiagram
    participant Parser as SigParse
    participant Table as sigmatch_table
    participant Setup as Keyword Setup Func
    participant SigMatch as SigMatch List
    participant Ctx as Keyword Context
    
    Parser->>Table: Look up keyword by name
    Table-->>Parser: Return SigTableElmt
    Parser->>Setup: Call Setup function with args
    Setup->>Ctx: Allocate keyword context
    Setup->>Ctx: Parse and validate arguments
    Setup->>SigMatch: Create SigMatch node
    SigMatch->>SigMatch: Add to appropriate list
    Setup-->>Parser: Return success/error
    
    Note over Parser,Ctx: Example: "content:'GET'; nocase;"
    Note over Setup: DetectContentSetup creates DetectContentData
    Note over Setup: DetectNocaseSetup modifies content flags
```

When parsing a rule:
1. Tokenize rule options by semicolons
2. For each keyword, lookup in `sigmatch_table[]` by name
3. Call the keyword's `Setup` function with arguments
4. Setup function creates context data and adds `SigMatch` to list
5. Validation ensures keyword compatibility and ordering

**Sources:** [src/detect-parse.c:311-328](), [src/detect-parse.c:387-484]()

---

## Sticky Buffers

Sticky buffers allow keywords to operate on specific protocol fields or transformed data. Once a sticky buffer is set, subsequent content/pattern keywords apply to that buffer until changed.

### Sticky Buffer Concept

```mermaid
graph TB
    RULE["Rule: alert http ... (http.uri; content:'admin'; content:'.php';)"]
    
    subgraph "Without Sticky Buffers (Old Style)"
        OLD1["http_uri;<br/>content:'admin';"]
        OLD2["http_uri;<br/>content:'.php';"]
    end
    
    subgraph "With Sticky Buffers (Modern)"
        STICKY["http.uri; (set buffer)"]
        NEW1["content:'admin'; (applies to http.uri)"]
        NEW2["content:'.php'; (still applies to http.uri)"]
    end
    
    RULE --> STICKY
    STICKY --> NEW1
    NEW1 --> NEW2
    
    style STICKY fill:#f9f9f9
    style NEW1 fill:#f9f9f9
    style NEW2 fill:#f9f9f9
```

When `http.uri` is specified:
- Sets `s->init_data->list` to the buffer ID
- Sets `s->init_data->curbuf` to the buffer structure
- Subsequent `content`, `pcre`, etc. are added to that buffer's match list
- Buffer remains active until reset with `pkt_data` or another sticky buffer

**Sources:** [doc/userguide/rules/http-keywords.rst:11-14](), [src/detect-parse.c:146-272]()

---

### Buffer Type Registration

```mermaid
graph TB
    subgraph "Start-Time Registration"
        BUILTIN["Built-in Buffers<br/>DetectBufferTypeRegister()"]
        GLOBAL["g_buffer_type_hash<br/>Global hash table"]
    end
    
    subgraph "Runtime Registration"
        RUNTIME["Per-DetectEngineCtx<br/>buffer_type_hash_name"]
        CUSTOM["Custom/Dynamic Buffers"]
    end
    
    subgraph "Buffer Properties"
        NAME["name: 'http.uri'"]
        ID["id: unique integer"]
        MPM["mpm: supports MPM"]
        PKT["packet: packet-level buffer"]
        FRAME["frame: frame-level buffer"]
        XFORM["supports_transforms: boolean"]
        MULTI["multi_instance: boolean"]
        SETUP["SetupCallback: function"]
        VALIDATE["ValidateCallback: function"]
    end
    
    BUILTIN --> GLOBAL
    CUSTOM --> RUNTIME
    
    GLOBAL --> NAME
    GLOBAL --> ID
    RUNTIME --> NAME
    RUNTIME --> ID
    
    NAME --> MPM
    ID --> PKT
    PKT --> FRAME
    FRAME --> XFORM
    XFORM --> MULTI
    MULTI --> SETUP
    SETUP --> VALIDATE
```

Buffer registration involves:
1. **Name registration**: `DetectBufferTypeRegister("http.uri")` assigns unique ID
2. **Capability flags**: Mark buffer as supporting MPM, transforms, multi-instance, etc.
3. **Callbacks**: Setup/validate functions called during rule parsing
4. **Inspection engines**: Link buffer to app-layer inspection engines

Common buffer properties:
- `mpm`: Buffer supports Multi-Pattern Matching (fast pattern)
- `packet`: Can be used with packet inspection
- `frame`: Can be used with frame inspection
- `supports_transforms`: Allows transformations (e.g., `to_lowercase`)
- `multi_instance`: Multiple instances per transaction (e.g., multiple HTTP headers)

**Sources:** [src/detect-engine.c:33-48](), [src/detect.h:448-464]()

---

### Common Sticky Buffers

#### HTTP Buffers

| Buffer Name | Content | Direction | Example |
|-------------|---------|-----------|---------|
| `http.uri` | Normalized URI | Request | `/admin/login.php` |
| `http.uri.raw` | Raw URI (no normalization) | Request | `/admin%2flogin.php` |
| `http.method` | HTTP method | Request | `GET`, `POST` |
| `http.user_agent` | User-Agent header | Request | `Mozilla/5.0 ...` |
| `http.host` | Host header (normalized) | Request | `example.com` |
| `http.request_header` | Request headers | Request | All request headers |
| `http.response_body` | Response body | Response | HTML/JSON content |
| `http.stat_code` | Status code | Response | `200`, `404` |
| `file.data` | File data (HTTP body) | Both | File contents |

Example rule using HTTP sticky buffers:
```
alert http any any -> any any (
    msg:"Admin login attempt";
    http.uri; content:"/admin"; startswith;
    http.method; content:"POST";
    http.user_agent; content:"curl";
    sid:1;
)
```

**Sources:** [doc/userguide/rules/http-keywords.rst:59-96](), [doc/userguide/rules/http-keywords.rst:130-360]()

#### TLS Buffers

| Buffer Name | Content | Example |
|-------------|---------|---------|
| `tls.cert_subject` | Certificate subject DN | `CN=*.example.com` |
| `tls.cert_issuer` | Certificate issuer DN | `CN=CA Authority` |
| `tls.cert_serial` | Certificate serial number | `5C:19:B7:...` |
| `tls.sni` | Server Name Indication | `www.example.com` |
| `tls.cert_fingerprint` | Certificate SHA1 fingerprint | `aa:bb:cc:...` |

**Sources:** [doc/userguide/rules/tls-keywords.rst:1-150]()

#### DNS Buffers

| Buffer Name | Content | Example |
|-------------|---------|---------|
| `dns.query` | DNS query name | `malware.example.com` |

#### Other Protocol Buffers

- **HTTP/2**: `http2.frametype`, `http2.errorcode` [doc/userguide/rules/http2-keywords.rst:1-60]()
- **SMB**: Various SMB-specific buffers (implemented in Rust)
- **MQTT**: `mqtt.type`, `mqtt.topic` [doc/userguide/rules/mqtt-keywords.rst:1-100]()

**Sources:** [doc/userguide/rules/http-keywords.rst:1-450](), [doc/userguide/rules/tls-keywords.rst:1-150]()

---

## Content Matching Keywords

Content matching is the core of signature detection. The `content` keyword and its modifiers enable efficient pattern matching.

### Content Keyword

The `content` keyword matches byte sequences in buffers:

```
content:"pattern";
content:"|hex notation|";
content:"mixed|20|notation";
```

Hexadecimal notation uses pipes: `|00 0D 0A|` for non-printable bytes.

Special characters requiring hex notation:
- `"` (quote): `|22|`
- `;` (semicolon): `|3B|`
- `:` (colon): `|3A|`
- `|` (pipe): `|7C|`

**Sources:** [doc/userguide/rules/payload-keywords.rst:8-91]()

---

### Content Modifiers

```mermaid
graph TB
    CONTENT["content:'GET';"]
    
    subgraph "Case Modifiers"
        NOCASE["nocase;<br/>Case-insensitive match"]
    end
    
    subgraph "Position Modifiers (Absolute)"
        OFFSET["offset:N;<br/>Start at byte N"]
        DEPTH["depth:N;<br/>Match within first N bytes"]
        STARTSWITH["startswith;<br/>Must be at buffer start"]
        ENDSWITH["endswith;<br/>Must be at buffer end"]
    end
    
    subgraph "Position Modifiers (Relative)"
        DISTANCE["distance:N;<br/>N bytes after previous match"]
        WITHIN["within:N;<br/>Within N bytes of previous match"]
    end
    
    subgraph "Pattern Modifiers"
        RAWBYTES["rawbytes;<br/>Don't decode"]
        FASTPATTERN["fast_pattern;<br/>Use for MPM"]
    end
    
    CONTENT --> NOCASE
    CONTENT --> OFFSET
    CONTENT --> DEPTH
    CONTENT --> STARTSWITH
    CONTENT --> ENDSWITH
    CONTENT --> DISTANCE
    CONTENT --> WITHIN
    CONTENT --> RAWBYTES
    CONTENT --> FASTPATTERN
```

#### Modifier Details

| Modifier | Type | Description | Example |
|----------|------|-------------|---------|
| `nocase` | Case | Case-insensitive matching | `content:"get"; nocase;` |
| `offset:N` | Absolute | Skip first N bytes | `content:"abc"; offset:10;` |
| `depth:N` | Absolute | Match within first N bytes | `content:"GET"; depth:4;` |
| `startswith` | Absolute | Must match at buffer start | `content:"GET"; startswith;` |
| `endswith` | Absolute | Must match at buffer end | `content:".php"; endswith;` |
| `distance:N` | Relative | N bytes after previous match | `content:"user"; content:"admin"; distance:0;` |
| `within:N` | Relative | Within N bytes of previous match | `content:"HTTP"; content:"1.1"; within:5;` |
| `fast_pattern` | Pattern | Use for fast pattern matching | `content:"exploit"; fast_pattern;` |
| `bsize:N` | Validation | Validate buffer size | `http.uri; content:"/"; bsize:1;` |

**Combining Modifiers:**

Absolute modifiers (`offset`, `depth`) define the search window:
```
content:"admin"; offset:10; depth:20;  // Search bytes 10-30
```

Relative modifiers (`distance`, `within`) position relative to previous match:
```
content:"user="; content:"admin"; distance:0; within:20;  // "admin" must follow "user=" within 20 bytes
```

**Sources:** [doc/userguide/rules/payload-keywords.rst:92-270](), [src/detect-content.h:1-100]()

---

### Fast Pattern Selection

Suricata uses Multi-Pattern Matching (MPM) to quickly filter packets. One content pattern per rule is selected as the "fast pattern":

```mermaid
graph TB
    RULE["Rule with multiple contents"]
    
    subgraph "Automatic Selection"
        AUTO["Suricata picks longest pattern<br/>with best characteristics"]
        FACTORS["Factors:<br/>- Length<br/>- Depth/offset constraints<br/>- Case sensitivity<br/>- Buffer type"]
    end
    
    subgraph "Manual Selection"
        EXPLICIT["fast_pattern modifier<br/>forces selection"]
        CHOP["fast_pattern:offset,length<br/>selects substring"]
        ONLY["fast_pattern:only<br/>skip full rule inspection"]
    end
    
    RULE --> AUTO
    RULE --> EXPLICIT
    
    AUTO --> FACTORS
    EXPLICIT --> CHOP
    EXPLICIT --> ONLY
    
    AUTO -.chosen pattern.-> MPM["MPM Engine"]
    EXPLICIT -.chosen pattern.-> MPM
    
    MPM --> CANDIDATES["Candidate rule list<br/>for full inspection"]
```

Example:
```
alert http any any -> any any (
    msg:"Multiple patterns";
    http.uri; content:"/"; 
    content:"admin"; fast_pattern;  // Explicitly select this
    content:"login";
    sid:1;
)
```

**Sources:** [src/detect-engine-mpm.c:1-100](), [doc/userguide/rules/payload-keywords.rst:300-400]()

---

## Rule Parsing Flow

### High-Level Parsing Process

```mermaid
sequenceDiagram
    participant File as Rule File
    participant Loader as DetectLoadSigFile
    participant Parser as SigParse
    participant Init as SigInit
    participant Keywords as Keyword Parsers
    participant Sig as Signature
    
    File->>Loader: Read rule file
    Loader->>Loader: Tokenize rules by newline
    
    loop For each rule line
        Loader->>Parser: SigParse(rule_str)
        Parser->>Parser: Parse header (action, proto, addrs, ports)
        Parser->>Init: SigInit(de_ctx)
        Init-->>Parser: New Signature object
        
        Parser->>Parser: Split options by semicolon
        
        loop For each keyword
            Parser->>Keywords: Lookup in sigmatch_table
            Keywords->>Keywords: Call Setup function
            Keywords->>Sig: Add SigMatch to list
        end
        
        Parser->>Sig: Validate and finalize
        Parser-->>Loader: Return Signature
    end
    
    Loader->>Loader: Count good/bad signatures
    Loader-->>File: Report statistics
```

**Key Functions:**

1. **DetectLoadSigFile** [src/detect-engine-loader.c:119-220](): Reads rule file, processes line by line
2. **SigParse** [src/detect-parse.c]: Parses complete rule string
3. **SigInit** [src/detect-parse.c]: Initializes `Signature` structure
4. **Keyword Setup Functions**: Called per keyword (e.g., `DetectContentSetup`)
5. **SigMatchAppendSMToList** [src/detect-parse.c:387-484](): Adds `SigMatch` to appropriate list

**Sources:** [src/detect-engine-loader.c:119-220](), [src/detect-parse.c:1-300]()

---

### Rule Validation and Initialization

After parsing, rules undergo validation and initialization:

```mermaid
graph TB
    PARSED["Parsed Signature<br/>with SigMatch lists"]
    
    subgraph "Validation Phase"
        COMPAT["Check keyword compatibility"]
        ORDER["Validate keyword ordering"]
        DEPS["Check dependencies"]
        BUFFER["Validate buffer usage"]
    end
    
    subgraph "Initialization Phase"
        CONVERT["Convert SigMatch lists<br/>to SigMatchData arrays"]
        MPM["Select fast pattern"]
        ENGINES["Setup inspection engines"]
        TYPE["Determine signature type"]
        FLAGS["Set signature flags"]
    end
    
    subgraph "Signature Types"
        IPONLY["SIG_TYPE_IPONLY<br/>IP-only rules"]
        PKT["SIG_TYPE_PKT<br/>Packet inspection"]
        STREAM["SIG_TYPE_STREAM<br/>Stream inspection"]
        APPTX["SIG_TYPE_APP_TX<br/>App-layer transaction"]
    end
    
    PARSED --> COMPAT
    COMPAT --> ORDER
    ORDER --> DEPS
    DEPS --> BUFFER
    
    BUFFER --> CONVERT
    CONVERT --> MPM
    MPM --> ENGINES
    ENGINES --> TYPE
    TYPE --> FLAGS
    
    TYPE -.classify.-> IPONLY
    TYPE -.classify.-> PKT
    TYPE -.classify.-> STREAM
    TYPE -.classify.-> APPTX
```

**Signature Type Classification** [src/detect.h:64-81]():

| Type | Description | Example |
|------|-------------|---------|
| `SIG_TYPE_IPONLY` | IP addresses/ports only, no payload/app inspection | `alert ip $HOME_NET any -> any any (sid:1;)` |
| `SIG_TYPE_PKT` | Packet-level inspection | `alert tcp any any -> any any (flags:S; sid:1;)` |
| `SIG_TYPE_STREAM` | Stream reassembly required | `alert tcp any any -> any any (content:"GET"; sid:1;)` |
| `SIG_TYPE_APP_TX` | Application-layer transaction inspection | `alert http any any -> any any (http.uri; content:"/"; sid:1;)` |
| `SIG_TYPE_PDONLY` | Protocol detection only | `alert tcp any any -> any any (app-layer-protocol:http; sid:1;)` |

**Sources:** [src/detect-engine-build.c:179-393](), [src/detect.h:64-81]()

---

## Rule Metadata Keywords

Rules include metadata keywords for identification, classification, and reference:

| Keyword | Purpose | Example |
|---------|---------|---------|
| `msg` | Alert message | `msg:"Suspicious activity";` |
| `sid` | Signature ID (unique) | `sid:1000001;` |
| `rev` | Revision number | `rev:2;` |
| `gid` | Generator ID | `gid:1;` |
| `classtype` | Classification type | `classtype:trojan-activity;` |
| `priority` | Priority level (1-4, 1=highest) | `priority:1;` |
| `reference` | External reference | `reference:url,example.com;` |
| `metadata` | Custom metadata | `metadata:policy balanced-ips;` |

These keywords do not affect matching logic but provide context for alerts.

**Sources:** [src/detect-parse.c:1-300](), [src/detect-metadata.h]()

---

## Advanced Rule Features

### Transformations

Transformations modify buffer content before matching:

```
dns.query; to_lowercase; content:"malware.com";
http.uri; strip_whitespace; content:"/admin";
http.request_body; base64_decode; content:"exploit";
```

Common transformations:
- `to_lowercase`, `to_uppercase`
- `strip_whitespace`, `compress_whitespace`
- `url_decode`, `base64_decode`
- `to_md5`, `to_sha256`

Multiple transformations can be chained:
```
http.uri; url_decode; to_lowercase; content:"admin";
```

**Sources:** [doc/userguide/rules/transforms.rst](), [src/detect.h:385-393]()

---

### Datasets

Datasets allow matching against large lists of values:

```
dns.query; dataset:isset,dns-blocklist;
http.user_agent; to_md5; dataset:isset,ua-seen;
```

Dataset operations:
- `isset`: Check if value exists in set
- `isnotset`: Check if value does not exist
- `set`: Add value to set
- `unset`: Remove value from set

**Sources:** [doc/userguide/rules/datasets.rst:1-200]()

---

### Flow Keywords

The `flow` keyword controls which flows/directions match:

```
flow:established,to_server;   // Established flows, client->server
flow:to_client,from_server;   // Server->client direction
flow:stateless;                // Don't require flow tracking
```

**Sources:** [src/detect-flow.c](), [src/detect-flow.h]()

---

## Rule Keyword Categories Summary

### Packet Keywords
- `ttl`, `tos`, `id`, `ipopts`
- `flags`, `seq`, `ack`, `window` (TCP)
- `itype`, `icode` (ICMP)

### Payload Keywords  
- `content`, `pcre`, `byte_test`, `byte_jump`
- `isdataat`, `dsize`, `bsize`

### Protocol-Specific Keywords
- **HTTP**: `http.uri`, `http.method`, `http.user_agent`, `http.stat_code`, etc.
- **TLS**: `tls.cert_subject`, `tls.sni`, `tls.cert_fingerprint`, etc.
- **DNS**: `dns.query`
- **HTTP/2**: `http2.frametype`, `http2.errorcode`
- **SMB**: Various SMB transaction keywords
- **File**: `file.name`, `file.data`, `filemd5`, `filesha1`, `filesha256`

### Flow/State Keywords
- `flow`, `flowbits`, `flowint`, `xbits`
- `stream_size`, `threshold`, `detection_filter`

### Action Keywords
- `tag`, `replace`, `bypass`

**Sources:** [src/detect-parse.c](), [doc/userguide/rules/http-keywords.rst](), [doc/userguide/rules/tls-keywords.rst](), [doc/userguide/rules/payload-keywords.rst](), [doc/userguide/rules/file-keywords.rst]()

---

## Rule Language Best Practices

1. **Use sticky buffers** instead of legacy modifiers (e.g., `http.uri;` not `http_uri;`)
2. **Optimize content patterns**: Longer, unique patterns improve performance
3. **Set fast_pattern explicitly** for complex rules with multiple patterns
4. **Use transformations** to normalize data before matching
5. **Leverage buffer size validation** with `bsize` to avoid false positives
6. **Combine relative modifiers** (`distance`, `within`) for precise matching
7. **Use protocol detection** (`app-layer-protocol`) to filter traffic early
8. **Test rules** with representative traffic to verify accuracy

**Sources:** [doc/userguide/rules/http-keywords.rst](), [doc/userguide/rules/payload-keywords.rst](), [src/detect-engine-analyzer.c]()

---

# Page: Application Layer Parsing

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

# Page: Parser Framework and Registration

# Parser Framework and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [configure.ac](configure.ac)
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
- [src/output-tx.c](src/output-tx.c)

</details>



## Purpose and Scope

This document explains the application layer parser framework in Suricata, which provides a unified API for protocol parsers to integrate with the engine. It covers:

- The `AppLayerParser` framework architecture
- Parser registration API for both C and Rust parsers
- Protocol detection (probing) mechanism
- Transaction and state management interfaces
- C-Rust FFI integration for parser implementations

For specific protocol implementations, see HTTP/SMTP/FTP ([5.2](#5.2)), TLS ([5.3](#5.3)), SMB ([5.4](#5.4)), modern protocols ([5.5](#5.5)), and industrial protocols ([5.6](#5.6)).

---

## Framework Architecture

The parser framework provides a standard interface between protocol parsers and the Suricata engine. All application layer protocols register through this framework, which manages protocol detection, parsing, transaction tracking, and output generation.

### High-Level Components

```mermaid
graph TB
    subgraph "Core Framework"
        ALPCTX["AppLayerParserCtx<br/>Global parser registry"]
        PROTOMAP["AppLayerParserProtoCtx[]<br/>Per-protocol contexts"]
        ALPCTX --> PROTOMAP
    end
    
    subgraph "Registration APIs"
        CREG["SCAppLayerRegisterProtocolDetection()<br/>SCAppLayerRegisterParser()"]
        RUSTREG["AppLayerRegisterParser()<br/>Rust wrapper"]
        CREG --> ALPCTX
        RUSTREG --> CREG
    end
    
    subgraph "C Parsers"
        HTTPPARSER["HTTP Parser<br/>libhtp integration"]
        SMTPPARSER["SMTP Parser"]
        FTPPARSER["FTP Parser"]
        HTTPPARSER --> CREG
        SMTPPARSER --> CREG
        FTPPARSER --> CREG
    end
    
    subgraph "Rust Parsers"
        SMBPARSER["SMB Parser"]
        QUICPARSER["QUIC Parser"]
        SSHPARSER["SSH Parser"]
        DNP3PARSER["DNP3 Parser"]
        SMBPARSER --> RUSTREG
        QUICPARSER --> RUSTREG
        SSHPARSER --> RUSTREG
        DNP3PARSER --> RUSTREG
    end
    
    subgraph "Runtime Usage"
        FLOW["Flow"]
        ALSTATE["Protocol State"]
        PSTATE["AppLayerParserState"]
        FLOW --> ALSTATE
        FLOW --> PSTATE
        PROTOMAP -.provides functions.-> ALSTATE
    end
```

**Sources:** [src/app-layer-parser.c:130-133](), [src/app-layer-parser.h:1-70](), [rust/src/applayer.rs:265-339]()

---

## Core Data Structures

### AppLayerParserProtoCtx

The `AppLayerParserProtoCtx` structure stores all callbacks and metadata for a registered protocol parser. It exists per protocol per IP protocol (TCP/UDP).

```mermaid
classDiagram
    class AppLayerParserProtoCtx {
        +Parser[2] : AppLayerParserFPtr
        +first_data_dir : uint8_t
        +logger_bits : uint32_t
        +StateAlloc : Function pointer
        +StateFree : Function pointer
        +StateTransactionFree : Function pointer
        +GetTxFiles : Function pointer
        +StateGetProgress : Function pointer
        +StateGetTxCnt : Function pointer
        +StateGetTx : Function pointer
        +StateGetTxIterator : Function pointer
        +GetTxData : Function pointer
        +GetStateData : Function pointer
        +stream_depth : uint32_t
        +option_flags : uint32_t
    }
    
    class AppLayerParserCtx {
        +ctxs : AppLayerParserProtoCtx[][]
        +ctxs_len : size_t
    }
    
    AppLayerParserCtx --> AppLayerParserProtoCtx : contains array
```

The `Parser[2]` array stores parsing functions for both directions: index 0 for STREAM_TOSERVER, index 1 for STREAM_TOCLIENT.

**Sources:** [src/app-layer-parser.c:68-128](), [src/app-layer-parser.c:130-133]()

### AppLayerParserState

Per-flow parser state tracking inspection and logging progress:

| Field | Type | Purpose |
|-------|------|---------|
| `flags` | `uint16_t` | Parser state flags (NO_INSPECTION, EOF, etc.) |
| `inspect_id[2]` | `uint64_t[2]` | Current transaction being inspected per direction |
| `log_id` | `uint64_t` | Current transaction being logged |
| `min_id` | `uint64_t` | Minimum transaction ID still in use |
| `decoder_events` | `AppLayerDecoderEvents*` | Protocol anomalies and errors |
| `frames` | `FramesContainer*` | Frame tracking for deep inspection |

**Sources:** [src/app-layer-parser.c:135-153]()

---

## Parser Registration

### Two-Stage Registration Process

Parsers register in two stages:

1. **Protocol Detection Registration** - Registers probing functions to identify the protocol
2. **Parser Registration** - Registers parsing callbacks and transaction management

### Protocol Detection Registration

```mermaid
sequenceDiagram
    participant Parser as Protocol Parser
    participant Reg as Registration API
    participant ProtoDetect as AppLayerProtoDetectRegisterProtocol
    participant PortParse as SCAppLayerProtoDetectPPParseConfPorts
    
    Parser->>Reg: SCAppLayerRegisterProtocolDetection(...)
    Reg->>Reg: Validate protocol name
    Reg->>ProtoDetect: Register protocol name
    Reg->>PortParse: Parse YAML config for ports
    alt Config found
        PortParse->>Reg: Register on configured ports
    else No config
        PortParse->>Reg: Register on default port
    end
    Reg-->>Parser: Return AppProto ID
```

The `AppLayerProtocolDetect` structure defines protocol detection parameters:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `const char*` | Protocol name (e.g., "http", "smb") |
| `default_port` | `const char*` | Default port(s) as string (e.g., "80") |
| `ip_proto` | `uint8_t` | IP protocol (IPPROTO_TCP or IPPROTO_UDP) |
| `ProbeTS` | `ProbingParserFPtr` | Probing function for TOSERVER direction |
| `ProbeTC` | `ProbingParserFPtr` | Probing function for TOCLIENT direction |
| `min_depth` | `uint16_t` | Minimum bytes needed for probing |
| `max_depth` | `uint16_t` | Maximum bytes to examine for probing |

**Sources:** [src/app-layer-register.h:82-95](), [src/app-layer-register.c:39-92]()

### Parser Registration

After protocol detection, the full parser registers its callbacks:

```mermaid
graph LR
    A["AppLayerParser struct"] --> B["SCAppLayerRegisterParser()"]
    B --> C["AppLayerParserRegisterStateFuncs()"]
    B --> D["AppLayerParserRegisterParser() x2"]
    B --> E["AppLayerParserRegisterTxFreeFunc()"]
    B --> F["AppLayerParserRegisterGetTxCnt()"]
    B --> G["AppLayerParserRegisterGetTx()"]
    B --> H["AppLayerParserRegisterGetStateProgressFunc()"]
    B --> I["Optional: GetTxFiles, GetEventInfo, etc."]
```

**Sources:** [src/app-layer-register.c:94-183]()

---

## Parser Callbacks

### Required Callbacks

All parsers must implement these callbacks:

#### State Management

```c
void *(*StateAlloc)(void *orig_state, AppProto alproto);
void (*StateFree)(void *state);
```

Allocates and frees the protocol-specific state object attached to each flow.

**Sources:** [src/app-layer-parser.h:262-263](), [src/app-layer-parser.c:435-444]()

#### Parsing Functions

```c
AppLayerResult (*ParseTS)(Flow *f, void *state, AppLayerParserState *pstate,
                          StreamSlice stream_slice, void *local_data);
AppLayerResult (*ParseTC)(Flow *f, void *state, AppLayerParserState *pstate,
                          StreamSlice stream_slice, void *local_data);
```

Parse data in each direction. The `StreamSlice` contains:
- `input`: Pointer to data buffer
- `input_len`: Length of data
- `flags`: STREAM_* flags (EOF, GAP, etc.)
- `offset`: Stream offset

Return values:
- `APP_LAYER_OK`: Successfully parsed, consumed all input
- `APP_LAYER_ERROR`: Unrecoverable error
- `APP_LAYER_INCOMPLETE(consumed, needed)`: Need more data

**Sources:** [src/app-layer-parser.h:125-129](), [src/app-layer-parser.h:131-137](), [src/app-layer-parser.h:150-151]()

#### Transaction Management

```c
uint64_t (*StateGetTxCnt)(void *alstate);
void *(*StateGetTx)(void *alstate, uint64_t tx_id);
void (*StateTransactionFree)(void *state, uint64_t tx_id);
int (*StateGetProgress)(void *alstate, uint8_t direction);
```

Manage transactions within the protocol state. Each request/response pair or logical unit is a transaction.

**Sources:** [src/app-layer-parser.h:276-280]()

### Optional Callbacks

#### File Extraction

```c
AppLayerGetFileState (*GetTxFiles)(void *tx, uint8_t direction);
```

Returns file container for file extraction and logging.

**Sources:** [src/app-layer-parser.h:268-269](), [src/app-layer-parser.c:879-889]()

#### Event Information

```c
int (*StateGetEventInfo)(const char *event_name, uint8_t *event_id, 
                         AppLayerEventType *event_type);
int (*StateGetEventInfoById)(uint8_t event_id, const char **event_name, 
                             AppLayerEventType *event_type);
```

Map between event names and IDs for decoder events.

**Sources:** [src/app-layer-parser.h:284-286]()

#### Transaction Data Access

```c
AppLayerTxData *(*GetTxData)(void *tx);
AppLayerStateData *(*GetStateData)(void *state);
```

Return transaction and state metadata structures for detection engine integration.

**Sources:** [src/app-layer-parser.c:592-610]()

---

## Transaction Management

### Transaction Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: Parser creates TX
    Created --> Detecting: Engine begins inspection
    Detecting --> Detected_TS: TS direction complete
    Detecting --> Detected_TC: TC direction complete
    Detected_TS --> Complete: TC direction complete
    Detected_TC --> Complete: TS direction complete
    Complete --> Logging: All detection done
    Logging --> Freeable: All logging done
    Freeable --> [*]: StateTransactionFree()
```

### AppLayerTxData Structure

Each transaction has associated `AppLayerTxData` tracking its lifecycle:

| Field | Type | Purpose |
|-------|------|---------|
| `config` | `AppLayerTxConfig` | Configuration (log flags) |
| `updated_ts`/`updated_tc` | `bool` | New data requires processing |
| `flags` | `uint8_t` | SKIP_INSPECT, INSPECTED, ACCEPT flags |
| `logged` | `uint32_t` | Bitmap of completed loggers |
| `files_opened`/`files_logged`/`files_stored` | `uint32_t` | File tracking counters |
| `detect_progress_ts`/`detect_progress_tc` | `uint8_t` | Detection progress per direction |
| `de_state` | `DetectEngineState*` | Detection engine state |
| `events` | `AppLayerDecoderEvents*` | Protocol anomalies |

**Sources:** [src/app-layer-parser.h:177-221]()

### Transaction Iterator

The framework supports efficient transaction iteration:

```c
typedef AppLayerGetTxIterTuple (*AppLayerGetTxIteratorFunc)(
    const uint8_t ipproto, const AppProto alproto,
    void *alstate, uint64_t min_tx_id, uint64_t max_tx_id,
    AppLayerGetTxIterState *state);
```

Returns `AppLayerGetTxIterTuple` with:
- `tx_ptr`: Pointer to transaction
- `tx_id`: Transaction ID
- `has_next`: Whether more transactions exist

**Sources:** [src/app-layer-parser.h:153-168](), [src/app-layer-parser.c:666-691]()

---

## C-Rust Parser Integration

### Rust Parser Structure

Rust parsers use the `RustParser` structure which mirrors `AppLayerParser`:

```mermaid
graph TB
    subgraph "Rust Parser Definition"
        RUSTPARSER["RustParser struct"]
        TRAITS["Parser Traits<br/>Transaction, State, AppLayerEvent"]
        RUSTPARSER --> TRAITS
    end
    
    subgraph "FFI Layer"
        CONVERT["AppLayerRegisterParser()"]
        APPPARSER["AppLayerParser struct"]
        SYSCALL["SCAppLayerRegisterParser()"]
        CONVERT --> APPPARSER
        APPPARSER --> SYSCALL
    end
    
    subgraph "C Side"
        REGISTRY["alp_ctx.ctxs[][]"]
        SYSCALL --> REGISTRY
    end
    
    RUSTPARSER --> CONVERT
```

**Sources:** [rust/src/applayer.rs:265-339](), [rust/src/applayer.rs:393-436]()

### Callback Conversion

Rust function pointers convert to C function pointers through FFI:

| Rust Callback | C Equivalent | Purpose |
|---------------|--------------|---------|
| `state_new: StateAllocFn` | `StateAlloc` | Allocate protocol state |
| `state_free: StateFreeFn` | `StateFree` | Free protocol state |
| `parse_ts: ParseFn` | `ParseTS` | Parse to-server data |
| `parse_tc: ParseFn` | `ParseTC` | Parse to-client data |
| `get_tx_count: StateGetTxCntFn` | `StateGetTxCnt` | Get transaction count |
| `get_tx: StateGetTxFn` | `StateGetTx` | Get transaction by ID |
| `tx_free: StateTxFreeFn` | `StateTransactionFree` | Free transaction |
| `tx_get_progress: StateGetProgressFn` | `StateGetProgress` | Get TX progress |

**Sources:** [rust/src/applayer.rs:359-388](), [rust/src/applayer.rs:393-436]()

### Helper Traits

Rust parsers implement traits for common functionality:

```rust
pub trait Transaction {
    fn id(&self) -> u64;
}

pub trait State<Tx: Transaction> {
    fn get_transaction_count(&self) -> usize;
    fn get_transaction_by_index(&self, index: usize) -> Option<&Tx>;
    fn get_transaction_iterator(&self, min_tx_id: u64, state: &mut u64) 
        -> AppLayerGetTxIterTuple;
}

pub trait AppLayerEvent {
    fn from_id(id: u8) -> Option<Self>;
    fn to_cstring(&self) -> &str;
    fn from_string(s: &str) -> Option<Self>;
    fn as_u8(&self) -> u8;
}
```

**Sources:** [rust/src/applayer.rs:569-601](), [rust/src/applayer.rs:489-514]()

---

## Configuration and Enablement

### Protocol Enable/Disable

Parsers can be enabled or disabled via YAML configuration:

```yaml
app-layer:
  protocols:
    http:
      enabled: yes
    smb:
      enabled: no
    dns:
      tcp:
        enabled: yes
      udp:
        enabled: yes
```

The function `SCAppLayerParserConfParserEnabled()` checks configuration before registration.

**Sources:** [src/app-layer-parser.c:345-398]()

### Stream Depth Configuration

Each parser has configurable stream depth (how much data to buffer):

```yaml
app-layer:
  protocols:
    http:
      stream-depth: 0  # unlimited
    tls:
      stream-depth: 16384
```

Set during registration with `alp_ctx.ctxs[alproto][ipproto].stream_depth`.

**Sources:** [src/app-layer-parser.c:272-283]()

---

## Parser Registration Example

### C Parser Registration

Typical C parser registration sequence:

```mermaid
sequenceDiagram
    participant Init as RegisterProtocolParser()
    participant Det as Protocol Detection
    participant Parse as Parser Registration
    participant Callbacks as Callback Registration
    
    Init->>Det: SCAppLayerRegisterProtocolDetection()
    Note over Det: Register ProbeTS/ProbeTC<br/>Set ports from config
    
    Init->>Parse: Fill AppLayerParser struct
    Parse->>Callbacks: AppLayerParserRegisterStateFuncs()
    Parse->>Callbacks: AppLayerParserRegisterParser() TS
    Parse->>Callbacks: AppLayerParserRegisterParser() TC
    Parse->>Callbacks: AppLayerParserRegisterTxFreeFunc()
    Parse->>Callbacks: AppLayerParserRegisterGetTxCnt()
    Parse->>Callbacks: AppLayerParserRegisterGetTx()
    Parse->>Callbacks: Optional callbacks...
    
    Callbacks-->>Init: Parser ready
```

**Sources:** [src/app-layer-register.c:94-183]()

### Rust Parser Registration

Rust parsers follow a similar pattern but use safe Rust wrappers:

```rust
let parser = RustParser {
    name: b"protocol-name\0".as_ptr() as *const c_char,
    default_port: b"1234\0".as_ptr() as *const c_char,
    ipproto: IPPROTO_TCP,
    probe_ts: Some(rs_protocol_probe_ts),
    probe_tc: Some(rs_protocol_probe_tc),
    min_depth: 0,
    max_depth: 64,
    state_new: rs_protocol_state_new,
    state_free: rs_protocol_state_free,
    parse_ts: rs_protocol_parse_ts,
    parse_tc: rs_protocol_parse_tc,
    // ... other fields
};

let alproto = applayer_register_protocol_detection(&parser, 1);
AppLayerRegisterParser(&parser, alproto);
```

**Sources:** [rust/src/applayer.rs:265-339](), [rust/src/applayer.rs:393-451]()

---

## Thread Context Management

### AppLayerParserThreadCtx

Each packet processing thread maintains parser-specific local storage:

```mermaid
graph TB
    TV["ThreadVars"] --> TCTX["AppLayerParserThreadCtx"]
    TCTX --> LS["alproto_local_storage[][]"]
    LS --> HTTP_LOCAL["HTTP local storage"]
    LS --> TLS_LOCAL["TLS local storage"]
    LS --> SMB_LOCAL["SMB local storage"]
```

Local storage allocation:

1. `AppLayerParserThreadCtxAlloc()` creates thread context
2. For each registered parser with `LocalStorageAlloc` callback:
   - Call `LocalStorageAlloc()` 
   - Store pointer in `alproto_local_storage[alproto][ipproto]`
3. Pass to parser via `local_data` parameter in `ParseTS`/`ParseTC`
4. `AppLayerParserThreadCtxFree()` calls `LocalStorageFree()` for each

**Sources:** [src/app-layer-parser.c:297-340](), [src/app-layer-parser.h:102-110]()

---

## Summary

The parser framework provides a standardized interface for protocol parsers with:

- **Unified Registration**: Single API for C and Rust parsers via `AppLayerParser` and `RustParser` structures
- **Protocol Detection**: Probing functions identify protocols on arbitrary ports  
- **Transaction Model**: Parsers create transactions representing protocol units (request/response pairs)
- **State Management**: Per-flow state tracking with automatic cleanup
- **FFI Safety**: Clean C-Rust integration through carefully designed callback interfaces
- **Configuration**: YAML-based enable/disable and per-protocol tuning
- **Thread Isolation**: Per-thread local storage for parser-specific data

All protocol parsers in Suricata, whether written in C or Rust, integrate through this framework, ensuring consistent behavior and interaction with the detection engine, logging system, and other core components.

**Sources:** [src/app-layer-parser.c:1-295](), [src/app-layer-register.c:1-235](), [rust/src/applayer.rs:1-700]()

---

# Page: HTTP, SMTP, and FTP Parsers

# HTTP, SMTP, and FTP Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/http-events.rules](rules/http-events.rules)
- [rules/smtp-events.rules](rules/smtp-events.rules)
- [src/app-layer-ftp.c](src/app-layer-ftp.c)
- [src/app-layer-ftp.h](src/app-layer-ftp.h)
- [src/app-layer-htp.c](src/app-layer-htp.c)
- [src/app-layer-htp.h](src/app-layer-htp.h)
- [src/app-layer-smtp.c](src/app-layer-smtp.c)
- [src/app-layer-smtp.h](src/app-layer-smtp.h)
- [src/output-json-email-common.c](src/output-json-email-common.c)
- [src/output-json-ftp.c](src/output-json-ftp.c)
- [src/output-json-ftp.h](src/output-json-ftp.h)

</details>



This document describes the C-based implementation of HTTP (using libhtp), SMTP, and FTP protocol parsers. These parsers process application-layer data extracted from TCP streams and create transactions for detection and logging. For the general parser framework and registration system, see [Parser Framework and Registration](#5.1). For TLS protocol handling, see [TLS/SSL Protocol Handling](#5.3).

## HTTP Parser Architecture

The HTTP parser integrates libhtp (an external HTTP parsing library) to provide robust HTTP/1.x protocol support. The parser handles request and response parsing, body extraction, file reassembly, and multipart content processing.

### Core State Structure

```mermaid
graph TB
    HtpState["HtpState<br/>Main parser state"]
    HtpState --> connp["htp_connp_t *connp<br/>libhtp connection parser"]
    HtpState --> conn["htp_conn_t *conn<br/>libhtp connection"]
    HtpState --> cfg["HTPCfgRec *cfg<br/>Configuration"]
    HtpState --> flow["Flow *f<br/>Associated flow"]
    HtpState --> flags["flags<br/>HTP_FLAG_STATE_CLOSED_*"]
    
    connp --> txlist["List of htp_tx_t<br/>libhtp transactions"]
    
    txlist --> tx["htp_tx_t<br/>libhtp transaction"]
    tx --> userdata["HtpTxUserData<br/>Suricata extensions"]
    
    userdata --> reqbody["HtpBody request_body<br/>Request body chunks"]
    userdata --> respbody["HtpBody response_body<br/>Response body chunks"]
    userdata --> files_ts["FileContainer files_ts<br/>Uploaded files"]
    userdata --> files_tc["FileContainer files_tc<br/>Downloaded files"]
    userdata --> mime["MimeStateHTTP *mime_state<br/>MIME parser state"]
    userdata --> txdata["AppLayerTxData tx_data<br/>Transaction metadata"]
```

**Sources:** [src/app-layer-htp.h:182-200](), [src/app-layer-htp.h:152-180](), [src/app-layer-htp.h:131-143]()

### HTTP Request and Response Processing

```mermaid
sequenceDiagram
    participant Stream as TCP Stream
    participant Parser as HTPHandleRequestData
    participant libhtp as htp_connp_t
    participant State as HtpState
    participant TX as htp_tx_t
    participant UserData as HtpTxUserData
    
    Stream->>Parser: StreamSlice (request data)
    Parser->>Parser: Setup() on first invocation
    Parser->>State: Lookup HTPCfgRec via IP radix tree
    Parser->>libhtp: htp_connp_request_data()
    libhtp->>TX: Create transaction
    TX->>UserData: Attach HtpTxUserData
    libhtp->>Parser: Invoke callbacks
    Parser->>UserData: Append to request_body
    Parser->>UserData: Extract files_ts
    Parser->>State: HTPHandleError() - check for events
    
    Note over Stream,UserData: Response Direction
    
    Stream->>Parser: StreamSlice (response data)
    Parser->>libhtp: htp_connp_response_data()
    libhtp->>TX: Update existing transaction
    libhtp->>Parser: Invoke callbacks
    Parser->>UserData: Append to response_body
    Parser->>UserData: Extract files_tc
    Parser->>Parser: Check for protocol upgrade (h2c, WebSocket)
    Parser->>State: HTPHandleError() - check for events
```

**Sources:** [src/app-layer-htp.c:793-844](), [src/app-layer-htp.c:859-957]()

### HTTP Configuration System

The HTTP parser supports per-server configuration based on destination IP addresses, using radix trees for efficient lookup.

```mermaid
graph TB
    subgraph "Configuration Tree"
        cfgtree["HTPConfigTree<br/>Global config tree"]
        cfgtree --> ipv4["SCRadix4Tree ipv4<br/>IPv4 lookup"]
        cfgtree --> ipv6["SCRadix6Tree ipv6<br/>IPv6 lookup"]
    end
    
    subgraph "Configuration Records"
        cfglist["HTPCfgRec cfglist<br/>Linked list of configs"]
        cfglist --> cfg1["HTPCfgRec<br/>Default config"]
        cfglist --> cfg2["HTPCfgRec<br/>Server-specific config"]
        
        cfg1 --> htpcfg1["htp_cfg_t *cfg<br/>libhtp config"]
        cfg1 --> request1["HTPCfgDir request<br/>body_limit, inspect_min_size"]
        cfg1 --> response1["HTPCfgDir response<br/>body_limit, inspect_min_size"]
        cfg1 --> personality["personality<br/>IDS, APACHE_2, IIS_*"]
    end
    
    ipv4 -.Lookup.-> cfg2
    ipv6 -.Lookup.-> cfg2
```

**Sources:** [src/app-layer-htp.c:78-90](), [src/app-layer-htp.h:95-120](), [src/app-layer-htp.c:720-781]()

### HTTP Body Processing

```mermaid
graph TB
    subgraph "HtpBody Structure"
        body["HtpBody"]
        body --> first["HtpBodyChunk *first<br/>First chunk"]
        body --> last["HtpBodyChunk *last<br/>Last chunk"]
        body --> sb["StreamingBuffer *sb<br/>Buffer backend"]
        body --> content_len["content_len_so_far<br/>Bytes seen"]
        body --> parsed["body_parsed<br/>Parser offset"]
        body --> inspected["body_inspected<br/>Inspection offset"]
    end
    
    subgraph "Chunk List"
        chunk1["HtpBodyChunk"]
        chunk2["HtpBodyChunk"]
        chunk3["HtpBodyChunk"]
        chunk1 --> chunk2
        chunk2 --> chunk3
        
        chunk1 --> sbseg1["StreamingBufferSegment<br/>Offset + Length"]
    end
    
    first --> chunk1
    last --> chunk3
    
    subgraph "Callbacks"
        cb1["HTPCallbackRequestBodyData"]
        cb2["HTPCallbackResponseBodyData"]
    end
    
    cb1 -.Append.-> body
    cb2 -.Append.-> body
```

Body data is stored in `HtpBody` structures attached to each transaction. The parser uses callbacks from libhtp to receive body data incrementally and stores it in a linked list of chunks backed by `StreamingBuffer`.

**Sources:** [src/app-layer-htp.h:122-143](), [src/app-layer-htp-body.c]() (referenced but not provided)

### HTTP Events and Decoder Events

The HTTP parser generates decoder events for various protocol anomalies and errors detected by libhtp:

| Event Category | Examples |
|---------------|----------|
| **Field Errors** | `REQUEST_FIELD_MISSING_COLON`, `RESPONSE_FIELD_MISSING_COLON`, `REQUEST_FIELD_TOO_LONG` |
| **Chunk Encoding** | `INVALID_REQUEST_CHUNK_LEN`, `INVALID_RESPONSE_CHUNK_LEN` |
| **Transfer Encoding** | `INVALID_TRANSFER_ENCODING_VALUE_IN_REQUEST`, `INVALID_TRANSFER_ENCODING_VALUE_IN_RESPONSE` |
| **Content Length** | `INVALID_CONTENT_LENGTH_FIELD_IN_REQUEST`, `DUPLICATE_CONTENT_LENGTH_FIELD_IN_REQUEST` |
| **Host Header** | `MISSING_HOST_HEADER`, `HOST_HEADER_AMBIGUOUS`, `REQUEST_HEADER_HOST_INVALID` |
| **Request Line** | `REQUEST_LINE_INVALID`, `REQUEST_LINE_INCOMPLETE`, `REQUEST_LINE_LEADING_WHITESPACE` |
| **Compression** | `GZIP_DECOMPRESSION_FAILED`, `COMPRESSION_BOMB`, `LZMA_MEMLIMIT_REACHED` |
| **Multipart** | `MULTIPART_GENERIC_ERROR`, `MULTIPART_NO_FILEDATA`, `MULTIPART_INVALID_HEADER` |

**Sources:** [src/app-layer-htp.c:105-219](), [rules/http-events.rules:1-101]()

### HTTP Transaction Lifecycle

```mermaid
stateDiagram-v2
    [*] --> NOT_STARTED: htp_tx_t created
    NOT_STARTED --> LINE: Request line parsed
    LINE --> HEADERS: Headers parsed
    HEADERS --> BODY: Body data received
    BODY --> TRAILER: Trailers received
    TRAILER --> COMPLETE: Request complete
    
    COMPLETE --> RESP_NOT_STARTED: Start response
    RESP_NOT_STARTED --> RESP_LINE: Response line parsed
    RESP_LINE --> RESP_HEADERS: Headers parsed
    RESP_HEADERS --> RESP_BODY: Body data received
    RESP_BODY --> RESP_TRAILER: Trailers received
    RESP_TRAILER --> RESP_COMPLETE: Response complete
    
    RESP_COMPLETE --> [*]: Transaction logged/freed
    
    note right of LINE: HTP_REQUEST_PROGRESS_LINE
    note right of HEADERS: HTP_REQUEST_PROGRESS_HEADERS
    note right of BODY: HTP_REQUEST_PROGRESS_BODY
    note right of COMPLETE: HTP_REQUEST_PROGRESS_COMPLETE
```

**Sources:** [src/app-layer-htp.c:255-331]()

## SMTP Parser Architecture

The SMTP parser handles both command/response parsing and MIME message decoding for email content inspection and file extraction.

### SMTP State Structure

```mermaid
graph TB
    SMTPState["SMTPState<br/>Main parser state"]
    SMTPState --> curr_tx["SMTPTransaction *curr_tx<br/>Current transaction"]
    SMTPState --> tx_list["TAILQ tx_list<br/>Transaction list"]
    SMTPState --> parser_state["parser_state<br/>Command/data mode flags"]
    SMTPState --> current_command["current_command<br/>Last command seen"]
    SMTPState --> cmds["uint8_t *cmds<br/>Command buffer"]
    SMTPState --> helo["helo/helo_len<br/>HELO/EHLO data"]
    SMTPState --> bdat["bdat_chunk_len/idx<br/>BDAT state"]
    
    tx_list --> tx1["SMTPTransaction"]
    tx_list --> tx2["SMTPTransaction"]
    
    tx1 --> mail_from["mail_from<br/>MAIL FROM address"]
    tx1 --> rcpt_to["rcpt_to_list<br/>RCPT TO addresses"]
    tx1 --> mime_state["MimeStateSMTP *<br/>MIME parser"]
    tx1 --> files["FileContainer files_ts<br/>Extracted files"]
    tx1 --> done["done flag<br/>Transaction complete"]
    tx1 --> txdata["AppLayerTxData tx_data"]
```

**Sources:** [src/app-layer-smtp.h:117-157](), [src/app-layer-smtp.h:73-97]()

### SMTP Command and Response Processing

```mermaid
sequenceDiagram
    participant Stream as TCP Stream
    participant Parser as SMTPParseRequest
    participant State as SMTPState
    participant MPM as Multi-Pattern Matcher
    participant TX as SMTPTransaction
    
    Stream->>Parser: StreamSlice (command line)
    Parser->>Parser: SMTPGetLine() - extract line
    Parser->>MPM: Search for command
    MPM-->>Parser: Command matched
    Parser->>TX: Create SMTPTransaction
    Parser->>State: SMTPInsertCommandIntoCommandBuffer()
    
    alt DATA command
        Parser->>State: Set SMTP_PARSER_STATE_COMMAND_DATA_MODE
        Parser->>TX: Allocate mime_state
        Note over Parser,TX: Subsequent lines are email content
    else BDAT command
        Parser->>State: Set bdat_chunk_len from command
        Parser->>State: Set SMTP_PARSER_STATE_COMMAND_DATA_MODE
    else STARTTLS command
        Parser->>State: Mark for TLS upgrade
    else PORT/PASV commands
        Parser->>State: Store for expectation
    end
    
    Note over Stream,TX: Response Direction
    
    Stream->>Parser: StreamSlice (response line)
    Parser->>State: Match response with command buffer
    Parser->>TX: Add response to transaction
    Parser->>TX: Set done flag
```

**Sources:** [src/app-layer-smtp.c:412-561](), [src/app-layer-smtp.c:617-738]()

### SMTP MIME Processing

The SMTP parser integrates with a Rust-based MIME parser to decode email messages, extract attachments, and generate metadata.

```mermaid
graph TB
    subgraph "SMTP Transaction"
        tx["SMTPTransaction"]
        tx --> mime["MimeStateSMTP *mime_state"]
    end
    
    subgraph "MIME Parser (Rust)"
        mime --> parser["MIME Parser"]
        parser --> headers["Email Headers<br/>From, To, Subject, etc"]
        parser --> body["Body Parts"]
        parser --> attachments["Attachments"]
    end
    
    subgraph "Processing Flow"
        line["Email Line Data"]
        line --> parse["SCSmtpMimeParseLine()"]
        parse --> events["MIME Events"]
        parse --> fileopen["MimeSmtpFileOpen"]
        parse --> filechunk["MimeSmtpFileChunk"]
        parse --> fileclose["MimeSmtpFileClose"]
    end
    
    fileopen --> container["FileContainer files_ts"]
    filechunk --> container
    
    events --> decoder["Decoder Events<br/>MIME_INVALID_BASE64<br/>MIME_LONG_LINE<br/>etc"]
```

**Sources:** [src/app-layer-smtp.c:728-832](), [src/app-layer-smtp.c:685-715]()

### SMTP Configuration

The SMTP parser is configured via `suricata.yaml` under `app-layer.protocols.smtp`:

| Configuration Option | Default | Purpose |
|---------------------|---------|---------|
| `decode-mime` | true | Enable MIME decoding |
| `decode-base64` | true | Decode base64 attachments |
| `decode-quoted-printable` | true | Decode QP encoding |
| `header-value-depth` | unlimited | Max header value bytes |
| `extract-urls` | false | Extract URLs from email |
| `content-limit` | 100000 | Max body bytes to inspect |
| `content-inspect-min-size` | 32768 | Min inspection window |
| `content-inspect-window` | 4096 | Inspection window size |
| `raw-extraction` | false | Extract raw email data |

**Sources:** [src/app-layer-smtp.c:312-464]()

### SMTP Decoder Events

```mermaid
graph LR
    subgraph "Command/Response Events"
        e1["INVALID_REPLY"]
        e2["UNABLE_TO_MATCH_REPLY_WITH_REQUEST"]
        e3["MAX_COMMAND_LINE_LEN_EXCEEDED"]
        e4["MAX_REPLY_LINE_LEN_EXCEEDED"]
        e5["INVALID_PIPELINED_SEQUENCE"]
        e6["BDAT_CHUNK_LEN_EXCEEDED"]
        e7["NO_SERVER_WELCOME_MESSAGE"]
    end
    
    subgraph "MIME Events"
        m1["MIME_PARSE_FAILED"]
        m2["MIME_INVALID_BASE64"]
        m3["MIME_INVALID_QP"]
        m4["MIME_LONG_LINE"]
        m5["MIME_LONG_HEADER_NAME"]
        m6["MIME_LONG_HEADER_VALUE"]
        m7["MIME_BOUNDARY_TOO_LONG"]
        m8["MIME_LONG_FILENAME"]
    end
    
    subgraph "Content Events"
        c1["DUPLICATE_FIELDS"]
        c2["UNPARSABLE_CONTENT"]
        c3["TRUNCATED_LINE"]
    end
```

**Sources:** [src/app-layer-smtp.c:122-150](), [rules/smtp-events.rules:1-35]()

## FTP Parser Architecture

The FTP parser handles FTP control channel commands and responses, and creates expectations for FTP data channel connections.

### FTP State Structure

```mermaid
graph TB
    FtpState["FtpState<br/>Control channel state"]
    FtpState --> curr_tx["FTPTransaction *curr_tx"]
    FtpState --> tx_list["TAILQ tx_list"]
    FtpState --> command["FtpRequestCommand command<br/>Last command"]
    FtpState --> port_line["port_line<br/>PORT/EPRT data"]
    FtpState --> dyn_port["dyn_port<br/>Negotiated data port"]
    FtpState --> active["active<br/>Active vs passive mode"]
    
    tx_list --> tx["FTPTransaction"]
    
    tx --> request["request<br/>Command line"]
    tx --> cmd_desc["FtpCommandInfo<br/>command_code, command_index"]
    tx --> response_list["TAILQ response_list<br/>Multiple responses"]
    tx --> dyn_port_tx["dyn_port<br/>Port for this tx"]
    tx --> active_tx["active<br/>Mode for this tx"]
    tx --> done["done<br/>Reply received"]
    tx --> txdata["AppLayerTxData tx_data"]
    
    response_list --> wrapper["FTPResponseWrapper"]
    wrapper --> response["FTPResponseLine<br/>code, length, response text"]
```

**Sources:** [src/app-layer-ftp.h:87-107](), [src/app-layer-ftp.h:61-85]()

### FTP Command Processing and Dynamic Port Handling

```mermaid
sequenceDiagram
    participant Client as FTP Client
    participant Parser as FTPParseRequest
    participant State as FtpState
    participant TX as FTPTransaction
    participant Expect as Expectation System
    
    Client->>Parser: PORT 192,168,1,10,19,136
    Parser->>Parser: FTPParseRequestCommand() via MPM
    Parser->>TX: Create FTPTransaction
    Parser->>State: Store port_line
    Parser->>State: command = FTP_COMMAND_PORT
    
    Note over Client,Expect: Server responds to PORT
    
    Client->>Parser: 200 PORT command successful
    Parser->>State: SCFTPParsePort(port_line)
    State-->>Parser: dyn_port = 5000
    Parser->>State: active = true
    Parser->>TX: Set dyn_port, active
    
    Note over Client,Expect: Client issues RETR/STOR
    
    Client->>Parser: RETR file.txt
    Parser->>TX: Create new FTPTransaction
    Parser->>Parser: Extract filename
    Parser->>Expect: AppLayerExpectationCreate()
    Note right of Expect: direction = STREAM_TOCLIENT<br/>port = 5000<br/>proto = ALPROTO_FTPDATA<br/>data = FtpTransferCmd
    Parser->>State: Reset dyn_port, active
    
    Note over Client,Expect: Data connection established<br/>matched by expectation system
```

The FTP parser handles four types of port negotiation commands:

| Command | Version | Mode | Parsing Function |
|---------|---------|------|------------------|
| `PORT` | IPv4 | Active | `SCFTPParsePort()` |
| `EPRT` | IPv4/IPv6 | Active | `SCFTPParsePortEprt()` |
| `PASV` | IPv4 | Passive | `SCFTPParsePortPasv()` |
| `EPSV` | IPv4/IPv6 | Passive | `SCFTPParsePortEpsv()` |

**Sources:** [src/app-layer-ftp.c:412-561](), [src/app-layer-ftp.c:617-738]()

### FTP Expectation System

```mermaid
graph TB
    subgraph "Control Channel"
        ctrl_flow["FTP Control Flow<br/>Port 21"]
        ctrl_state["FtpState"]
        ctrl_tx["FTPTransaction<br/>RETR/STOR command"]
    end
    
    subgraph "Expectation Creation"
        expect["AppLayerExpectationCreate()"]
        expect_data["FtpTransferCmd<br/>file_name<br/>cmd (RETR/STOR)<br/>direction<br/>flow_id"]
    end
    
    subgraph "Data Channel"
        data_flow["FTP Data Flow<br/>Dynamic port"]
        data_state["FtpDataState"]
        data_state --> input["input buffer"]
        data_state --> file_name["file_name"]
        data_state --> files["FileContainer *files"]
        data_state --> direction["direction"]
    end
    
    ctrl_tx --> expect
    expect --> expect_data
    
    expect_data -.Matched on<br/>new connection.-> data_flow
    data_flow --> data_state
    expect_data -.Provides.-> data_state
```

When the FTP parser encounters `RETR` or `STOR` commands after port negotiation, it creates an expectation in the expectation system. When a new TCP connection is established to the negotiated port, the expectation matches and the connection is automatically assigned the `ALPROTO_FTPDATA` protocol with the associated `FtpTransferCmd` data containing the filename and transfer direction.

**Sources:** [src/app-layer-ftp.c:479-551](), [src/app-layer-ftp.h:109-122]()

### FTP Memory Management

The FTP parser implements custom memory allocation functions with memory cap tracking:

```mermaid
graph TB
    subgraph "Memory Tracking"
        memuse["SC_ATOMIC ftp_memuse<br/>Current usage"]
        memcap["SC_ATOMIC ftp_memcap<br/>Cap exceeded count"]
        config["ftp_config_memcap<br/>Maximum allowed"]
    end
    
    subgraph "Allocation Functions"
        calloc["FTPCalloc()"]
        realloc["FTPRealloc()"]
        free["FTPFree()"]
    end
    
    calloc --> check["FTPCheckMemcap()"]
    realloc --> check
    
    check --> memuse
    check --> config
    
    calloc -.Increment.-> memuse
    realloc -.Update.-> memuse
    free -.Decrement.-> memuse
    
    check -.Failure.-> memcap
```

**Sources:** [src/app-layer-ftp.c:61-160](), [src/app-layer-ftp.c:221-260]()

## Common Patterns Across HTTP, SMTP, and FTP

### Transaction-Based Processing Model

All three parsers use a transaction-based model where each logical protocol exchange (HTTP request/response, SMTP mail, FTP command/response) is represented by a transaction object:

| Protocol | Transaction Type | Created On | Completed On |
|----------|-----------------|------------|--------------|
| HTTP | `htp_tx_t` + `HtpTxUserData` | Request line parsed | Response complete |
| SMTP | `SMTPTransaction` | Command parsed | Data complete (DATA) or reply received |
| FTP | `FTPTransaction` | Command parsed | Reply received |

Each transaction contains:
- `AppLayerTxData tx_data` - Common metadata (events, detect state, file flags)
- Transaction-specific data (commands, responses, bodies)
- File extraction containers
- Protocol-specific state

**Sources:** [src/app-layer-htp.h:152-180](), [src/app-layer-smtp.h:73-97](), [src/app-layer-ftp.h:61-85]()

### File Extraction Pattern

```mermaid
graph TB
    subgraph "Common Pattern"
        tx["Transaction"]
        tx --> container["FileContainer"]
        container --> file1["File"]
        container --> file2["File"]
        
        file1 --> chunks["Chunk storage"]
        file1 --> metadata["name, size, state"]
        file1 --> inspect["content_inspected<br/>content_stored"]
    end
    
    subgraph "HTTP"
        http_tx["HtpTxUserData"]
        http_tx --> files_ts["files_ts<br/>Request uploads"]
        http_tx --> files_tc["files_tc<br/>Response downloads"]
        http_tx --> mime_http["MimeStateHTTP<br/>Multipart parsing"]
    end
    
    subgraph "SMTP"
        smtp_tx["SMTPTransaction"]
        smtp_tx --> files_smtp["files_ts<br/>Email attachments"]
        smtp_tx --> mime_smtp["MimeStateSMTP<br/>MIME parsing"]
    end
    
    subgraph "FTP Data"
        ftp_data["FtpDataState"]
        ftp_data --> files_ftp["files<br/>File transfer"]
        ftp_data --> fname["file_name<br/>From control channel"]
    end
```

All three parsers support file extraction through the common `FileContainer` API. Files are tracked per transaction and can be stored to disk, logged, or inspected by the detection engine.

**Sources:** [src/app-layer-htp.h:175-179](), [src/app-layer-smtp.h:94](), [src/app-layer-ftp.h:113]()

### Line-Based Parsing

SMTP and FTP both use similar line-based parsing with truncation handling:

```mermaid
graph LR
    subgraph "Common Pattern"
        input["Input buffer"]
        getline["GetLine function"]
        line["Line structure<br/>buf, len, delim_len"]
        truncate["truncated flag"]
        lf["Line feed found"]
    end
    
    input --> getline
    getline --> lf
    lf -->|Yes| line
    lf -->|No, len >= limit| truncate
    truncate --> line
    
    subgraph "SMTP Implementation"
        smtp_in["SMTPInput"]
        smtp_line["SMTPLine"]
        smtp_get["SMTPGetLine()"]
        smtp_limit["SMTP_LINE_BUFFER_LIMIT = 4096"]
    end
    
    subgraph "FTP Implementation"
        ftp_in["FtpInput"]
        ftp_line["FtpLineState"]
        ftp_get["FTPGetLineForDirection()"]
        ftp_limit["ftp_max_line_len = 4096"]
    end
```

Both parsers:
1. Search for line feed (0x0A) in input buffer
2. If found, extract line (optionally removing CRLF)
3. If not found and buffer exceeds limit, truncate and set flag
4. Return `APP_LAYER_INCOMPLETE` if more data needed
5. Generate decoder events for truncated lines

**Sources:** [src/app-layer-smtp.c:537-622](), [src/app-layer-ftp.c:269-323]()

### Configuration and Memory Management

All three parsers support YAML configuration:

| Parser | Config Section | Key Options |
|--------|---------------|-------------|
| HTTP | `app-layer.protocols.http.libhtp` | `personality`, `request-body-limit`, `response-body-limit`, `randomize` |
| SMTP | `app-layer.protocols.smtp` | `decode-mime`, `content-limit`, `raw-extraction`, `max-tx` |
| FTP | `app-layer.protocols.ftp` | `memcap`, `max-tx`, `max-line-len` |

The parsers track memory usage and enforce limits:
- HTTP: Uses `HTPMalloc`/`HTPFree` wrappers
- SMTP: Uses `StreamingBuffer` with configurable size
- FTP: Uses `FTPCalloc`/`FTPFree` with atomic counters

**Sources:** [src/app-layer-htp.c:78-90](), [src/app-layer-smtp.c:293-300](), [src/app-layer-ftp.c:52-113]()

### Decoder Events Integration

All parsers generate decoder events using the common `AppLayerDecoderEvents` system:

```mermaid
graph TB
    parser["Parser detects anomaly"]
    parser --> setevent["SCAppLayerDecoderEventsSetEventRaw()"]
    setevent --> txdata["AppLayerTxData.events"]
    txdata --> detect["Detection Engine"]
    txdata --> log["Output/Logging"]
    
    detect --> rules["app-layer-event:<br/>http.*<br/>smtp.*<br/>ftp.*"]
```

Events are stored per-transaction and can be matched by detection rules (e.g., `app-layer-event:http.invalid_request_chunk_len`) and logged in EVE JSON output.

**Sources:** [src/app-layer-htp.c:424-452](), [src/app-layer-smtp.c:467-477](), [src/app-layer-ftp.c:466-467]()

---

# Page: TLS/SSL Protocol Handling

# TLS/SSL Protocol Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/userguide/file-extraction/file-extraction.rst](doc/userguide/file-extraction/file-extraction.rst)
- [doc/userguide/rules/dataset-examples/detect-unique-tlds.png](doc/userguide/rules/dataset-examples/detect-unique-tlds.png)
- [doc/userguide/rules/datasets.rst](doc/userguide/rules/datasets.rst)
- [doc/userguide/rules/differences-from-snort.rst](doc/userguide/rules/differences-from-snort.rst)
- [doc/userguide/rules/file-keywords.rst](doc/userguide/rules/file-keywords.rst)
- [doc/userguide/rules/http-keywords.rst](doc/userguide/rules/http-keywords.rst)
- [doc/userguide/rules/http2-keywords.rst](doc/userguide/rules/http2-keywords.rst)
- [doc/userguide/rules/ike-keywords.rst](doc/userguide/rules/ike-keywords.rst)
- [doc/userguide/rules/ipaddr.rst](doc/userguide/rules/ipaddr.rst)
- [doc/userguide/rules/mqtt-keywords.rst](doc/userguide/rules/mqtt-keywords.rst)
- [doc/userguide/rules/payload-keywords.rst](doc/userguide/rules/payload-keywords.rst)
- [doc/userguide/rules/tls-keywords.rst](doc/userguide/rules/tls-keywords.rst)
- [rules/http-events.rules](rules/http-events.rules)
- [rules/smtp-events.rules](rules/smtp-events.rules)
- [src/app-layer-ftp.c](src/app-layer-ftp.c)
- [src/app-layer-ftp.h](src/app-layer-ftp.h)
- [src/app-layer-htp.c](src/app-layer-htp.c)
- [src/app-layer-htp.h](src/app-layer-htp.h)
- [src/app-layer-smtp.c](src/app-layer-smtp.c)
- [src/app-layer-smtp.h](src/app-layer-smtp.h)
- [src/detect-ssl-version.c](src/detect-ssl-version.c)
- [src/detect-ssl-version.h](src/detect-ssl-version.h)
- [src/output-json-email-common.c](src/output-json-email-common.c)
- [src/output-json-ftp.c](src/output-json-ftp.c)
- [src/output-json-ftp.h](src/output-json-ftp.h)
- [src/tests/detect-ssl-version.c](src/tests/detect-ssl-version.c)

</details>



## Purpose and Scope

This document covers Suricata's TLS/SSL protocol handling capabilities, including parsing of TLS handshakes, certificate extraction and validation, protocol fingerprinting (JA3/JA4), and security event detection. The TLS parser handles SSL/TLS versions 2.0 through 1.3, including various draft implementations.

The TLS parser operates as a standalone protocol parser but also handles protocol upgrades from cleartext protocols like HTTP (via `CONNECT`), SMTP (via `STARTTLS`), and FTP (via `AUTH TLS`).

For general application layer parsing framework information, see page 5.1. For HTTP-specific parsing, see page 5.2. For SMTP parsing, see page 5.2.

## TLS/SSL Parser Architecture

The TLS/SSL parser is implemented as a hybrid C/Rust system with the main parsing logic in C and certificate processing, fingerprinting, and version handling in Rust.

```mermaid
graph TB
    subgraph "TLS Parser Core"
        SSL_PARSER["SSLParseRecord()<br/>src/app-layer-ssl.c"]
        SSL_STATE["SSLState<br/>Per-flow state"]
        SSL_CONNP["SSLStateConnp<br/>Per-direction state"]
    end
    
    subgraph "Handshake Processing"
        HS_CLIENT["SSLv3ParseClientHello()"]
        HS_SERVER["SSLv3ParseServerHello()"]
        HS_CERT["TlsDecodeHSCertificates()"]
        HS_PARAMS["HandshakeParams<br/>rust/src/handshake.rs"]
    end
    
    subgraph "Certificate Analysis"
        X509_DECODE["SCX509Decode()<br/>rust/src/x509/mod.rs"]
        CERT_EXTRACT["Certificate field extraction"]
        CERT_CHAIN["SSLCertsChain"]
    end
    
    subgraph "Fingerprinting"
        JA3_GEN["JA3 generation<br/>util-ja3.c"]
        JA4_GEN["JA4::try_new()<br/>rust/src/ja4.rs"]
        FINGERPRINTS["ja3_hash, ja4_hash"]
    end
    
    SSL_PARSER --> SSL_STATE
    SSL_STATE --> SSL_CONNP
    SSL_PARSER --> HS_CLIENT
    SSL_PARSER --> HS_SERVER
    HS_CLIENT --> HS_PARAMS
    HS_SERVER --> HS_PARAMS
    HS_CERT --> X509_DECODE
    X509_DECODE --> CERT_EXTRACT
    CERT_EXTRACT --> CERT_CHAIN
    HS_PARAMS --> JA3_GEN
    HS_PARAMS --> JA4_GEN
    JA3_GEN --> FINGERPRINTS
    JA4_GEN --> FINGERPRINTS
```

Sources: [src/app-layer-ssl.c:1-3500](), [src/app-layer-ssl.h:227-250](), [rust/src/handshake.rs:29-38](), [rust/src/x509/mod.rs:49](), [rust/src/ja4.rs:40-42]()

## Core Data Structures

The TLS parser maintains state using several key structures that track connection state, certificates, and handshake parameters.

```mermaid
graph TB
    subgraph "Main State Structure"
        SSLSTATE["SSLState"]
        TX_DATA["tx_data: AppLayerTxData"]
        STATE_DATA["state_data: AppLayerStateData"]
        FLAGS["flags: uint32_t"]
        EVENTS["events: uint16_t"]
    end
    
    subgraph "Per-Direction State"
        CLIENT_CONNP["client_connp: SSLStateConnp"]
        SERVER_CONNP["server_connp: SSLStateConnp"]
        CURR_CONNP["curr_connp: SSLStateConnp*"]
    end
    
    subgraph "SSLStateConnp Fields"
        VERSION["version: uint16_t"]
        CONTENT_TYPE["content_type: uint8_t"]
        HANDSHAKE_TYPE["handshake_type: uint8_t"]
        RECORD_LENGTH["record_length: uint32_t"]
        SNI["sni: char*"]
        SESSION_ID["session_id: char*"]
        JA3_STR["ja3_str: JA3Buffer*"]
        JA3_HASH["ja3_hash: char*"]
        HS_PARAMS["hs: HandshakeParams*"]
    end
    
    subgraph "Certificate Chain"
        CERT_SUBJECT["cert0_subject: char*"]
        CERT_ISSUER["cert0_issuerdn: char*"]
        CERT_SERIAL["cert0_serial: char*"]
        CERT_FINGERPRINT["cert0_fingerprint: char*"]
        CERT_SANS["cert0_sans: char**"]
        CERTS_CHAIN["certs: TAILQ SSLCertsChain"]
    end
    
    SSLSTATE --> TX_DATA
    SSLSTATE --> STATE_DATA
    SSLSTATE --> FLAGS
    SSLSTATE --> EVENTS
    SSLSTATE --> CLIENT_CONNP
    SSLSTATE --> SERVER_CONNP
    SSLSTATE --> CURR_CONNP
    
    CLIENT_CONNP --> VERSION
    CLIENT_CONNP --> CONTENT_TYPE
    CLIENT_CONNP --> HANDSHAKE_TYPE
    CLIENT_CONNP --> SNI
    CLIENT_CONNP --> JA3_STR
    CLIENT_CONNP --> JA3_HASH
    CLIENT_CONNP --> HS_PARAMS
    
    SERVER_CONNP --> CERT_SUBJECT
    SERVER_CONNP --> CERT_ISSUER
    SERVER_CONNP --> CERT_SERIAL
    SERVER_CONNP --> CERT_FINGERPRINT
    SERVER_CONNP --> CERT_SANS
    SERVER_CONNP --> CERTS_CHAIN
```

Sources: [src/app-layer-ssl.h:227-250](), [src/app-layer-ssl.h:167-220](), [src/app-layer-ssl.h:161-165]()

## TLS Record and Handshake Processing

The parser processes TLS records through a multi-stage pipeline that handles different record types and maintains connection state.

### Record Processing Flow

```mermaid
graph TD
    START["TCP Data Input"]
    PARSE_RECORD["SSLParseRecord()"]
    CHECK_VERSION["Check TLS version"]
    DECRYPT_CHECK["Check if encrypted"]
    
    subgraph "Record Type Processing"
        HANDSHAKE["SSLV3_HANDSHAKE_PROTOCOL<br/>SSLv3ParseHandshakeRecord()"]
        ALERT["SSLV3_ALERT_PROTOCOL<br/>SSLv3ParseAlertRecord()"]
        CHANGE_CIPHER["SSLV3_CHANGE_CIPHER_SPEC<br/>Update encryption state"]
        HEARTBEAT["SSLV3_HEARTBEAT_PROTOCOL<br/>SSLv3ParseHeartBeatRecord()"]
        APPLICATION["SSLV3_APPLICATION_PROTOCOL<br/>Skip encrypted data"]
    end
    
    subgraph "Handshake Message Types"
        CLIENT_HELLO["SSLV3_HS_CLIENT_HELLO<br/>SSLv3ParseClientHello()"]
        SERVER_HELLO["SSLV3_HS_SERVER_HELLO<br/>SSLv3ParseServerHello()"]
        CERTIFICATE["SSLV3_HS_CERTIFICATE<br/>TlsDecodeHSCertificates()"]
        SERVER_DONE["SSLV3_HS_SERVER_HELLO_DONE"]
        FINISHED["SSLV3_HS_FINISHED"]
    end
    
    START --> PARSE_RECORD
    PARSE_RECORD --> CHECK_VERSION
    CHECK_VERSION --> DECRYPT_CHECK
    DECRYPT_CHECK --> HANDSHAKE
    DECRYPT_CHECK --> ALERT
    DECRYPT_CHECK --> CHANGE_CIPHER
    DECRYPT_CHECK --> HEARTBEAT
    DECRYPT_CHECK --> APPLICATION
    
    HANDSHAKE --> CLIENT_HELLO
    HANDSHAKE --> SERVER_HELLO
    HANDSHAKE --> CERTIFICATE
    HANDSHAKE --> SERVER_DONE
    HANDSHAKE --> FINISHED
```

Sources: [src/app-layer-ssl.c:2500-2700](), [src/app-layer-ssl.c:2800-3000](), [src/app-layer-ssl.c:219-233]()

### TLS State Machine

The parser maintains separate state machines for client and server directions:

| Client State | Server State | Description |
|-------------|--------------|-------------|
| `TLS_STATE_CLIENT_IN_PROGRESS` | `TLS_STATE_SERVER_IN_PROGRESS` | Initial handshake state |
| `TLS_STATE_CLIENT_HELLO_DONE` | `TLS_STATE_SERVER_HELLO` | Hello messages processed |
| `TLS_STATE_CLIENT_CERT_DONE` | `TLS_STATE_SERVER_CERT_DONE` | Certificate processed |
| `TLS_STATE_CLIENT_HANDSHAKE_DONE` | `TLS_STATE_SERVER_HANDSHAKE_DONE` | Handshake completed |
| `TLS_STATE_CLIENT_FINISHED` | `TLS_STATE_SERVER_FINISHED` | Connection established |

Sources: [src/app-layer-ssl.c:47-97](), [src/app-layer-ssl.h:77-92]()

## Certificate Analysis and X.509 Processing

Certificate processing is handled through Rust code that parses X.509 certificates and extracts relevant fields for security analysis.

```mermaid
graph LR
    subgraph "Certificate Processing Pipeline"
        CERT_DATA["Certificate bytes<br/>from TLS handshake"]
        X509_DECODE["SCX509Decode()<br/>rust/src/x509/mod.rs"]
        X509_STRUCT["X509Certificate<br/>parsed structure"]
    end
    
    subgraph "Field Extraction"
        GET_SUBJECT["SCX509GetSubject()"]
        GET_ISSUER["SCX509GetIssuer()"]
        GET_SERIAL["SCX509GetSerial()"]
        GET_VALIDITY["SCX509GetValidity()"]
        GET_SANS["SCX509GetSubjectAltNameAt()"]
    end
    
    subgraph "Certificate Chain Storage"
        CERT_CHAIN["SSLCertsChain<br/>TAILQ linked list"]
        CERT_BUFFER["certs_buffer<br/>Raw certificate data"]
        FINGERPRINT["cert0_fingerprint<br/>SHA1 hash"]
    end
    
    subgraph "Error Handling"
        DECODE_ERRORS["X509DecodeError enum"]
        TLS_EVENTS["TLS_DECODER_EVENT_*<br/>Certificate validation events"]
    end
    
    CERT_DATA --> X509_DECODE
    X509_DECODE --> X509_STRUCT
    X509_DECODE --> DECODE_ERRORS
    
    X509_STRUCT --> GET_SUBJECT
    X509_STRUCT --> GET_ISSUER
    X509_STRUCT --> GET_SERIAL
    X509_STRUCT --> GET_VALIDITY
    X509_STRUCT --> GET_SANS
    
    GET_SUBJECT --> CERT_CHAIN
    GET_ISSUER --> CERT_CHAIN
    GET_SERIAL --> CERT_CHAIN
    CERT_DATA --> CERT_BUFFER
    CERT_DATA --> FINGERPRINT
    
    DECODE_ERRORS --> TLS_EVENTS
```

### Certificate Validation Events

The parser generates specific events for certificate validation errors:

| Event | Description |
|-------|-------------|
| `TLS_DECODER_EVENT_INVALID_CERTIFICATE` | General certificate parsing error |
| `TLS_DECODER_EVENT_CERTIFICATE_INVALID_LENGTH` | Invalid certificate length |
| `TLS_DECODER_EVENT_CERTIFICATE_INVALID_VERSION` | Unsupported certificate version |
| `TLS_DECODER_EVENT_CERTIFICATE_INVALID_SERIAL` | Invalid serial number format |
| `TLS_DECODER_EVENT_CERTIFICATE_INVALID_SUBJECT` | Subject field parsing error |
| `TLS_DECODER_EVENT_CERTIFICATE_INVALID_ISSUER` | Issuer field parsing error |
| `TLS_DECODER_EVENT_CERTIFICATE_INVALID_VALIDITY` | Date/time validity error |

Sources: [rust/src/x509/mod.rs:64-199](), [src/app-layer-ssl.c:394-435](), [src/app-layer-ssl.h:61-75]()

## Protocol Fingerprinting

Suricata supports both JA3 and JA4 fingerprinting for TLS client identification and behavior analysis.

### JA3 Fingerprinting

JA3 creates a fingerprint from the Client Hello message by concatenating specific fields:

```mermaid
graph LR
    subgraph "JA3 Components"
        VERSION["TLS Version"]
        CIPHERS["Cipher Suites<br/>(comma-separated)"]
        EXTENSIONS["Extensions<br/>(comma-separated)"]
        CURVES["Elliptic Curves<br/>(comma-separated)"]
        POINT_FORMATS["EC Point Formats<br/>(comma-separated)"]
    end
    
    subgraph "JA3 Processing"
        CONCAT["Concatenate with commas<br/>VERSION,CIPHERS,EXTENSIONS,CURVES,POINT_FORMATS"]
        MD5_HASH["MD5 hash"]
        JA3_RESULT["JA3 fingerprint<br/>(32-character hex string)"]
    end
    
    VERSION --> CONCAT
    CIPHERS --> CONCAT
    EXTENSIONS --> CONCAT
    CURVES --> CONCAT
    POINT_FORMATS --> CONCAT
    
    CONCAT --> MD5_HASH
    MD5_HASH --> JA3_RESULT
```

### JA4 Fingerprinting

JA4 provides a more structured and comprehensive fingerprinting approach:

```mermaid
graph TB
    subgraph "JA4 Structure: JA4_a_JA4_b_JA4_c"
        JA4_A["JA4_a: Basic parameters<br/>Protocol+Version+SNI+CipherCount+ExtCount+ALPN"]
        JA4_B["JA4_b: Sorted cipher suites<br/>SHA256 hash (first 12 chars)"]
        JA4_C["JA4_c: Extensions + Signature algorithms<br/>SHA256 hash (first 12 chars)"]
    end
    
    subgraph "JA4_a Components"
        PROTOCOL["Protocol: 't'=TCP, 'q'=QUIC"]
        TLS_VER["TLS Version: '10','11','12','13'"]
        SNI_FLAG["SNI: 'd'=domain, 'i'=IP"]
        CIPHER_COUNT["Cipher count (max 99)"]
        EXT_COUNT["Extension count (max 99)"]
        ALPN_CHARS["ALPN: First+Last chars"]
    end
    
    JA4_A --> PROTOCOL
    JA4_A --> TLS_VER
    JA4_A --> SNI_FLAG
    JA4_A --> CIPHER_COUNT
    JA4_A --> EXT_COUNT
    JA4_A --> ALPN_CHARS
```

Sources: [src/util-ja3.c](), [rust/src/ja4.rs:95-157](), [rust/src/handshake.rs:46-114]()

### JA3 Hash Storage and Access

JA3 fingerprints are stored per-direction in the `SSLStateConnp` structure:

```
SSLStateConnp {
    ja3_str: JA3Buffer*      // Raw JA3 string before hashing
    ja3_hash: char[33]       // MD5 hash (32 chars + null)
}
```

The fingerprints can be accessed via detection keywords (`tls.ja3.hash`, `tls.ja3.string`) and are logged in EVE JSON output.

Sources: [src/app-layer-ssl.h:167-220](), [src/util-ja3.c]()

## TLS Extension Processing

The parser handles various TLS extensions that provide additional security context and fingerprinting data.

### Key Extensions

| Extension | Code | Purpose | Processing Function |
|-----------|------|---------|-------------------|
| Server Name Indication (SNI) | `0x0000` | Hostname in Client Hello | `TLSDecodeHSHelloExtensionSni()` |
| ALPN | `0x0010` | Application protocols | Stored in `HandshakeParams.alpns` |
| Supported Versions | `0x002b` | TLS version negotiation | `TLSDecodeHSHelloExtensionSupportedVersions()` |
| Elliptic Curves | `0x000a` | Supported curves for ECDHE | `TLSDecodeHSHelloExtensionEllipticCurves()` |
| Signature Algorithms | `0x000d` | Supported signature algorithms | Stored in `HandshakeParams.signature_algorithms` |

### GREASE Handling

The parser filters out GREASE (Generate Random Extensions And Sustain Extensibility) values to avoid noise in fingerprints:

```c
static inline int TLSDecodeValueIsGREASE(const uint16_t value)
{
    switch (value) {
        case 0x0a0a: case 0x1a1a: case 0x2a2a: case 0x3a3a:
        case 0x4a4a: case 0x5a5a: case 0x6a6a: case 0x7a7a:
        case 0x8a8a: case 0x9a9a: case 0xaaaa: case 0xbaba:
        case 0xcaca: case 0xdada: case 0xeaea: case 0xfafa:
            return 1;
        default:
            return 0;
    }
}
```

Sources: [src/app-layer-ssl.c:628-651](), [src/app-layer-ssl.c:904-985](), [src/app-layer-ssl.c:987-1051](), [rust/src/handshake.rs:48-54]()

## Configuration and Events

### Configuration Options

The TLS parser behavior is controlled through the `SslConfig` structure:

| Option | Default | Description |
|--------|---------|-------------|
| `encrypt_mode` | `SSL_CNF_ENC_HANDLE_TRACK_ONLY` | How to handle encrypted traffic |
| `enable_ja3` | `0` | Dynamic JA3 fingerprint generation |
| `disable_ja3` | `false` | Explicitly disable JA3 |
| `enable_ja4` | `0` | Dynamic JA4 fingerprint generation |
| `disable_ja4` | `false` | Explicitly disable JA4 |

### Encryption Handling Modes

- `SSL_CNF_ENC_HANDLE_TRACK_ONLY`: Continue tracking without processing encrypted content
- `SSL_CNF_ENC_HANDLE_BYPASS`: Skip further processing and bypass the flow
- `SSL_CNF_ENC_HANDLE_FULL`: Process encrypted data like any other protocol

### Common TLS Events

| Event Category | Event Types |
|----------------|-------------|
| **Protocol Issues** | `INVALID_TLS_HEADER`, `INVALID_RECORD_VERSION`, `INVALID_RECORD_TYPE` |
| **Handshake Errors** | `INVALID_HANDSHAKE_MESSAGE`, `HANDSHAKE_INVALID_LENGTH` |
| **Extension Problems** | `MULTIPLE_SNI_EXTENSIONS`, `INVALID_SNI_TYPE`, `INVALID_SNI_LENGTH` |
| **HeartBleed Detection** | `HEARTBEAT_MESSAGE`, `OVERFLOW_HEARTBEAT_MESSAGE`, `DATALEAK_HEARTBEAT_MISMATCH` |
| **Certificate Issues** | `INVALID_CERTIFICATE`, `CERTIFICATE_INVALID_*` series |

Sources: [src/app-layer-ssl.c:200-210](), [src/app-layer-ssl.c:131-167](), [src/app-layer-ssl.h:43-75]()

## Frame Processing

The TLS parser uses Suricata's frame system to provide structured data access for detection rules:

### TLS Frame Types

| Frame Type | Description | Content |
|------------|-------------|---------|
| `TLS_FRAME_PDU` | Complete TLS record | Header + data |
| `TLS_FRAME_HDR` | Record header only | 5-byte TLS record header |
| `TLS_FRAME_DATA` | Record payload | Decrypted or raw payload |
| `TLS_FRAME_ALERT_DATA` | Alert message | Alert level and description |
| `TLS_FRAME_HB_DATA` | Heartbeat data | Heartbeat payload |
| `TLS_FRAME_SSLV2_HDR` | SSLv2 record header | Legacy SSL header |
| `TLS_FRAME_SSLV2_PDU` | SSLv2 record | Complete SSLv2 message |

The frame system allows detection rules to access specific parts of TLS traffic using keywords like `tls.subject`, `tls.sni`, `tls.ja3_hash`, etc.

Sources: [src/app-layer-ssl.h:32-40](), [src/app-layer-ssl.c:99-129]()

---

# Page: SMB Protocol Suite

# SMB Protocol Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/src/kerberos.rs](rust/src/kerberos.rs)
- [rust/src/smb/auth.rs](rust/src/smb/auth.rs)
- [rust/src/smb/dcerpc.rs](rust/src/smb/dcerpc.rs)
- [rust/src/smb/dcerpc_records.rs](rust/src/smb/dcerpc_records.rs)
- [rust/src/smb/debug.rs](rust/src/smb/debug.rs)
- [rust/src/smb/error.rs](rust/src/smb/error.rs)
- [rust/src/smb/files.rs](rust/src/smb/files.rs)
- [rust/src/smb/log.rs](rust/src/smb/log.rs)
- [rust/src/smb/mod.rs](rust/src/smb/mod.rs)
- [rust/src/smb/nbss_records.rs](rust/src/smb/nbss_records.rs)
- [rust/src/smb/ntlmssp_records.rs](rust/src/smb/ntlmssp_records.rs)
- [rust/src/smb/session.rs](rust/src/smb/session.rs)
- [rust/src/smb/smb.rs](rust/src/smb/smb.rs)
- [rust/src/smb/smb1.rs](rust/src/smb/smb1.rs)
- [rust/src/smb/smb1_records.rs](rust/src/smb/smb1_records.rs)
- [rust/src/smb/smb1_session.rs](rust/src/smb/smb1_session.rs)
- [rust/src/smb/smb2.rs](rust/src/smb/smb2.rs)
- [rust/src/smb/smb2_ioctl.rs](rust/src/smb/smb2_ioctl.rs)
- [rust/src/smb/smb2_records.rs](rust/src/smb/smb2_records.rs)
- [rust/src/smb/smb2_session.rs](rust/src/smb/smb2_session.rs)
- [rust/src/smb/smb3.rs](rust/src/smb/smb3.rs)
- [rust/src/smb/smb_records.rs](rust/src/smb/smb_records.rs)

</details>



## Purpose and Scope

This document describes Suricata's implementation of the SMB (Server Message Block) protocol suite parser, which provides deep inspection capabilities for SMB1, SMB2, and SMB3 network traffic. The parser is implemented primarily in Rust and handles protocol detection, transaction tracking, file transfer monitoring, and integration with DCERPC for remote procedure calls.

For information about the application layer parser framework that SMB integrates with, see [Parser Framework and Registration](#5.1). For output and logging of SMB events, see [Protocol-Specific Logging](#6.3).

The SMB implementation supports:
- **SMB1/CIFS**: Legacy protocol with DOS error codes and AndX command chaining
- **SMB2/SMB3**: Modern protocol versions with async operations, encryption, and larger transaction sizes
- **NBSS Framing**: NetBIOS Session Service message framing
- **DCERPC over SMB**: Remote procedure call inspection including interface tracking and stub data extraction
- **Authentication**: NTLMSSP and Kerberos ticket parsing
- **File Tracking**: Bidirectional file transfer monitoring with metadata extraction

## Architecture Overview

### Core State Management

The SMB parser maintains connection state through the `SMBState` structure, which tracks active transactions, file operations, session information, and caching data for efficient lookups.

```mermaid
graph TB
    subgraph "SMBState Structure"
        STATE["SMBState"]
        TXQUEUE["transactions<br/>VecDeque&lt;SMBTransaction&gt;"]
        CACHES["LRU Caches"]
        FILESTATE["File Transfer State"]
        GAPS["Gap Tracking"]
    end
    
    subgraph "LRU Cache Structures"
        GUID2NAME["guid2name_cache<br/>GUID → Filename"]
        SSN2VEC["ssn2vec_cache<br/>Session → Metadata"]
        READOFF["read_offset_cache<br/>Read Offset Tracking"]
        SSN2TREE["ssn2tree_cache<br/>Session → Share Tree"]
        DCEFRAG["dcerpc_rec_frag_cache<br/>DCERPC Fragments"]
    end
    
    subgraph "Transaction Types"
        NEGOTIATE["NEGOTIATE<br/>Protocol Version"]
        TREECONNECT["TREECONNECT<br/>Share Access"]
        CREATE["CREATE<br/>File Open"]
        FILE["FILE<br/>Read/Write Ops"]
        DCERPC["DCERPC<br/>RPC Calls"]
        SESSIONSETUP["SESSIONSETUP<br/>Authentication"]
        RENAME["RENAME<br/>File Rename"]
        SETINFO["SETFILEPATHINFO<br/>Metadata Changes"]
        IOCTL["IOCTL<br/>Control Ops"]
    end
    
    STATE --> TXQUEUE
    STATE --> CACHES
    STATE --> FILESTATE
    STATE --> GAPS
    
    CACHES --> GUID2NAME
    CACHES --> SSN2VEC
    CACHES --> READOFF
    CACHES --> SSN2TREE
    CACHES --> DCEFRAG
    
    TXQUEUE --> NEGOTIATE
    TXQUEUE --> TREECONNECT
    TXQUEUE --> CREATE
    TXQUEUE --> FILE
    TXQUEUE --> DCERPC
    TXQUEUE --> SESSIONSETUP
    TXQUEUE --> RENAME
    TXQUEUE --> SETINFO
    TXQUEUE --> IOCTL
```

**Sources:** [rust/src/smb/smb.rs:709-778](), [rust/src/smb/smb.rs:314-325](), [rust/src/smb/smb.rs:493-511]()

The `SMBState` structure uses several configuration-controlled cache sizes to balance memory usage and performance:

| Cache | Purpose | Default Size | Config Variable |
|-------|---------|--------------|-----------------|
| `guid2name_cache` | Maps file GUIDs to filenames | 1024 | `SMB_CFG_MAX_GUID_CACHE_SIZE` |
| `read_offset_cache` | Tracks read operation offsets | 128 | `SMB_CFG_MAX_READ_OFFSET_CACHE_SIZE` |
| `ssn2tree_cache` | Maps sessions to tree connections | 512 | `SMB_CFG_MAX_TREE_CACHE_SIZE` |
| `dcerpc_rec_frag_cache` | Stores DCERPC fragment data | 128 | `SMB_CFG_MAX_FRAG_CACHE_SIZE` |
| `ssn2vec_cache` | General session metadata mapping | 512 | `SMB_CFG_MAX_SSN2VEC_CACHE_SIZE` |

**Sources:** [rust/src/smb/smb.rs:87-102](), [rust/src/smb/smb.rs:798-805]()

### Transaction Model

Each SMB operation is tracked as a transaction with distinct request and response phases. Transactions contain protocol version/command information, status codes, and operation-specific data.

```mermaid
graph LR
    subgraph "SMBTransaction Structure"
        TX["SMBTransaction"]
        VERCMD["vercmd: SMBVerCmdStat<br/>Version + Command + Status"]
        HDR["hdr: SMBCommonHdr<br/>Session/Tree/Message IDs"]
        TYPEDATA["type_data: Option&lt;TypeData&gt;<br/>Operation-specific data"]
        TXDATA["tx_data: AppLayerTxData<br/>Detection framework data"]
        STATE["request_done: bool<br/>response_done: bool"]
    end
    
    TX --> VERCMD
    TX --> HDR
    TX --> TYPEDATA
    TX --> TXDATA
    TX --> STATE
    
    VERCMD --> SMB1["SMB1: cmd u8"]
    VERCMD --> SMB2["SMB2: cmd u16"]
    VERCMD --> STATUS["NT_STATUS or DOS Error"]
    
    HDR --> RECTYPE["rec_type: u32<br/>GUID/SHARE/FILENAME/etc"]
    HDR --> IDS["ssn_id, tree_id, msg_id"]
    
    TYPEDATA --> FILETX["FILE: SMBTransactionFile"]
    TYPEDATA --> DCERPCTX["DCERPC: SMBTransactionDCERPC"]
    TYPEDATA --> CREATETX["CREATE: SMBTransactionCreate"]
    TYPEDATA --> NEGTX["NEGOTIATE: SMBTransactionNegotiate"]
```

**Sources:** [rust/src/smb/smb.rs:493-563](), [rust/src/smb/smb.rs:171-286](), [rust/src/smb/smb.rs:593-669]()

### State Lifecycle and Transaction Management

```mermaid
stateDiagram-v2
    [*] --> Initialized: new()
    Initialized --> RequestParsing: Parse Request Record
    RequestParsing --> TxCreation: Create/Lookup TX
    TxCreation --> RequestComplete: request_done = true
    RequestComplete --> AwaitingResponse: Waiting for response
    AwaitingResponse --> ResponseParsing: Parse Response Record
    ResponseParsing --> ResponseComplete: response_done = true
    ResponseComplete --> TxFreeable: Both sides complete
    TxFreeable --> [*]: free_tx()
    
    RequestParsing --> GapHandling: Gap detected
    ResponseParsing --> GapHandling
    GapHandling --> FileTxTimeout: FILE tx only
    GapHandling --> TxMarkedDone: Other tx types
    FileTxTimeout --> TxFreeable: After 60s
    TxMarkedDone --> TxFreeable
```

**Sources:** [rust/src/smb/smb.rs:837-859](), [rust/src/smb/smb.rs:861-881](), [rust/src/smb/smb.rs:1127-1144]()

## Protocol Framing and Version Detection

### NBSS (NetBIOS Session Service)

SMB traffic is encapsulated in NBSS message framing, which provides message boundaries for the underlying SMB protocol.

```mermaid
graph TB
    NBSS["NBSS Record Parser<br/>parse_nbss_record"]
    NBSSTYPE["Message Type Check"]
    NBSSLEN["Length Field<br/>24-bit length"]
    SMBDATA["SMB Data Payload"]
    
    NBSS --> NBSSTYPE
    NBSSTYPE --> SESSMSG["0x00: SESSION_MESSAGE"]
    NBSSTYPE --> SESSREQ["0x81: SESSION_REQUEST"]
    NBSSTYPE --> KEEPALIVE["0x85: KEEP_ALIVE"]
    
    NBSS --> NBSSLEN
    NBSSLEN --> SMBDATA
    
    SMBDATA --> SMBCHECK["Check for SMB Signature"]
    SMBCHECK --> SMB1SIG["0xFF 'SMB' → SMB1"]
    SMBCHECK --> SMB2SIG["0xFE 'SMB' → SMB2/SMB3"]
    SMBCHECK --> SMB3ENC["0xFD 'SMB' → SMB3 Encrypted"]
```

**NBSS Message Types:**

| Type | Value | Description |
|------|-------|-------------|
| `NBSS_MSGTYPE_SESSION_MESSAGE` | 0x00 | Standard SMB message |
| `NBSS_MSGTYPE_SESSION_REQUEST` | 0x81 | Session establishment |
| `NBSS_MSGTYPE_POSITIVE_SSN_RESPONSE` | 0x82 | Session accepted |
| `NBSS_MSGTYPE_NEGATIVE_SSN_RESPONSE` | 0x83 | Session rejected |
| `NBSS_MSGTYPE_KEEP_ALIVE` | 0x85 | Keep-alive message |

**Sources:** [rust/src/smb/nbss_records.rs:24-87]()

### SMB Version Detection

Protocol version is determined by examining the 4-byte signature at the start of the SMB header:

```mermaid
graph LR
    START["SMB Packet"] --> SIG["Read 4-byte Signature"]
    SIG --> CHECK1["0xFF 0x53 0x4D 0x42"]
    SIG --> CHECK2["0xFE 0x53 0x4D 0x42"]
    SIG --> CHECK3["0xFD 0x53 0x4D 0x42"]
    
    CHECK1 --> SMB1["SMB1/CIFS<br/>parse_smb_record"]
    CHECK2 --> SMB2["SMB2/SMB3<br/>parse_smb2_request_record"]
    CHECK3 --> SMB3ENC["SMB3 Encrypted<br/>parse_smb3_transform_record"]
    
    SMB1 --> HDR1["32-byte SMB1 Header<br/>Command: u8"]
    SMB2 --> HDR2["64-byte SMB2 Header<br/>Command: u16"]
    SMB3ENC --> TRANSFORM["Transform Header<br/>52 bytes + encrypted data"]
```

**Sources:** [rust/src/smb/smb1_records.rs:31](), [rust/src/smb/smb2_records.rs:93-125](), [rust/src/smb/smb3.rs:23-52]()

## SMB1/CIFS Protocol Implementation

### SMB1 Command Processing

SMB1 uses an 8-bit command field and supports AndX command chaining, where multiple commands can be packed into a single request.

**Key SMB1 Commands:**

| Command | Value | Description |
|---------|-------|-------------|
| `SMB1_COMMAND_NEGOTIATE_PROTOCOL` | 0x72 | Dialect negotiation |
| `SMB1_COMMAND_SESSION_SETUP_ANDX` | 0x73 | Authentication |
| `SMB1_COMMAND_TREE_CONNECT_ANDX` | 0x75 | Share access |
| `SMB1_COMMAND_NT_CREATE_ANDX` | 0xA2 | File open/create |
| `SMB1_COMMAND_READ_ANDX` | 0x2E | File read |
| `SMB1_COMMAND_WRITE_ANDX` | 0x2F | File write |
| `SMB1_COMMAND_CLOSE` | 0x04 | File close |
| `SMB1_COMMAND_TRANS` | 0x25 | Transaction (pipes) |
| `SMB1_COMMAND_TRANS2` | 0x32 | Transaction2 (extended) |

**Sources:** [rust/src/smb/smb1.rs:36-77]()

### SMB1 Request Processing Flow

```mermaid
graph TB
    REQ["smb1_request_record"]
    PARSE["Parse SmbRecord"]
    LOOP["AndX Chain Loop"]
    PROCESS["smb1_request_record_one"]
    
    REQ --> PARSE
    PARSE --> LOOP
    LOOP --> PROCESS
    
    PROCESS --> NEG["NEGOTIATE<br/>new_negotiate_tx"]
    PROCESS --> SESS["SESSION_SETUP<br/>smb1_session_setup_request"]
    PROCESS --> TREE["TREE_CONNECT<br/>new_treeconnect_tx"]
    PROCESS --> CREATE["NT_CREATE_ANDX<br/>new_create_tx"]
    PROCESS --> READ["READ_ANDX<br/>Store offset in cache"]
    PROCESS --> WRITE["WRITE_ANDX<br/>smb1_write_request_record"]
    PROCESS --> TRANS["TRANS<br/>smb1_trans_request_record"]
    PROCESS --> TRANS2["TRANS2<br/>SET_FILE_INFO/SET_PATH_INFO"]
    PROCESS --> CLOSE["CLOSE<br/>smb1_close_file"]
    
    PROCESS --> NEXTANDX["Check AndX offset"]
    NEXTANDX --> LOOP
    NEXTANDX --> DONE["Complete"]
```

**Sources:** [rust/src/smb/smb1.rs:584-608](), [rust/src/smb/smb1.rs:184-582]()

### SMB1 AndX Command Chaining

SMB1 AndX commands contain an offset to the next command in the chain, allowing multiple operations in a single packet:

```mermaid
graph LR
    HDR["SMB1 Header<br/>32 bytes"]
    CMD1["Command 1<br/>AndX format"]
    CMD2["Command 2<br/>AndX format"]
    CMD3["Command 3<br/>Final"]
    
    HDR --> CMD1
    CMD1 -->|"andx_offset"| CMD2
    CMD2 -->|"andx_offset"| CMD3
    CMD3 -->|"andx_command = 0xFF"| END["End of chain"]
```

**Sources:** [rust/src/smb/smb1.rs:166-182](), [rust/src/smb/smb1_records.rs:52-70]()

## SMB2/SMB3 Protocol Implementation

### SMB2 Command Processing

SMB2 uses a 16-bit command field and supports compound requests through the `NextCommand` offset field.

**Key SMB2 Commands:**

| Command | Value | Description |
|---------|-------|-------------|
| `SMB2_COMMAND_NEGOTIATE_PROTOCOL` | 0 | Protocol negotiation |
| `SMB2_COMMAND_SESSION_SETUP` | 1 | Authentication |
| `SMB2_COMMAND_TREE_CONNECT` | 3 | Share connection |
| `SMB2_COMMAND_CREATE` | 5 | File open/create |
| `SMB2_COMMAND_CLOSE` | 6 | File close |
| `SMB2_COMMAND_READ` | 8 | File read |
| `SMB2_COMMAND_WRITE` | 9 | File write |
| `SMB2_COMMAND_IOCTL` | 11 | I/O control |
| `SMB2_COMMAND_SET_INFO` | 17 | Set file/path info |

**Sources:** [rust/src/smb/smb2.rs:30-48]()

### SMB2 Request/Response Processing

```mermaid
graph TB
    REQ["smb2_request_record<br/>Parse Smb2Record"]
    
    REQ --> NEG["NEGOTIATE<br/>parse_smb2_request_negotiate_protocol<br/>Store dialects + client GUID"]
    REQ --> SESS["SESSION_SETUP<br/>smb2_session_setup_request<br/>Parse NTLMSSP/Kerberos"]
    REQ --> TREE["TREE_CONNECT<br/>parse_smb2_request_tree_connect<br/>Store share name"]
    REQ --> CREATE["CREATE<br/>parse_smb2_request_create<br/>new_create_tx"]
    REQ --> READ["READ<br/>parse_smb2_request_read<br/>Cache GUID + offset"]
    REQ --> WRITE["WRITE<br/>smb2_write_request_record<br/>Process file data"]
    REQ --> SETINFO["SET_INFO<br/>parse_smb2_request_setinfo<br/>Handle RENAME/DISPOSITION"]
    REQ --> IOCTL["IOCTL<br/>smb2_ioctl_request_record<br/>DCERPC or named pipe"]
    REQ --> CLOSE["CLOSE<br/>parse_smb2_request_close<br/>Close file by GUID"]
    
    RESP["smb2_response_record"]
    RESP --> REGNEG["NEGOTIATE response<br/>Store max sizes + dialect"]
    RESP --> REGREAD["READ response<br/>smb2_read_response_record<br/>Process file data"]
    RESP --> REGWRITE["WRITE response<br/>Mark tx complete"]
    RESP --> REGCREATE["CREATE response<br/>Store GUID → filename mapping"]
```

**Sources:** [rust/src/smb/smb2.rs:410-714](), [rust/src/smb/smb2.rs:716-966]()

### SMB2 Dialect Negotiation

The negotiate process establishes the protocol dialect (version), buffer sizes, and capabilities:

```mermaid
sequenceDiagram
    participant Client
    participant Parser as SMB Parser
    participant State as SMBState
    
    Client->>Parser: NEGOTIATE request
    Parser->>Parser: parse_smb2_request_negotiate_protocol
    Parser->>State: new_negotiate_tx(smb_ver=2)
    Parser->>State: Store client dialects + GUID
    
    Client->>Parser: NEGOTIATE response
    Parser->>Parser: parse_smb2_response_negotiate_protocol
    Parser->>State: Update tx with server info
    Parser->>State: Store dialect, max_read_size, max_write_size
    Parser->>State: Store server GUID
```

**Supported Dialects:**

| Dialect | Hex Value | Version |
|---------|-----------|---------|
| 0x0202 | SMB 2.0.2 | Windows Vista SP1 |
| 0x0210 | SMB 2.1 | Windows 7 |
| 0x0300 | SMB 3.0 | Windows 8 |
| 0x0302 | SMB 3.0.2 | Windows 8.1 |
| 0x0311 | SMB 3.1.1 | Windows 10 |

**Sources:** [rust/src/smb/smb2.rs:76-89](), [rust/src/smb/smb2_records.rs:128-196]()

### SMB3 Encryption and Transform Records

SMB3 supports encryption using transform records that wrap encrypted SMB2/SMB3 messages:

```mermaid
graph TB
    PKT["Network Packet"]
    NBSS["NBSS Header<br/>4 bytes"]
    SIG["Signature Check"]
    
    PKT --> NBSS
    NBSS --> SIG
    
    SIG --> PLAIN["0xFE 'SMB'<br/>Plaintext SMB2/SMB3"]
    SIG --> ENC["0xFD 'SMB'<br/>Encrypted SMB3"]
    
    ENC --> TRANSHDR["Transform Header<br/>52 bytes"]
    TRANSHDR --> SESSID["session_id: u64"]
    TRANSHDR --> NONCE["Nonce: 16 bytes"]
    TRANSHDR --> MSGSIZE["Original message size"]
    TRANSHDR --> ENCALGO["Encryption Algorithm<br/>0x0001: AES-128-CCM<br/>0x0002: AES-128-GCM"]
    TRANSHDR --> ENCDATA["Encrypted Data"]
    
    ENCDATA --> DECRYPT["Decryption<br/>(Not implemented in parser)"]
```

**Sources:** [rust/src/smb/smb3.rs:23-52]()

## Transaction Type Details

### File Operations (CREATE, READ, WRITE, CLOSE)

File operations are tracked through `SMBTransactionFile` structures that maintain bidirectional file transfer state.

```mermaid
graph TB
    subgraph "File Transaction Lifecycle"
        CREATE["CREATE Request<br/>new_create_tx"]
        CREATERESP["CREATE Response<br/>Store GUID → filename"]
        FILEOPS["File Operations<br/>READ/WRITE"]
        CLOSE["CLOSE Request<br/>Close file by GUID"]
    end
    
    subgraph "SMBTransactionCreate"
        CDATA["filename: Vec&lt;u8&gt;<br/>disposition: u32<br/>delete_on_close: bool<br/>directory: bool"]
        CTIMES["Timestamps:<br/>create_ts, last_access_ts<br/>last_write_ts, last_change_ts"]
        CSIZE["size: u64"]
        CGUID["guid: Vec&lt;u8&gt;"]
    end
    
    subgraph "SMBTransactionFile"
        FTRACK["file_tracker: FileTransferTracker"]
        FNAME["file_name: Vec&lt;u8&gt;"]
        FSHARE["share_name: Vec&lt;u8&gt;"]
        FFUID["fuid: Vec&lt;u8&gt;"]
        FDIR["direction: Direction"]
    end
    
    CREATE --> CREATERESP
    CREATERESP --> FILEOPS
    FILEOPS --> CLOSE
    
    CREATE --> CDATA
    CDATA --> CTIMES
    CTIMES --> CSIZE
    CSIZE --> CGUID
    
    FILEOPS --> FTRACK
    FTRACK --> FNAME
    FNAME --> FSHARE
    FSHARE --> FFUID
    FFUID --> FDIR
```

**Sources:** [rust/src/smb/smb.rs:422-448](), [rust/src/smb/files.rs:28-53]()

### File Transfer Tracking

The file tracking system uses `FileTransferTracker` to handle out-of-order chunks, gaps, and track file extraction state:

```mermaid
graph TB
    READ["READ/WRITE Request"]
    LOOKUP["Lookup file_tx_by_fuid"]
    
    READ --> CACHE["Cache offset/GUID<br/>read_offset_cache"]
    CACHE --> RESP["READ/WRITE Response"]
    RESP --> LOOKUP
    
    LOOKUP --> EXIST["File TX exists?"]
    EXIST -->|Yes| UPDATE["filetracker_newchunk<br/>Update FileTransferTracker"]
    EXIST -->|No| NEWTX["new_file_tx<br/>Create FILE transaction"]
    NEWTX --> UPDATE
    
    UPDATE --> CHUNK["Store chunk:<br/>offset, length, data"]
    CHUNK --> OVERLAP["Check for overlap"]
    OVERLAP -->|Overlap detected| EVENT["Set FileOverlap event"]
    
    UPDATE --> QUEUE["Check queue limits"]
    QUEUE --> SIZE["Queue size > max?"]
    QUEUE --> CNT["Queue count > max?"]
    SIZE -->|Yes| EXCEED1["Set ReadQueueSizeExceeded"]
    CNT -->|Yes| EXCEED2["Set ReadQueueCntExceeded"]
```

**Configuration Limits:**

| Setting | Default | Description |
|---------|---------|-------------|
| `SMB_CFG_MAX_READ_SIZE` | 16 MB | Max single read request |
| `SMB_CFG_MAX_READ_QUEUE_SIZE` | 64 MB | Max queued read data |
| `SMB_CFG_MAX_READ_QUEUE_CNT` | 64 | Max read chunks in queue |
| `SMB_CFG_MAX_WRITE_SIZE` | 16 MB | Max single write request |
| `SMB_CFG_MAX_WRITE_QUEUE_SIZE` | 64 MB | Max queued write data |
| `SMB_CFG_MAX_WRITE_QUEUE_CNT` | 64 | Max write chunks in queue |

**Sources:** [rust/src/smb/smb.rs:87-92](), [rust/src/smb/smb2.rs:115-270](), [rust/src/smb/files.rs:55-77]()

### Tree Connect Operations

Tree connect operations establish access to network shares:

```mermaid
graph LR
    TREEREQ["TREE_CONNECT Request"]
    TREERESP["TREE_CONNECT Response"]
    CACHE["ssn2tree_cache"]
    
    TREEREQ --> PARSE["Parse share name"]
    PARSE --> TX["new_treeconnect_tx<br/>Key: ssn_id + tree_id=0"]
    
    TREERESP --> LOOKUP["Find TX by session"]
    LOOKUP --> UPDATE["Update TX:<br/>Set tree_id<br/>Set share_type<br/>Set is_pipe flag"]
    UPDATE --> CACHE
    
    CACHE --> TREE["SMBTree:<br/>name: Vec&lt;u8&gt;<br/>is_pipe: bool"]
```

**Share Types:**

| Type | Value | Description |
|------|-------|-------------|
| FILE | 1 | Disk share |
| PIPE | 2 | Named pipe (IPC$) |
| PRINT | 3 | Printer share |

**Sources:** [rust/src/smb/smb.rs:1041-1074](), [rust/src/smb/smb.rs:686-698]()

## DCERPC Integration

### DCERPC over SMB Transport

DCERPC (Distributed Computing Environment Remote Procedure Call) can be transported over SMB named pipes. The SMB parser detects DCERPC traffic and tracks RPC operations.

```mermaid
graph TB
    subgraph "DCERPC Detection"
        PIPE["Named Pipe Access<br/>share_type = PIPE"]
        PROBE["smb_dcerpc_probe<br/>Check for DCERPC signature"]
        DETECT["Detect DCERPC"]
    end
    
    subgraph "DCERPC Record Types"
        BIND["BIND<br/>Register interfaces"]
        BINDACK["BIND_ACK<br/>Confirm interfaces"]
        REQUEST["REQUEST<br/>RPC call"]
        RESPONSE["RESPONSE<br/>RPC result"]
    end
    
    subgraph "SMBTransactionDCERPC"
        CALLID["call_id: u32"]
        OPNUM["opnum: u16<br/>Operation number"]
        CTXID["context_id: u16"]
        CMD["req_cmd, res_cmd: u8<br/>DCERPC packet types"]
        FRAG["frag_cnt_ts, frag_cnt_tc: u16"]
        STUB["stub_data_ts, stub_data_tc<br/>Extracted RPC data"]
    end
    
    PIPE --> PROBE
    PROBE --> DETECT
    
    DETECT --> BIND
    BIND --> BINDACK
    BINDACK --> REQUEST
    REQUEST --> RESPONSE
    
    REQUEST --> CALLID
    CALLID --> OPNUM
    OPNUM --> CTXID
    CTXID --> CMD
    CMD --> FRAG
    FRAG --> STUB
```

**Sources:** [rust/src/smb/dcerpc.rs:87-123](), [rust/src/smb/dcerpc.rs:180-305]()

### DCERPC Interface Tracking

During BIND operations, DCERPC interfaces are registered and tracked in the SMB state:

```mermaid
graph TB
    BIND["BIND Request<br/>parse_dcerpc_bind_record"]
    IFACES["Parse interface list"]
    
    BIND --> IFACES
    IFACES --> STORE["Store in state.dcerpc_ifaces"]
    
    subgraph "DCERPCIface Structure"
        UUID["uuid: Vec&lt;u8&gt;<br/>16-byte interface ID"]
        VER["ver: u16<br/>ver_min: u16<br/>Interface version"]
        ACK["ack_result: u16<br/>ack_reason: u16<br/>acked: bool"]
        CTX["context_id: u16<br/>Binding context"]
    end
    
    STORE --> UUID
    UUID --> VER
    VER --> ACK
    ACK --> CTX
    
    BINDACK["BIND_ACK Response"]
    BINDACK --> MATCH["Match context_id"]
    MATCH --> SETACK["Set ack_result<br/>Set ack_reason<br/>Set acked=true"]
```

**Common DCERPC Interfaces:**

| Interface | UUID | Description |
|-----------|------|-------------|
| srvsvc | 4B324FC8-1670-01D3-1278-5A47BF6EE188 | Server Service |
| samr | 12345778-1234-ABCD-EF00-0123456789AC | Security Account Manager |
| lsarpc | 12345778-1234-ABCD-EF00-0123456789AB | Local Security Authority |
| winreg | 338CD001-2244-31F1-AAAA-900038001003 | Windows Registry |
| svcctl | 367ABB81-9844-35F1-AD32-98F038001003 | Service Control Manager |

**Sources:** [rust/src/smb/dcerpc.rs:65-85](), [rust/src/smb/dcerpc.rs:272-348]()

### DCERPC Fragmentation Handling

DCERPC messages can be fragmented across multiple SMB transactions. The parser reassembles fragments based on the `first_frag` and `last_frag` flags:

```mermaid
sequenceDiagram
    participant Client
    participant Parser
    participant State
    participant TX as DCERPC TX
    
    Client->>Parser: DCERPC REQUEST (first_frag=true)
    Parser->>State: new_dcerpc_tx(call_id)
    Parser->>TX: Set opnum, context_id
    Parser->>TX: stub_data_ts = fragment 1
    Parser->>TX: request_done = false
    
    Client->>Parser: DCERPC REQUEST (first_frag=false)
    Parser->>State: get_dcerpc_tx(call_id)
    Parser->>TX: stub_data_ts += fragment 2
    Parser->>TX: frag_cnt_ts++
    
    Client->>Parser: DCERPC REQUEST (last_frag=true)
    Parser->>State: get_dcerpc_tx(call_id)
    Parser->>TX: stub_data_ts += fragment 3
    Parser->>TX: frag_cnt_ts++
    Parser->>TX: request_done = true
```

**Stub Data Size Limit:**
- Default: `SMB_DCERPC_MAX_STUB_SIZE` = 1 MB
- Prevents memory exhaustion from malicious/malformed traffic
- Configurable via `cfg_max_stub_size()`

**Sources:** [rust/src/smb/dcerpc.rs:183-270](), [rust/src/smb/smb.rs:104]()

## Authentication and Session Setup

### NTLMSSP Authentication

NTLMSSP (NT LAN Manager Security Support Provider) provides challenge-response authentication over SMB.

```mermaid
graph TB
    subgraph "NTLMSSP Message Flow"
        NEG["Type 1: NEGOTIATE<br/>Client capabilities"]
        CHAL["Type 2: CHALLENGE<br/>Server challenge"]
        AUTH["Type 3: AUTH<br/>User credentials"]
    end
    
    subgraph "NTLMSSP AUTH Data (Type 3)"
        PARSE["parse_ntlm_auth_record"]
        DOMAIN["domain: &[u8]"]
        USER["user: &[u8]"]
        HOST["host: &[u8]"]
        VERSION["version: Option&lt;NTLMSSPVersion&gt;"]
        WARN["warning: bool<br/>Detects overlapping fields"]
    end
    
    subgraph "NTLMSSPVersion"
        MAJOR["ver_major: u8"]
        MINOR["ver_minor: u8"]
        BUILD["ver_build: u16"]
        REV["ver_ntlm_rev: u8"]
    end
    
    NEG --> CHAL
    CHAL --> AUTH
    AUTH --> PARSE
    
    PARSE --> DOMAIN
    DOMAIN --> USER
    USER --> HOST
    HOST --> VERSION
    VERSION --> WARN
    
    VERSION --> MAJOR
    MAJOR --> MINOR
    MINOR --> BUILD
    BUILD --> REV
```

**Sources:** [rust/src/smb/ntlmssp_records.rs:28-165](), [rust/src/smb/auth.rs:148-192]()

### Kerberos Ticket Parsing

When Kerberos authentication is used, the parser extracts ticket information:

```mermaid
graph LR
    SECBLOB["Security Blob"]
    SPNEGO["Parse SpNego wrapper<br/>parse_secblob_get_spnego"]
    
    SECBLOB --> SPNEGO
    SPNEGO --> OID["Check OID"]
    
    OID --> NTLMSSP_OID["1.3.6.1.4.1.311.2.2.10<br/>NTLMSSP"]
    OID --> KRB5_OID["1.2.840.113554.1.2.2<br/>Kerberos 5"]
    
    KRB5_OID --> PARSE["parse_kerberos5_request"]
    PARSE --> TICKET["Kerberos5Ticket"]
    
    TICKET --> REALM["realm: Realm<br/>Kerberos realm"]
    TICKET --> SNAME["sname: PrincipalName<br/>Service principal"]
```

**Sources:** [rust/src/smb/auth.rs:27-146](), [rust/src/kerberos.rs:52-80]()

### Session Setup Transaction

The `SMBTransactionSessionSetup` structure stores authentication-related data:

```mermaid
graph TB
    SESS["SMBTransactionSessionSetup"]
    
    SESS --> NTLM["ntlmssp: Option&lt;NtlmsspData&gt;"]
    SESS --> KRB["krb_ticket: Option&lt;Kerberos5Ticket&gt;"]
    SESS --> REQHOST["request_host:<br/>Option&lt;SessionSetupRequest&gt;"]
    SESS --> RESPHOST["response_host:<br/>Option&lt;SessionSetupResponse&gt;"]
    
    subgraph "NtlmsspData"
        NHOST["host: Vec&lt;u8&gt;"]
        NUSER["user: Vec&lt;u8&gt;"]
        NDOMAIN["domain: Vec&lt;u8&gt;"]
        NVER["version: Option&lt;NTLMSSPVersion&gt;"]
    end
    
    subgraph "SessionSetupRequest/Response"
        NATIVEOS["native_os: Vec&lt;u8&gt;<br/>Operating system"]
        NATIVELM["native_lm: Vec&lt;u8&gt;<br/>LAN Manager version"]
    end
    
    NTLM --> NHOST
    REQHOST --> NATIVEOS
```

**Sources:** [rust/src/smb/session.rs:23-33](), [rust/src/smb/auth.rs:148-156]()

## Gap Handling and Recovery

The SMB parser includes sophisticated gap handling to maintain state coherence after packet loss:

```mermaid
graph TB
    GAP["Gap Detected"]
    CHECK["Check gap direction"]
    
    GAP --> CHECK
    CHECK --> TS["ToServer gap<br/>ts_ssn_gap = true"]
    CHECK --> TC["ToClient gap<br/>tc_ssn_gap = true"]
    
    TS --> HOUSE["post_gap_housekeeping"]
    TC --> HOUSE
    
    HOUSE --> SCAN["Scan transactions"]
    SCAN --> FILETX["FILE transaction?"]
    SCAN --> OTHERTX["Other transaction?"]
    
    FILETX --> TIMEOUT["Set post_gap_ts<br/>= current_time + 60s"]
    OTHERTX --> MARK["Mark request_done /<br/>response_done = true"]
    
    TIMEOUT --> PERIODIC["Periodic check:<br/>post_gap_housekeeping_for_files"]
    PERIODIC --> EXPIRED["post_gap_ts < current_time?"]
    EXPIRED -->|Yes| CLOSE["filetracker_trunc<br/>Mark FILE tx done"]
    EXPIRED -->|No| WAIT["Keep waiting"]
```

**Gap Handling Strategy:**

1. **FILE Transactions**: Given 60-second grace period to receive updates
2. **Other Transactions**: Immediately marked as complete
3. **Cache Cleanup**: Prevents memory leaks from abandoned operations
4. **Event Generation**: `SMBEvent` records anomalies

**Sources:** [rust/src/smb/smb.rs:1127-1186](), [rust/src/smb/smb.rs:1703-1706]()

## Event System

The SMB parser generates events for anomalous or noteworthy conditions:

**SMB Events:**

| Event | Condition |
|-------|-----------|
| `MalformedData` | Parse error or invalid structure |
| `NegotiateMalformedDialects` | Invalid dialect in NEGOTIATE |
| `DuplicateNegotiate` | Multiple NEGOTIATE transactions |
| `NegotiateUnknownDialect` | Unrecognized SMB dialect |
| `ReadRequestTooLarge` | Read size exceeds limits |
| `WriteRequestTooLarge` | Write size exceeds limits |
| `ReadQueueSizeExceeded` | Too much queued read data |
| `ReadQueueCntExceeded` | Too many queued read chunks |
| `WriteQueueSizeExceeded` | Too much queued write data |
| `WriteQueueCntExceeded` | Too many queued write chunks |
| `TooManyTransactions` | Transaction limit reached |
| `FileOverlap` | Overlapping file chunk offsets |
| `NtlmsspRecordOverflow` | NTLMSSP field overlap detected |
| `DCERPCFragOverflow` | DCERPC fragment cache full |

**Sources:** [rust/src/smb/events.rs:1-89]()

## Configuration and Initialization

### Parser Registration

The SMB parser registers with Suricata's application layer framework:

```mermaid
graph TB
    INIT["rs_smb_register_parser"]
    
    INIT --> PROTO["Register ALPROTO_SMB"]
    INIT --> PORTS["Default ports:<br/>TCP 139, 445"]
    INIT --> CALLBACKS["Register callbacks"]
    
    CALLBACKS --> STATENEW["rs_smb_state_new"]
    CALLBACKS --> STATEFREE["rs_smb_state_free"]
    CALLBACKS --> TXFREE["rs_smb_state_tx_free"]
    CALLBACKS --> PARSERTS["rs_smb_parse_request"]
    CALLBACKS --> PARSERTC["rs_smb_parse_response"]
    CALLBACKS --> GETTX["rs_smb_state_get_tx"]
    CALLBACKS --> GETTXCNT["rs_smb_state_get_tx_count"]
    CALLBACKS --> GETFILES["smb_gettxfiles"]
    CALLBACKS --> PROGRESS["rs_smb_tx_get_progress"]
    
    INIT --> PROBING["Protocol probing:<br/>rs_smb_probing_parser_ts<br/>rs_smb_probing_parser_tc"]
```

**Sources:** [rust/src/smb/smb.rs:2564-2718]()

### Configuration Parameters

Key configuration can be accessed through:

```c
// In suricata.yaml under app-layer.protocols.smb:
// - enabled: yes/no
// - stream-depth: bytes to inspect (default: 0 = unlimited)
```

Configuration is parsed via `SCAppLayerParserConfParserEnabled` and `SCAppLayerParserSetStreamDepth`.

**Sources:** [rust/src/smb/smb.rs:2474-2513]()

## Logging and Output

### EVE JSON Output

SMB transactions are logged in EVE JSON format with transaction-specific data:

**Common Fields:**
- `id`: Transaction ID
- `dialect`: SMB dialect/version string
- `command`: SMB command name
- `status`: NT_STATUS or DOS error string
- `status_code`: Hex status code
- `session_id`: SMB session identifier
- `tree_id`: Tree connection identifier

**Transaction-Specific Fields by Type:**

| Transaction Type | Key Fields |
|------------------|------------|
| NEGOTIATE | `client_dialects`, `server_guid`, `max_read_size`, `max_write_size` |
| TREECONNECT | `share`, `named_pipe`, `share_type` |
| CREATE | `filename`, `directory`, `disposition`, `access`, `fuid`, timestamps |
| FILE | `filename`, `share`, `fuid` |
| SESSIONSETUP | `ntlmssp.domain`, `ntlmssp.user`, `ntlmssp.host`, `kerberos.realm` |
| RENAME | `rename.from`, `rename.to`, `fuid` |
| DCERPC | `dcerpc.request`, `dcerpc.response`, `dcerpc.opnum`, `dcerpc.interfaces` |
| IOCTL | `function`, `fuid` |

**Logging Configuration Flags:**

The logging system supports filtering by transaction type via `SMBLogFlags`:
- `SMB_LOG_TYPE_NEGOTIATE`
- `SMB_LOG_TYPE_TREECONNECT`
- `SMB_LOG_TYPE_CREATE`
- `SMB_LOG_TYPE_FILE`
- `SMB_LOG_TYPE_SESSIONSETUP`
- `SMB_LOG_TYPE_RENAME`
- `SMB_LOG_TYPE_DCERPC`

**Sources:** [rust/src/smb/log.rs:99-510]()

## Code Structure Summary

**Main Parser Files:**
- [rust/src/smb/smb.rs](): Core state machine and transaction management
- [rust/src/smb/smb1.rs](): SMB1/CIFS request/response handlers
- [rust/src/smb/smb2.rs](): SMB2/SMB3 request/response handlers
- [rust/src/smb/smb3.rs](): SMB3 encryption/transform record parsing

**Record Parsers (nom parsers):**
- [rust/src/smb/nbss_records.rs](): NetBIOS Session Service framing
- [rust/src/smb/smb1_records.rs](): SMB1 command record parsers
- [rust/src/smb/smb2_records.rs](): SMB2/SMB3 command record parsers
- [rust/src/smb/dcerpc_records.rs](): DCERPC record parsers
- [rust/src/smb/ntlmssp_records.rs](): NTLMSSP authentication record parsers

**Feature Modules:**
- [rust/src/smb/files.rs](): File transfer tracking
- [rust/src/smb/dcerpc.rs](): DCERPC integration
- [rust/src/smb/session.rs](): Session setup transaction data
- [rust/src/smb/auth.rs](): NTLMSSP and Kerberos parsing
- [rust/src/smb/events.rs](): Event definitions
- [rust/src/smb/log.rs](): EVE JSON logging
- [rust/src/smb/detect.rs](): Detection engine integration

**Supporting Code:**
- [rust/src/kerberos.rs](): Kerberos ticket parsing wrapper
- [rust/src/smb/smb_status.rs](): NT_STATUS code mappings
- [rust/src/smb/funcs.rs](): Utility functions
- [rust/src/smb/debug.rs](): Debug statistics (feature-gated)

---

# Page: Modern Protocols (QUIC, SSH, HTTP/2)

# Modern Protocols (QUIC, SSH, HTTP/2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/userguide/file-extraction/file-extraction.rst](doc/userguide/file-extraction/file-extraction.rst)
- [doc/userguide/rules/dataset-examples/detect-unique-tlds.png](doc/userguide/rules/dataset-examples/detect-unique-tlds.png)
- [doc/userguide/rules/datasets.rst](doc/userguide/rules/datasets.rst)
- [doc/userguide/rules/differences-from-snort.rst](doc/userguide/rules/differences-from-snort.rst)
- [doc/userguide/rules/file-keywords.rst](doc/userguide/rules/file-keywords.rst)
- [doc/userguide/rules/http-keywords.rst](doc/userguide/rules/http-keywords.rst)
- [doc/userguide/rules/http2-keywords.rst](doc/userguide/rules/http2-keywords.rst)
- [doc/userguide/rules/ike-keywords.rst](doc/userguide/rules/ike-keywords.rst)
- [doc/userguide/rules/ipaddr.rst](doc/userguide/rules/ipaddr.rst)
- [doc/userguide/rules/mqtt-keywords.rst](doc/userguide/rules/mqtt-keywords.rst)
- [doc/userguide/rules/payload-keywords.rst](doc/userguide/rules/payload-keywords.rst)
- [doc/userguide/rules/tls-keywords.rst](doc/userguide/rules/tls-keywords.rst)
- [rust/src/encryption.rs](rust/src/encryption.rs)
- [rust/src/quic/detect.rs](rust/src/quic/detect.rs)
- [rust/src/quic/quic.rs](rust/src/quic/quic.rs)
- [rust/src/ssh/detect.rs](rust/src/ssh/detect.rs)
- [src/Makefile.am](src/Makefile.am)
- [src/detect-engine-register.c](src/detect-engine-register.c)
- [src/detect-engine-register.h](src/detect-engine-register.h)
- [src/detect-ssl-version.c](src/detect-ssl-version.c)
- [src/detect-ssl-version.h](src/detect-ssl-version.h)
- [src/runmode-unittests.c](src/runmode-unittests.c)
- [src/tests/detect-ssl-version.c](src/tests/detect-ssl-version.c)
- [src/util-lua-ssh.c](src/util-lua-ssh.c)

</details>



This document covers Suricata's support for modern network protocols including QUIC with decryption capabilities, SSH with HASSH fingerprinting, and HTTP/2 frame analysis. These protocols represent the evolution of network communication with enhanced security, performance, and efficiency features.

For HTTP/1.x protocol analysis, see page 5.2. For TLS/SSL protocol analysis, see page 5.3.

## Overview of Modern Protocol Support

Suricata implements sophisticated parsers for three key modern protocols:

- **QUIC**: A UDP-based transport protocol with built-in encryption. Suricata supports packet decryption, frame parsing, and extraction of TLS handshake data including JA3/JA4 fingerprints.
- **SSH**: Secure Shell protocol with support for protocol version detection, software identification, and HASSH fingerprinting for both client and server.
- **HTTP/2**: Binary framing protocol with HPACK header compression, stream multiplexing, and DNS-over-HTTP/2 (DoH) support.

All three parsers are primarily implemented in Rust and integrate with Suricata's detection engine through sticky buffers and specialized keywords.

Sources: [rust/src/quic/quic.rs:1-45](), [rust/src/ssh/ssh.rs:1-40](), [rust/src/http2/http2.rs:1-45]()

## QUIC Protocol Parsing

QUIC is a UDP-based multiplexed and secure transport protocol developed by Google and standardized by the IETF. Suricata's QUIC parser supports packet decryption, frame parsing, and extraction of application-layer data.

### QUIC Parser Architecture

The QUIC parser maintains per-flow state to track decryption keys, header parsing, and crypto fragment reassembly.

**QUIC State Machine and Core Components**

```mermaid
graph TB
    subgraph "Protocol Registration"
        ALPROTO_QUIC["ALPROTO_QUIC<br/>Protocol identifier"]
        PARSER_REG["rs_quic_register_parser()<br/>Register QUIC protocol"]
    end
    
    subgraph "Connection State"
        QuicState["QuicState<br/>Per-flow state"]
        KEYS["keys: Option<QuicKeys><br/>Decryption keys"]
        CRYPTO_FRAG["crypto_frag_tc/ts<br/>Reassembly buffers"]
        HELLO_FLAGS["hello_tc/hello_ts<br/>TLS handshake tracking"]
    end
    
    subgraph "Transaction Management"
        QuicTransaction["QuicTransaction<br/>Per-packet transaction"]
        HEADER["header: QuicHeader<br/>Packet header info"]
        CYU["cyu: Vec<Cyu><br/>CYU fingerprints"]
        TLS_DATA["sni, ua, extv<br/>TLS metadata"]
        FINGERPRINTS["ja3, ja4<br/>Client fingerprints"]
    end
    
    subgraph "Packet Processing"
        PARSE_HEADER["QuicHeader::from_bytes()<br/>Parse header"]
        DECRYPT["decrypt()<br/>Unprotect packet"]
        PARSE_FRAMES["parse_frames()<br/>Extract frames"]
    end
    
    ALPROTO_QUIC --> PARSER_REG
    PARSER_REG --> QuicState
    QuicState --> KEYS
    QuicState --> CRYPTO_FRAG
    QuicState --> HELLO_FLAGS
    QuicState --> QuicTransaction
    
    QuicTransaction --> HEADER
    QuicTransaction --> CYU
    QuicTransaction --> TLS_DATA
    QuicTransaction --> FINGERPRINTS
    
    QuicState --> PARSE_HEADER
    PARSE_HEADER --> DECRYPT
    DECRYPT --> PARSE_FRAMES
    PARSE_FRAMES --> QuicTransaction
```

Sources: [rust/src/quic/quic.rs:46-157](), [rust/src/quic/quic.rs:64-121](), [rust/src/quic/quic.rs:123-157]()

### QUIC Packet Decryption

Suricata implements QUIC packet decryption to extract application-layer data from encrypted QUIC packets. This includes initial packet decryption and crypto frame extraction.

**QUIC Decryption Process**

```mermaid
graph TB
    subgraph "Key Derivation"
        INITIAL_PKT["Initial Packet<br/>QuicType::Initial"]
        DCID["Destination Connection ID"]
        VERSION["QUIC version"]
        KEY_DERIVE["quic_keys_initial()<br/>Derive initial keys"]
        QuicKeys["QuicKeys<br/>local/remote keys"]
    end
    
    subgraph "Header Protection"
        PKT_HDR["Encrypted Header<br/>First byte + packet number"]
        HEADER_KEY["header.decrypt_in_place()<br/>AES-128-ECB"]
        UNPROTECTED_HDR["Unprotected Header<br/>Clear packet number"]
    end
    
    subgraph "Packet Decryption"
        ENCRYPTED_PAYLOAD["Encrypted Payload"]
        PKT_NUM["Packet Number"]
        PACKET_KEY["packet.decrypt_in_place()<br/>AES-128-GCM"]
        PLAINTEXT["Plaintext Frames"]
    end
    
    subgraph "Frame Extraction"
        FRAME_PARSE["parse_frames()<br/>Extract frame data"]
        CRYPTO_FRAME["Frame::Crypto<br/>TLS handshake"]
        STREAM_FRAME["Frame::Stream<br/>Application data"]
    end
    
    INITIAL_PKT --> DCID
    DCID --> KEY_DERIVE
    VERSION --> KEY_DERIVE
    KEY_DERIVE --> QuicKeys
    
    QuicKeys --> HEADER_KEY
    PKT_HDR --> HEADER_KEY
    HEADER_KEY --> UNPROTECTED_HDR
    
    QuicKeys --> PACKET_KEY
    ENCRYPTED_PAYLOAD --> PACKET_KEY
    PKT_NUM --> PACKET_KEY
    PACKET_KEY --> PLAINTEXT
    
    PLAINTEXT --> FRAME_PARSE
    FRAME_PARSE --> CRYPTO_FRAME
    FRAME_PARSE --> STREAM_FRAME
```

Sources: [rust/src/quic/quic.rs:193-240](), [rust/src/quic/crypto.rs:1-150](), [rust/src/quic/parser.rs:1-100]()

### QUIC Frame Types

QUIC defines multiple frame types for different purposes. Suricata parses and processes the following frame types:

| Frame Type | Structure | Purpose | Detection Support |
|-----------|----------|---------|-------------------|
| `Frame::Crypto` | Contains TLS handshake data | TLS negotiation | JA3/JA4, SNI extraction |
| `Frame::Stream` | Application data with tags | Data transfer | Content inspection |
| `Frame::CryptoFrag` | Partial crypto data | Fragmented handshake | Fragment reassembly |
| `Frame::Padding` | Padding bytes | Traffic shaping | None |
| `Frame::Ping` | Keep-alive | Connection maintenance | None |
| `Frame::Ack` | Acknowledgment ranges | Flow control | None |

Sources: [rust/src/quic/frames.rs:1-200](), [rust/src/quic/parser.rs:200-350]()

### Crypto Fragment Reassembly

QUIC crypto frames may be fragmented across multiple packets. Suricata reassembles these fragments to extract complete TLS handshake data.

**Crypto Fragment Handling**

```mermaid
graph TB
    subgraph "Fragment Detection"
        CRYPTO_FRAME["Crypto Frame"]
        OFFSET_CHECK["Check offset field"]
        COMPLETE["offset == 0<br/>Complete data"]
        FRAGMENT["offset > 0<br/>Fragment"]
    end
    
    subgraph "Fragment Storage"
        FRAG_BUFFER_TS["crypto_frag_ts<br/>Client fragments"]
        FRAG_BUFFER_TC["crypto_frag_tc<br/>Server fragments"]
        FRAG_LEN["crypto_fraglen_ts/tc<br/>Current offset"]
        SIZE_LIMIT["QUIC_MAX_CRYPTO_FRAG_LEN<br/>65535 bytes"]
    end
    
    subgraph "Reassembly Logic"
        APPEND["Append to buffer<br/>if offset matches"]
        PARSE_TLS["Parse TLS handshake<br/>Extract extensions"]
        EXTRACT_META["Extract SNI, JA3, JA4"]
    end
    
    subgraph "Transaction Creation"
        NEW_TX["new_tx()<br/>Create transaction"]
        SET_FLAGS["Set CryptoFragTooLong<br/>if oversized"]
    end
    
    CRYPTO_FRAME --> OFFSET_CHECK
    OFFSET_CHECK --> COMPLETE
    OFFSET_CHECK --> FRAGMENT
    
    FRAGMENT --> FRAG_BUFFER_TS
    FRAGMENT --> FRAG_BUFFER_TC
    FRAG_BUFFER_TS --> FRAG_LEN
    FRAG_BUFFER_TC --> FRAG_LEN
    FRAG_LEN --> SIZE_LIMIT
    
    SIZE_LIMIT --> APPEND
    APPEND --> PARSE_TLS
    PARSE_TLS --> EXTRACT_META
    
    EXTRACT_META --> NEW_TX
    SIZE_LIMIT --> SET_FLAGS
    SET_FLAGS --> NEW_TX
```

Sources: [rust/src/quic/quic.rs:246-330](), [rust/src/quic/quic.rs:52-53]()

### QUIC Detection Keywords

Suricata provides several sticky buffers and keywords for QUIC detection:

| Keyword | Buffer Type | Direction | Description |
|---------|------------|-----------|-------------|
| `quic.version` | Sticky buffer | Both | Match on QUIC version field |
| `quic.sni` | Sticky buffer | ToServer | Match on SNI from TLS extension |
| `quic.ua` | Sticky buffer | ToServer | Match on User-Agent (UAID tag) |
| `quic.cyu.string` | Multi-buffer | Both | Match on CYU string representation |
| `quic.cyu.hash` | Multi-buffer | Both | Match on CYU hash (MD5) |
| `quic.ja3.hash` | Sticky buffer | ToServer | Match on JA3 hash |
| `quic.ja3.string` | Sticky buffer | ToServer | Match on JA3 string |

Example rules:

```
alert quic any any -> any any (msg:"QUIC TLS 1.3"; quic.version; content:"|00 00 00 01|"; sid:1;)
alert quic any any -> any any (msg:"QUIC SNI match"; quic.sni; content:"example.com"; sid:2;)
```

Sources: [rust/src/quic/detect.rs:1-290](), [rust/src/quic/detect.rs:63-95](), [rust/src/quic/detect.rs:222-290]()

## SSH Protocol Parsing

SSH (Secure Shell) is a cryptographic network protocol for secure remote login and command execution. Suricata's SSH parser extracts protocol metadata and generates HASSH fingerprints.

### SSH Parser Architecture

The SSH parser tracks protocol version exchanges, software banners, and key exchange parameters for fingerprinting.

**SSH State and Transaction Management**

```mermaid
graph TB
    subgraph "Protocol Registration"
        ALPROTO_SSH["ALPROTO_SSH<br/>Protocol identifier"]
        REGISTER["rs_ssh_register_parser()<br/>Register SSH parser"]
    end
    
    subgraph "Connection State"
        SSHState["SSHState"]
        CONNECTION_STATE["connection_state<br/>SSHConnectionState"]
        CLI_HDR["cli_hdr: SshHeader<br/>Client banner"]
        SRV_HDR["srv_hdr: SshHeader<br/>Server banner"]
    end
    
    subgraph "Header Components"
        SshHeader["SshHeader"]
        PROTOVER["protover: Vec<u8><br/>Protocol version"]
        SWVER["swver: Vec<u8><br/>Software version"]
        HASSH["hassh: Vec<u8><br/>HASSH hash"]
        HASSH_STRING["hassh_string: Vec<u8><br/>HASSH string"]
    end
    
    subgraph "Transaction"
        SSHTransaction["SSHTransaction"]
        DONE["done: bool"]
        RECORD["record: SshRecord<br/>Key exchange data"]
    end
    
    ALPROTO_SSH --> REGISTER
    REGISTER --> SSHState
    SSHState --> CONNECTION_STATE
    SSHState --> CLI_HDR
    SSHState --> SRV_HDR
    SSHState --> SSHTransaction
    
    CLI_HDR --> SshHeader
    SRV_HDR --> SshHeader
    SshHeader --> PROTOVER
    SshHeader --> SWVER
    SshHeader --> HASSH
    SshHeader --> HASSH_STRING
    
    SSHTransaction --> DONE
    SSHTransaction --> RECORD
```

Sources: [rust/src/ssh/ssh.rs:40-120](), [rust/src/ssh/ssh.rs:122-180](), [rust/src/ssh/parser.rs:1-100]()

### HASSH Fingerprinting

HASSH is a method for fingerprinting SSH clients and servers based on key exchange algorithm preferences. Suricata generates HASSH hashes and strings for both directions.

**HASSH Generation Process**

```mermaid
graph TB
    subgraph "SSH Key Exchange Message"
        KEXINIT["SSH_MSG_KEXINIT<br/>Message type 20"]
        COOKIE["Random cookie<br/>16 bytes"]
        ALGORITHMS["Algorithm lists"]
    end
    
    subgraph "Algorithm Fields"
        KEX_ALGS["kex_algorithms"]
        ENC_ALGS_CTS["encryption_algorithms_client_to_server"]
        ENC_ALGS_STC["encryption_algorithms_server_to_client"]
        MAC_ALGS_CTS["mac_algorithms_client_to_server"]
        MAC_ALGS_STC["mac_algorithms_server_to_client"]
        COMP_ALGS["compression_algorithms"]
    end
    
    subgraph "HASSH String Construction"
        SELECT_ALGS["Select 4 algorithm fields:<br/>kex, enc_c2s, mac_c2s, comp_c2s"]
        JOIN_COMMA["Join with commas"]
        HASSH_STR["HASSH String<br/>e.g. 'curve25519-sha256,...'"]
    end
    
    subgraph "HASSH Hash Calculation"
        MD5_HASH["MD5(HASSH String)"]
        HASSH_HASH["HASSH Hash<br/>32-character hex"]
    end
    
    subgraph "Storage"
        HASSH_ENABLED_CHECK["SCSshHasshIsEnabled()<br/>Check config"]
        STORE_CLI["Store in cli_hdr.hassh"]
        STORE_SRV["Store in srv_hdr.hassh"]
    end
    
    KEXINIT --> COOKIE
    KEXINIT --> ALGORITHMS
    ALGORITHMS --> KEX_ALGS
    ALGORITHMS --> ENC_ALGS_CTS
    ALGORITHMS --> MAC_ALGS_CTS
    ALGORITHMS --> COMP_ALGS
    
    KEX_ALGS --> SELECT_ALGS
    ENC_ALGS_CTS --> SELECT_ALGS
    MAC_ALGS_CTS --> SELECT_ALGS
    COMP_ALGS --> SELECT_ALGS
    
    SELECT_ALGS --> JOIN_COMMA
    JOIN_COMMA --> HASSH_STR
    HASSH_STR --> MD5_HASH
    MD5_HASH --> HASSH_HASH
    
    HASSH_HASH --> HASSH_ENABLED_CHECK
    HASSH_ENABLED_CHECK --> STORE_CLI
    HASSH_ENABLED_CHECK --> STORE_SRV
```

HASSH must be enabled in configuration:

```yaml
app-layer:
  protocols:
    ssh:
      enabled: yes
      hassh: yes
```

Sources: [rust/src/ssh/ssh.rs:300-450](), [rust/src/ssh/hassh.rs:1-200](), [src/app-layer-ssh.c:1-100]()

### SSH Detection Keywords

Suricata provides several sticky buffers for SSH protocol detection:

| Keyword | Buffer Type | Direction | Description |
|---------|------------|-----------|-------------|
| `ssh.protocol` | Sticky buffer | Both | Match on protocol version (e.g., "2.0") |
| `ssh.software` | Sticky buffer | Both | Match on software version string |
| `ssh.hassh` | Sticky buffer | Both | Match on HASSH hash (MD5) |
| `ssh.hassh.string` | Sticky buffer | Both | Match on HASSH string |
| `ssh.protoversion` | Legacy | Both | Old keyword for protocol version |
| `ssh.softwareversion` | Legacy | Both | Old keyword for software |

Example rules:

```
alert ssh any any -> any any (msg:"SSH OpenSSH server"; flow:to_client; \
    ssh.software; content:"OpenSSH"; sid:1;)
    
alert ssh any any -> any any (msg:"SSH weak algorithms"; flow:to_server; \
    ssh.hassh.string; content:"diffie-hellman-group1-sha1"; sid:2;)
```

Sources: [rust/src/ssh/detect.rs:1-477](), [rust/src/ssh/detect.rs:148-243](), [rust/src/ssh/detect.rs:352-427]()

## HTTP/2 Protocol Parsing

HTTP/2 is a binary framing protocol that multiplexes streams over a single TCP connection. Suricata's HTTP/2 parser handles frame parsing, HPACK header decompression, and DNS-over-HTTP/2.

### HTTP/2 Parser Architecture

The HTTP/2 parser maintains per-connection state including dynamic HPACK tables and per-stream transactions.

**HTTP/2 Core Components**

```mermaid
graph TB
    subgraph "Protocol Registration"
        ALPROTO_HTTP2["ALPROTO_HTTP2<br/>ALPROTO_DOH2"]
        REGISTER["rs_http2_register_parser()"]
    end
    
    subgraph "Connection State"
        HTTP2State["HTTP2State"]
        TRANSACTIONS["transactions: Vec<HTTP2Transaction>"]
        DYNAMIC_HEADERS["dynamic_headers_ts/tc<br/>HTTP2DynTable"]
        DECODER["decoder_tc/ts<br/>HTTP2Decoder"]
    end
    
    subgraph "Transaction"
        HTTP2Transaction["HTTP2Transaction"]
        TX_ID["tx_id: u64"]
        FRAMES["frames: Vec<HTTP2Frame>"]
        REQUEST_HDRS["request_headers"]
        RESPONSE_HDRS["response_headers"]
    end
    
    subgraph "Frame Processing"
        HTTP2Frame["HTTP2Frame"]
        FRAME_HEADER["header: HTTP2FrameHeader<br/>9 bytes"]
        FRAME_DATA["data: HTTP2FrameTypeData<br/>Variant per type"]
    end
    
    ALPROTO_HTTP2 --> REGISTER
    REGISTER --> HTTP2State
    HTTP2State --> TRANSACTIONS
    HTTP2State --> DYNAMIC_HEADERS
    HTTP2State --> DECODER
    HTTP2State --> HTTP2Transaction
    
    HTTP2Transaction --> TX_ID
    HTTP2Transaction --> FRAMES
    HTTP2Transaction --> REQUEST_HDRS
    HTTP2Transaction --> RESPONSE_HDRS
    
    FRAMES --> HTTP2Frame
    HTTP2Frame --> FRAME_HEADER
    HTTP2Frame --> FRAME_DATA
```

Sources: [rust/src/http2/http2.rs:564-650](), [rust/src/http2/http2.rs:142-225](), [rust/src/http2/parser.rs:1-100]()

### HTTP/2 Frame Types

HTTP/2 defines 10 frame types for different protocol operations:

| Frame Type | Value | Purpose | Key Fields |
|-----------|-------|---------|------------|
| DATA | 0x0 | Application data | Stream ID, padding, data |
| HEADERS | 0x1 | HTTP headers | Stream ID, priority, HPACK block |
| PRIORITY | 0x2 | Stream priority | Stream dependency, weight |
| RST_STREAM | 0x3 | Stream termination | Error code |
| SETTINGS | 0x4 | Connection parameters | Setting ID, value pairs |
| PUSH_PROMISE | 0x5 | Server push | Promised stream ID, HPACK block |
| PING | 0x6 | Connection liveness | 8-byte opaque data |
| GOAWAY | 0x7 | Connection shutdown | Last stream ID, error code |
| WINDOW_UPDATE | 0x8 | Flow control | Window size increment |
| CONTINUATION | 0x9 | Header continuation | HPACK block fragment |

Sources: [rust/src/http2/parser.rs:37-78](), [rust/src/http2/parser.rs:842-1029]()

### HPACK Header Compression

HTTP/2 uses HPACK to compress headers, reducing bandwidth usage. The system uses static and dynamic tables plus Huffman encoding.

**HPACK Decompression Process**

```mermaid
graph TB
    subgraph "Header Block Input"
        HBLOCK["Compressed Header Block"]
        FIRST_BYTE["Read first byte<br/>Determine type"]
    end
    
    subgraph "Block Type (First Byte Pattern)"
        INDEXED["1xxxxxxx<br/>Indexed Header"]
        LITERAL_INC["01xxxxxx<br/>Literal + Incremental"]
        SIZE_UPDATE["001xxxxx<br/>Dynamic Table Size"]
        LITERAL_NO["0000xxxx<br/>Literal without Index"]
        LITERAL_NEVER["0001xxxx<br/>Literal Never Indexed"]
    end
    
    subgraph "Table Lookup"
        STATIC["HTTP2_STATIC_HEADERS<br/>61 entries (1-61)"]
        DYNAMIC["HTTP2DynTable<br/>Entries 62+"]
        GET_HEADER["Retrieve name/value"]
    end
    
    subgraph "String Decoding"
        HUFFMAN_BIT["Check H bit<br/>Huffman encoded?"]
        DECODE_HUFFMAN["http2_decode_huffman()"]
        LITERAL_STR["Read literal bytes"]
    end
    
    subgraph "Table Update"
        ADD_DYNAMIC["Add to dynamic table"]
        EVICT["Evict old entries<br/>if size exceeded"]
    end
    
    HBLOCK --> FIRST_BYTE
    FIRST_BYTE --> INDEXED
    FIRST_BYTE --> LITERAL_INC
    FIRST_BYTE --> SIZE_UPDATE
    FIRST_BYTE --> LITERAL_NO
    FIRST_BYTE --> LITERAL_NEVER
    
    INDEXED --> STATIC
    INDEXED --> DYNAMIC
    STATIC --> GET_HEADER
    DYNAMIC --> GET_HEADER
    
    LITERAL_INC --> HUFFMAN_BIT
    LITERAL_NO --> HUFFMAN_BIT
    LITERAL_NEVER --> HUFFMAN_BIT
    HUFFMAN_BIT --> DECODE_HUFFMAN
    HUFFMAN_BIT --> LITERAL_STR
    
    LITERAL_INC --> ADD_DYNAMIC
    ADD_DYNAMIC --> EVICT
```

The static table contains 61 common headers (`:authority`, `:method: GET`, `content-type`, etc.). The dynamic table is maintained per-connection direction.

Sources: [rust/src/http2/parser.rs:234-333](), [rust/src/http2/parser.rs:573-588](), [rust/src/http2/huffman.rs:497-527]()

### DNS-over-HTTP/2 (DoH) Support

Suricata detects and parses DNS messages transported over HTTP/2 connections, logging them as DNS transactions.

**DoH Detection and Processing**

```mermaid
graph TB
    subgraph "DoH Detection"
        HEADERS["HEADERS frame"]
        CONTENT_TYPE["content-type header<br/>application/dns-message"]
        ACCEPT["accept header<br/>application/dns-message"]
        SET_DOH["is_doh_data = true"]
    end
    
    subgraph "Data Accumulation"
        DATA_FRAMES["DATA frames"]
        BUFFER_TS["data_buf[0]<br/>Request buffer"]
        BUFFER_TC["data_buf[1]<br/>Response buffer"]
        SIZE_CHECK["Check size < 65535"]
    end
    
    subgraph "DNS Parsing"
        PARSE_REQ["dns_parse_request()"]
        PARSE_RESP["dns_parse_response()"]
        DNS_TX_REQ["dns_request_tx"]
        DNS_TX_RESP["dns_response_tx"]
    end
    
    subgraph "Protocol Change"
        ALPROTO_DOH2["ALPROTO_DOH2"]
        FORCE_CHANGE["SCAppLayerForceProtocolChange()"]
        DNS_LOGGING["DNS event logging"]
    end
    
    HEADERS --> CONTENT_TYPE
    HEADERS --> ACCEPT
    CONTENT_TYPE --> SET_DOH
    ACCEPT --> SET_DOH
    
    SET_DOH --> DATA_FRAMES
    DATA_FRAMES --> BUFFER_TS
    DATA_FRAMES --> BUFFER_TC
    BUFFER_TS --> SIZE_CHECK
    BUFFER_TC --> SIZE_CHECK
    
    SIZE_CHECK --> PARSE_REQ
    SIZE_CHECK --> PARSE_RESP
    PARSE_REQ --> DNS_TX_REQ
    PARSE_RESP --> DNS_TX_RESP
    
    DNS_TX_REQ --> ALPROTO_DOH2
    DNS_TX_RESP --> ALPROTO_DOH2
    ALPROTO_DOH2 --> FORCE_CHANGE
    FORCE_CHANGE --> DNS_LOGGING
```

Sources: [rust/src/http2/http2.rs:147-158](), [rust/src/http2/http2.rs:376-498](), [rust/src/http2/http2.rs:254-267]()

### HTTP/2 Detection Keywords

Suricata provides keywords for HTTP/2 protocol detection and analysis:

| Keyword | Type | Description |
|---------|------|-------------|
| `http2.frametype` | Multi-integer | Match on frame type (DATA, HEADERS, etc.) |
| `http2.errorcode` | Multi-integer | Match on error codes in GOAWAY/RST_STREAM |
| `http2.priority` | Integer | Match on stream priority value |
| `http2.window` | Integer | Match on WINDOW_UPDATE increment |
| `http2.size_update` | Integer | Match on dynamic table size update |
| `http2.settings` | Keyword | Match on SETTINGS frame parameters |
| `http2.header_name` | Multi-buffer | Match on header names |

HTTP/2 also supports standard HTTP keywords on the decoded headers and data:
- `http.method`, `http.uri`, `http.host`
- `http.request_header`, `http.response_header`
- `file.data` for file extraction

Example rules:

```
alert http2 any any -> any any (msg:"HTTP/2 GOAWAY with error"; \
    http2.frametype:GOAWAY; http2.errorcode:PROTOCOL_ERROR; sid:1;)
    
alert http2 any any -> any any (msg:"HTTP/2 large window update"; \
    http2.window:>100000; sid:2;)
```

Sources: [rust/src/http2/detect.rs:33-256](), [doc/userguide/rules/http2-keywords.rst:1-150]()

## Configuration and Tuning

All three protocols can be configured in `suricata.yaml` under the `app-layer.protocols` section.

### QUIC Configuration

```yaml
app-layer:
  protocols:
    quic:
      enabled: yes
      detection-ports:
        dp: 443
      # Enable encryption handling
      # Options: track-only, bypass, full
      encryption-handling: track-only
```

The `encryption-handling` option controls behavior after TLS handshake:
- `track-only`: Disable raw content inspection but track connection state
- `bypass`: Stop processing flow, bypass if possible (requires flow bypass support)
- `full`: Continue full inspection (not recommended for encrypted data)

Sources: [rust/src/quic/quic.rs:46-50](), [rust/src/encryption.rs:1-35]()

### SSH Configuration

```yaml
app-layer:
  protocols:
    ssh:
      enabled: yes
      # Enable HASSH fingerprinting
      hassh: yes
```

HASSH must be explicitly enabled to generate fingerprints. When disabled, only basic protocol/software detection occurs.

Sources: [rust/src/ssh/ssh.rs:280-320](), [src/app-layer-ssh.c:50-100]()

### HTTP/2 Configuration

```yaml
app-layer:
  protocols:
    http2:
      enabled: yes
      # Enable DoH detection
      doh2: yes
      # Maximum request body size for inspection
      request-body-limit: 100kb
      response-body-limit: 100kb
```

Sources: [rust/src/http2/http2.rs:1-50]()

## Detection Engine Integration

The HTTP/2 parser integrates extensively with Suricata's detection engine, providing access to headers, frame data, and protocol-specific keywords.

| Detection Capability | Function | Frame Types | Description |
|---------------------|----------|-------------|-------------|
| Frame Type Detection | `SCHttp2TxHasFrametype()` | All | Match specific frame types |
| Error Code Detection | `SCHttp2TxHasErrorCode()` | GOAWAY, RST_STREAM | Match protocol error codes |
| Settings Detection | `SCHttp2DetectSettingsCtxMatch()` | SETTINGS | Match setting parameters |
| Priority Detection | `SCHttp2PriorityMatch()` | PRIORITY, HEADERS | Match stream priority |
| Window Detection | `SCHttp2WindowMatch()` | WINDOW_UPDATE | Match flow control windows |
| Header Extraction | `SCHttp2TxGetHeaderValue()` | HEADERS, CONTINUATION | Extract header values |
| Size Update Detection | `SCHttp2DetectSizeUpdateCtxMatch()` | HEADERS | Match table size updates |

Sources: [rust/src/http2/detect.rs:33-58](), [rust/src/http2/detect.rs:215-256](), [rust/src/http2/detect.rs:687-700]()

## Transaction State Management

HTTP/2 uses a complex state machine to track stream lifecycles, handling multiplexed streams with proper state transitions.

```mermaid
stateDiagram-v2
    [*] --> HTTP2StateIdle
    
    HTTP2StateIdle --> HTTP2StateOpen : HEADERS received
    HTTP2StateIdle --> HTTP2StateReserved : PUSH_PROMISE sent
    
    HTTP2StateOpen --> HTTP2StateDataClient : DATA sent to server
    HTTP2StateOpen --> HTTP2StateDataServer : DATA sent to client
    HTTP2StateOpen --> HTTP2StateHalfClosedClient : END_STREAM from client
    HTTP2StateOpen --> HTTP2StateHalfClosedServer : END_STREAM from server
    
    HTTP2StateDataClient --> HTTP2StateHalfClosedClient : END_STREAM from client
    HTTP2StateDataServer --> HTTP2StateHalfClosedServer : END_STREAM from server
    
    HTTP2StateHalfClosedClient --> HTTP2StateClosed : END_STREAM from server
    HTTP2StateHalfClosedServer --> HTTP2StateClosed : END_STREAM from client
    
    HTTP2StateReserved --> HTTP2StateHalfClosedServer : HEADERS sent
    
    HTTP2StateOpen --> HTTP2StateClosed : RST_STREAM
    HTTP2StateDataClient --> HTTP2StateClosed : RST_STREAM
    HTTP2StateDataServer --> HTTP2StateClosed : RST_STREAM
    
    HTTP2StateClosed --> [*]
    
    note right of HTTP2StateGlobal : Stream ID 0 frames\n(connection-level)
    note right of HTTP2StateTodrop : Too many streams\n(memory management)
```

Sources: [rust/src/http2/http2.rs:124-139](), [rust/src/http2/http2.rs:398-474](), [rust/src/http2/http2.rs:729-806]()

## Event Generation and Logging

Suricata generates comprehensive events for HTTP/2 protocol violations and anomalies, with structured JSON logging support.

| Event Category | Event Types | Rule SIDs | Description |
|---------------|-------------|-----------|-------------|
| Protocol Violations | `invalid_frame_header`, `invalid_client_magic` | 2290000-2290001 | Basic protocol compliance |
| Frame Processing | `invalid_frame_data`, `invalid_frame_length` | 2290002-2290004 | Frame validation errors |
| Header Processing | `invalid_header`, `header_integer_overflow` | 2290003, 2290011 | HPACK decompression issues |
| Stream Management | `stream_id_reuse`, `too_many_streams` | 2290007, 2290012 | Stream lifecycle violations |
| Security Issues | `authority_host_mismatch`, `userinfo_in_uri` | 2290013-2290014 | Security-relevant anomalies |
| Resource Limits | `reassembly_limit_reached`, `long_frame_data` | 2290006, 2290015 | Resource exhaustion protection |

Sources: [rules/http2-events.rules:1-27](), [rust/src/http2/http2.rs:511-532](), [rust/src/http2/logger.rs:210-306]()

---

# Page: Industrial Control Systems (DNP3)

# Industrial Control Systems (DNP3)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/userguide/capture-hardware/ebpf-xdp.rst](doc/userguide/capture-hardware/ebpf-xdp.rst)
- [doc/userguide/configuration/suricata-yaml.rst](doc/userguide/configuration/suricata-yaml.rst)
- [doc/userguide/performance/high-performance-config.rst](doc/userguide/performance/high-performance-config.rst)
- [doc/userguide/performance/ignoring-traffic.rst](doc/userguide/performance/ignoring-traffic.rst)
- [doc/userguide/performance/tuning-considerations.rst](doc/userguide/performance/tuning-considerations.rst)
- [doc/userguide/upgrade.rst](doc/userguide/upgrade.rst)
- [rules/dnp3-events.rules](rules/dnp3-events.rules)
- [src/app-layer-dnp3.c](src/app-layer-dnp3.c)
- [src/app-layer-dnp3.h](src/app-layer-dnp3.h)
- [suricata.yaml.in](suricata.yaml.in)

</details>



## Purpose and Scope

This page documents Suricata's DNP3 (Distributed Network Protocol 3) parser, which provides application-layer protocol analysis for industrial control systems (ICS) and SCADA networks. DNP3 is commonly used in electrical grid systems, water treatment facilities, and other critical infrastructure to communicate between master stations and remote terminal units (RTUs).

This document covers the DNP3 protocol parser implementation, transaction management, object decoding, configuration options, and integration with Suricata's detection engine. For general application layer parser framework information, see [5.1](#5.1). For other ICS protocols like Modbus or ENIP, refer to their respective protocol documentation.

## Protocol Overview

DNP3 operates over TCP (default port 20000) and uses a three-layer architecture within the application layer:

```mermaid
graph TB
    subgraph "DNP3 Protocol Stack"
        TCP["TCP Transport<br/>Port 20000"]
        LINK["Link Layer<br/>DNP3LinkHeader<br/>10 bytes + CRC"]
        TRANSPORT["Transport Layer<br/>DNP3TransportHeader<br/>1 byte"]
        APP["Application Layer<br/>DNP3ApplicationHeader<br/>2+ bytes"]
        OBJECTS["Object Data<br/>DNP3Object + Points"]
    end
    
    TCP --> LINK
    LINK --> TRANSPORT
    TRANSPORT --> APP
    APP --> OBJECTS
    
    LINK --> LINKCRC["Link CRC<br/>Every 16 bytes"]
    TRANSPORT --> TRANSCRC["Transport CRC<br/>Every 16 bytes"]
    
    style LINK fill:#f9f9f9
    style TRANSPORT fill:#f9f9f9
    style APP fill:#f9f9f9
    style OBJECTS fill:#f9f9f9
```

**Sources:** [src/app-layer-dnp3.h:118-151](), [src/app-layer-dnp3.c:43-85]()

## Parser Architecture

### Integration with Suricata Framework

```mermaid
graph TB
    TCPSTREAM["TCP Stream Reassembly"]
    APPLAYER["AppLayerParser Framework"]
    DNP3PARSER["DNP3 Parser"]
    DNP3STATE["DNP3State<br/>Per-flow state"]
    TXLIST["Transaction List<br/>TAILQ of DNP3Transaction"]
    DETECT["Detection Engine"]
    EVE["EVE JSON Output"]
    
    TCPSTREAM --> APPLAYER
    APPLAYER -->|"DNP3ProbingParser<br/>Protocol detection"| DNP3PARSER
    DNP3PARSER -->|"DNP3StateAlloc"| DNP3STATE
    DNP3STATE --> TXLIST
    DNP3PARSER -->|"DecodeRequestLinkLayer<br/>DecodeResponseLinkLayer"| TXLIST
    TXLIST --> DETECT
    TXLIST --> EVE
    
    subgraph "DNP3 Parser Components"
        DNP3PARSER
        DNP3STATE
        TXLIST
    end
```

**Sources:** [src/app-layer-dnp3.c:456-468](), [src/app-layer-dnp3.c:280-329]()

### Key Data Structures

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `DNP3State` | Per-flow state | `tx_list`, `curr`, `transaction_max`, `unreplied`, `request_buffer`, `response_buffer` |
| `DNP3Transaction` | Single request/response | `tx_num`, `is_request`, `buffer`, `objects`, `lh`, `th`, `ah`, `iin` |
| `DNP3LinkHeader` | Link layer header | `start_byte0`, `start_byte1`, `len`, `control`, `dst`, `src`, `crc` |
| `DNP3ApplicationHeader` | Application header | `control`, `function_code` |
| `DNP3Object` | Decoded object | `group`, `variation`, `qualifier`, `points` |
| `DNP3Point` | Object data point | `prefix`, `index`, `size`, `data` |

**Sources:** [src/app-layer-dnp3.h:120-257]()

## Protocol Parsing Process

### Three-Layer Parsing Flow

```mermaid
flowchart TB
    START["TCP Data Arrives"]
    PROBE["DNP3ProbingParser<br/>Check start bytes 0x05 0x64"]
    LINKPARSE["Parse Link Layer<br/>DNP3LinkHeader"]
    LINKCRC["Validate Link CRC<br/>DNP3CheckLinkHeaderCRC"]
    USERDATA{"Contains<br/>User Data?"}
    TRANSPORTCRC["Validate Transport CRCs<br/>DNP3CheckUserDataCRCs"]
    REASSEMBLE["Reassemble Application Layer<br/>DNP3ReassembleApplicationLayer<br/>Strip CRCs every 16 bytes"]
    APPPARSE["Parse Application Header<br/>function_code, control, IIN"]
    OBJPARSE["Parse Objects<br/>DNP3DecodeObject"]
    POINTPARSE["Parse Points<br/>DecodeGroup* functions"]
    CREATETX["Create/Update Transaction<br/>DNP3TxAlloc"]
    DETECT["Send to Detection Engine"]
    
    START --> PROBE
    PROBE -->|"Valid"| LINKPARSE
    PROBE -->|"Invalid"| FAIL["ALPROTO_FAILED"]
    LINKPARSE --> LINKCRC
    LINKCRC -->|"Bad CRC"| EVENT1["Set DNP3_DECODER_EVENT_BAD_LINK_CRC"]
    LINKCRC -->|"Good"| USERDATA
    USERDATA -->|"Yes"| TRANSPORTCRC
    USERDATA -->|"No"| CREATETX
    TRANSPORTCRC -->|"Bad CRC"| EVENT2["Set DNP3_DECODER_EVENT_BAD_TRANSPORT_CRC"]
    TRANSPORTCRC -->|"Good"| REASSEMBLE
    REASSEMBLE --> APPPARSE
    APPPARSE --> OBJPARSE
    OBJPARSE --> POINTPARSE
    POINTPARSE --> CREATETX
    EVENT1 --> CREATETX
    EVENT2 --> CREATETX
    CREATETX --> DETECT
```

**Sources:** [src/app-layer-dnp3.c:280-329](), [src/app-layer-dnp3.c:580-684](), [src/app-layer-dnp3.c:381-449]()

### CRC Validation

DNP3 uses CRC-16 validation extensively to ensure data integrity:

```mermaid
graph LR
    subgraph "Link Layer"
        LH["Link Header<br/>10 bytes"]
        LHCRC["CRC-16<br/>2 bytes"]
    end
    
    subgraph "User Data Blocks"
        BLOCK1["Block 1<br/>16 bytes"]
        CRC1["CRC-16<br/>2 bytes"]
        BLOCK2["Block 2<br/>16 bytes"]
        CRC2["CRC-16<br/>2 bytes"]
        BLOCKN["Block N<br/>≤16 bytes"]
        CRCN["CRC-16<br/>2 bytes"]
    end
    
    LH --> LHCRC
    LHCRC --> BLOCK1
    BLOCK1 --> CRC1
    CRC1 --> BLOCK2
    BLOCK2 --> CRC2
    CRC2 --> BLOCKN
    BLOCKN --> CRCN
```

The CRC calculation is implemented in `DNP3ComputeCRC` using a pre-computed lookup table based on polynomial 0x3d65. CRCs are validated by `DNP3CheckCRC`, `DNP3CheckLinkHeaderCRC`, and `DNP3CheckUserDataCRCs`.

**Sources:** [src/app-layer-dnp3.c:118-248](), [src/app-layer-dnp3.c:43-55]()

## Object and Point Decoding

### Object Structure

DNP3 objects represent different types of data in the protocol. Each object has a group and variation number that identifies its type:

```mermaid
graph TB
    OBJHEADER["DNP3ObjHeader<br/>group, variation, qualifier"]
    PREFIXCODE["Prefix Code<br/>Extracted from qualifier"]
    RANGECODE["Range Code<br/>Extracted from qualifier"]
    RANGE["Range Specification<br/>start, stop, count"]
    POINTS["List of DNP3Point"]
    
    OBJHEADER --> PREFIXCODE
    OBJHEADER --> RANGECODE
    RANGECODE --> RANGE
    RANGE --> POINTS
    PREFIXCODE -->|"Affects each point"| POINTS
    
    subgraph "Point Data"
        POINTS
        POINT1["Point 0<br/>index, prefix, size, data"]
        POINT2["Point 1<br/>index, prefix, size, data"]
        POINTN["Point N<br/>index, prefix, size, data"]
        POINTS --> POINT1
        POINTS --> POINT2
        POINTS --> POINTN
    end
```

**Sources:** [src/app-layer-dnp3.h:166-209](), [src/app-layer-dnp3.c:80-84]()

### Object Decoding Process

The parser implements specific decoders for common DNP3 object groups:

| Object Group | Description | Decoder Function |
|--------------|-------------|------------------|
| Group 1 | Binary Input | `DecodeGroup1Var*` |
| Group 2 | Binary Input Event | `DecodeGroup2Var*` |
| Group 10 | Binary Output | `DecodeGroup10Var*` |
| Group 12 | Binary Output Event | `DecodeGroup12Var*` |
| Group 20 | Binary Counter | `DecodeGroup20Var*` |
| Group 21 | Frozen Counter | `DecodeGroup21Var*` |
| Group 30 | Analog Input | `DecodeGroup30Var*` |
| Group 40 | Analog Output | `DecodeGroup40Var*` |
| Group 50 | Time and Date | `DecodeGroup50Var*` |
| Group 60 | Class Objects | `DecodeGroup60Var*` |

Objects not recognized by the parser trigger a `DNP3_DECODER_EVENT_UNKNOWN_OBJECT` event.

**Sources:** [src/app-layer-dnp3.c:686-1159](), [src/app-layer-dnp3.h:106-115]()

### Flood Protection and Limits

To prevent memory exhaustion, the parser enforces several configurable limits:

```mermaid
graph TB
    LIMITS["Configurable Limits"]
    MAXTX["dnp3_max_tx<br/>Default: 32<br/>Max unreplied requests"]
    MAXPOINTS["max_points<br/>Default: 16384<br/>Max points per message"]
    MAXOBJECTS["dnp3_max_objects<br/>Default: 2048<br/>Max objects per message"]
    
    LIMITS --> MAXTX
    LIMITS --> MAXPOINTS
    LIMITS --> MAXOBJECTS
    
    MAXTX -->|"Exceeded"| FLOODED["DNP3_DECODER_EVENT_FLOODED<br/>Set flooded flag"]
    MAXPOINTS -->|"Exceeded"| TOOMANYPOINTS["DNP3_DECODER_EVENT_TOO_MANY_POINTS"]
    MAXOBJECTS -->|"Exceeded"| TOOMANYOBJECTS["DNP3_DECODER_EVENT_TOO_MANY_OBJECTS"]
```

**Sources:** [src/app-layer-dnp3.c:86-98](), [src/app-layer-dnp3.c:518-523]()

## Transaction Management

### Request/Response Tracking

DNP3 transactions track request/response pairs:

```mermaid
stateDiagram-v2
    [*] --> RequestReceived: Client sends request
    RequestReceived --> TxCreated: DNP3TxAlloc(is_request=true)
    TxCreated --> RequestDecoded: Parse objects
    RequestDecoded --> AwaitingResponse: tx.done = 0
    AwaitingResponse --> ResponseReceived: Server sends response
    ResponseReceived --> ResponseDecoded: Parse objects, IIN
    ResponseDecoded --> TxComplete: tx.done = 1
    TxComplete --> [*]: Transaction freed
    
    RequestReceived --> FloodCheck: unreplied++
    FloodCheck --> FloodDetected: unreplied > dnp3_max_tx
    FloodDetected --> DNP3_DECODER_EVENT_FLOODED
```

The `DNP3State` maintains a list of transactions (`tx_list`) and tracks the number of unreplied requests (`unreplied`). When a response is received, `unreplied` is decremented. The flood detection mechanism sets a `flooded` flag when too many unreplied requests accumulate.

**Sources:** [src/app-layer-dnp3.c:498-525](), [src/app-layer-dnp3.h:214-234]()

### Transaction Lifecycle

```mermaid
flowchart LR
    ALLOC["DNP3TxAlloc<br/>Create transaction"]
    PARSE["Parse and populate<br/>buffer, objects, headers"]
    INSPECT["Detection engine<br/>inspects transaction"]
    LOG["Output logging<br/>EVE JSON"]
    FREE["Transaction freed<br/>when flow ends"]
    
    ALLOC --> PARSE
    PARSE --> INSPECT
    INSPECT --> LOG
    LOG --> FREE
    
    subgraph "Transaction Data"
        TXDATA["tx_data<br/>AppLayerTxData"]
        FLAGS["flags<br/>Skip inspection direction"]
        EVENTS["events<br/>Decoder events"]
    end
    
    PARSE --> TXDATA
    TXDATA --> FLAGS
    TXDATA --> EVENTS
```

Each transaction has `tx_data.flags` set to skip inspection in one direction:
- Requests: `APP_LAYER_TX_SKIP_INSPECT_TC` (skip to-client inspection)
- Responses: `APP_LAYER_TX_SKIP_INSPECT_TS` (skip to-server inspection)

**Sources:** [src/app-layer-dnp3.c:498-525](), [src/app-layer-dnp3.h:214-234]()

## Configuration

### YAML Configuration

DNP3 is configured in `suricata.yaml`:

```yaml
vars:
  address-groups:
    DNP3_SERVER: "$HOME_NET"
    DNP3_CLIENT: "$HOME_NET"
  port-groups:
    DNP3_PORTS: 20000

app-layer:
  protocols:
    dnp3:
      enabled: yes
      # Maximum number of unreplied transactions (default: 32)
      max-tx: 32
      # Maximum number of points per message (default: 16384)
      max-points: 16384
      # Maximum number of objects per message (default: 2048)
      max-objects: 2048
```

**Configuration Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `enabled` | yes | Enable/disable DNP3 parsing |
| `max-tx` | 32 | Maximum unreplied requests before flood event |
| `max-points` | 16384 | Maximum data points per message |
| `max-objects` | 2048 | Maximum objects per message |

These limits were added in Suricata 9.0 to prevent memory exhaustion from malformed or malicious traffic.

**Sources:** [suricata.yaml.in:34-46](), [doc/userguide/upgrade.rst:65-70]()

### EVE JSON Logging

DNP3 logging is configured in the EVE output section:

```yaml
outputs:
  - eve-log:
      enabled: yes
      types:
        - dnp3  # Uncomment to enable DNP3 transaction logging
```

When enabled, DNP3 transactions are logged with details about link layer, transport layer, application layer, and decoded objects.

**Sources:** [suricata.yaml.in:320]()

## Detection and Events

### Decoder Events

DNP3 generates decoder events for protocol anomalies:

| Event | Trigger | Rule SID |
|-------|---------|----------|
| `DNP3_DECODER_EVENT_FLOODED` | Too many unreplied requests | 2270000 |
| `DNP3_DECODER_EVENT_LEN_TOO_SMALL` | Length field too small | 2270001 |
| `DNP3_DECODER_EVENT_BAD_LINK_CRC` | Link layer CRC failure | 2270002 |
| `DNP3_DECODER_EVENT_BAD_TRANSPORT_CRC` | Transport layer CRC failure | 2270003 |
| `DNP3_DECODER_EVENT_UNKNOWN_OBJECT` | Unknown object group/variation | 2270004 |
| `DNP3_DECODER_EVENT_TOO_MANY_POINTS` | Exceeds max_points limit | 2270005 |
| `DNP3_DECODER_EVENT_TOO_MANY_OBJECTS` | Exceeds max_objects limit | 2270006 |

**Sources:** [src/app-layer-dnp3.h:106-115](), [rules/dnp3-events.rules:1-39](), [src/app-layer-dnp3.c:101-111]()

### Event Generation Flow

```mermaid
flowchart TB
    PARSE["Parsing DNP3 Data"]
    ANOMALY{"Anomaly<br/>Detected?"}
    SETEVENT["DNP3SetEvent<br/>or DNP3SetEventTx"]
    APPEVENT["SCAppLayerDecoderEventsSetEventRaw"]
    TXEVENTS["tx->tx_data.events"]
    STATEEVENT["dnp3->events++"]
    DETECT["Detection Engine<br/>Checks app-layer-event"]
    ALERT["Generate Alert"]
    
    PARSE --> ANOMALY
    ANOMALY -->|"Yes"| SETEVENT
    ANOMALY -->|"No"| CONTINUE["Continue Parsing"]
    SETEVENT --> APPEVENT
    APPEVENT --> TXEVENTS
    APPEVENT --> STATEEVENT
    TXEVENTS --> DETECT
    DETECT --> ALERT
```

Events are set using `DNP3SetEvent` which calls `SCAppLayerDecoderEventsSetEventRaw` and increments the state's event counter. These events can be matched in rules using the `app-layer-event` keyword.

**Sources:** [src/app-layer-dnp3.c:475-493]()

### Example Detection Rules

```
# Detect DNP3 request flood
alert dnp3 any any -> any any (
    msg:"SURICATA DNP3 Request flood detected";
    app-layer-event:dnp3.flooded;
    classtype:protocol-command-decode;
    sid:2270000;
    rev:2;
)

# Detect bad link layer CRC
alert dnp3 any any -> any any (
    msg:"SURICATA DNP3 Bad link CRC";
    app-layer-event:dnp3.bad_link_crc;
    classtype:protocol-command-decode;
    sid:2270002;
    rev:2;
)

# Detect too many points (with backoff threshold)
alert dnp3 any any -> any any (
    msg:"SURICATA DNP3 Too many points in message";
    app-layer-event:dnp3.too_many_points;
    threshold:type backoff, track by_flow, count 1, multiplier 10;
    classtype:protocol-command-decode;
    sid:2270005;
    rev:1;
)
```

**Sources:** [rules/dnp3-events.rules:7-38]()

## Parser Registration

The DNP3 parser is registered with Suricata's application layer framework:

```mermaid
graph TB
    REGISTER["RegisterDNP3Parsers"]
    APPPROTO["AppLayerProtoDetectRegisterProtocol<br/>ALPROTO_DNP3"]
    PROBINGTCP["AppLayerProtoDetectRegisterTcpProbing<br/>DNP3ProbingParser"]
    PARSERREG["AppLayerParserRegisterParser<br/>IPPROTO_TCP, ALPROTO_DNP3"]
    CALLBACKS["Register Callbacks:<br/>StateAlloc, StateFree<br/>GetTx, GetTxCnt<br/>GetEventInfo, etc."]
    
    REGISTER --> APPPROTO
    APPPROTO --> PROBINGTCP
    PROBINGTCP --> PARSERREG
    PARSERREG --> CALLBACKS
```

The probing parser (`DNP3ProbingParser`) checks for:
1. Start bytes `0x05 0x64` at the beginning
2. Valid length field (≥ 5)
3. Direction bit consistency with TCP flow direction
4. Alternatively, checks for banner containing "DNP3"

**Sources:** [src/app-layer-dnp3.c:280-329](), [src/app-layer-dnp3.c:262-275]()

---

# Page: Output and Logging System

# Output System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/output-json-alert.c](src/output-json-alert.c)
- [src/output-json-alert.h](src/output-json-alert.h)
- [src/output-json-dnp3.c](src/output-json-dnp3.c)
- [src/output-json-dnp3.h](src/output-json-dnp3.h)
- [src/output-json-dns.c](src/output-json-dns.c)
- [src/output-json-dns.h](src/output-json-dns.h)
- [src/output-json-drop.c](src/output-json-drop.c)
- [src/output-json-file.c](src/output-json-file.c)
- [src/output-json-flow.c](src/output-json-flow.c)
- [src/output-json-flow.h](src/output-json-flow.h)
- [src/output-json-http.c](src/output-json-http.c)
- [src/output-json-metadata.c](src/output-json-metadata.c)
- [src/output-json-netflow.c](src/output-json-netflow.c)
- [src/output-json-nfs.c](src/output-json-nfs.c)
- [src/output-json-smtp.c](src/output-json-smtp.c)
- [src/output-json-tls.h](src/output-json-tls.h)
- [src/output-json.c](src/output-json.c)
- [src/output-json.h](src/output-json.h)

</details>



The Output System is responsible for generating structured logs and events from Suricata's packet processing pipeline. It transforms internal packet, flow, and detection data into various output formats and delivers them to configured destinations such as files, syslog, or external systems like Redis.

For information about the core detection engine that generates alerts processed by this system, see [Detection Engine](#4). For details about packet processing that feeds into outputs, see [Packet Processing Pipeline](#3).

## Architecture Overview

The Output System is built around the EVE (Extensible Event Format) JSON logging framework, which provides a unified approach to structured event logging across all Suricata components.

```mermaid
graph TB
    subgraph "Input Sources"
        P["Packet Processing"]
        DE["Detection Engine"]
        FL["Flow Manager"]
        APP["App Layer Parsers"]
    end
    
    subgraph "Output Core"
        OJ["OutputJsonCtx"]
        OJT["OutputJsonThreadCtx"]
        SCJ["SCJsonBuilder"]
    end
    
    subgraph "Output Modules"
        OJA["output-json-alert"]
        OJF["output-json-flow"]
        OJFI["output-json-file"]
        OJN["output-json-netflow"]
        OJCUSTOM["Other Protocol Loggers"]
    end
    
    subgraph "Output Destinations"
        FILE["File Output"]
        SYSLOG["Syslog Output"]
        REDIS["Redis Output"]
        SOCKET["Unix Socket Output"]
    end
    
    P --> OJ
    DE --> OJA
    FL --> OJF
    APP --> OJFI
    
    OJ --> OJT
    OJT --> SCJ
    
    SCJ --> OJA
    SCJ --> OJF
    SCJ --> OJFI
    SCJ --> OJN
    SCJ --> OJCUSTOM
    
    OJA --> FILE
    OJF --> SYSLOG
    OJFI --> REDIS
    OJN --> SOCKET
```

**Core Output System Architecture**

The system centers around `OutputJsonCtx` which manages global output configuration and `OutputJsonThreadCtx` which handles per-thread output processing using `SCJsonBuilder` for JSON construction.

Sources: `src/output-json.h:75-89`, `src/output-json.c:27-94`

## EVE JSON Output Format

EVE JSON is the primary structured output format that provides consistent event logging across all Suricata components. Each event contains common fields plus event-type-specific data.

```mermaid
graph LR
    subgraph "Common EVE Fields"
        TS["timestamp"]
        FID["flow_id"]
        ET["event_type"]
        TUPLE["Network Tuple<br/>src_ip, dest_ip<br/>src_port, dest_port<br/>proto"]
    end
    
    subgraph "Event-Specific Data"
        ALERT["alert: {...}"]
        HTTP["http: {...}"]
        DNS["dns: {...}"]
        FLOW["flow: {...}"]
        FILES["files: [...]"]
    end
    
    subgraph "Optional Metadata"
        META["metadata: {...}"]
        PKTVARS["pktvars: [...]"]
        FLOWVARS["flowvars: [...]"]
        COMM["community_id"]
    end
    
    TS --> ALERT
    FID --> HTTP
    ET --> DNS
    TUPLE --> FLOW
    
    META --> FILES
    PKTVARS --> FILES
    FLOWVARS --> FILES
    COMM --> FILES
```

**EVE JSON Event Structure**

All EVE events share common correlation fields like `flow_id` for linking related events, with event-specific data structures defined in the JSON schema.

Sources: `etc/schema.json:1-50`, `doc/userguide/output/eve/eve-json-format.rst:38-150`

## Output Module Processing Pipeline

The output system follows a consistent processing pattern where packet/flow data is transformed into JSON events through specialized output modules.

```mermaid
sequenceDiagram
    participant P as "Packet/Flow Data"
    participant OM as "Output Module"
    participant JB as "SCJsonBuilder"
    participant OTC as "OutputJsonThreadCtx"
    participant DEST as "Output Destination"
    
    P->>OM: Event Data
    OM->>JB: CreateEveHeader()
    OM->>JB: Add Event-Specific Fields
    OM->>JB: EveAddCommonOptions()
    JB->>OTC: Built JSON Object
    OTC->>DEST: OutputJsonBuilderBuffer()
    DEST->>DEST: Write to File/Syslog/Redis
```

**Output Processing Flow**

Each output module follows this pattern: create EVE header, add specific event data, include common metadata, then buffer and write to the configured destination.

Sources: `src/output-json.c:414-432`, `src/output-json-alert.c:202-276`

## Output Types and Event Modules

Suricata generates different types of structured events, each handled by specialized output modules that format the data appropriately.

| Event Type | Module | Key Data Structures | Purpose |
|------------|--------|-------------------|---------|
| `alert` | `output-json-alert.c` | `PacketAlert`, `Signature` | Detection rule matches |
| `flow` | `output-json-flow.c` | `Flow`, `TcpSession` | Network flow summaries |
| `http` | `output-json-http.c` | `htp_tx_t` | HTTP transaction logs |
| `dns` | `output-json-dns.c` | DNS parser state | DNS query/response logs |
| `tls` | `output-json-tls.c` | TLS parser state | TLS handshake metadata |
| `ssh` | `output-json-ssh.c` | SSH parser state | SSH connection metadata |
| `fileinfo` | `output-json-file.c` | `File` | File transfer metadata |
| `netflow` | `output-json-netflow.c` | `Flow` | Unidirectional flow records |

**Event Type Classification**

Each event type has a dedicated module that understands the specific data structures and formats them into consistent JSON output.

Sources: `src/output-json-alert.c:99-106`, `src/output-json-flow.c:56-176`, `src/output-json-file.c:70-84`

## Output Destinations and Configuration

The output system supports multiple destination types configured through the `suricata.yaml` file under the `outputs` section.

```mermaid
graph TB
    subgraph "Configuration"
        YAML["suricata.yaml<br/>outputs section"]
        EVE["eve-log config"]
    end
    
    subgraph "Output Context Creation"
        OIC["OutputJsonInitCtx()"]
        LFC["LogFileCtx"]
        OJC["OutputJsonCtx"]
    end
    
    subgraph "Destination Types"
        REG["filetype: regular<br/>→ File Output"]
        SYSL["filetype: syslog<br/>→ Syslog Output"]
        REDIS["filetype: redis<br/>→ Redis Output"]
        UDS["filetype: unix_dgram<br/>→ Unix Socket"]
    end
    
    YAML --> EVE
    EVE --> OIC
    OIC --> LFC
    LFC --> OJC
    
    OJC --> REG
    OJC --> SYSL
    OJC --> REDIS
    OJC --> UDS
```

**Output Destination Configuration**

The output system maps YAML configuration to appropriate destination handlers through `LogFileCtx` and `OutputJsonCtx` structures.

### Key Configuration Options

```yaml
outputs:
  - eve-log:
      enabled: yes
      filetype: regular  # regular|syslog|unix_dgram|unix_stream|redis
      filename: eve.json
      buffer-size: 0     # bytes of buffering
      types:
        - alert
        - http
        - dns
        - flow
```

Sources: `suricata.yaml.in:88-179`, `src/output-json.c:75-94`, `doc/userguide/partials/eve-log.yaml:1-53`

## Threading and Buffer Management

The output system uses per-thread contexts to handle concurrent event generation while maintaining consistent output formatting.

```mermaid
graph TB
    subgraph "Global Context"
        OJC["OutputJsonCtx<br/>Global Config"]
        LFC["LogFileCtx<br/>File Handle"]
    end
    
    subgraph "Thread Context"
        OJT1["OutputJsonThreadCtx<br/>Thread 1"]
        OJT2["OutputJsonThreadCtx<br/>Thread 2"]
        OJTN["OutputJsonThreadCtx<br/>Thread N"]
    end
    
    subgraph "Memory Buffers"
        MB1["MemBuffer<br/>Thread 1"]
        MB2["MemBuffer<br/>Thread 2"]
        MBN["MemBuffer<br/>Thread N"]
    end
    
    subgraph "Output Processing"
        JLT1["JsonLogThreadInit()"]
        OJB1["OutputJsonBuilderBuffer()"]
        FLUSH1["OutputJsonLogFlush()"]
    end
    
    OJC --> OJT1
    OJC --> OJT2
    OJC --> OJTN
    
    OJT1 --> MB1
    OJT2 --> MB2
    OJTN --> MBN
    
    OJT1 --> JLT1
    MB1 --> OJB1
    OJB1 --> FLUSH1
```

**Threading and Buffer Architecture**

Each thread maintains its own `OutputJsonThreadCtx` and `MemBuffer` to avoid locking contention while writing to shared output destinations.

### Buffer Management Functions

- `CreateEveThreadCtx()` - Initialize per-thread output context
- `OutputJsonBuilderBuffer()` - Buffer JSON events for writing
- `OutputJsonLogFlush()` - Flush buffered events to destination
- `FreeEveThreadCtx()` - Clean up thread resources

Sources: `src/output-json.c:106-118`, `src/output-json.h:83-89`, `src/output-json.c:441-468`

## Common Metadata and Enrichment

The output system automatically enriches events with common metadata to provide context and enable correlation across different event types.

```mermaid
graph LR
    subgraph "Packet Context"
        PKT["Packet"]
        FLOW["Flow"]
        PKTVAR["PktVar"]
        FLOWVAR["FlowVar"]
    end
    
    subgraph "Common Metadata"
        ETHER["Ethernet Headers"]
        COMMID["Community ID"]
        XFF["X-Forwarded-For"]
        TENANT["Tenant ID"]
    end
    
    subgraph "Metadata Functions"
        EAM["EveAddMetadata()"]
        EACO["EveAddCommonOptions()"]
        CEFI["CreateEveFlowId()"]
    end
    
    PKT --> EAM
    FLOW --> EACO
    PKTVAR --> EAM
    FLOWVAR --> EAM
    
    EAM --> ETHER
    EACO --> COMMID
    CEFI --> XFF
    FLOW --> TENANT
```

**Metadata Enrichment Process**

Common metadata is automatically added to events through functions like `EveAddMetadata()` and `EveAddCommonOptions()` to ensure consistent enrichment across all event types.

### Metadata Sources

- **Packet Variables**: Custom packet-level metadata from rules
- **Flow Variables**: Per-flow state and custom data
- **Community ID**: Standardized flow correlation identifier
- **Ethernet**: Layer 2 addressing when available
- **XFF Support**: HTTP X-Forwarded-For header processing

Sources: `src/output-json.c:391-432`, `src/output-json.c:184-412`, `suricata.yaml.in:148-177`

---

# Page: Output Architecture

# Output Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lib/simple/main.c](examples/lib/simple/main.c)
- [src/main.c](src/main.c)
- [src/output-json-alert.c](src/output-json-alert.c)
- [src/output-json-alert.h](src/output-json-alert.h)
- [src/output-json-dnp3.c](src/output-json-dnp3.c)
- [src/output-json-dnp3.h](src/output-json-dnp3.h)
- [src/output-json-dns.c](src/output-json-dns.c)
- [src/output-json-dns.h](src/output-json-dns.h)
- [src/output-json-drop.c](src/output-json-drop.c)
- [src/output-json-file.c](src/output-json-file.c)
- [src/output-json-flow.c](src/output-json-flow.c)
- [src/output-json-flow.h](src/output-json-flow.h)
- [src/output-json-http.c](src/output-json-http.c)
- [src/output-json-metadata.c](src/output-json-metadata.c)
- [src/output-json-netflow.c](src/output-json-netflow.c)
- [src/output-json-nfs.c](src/output-json-nfs.c)
- [src/output-json-smtp.c](src/output-json-smtp.c)
- [src/output-json-tls.h](src/output-json-tls.h)
- [src/output-json.c](src/output-json.c)
- [src/output-json.h](src/output-json.h)
- [src/runmodes.c](src/runmodes.c)
- [src/runmodes.h](src/runmodes.h)
- [src/suricata.c](src/suricata.c)
- [src/suricata.h](src/suricata.h)
- [src/tm-modules.c](src/tm-modules.c)
- [src/tm-threads-common.h](src/tm-threads-common.h)
- [src/util-running-modes.c](src/util-running-modes.c)
- [src/util-running-modes.h](src/util-running-modes.h)

</details>



## Purpose and Scope

This page documents the output module architecture in Suricata, including the registration system, context hierarchy, thread initialization, and the different types of output loggers (packet, transaction, flow, stats, and file loggers). This architecture enables flexible, extensible logging of detection events, protocol data, and flow information.

For details on the EVE JSON format itself, see [EVE JSON Output Format](#6.2). For protocol-specific logging details, see [Protocol-Specific Logging](#6.3).

## Architecture Overview

Suricata's output system is designed as a modular, pluggable architecture where output modules register themselves during engine initialization and are called at various points in the packet processing pipeline.

### Output Module Lifecycle

```mermaid
flowchart TB
    subgraph "Engine Initialization"
        INIT["Engine Init"] --> REGISTER["OutputRegisterModule()<br/>Register output modules"]
        REGISTER --> LOADCONF["Load Configuration<br/>suricata.yaml"]
    end
    
    subgraph "Output Initialization"
        LOADCONF --> MODULEINIT["Module InitCtx()<br/>Parse config, create OutputCtx"]
        MODULEINIT --> OUTPUTCTX["OutputCtx<br/>Global module context"]
        OUTPUTCTX --> ADDLIST["Add to output_free_list<br/>For cleanup on shutdown"]
    end
    
    subgraph "Thread Spawn"
        ADDLIST --> THREADVARS["ThreadVars created<br/>For each worker thread"]
        THREADVARS --> THREADINIT["Module ThreadInit()<br/>Per-thread setup"]
        THREADINIT --> THREADCTX["Thread Context<br/>Per-thread state"]
    end
    
    subgraph "Runtime Logging"
        THREADCTX --> DETECTENG["Detection Engine<br/>Packet processing"]
        DETECTENG --> CALLBACK["Logger Callback<br/>PacketLogFunc/TxLogFunc/FlowLogFunc"]
        CALLBACK --> BUFFER["OutputJsonBuilderBuffer()<br/>Write to output"]
        BUFFER --> FILE["LogFileCtx<br/>File/Redis/Syslog"]
    end
    
    subgraph "Shutdown"
        FILE --> FLUSH["OutputJsonFlush()"]
        FLUSH --> THREADDEINIT["Module ThreadDeinit()"]
        THREADDEINIT --> CTXDEINIT["DeInit OutputCtx"]
        CTXDEINIT --> CLEANUP["RunOutputFreeList()"]
    end
    
    style REGISTER fill:#f9f9f9
    style THREADCTX fill:#f9f9f9
    style CALLBACK fill:#f9f9f9
```

**Output Module Lifecycle Diagram**: Shows the complete lifecycle from registration through runtime to shutdown.

Sources: [src/runmodes.c:612-653](), [src/output-json.c:83-94](), [src/runmodes.c:527-538]()

## Output Context Hierarchy

The output system uses a hierarchical context structure to manage global configuration, per-module settings, and per-thread state.

```mermaid
flowchart TB
    subgraph "Global Contexts"
        OUTPUTCTX["OutputCtx<br/>Generic output context<br/>void *data, DeInit callback"]
        OUTPUTJSONCTX["OutputJsonCtx<br/>JSON/EVE output context<br/>LogFileCtx, json_out type, cfg"]
        
        OUTPUTCTX -->|"data points to"| OUTPUTJSONCTX
    end
    
    subgraph "Module-Specific Contexts"
        ALERTCTX["AlertJsonOutputCtx<br/>file_ctx, flags, xff_cfg<br/>eve_ctx, payload_buffer_size"]
        HTTPCTX["LogHttpFileCtx<br/>flags, fields, xff_cfg<br/>eve_ctx"]
        DNSCTX["LogDnsFileCtx<br/>flags, version, eve_ctx"]
        FILECTX["OutputFileCtx<br/>file_cnt, xff_cfg, eve_ctx"]
        FLOWCTX["OutputFlowLoggerCtx<br/>flags, eve_ctx"]
    end
    
    OUTPUTJSONCTX -.->|"parent_ctx"| ALERTCTX
    OUTPUTJSONCTX -.->|"parent_ctx"| HTTPCTX
    OUTPUTJSONCTX -.->|"parent_ctx"| DNSCTX
    OUTPUTJSONCTX -.->|"parent_ctx"| FILECTX
    OUTPUTJSONCTX -.->|"parent_ctx"| FLOWCTX
    
    subgraph "Per-Thread Contexts"
        OUTPUTJSONTHREAD["OutputJsonThreadCtx<br/>OutputJsonCtx *ctx<br/>LogFileCtx *file_ctx<br/>MemBuffer *buffer"]
        ALERTTHREAD["JsonAlertLogThread<br/>AlertJsonOutputCtx *json_output_ctx<br/>OutputJsonThreadCtx *ctx<br/>MemBuffer *payload_buffer"]
        HTTPTHREAD["JsonHttpLogThread<br/>LogHttpFileCtx *httplog_ctx<br/>OutputJsonThreadCtx *ctx"]
    end
    
    ALERTCTX -->|"ThreadInit creates"| ALERTTHREAD
    HTTPCTX -->|"ThreadInit creates"| HTTPTHREAD
    OUTPUTJSONCTX -->|"CreateEveThreadCtx"| OUTPUTJSONTHREAD
    
    ALERTTHREAD -.->|"contains"| OUTPUTJSONTHREAD
    HTTPTHREAD -.->|"contains"| OUTPUTJSONTHREAD
    
    subgraph "Shared Resources"
        LOGFILECTX["LogFileCtx<br/>File handle, mutex, Redis/syslog"]
    end
    
    OUTPUTJSONCTX -->|"file_ctx"| LOGFILECTX
    OUTPUTJSONTHREAD -->|"file_ctx"| LOGFILECTX
```

**Output Context Hierarchy**: Shows the relationship between global, module-specific, and per-thread contexts.

Sources: [src/output-json.h:64-88](), [src/output-json-alert.c:99-112](), [src/output-json-http.c:56-68](), [src/output-json-dns.c:241-250](), [src/output-json-file.c:70-80]()

### Context Structure Details

| Context Type | Purpose | Key Fields | Lifecycle |
|--------------|---------|------------|-----------|
| `OutputCtx` | Generic output module context | `data` (void*), `DeInit` callback | Created during module init, freed at shutdown |
| `OutputJsonCtx` | JSON/EVE output context | `file_ctx`, `json_out`, `cfg`, `xff_cfg` | Created by `OutputJsonInitCtx()`, shared across modules |
| `OutputJsonThreadCtx` | Per-thread JSON context | `ctx`, `file_ctx`, `buffer` | Created per worker thread via `CreateEveThreadCtx()` |
| Module-specific (e.g., `AlertJsonOutputCtx`) | Module configuration | Module flags, options, parent references | Created during module init |
| Thread-specific (e.g., `JsonAlertLogThread`) | Per-thread module state | Module ctx pointer, thread ctx, buffers | Created per worker thread |

Sources: [src/output.h](), [src/output-json.h:64-88]()

## Output Module Types

Suricata supports five primary types of output loggers, each designed for different logging scenarios.

### Logger Type Registration

```mermaid
flowchart LR
    subgraph "Logger Registration Functions"
        PACKET["SCOutputRegisterPacketLogger()<br/>PacketLogFunc callback"]
        TX["SCOutputRegisterTxLogger()<br/>TxLogFunc callback"]
        FLOW["SCOutputRegisterFlowLogger()<br/>FlowLogFunc callback"]
        FILE["SCOutputRegisterFileLogger()<br/>FileLogFunc callback"]
        FILEDATA["SCOutputRegisterFiledataLogger()<br/>FiledataLogFunc callback"]
        STATS["OutputRegisterStatsLogger()<br/>StatsLogFunc callback"]
    end
    
    subgraph "Logger Lists"
        PACKETLIST["packet_loggers list<br/>Per logger_id"]
        TXLIST["tx_loggers list<br/>Per logger_id + alproto"]
        FLOWLIST["flow_loggers list"]
        FILELIST["file_loggers list"]
        FILEDATALIST["filedata_loggers list"]
        STATSLIST["stats_loggers list"]
    end
    
    PACKET --> PACKETLIST
    TX --> TXLIST
    FLOW --> FLOWLIST
    FILE --> FILELIST
    FILEDATA --> FILEDATALIST
    STATS --> STATSLIST
    
    subgraph "Runtime Invocation"
        ALERTPKT["Alert on packet<br/>Calls packet loggers"]
        APPTX["App-layer transaction<br/>Calls tx loggers"]
        FLOWEND["Flow timeout/end<br/>Calls flow loggers"]
        FILECLOSE["File complete<br/>Calls file loggers"]
    end
    
    PACKETLIST -.->|"OutputLoggerLog()"| ALERTPKT
    TXLIST -.->|"OutputTxLog()"| APPTX
    FLOWLIST -.->|"OutputFlowLog()"| FLOWEND
    FILELIST -.->|"OutputFileLog()"| FILECLOSE
```

**Logger Type Registration and Invocation**: Shows how different logger types are registered and invoked.

Sources: [src/runmodes.c:612-653](), [src/output.h]()

### 1. Packet Loggers

Packet loggers are invoked for each packet that triggers a specific condition (e.g., alert, drop). They log packet-level information.

**Examples**: Alert logger, drop logger, packet capture logger

**Callback Signature**: `int (*PacketLogFunc)(ThreadVars *, void *thread_data, const Packet *)`

**Key Characteristics**:
- Invoked in the packet processing path
- Can have a condition function (`PacketConditionFunc`) to filter when logging occurs
- Registered with a `logger_id` (e.g., `LOGGER_ALERT`, `LOGGER_DROP`)

**Registration Example from Alert Logger**:
```
SCOutputRegisterPacketLogger(LOGGER_ALERT, "JsonAlertLog", 
    JsonAlertLogger, JsonAlertLogCondition, ...);
```

Sources: [src/output-json-alert.c:857-926](), [src/output-json-drop.c:240-282]()

### 2. Transaction Loggers

Transaction loggers are invoked for application-layer transactions (e.g., HTTP request/response, DNS query/answer, SMTP transaction).

**Examples**: HTTP logger, DNS logger, SMTP logger, TLS logger

**Callback Signature**: `int (*TxLogFunc)(ThreadVars *, void *thread_data, const Packet *, Flow *, void *alstate, void *txptr, uint64_t tx_id)`

**Key Characteristics**:
- Invoked when application-layer transactions reach a specific progress state
- Registered per protocol (`alproto`) with progress indicators (`tc_log_progress`, `ts_log_progress`)
- Can have a condition function (`TxLogCondition`) to filter transactions

**Registration Example from HTTP Logger**:
```
SCOutputRegisterTxLogger(LOGGER_HTTP, "JsonHttpLog", ALPROTO_HTTP1,
    JsonHttpLogger, OutputCtx, TC_PROGRESS, TS_PROGRESS, ...);
```

Sources: [src/output-json-http.c:692-762](), [src/output-json-dns.c:345-458](), [src/output-json-smtp.c]()

### 3. Flow Loggers

Flow loggers are invoked when a flow ends (due to timeout, connection close, or emergency cleanup).

**Examples**: Flow logger, netflow logger

**Callback Signature**: `int (*FlowLogFunc)(ThreadVars *, void *thread_data, Flow *)`

**Key Characteristics**:
- Invoked outside the packet processing path (by Flow Manager thread)
- Log aggregated flow-level information
- Do not have access to packet data

**Registration Example**:
```
SCOutputRegisterFlowLogger("JsonFlowLog", JsonFlowLogger, ...);
```

Sources: [src/output-json-flow.c:285-389](), [src/output-json-netflow.c:180-281]()

### 4. File Loggers

File loggers are invoked when file metadata is available (e.g., file extracted from HTTP, SMTP, SMB).

**Examples**: File info logger

**Callback Signature**: `int (*FileLogFunc)(ThreadVars *, void *thread_data, const Packet *, const File *, void *tx, uint64_t tx_id, uint8_t dir)`

**Key Characteristics**:
- Invoked for each file tracked by Suricata
- Logs file metadata (name, size, MD5, SHA1, SHA256, magic type, etc.)
- Can log before file is fully received

Sources: [src/output-json-file.c:216-241]()

### 5. Filedata Loggers

Filedata loggers are invoked to log actual file content (for file extraction/storage).

**Examples**: Filestore logger

**Callback Signature**: `int (*FiledataLogFunc)(ThreadVars *, void *thread_data, const Packet *, const File *, const uint8_t *data, uint32_t data_len, uint8_t flags, uint8_t dir)`

**Key Characteristics**:
- Invoked for file data chunks
- Enables storing extracted files to disk
- Registered separately from file metadata loggers

Sources: [src/runmodes.c:645-649]()

### 6. Stats Loggers

Stats loggers are invoked periodically to log engine statistics.

**Examples**: Stats logger

**Callback Signature**: `int (*StatsLogFunc)(ThreadVars *, void *thread_data, const StatsTable *)`

**Key Characteristics**:
- Invoked on a timer (not in packet path)
- Logs counters, performance metrics, etc.

Sources: [src/runmodes.c:621-626]()

## Module Registration and Initialization

### Registration Process

Output modules register themselves during engine initialization using `OutputRegisterModule()`.

```mermaid
sequenceDiagram
    participant Engine as Suricata Engine
    participant Module as Output Module
    participant Registry as Module Registry
    participant Config as Config System
    
    Engine->>Module: Call module registration function<br/>(e.g., OutputJsonRegister)
    Module->>Registry: OutputRegisterModule()<br/>("eve-log", "eve-log", InitCtx)
    Note over Registry: Store module info:<br/>name, conf_name, InitCtx callback
    
    Engine->>Config: Load suricata.yaml
    Config->>Config: Find "outputs" section
    
    loop For each enabled output
        Config->>Registry: Look up module by conf_name
        Registry->>Module: Call InitCtx(conf_node)
        Module->>Module: Parse configuration
        Module->>Module: Create OutputCtx
        Module->>Module: Allocate module-specific context
        Module-->>Config: Return OutputCtx
        Config->>Engine: Register with output system
    end
```

**Module Registration Sequence**: Shows how output modules register and initialize.

Sources: [src/output-json.c:83-94](), [src/runmodes.c:612-653]()

### Initialization Functions

Each output module provides several key functions:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `InitCtx` | Parse configuration, create module context | `OutputInitResult` |
| `ThreadInit` | Create per-thread context | `TmEcode` |
| `ThreadDeinit` | Free per-thread context | `TmEcode` |
| `DeInit` (in OutputCtx) | Free global module context | `void` |

**Example from Alert Logger**:

```
OutputRegisterModule("JsonAlertLog", "alert", OutputJsonLogInitSub);
// Where OutputJsonLogInitSub creates AlertJsonOutputCtx
```

Sources: [src/output-json-alert.c:857-926](), [src/output-json.c:104-106]()

### SetupOutput Function

The `SetupOutput()` function in [src/runmodes.c:612-653]() bridges module registration to runtime operation:

```mermaid
flowchart TB
    SETUP["SetupOutput()<br/>(name, module, output_ctx, logger_bits)"]
    
    SETUP --> CHECK1{Has FlowLogFunc?}
    CHECK1 -->|Yes| FLOW["SCOutputRegisterFlowLogger()<br/>Register as flow logger<br/>SKIP packet path"]
    CHECK1 -->|No| CHECK2{Has StatsLogFunc?}
    
    CHECK2 -->|Yes| STATS["OutputRegisterStatsLogger()<br/>Register as stats logger<br/>SKIP packet path"]
    CHECK2 -->|No| CHECK3{Has PacketLogFunc?}
    
    CHECK3 -->|Yes| PACKET["SCOutputRegisterPacketLogger()<br/>logger_id, name, callback<br/>PacketConditionFunc"]
    CHECK3 -->|No| CHECK4{Has TxLogFunc?}
    
    CHECK4 -->|Yes| TX["SCOutputRegisterTxLogger()<br/>logger_id, name, alproto<br/>tc/ts_log_progress, TxLogCondition<br/>Update logger_bits array"]
    CHECK4 -->|No| CHECK5{Has FiledataLogFunc?}
    
    CHECK5 -->|Yes| FILEDATA["SCOutputRegisterFiledataLogger()<br/>logger_id, name, callback<br/>Increment filedata_logger_count"]
    CHECK5 -->|No| CHECK6{Has FileLogFunc?}
    
    CHECK6 -->|Yes| FILE["SCOutputRegisterFileLogger()<br/>logger_id, name, callback<br/>Increment file_logger_count"]
    
    FLOW --> END["Module registered<br/>in appropriate list"]
    STATS --> END
    PACKET --> END
    TX --> END
    FILEDATA --> END
    FILE --> END
    
    style SETUP fill:#f9f9f9
```

**SetupOutput Function Flow**: Determines logger type and registers appropriately.

Sources: [src/runmodes.c:612-653]()

## Thread Initialization

Each worker thread initializes its own instance of output contexts to avoid synchronization overhead.

### Thread Context Creation

```mermaid
sequenceDiagram
    participant TM as Thread Manager
    participant Worker as Worker Thread
    participant Module as Output Module
    participant EVE as EVE Common
    
    TM->>Worker: Create ThreadVars
    
    Worker->>Module: ThreadInit(initdata)
    Note over Module: initdata is OutputCtx
    
    Module->>Module: Allocate thread context<br/>(e.g., JsonAlertLogThread)
    Module->>Module: Store pointer to OutputCtx
    
    Module->>EVE: CreateEveThreadCtx(tv, OutputJsonCtx)
    EVE->>EVE: Allocate OutputJsonThreadCtx
    EVE->>EVE: Copy file_ctx pointer
    EVE->>EVE: Allocate MemBuffer for JSON
    EVE-->>Module: Return OutputJsonThreadCtx*
    
    Module->>Module: Store OutputJsonThreadCtx in thread context
    Module->>Module: Allocate module-specific buffers<br/>(e.g., payload_buffer)
    
    Module-->>Worker: Return thread context pointer
    Worker->>Worker: Store in ThreadVars.thread_data
```

**Thread Context Initialization**: Shows thread-specific setup for output modules.

Sources: [src/output-json-alert.c:860-885](), [src/output-json.c:116-117]()

### Memory Buffer Management

Each thread maintains its own `MemBuffer` for building JSON output to avoid lock contention:

- **OutputJsonThreadCtx.buffer**: Main JSON building buffer
- **Module-specific buffers**: Additional buffers for payload data, etc. (e.g., `JsonAlertLogThread.payload_buffer`)

When buffer grows beyond capacity, it expands automatically via `MemBufferExpand()`.

Sources: [src/output-json.c:83-88](), [src/output-json-alert.c:108-112]()

## Runtime Output Flow

### Packet Logger Flow

```mermaid
flowchart TB
    DETECT["Detection Engine<br/>Packet has alert"]
    
    DETECT --> ITER["Iterate packet_loggers<br/>For LOGGER_ALERT"]
    
    ITER --> COND{PacketConditionFunc?}
    COND -->|Yes| CHECKCOND["Check condition<br/>(e.g., alert present?)"]
    CHECKCOND -->|Pass| CALL
    COND -->|No| CALL["PacketLogFunc(tv, thread_data, p)"]
    CHECKCOND -->|Fail| SKIP["Skip logger"]
    
    CALL --> MODULE["JsonAlertLogger"]
    
    MODULE --> LOOP["Loop through p.alerts.alerts[]"]
    LOOP --> BUILD["CreateEveHeader()<br/>Build JSON object"]
    BUILD --> ALERTHEAD["AlertJsonHeader()<br/>Add alert fields"]
    ALERTHEAD --> APPL["Add app-layer data<br/>AlertAddAppLayer()"]
    APPL --> PAYLOAD["Add payload<br/>AlertAddPayload()"]
    PAYLOAD --> FRAME["Add frame data<br/>AlertAddFrame()"]
    FRAME --> SCJB["SCJbFree(jb)"]
    
    BUILD --> BUFFER["OutputJsonBuilderBuffer()<br/>(tv, p, f, jb, ctx)"]
    BUFFER --> SCJB2["SCJsonBuilder to string"]
    SCJB2 --> WRITE["Write to LogFileCtx<br/>(file/redis/syslog)"]
    WRITE --> FLUSH{Need flush?}
    FLUSH -->|Yes| DOFLUSH["OutputJsonFlush()"]
    FLUSH -->|No| NEXT["Next logger"]
    
    DOFLUSH --> NEXT
    SKIP --> NEXT
    SCJB --> NEXT
```

**Packet Logger Execution Flow**: Shows how packet loggers are invoked and execute.

Sources: [src/output-json-alert.c:645-809](), [src/output-json.c:101-102]()

### Transaction Logger Flow

Transaction loggers are invoked by the application layer parser when transactions reach specific progress states.

```mermaid
flowchart TB
    APPL["App-layer parser<br/>Transaction state update"]
    
    APPL --> CHECK["Check transaction progress<br/>(ToServer/ToClient)"]
    CHECK --> READY{Progress >= log_progress?}
    READY -->|No| SKIP["Skip - not ready"]
    READY -->|Yes| GETLOGGERS["Get tx_loggers for<br/>logger_bits[alproto]"]
    
    GETLOGGERS --> ITER["Iterate registered<br/>transaction loggers"]
    
    ITER --> COND{TxLogCondition?}
    COND -->|Yes| CHECKCOND["Check condition<br/>(e.g., specific tx type?)"]
    CHECKCOND -->|Pass| CALL
    COND -->|No| CALL["TxLogFunc(tv, thread_data, p, f,<br/>alstate, txptr, tx_id)"]
    CHECKCOND -->|Fail| NEXT
    
    CALL --> MODULE["JsonHttpLogger/JsonDnsLogger/etc"]
    
    MODULE --> HEADER["CreateEveHeader()<br/>Build JSON object"]
    HEADER --> PROTO["Add protocol-specific data<br/>(HTTP/DNS/SMTP/etc)"]
    PROTO --> BUFFER["OutputJsonBuilderBuffer()"]
    BUFFER --> WRITE["Write to LogFileCtx"]
    WRITE --> NEXT["Next logger"]
    
    SKIP --> END["Done"]
    NEXT --> END
```

**Transaction Logger Execution Flow**: Shows how transaction loggers are invoked when app-layer transactions are ready.

Sources: [src/output-json-http.c:611-691](), [src/output-json-dns.c:407-458]()

### Flow Logger Flow

Flow loggers are invoked by the Flow Manager thread when flows are being cleaned up.

```mermaid
flowchart TB
    FLOWMGR["Flow Manager Thread<br/>Flow timeout or cleanup"]
    
    FLOWMGR --> GETLOGGERS["Get registered flow loggers"]
    GETLOGGERS --> ITER["Iterate flow_loggers list"]
    
    ITER --> CALL["FlowLogFunc(tv, thread_data, flow)"]
    
    CALL --> MODULE["JsonFlowLogger"]
    
    MODULE --> HEADER["CreateEveHeaderFromFlow()<br/>Build JSON with flow 5-tuple"]
    HEADER --> APPROTO["EveAddAppProto()<br/>Add app_proto info"]
    APPROTO --> FLOWOBJ["Open 'flow' object"]
    FLOWOBJ --> FLOWDATA["EveAddFlow()<br/>Add pkts/bytes stats"]
    FLOWDATA --> STATE["Add flow state<br/>(new/established/closed)"]
    STATE --> REASON["Add end reason<br/>(timeout/forced/shutdown)"]
    REASON --> TCP{TCP flow?}
    
    TCP -->|Yes| TCPDATA["Add TCP-specific data<br/>state, flags, stream gaps"]
    TCP -->|No| CLOSE
    
    TCPDATA --> CLOSE["Close 'flow' object"]
    CLOSE --> META["EveAddMetadata()<br/>Add flowvars/flowbits"]
    META --> BUFFER["OutputJsonBuilderBuffer()"]
    BUFFER --> WRITE["Write to LogFileCtx"]
    WRITE --> NEXT["Next logger"]
```

**Flow Logger Execution Flow**: Shows how flow loggers are invoked at flow end.

Sources: [src/output-json-flow.c:285-389]()

## EVE JSON Output Integration

All JSON-based output modules in Suricata use the EVE (Extensible Event Format) system, which provides common functionality:

### Common EVE Functions

| Function | Purpose | Used By |
|----------|---------|---------|
| `CreateEveHeader()` | Create base JSON with timestamp, flow_id, addresses | All JSON loggers |
| `CreateEveFlowId()` | Add flow_id and parent_id | All JSON loggers |
| `EveAddCommonOptions()` | Add metadata, community_id, ethernet, etc. | All JSON loggers |
| `EveAddAppProto()` | Add app_proto, app_proto_ts, app_proto_tc | Flow, alert loggers |
| `EveAddFlow()` | Add flow statistics (pkts/bytes) | Flow, alert loggers |
| `EveAddMetadata()` | Add flowvars, flowbits, pktvars | All JSON loggers |
| `EveFileInfo()` | Add file metadata | File, alert loggers |
| `EvePacket()` | Add base64-encoded packet | Alert, drop loggers |
| `OutputJsonBuilderBuffer()` | Convert SCJsonBuilder to string and write | All JSON loggers |

Sources: [src/output-json.c:96-446](), [src/output-json.h:92-119]()

### SCJsonBuilder API

Suricata uses `SCJsonBuilder` (a wrapper around Jansson) for building JSON:

```
SCJsonBuilder *js = CreateEveHeader(p, dir, "alert", &addr, eve_ctx);
SCJbSetString(js, "field", "value");
SCJbSetUint(js, "count", 42);
SCJbOpenObject(js, "sub_object");
  SCJbSetBool(js, "flag", true);
SCJbClose(js);
OutputJsonBuilderBuffer(tv, p, f, js, ctx);
SCJbFree(js);
```

Sources: [src/output-json-alert.c:696-794]()

## Configuration and Setup

### YAML Configuration Structure

Output modules are configured in `suricata.yaml` under the `outputs` section:

```yaml
outputs:
  - eve-log:
      enabled: yes
      filetype: regular
      filename: eve.json
      types:
        - alert:
            payload: yes
            payload-buffer-size: 4kb
            payload-printable: yes
            packet: yes
            metadata: yes
            http-body: yes
        - http:
            extended: yes
        - dns:
            query: yes
            answer: yes
        - flow
        - drop
```

Each output type (alert, http, dns, etc.) is a separate module registered via `OutputJsonLogInitSub()`.

Sources: [src/output-json-alert.c:857-926](), [src/output-json-http.c:692-762]()

### Module-Specific Initialization

Each JSON output module:
1. Parses its configuration from the YAML node
2. Creates a module-specific context (e.g., `AlertJsonOutputCtx`)
3. Stores a reference to the parent `OutputJsonCtx`
4. Registers logger callbacks via `SetupOutput()`

Sources: [src/output-json-alert.c:857-926](), [src/runmodes.c:612-653]()

## Output Module Examples

### Alert Logger Architecture

```mermaid
flowchart TB
    subgraph "Alert Logger Components"
        ALERTCTX["AlertJsonOutputCtx<br/>flags, payload_buffer_size<br/>xff_cfg, eve_ctx"]
        ALERTTHREAD["JsonAlertLogThread<br/>json_output_ctx, ctx<br/>payload_buffer"]
        
        ALERTCTX -->|"ThreadInit"| ALERTTHREAD
    end
    
    subgraph "Alert Logging Process"
        PACKET["Packet with alerts"] --> LOOP["Loop p.alerts.alerts[]"]
        LOOP --> ADDR["JsonAddrInfoInit()<br/>Extract 5-tuple"]
        ADDR --> XFF["Check X-Forwarded-For<br/>HttpXFFGetIPFromTx()"]
        XFF --> HEADER["CreateEveHeader()<br/>timestamp, flow_id, addrs"]
        HEADER --> ALERTDATA["AlertJsonHeader()<br/>action, gid, sid, msg"]
        ALERTDATA --> TUNNEL{Tunnel packet?}
        TUNNEL -->|Yes| TUNDATA["AlertJsonTunnel()<br/>Add tunnel info"]
        TUNNEL -->|No| CHECKFLOW{Has flow?}
        TUNDATA --> CHECKFLOW
        CHECKFLOW -->|Yes| APPL["AlertAddAppLayer()<br/>HTTP/DNS/SMTP/etc"]
        CHECKFLOW -->|No| PAYLOAD
        APPL --> FILES["AlertAddFiles()<br/>File metadata"]
        FILES --> PAYLOAD["AlertAddPayload()<br/>packet/stream payload"]
        PAYLOAD --> PKTDATA{LOG_JSON_PACKET?}
        PKTDATA -->|Yes| PKT["EvePacket()<br/>Base64 packet"]
        PKTDATA -->|No| VERDICT{LOG_JSON_VERDICT?}
        PKT --> VERDICT
        VERDICT -->|Yes| VERD["EveAddVerdict()<br/>drop/reject/alert"]
        VERDICT -->|No| OUTPUT
        VERD --> OUTPUT["OutputJsonBuilderBuffer()"]
    end
    
    ALERTTHREAD -.->|"Used by"| LOOP
```

**Alert Logger Architecture**: Shows the structure and flow of the alert logger.

Sources: [src/output-json-alert.c:645-809]()

### HTTP Logger Architecture

```mermaid
flowchart TB
    subgraph "HTTP Logger Components"
        HTTPCTX["LogHttpFileCtx<br/>flags, fields<br/>xff_cfg, eve_ctx"]
        HTTPTHREAD["JsonHttpLogThread<br/>httplog_ctx, ctx<br/>uri_cnt"]
        
        HTTPCTX -->|"ThreadInit"| HTTPTHREAD
    end
    
    subgraph "HTTP Logging Process"
        TX["HTTP Transaction"] --> DIR{Direction}
        DIR -->|Request| CHECKREQ{Log requests?}
        DIR -->|Response| CHECKRESP{Log responses?}
        
        CHECKREQ -->|No| SKIP
        CHECKREQ -->|Yes| HEADER
        CHECKRESP -->|No| SKIP
        CHECKRESP -->|Yes| HEADER["CreateEveHeader()"]
        
        HEADER --> HTTPOBJ["Open 'http' object"]
        HTTPOBJ --> BASIC["EveHttpLogJSONBasic()<br/>hostname, url, user_agent<br/>content_type"]
        BASIC --> EXT{Extended logging?}
        EXT -->|Yes| EXTENDED["EveHttpLogJSONExtended()<br/>method, protocol, status<br/>length, referer"]
        EXT -->|No| CUSTOM{Custom fields?}
        EXTENDED --> CUSTOM
        CUSTOM -->|Yes| FIELDS["Add configured fields<br/>headers, cookies, etc"]
        CUSTOM -->|No| BODY{Log body?}
        FIELDS --> BODY
        BODY -->|Yes| BODYFUNC["EveHttpLogJSONBodyPrintable/Base64()"]
        BODY -->|No| CLOSE
        BODYFUNC --> CLOSE["Close 'http' object"]
        CLOSE --> OUTPUT["OutputJsonBuilderBuffer()"]
        
        SKIP --> END
        OUTPUT --> END
    end
    
    HTTPTHREAD -.->|"Used by"| TX
```

**HTTP Logger Architecture**: Shows the structure and flow of the HTTP logger.

Sources: [src/output-json-http.c:611-691](), [src/output-json-http.c:197-545]()

## Summary

The Suricata output architecture provides a flexible, extensible system for logging detection events, protocol data, and flow information:

- **Modular Design**: Output modules register themselves and provide callbacks for initialization and logging
- **Context Hierarchy**: Global, module-specific, and per-thread contexts manage configuration and state
- **Multiple Logger Types**: Packet, transaction, flow, stats, file, and filedata loggers serve different purposes
- **Thread Safety**: Per-thread contexts and buffers avoid lock contention
- **EVE Format**: Common JSON building functions ensure consistent output format
- **Pluggable**: New output modules can be added without modifying core engine code

For more details on the EVE JSON format and common fields, see [EVE JSON Output Format](#6.2). For protocol-specific logging details, see [Protocol-Specific Logging](#6.3).

Sources: [src/output-json.c](), [src/output-json-alert.c](), [src/output-json-flow.c](), [src/output-json-http.c](), [src/runmodes.c:612-653]()

---

# Page: EVE JSON Output Format

# EVE JSON Output Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/output-json-alert.c](src/output-json-alert.c)
- [src/output-json-alert.h](src/output-json-alert.h)
- [src/output-json-dnp3.c](src/output-json-dnp3.c)
- [src/output-json-dnp3.h](src/output-json-dnp3.h)
- [src/output-json-dns.c](src/output-json-dns.c)
- [src/output-json-dns.h](src/output-json-dns.h)
- [src/output-json-drop.c](src/output-json-drop.c)
- [src/output-json-file.c](src/output-json-file.c)
- [src/output-json-flow.c](src/output-json-flow.c)
- [src/output-json-flow.h](src/output-json-flow.h)
- [src/output-json-http.c](src/output-json-http.c)
- [src/output-json-metadata.c](src/output-json-metadata.c)
- [src/output-json-netflow.c](src/output-json-netflow.c)
- [src/output-json-nfs.c](src/output-json-nfs.c)
- [src/output-json-smtp.c](src/output-json-smtp.c)
- [src/output-json-tls.h](src/output-json-tls.h)
- [src/output-json.c](src/output-json.c)
- [src/output-json.h](src/output-json.h)

</details>



## Purpose and Scope

This document describes Suricata's EVE (Extensible Event Format) JSON output format, which is the primary structured logging mechanism for network security events. EVE JSON provides a standardized, machine-readable format for alerts, protocol transactions, flows, and other network events.

For information about the overall output architecture and logger registration, see [6.1](#6.1). For protocol-specific logging details (HTTP, DNS, TLS, etc.), see [6.3](#6.3).

## EVE JSON Overview

EVE JSON is Suricata's unified event logging format that uses JSON for all output types. Each event is a single-line JSON object containing a common header with metadata and event-type-specific fields. This format is designed for integration with security information and event management (SIEM) systems, log aggregators, and analytics platforms.

### Key Characteristics

- **Single-line JSON**: Each event is a complete JSON object on a single line for easy parsing
- **Common header**: All events share a standard set of fields (timestamp, flow_id, src_ip, dest_ip, etc.)
- **Event types**: Different event_type values distinguish alerts, DNS, HTTP, flow, and other events
- **Extensible**: New fields can be added without breaking existing parsers
- **Configurable**: Fine-grained control over which fields are logged

**Sources:** [src/output-json.c:18-48](), [src/output-json.h:24-121]()

## EVE JSON Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        YAML[suricata.yaml<br/>eve-log config]
        CONF[SCConfNode]
    end
    
    subgraph "Core Output Context"
        OJCTX[OutputJsonCtx<br/>Global context]
        OTCTX[OutputJsonThreadCtx<br/>Per-thread context]
        SETTINGS[OutputJsonCommonSettings<br/>include_metadata<br/>include_community_id<br/>include_ethernet]
    end
    
    subgraph "Event Header Creation"
        CREATEHEADER["CreateEveHeader()<br/>output-json.c:834"]
        ADDRINFO[JsonAddrInfo<br/>5-tuple info]
        FLOWID["CreateEveFlowId()<br/>flow_id, parent_id"]
        TIMESTAMP[ISO8601 timestamp]
    end
    
    subgraph "SCJsonBuilder API"
        SCJB["SCJsonBuilder<br/>Rust JSON builder"]
        SCJBOPEN["SCJbOpenObject()<br/>SCJbOpenArray()"]
        SCJBSET["SCJbSetString()<br/>SCJbSetUint()<br/>SCJbSetBase64()"]
        SCJBCLOSE["SCJbClose()"]
    end
    
    subgraph "Protocol Loggers"
        ALERT["AlertJsonHeader()<br/>output-json-alert.c:203"]
        DNS["JsonDnsLogger<br/>output-json-dns.c:407"]
        HTTP["JsonHttpLogger<br/>output-json-http.c:443"]
        FLOW["JsonFlowLogger<br/>output-json-flow.c:427"]
        FILE["JsonFileLogger<br/>output-json-file.c:230"]
    end
    
    subgraph "Output Mechanism"
        BUFFER["OutputJsonBuilderBuffer()<br/>output-json.c"]
        LOGFILE[LogFileCtx<br/>File/Redis/Syslog]
        MEMBUFFER[MemBuffer]
    end
    
    YAML --> CONF
    CONF --> OJCTX
    OJCTX --> SETTINGS
    OJCTX --> OTCTX
    
    OTCTX --> CREATEHEADER
    CREATEHEADER --> ADDRINFO
    CREATEHEADER --> FLOWID
    CREATEHEADER --> TIMESTAMP
    CREATEHEADER --> SCJB
    
    SCJB --> SCJBOPEN
    SCJB --> SCJBSET
    SCJB --> SCJBCLOSE
    
    ALERT --> SCJB
    DNS --> SCJB
    HTTP --> SCJB
    FLOW --> SCJB
    FILE --> SCJB
    
    SCJB --> BUFFER
    BUFFER --> MEMBUFFER
    MEMBUFFER --> LOGFILE
```

**Diagram: EVE JSON Architecture - Core Components and Data Flow**

The EVE JSON system consists of several layers:

1. **Configuration Layer**: Reads settings from `suricata.yaml` via `SCConfNode`
2. **Context Management**: `OutputJsonCtx` holds global settings; `OutputJsonThreadCtx` manages per-thread state
3. **Header Creation**: `CreateEveHeader()` builds the common fields for all events
4. **JSON Building**: `SCJsonBuilder` (Rust-based) constructs the JSON objects
5. **Protocol Loggers**: Event-type-specific loggers add their fields
6. **Output**: Final JSON is written to file, Redis, syslog, etc.

**Sources:** [src/output-json.c:72-121](), [src/output-json.h:64-88](), [src/output-json.c:834-915]()

## Common EVE Header Structure

```mermaid
graph LR
    subgraph "Common EVE Header Fields"
        TS["timestamp<br/>ISO8601 format"]
        FID["flow_id<br/>uint64"]
        PID["parent_id<br/>optional"]
        ETYPE["event_type<br/>alert/dns/http/flow"]
        
        SRC["src_ip<br/>IPv4/IPv6"]
        SP["src_port<br/>uint16"]
        DST["dest_ip<br/>IPv4/IPv6"]
        DP["dest_port<br/>uint16"]
        PROTO["proto<br/>TCP/UDP/ICMP"]
        
        IFACE["in_iface<br/>interface name"]
        PCAP["pcap_cnt<br/>packet counter"]
        VLAN["vlan<br/>array of VLAN IDs"]
        
        subgraph "Optional Common Fields"
            CID["community_id<br/>flow hash"]
            ETHER["ether<br/>MAC addresses"]
            META["metadata<br/>flowvars, pktvars"]
            TENANT["tenant_id"]
            SENSOR["sensor_id"]
        end
    end
```

**Diagram: Common EVE Header Fields**

### Header Field Descriptions

| Field | Type | Description | Always Present |
|-------|------|-------------|----------------|
| `timestamp` | string | ISO8601 timestamp of event | Yes |
| `flow_id` | uint64 | Unique identifier for the flow | If flow exists |
| `parent_id` | uint64 | Parent flow ID for tunneled traffic | If tunnel |
| `event_type` | string | Type of event (alert, dns, http, etc.) | Yes |
| `src_ip` | string | Source IP address | If IP packet |
| `src_port` | uint16 | Source port | If TCP/UDP/SCTP |
| `dest_ip` | string | Destination IP address | If IP packet |
| `dest_port` | uint16 | Destination port | If TCP/UDP/SCTP |
| `proto` | string | Protocol name (TCP, UDP, ICMP, etc.) | Yes |
| `pcap_cnt` | uint64 | Packet counter from PCAP | If PCAP capture |
| `in_iface` | string | Input network interface | If available |
| `vlan` | array | VLAN IDs (up to 3 layers) | If VLAN tagged |
| `community_id` | string | Community ID flow hash (v1) | If configured |
| `sensor_id` | int64 | Sensor identifier | If configured |

**Sources:** [src/output-json.c:834-915](), [src/output-json.h:40-49]()

## Header Creation Process

The `CreateEveHeader()` function builds the common header for all EVE events:

```mermaid
flowchart TD
    START[CreateEveHeader called] --> CREATEJB["SCJbNewObject()<br/>Create JSON builder"]
    
    CREATEJB --> TIMESTAMP["CreateIsoTimeString()<br/>Format timestamp"]
    TIMESTAMP --> FLOWID["CreateEveFlowId()<br/>Add flow_id, parent_id"]
    
    FLOWID --> SENSOR{sensor_id >= 0?}
    SENSOR -->|Yes| ADDSENSOR["SCJbSetUint('sensor_id')"]
    SENSOR -->|No| IFACE
    ADDSENSOR --> IFACE
    
    IFACE{livedev exists?} -->|Yes| ADDIFACE["SCJbSetString('in_iface')"]
    IFACE -->|No| PCAPCNT
    ADDIFACE --> PCAPCNT
    
    PCAPCNT{pcap_cnt != 0?} -->|Yes| ADDPCAP["SCJbSetUint('pcap_cnt')"]
    PCAPCNT -->|No| EVTYPE
    ADDPCAP --> EVTYPE
    
    EVTYPE["SCJbSetString('event_type')"] --> VLAN{vlan_idx > 0?}
    
    VLAN -->|Yes| ADDVLAN["SCJbOpenArray('vlan')<br/>Add VLAN IDs"]
    VLAN -->|No| ADDR
    ADDVLAN --> ADDR
    
    ADDR["JsonAddrInfoInit()<br/>Extract 5-tuple"] --> ADDADDR["Add src_ip, src_port<br/>dest_ip, dest_port<br/>proto"]
    
    ADDADDR --> RETURN[Return SCJsonBuilder]
```

**Diagram: CreateEveHeader() Execution Flow**

The function at [src/output-json.c:834-915]() creates the base header. It:

1. Allocates a new `SCJsonBuilder` object
2. Formats the packet timestamp as ISO8601
3. Adds flow_id and parent_id (if flow exists)
4. Adds sensor_id if configured
5. Adds network interface name
6. Adds pcap_cnt if available
7. Sets event_type
8. Adds VLAN information if present
9. Extracts and adds 5-tuple (source/dest IP/port, protocol)

**Sources:** [src/output-json.c:834-915]()

## Address Information Initialization

The `JsonAddrInfo` structure and `JsonAddrInfoInit()` function extract network addressing information:

```c
typedef struct JsonAddrInfo_ {
    char src_ip[JSON_ADDR_LEN];      // 46 bytes (IPv6 capable)
    char dst_ip[JSON_ADDR_LEN];
    Port sp;
    Port dp;
    char proto[JSON_PROTO_LEN];      // 16 bytes
    bool log_port;                    // Whether to log ports
} JsonAddrInfo;
```

The initialization process at [src/output-json.c:470-583]() handles:
- **Direction-aware addressing**: Adjusts IPs/ports based on `LOG_DIR_PACKET`, `LOG_DIR_FLOW`, `LOG_DIR_FLOW_TOSERVER`, `LOG_DIR_FLOW_TOCLIENT`
- **IPv4 and IPv6**: Uses `PrintInet()` to format addresses
- **Protocol-specific handling**: Only logs ports for TCP, UDP, SCTP
- **Protocol name resolution**: Converts protocol numbers to names via `known_proto[]` array

**Sources:** [src/output-json.h:40-49](), [src/output-json.c:470-583]()

## Event Types and Structure

### Alert Events

Alert events are generated when detection rules match:

```json
{
  "timestamp": "2024-01-15T10:30:45.123456+0000",
  "flow_id": 1234567890,
  "event_type": "alert",
  "src_ip": "192.168.1.100",
  "src_port": 54321,
  "dest_ip": "10.0.0.5",
  "dest_port": 80,
  "proto": "TCP",
  "alert": {
    "action": "allowed",
    "gid": 1,
    "signature_id": 2024001,
    "rev": 3,
    "signature": "ET MALWARE Suspicious Connection",
    "category": "Malware Command and Control",
    "severity": 1
  }
}
```

The `AlertJsonHeader()` function at [src/output-json-alert.c:203-277]() adds alert-specific fields:

| Field | Description | Source |
|-------|-------------|--------|
| `action` | Action taken (allowed, blocked) | PacketAlert flags, rate_filter |
| `gid` | Generator ID | Signature->gid |
| `signature_id` | Signature ID | Signature->id |
| `rev` | Signature revision | Signature->rev |
| `signature` | Rule message | Signature->msg |
| `category` | Classification | Signature->class_msg |
| `severity` | Severity (1-4) | Signature->prio |
| `source`/`target` | Attack direction | SIG_FLAG_DEST_IS_TARGET, SIG_FLAG_SRC_IS_TARGET |
| `metadata` | Rule metadata | Signature->metadata (JSON string) |
| `references` | External references | Signature->references |

**Sources:** [src/output-json-alert.c:203-277](), [src/output-json-alert.c:114-172]()

### Flow Events

Flow events log flow lifecycle information:

```json
{
  "timestamp": "2024-01-15T10:35:00.000000+0000",
  "flow_id": 1234567890,
  "event_type": "flow",
  "src_ip": "192.168.1.100",
  "dest_ip": "10.0.0.5",
  "proto": "TCP",
  "app_proto": "http",
  "flow": {
    "pkts_toserver": 15,
    "pkts_toclient": 12,
    "bytes_toserver": 3420,
    "bytes_toclient": 45678,
    "start": "2024-01-15T10:30:00.000000+0000",
    "end": "2024-01-15T10:35:00.000000+0000",
    "age": 300,
    "state": "closed",
    "reason": "shutdown",
    "alerted": false
  }
}
```

The `EveFlowLogJSON()` function at [src/output-json-flow.c:285-425]() logs:
- Packet and byte counts per direction
- Flow start and end timestamps
- Flow age (duration in seconds)
- Flow state (new, established, closed, bypassed)
- Termination reason (shutdown, timeout, forced)
- TCP-specific fields (flags, state, gaps)

**Sources:** [src/output-json-flow.c:285-425](), [src/output-json-flow.c:198-223]()

## Common Options and Metadata

```mermaid
graph TB
    subgraph "EveAddCommonOptions"
        CFG[OutputJsonCommonSettings]
        
        CFG --> SURICATA{include_suricata_version?}
        SURICATA -->|Yes| ADDVER["Add 'suricata_version'"]
        
        CFG --> META{include_metadata?}
        META -->|Yes| ADDMETA["EveAddMetadata()<br/>flowvars, pktvars"]
        
        CFG --> ETHER{include_ethernet?}
        ETHER -->|Yes| ADDETH["CreateJSONEther()<br/>MAC addresses"]
        
        CFG --> COMMID{include_community_id?}
        COMMID -->|Yes| ADDCID["CreateEveCommunityFlowId()<br/>SHA1 hash"]
    end
    
    subgraph "Metadata Types"
        ADDMETA --> FLOWVARS["Flow Variables<br/>DETECT_FLOWVAR<br/>DETECT_FLOWINT"]
        ADDMETA --> FLOWBITS["Flow Bits<br/>traffic/id/*<br/>traffic/label/*"]
        ADDMETA --> PKTVARS["Packet Variables<br/>pktvar"]
        ADDMETA --> ENTROPY["Entropy Values<br/>FLOWVAR_TYPE_FLOAT"]
    end
    
    subgraph "Community ID Calculation"
        ADDCID --> IPV4CALC["CalculateCommunityFlowIdv4()<br/>output-json.c:587"]
        ADDCID --> IPV6CALC["CalculateCommunityFlowIdv6()<br/>output-json.c:637"]
        IPV4CALC --> SHA1["SHA1 hash of:<br/>seed + src + dst + proto + sp + dp"]
        IPV6CALC --> SHA1
        SHA1 --> BASE64["Base64 encode<br/>Prefix with '1:'"]
    end
```

**Diagram: Common Options and Metadata Addition**

### Metadata Addition

The `EveAddMetadata()` function at [src/output-json.c:375-396]() adds metadata from flows and packets:

**Flow Variables (`flowvars`)**: String variables set by rules via `flowvar` keyword
- Logged as array of name/value objects
- Includes named flow variables and keyed variables

**Flow Integers (`flowints`)**: Integer variables from `flowint` keyword
- Logged as object with name/value pairs

**Entropy Values (`entropy`)**: Floating-point values from entropy calculations
- Logged as object with name/value pairs

**Flow Bits (`flowbits`)**: Boolean flags set by rules
- Regular flowbits logged in `flowbits` array
- Special prefixes create `traffic` object:
  - `traffic/id/*` → `traffic.id` array
  - `traffic/label/*` → `traffic.label` array

**Packet Variables (`pktvars`)**: Per-packet variables
- Logged as array of name/value objects

**Sources:** [src/output-json.c:375-396](), [src/output-json.c:234-373]()

### Community ID

Community ID provides a standardized flow hash for correlation across different tools. Implementation at [src/output-json.c:587-698]():

**Algorithm**:
1. Create tuple: `seed + src_ip + dst_ip + proto + src_port + dst_port`
2. Order tuple by comparing IPs, then ports (smaller values first)
3. Compute SHA1 hash
4. Base64 encode hash
5. Prefix with "1:" (version identifier)

**IPv4 Structure** [src/output-json.c:590-598]():
```c
struct {
    uint16_t seed;
    uint32_t src;
    uint32_t dst;
    uint8_t proto;
    uint8_t pad0;
    uint16_t sp;
    uint16_t dp;
} __attribute__((__packed__)) ipv4;
```

**Special Handling**:
- ICMP/ICMPv6: Uses type field as "port"
- ESP: Includes SPI field

**Sources:** [src/output-json.c:587-698]()

## SCJsonBuilder API Usage

Suricata uses a Rust-based JSON builder (`SCJsonBuilder`) for performance and memory safety. Key functions:

### Object/Array Operations

| Function | Purpose | Example |
|----------|---------|---------|
| `SCJbNewObject()` | Create new JSON object | Root object creation |
| `SCJbOpenObject(jb, "key")` | Open nested object | `{"key": {` |
| `SCJbOpenArray(jb, "key")` | Open array | `{"key": [` |
| `SCJbClose(jb)` | Close current object/array | `}` or `]` |
| `SCJbStartObject(jb)` | Start array element object | `[{` |

### Value Setting

| Function | Purpose |
|----------|---------|
| `SCJbSetString(jb, "key", val)` | Set string value |
| `SCJbSetUint(jb, "key", val)` | Set unsigned integer |
| `SCJbSetInt(jb, "key", val)` | Set signed integer |
| `SCJbSetBool(jb, "key", val)` | Set boolean |
| `SCJbSetFloat(jb, "key", val)` | Set floating-point |
| `SCJbSetBase64(jb, "key", buf, len)` | Set base64-encoded data |
| `SCJbSetPrintAsciiString(jb, "key", buf, len)` | Set printable ASCII string |
| `SCJbSetHex(jb, "key", buf, len)` | Set hex-encoded data |

### Array Appending

| Function | Purpose |
|----------|---------|
| `SCJbAppendString(jb, val)` | Append string to array |
| `SCJbAppendUint(jb, val)` | Append integer to array |

### Mark and Restore

```c
SCJsonBuilderMark mark = { 0, 0, 0 };
SCJbGetMark(jb, &mark);           // Save current position
// ... attempt to add fields ...
SCJbRestoreMark(jb, &mark);       // Rollback if needed
```

This allows conditional addition of fields - if an optional field can't be added, restore to the mark to avoid empty objects.

**Sources:** [src/output-json.c:124-182](), [src/output-json-alert.c:326-358]()

## Output Buffering and Writing

```mermaid
flowchart TD
    LOGGER[Protocol Logger] --> BUILDJSON["Build JSON with<br/>SCJsonBuilder"]
    
    BUILDJSON --> CALLOUTPUT["OutputJsonBuilderBuffer()<br/>output-json.c"]
    
    CALLOUTPUT --> GETSIZE["SCJbGetSize()<br/>Get JSON string length"]
    GETSIZE --> CHECKSIZE{Size <= buffer size?}
    
    CHECKSIZE -->|Yes| FINALIZE["SCJbFinalize()<br/>Write to buffer"]
    CHECKSIZE -->|No| EXPAND["MemBufferExpand()<br/>Grow buffer"]
    EXPAND --> FINALIZE
    
    FINALIZE --> CHECKCTX{EVE context type?}
    
    CHECKCTX -->|Regular file| WRITE["LogFileWrite()<br/>Write to file"]
    CHECKCTX -->|Redis| REDIS["SCLogRedisWrite()<br/>Write to Redis"]
    CHECKCTX -->|Syslog| SYSLOG["OutputSyslogWrite()<br/>Write to syslog"]
    CHECKCTX -->|Custom| CUSTOM["filetype->Write()<br/>Custom handler"]
    
    WRITE --> RESET["MemBufferReset()<br/>Reset buffer for reuse"]
    REDIS --> RESET
    SYSLOG --> RESET
    CUSTOM --> RESET
```

**Diagram: JSON Output Buffering and Writing Process**

### Buffer Management

Each thread has an `OutputJsonThreadCtx` with a `MemBuffer` [src/output-json.h:83-88]():

```c
typedef struct OutputJsonThreadCtx_ {
    OutputJsonCtx *ctx;
    LogFileCtx *file_ctx;
    MemBuffer *buffer;              // Reusable buffer
    bool too_large_warning;
} OutputJsonThreadCtx;
```

The buffer is allocated once per thread and reused for all events, avoiding repeated allocations.

### Writing Process

The `OutputJsonBuilderBuffer()` function at [src/output-json.c]() handles:

1. **Size check**: Get final JSON size with `SCJbGetSize()`
2. **Buffer expansion**: Grow `MemBuffer` if needed
3. **Finalization**: Copy JSON string to buffer with `SCJbFinalize()`
4. **Output dispatch**: Route to appropriate writer based on `OutputJsonCtx->json_out`:
   - `LOGFILE_TYPE_FILE`: Write to regular file
   - `LOGFILE_TYPE_REDIS`: Publish to Redis
   - `LOGFILE_TYPE_SYSLOG`: Send to syslog
   - Custom types via `filetype->Write()`
5. **Buffer reset**: Clear buffer for next event

**Sources:** [src/output-json.c](), [src/output-json.h:83-88]()

## Configuration Structure

EVE JSON is configured in `suricata.yaml` under the `outputs` section:

```yaml
outputs:
  - eve-log:
      enabled: yes
      filetype: regular
      filename: eve.json
      
      # Common options for all event types
      community-id: yes
      community-id-seed: 0
      xff:
        enabled: no
        mode: extra-data
        deployment: reverse
        header: X-Forwarded-For
      
      types:
        - alert:
            # Alert-specific options
            payload: yes
            payload-buffer-size: 4kb
            payload-printable: yes
            packet: no
            metadata: yes
            
        - dns:
            # DNS-specific options
            version: 2
            requests: yes
            responses: yes
            
        - http:
            # HTTP-specific options
            extended: yes
            
        - flow:
            # Flow events
            
        - files:
            # File extraction events
            force-magic: yes
            force-hash: [md5, sha1, sha256]
```

### Configuration Parsing

The initialization chain at [src/output-json.c:85-94]():

1. `OutputJsonInitCtx()` - Parse top-level eve-log settings
2. Create `OutputJsonCtx` with common settings
3. Call sub-module initializers for each event type
4. Each sub-module creates its own `OutputCtx` with type-specific config

Example for alerts [src/output-json-alert.c:1049-1100]():
- Parse `metadata`, `payload`, `http-body` options
- Set flags in `AlertJsonOutputCtx`
- Store XFF configuration if present
- Register thread init/deinit functions

**Sources:** [src/output-json.c:85-94](), [src/output-json-alert.c:1049-1100]()

## File Information Logging

File events use `EveFileInfo()` to add file metadata [src/output-json.c:124-182]():

```json
{
  "fileinfo": {
    "filename": "document.pdf",
    "sid": [2024001, 2024002],
    "magic": "PDF document, version 1.4",
    "gaps": false,
    "state": "CLOSED",
    "md5": "5d41402abc4b2a76b9719d911017c592",
    "sha1": "aaf4c61ddcc5e8a2dabede0f3b482cd9aea9434d",
    "sha256": "2c26b46b68ffc68ff99b453c1d30413413422d706...",
    "stored": true,
    "file_id": 1,
    "size": 12345,
    "tx_id": 0
  }
}
```

Fields logged [src/output-json.c:124-182]():
- `filename`: Filename from protocol (HTTP, SMB, etc.)
- `sid`: Array of signature IDs that matched this file
- `magic`: File type from libmagic (if compiled with magic support)
- `gaps`: Boolean indicating if file transfer had gaps
- `state`: File state (CLOSED, TRUNCATED, ERROR, UNKNOWN)
- `md5`, `sha1`, `sha256`: File hashes (if computed)
- `stored`: Boolean indicating if file was stored to disk
- `file_id`: Unique file identifier if stored
- `size`: Total file size tracked
- `start`, `end`: Byte range (if partial file)
- `tx_id`: Transaction ID this file belongs to

**Sources:** [src/output-json.c:124-182](), [src/output-json-file.c:82-210]()

## TCP Flags and Protocol Fields

### TCP Flags

The `EveTcpFlags()` function at [src/output-json.c:450-468]() logs TCP flags as individual boolean fields:

```json
{
  "tcp": {
    "syn": true,
    "ack": true,
    "fin": false,
    "rst": false,
    "psh": false,
    "urg": false,
    "ecn": false,
    "cwr": false
  }
}
```

This format makes it easy to query for specific flag combinations without parsing hex values.

### Packet Information

The `EvePacket()` function at [src/output-json.c:425-445]() logs full packet data:

```json
{
  "packet": "AABBCCDD...",  // Base64-encoded packet
  "packet_info": {
    "linktype": 1,
    "linktype_name": "LINKTYPE_ETHERNET"
  }
}
```

**Sources:** [src/output-json.c:425-468]()

## Thread Context Management

### Thread Initialization

Each output thread calls `CreateEveThreadCtx()` to allocate per-thread resources:

```c
OutputJsonThreadCtx *CreateEveThreadCtx(ThreadVars *t, OutputJsonCtx *ctx)
{
    OutputJsonThreadCtx *thread_ctx = SCCalloc(1, sizeof(*thread_ctx));
    thread_ctx->ctx = ctx;
    thread_ctx->file_ctx = ctx->file_ctx;
    thread_ctx->buffer = MemBufferCreateNew(JSON_OUTPUT_BUFFER_SIZE);
    thread_ctx->too_large_warning = false;
    return thread_ctx;
}
```

The buffer starts at 64KB (`JSON_OUTPUT_BUFFER_SIZE` = 65535) and expands as needed.

### Thread Deinitialization

`FreeEveThreadCtx()` cleans up thread resources:
- Flushes any pending output
- Frees the `MemBuffer`
- Frees the thread context

**Sources:** [src/output-json.c]()

## Summary

The EVE JSON output system provides a comprehensive, standardized format for Suricata events with:

- **Consistent structure**: All events share a common header
- **Extensibility**: New fields can be added without breaking parsers
- **Performance**: Rust-based JSON builder and buffer reuse
- **Flexibility**: Multiple output targets (file, Redis, syslog)
- **Rich metadata**: Flow variables, packet variables, community ID
- **Protocol awareness**: Deep integration with application layer parsers

The architecture separates concerns cleanly:
- Core header creation in `output-json.c`
- Protocol-specific loggers in dedicated files
- Shared utilities for common operations
- Configurable options for each event type

This design allows easy addition of new event types and fields while maintaining backward compatibility with existing log consumers.

**Sources:** [src/output-json.c:1-2000](), [src/output-json.h:1-122](), [src/output-json-alert.c:1-1324]()

---

# Page: Protocol-Specific Logging

# Protocol-Specific Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/output-json-alert.c](src/output-json-alert.c)
- [src/output-json-alert.h](src/output-json-alert.h)
- [src/output-json-dnp3.c](src/output-json-dnp3.c)
- [src/output-json-dnp3.h](src/output-json-dnp3.h)
- [src/output-json-dns.c](src/output-json-dns.c)
- [src/output-json-dns.h](src/output-json-dns.h)
- [src/output-json-drop.c](src/output-json-drop.c)
- [src/output-json-file.c](src/output-json-file.c)
- [src/output-json-flow.c](src/output-json-flow.c)
- [src/output-json-flow.h](src/output-json-flow.h)
- [src/output-json-http.c](src/output-json-http.c)
- [src/output-json-metadata.c](src/output-json-metadata.c)
- [src/output-json-netflow.c](src/output-json-netflow.c)
- [src/output-json-nfs.c](src/output-json-nfs.c)
- [src/output-json-smtp.c](src/output-json-smtp.c)
- [src/output-json-tls.h](src/output-json-tls.h)
- [src/output-json.c](src/output-json.c)
- [src/output-json.h](src/output-json.h)

</details>



## Purpose and Scope

This document describes Suricata's protocol-specific EVE JSON logging system, which generates structured JSON output for individual application layer protocols. Each supported protocol has dedicated logging logic that extracts and formats protocol-specific fields into the EVE JSON format.

This page covers the architecture for standalone protocol event logs (e.g., `event_type: "dns"`, `event_type: "http"`). For information about the overall EVE JSON output architecture and common fields, see [EVE JSON Output Format](#6.2). For protocol parsing and transaction management, see [Parser Framework and Registration](#5.1).

---

## Output Module Architecture

### Registration System

Protocol-specific loggers register themselves as sub-modules of the main `eve-log` output using the output registration API. Each logger provides initialization, thread management, and logging callbacks.

**Diagram: Logger Registration Flow**

```mermaid
graph TB
    subgraph "Main Output System"
        MAIN["OutputRegister<br/>Module"]
    end
    
    subgraph "Protocol Loggers"
        HTTP["JsonHttpLogger<br/>output-json-http.c"]
        DNS["JsonDnsLogger<br/>output-json-dns.c"]
        SMTP["JsonSmtpLogger<br/>output-json-smtp.c"]
        TLS["JsonTlsLogger<br/>output-json-tls.c"]
        NFS["JsonNFSLogger<br/>output-json-nfs.c"]
        DNP3["JsonDNP3Logger<br/>output-json-dnp3.c"]
        FILE["JsonFileLogger<br/>output-json-file.c"]
    end
    
    subgraph "Registration Functions"
        HTTPR["JsonHttpLogRegister()"]
        DNSR["JsonDnsLogRegister()"]
        SMTPR["JsonSmtpLogRegister()"]
        TLSR["JsonTlsLogRegister()"]
        NFSR["JsonNFSLogRegister()"]
        DNP3R["JsonDNP3LogRegister()"]
        FILER["JsonFileLogRegister()"]
    end
    
    HTTPR -->|"OutputRegisterTxSubModule"| MAIN
    DNSR -->|"OutputRegisterTxSubModule"| MAIN
    SMTPR -->|"OutputRegisterTxSubModule"| MAIN
    TLSR -->|"OutputRegisterTxSubModule"| MAIN
    NFSR -->|"OutputRegisterTxSubModule"| MAIN
    DNP3R -->|"OutputRegisterTxSubModule"| MAIN
    FILER -->|"OutputRegisterFileSubModule"| MAIN
    
    HTTPR -.provides.-> HTTP
    DNSR -.provides.-> DNS
    SMTPR -.provides.-> SMTP
    TLSR -.provides.-> TLS
    NFSR -.provides.-> NFS
    DNP3R -.provides.-> DNP3
    FILER -.provides.-> FILE
```

Sources: [src/output-json-http.c:707-710](), [src/output-json-dns.c:689-693](), [src/output-json-smtp.c:192-195](), [src/output-json-file.c:352-356]()

### Thread Context Structure

Each protocol logger maintains thread-local context containing configuration and the EVE thread context for output buffering:

| Protocol | Context Structure | Configuration Context |
|----------|-------------------|----------------------|
| HTTP | `JsonHttpLogThread` | `LogHttpFileCtx` |
| DNS | `LogDnsLogThread` | `LogDnsFileCtx` |
| SMTP | `JsonEmailLogThread` | `OutputJsonEmailCtx` |
| File | `JsonFileLogThread` | `OutputFileCtx` |
| DNP3 | `LogDNP3LogThread` | `LogDNP3FileCtx` |
| Drop | `JsonDropLogThread` | `JsonDropOutputCtx` |

Sources: [src/output-json-http.c:64-68](), [src/output-json-dns.c:247-250](), [src/output-json-smtp.c:73-77](), [src/output-json-file.c:77-80](), [src/output-json-dnp3.c:50-53](), [src/output-json-drop.c:71-74]()

### Logger Function Signature

Transaction loggers follow this callback signature:

```c
static int JsonProtocolLogger(ThreadVars *tv, void *thread_data,
    const Packet *p, Flow *f, void *state, void *tx, uint64_t tx_id)
```

Sources: [src/output-json-http.c:443](), [src/output-json-dns.c:407-408](), [src/output-json-smtp.c:73]()

---

## Common Logging Pattern

### Standard Event Generation Flow

**Diagram: Protocol Event Generation**

```mermaid
graph LR
    START["Transaction<br/>Complete"] --> HEADER["CreateEveHeader()<br/>or<br/>CreateEveHeaderWithTxId()"]
    HEADER --> PROTO["Open Protocol<br/>Object<br/>SCJbOpenObject(js, protocol)"]
    PROTO --> EXTRACT["Extract Protocol<br/>Data from tx"]
    EXTRACT --> FORMAT["Format to JSON<br/>SCJbSet*() calls"]
    FORMAT --> CLOSE["Close Protocol<br/>Object<br/>SCJbClose(js)"]
    CLOSE --> COMMON["Add Common<br/>Options<br/>EveAddCommonOptions()"]
    COMMON --> OUTPUT["OutputJsonBuilderBuffer()"]
    OUTPUT --> FREE["SCJbFree(js)"]
```

Sources: [src/output-json-http.c:443-481](), [src/output-json-dns.c:447-456](), [src/output-json-smtp.c:73-93]()

### SCJsonBuilder Usage

All protocol loggers use the `SCJsonBuilder` API for constructing JSON output:

| Function | Purpose | Example Usage |
|----------|---------|---------------|
| `CreateEveHeader()` | Create base EVE event with timestamp, flow_id, 5-tuple | DNS, NFS, Drop |
| `CreateEveHeaderWithTxId()` | Create EVE event with explicit tx_id | HTTP, SMTP, File |
| `SCJbOpenObject()` | Open named object | `SCJbOpenObject(js, "http")` |
| `SCJbSetString()` | Set string field | `SCJbSetString(js, "hostname", ...)` |
| `SCJbSetUint()` | Set unsigned integer | `SCJbSetUint(js, "status", 200)` |
| `SCJbOpenArray()` | Open named array | `SCJbOpenArray(js, "rcpt_to")` |
| `SCJbClose()` | Close current object/array | After protocol object |
| `OutputJsonBuilderBuffer()` | Write to output | Final step before free |

Sources: [src/output-json.h:96-102](), [src/output-json-http.c:450-457](), [src/output-json-dns.c:358-372]()

---

## Alert Integration

### Protocol Metadata in Alerts

When alerts fire on protocol transactions, the alert logger can include protocol-specific metadata using the `AlertAddAppLayer()` function.

**Diagram: Alert Protocol Metadata Integration**

```mermaid
graph TB
    ALERT["AlertJson()<br/>output-json-alert.c:645"] --> CHECK{{"Has Flow &<br/>Transaction?"}}
    CHECK -->|Yes| GETPROTO["FlowGetAppProtocol(p->flow)"]
    GETPROTO --> SIMPLE{{"Simple Logger<br/>Available?"}}
    
    SIMPLE -->|Yes| SIMPLELOGGER["SCEveJsonSimpleGetLogger(proto)<br/>al->LogTx(tx, jb)"]
    SIMPLE -->|No| SWITCH["Switch on<br/>Protocol"]
    
    SWITCH --> HTTP["ALPROTO_HTTP1:<br/>EveHttpAddMetadata()"]
    SWITCH --> SMTP["ALPROTO_SMTP:<br/>EveSMTPAddMetadata()"]
    SWITCH --> NFS["ALPROTO_NFS:<br/>EveNFSAddMetadata()"]
    SWITCH --> SMB["ALPROTO_SMB:<br/>EveSMBAddMetadata()"]
    SWITCH --> IKE["ALPROTO_IKE:<br/>EveIKEAddMetadata()"]
    SWITCH --> DCERPC["ALPROTO_DCERPC:<br/>SCDcerpcLogJson*()"]
    
    HTTP --> HTTPBODY{{"HTTP Body<br/>Logging?"}}
    HTTPBODY -->|Yes| BODYLOGS["EveHttpLogJSONBodyPrintable()<br/>EveHttpLogJSONBodyBase64()"]
    
    SIMPLELOGGER --> END["Protocol metadata<br/>in alert"]
    BODYLOGS --> END
    SMTP --> END
    NFS --> END
    SMB --> END
    IKE --> END
    DCERPC --> END
```

Sources: [src/output-json-alert.c:321-462]()

### Metadata Extraction Functions

Protocol-specific metadata extraction functions are called from alert logging:

| Protocol | Function | Fields Added |
|----------|----------|--------------|
| HTTP | `EveHttpAddMetadata()` | hostname, url, user_agent, xff, status, method |
| SMTP | `EveSMTPAddMetadata()` | helo, mail_from, rcpt_to |
| Email | `EveEmailAddMetadata()` | from, to, subject, attachment names |
| NFS | `EveNFSAddMetadata()` | NFS operation details |
| SMB | `EveSMBAddMetadata()` | SMB command, file operations |

Sources: [src/output-json-alert.c:376-461]()

---

## HTTP Logging

### HTTP Logger Structure

The HTTP logger extracts metadata from libhtp transactions and supports extensive configuration options.

**Diagram: HTTP JSON Generation**

```mermaid
graph TB
    LOGGER["JsonHttpLogger()"] --> HEADER["CreateEveHeaderWithTxId()"]
    HEADER --> HTTPOBJ["SCJbOpenObject(js, http)"]
    HTTPOBJ --> BASIC["EveHttpLogJSONBasic(js, tx)"]
    
    BASIC --> HOSTNAME["hostname from<br/>htp_tx_request_hostname()"]
    BASIC --> URL["url from<br/>htp_tx_request_uri()"]
    BASIC --> UA["http_user_agent from<br/>request header"]
    BASIC --> XFF["xff from<br/>x-forwarded-for header"]
    BASIC --> CTYPE["http_content_type from<br/>response header"]
    BASIC --> CRANGE["content_range parsing"]
    
    HTTPOBJ --> EXTENDED{{"Extended<br/>Logging?"}}
    EXTENDED -->|Yes| EXTLOG["EveHttpLogJSONExtended()"]
    
    EXTLOG --> METHOD["http_method"]
    EXTLOG --> PROTOCOL["protocol version"]
    EXTLOG --> STATUS["status code"]
    EXTLOG --> REDIRECT["redirect location"]
    EXTLOG --> LENGTH["response length"]
    
    HTTPOBJ --> HEADERS{{"Log Headers?"}}
    HEADERS -->|Yes| REQHDR["EveHttpLogJSONHeaders()<br/>LOG_HTTP_REQ_HEADERS"]
    HEADERS -->|Yes| RESHDR["EveHttpLogJSONHeaders()<br/>LOG_HTTP_RES_HEADERS"]
    
    HTTPOBJ --> CLOSE["SCJbClose(js)"]
    CLOSE --> XFF2{{"XFF<br/>Processing?"}}
    XFF2 -->|Yes| XFFPROC["HttpXFFGetIPFromTx()<br/>Overwrite or add xff field"]
    XFFPROC --> OUTPUT["OutputJsonBuilderBuffer()"]
    CLOSE --> OUTPUT
```

Sources: [src/output-json-http.c:443-481](), [src/output-json-http.c:197-264](), [src/output-json-http.c:267-308](), [src/output-json-http.c:310-366]()

### HTTP Configuration Options

Configuration flags control what HTTP data is logged:

| Flag | Purpose | Config Key |
|------|---------|------------|
| `LOG_HTTP_EXTENDED` | Log method, protocol, status | `extended: yes` |
| `LOG_HTTP_REQ_HEADERS` | Log request headers | `request-headers: yes` |
| `LOG_HTTP_RES_HEADERS` | Log response headers | `response-headers: yes` |
| `LOG_HTTP_ARRAY` | Handle multi-value headers | Automatic |

Additionally, specific header fields can be configured for logging using the `custom` array in configuration.

Sources: [src/output-json-http.c:73-78](), [src/output-json-http.c:137-195]()

---

## DNS Logging

### DNS Logger Versions

DNS logging supports multiple versions with different output formats:

| Version | Status | Description |
|---------|--------|-------------|
| v1 | Removed | Legacy format |
| v2 | Deprecated | Separate query/answer events |
| v3 | Default | Combined format with queries and answers |

Sources: [src/output-json-dns.c:553-611]()

### DNS Event Structure

**Diagram: DNS Logging Architecture**

```mermaid
graph TB
    LOGGER["JsonDnsLogger()"] --> VERSION{{"DNS Log<br/>Version?"}}
    
    VERSION -->|v2| V2SPLIT["Separate Logs"]
    VERSION -->|v3| V3COMBINED["Combined Log"]
    
    V2SPLIT --> REQUEST{{"Is Request?"}}
    REQUEST -->|Yes| REQLOG["JsonDnsLoggerToServer()"]
    REQUEST -->|No| RESPLOG["JsonDnsLoggerToClient()"]
    
    REQLOG --> QUERIES["SCDnsLogJsonQuery()<br/>Multiple queries in loop"]
    RESPLOG --> ANSWERS["SCDnsLogJsonAnswer()"]
    
    V3COMBINED --> RUST["SCDnsLogJson(txptr, flags, jb)<br/>Rust implementation"]
    
    QUERIES --> OUTPUT["OutputJsonBuilderBuffer()"]
    ANSWERS --> OUTPUT
    RUST --> OUTPUT
    
    subgraph "Configuration Flags"
        QFLAG["LOG_QUERIES"]
        AFLAG["LOG_ANSWERS"]
        RRFLAGS["LOG_A, LOG_AAAA, LOG_NS, etc."]
        FORMATFLAGS["LOG_FORMAT_DETAILED<br/>LOG_FORMAT_GROUPED"]
    end
    
    QUERIES -.checks.-> QFLAG
    ANSWERS -.checks.-> AFLAG
    ANSWERS -.checks.-> RRFLAGS
    ANSWERS -.checks.-> FORMATFLAGS
```

Sources: [src/output-json-dns.c:407-458](), [src/output-json-dns.c:345-376](), [src/output-json-dns.c:378-405]()

### DNS Configuration

DNS logging can be configured to filter queries, answers, and specific record types:

```yaml
dns:
  requests: yes      # Log DNS queries
  responses: yes     # Log DNS answers
  types:             # Filter specific RR types
    - a
    - aaaa
    - cname
  formats:
    - detailed       # Include all answer details
    - grouped        # Group answers by type
```

Sources: [src/output-json-dns.c:510-551](), [src/output-json-dns.c:613-644]()

### DNS over HTTPS (DoH2)

DNS queries over HTTP/2 are logged with combined HTTP/2 and DNS metadata:

**Diagram: DoH2 Logging**

```mermaid
graph LR
    DOH2["JsonDoh2Logger()"] --> INNER["DetectGetInnerTx()<br/>ALPROTO_DOH2 -> ALPROTO_DNS"]
    INNER --> H2["SCHttp2LogJson(txptr, jb)"]
    H2 --> DNS["SCDnsLogJson(tx_dns, flags, jb)"]
    DNS --> OUTPUT["OutputJsonBuilderBuffer()"]
```

Sources: [src/output-json-dns.c:284-343]()

---

## SMTP and Email Logging

### SMTP Transaction Logging

SMTP logging extracts protocol commands and email metadata:

**Diagram: SMTP/Email Logging**

```mermaid
graph TB
    SMTP["JsonSmtpLogger()"] --> HEADER["CreateEveHeaderWithTxId()"]
    HEADER --> SMTPOBJ["SCJbOpenObject(jb, smtp)"]
    SMTPOBJ --> DATA["EveSmtpDataLogger(state, tx, jb)"]
    
    DATA --> HELO["helo from state"]
    DATA --> MAILFROM["mail_from from tx"]
    DATA --> RCPTTO["rcpt_to array from tx"]
    
    SMTPOBJ --> CLOSE1["SCJbClose(jb)"]
    CLOSE1 --> EMAIL["EveEmailLogJson()<br/>output-json-email-common"]
    
    EMAIL --> EMAILOBJ["SCJbOpenObject(jb, email)"]
    EMAILOBJ --> STATUS["status field"]
    EMAILOBJ --> FROM["from field"]
    EMAILOBJ --> TO["to array"]
    EMAILOBJ --> SUBJECT["subject"]
    EMAILOBJ --> ATTACHMENTS["attachment array"]
    EMAILOBJ --> CLOSE2["SCJbClose(jb)"]
    
    CLOSE2 --> OUTPUT["OutputJsonBuilderBuffer()"]
```

Sources: [src/output-json-smtp.c:73-93](), [src/output-json-smtp.c:54-71]()

### SMTP Metadata in Alerts

The `EveSMTPAddMetadata()` function adds SMTP fields to alert events:

```c
bool EveSMTPAddMetadata(const Flow *f, uint64_t tx_id, SCJsonBuilder *js)
{
    SMTPState *smtp_state = (SMTPState *)FlowGetAppState(f);
    if (smtp_state) {
        SMTPTransaction *tx = AppLayerParserGetTx(IPPROTO_TCP, ALPROTO_SMTP, smtp_state, tx_id);
        if (tx) {
            EveSmtpDataLogger(smtp_state, tx, js);
            return true;
        }
    }
    return false;
}
```

Sources: [src/output-json-smtp.c:96-108]()

---

## File Logging

### File Event Structure

File events log metadata about files extracted from protocols:

**Diagram: File Logging Flow**

```mermaid
graph TB
    FILELOG["JsonFileLogger()"] --> BUILD["JsonBuildFileInfoRecord()"]
    
    BUILD --> ADDR["JsonAddrInfoInit()<br/>with direction"]
    ADDR --> XFF{{"XFF<br/>Configured?"}}
    XFF -->|Yes| XFFGET["HttpXFFGetIPFromTx()"]
    XFFGET --> XFFREPL{{"XFF_OVERWRITE?"}}
    XFFREPL -->|Yes| REPLACE["Replace src/dst_ip"]
    
    XFF --> HEADER["CreateEveHeader()"]
    REPLACE --> HEADER
    
    HEADER --> PROTO{{"Protocol?"}}
    PROTO -->|HTTP| HTTPMETA["EveHttpAddMetadata()"]
    PROTO -->|SMTP| SMTPMETA["EveSMTPAddMetadata()<br/>EveEmailAddMetadata()"]
    PROTO -->|NFS| NFSMETA["EveNFSAddMetadataRPC()<br/>EveNFSAddMetadata()"]
    PROTO -->|SMB| SMBMETA["EveSMBAddMetadata()"]
    PROTO -->|Other| SIMPLE["EveJsonSimpleAppLayerLogger"]
    
    HTTPMETA --> APPPROTO["Set app_proto"]
    SMTPMETA --> APPPROTO
    NFSMETA --> APPPROTO
    SMBMETA --> APPPROTO
    SIMPLE --> APPPROTO
    
    APPPROTO --> FILEINFO["SCJbOpenObject(js, fileinfo)"]
    FILEINFO --> FDATA["EveFileInfo(js, ff, tx_id, flags)"]
    
    FDATA --> FILENAME["filename"]
    FDATA --> MAGIC["magic string"]
    FDATA --> STATE["state: CLOSED/TRUNCATED/ERROR"]
    FDATA --> HASHES["md5, sha1, sha256"]
    FDATA --> STORED["stored flag"]
    FDATA --> SIZE["size, start, end"]
    
    FDATA --> CLOSEINFO["SCJbClose(js)"]
    CLOSEINFO --> XFF2{{"XFF_EXTRADATA?"}}
    XFF2 -->|Yes| XFFADD["Add xff field"]
    XFF2 --> RETURN["Return SCJsonBuilder"]
```

Sources: [src/output-json-file.c:82-210](), [src/output-json-file.c:216-228]()

### File Metadata Fields

The `EveFileInfo()` function adds comprehensive file metadata:

| Field | Description | Condition |
|-------|-------------|-----------|
| `filename` | Original filename | Always |
| `sid` | Rule SIDs that matched | If sid_cnt > 0 |
| `magic` | libmagic file type | If libmagic enabled |
| `gaps` | Has reassembly gaps | Always |
| `state` | File state | CLOSED/TRUNCATED/ERROR |
| `md5` | MD5 hash | If FILE_MD5 flag set and CLOSED |
| `sha1` | SHA1 hash | If FILE_SHA1 flag set and CLOSED |
| `sha256` | SHA256 hash | If FILE_SHA256 flag set |
| `stored` | Stored to disk | Always |
| `file_id` | Filestore ID | If stored |
| `size` | File size | Always |
| `tx_id` | Transaction ID | Always |

Sources: [src/output-json.c:124-182]()

---

## NFS Logging

### NFS Transaction Logging

NFS events include both RPC and NFS-specific metadata:

```mermaid
graph LR
    NFS["JsonNFSLogger()"] --> HEADER["CreateEveHeader()"]
    HEADER --> RPC["SCJbOpenObject(jb, rpc)"]
    RPC --> RPCLOGS["SCNfsRpcLogJsonResponse(tx, jb)"]
    RPCLOGS --> RPCCLOSE["SCJbClose(jb)"]
    RPCCLOSE --> NFSOBJ["SCJbOpenObject(jb, nfs)"]
    NFSOBJ --> NFSLOGS["SCNfsLogJsonResponse(state, tx, jb)"]
    NFSLOGS --> NFSCLOSE["SCJbClose(jb)"]
    NFSCLOSE --> OUTPUT["OutputJsonBuilderBuffer()"]
```

Sources: [src/output-json-nfs.c:74-100]()

### NFS Metadata Functions

NFS provides separate functions for adding RPC and NFS metadata to alerts:

- `EveNFSAddMetadataRPC()` - Adds RPC layer information
- `EveNFSAddMetadata()` - Adds NFS operation details

These are called from alert logging when NFS transactions are involved.

Sources: [src/output-json-nfs.c:50-72]()

---

## DNP3 Logging (Industrial Control Systems)

### DNP3 Event Structure

DNP3 logging handles both request and response transactions:

**Diagram: DNP3 Logging**

```mermaid
graph TB
    DNP3["JsonDNP3Logger*"] --> REQ{{"Is Request?"}}
    
    REQ -->|Yes| REQLOG["JsonDNP3LoggerToServer()"]
    REQ -->|No| RESPLOG["JsonDNP3LoggerToClient()"]
    
    REQLOG --> REQTYPE["type: request"]
    RESPLOG --> RESPTYPE["type: response or<br/>unsolicited_response"]
    
    REQTYPE --> LINKCTRL["Link Control<br/>JsonDNP3LogLinkControl()"]
    RESPTYPE --> LINKCTRL
    
    LINKCTRL --> DIR["dir, pri, fcb, fcv<br/>function_code"]
    LINKCTRL --> SRCADST["src, dst addresses"]
    
    SRCADST --> APPCTRL["Application Control<br/>JsonDNP3LogApplicationControl()"]
    APPCTRL --> APPFIELDS["fir, fin, con, uns<br/>sequence"]
    
    APPFIELDS --> FUNCCODE["function_code"]
    FUNCCODE --> OBJECTS{{"Has Objects?"}}
    
    OBJECTS -->|Yes| OBJARRAY["SCJbOpenArray(js, objects)"]
    OBJARRAY --> OBJLOG["JsonDNP3LogObjects()"]
    
    OBJLOG --> OBJLOOP["For each object:"]
    OBJLOOP --> OBJFIELDS["group, variation<br/>qualifier, prefix_code<br/>range_code, start, stop"]
    OBJFIELDS --> POINTS{{"Has Points?"}}
    POINTS -->|Yes| POINTSLOG["JsonDNP3LogObjectItems()"]
    
    POINTSLOG --> POINTLOOP["For each point:"]
    POINTLOOP --> POINTFIELDS["prefix, index<br/>size, data values"]
    
    OBJECTS --> COMPLETE["complete flag"]
    COMPLETE --> RESPONLY{{"Response<br/>Only?"}}
    RESPONLY -->|Yes| IIN["IIN flags object<br/>SCJsonDNP3LogIin()"]
    
    IIN --> CLOSE["SCJbClose(js)"]
    CLOSE --> OUTPUT["OutputJsonBuilderBuffer()"]
```

Sources: [src/output-json-dnp3.c:218-238](), [src/output-json-dnp3.c:240-262](), [src/output-json-dnp3.c:127-156](), [src/output-json-dnp3.c:158-195]()

### DNP3 Object Logging

DNP3 objects represent structured data points (e.g., analog inputs, binary outputs). The logger iterates through objects and their associated points:

```c
static void JsonDNP3LogObjects(SCJsonBuilder *js, DNP3ObjectList *objects)
{
    DNP3Object *object;
    TAILQ_FOREACH(object, objects, next) {
        SCJbStartObject(js);
        // Log object metadata
        if (object->points != NULL && !TAILQ_EMPTY(object->points)) {
            SCJbOpenArray(js, "points");
            JsonDNP3LogObjectItems(js, object);
            SCJbClose(js);
        }
        SCJbClose(js);
    }
}
```

Sources: [src/output-json-dnp3.c:102-125]()

---

## Flow Logging

### Flow Event Generation

Flow events are logged when flows terminate, providing summary statistics:

**Diagram: Flow Logging**

```mermaid
graph TB
    FLOW["JsonFlowLogger()"] --> CREATE["CreateEveHeaderFromFlow(f)"]
    CREATE --> TIMESTAMP["timestamp, flow_id"]
    CREATE --> IFACE["in_iface"]
    CREATE --> VLAN["vlan array"]
    CREATE --> TUPLE["src_ip, src_port<br/>dest_ip, dest_port<br/>proto"]
    
    TUPLE --> EVELOG["EveFlowLogJSON(thread, jb, f)"]
    EVELOG --> APPPROTO["EveAddAppProto(f, jb)"]
    
    APPPROTO --> ALPROTO["app_proto"]
    APPPROTO --> ALPROTOTS["app_proto_ts"]
    APPPROTO --> ALPROTOTC["app_proto_tc"]
    APPPROTO --> ALPROTOORIG["app_proto_orig"]
    APPPROTO --> ALPROTOEXP["app_proto_expected"]
    
    EVELOG --> FLOWOBJ["SCJbOpenObject(jb, flow)"]
    FLOWOBJ --> ADDFLOW["EveAddFlow(f, jb)"]
    
    ADDFLOW --> PKTS["pkts_toserver<br/>pkts_toclient"]
    ADDFLOW --> BYTES["bytes_toserver<br/>bytes_toclient"]
    ADDFLOW --> BYPASSED{{"Has Bypass<br/>Info?"}}
    BYPASSED -->|Yes| BYPASSOBJ["bypassed object with<br/>bypass counters"]
    ADDFLOW --> START["start timestamp"]
    
    FLOWOBJ --> END["end timestamp"]
    FLOWOBJ --> AGE["age calculation"]
    FLOWOBJ --> STATE["state: new/established/<br/>closed/bypassed"]
    FLOWOBJ --> REASON["reason: timeout/forced/<br/>shutdown/tcp_reuse"]
    FLOWOBJ --> ALERTED["alerted flag"]
    FLOWOBJ --> ACTION["action: drop/accept/pass"]
    FLOWOBJ --> TXCNT["tx_cnt if alstate"]
    
    FLOWOBJ --> CLOSEFLOW["SCJbClose(jb)"]
    CLOSEFLOW --> COMMON["EveAddCommonOptions()"]
    
    CLOSEFLOW --> TCP{{"Proto ==<br/>TCP?"}}
    TCP -->|Yes| TCPOBJ["TCP object"]
    TCPOBJ --> TCPFLAGS["tcp_flags hex"]
    TCPOBJ --> TCPSTATE["TCP state"]
    TCPOBJ --> TCPGAPS["ts_gap, tc_gap"]
    TCPOBJ --> TCPMAXREG["ts_max_regions<br/>tc_max_regions"]
    
    TCP --> OUTPUT["OutputJsonBuilderBuffer()"]
    TCPOBJ --> OUTPUT
    COMMON --> OUTPUT
```

Sources: [src/output-json-flow.c:427-446](), [src/output-json-flow.c:285-425](), [src/output-json-flow.c:198-223](), [src/output-json-flow.c:178-196]()

### Flow Statistics

The `EveAddFlow()` function adds per-direction packet and byte counters, with special handling for bypassed flows:

| Field | Description |
|-------|-------------|
| `pkts_toserver` | Packets to server (including bypassed) |
| `pkts_toclient` | Packets to client (including bypassed) |
| `bytes_toserver` | Bytes to server (including bypassed) |
| `bytes_toclient` | Bytes to client (including bypassed) |
| `bypassed.pkts_toserver` | Bypassed packets to server |
| `bypassed.pkts_toclient` | Bypassed packets to client |
| `bypassed.bytes_toserver` | Bypassed bytes to server |
| `bypassed.bytes_toclient` | Bypassed bytes to client |

Sources: [src/output-json-flow.c:198-223]()

---

## Drop Event Logging

### Drop Logger Structure

Drop events log packets that were dropped by the IPS engine:

**Diagram: Drop Event Logging**

```mermaid
graph TB
    DROP["JsonDropLogger()"] --> COND{{"JsonDropLogCondition()"}}
    COND -->|"IPS mode &<br/>not pseudo &<br/>DROP action"| LOG["DropLogJSON()"]
    COND -->|False| SKIP["Skip logging"]
    
    LOG --> HEADER["CreateEveHeader()<br/>event_type: drop"]
    HEADER --> DIR{{"Has Flow?"}}
    DIR -->|Yes| DIRECTION["direction: to_server<br/>or to_client"]
    
    DIR --> DROPOBJ["SCJbOpenObject(js, drop)"]
    DROPOBJ --> PROTO{{"Protocol?"}}
    
    PROTO -->|IPv4| IPV4["len, tos, ttl, ipid"]
    PROTO -->|IPv6| IPV6["len, tc, hoplimit, flowlbl"]
    
    IPV4 --> L4PROTO{{"L4 Protocol?"}}
    IPV6 --> L4PROTO
    
    L4PROTO -->|TCP| TCP["tcpseq, tcpack, tcpwin<br/>syn, ack, psh, rst, urg, fin<br/>tcpres, tcpurgp"]
    L4PROTO -->|UDP| UDP["udplen"]
    L4PROTO -->|ICMP| ICMP["icmp_id, icmp_seq"]
    
    TCP --> REASON["reason field<br/>PacketDropReasonToString()"]
    UDP --> REASON
    ICMP --> REASON
    
    REASON --> CLOSEDROP["SCJbClose(js)"]
    CLOSEDROP --> VERDICT{{"LOG_DROP_VERDICT?"}}
    VERDICT -->|Yes| ADDVERDICT["EveAddVerdict(js, p, 0)"]
    
    ADDVERDICT --> ALERTS{{"LOG_DROP_ALERTS?"}}
    CLOSEDROP --> ALERTS
    ALERTS -->|Yes| ALERTLOOP["For each alert:"]
    ALERTLOOP --> DROPALERT{{"Is DROP/REJECT?"}}
    DROPALERT -->|Yes| ALERTHEADER["AlertJsonHeader()"]
    
    ALERTHEADER --> OUTPUT["OutputJsonBuilderBuffer()"]
    ALERTS --> OUTPUT
```

Sources: [src/output-json-drop.c:88-198](), [src/output-json-drop.c:326-345](), [src/output-json-drop.c:355-391]()

### Drop Logging Conditions

Drop logging only occurs when:
1. Engine is in IPS mode (`EngineModeIsIPS()`)
2. Packet is not a pseudo-packet
3. Packet has `PKT_STREAM_MODIFIED` or action is `ACTION_DROP`/`ACTION_REJECT`
4. Flow drop logging hasn't already occurred (controlled by `g_droplog_flows_start`)

Sources: [src/output-json-drop.c:355-391]()

---

## NetFlow Logging

### Unidirectional NetFlow Events

NetFlow logging creates two separate events per flow (to-server and to-client):

**Diagram: NetFlow Logging**

```mermaid
graph TB
    NETFLOW["JsonNetFlowLogger()"] --> TOSERVER["CreateEveHeaderFromNetFlow(f, 0)"]
    TOSERVER --> LOGTS["NetFlowLogEveToServer(jb, f)"]
    
    LOGTS --> APPTS["app_proto: alproto_ts or alproto"]
    LOGTS --> NETFLOWTS["SCJbOpenObject(jb, netflow)"]
    NETFLOWTS --> PKTSTS["pkts: f->todstpktcnt"]
    NETFLOWTS --> BYTESTS["bytes: f->todstbytecnt"]
    NETFLOWTS --> TSTIME["start, end timestamps"]
    NETFLOWTS --> AGECALC["age calculation"]
    NETFLOWTS --> TTLTS["min_ttl, max_ttl"]
    NETFLOWTS --> TXCNTTS["tx_cnt if alstate"]
    
    NETFLOWTS --> CLOSENF1["SCJbClose(jb)"]
    CLOSENF1 --> TCPTS{{"Proto == TCP?"}}
    TCPTS -->|Yes| TCPOBJTS["TCP object with<br/>client tcp_flags"]
    
    TCPOBJTS --> COMMONTS["EveAddCommonOptions()<br/>LOG_DIR_FLOW_TOSERVER"]
    CLOSENF1 --> COMMONTS
    COMMONTS --> OUTPUTTS["OutputJsonBuilderBuffer()"]
    
    OUTPUTTS --> HASPKTS{{"f->tosrcpktcnt > 0?"}}
    HASPKTS -->|Yes| TOCLIENT["CreateEveHeaderFromNetFlow(f, 1)"]
    HASPKTS -->|No| DONE["Complete"]
    
    TOCLIENT --> LOGTC["NetFlowLogEveToClient(jb, f)"]
    LOGTC --> APPTC["app_proto: alproto_tc or alproto"]
    LOGTC --> NETFLOWTC["SCJbOpenObject(jb, netflow)"]
    NETFLOWTC --> PKTSTC["pkts: f->tosrcpktcnt"]
    NETFLOWTC --> BYTESTC["bytes: f->tosrcbytecnt"]
    NETFLOWTC --> TCTIME["start, end timestamps"]
    NETFLOWTC --> TTLTC["min_ttl, max_ttl"]
    
    NETFLOWTC --> CLOSENF2["SCJbClose(jb)"]
    CLOSENF2 --> TCPTC{{"Proto == TCP?"}}
    TCPTC -->|Yes| TCPOBJTC["TCP object with<br/>server tcp_flags"]
    
    TCPOBJTC --> COMMONTC["EveAddCommonOptions()<br/>LOG_DIR_FLOW_TOCLIENT"]
    CLOSENF2 --> COMMONTC
    COMMONTC --> OUTPUTTC["OutputJsonBuilderBuffer()"]
    OUTPUTTC --> DONE
```

Sources: [src/output-json-netflow.c:282-306](), [src/output-json-netflow.c:179-227](), [src/output-json-netflow.c:229-280]()

### NetFlow vs Flow Logging

| Aspect | NetFlow | Flow |
|--------|---------|------|
| Direction | Unidirectional (2 events) | Bidirectional (1 event) |
| Event Type | `netflow` | `flow` |
| Timestamp | Flow end time | Flow end time |
| App Proto | Per-direction protocols | All protocols |
| Statistics | Per-direction | Combined with bypass info |

Sources: [src/output-json-netflow.c:282-306](), [src/output-json-flow.c:427-446]()

---

## Configuration

### Protocol Logger Configuration

Each protocol logger is configured as a sub-module under `eve-log` in `suricata.yaml`:

```yaml
outputs:
  - eve-log:
      enabled: yes
      filetype: regular
      filename: eve.json
      
      types:
        - alert:
            payload: yes
            payload-buffer-size: 4kb
            metadata: yes  # Includes protocol metadata in alerts
            
        - http:
            extended: yes
            request-headers:
              - User-Agent
              - Host
            response-headers:
              - Server
              - Content-Type
              
        - dns:
            version: 3
            requests: yes
            responses: yes
            types:
              - a
              - aaaa
              - ns
            formats:
              - detailed
              - grouped
              
        - smtp:
            extended: yes
            
        - files:
            force-magic: yes
            force-hash: [md5, sha1, sha256]
            
        - flow
        
        - drop:
            alerts: yes
            flows: start
            verdict: yes
```

Sources: [src/output-json-alert.c:952-1047](), [src/output-json-dns.c:613-644](), [src/output-json-drop.c:281-305]()

### Common Configuration Options

Many protocol loggers support XFF (X-Forwarded-For) configuration:

```yaml
http:
  xff:
    enabled: yes
    mode: extra-data  # or overwrite
    header: X-Forwarded-For
```

This configuration is inherited from the parent EVE context or can be overridden per-protocol.

Sources: [src/output-json-http.c:668-688](), [src/output-json-file.c:333-340]()

---

## Summary

Suricata's protocol-specific logging system provides a modular, extensible architecture for generating structured JSON events. Key characteristics:

1. **Unified Framework**: All protocol loggers use the `SCJsonBuilder` API and register through the output subsystem
2. **Transaction-Based**: Most protocol loggers operate on application layer transactions
3. **Alert Integration**: Protocol metadata can be automatically included in alert events
4. **Flexible Configuration**: Per-protocol logging options control verbosity and specific fields
5. **Rust Integration**: Modern protocols (DNS, SMB) leverage Rust implementations for JSON generation
6. **Direction Awareness**: Proper handling of packet/flow direction for accurate logging

The modular design allows new protocol loggers to be added by implementing the standard logger callbacks and registering with the output subsystem.

Sources: [src/output-json.c:83-94](), [src/output-json-http.c:707-710](), [src/output-json-dns.c:689-693](), [src/output-json-alert.c:321-462]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/authors.yml](.github/workflows/authors.yml)
- [.github/workflows/builds.yml](.github/workflows/builds.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/codeqlpy.yml](.github/workflows/codeqlpy.yml)
- [.github/workflows/commits.yml](.github/workflows/commits.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/formatting.yml](.github/workflows/formatting.yml)
- [.github/workflows/nix.yml](.github/workflows/nix.yml)
- [.github/workflows/prepare-deps.yml](.github/workflows/prepare-deps.yml)
- [.github/workflows/rust-checks.yml](.github/workflows/rust-checks.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.github/workflows/scan-build.yml](.github/workflows/scan-build.yml)
- [.github/workflows/scorecards-analysis.yml](.github/workflows/scorecards-analysis.yml)
- [ChangeLog](ChangeLog)
- [configure.ac](configure.ac)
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
- [src/output-tx.c](src/output-tx.c)

</details>



## Purpose and Scope

This document covers the build system architecture, C-Rust integration mechanics, and development workflows for Suricata. It explains how the hybrid C-Rust codebase is configured, compiled, and tested across multiple platforms through Autoconf, Makefiles, Cargo, and GitHub Actions CI/CD.

For information about runtime configuration, see [Configuration System](#2.2). For application layer parser registration specifically, see [Parser Framework and Registration](#5.1).

---

## Build Configuration System

Suricata uses **GNU Autoconf** for build configuration, with [configure.ac]() as the main configuration script. This generates platform-specific build settings and detects available libraries.

### Configuration Phase

```mermaid
flowchart TB
    ACLOCAL["autogen.sh<br/>Runs aclocal + autoconf"]
    CONFIGURE["configure.ac<br/>AC_INIT, AC_CHECK_*"]
    
    ACLOCAL --> CONFIGURE
    CONFIGURE --> CHECKS["Dependency Checks"]
    
    CHECKS --> COMPILER["Compiler Detection<br/>GCC vs Clang"]
    CHECKS --> LIBS["Library Detection<br/>pcre2, yaml, jansson"]
    CHECKS --> FEATURES["Feature Detection<br/>eBPF, DPDK, Hyperscan"]
    CHECKS --> PLATFORM["Platform Detection<br/>Linux, BSD, Darwin"]
    
    COMPILER --> CFLAGS["Generate CFLAGS"]
    LIBS --> LDFLAGS["Generate LDFLAGS"]
    FEATURES --> DEFINES["Generate AC_DEFINE"]
    PLATFORM --> OSFLAGS["OS-Specific Flags"]
    
    CFLAGS --> AUTOCONF["src/autoconf.h"]
    LDFLAGS --> AUTOCONF
    DEFINES --> AUTOCONF
    OSFLAGS --> AUTOCONF
    
    AUTOCONF --> MAKEFILES["Generate Makefiles"]
    MAKEFILES --> RUSTCFG["Configure Rust Build"]
```

**Sources:** [configure.ac:1-2889]()

### Key Configuration Checks

The configuration script performs several critical checks:

| Check Type | Function | Purpose |
|------------|----------|---------|
| Compiler | [configure.ac:15-29]() | Detects GCC or Clang, sets compiler-specific flags |
| C11 Support | [configure.ac:308-322]() | Verifies C11 with thread-local storage (`_Thread_local`) |
| Thread-Local | [configure.ac:336-346]() | Falls back to GNU `__thread` if C11 TLS unavailable |
| Linker Groups | [configure.ac:325-333]() | Tests for `--start-group` support (circular dependencies) |
| Libraries | [configure.ac:596-745]() | zlib, pcre2, yaml, pthread, hwloc |
| Optional Features | [configure.ac:674-712]() | Hyperscan, eBPF, DPDK, netfilter |

**Sources:** [configure.ac:308-346](), [configure.ac:596-745]()

### Platform-Specific Configuration

```mermaid
flowchart LR
    PLATFORM["Platform Detection<br/>configure.ac:246-304"]
    
    PLATFORM --> FREEBSD["FreeBSD<br/>-DOS_FREEBSD<br/>-I/usr/local/include"]
    PLATFORM --> OPENBSD["OpenBSD<br/>-D__OpenBSD__<br/>-lc++ -lc++abi"]
    PLATFORM --> DARWIN["Darwin/macOS<br/>-DOS_DARWIN<br/>-framework Security"]
    PLATFORM --> LINUX["Linux<br/>-fPIC -DOS_LINUX<br/>-ldl -lrt -lm"]
    PLATFORM --> WINDOWS["Windows/MinGW<br/>-DOS_WIN32<br/>-lws2_32 -liphlpapi"]
    
    LINUX --> SYSTEMD["Enable systemd<br/>AC_DEFINE SYSTEMD_NOTIFY"]
```

**Sources:** [configure.ac:246-305]()

### Generated Build Artifacts

Configuration produces:

- `src/autoconf.h` - C preprocessor defines for conditional compilation
- `config.status` - Regenerates configuration
- `Makefile` (top-level) and `src/Makefile` - C build rules
- `rust/Cargo.toml` - Rust dependencies (from `rust/Cargo.toml.in`)
- `rust/.cargo/config.toml` - Cargo configuration

**Sources:** [configure.ac:1-6]()

---

## C Build System

The C portion of Suricata is built using traditional Makefiles generated by Automake. The build produces `libsuricata_c.a` (static library) and the `suricata` binary.

### C Build Flow

```mermaid
flowchart TB
    MAKEAM["src/Makefile.am<br/>C Source Definitions"]
    CSRC["~600 C Source Files<br/>src/*.c"]
    CHEADER["~400 C Headers<br/>src/*.h"]
    
    MAKEAM --> COMPILE["Compilation<br/>$(CC) $(CFLAGS)"]
    CSRC --> COMPILE
    CHEADER --> COMPILE
    
    COMPILE --> OBJFILES["Object Files<br/>*.o"]
    OBJFILES --> AR["Archive<br/>ar rcs"]
    AR --> LIBCSTATIC["libsuricata_c.a<br/>Static Library"]
    
    LIBCSTATIC --> LINK["Final Linking"]
    RUSTLIB["libsuricata_rust.a"] --> LINK
    
    LINK --> BINARY["suricata<br/>Main Binary"]
    
    MAKEAM --> SHAREDLIB["Optional Shared Lib"]
    SHAREDLIB --> LIBCSO["libsuricata.so"]
```

**Sources:** [src/Makefile.am:1-500]() (implied structure)

### Compiler Flags

Suricata uses strict compilation flags to catch errors early:

```c
// From configure.ac and .github/workflows/builds.yml
DEFAULT_CFLAGS = "-Wall -Wextra -Werror -Wno-unused-parameter -Wno-unused-function"

// Additional flags based on compiler:
// GCC: -Wextra
// Clang: -Wextra -Werror-implicit-function-declaration -Wno-error=unused-command-line-argument
```

**Sources:** [.github/workflows/builds.yml:30](), [configure.ac:42-60]()

### Conditional Compilation

The generated `src/autoconf.h` contains platform and feature defines:

```c
// Examples of defines in autoconf.h
#define HAVE_PCRE2 1
#define HAVE_PTHREAD_SPIN_UNLOCK 1
#define TLS_C11 1
#define BUILD_HYPERSCAN 1
#define SYSTEMD_NOTIFY 1
```

**Sources:** [configure.ac:3]()

---

## Rust Build System

Rust code is compiled using Cargo with custom integration into the Autotools build system. The Rust portion produces `libsuricata_rust.a`.

### Rust Build Flow

```mermaid
flowchart TB
    CARGOIN["rust/Cargo.toml.in<br/>Template with @PACKAGE_VERSION@"]
    CONFIGURE["configure"]
    
    CONFIGURE --> CARGOTOML["rust/Cargo.toml<br/>Actual dependency file"]
    CARGOIN --> CARGOTOML
    
    CARGOTOML --> WORKSPACE["Cargo Workspace<br/>Members: ., derive, sys, htp"]
    
    WORKSPACE --> MAIN["Main Crate<br/>rust/src/lib.rs"]
    WORKSPACE --> DERIVE["Derive Macros<br/>rust/derive/"]
    WORKSPACE --> SYS["FFI Bindings<br/>rust/sys/"]
    WORKSPACE --> HTP["libhtp Bindings<br/>rust/htp/"]
    
    MAIN --> FEATURES["Feature Flags<br/>strict, debug, ja3, ja4"]
    
    FEATURES --> CARGOBUILD["cargo build<br/>--release or debug"]
    CARGOBUILD --> RUSTLIB["target/.../libsuricata.a"]
    
    RUSTLIB --> RENAME["Copy/Rename<br/>libsuricata_rust.a"]
```

**Sources:** [rust/Cargo.toml.in:1-96](), [rust/Makefile.am:67-86]()

### Cargo Workspace Structure

The Rust build uses a workspace to organize multiple crates:

| Crate | Purpose | Location |
|-------|---------|----------|
| `suricata` | Main Rust library with protocol parsers | [rust/src/]() |
| `suricata-derive` | Procedural macros for `AppLayerEvent` etc. | [rust/derive/]() |
| `suricata-sys` | C bindings generated by bindgen | [rust/sys/]() |
| `suricata-htp` | Rust wrapper for libhtp | [rust/htp/]() |
| `suricatasc` | Python control client (Rust port) | [rust/suricatasc/]() |
| `suricatactl` | Control utility | [rust/suricatactl/]() |

**Sources:** [rust/Cargo.toml.in:9-23]()

### Rust Feature Flags

```mermaid
flowchart LR
    FEATURES["Cargo Features"]
    
    FEATURES --> STRICT["strict<br/>Extra compiler warnings"]
    FEATURES --> DEBUG["debug<br/>SCLogDebug! enabled"]
    FEATURES --> DEBUGVAL["debug-validate<br/>DEBUG_VALIDATE_BUG_ON"]
    FEATURES --> JA3["ja3<br/>JA3 fingerprinting"]
    FEATURES --> JA4["ja4<br/>JA4 fingerprinting"]
    
    MAKEFILE["rust/Makefile.am"] --> FEATURES
    CONFIGURE["configure --enable-*"] --> MAKEFILE
```

Enabled via `rust/Makefile.am`:
```makefile
if HAVE_JA3
RUST_FEATURES += ja3
endif
if DEBUG
RUST_FEATURES += debug
endif
```

**Sources:** [rust/Cargo.toml.in:32-37](), [rust/Makefile.am:30-44]()

### Rust Dependencies

Key external crates used:

| Crate | Version | Purpose |
|-------|---------|---------|
| `nom7/nom8` | 7.1/8.0 | Parser combinators for protocol parsing |
| `bitflags` | 1.3.2 | Type-safe bit flag structures |
| `der-parser` | 9.0.0 | ASN.1/DER parsing for certificates |
| `tls-parser` | 0.11.0 | TLS record parsing |
| `kerberos-parser` | 0.8.0 | Kerberos protocol support |
| `sawp-modbus` | 0.13.1 | Modbus protocol |
| `lzma-rs` | 0.2.0 | LZMA decompression |
| `aes-gcm` | 0.10.3 | AES-GCM encryption (QUIC) |

**Sources:** [rust/Cargo.toml.in:39-95]()

### Cargo Build Integration

The Rust build is integrated into the C build via [rust/Makefile.am]():

```makefile
all-local: Cargo.toml
    cd $(abs_top_srcdir)/rust && \
        CC="$(CC)" AR="$(AR)" RANLIB="$(RANLIB)" \
        $(CARGO_ENV) \
        $(CARGO) build $(RELEASE) $(NIGHTLY_ARGS) \
            --features "$(RUST_FEATURES)" $(RUST_TARGET)
```

**Sources:** [rust/Makefile.am:67-77]()

---

## C-Rust FFI Integration

Suricata uses bidirectional FFI with two code generation tools:

1. **bindgen**: Generates Rust bindings from C headers (C → Rust)
2. **cbindgen**: Generates C headers from Rust code (Rust → C)

For detailed FFI patterns and trait abstractions, see [C-Rust FFI Integration](#7.2).

### FFI Architecture

```mermaid
flowchart TB
    subgraph "C Side"
        BINDGENH["src/bindgen.h<br/>C API for Rust"]
        CSRC["C Source Files<br/>app-layer-parser.c, etc."]
        LIBCSTATIC["libsuricata_c.a"]
    end
    
    subgraph "Bindgen Generation"
        BINDGENH --> BINDGEN["bindgen tool<br/>C header parser"]
        BINDGEN --> SYSRS["rust/sys/src/sys.rs<br/>Rust FFI types + extern fns"]
    end
    
    subgraph "Rust Side"
        RUSTSRC["Rust Source<br/>Protocol parsers"]
        RUSTLIB["libsuricata_rust.a"]
    end
    
    subgraph "cbindgen Generation"
        RUSTSRC --> CBINDGEN["cbindgen tool<br/>Rust AST parser"]
        CBINDGEN --> RUSTH["gen/rust-bindings.h<br/>C prototypes for Rust"]
    end
    
    SYSRS --> RUSTSRC
    RUSTH --> CSRC
    
    LIBCSTATIC --> LINKER["Linker with<br/>--start-group/--end-group"]
    RUSTLIB --> LINKER
    LINKER --> SURICATA["suricata binary"]
    
    style BINDGEN fill:#f9f9f9
    style CBINDGEN fill:#f9f9f9
```

**Sources:** [rust/Makefile.am:134-174](), [rust/Makefile.am:176-192]()

### Bindgen: C → Rust Bindings

`bindgen` generates Rust FFI declarations from [src/bindgen.h]():

```bash
# From rust/Makefile.am:135-154
$(BINDGEN) \
    -o sys/src/sys.rs.tmp \
    --rust-target 1.68 \
    --no-layout-tests \
    --allowlist-type 'AppProto.*' \
    --allowlist-function 'SC.*' \
    --opaque-type 'SCConfNode' \
    $(abs_top_srcdir)/src/bindgen.h \
    -- -DHAVE_CONFIG_H -I../src $(CPPFLAGS)
```

This generates [rust/sys/src/sys.rs]() with:

```rust
// Auto-generated from src/bindgen.h
pub type AppProto = u16;

#[repr(C)]
pub struct StreamSlice {
    pub input: *const u8,
    pub input_len: u32,
    pub flags: u8,
    pub offset: u64,
}

extern "C" {
    pub fn AppProtoToString(alproto: AppProto) -> *const c_char;
    pub fn SCAppLayerRegisterParser(det: *const AppLayerParser, alproto: AppProto) -> c_int;
}
```

**Sources:** [rust/Makefile.am:134-174](), [rust/sys/src/sys.rs:1-50](), [src/bindgen.h:1-20]()

### cbindgen: Rust → C Headers

`cbindgen` generates C headers from Rust code:

```bash
# From rust/Makefile.am:177-180
CARGO=$(CARGO) $(CBINDGEN) \
    --config cbindgen.toml \
    --quiet --verify \
    --output gen/rust-bindings.h
```

Configuration in [rust/cbindgen.toml]() specifies:
- Which Rust functions to export
- Type mappings (e.g., `bool` → `bool`)
- Documentation style

Generated [rust/gen/rust-bindings.h]() contains:

```c
// Auto-generated from Rust code
extern bool rs_smb_tx_get_status(...);
extern void *rs_quic_state_new(void *_orig_state, AppProto _alproto);
extern AppLayerResult rs_quic_parse_ts(...);
```

**Sources:** [rust/Makefile.am:176-192](), [rust/cbindgen.toml:1-50]() (implied)

### Circular Dependency Resolution

C and Rust libraries have circular dependencies (C calls Rust parsers, Rust calls C utilities). The linker uses special flags:

```makefile
# Linker flags for circular dependencies
LDFLAGS += -Wl,--start-group libsuricata_c.a libsuricata_rust.a -Wl,--end-group
```

**Sources:** [configure.ac:325-333]()

### FFI Type Mapping

| C Type | Rust Type | Notes |
|--------|-----------|-------|
| `uint8_t` | `u8` | Direct mapping |
| `void *` | `*mut c_void` | Opaque pointers for state |
| `const char *` | `*const c_char` | C strings |
| `AppProto` | `u16` | typedef'd in C, type alias in Rust |
| `bool` | `bool` | C99 `_Bool` |
| `Flow *` | `*mut Flow_` | Opaque struct with forward declaration |

**Sources:** [rust/sys/src/sys.rs:4-50](), [src/app-layer-parser.h:33-40]()

---

## CI/CD Pipeline

Suricata uses **GitHub Actions** for continuous integration with extensive testing across multiple distributions and configurations.

### CI/CD Architecture

```mermaid
flowchart TB
    TRIGGER["Trigger<br/>push/PR/schedule"]
    
    TRIGGER --> PREP["prepare-deps<br/>Bundle suricata-update/verify"]
    TRIGGER --> CBIND["prepare-cbindgen<br/>Build static cbindgen"]
    
    PREP --> ALMA10["AlmaLinux 10<br/>Schema, plugins, distcheck"]
    CBIND --> ALMA10
    
    PREP --> ALMA9["AlmaLinux 9<br/>Schema validation"]
    CBIND --> ALMA9
    
    PREP --> ALMA9TPL["AlmaLinux 9<br/>Template generators"]
    CBIND --> ALMA9TPL
    
    PREP --> ALMA8["AlmaLinux 8<br/>Duplicate SID check"]
    CBIND --> ALMA8
    
    PREP --> CENTOS9["CentOS Stream 9<br/>nDPI plugin"]
    
    PREP --> FEDORA43CC["Fedora 43<br/>Clang + asan + systemd"]
    CBIND --> FEDORA43CC
    
    PREP --> FEDORA43GCC["Fedora 43<br/>GCC + asan + flto"]
    CBIND --> FEDORA43GCC
    
    PREP --> FEDORA43COV["Fedora 43<br/>Coverage codecov"]
    CBIND --> FEDORA43COV
    
    PREP --> RPMS["RPM Builds<br/>Fedora 43, AlmaLinux 9"]
    
    ALMA10 --> ARTIFACTS["Build Artifacts<br/>Binaries, RPMs, logs"]
    FEDORA43CC --> ARTIFACTS
    FEDORA43GCC --> ARTIFACTS
    FEDORA43COV --> CODECOV["Upload to Codecov"]
    RPMS --> ARTIFACTS
```

**Sources:** [.github/workflows/builds.yml:1-1363]()

### CI/CD Job Matrix

| Job Name | Container | Compiler | Key Tests | Purpose |
|----------|-----------|----------|-----------|---------|
| `almalinux-10` | AlmaLinux 10 | GCC | distcheck, plugins, schema | Main validation + PDF docs |
| `almalinux-9` | AlmaLinux 9 | GCC | schema, plugins | Stability testing |
| `almalinux-9-templates` | AlmaLinux 9 | GCC | Template generation | Test `setup-app-layer.py` |
| `almalinux-8` | AlmaLinux 8 | GCC/Rust toolset | Duplicate SIDs | Older distro support |
| `centos-stream9` | CentOS Stream | GCC | nDPI integration | Plugin testing |
| `fedora-43-clang` | Fedora 43 | Clang | asan, Hyperscan, systemd | Memory safety + features |
| `fedora-43-gcc` | Fedora 43 | GCC | asan, flto, Hyperscan | LTO optimization testing |
| `fedora-43-sv-codecov` | Fedora 43 | Clang | Coverage + suricata-verify | Code coverage metrics |
| `rpms` | AlmaLinux 9, Fedora 43 | GCC | RPM build | Package testing |

**Sources:** [.github/workflows/builds.yml:70-575]()

### Build Workflow: AlmaLinux 10 Example

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant DNF as Package Manager
    participant PREP as prepare-deps
    participant CFG as configure
    participant MAKE as make
    participant TEST as Test Suite
    
    GH->>DNF: Install build dependencies
    DNF-->>GH: autoconf, gcc, rust-toolset, etc.
    
    GH->>PREP: Download artifacts
    PREP-->>GH: suricata-update.tar.gz, suricata-verify.tar.gz
    
    GH->>CFG: ./autogen.sh && ./configure
    CFG-->>GH: Generate Makefiles + autoconf.h
    
    GH->>MAKE: make -j CPUS distcheck
    MAKE->>MAKE: Compile C sources
    MAKE->>MAKE: Build Rust (cargo build)
    MAKE->>MAKE: Link binaries
    MAKE->>MAKE: Run unit tests
    MAKE->>MAKE: Build docs (PDF)
    MAKE->>MAKE: Test distribution tarball
    MAKE-->>GH: Success
    
    GH->>TEST: Test plugins
    TEST->>TEST: ci-capture plugin
    TEST->>TEST: altemplate plugin
    TEST->>TEST: c-json-filetype plugin
    TEST-->>GH: All pass
    
    GH->>TEST: Validate schema
    TEST->>TEST: Check schema.json ordering
    TEST->>TEST: Check additionalProperties
    TEST-->>GH: Schema valid
```

**Sources:** [.github/workflows/builds.yml:70-246]()

### Test Types

The CI pipeline runs multiple test categories:

1. **Unit Tests**: C and Rust unit tests via `make check`
2. **Integration Tests**: suricata-verify test suite (1000+ tests)
3. **Plugin Tests**: Load and execute example plugins
4. **Library Tests**: Build examples against installed headers
5. **Static Analysis**: scan-build, CodeQL, clippy
6. **Format Checks**: clang-format, rustfmt
7. **Schema Validation**: EVE schema ordering and completeness
8. **Commit Checks**: Build every commit in a PR

**Sources:** [.github/workflows/builds.yml:179-245](), [.github/workflows/commits.yml:1-105]()

### Static Analysis Workflows

```mermaid
flowchart LR
    PUSH["Push/PR"]
    
    PUSH --> CODEQL["CodeQL<br/>C/Rust Security"]
    PUSH --> SCANBUILD["scan-build<br/>Clang Static Analyzer"]
    PUSH --> FORMATTING["clang-format-14<br/>Code Style"]
    PUSH --> RUSTCHECK["Cargo Check<br/>clippy + fmt"]
    PUSH --> COMMITS["Commit Check<br/>Build all commits"]
    
    CODEQL --> RESULTS["Security Alerts"]
    SCANBUILD --> RESULTS
    FORMATTING --> FAIL["Fail if not formatted"]
    RUSTCHECK --> FAIL
    COMMITS --> FAIL
```

**Sources:** [.github/workflows/codeql.yml:1-66](), [.github/workflows/scan-build.yml:1-96](), [.github/workflows/formatting.yml:1-165](), [.github/workflows/rust.yml:1-115](), [.github/workflows/commits.yml:1-105]()

---

## Development Workflows

### Building from Source

```bash
# 1. Bootstrap (generate configure script)
./autogen.sh

# 2. Configure with options
./configure \
    --prefix=/usr/local \
    --enable-debug \
    --enable-unittests \
    --enable-warnings \
    --enable-rust-strict \
    --enable-hyperscan

# 3. Build
make -j$(nproc)

# 4. Run tests
make check

# 5. Install
sudo make install
sudo make install-conf  # Install default configs
```

**Sources:** [configure.ac:1-6](), [.github/workflows/builds.yml:152-160]()

### Common Configure Options

| Option | Effect |
|--------|--------|
| `--enable-debug` | Enable `SCLogDebug()` statements |
| `--enable-unittests` | Compile unit test code |
| `--enable-warnings` | Enable `-Wall -Wextra -Werror` |
| `--enable-rust-strict` | Extra Rust compiler warnings |
| `--enable-gccprofile` | Enable profiling with `-pg` |
| `--enable-gccmarch-native` | Optimize for local CPU (`-march=native`) |
| `--enable-hyperscan` | Enable Hyperscan pattern matching |
| `--enable-dpdk` | Enable DPDK packet capture |
| `--enable-ebpf-build` | Build eBPF filter programs |
| `--disable-shared` | Static linking only |

**Sources:** [configure.ac:473-527](), [configure.ac:674-712](), [configure.ac:436-467]()

### Cross-Compilation

For cross-compilation (e.g., ARM targets):

```bash
# Set Rust target
export RUST_TARGET="--target aarch64-unknown-linux-gnu"

# Configure with host triplet
./configure \
    --host=aarch64-linux-gnu \
    CC=aarch64-linux-gnu-gcc \
    AR=aarch64-linux-gnu-ar
```

**Sources:** [rust/Makefile.am:46-48]()

### Developer Tools

#### Regenerating FFI Bindings

```bash
# Update C → Rust bindings
cd rust
make update-bindings

# Update Rust → C headers (automatic during build)
make gen/rust-bindings.h
```

**Sources:** [rust/Makefile.am:134-174]()

#### Format Checking

```bash
# C code formatting
git-clang-format-14 origin/main

# Rust code formatting
cd rust
cargo fmt --check
cargo clippy --all-features
```

**Sources:** [.github/workflows/formatting.yml:109-151](), [.github/workflows/rust.yml:83-96]()

#### Adding a New Protocol Parser

Suricata provides a script to generate parser templates:

```bash
# Generate parser boilerplate
./scripts/setup-app-layer.py --parser --logger --detect FooBar payload

# This creates:
# - rust/src/applayerfoobar/ (Rust parser code)
# - Makefile entries
# - Registration stubs
```

**Sources:** [.github/workflows/builds.yml:492-501]()

### Plugin Development

Suricata supports three plugin types:

1. **Capture Plugins**: Custom packet sources
2. **App-Layer Plugins**: Protocol parsers
3. **Output Plugins**: Custom logging

Example plugin build workflow:

```bash
# Build in-tree plugin
cd examples/plugins/altemplate
cargo build

# Test plugin
../../../src/suricata \
    --set plugins.0=./target/debug/libsuricata_altemplate.so \
    -r test.pcap
```

**Sources:** [.github/workflows/builds.yml:187-194]()

### Library Usage

Suricata can be built as a library for embedding:

```bash
# Install library and headers
make install-library
make install-headers

# Headers installed to: /usr/local/include/suricata/
# Libraries installed to: /usr/local/lib/libsuricata_c.a, libsuricata_rust.a
```

Example library usage:
```bash
# Build against installed library
cd examples/lib/simple
make -f Makefile.example

# Uses libsuricata-config tool
CFLAGS=$(libsuricata-config --cflags)
LDFLAGS=$(libsuricata-config --libs)
```

**Sources:** [.github/workflows/builds.yml:208-220](), [.github/workflows/builds.yml:229-239]()

### Release Process

1. **Version Update**: Update version in [configure.ac:1]() (`AC_INIT`)
2. **Changelog**: Update [ChangeLog:1-50]() with release notes
3. **Dependency Locks**: Update [rust/Cargo.lock.in]() via `make update-lock`
4. **Distribution Archive**: Create with `make dist` or `make distcheck`
5. **Tag Release**: Git tag with version (e.g., `suricata-8.0.0`)
6. **Build Packages**: RPMs built via [.github/workflows/builds.yml:503-576]()

**Sources:** [configure.ac:1](), [rust/Makefile.am:216-218]()

---

## Build System File Reference

| File | Purpose |
|------|---------|
| [configure.ac]() | Autoconf configuration script |
| [Makefile.am]() | Top-level Automake file |
| [src/Makefile.am]() | C source build rules |
| [rust/Makefile.am]() | Rust build integration |
| [rust/Cargo.toml.in]() | Rust dependency template |
| [rust/Cargo.lock.in]() | Locked Rust dependencies |
| [rust/cbindgen.toml]() | cbindgen configuration |
| [src/bindgen.h]() | C API exposed to Rust |
| [.github/workflows/builds.yml]() | Main CI/CD pipeline |
| [.github/workflows/codeql.yml]() | Security scanning |
| [.github/workflows/rust.yml]() | Rust checks (clippy, fmt) |

**Sources:** All files listed in table

---

# Page: Build Configuration and Dependencies

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [configure.ac](configure.ac)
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
- [src/output-tx.c](src/output-tx.c)

</details>



This document describes Suricata's build configuration system, covering the Autotools-based configuration, Rust integration, and dependency management. It explains how the build system detects libraries, configures features, and coordinates between C and Rust components.

For information about CI/CD workflows and testing infrastructure, see [CI/CD Workflows](#7.2). For details about Rust-specific components and FFI bindings, see [Rust Integration](#7.3).

## Configuration System Overview

Suricata uses GNU Autotools as its primary build configuration system, with integrated support for Rust components via Cargo. The build system handles compiler detection, library dependency resolution, feature flag coordination, and cross-compilation support.

```mermaid
graph TB
    subgraph "Configuration Phase"
        AC["configure.ac<br/>Main Config Script"]
        M4["m4/<br/>Macro Definitions"]
        AC_H["autoconf.h<br/>Generated Headers"]
    end
    
    subgraph "Rust Integration"
        CARGO_TOML["Cargo.toml.in<br/>Template"]
        CARGO_LOCK["Cargo.lock.in<br/>Dependency Lock"]
        RUST_MK["rust/Makefile.am<br/>Build Rules"]
    end
    
    subgraph "Build Targets"
        MAKEFILES["Generated Makefiles"]
        RUST_LIB["libsuricata_rust.a<br/>Static Library"]
        CBIND["rust-bindings.h<br/>C Headers"]
    end
    
    AC --> AC_H
    AC --> MAKEFILES
    CARGO_TOML --> RUST_LIB
    CARGO_LOCK --> RUST_LIB
    RUST_MK --> RUST_LIB
    RUST_LIB --> CBIND
    MAKEFILES --> RUST_MK
    
    AC_H --> MAKEFILES
    CBIND --> MAKEFILES
```

**Configuration Flow Architecture**

The build configuration follows a two-phase approach where Autotools handles system detection and feature configuration, while Cargo manages Rust-specific dependencies and compilation.

Sources: [configure.ac:1-100](), [rust/Cargo.toml.in:1-94](), [rust/Makefile.am:1-50]()

## Autotools Configuration System

The primary configuration is handled by `configure.ac`, which performs extensive system detection and feature configuration. The script supports over 100 configuration options and detects dozens of system libraries.

### Compiler Detection and Configuration

The build system detects and configures the appropriate compiler toolchain:

```mermaid
graph LR
    START["./configure"] --> DETECT["Compiler Detection"]
    DETECT --> GCC["GCC Path<br/>gccver/gccvernum"]
    DETECT --> CLANG["Clang Path<br/>CLANG variable"]
    
    GCC --> GCC_FLAGS["GCC_CFLAGS<br/>-Wextra -Werror-implicit"]
    CLANG --> CLANG_FLAGS["CLANG_CFLAGS<br/>-Wno-error=unused-command"]
    
    GCC_FLAGS --> FEATURE_TEST["Feature Testing<br/>C11/TLS support"]
    CLANG_FLAGS --> FEATURE_TEST
    
    FEATURE_TEST --> EBPF_CHECK["eBPF Support<br/>LLC detection"]
    EBPF_CHECK --> OUTPUT["Compiler Config<br/>CFLAGS/LDFLAGS"]
```

**Compiler Detection and Feature Testing Flow**

The configure script performs compile-time feature detection to enable appropriate compiler-specific optimizations and warnings.

Sources: [configure.ac:15-67](), [configure.ac:324-346](), [configure.ac:480-518]()

### Library Dependency Detection

The configuration system detects required and optional system libraries:

| Library Category | Required Libraries | Optional Libraries |
|------------------|-------------------|-------------------|
| Core Dependencies | zlib, pcre2, libyaml, libpthread, jansson | hyperscan, hwloc |
| Network Libraries | libnetfilter_queue, libnfnetlink | - |
| Crypto Libraries | - | openssl, gnutls |
| Platform Specific | - | wpcap (Windows) |

The detection process uses `pkg-config` where available and falls back to manual header/library searches:

```mermaid
graph TD
    PKG_CONFIG["pkg-config Available?"] --> |Yes| PKG_DETECT["PKG_CHECK_MODULES"]
    PKG_CONFIG --> |No| MANUAL["Manual Detection"]
    
    PKG_DETECT --> PKG_SUCCESS["Library Found<br/>Set CFLAGS/LIBS"]
    PKG_DETECT --> PKG_FAIL["Package Not Found"]
    
    MANUAL --> HDR_CHECK["AC_CHECK_HEADER"]
    HDR_CHECK --> LIB_CHECK["AC_CHECK_LIB"]
    LIB_CHECK --> MAN_SUCCESS["Library Found<br/>Set LDFLAGS"]
    LIB_CHECK --> MAN_FAIL["Library Missing"]
    
    PKG_FAIL --> ERROR["Configuration Error<br/>Exit with Message"]
    MAN_FAIL --> ERROR
    
    PKG_SUCCESS --> FEATURE["Enable Feature<br/>AC_DEFINE"]
    MAN_SUCCESS --> FEATURE
```

**Library Detection Process Flow**

Sources: [configure.ac:596-892](), [configure.ac:674-711](), [configure.ac:713-745]()

## Rust Build Integration

Suricata integrates Rust components through a coordinated build system that manages both C and Rust compilation phases.

### Workspace Configuration

The Rust workspace is defined in `Cargo.toml.in` template file:

```mermaid
graph TB
    subgraph "Workspace Structure"
        ROOT["suricata<br/>Root Crate"]
        DERIVE["suricata-derive<br/>Procedural Macros"]
        SYS["suricata-sys<br/>FFI Bindings"]
        HTP["suricata-htp<br/>HTTP Parser"]
        SURICATACTL["suricatactl<br/>Control Tool"]
        SURICATASC["suricatasc<br/>Client Tool"]
    end
    
    subgraph "Build Configuration"
        FEATURES["Cargo Features<br/>ja3, ja4, debug"]
        PROFILE["Build Profile<br/>release/debug"]
        TARGET["Target Platform<br/>cross-compile"]
    end
    
    ROOT --> DERIVE
    ROOT --> SYS
    ROOT --> HTP
    ROOT --> SURICATACTL
    ROOT --> SURICATASC
    
    FEATURES --> ROOT
    PROFILE --> ROOT
    TARGET --> ROOT
```

**Rust Workspace Structure and Dependencies**

The workspace uses a multi-crate structure with shared dependencies and coordinated feature flags.

Sources: [rust/Cargo.toml.in:9-23](), [rust/Cargo.toml.in:32-37](), [rust/Cargo.toml.in:39-91]()

### Build Coordination

The Rust build is coordinated through `rust/Makefile.am`:

```mermaid
sequenceDiagram
    participant Configure as "./configure"
    participant Make as "make"
    participant Cargo as "cargo build"
    participant Bindgen as "bindgen"
    participant CBind as "cbindgen"
    
    Configure->>Make: Generate Makefiles
    Make->>Cargo: CARGO_ENV vars
    Make->>Cargo: Feature flags (RUST_FEATURES)
    Cargo->>Cargo: Build Rust library
    Make->>CBind: Generate rust-bindings.h
    Make->>Bindgen: Update FFI bindings
    CBind->>Make: C header files
    Make->>Make: Link libsuricata_rust.a
```

**Build Coordination Sequence**

The build process coordinates between Autotools, Cargo, and binding generation tools to produce the final integrated binary.

Sources: [rust/Makefile.am:67-87](), [rust/Makefile.am:172-188](), [rust/Makefile.am:134-170]()

## Dependency Management

Suricata manages dependencies through multiple systems depending on the component type.

### System Library Dependencies

Required system libraries are detected during configuration:

| Library | Purpose | Detection Method | Failure Behavior |
|---------|---------|------------------|------------------|
| `zlib` | Compression support | `AC_CHECK_LIB` | Exit with error |
| `pcre2` | Regular expressions | `AC_CHECK_LIB` + JIT detection | Exit with error |
| `libyaml` | Configuration parsing | `AC_CHECK_LIB` | Exit with error |
| `jansson` | JSON handling | `AC_CHECK_LIB` | Exit with error |
| `libpthread` | Threading support | `AC_CHECK_LIB` | Exit with error |

Optional libraries enable additional features:

```mermaid
graph LR
    subgraph "Optional Dependencies"
        HYPER["libhs<br/>Hyperscan"]
        HWLOC["libhwloc<br/>CPU Topology"]
        NFQUEUE["libnetfilter_queue<br/>NFQUEUE Support"]
        NFLOG["libnetfilter_log<br/>NFLOG Support"]
    end
    
    subgraph "Feature Enablement"
        HYPER --> HYPER_DEF["BUILD_HYPERSCAN<br/>AC_DEFINE"]
        HWLOC --> HWLOC_DEF["HAVE_HWLOC<br/>AC_DEFINE"]
        NFQUEUE --> NFQ_DEF["NFQ<br/>AC_DEFINE"]
        NFLOG --> NFLOG_DEF["NFLOG<br/>AC_DEFINE"]
    end
    
    subgraph "Conditional Compilation"
        HYPER_DEF --> HYPER_CODE["#ifdef BUILD_HYPERSCAN<br/>Hyperscan Code"]
        HWLOC_DEF --> HWLOC_CODE["#ifdef HAVE_HWLOC<br/>HWLOC Code"]
        NFQ_DEF --> NFQ_CODE["#ifdef NFQ<br/>NFQUEUE Code"]
    end
```

**Optional Dependency Feature Enablement**

Sources: [configure.ac:673-711](), [configure.ac:747-772](), [configure.ac:894-943]()

### Rust Crate Dependencies

Rust dependencies are managed through `Cargo.lock.in`:

```mermaid
graph TB
    subgraph "Core Dependencies"
        NOM["nom7<br/>Parser Combinators"]
        BITFLAGS["bitflags<br/>Bit Manipulation"]
        BYTEORDER["byteorder<br/>Endian Handling"]
        LIBC["libc<br/>System Calls"]
    end
    
    subgraph "Crypto Dependencies" 
        AES["aes<br/>AES Encryption"]
        SHA2["sha2<br/>Hash Functions"]
        HKDF["hkdf<br/>Key Derivation"]
        TLS_PARSER["tls-parser<br/>TLS Parsing"]
    end
    
    subgraph "Protocol Parsers"
        SAWP["sawp-modbus<br/>Modbus Parser"]
        NTP["ntp-parser<br/>NTP Parser"]
        KERBEROS["kerberos-parser<br/>Kerberos Parser"]
        LDAP["ldap-parser<br/>LDAP Parser"]
    end
    
    subgraph "Generated Bindings"
        SYS_CRATE["suricata-sys<br/>C FFI Bindings"]
        LUA_SYS["suricata-lua-sys<br/>Lua FFI"]
    end
```

**Rust Dependency Categories**

The Rust dependency tree includes parsers, crypto libraries, and FFI bindings with specific version constraints.

Sources: [rust/Cargo.toml.in:39-91](), [rust/Cargo.lock.in:1-50]()

## Build Features and Configuration Options

The build system supports extensive feature configuration through command-line options and environment variables.

### Core Build Features

| Feature | Configure Flag | Default | Purpose |
|---------|---------------|---------|---------|
| Debug Build | `--enable-debug` | no | Enable debug symbols and logging |
| Unit Tests | `--enable-unittests` | no | Build with unit test support |
| Profiling | `--enable-profiling` | no | Enable performance profiling |
| GCC Hardening | `--enable-gccprotect` | no | Enable security hardening flags |
| eBPF Build | `--enable-ebpf-build` | no | Compile eBPF programs |

### Rust Feature Coordination

Features are coordinated between C configure flags and Rust feature flags:

```mermaid
graph LR
    subgraph "Configure Flags"
        DEBUG_FLAG["--enable-debug"]
        JA3_FLAG["--enable-ja3"] 
        JA4_FLAG["--enable-ja4"]
        VALIDATE_FLAG["--enable-debug-validation"]
    end
    
    subgraph "Rust Features"
        RUST_DEBUG["debug"]
        RUST_JA3["ja3"]
        RUST_JA4["ja4"] 
        RUST_VALIDATE["debug-validate"]
    end
    
    subgraph "Makefile Variables"
        RUST_FEATURES["RUST_FEATURES<br/>Space-separated list"]
    end
    
    DEBUG_FLAG --> RUST_DEBUG
    JA3_FLAG --> RUST_JA3
    JA4_FLAG --> RUST_JA4
    VALIDATE_FLAG --> RUST_VALIDATE
    
    RUST_DEBUG --> RUST_FEATURES
    RUST_JA3 --> RUST_FEATURES
    RUST_JA4 --> RUST_FEATURES
    RUST_VALIDATE --> RUST_FEATURES
```

**Feature Flag Coordination Between C and Rust**

The build system ensures that feature flags are consistently applied across both C and Rust components.

Sources: [rust/Makefile.am:30-44](), [configure.ac:472-478](), [configure.ac:520-526]()

## Cross-Compilation Support

The build system supports cross-compilation for different target architectures and platforms.

### Platform Detection

The configure script detects and configures for different target platforms:

```mermaid
graph TD
    HOST_DETECT["Host Platform Detection<br/>$host variable"]
    
    HOST_DETECT --> FREEBSD["*-*-*freebsd*<br/>FreeBSD Config"]
    HOST_DETECT --> OPENBSD["*-*-openbsd*<br/>OpenBSD Config"] 
    HOST_DETECT --> DARWIN["*darwin*|*Darwin*<br/>macOS Config"]
    HOST_DETECT --> LINUX["*-*-linux*<br/>Linux Config"]
    HOST_DETECT --> MINGW["*-*-mingw32*|*-*-msys<br/>Windows Config"]
    HOST_DETECT --> SOLARIS["*-*-solaris*<br/>Solaris Config"]
    
    FREEBSD --> FBSD_FLAGS["CFLAGS += -DOS_FREEBSD<br/>LDFLAGS += -L/usr/local/lib"]
    LINUX --> LINUX_FLAGS["CFLAGS += -DOS_LINUX -fPIC<br/>enable_systemd=yes"]
    MINGW --> WIN_FLAGS["CFLAGS += -DOS_WIN32<br/>TRY_WPCAP=yes"]
```

**Platform-Specific Configuration**

Each platform receives appropriate compiler flags, library paths, and feature enablements.

Sources: [configure.ac:246-305](), [configure.ac:255-304]()

### Rust Cross-Compilation

Rust cross-compilation is handled through Cargo's target system:

```mermaid
graph LR
    HOST_TRIPLET["host_triplet<br/>Configure Variable"] --> RUST_TARGET["--target $(host_triplet)<br/>Cargo Flag"]
    
    subgraph "Cross-Compile Environment"
        CC_VAR["CC Environment<br/>Cross Compiler"]
        AR_VAR["AR Environment<br/>Cross Archiver"] 
        RANLIB_VAR["RANLIB Environment<br/>Cross Ranlib"]
    end
    
    subgraph "Cargo Environment"
        CARGO_CC["CC=$(CC)"]
        CARGO_AR["AR=$(AR)"]
        CARGO_RANLIB["RANLIB=$(RANLIB)"]
    end
    
    CC_VAR --> CARGO_CC
    AR_VAR --> CARGO_AR
    RANLIB_VAR --> CARGO_RANLIB
    
    RUST_TARGET --> TARGET_LIB["Target-specific<br/>libsuricata_rust.a"]
    CARGO_CC --> TARGET_LIB
    CARGO_AR --> TARGET_LIB
    CARGO_RANLIB --> TARGET_LIB
```

**Rust Cross-Compilation Configuration**

Cross-compilation coordinates toolchain settings between Autotools and Cargo to ensure consistent target architecture support.

Sources: [rust/Makefile.am:46-48](), [rust/Makefile.am:69-73](), [configure.ac:69-77]()

---

# Page: C-Rust FFI Integration

# C-Rust FFI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog](ChangeLog)
- [configure.ac](configure.ac)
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
- [src/output-tx.c](src/output-tx.c)

</details>



## Purpose and Scope

This page documents Suricata's Foreign Function Interface (FFI) between C and Rust code. It covers the binding generation tools, parser registration mechanisms, memory management patterns, and the build system integration that enables interoperability between the two languages. This documentation is essential for developers adding new protocol parsers or modifying the application layer framework.

For information about the application layer parser framework itself, see [Parser Framework and Registration](#5.1). For protocol-specific implementations, see [SMB Protocol Suite](#5.4) and [Modern Protocols](#5.5).

## FFI Architecture Overview

Suricata uses a bidirectional FFI approach where both C and Rust code can call functions across the language boundary. The system employs two binding generation tools: `bindgen` for creating Rust bindings from C headers, and `cbindgen` for generating C headers from Rust code.

```mermaid
graph TB
    subgraph "C Codebase"
        CHEADERS["C Headers<br/>bindgen.h<br/>app-layer-parser.h"]
        CSOURCES["C Sources<br/>app-layer-parser.c<br/>app-layer-register.c"]
        CLIB["libsuricata_c.a"]
    end
    
    subgraph "Rust Codebase"
        RSTSOURCES["Rust Sources<br/>applayer.rs<br/>smb/smb.rs<br/>quic/quic.rs"]
        RSTLIB["libsuricata_rust.a"]
    end
    
    subgraph "Binding Generation"
        BINDGEN["bindgen<br/>C→Rust"]
        CBINDGEN["cbindgen<br/>Rust→C"]
        SYSRS["sys/src/sys.rs<br/>Generated Rust bindings"]
        RUSTH["gen/rust-bindings.h<br/>Generated C headers"]
    end
    
    CHEADERS -->|Input| BINDGEN
    BINDGEN -->|Generates| SYSRS
    SYSRS -->|Used by| RSTSOURCES
    
    RSTSOURCES -->|Input| CBINDGEN
    CBINDGEN -->|Generates| RUSTH
    RUSTH -->|Used by| CSOURCES
    
    CSOURCES --> CLIB
    RSTSOURCES --> RSTLIB
    
    CLIB -->|Links with| LINKER["Final Binary<br/>suricata"]
    RSTLIB -->|Links with| LINKER
```

**Sources:** [configure.ac:255-305](), [rust/Makefile.am:67-86](), [src/bindgen.h:1-70](), [rust/src/applayer.rs:1-40]()

## Binding Generation Tools

### bindgen: C to Rust Bindings

The `bindgen` tool generates Rust FFI bindings from C headers, allowing Rust code to call C functions and access C data structures.

**Configuration:**
- Input header: [src/bindgen.h]()
- Output: [rust/sys/src/sys.rs]()
- Rust target version: 1.68
- Key allowlist patterns: `AppProto.*`, `SC.*`, `File.*`

**Generation Process:**

```mermaid
flowchart LR
    BINDEGENH["bindgen.h<br/>Includes all C headers"]
    BINDGENTOOL["bindgen tool"]
    SYSTMP["sys.rs.tmp<br/>Raw output"]
    SYSRS["sys/src/sys.rs<br/>Final bindings"]
    
    BINDEGENH -->|Input| BINDGENTOOL
    BINDGENTOOL -->|Generates| SYSTMP
    SYSTMP -->|Header added| SYSRS
    
    style SYSRS fill:#f9f9f9
```

The generated file includes type definitions, function declarations, and constant bindings:

| Binding Type | Example | Purpose |
|--------------|---------|---------|
| Enums | `AppProtoEnum` | Protocol identifiers |
| Function pointers | `ProbingParserFPtr` | Parser callbacks |
| Structs | `StreamSlice`, `AppLayerResult` | Data interchange |
| Constants | `STREAM_TOSERVER` | Direction flags |

**Sources:** [rust/Makefile.am:134-174](), [src/bindgen.h:25-70](), [rust/sys/src/sys.rs:1-100]()

### cbindgen: Rust to C Bindings

The `cbindgen` tool generates C headers from Rust code, enabling C code to call Rust functions and access Rust types exposed via FFI.

**Configuration Files:**
- Main config: [rust/cbindgen.toml]()
- HTP config: [rust/htp/cbindgen.toml]()

**Generated Headers:**
- [rust/gen/rust-bindings.h]() - Main Rust bindings
- [rust/gen/htp/htp_rs.h]() - HTP library bindings

```mermaid
flowchart TB
    RSTCODE["Rust Code<br/>applayer.rs<br/>Protocol parsers"]
    CBINDGEN["cbindgen tool"]
    RUSTH["rust-bindings.h<br/>Generated header"]
    CCODE["C Code<br/>Can call Rust functions"]
    
    RSTCODE -->|Annotated with pub extern| CBINDGEN
    CBINDGEN -->|Generates| RUSTH
    RUSTH -->|Included by| CCODE
```

**Sources:** [rust/Makefile.am:176-192](), [rust/Makefile.am:82-86]()

## Parser Registration Interface

### C-Side Registration Structures

The C side defines two key structures for parser registration:

**`AppLayerProtocolDetect`** - Protocol detection only:
```
struct AppLayerProtocolDetect {
    const char *name;           // Protocol name
    const char *default_port;   // Default port(s)
    uint8_t ip_proto;          // IPPROTO_TCP/UDP
    ProbingParserFPtr ProbeTS; // Server direction probe
    ProbingParserFPtr ProbeTC; // Client direction probe
    uint16_t min_depth;        // Min bytes for probing
    uint16_t max_depth;        // Max bytes for probing
}
```

**`AppLayerParser`** - Full parser definition:
```
struct AppLayerParser {
    // ... protocol detection fields ...
    void *(*StateAlloc)(void *, AppProto);
    void (*StateFree)(void *);
    AppLayerParserFPtr ParseTS;
    AppLayerParserFPtr ParseTC;
    uint64_t (*StateGetTxCnt)(void *);
    void *(*StateGetTx)(void *, uint64_t);
    void (*StateTransactionFree)(void *, uint64_t);
    int (*StateGetProgress)(void *, uint8_t);
    AppLayerGetFileState (*GetTxFiles)(void *, uint8_t);
    AppLayerTxData *(*GetTxData)(void *);
    AppLayerStateData *(*GetStateData)(void *);
    // ... additional callbacks ...
}
```

**Sources:** [src/app-layer-register.h:29-79](), [src/app-layer-register.h:82-95]()

### Rust-Side Registration Structures

Rust defines parallel structures for parser registration:

**`RustParser`** structure (mirrors `AppLayerParser`):

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `*const c_char` | Protocol name |
| `ipproto` | `u8` | IP protocol (TCP/UDP) |
| `probe_ts`, `probe_tc` | `Option<ProbeFn>` | Probing functions |
| `state_new` | `StateAllocFn` | Allocate protocol state |
| `state_free` | `StateFreeFn` | Free protocol state |
| `parse_ts`, `parse_tc` | `ParseFn` | Parsing functions |
| `get_tx_count` | `StateGetTxCntFn` | Transaction count |
| `get_tx` | `StateGetTxFn` | Get transaction by ID |
| `tx_free` | `StateTxFreeFn` | Free transaction |
| `tx_get_progress` | `StateGetProgressFn` | Transaction progress |
| `get_tx_data` | `GetTxDataFn` | Get transaction metadata |
| `get_state_data` | `GetStateDataFn` | Get state metadata |

**Sources:** [rust/src/applayer.rs:265-339]()

### Registration Flow

```mermaid
sequenceDiagram
    participant RP as Rust Parser
    participant RR as RustParser struct
    participant AR as AppLayerRegisterParser
    participant CS as C Structures
    participant AT as alp_ctx.ctxs[alproto]
    
    RP->>RR: Define parser with<br/>all callbacks
    RR->>AR: Call AppLayerRegisterParser()
    AR->>CS: Convert to AppLayerParser
    CS->>AT: Register callbacks in<br/>global context
    Note over AT: Functions callable<br/>from both C and Rust
```

The `AppLayerRegisterParser` function bridges Rust to C:

```rust
pub fn AppLayerRegisterParser(parser: &RustParser, alproto: AppProto) -> c_int {
    let det = AppLayerParser {
        name: parser.name,
        // ... copy all fields ...
        ParseTS: Some(parser.parse_ts),
        ParseTC: Some(parser.parse_tc),
        StateGetTx: Some(parser.get_tx),
        // ... wrap in Some() for C optional ...
    };
    unsafe { SCAppLayerRegisterParser(&det, alproto) }
}
```

**Sources:** [rust/src/applayer.rs:393-436](), [src/app-layer-register.c:94-190]()

## Function Pointer Types

FFI relies heavily on function pointers for callbacks across the language boundary. Key types include:

### Parsing Functions

| Type | Signature | Direction |
|------|-----------|-----------|
| `ParseFn` | `fn(Flow, state, pstate, StreamSlice, data) -> AppLayerResult` | Bidirectional |
| `ProbeFn` | `fn(Flow, flags, input, input_len, rdir) -> AppProto` | Protocol detection |

**`AppLayerResult`** return type:
- `.status`: 0=OK, 1=incomplete, -1=error
- `.consumed`: Bytes consumed from input
- `.needed`: Additional bytes needed

**`StreamSlice`** input type:
- `.input`: Pointer to data
- `.input_len`: Length in bytes
- `.flags`: STREAM_* flags
- `.offset`: Offset in stream

**Sources:** [rust/src/applayer.rs:359-363](), [src/app-layer-parser.h:125-152]()

### State Management Functions

```mermaid
graph LR
    A["StateAllocFn<br/>Create new state"] --> B["ParseFn<br/>Process data"]
    B --> C["StateGetTxFn<br/>Retrieve transactions"]
    C --> D["StateTxFreeFn<br/>Free transactions"]
    D --> E["StateFreeFn<br/>Free state"]
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
```

| Function Type | Rust Signature | C Signature |
|---------------|----------------|-------------|
| `StateAllocFn` | `unsafe extern "C" fn(*mut c_void, AppProto) -> *mut c_void` | `void *(*)(void *, AppProto)` |
| `StateFreeFn` | `unsafe extern "C" fn(*mut c_void)` | `void (*)(void *)` |
| `StateGetTxFn` | `unsafe extern "C" fn(*mut c_void, u64) -> *mut c_void` | `void *(*)(void *, uint64_t)` |
| `StateTxFreeFn` | `unsafe extern "C" fn(*mut c_void, u64)` | `void (*)(void *, uint64_t)` |

**Sources:** [rust/src/applayer.rs:365-370](), [src/app-layer-parser.h:260-280]()

### Transaction Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `StateGetTxCntFn` | Count transactions in state | `u64` |
| `StateGetProgressFn` | Get transaction progress | `c_int` (progress value) |
| `GetTxDataFn` | Get transaction metadata | `*mut AppLayerTxData` |
| `GetTxFilesFn` | Get file container for TX | `AppLayerGetFileState` |

**Sources:** [rust/src/applayer.rs:369-388](), [src/app-layer-parser.h:269-288]()

## Data Structures for FFI

### AppLayerTxData

The `AppLayerTxData` structure is shared across the FFI boundary and tracks transaction metadata:

**C Definition:**
```c
typedef struct AppLayerTxData {
    AppLayerTxConfig config;        // Configuration
    bool updated_tc;                // Client direction updated
    bool updated_ts;                // Server direction updated
    uint8_t flags;                  // Transaction flags
    uint32_t logged;                // Logger bits
    uint32_t files_opened;          // File tracking
    uint32_t files_logged;
    uint32_t files_stored;
    uint16_t file_flags;
    uint8_t file_tx;                // File direction
    uint8_t detect_progress_ts;     // Detection progress
    uint8_t detect_progress_tc;
    DetectEngineState *de_state;    // Detection state
    AppLayerDecoderEvents *events;  // Decoder events
    GenericVar *txbits;             // Generic variables
} AppLayerTxData;
```

**Rust Wrapper:**
```rust
pub struct AppLayerTxData(pub suricata_sys::sys::AppLayerTxData);

impl AppLayerTxData {
    pub fn new() -> Self;
    pub fn for_direction(direction: Direction) -> Self;
    pub fn set_event(&mut self, event: u8);
    pub fn update_file_flags(&mut self, state_flags: u16);
}
```

The Rust wrapper implements `Drop` to ensure cleanup:
```rust
impl Drop for AppLayerTxData {
    fn drop(&mut self) {
        unsafe { SCAppLayerTxDataCleanup(&mut self.0); }
    }
}
```

**Sources:** [src/app-layer-parser.h:177-221](), [rust/src/applayer.rs:100-161]()

### StreamSlice

The `StreamSlice` structure passes data from C to Rust parsers:

**C Structure:**
```c
typedef struct StreamSlice {
    const uint8_t *input;    // Data pointer
    uint32_t input_len;      // Length
    uint8_t flags;           // STREAM_* flags
    uint64_t offset;         // Stream offset
} StreamSlice;
```

**Rust Trait:**
```rust
pub trait StreamSliceRust {
    fn is_gap(&self) -> bool;
    fn gap_size(&self) -> u32;
    fn as_slice(&self) -> &[u8];
    fn is_empty(&self) -> bool;
    fn len(&self) -> u32;
    fn offset_from(&self, slice: &[u8]) -> u32;
    fn flags(&self) -> u8;
}
```

Implementation converts raw pointers to safe Rust slices:
```rust
impl StreamSliceRust for StreamSlice {
    fn as_slice(&self) -> &[u8] {
        if self.input.is_null() && self.input_len == 0 {
            return &[];
        }
        unsafe { 
            std::slice::from_raw_parts(self.input, self.input_len as usize) 
        }
    }
}
```

**Sources:** [src/app-layer-parser.h:131-137](), [rust/src/applayer.rs:50-98]()

### AppLayerResult

The `AppLayerResult` structure communicates parse results:

**C Macros:**
```c
#define APP_LAYER_OK (AppLayerResult) { 0, 0, 0 }
#define APP_LAYER_ERROR (AppLayerResult) { -1, 0, 0 }
#define APP_LAYER_INCOMPLETE(c,n) (AppLayerResult) { 1, (c), (n) }
```

**Rust Trait:**
```rust
pub trait AppLayerResultRust {
    fn ok() -> Self;
    fn err() -> Self;
    fn incomplete(consumed: u32, needed: u32) -> Self;
    fn is_ok(&self) -> bool;
    fn is_err(&self) -> bool;
    fn is_incomplete(&self) -> bool;
}
```

**Sources:** [src/app-layer-parser.h:70-84](), [rust/src/applayer.rs:215-262]()

## Build System Integration

### Autotools and Cargo Coordination

The build system integrates Autotools (C) with Cargo (Rust):

```mermaid
flowchart TB
    CONFIGURE["./configure<br/>configure.ac"]
    MAKEFILES["Makefiles<br/>src/Makefile.am<br/>rust/Makefile.am"]
    CARGO["Cargo.toml<br/>Cargo.lock"]
    
    CONFIGURE -->|Generates| MAKEFILES
    CONFIGURE -->|Detects Rust| RUSTC["rustc, cargo"]
    CONFIGURE -->|Checks for| BINDGEN["bindgen, cbindgen"]
    
    MAKEFILES -->|Invokes| CARGOBUILD["cargo build"]
    CARGOBUILD -->|Reads| CARGO
    CARGOBUILD -->|Produces| RUSTLIB["libsuricata_rust.a"]
    
    MAKEFILES -->|Compiles| CLIB["libsuricata_c.a"]
    
    RUSTLIB -->|Links| FINAL["suricata binary"]
    CLIB -->|Links| FINAL
    
    MAKEFILES -->|Triggers| BINDGENRUN["bindgen execution"]
    MAKEFILES -->|Triggers| CBINDGENRUN["cbindgen execution"]
    
    BINDGENRUN -->|Generates| SYSRS["sys/src/sys.rs"]
    CBINDGENRUN -->|Generates| RUSTH["gen/rust-bindings.h"]
```

**Sources:** [configure.ac:1-100](), [rust/Makefile.am:1-61]()

### Build Environment Variables

The `CARGO_ENV` variables control the Rust build:

| Variable | Purpose | Value |
|----------|---------|-------|
| `CARGO_HOME` | Cargo cache directory | Build-specific path |
| `CARGO_TARGET_DIR` | Build output directory | `rust/target` |
| `CC`, `AR`, `RANLIB` | C toolchain | From configure |
| `SURICATA_LUA_SYS_CFLAGS` | Lua compilation flags | From configure |

**Build Targets:**
- `all-local`: Build Rust library and generate bindings
- `check`: Run Rust tests and verify bindings
- `update-bindings`: Regenerate all FFI bindings

**Sources:** [rust/Makefile.am:50-86](), [configure.ac:255-290]()

### Linking Process

The final linking uses special flags to handle circular dependencies:

```bash
# When linker supports --start-group/--end-group
gcc ... -Wl,--start-group \
    libsuricata_c.a \
    libsuricata_rust.a \
    -Wl,--end-group
```

This allows C code to call Rust functions and Rust code to call C functions without link-order dependencies.

**Platform-Specific Linking:**
- **Linux**: `-ldl -lrt -lm` (Rust dependencies)
- **FreeBSD**: `-lrt -lm`
- **OpenBSD**: `-lm -lc++ -lc++abi`
- **macOS**: `-framework Security`
- **Windows**: `-lws2_32 -liphlpapi -lwbemuuid ...`

**Sources:** [configure.ac:260-304](), [configure.ac:324-333]()

## Memory Management Patterns

### Ownership Rules

Memory management at the FFI boundary follows strict ownership rules:

```mermaid
graph TB
    CALLOC["C: Allocate State<br/>StateAlloc()"] --> OWNED["Owned by Flow<br/>f->alstate"]
    OWNED --> PARSE["Rust: Parse Data<br/>Borrows state mutably"]
    PARSE --> TXALLOC["Rust: Create TX<br/>State owns TXs"]
    TXALLOC --> CGET["C: Get TX<br/>AppLayerParserGetTx()"]
    CGET --> INSPECT["C: Inspect TX<br/>Borrows TX"]
    INSPECT --> TXFREE["Rust: Free TX<br/>StateTransactionFree()"]
    TXFREE --> STATEFREE["C: Free State<br/>StateFree()"]
    
    style CALLOC fill:#f9f9f9
    style STATEFREE fill:#f9f9f9
```

**Key Principles:**
1. **C allocates flow and parser state** - C owns the lifetime
2. **Rust allocates protocol state and transactions** - Rust owns the objects
3. **Borrowing is short-lived** - No long-term references across boundary
4. **Manual cleanup required** - No automatic memory management at FFI

**Sources:** [src/app-layer-parser.c:260-295](), [rust/src/applayer.rs:100-161]()

### State Allocation Pattern

**C Calls Rust to Allocate:**
```
C: alstate = StateAlloc(NULL, alproto);
    ↓
Rust: unsafe extern "C" fn state_alloc(...) -> *mut c_void {
    let state = Box::new(ProtocolState::new());
    Box::into_raw(state) as *mut c_void
}
```

**C Calls Rust to Free:**
```
C: StateFree(alstate);
    ↓
Rust: unsafe extern "C" fn state_free(state: *mut c_void) {
    let state = Box::from_raw(state as *mut ProtocolState);
    // Drop happens automatically
}
```

**Sources:** [src/app-layer-register.c:113-115](), [rust/src/applayer.rs:365-366]()

### Transaction Lifetime Management

Transactions follow a similar pattern with additional complexity:

**Transaction Iterator Pattern:**
```rust
pub trait State<Tx: Transaction> {
    fn get_transaction_count(&self) -> usize;
    fn get_transaction_by_index(&self, index: usize) -> Option<&Tx>;
    
    fn get_transaction_iterator(
        &self, 
        min_tx_id: u64, 
        state: &mut u64
    ) -> AppLayerGetTxIterTuple {
        let mut index = *state as usize;
        while index < self.get_transaction_count() {
            let tx = self.get_transaction_by_index(index)?;
            if tx.id() >= min_tx_id + 1 {
                *state = index as u64;
                return AppLayerGetTxIterTuple::with_values(
                    tx as *const _ as *mut _, 
                    tx.id() - 1, 
                    has_more
                );
            }
            index += 1;
        }
        AppLayerGetTxIterTuple::not_found()
    }
}
```

**Sources:** [rust/src/applayer.rs:576-609](), [src/app-layer-parser.c:666-691]()

### AppLayerTxData Cleanup

The `AppLayerTxData` structure requires explicit cleanup of internal allocations:

**C Cleanup Function:**
```c
void SCAppLayerTxDataCleanup(AppLayerTxData *txd) {
    if (txd->de_state) {
        SCDetectEngineStateFree(txd->de_state);
    }
    if (txd->events) {
        SCAppLayerDecoderEventsFreeEvents(&txd->events);
    }
    if (txd->txbits) {
        SCGenericVarFree(txd->txbits);
    }
}
```

**Rust Drop Implementation:**
```rust
impl Drop for AppLayerTxData {
    fn drop(&mut self) {
        unsafe {
            SCAppLayerTxDataCleanup(&mut self.0);
        }
    }
}
```

**Sources:** [src/app-layer-parser.c:747-758](), [rust/src/applayer.rs:154-161]()

## Parser Traits and Abstractions

### Core Trait Definitions

Rust uses traits to define parser behavior, providing type safety and code reuse:

**`AppLayerEvent` Trait:**
```rust
pub trait AppLayerEvent {
    fn from_id(id: u8) -> Option<Self>;
    fn to_cstring(&self) -> &str;
    fn from_string(s: &str) -> Option<Self>;
    fn as_u8(&self) -> u8;
    
    unsafe extern "C" fn get_event_info(...) -> c_int;
    unsafe extern "C" fn get_event_info_by_id(...) -> c_int;
}
```

Automatically derived via `#[derive(AppLayerEvent)]` macro.

**`Transaction` Trait:**
```rust
pub trait Transaction {
    fn id(&self) -> u64;
}
```

**`State` Trait:**
```rust
pub trait State<Tx: Transaction> {
    fn get_transaction_count(&self) -> usize;
    fn get_transaction_by_index(&self, index: usize) -> Option<&Tx>;
    fn get_transaction_iterator(...) -> AppLayerGetTxIterTuple;
}
```

**Sources:** [rust/src/applayer.rs:490-514](), [rust/src/applayer.rs:569-601]()

### Frame Type Trait

The `AppLayerFrameType` trait enables frame-based analysis:

```rust
pub trait AppLayerFrameType {
    fn from_u8(value: u8) -> Option<Self>;
    fn as_u8(&self) -> u8;
    fn from_str(s: &str) -> Option<Self>;
    fn to_cstring(&self) -> *const c_char;
    
    unsafe extern "C" fn ffi_id_from_name(
        name: *const c_char
    ) -> i32;
    
    extern "C" fn ffi_name_from_id(id: u8) -> *const c_char;
}
```

Example usage:
```rust
#[derive(AppLayerFrameType)]
enum SmtpFrameType {
    Command,
    Data,
    ResponseLine,
}
```

**Sources:** [rust/src/applayer.rs:611-658]()

### State Progress Trait

For protocols with asymmetric state machines:

```rust
pub trait AppLayerState {
    fn from_u8(value: u8) -> Option<Self>;
    fn as_u8(&self) -> u8;
    fn from_str(s: &str) -> Option<Self>;
    fn to_cstring(&self, to_server: bool) -> *const c_char;
    
    unsafe extern "C" fn ffi_id_from_name(
        name: *const c_char, 
        direction: u8
    ) -> c_int;
    
    extern "C" fn ffi_name_from_id(
        id: c_int, 
        direction: u8
    ) -> *const c_char;
}
```

**Sources:** [rust/src/applayer.rs:661-740]()

## Common FFI Patterns

### Exporting Functions from Rust

**Pattern 1: Simple Function Export**
```rust
#[no_mangle]
pub unsafe extern "C" fn rs_protocol_parse(
    flow: *const Flow,
    state: *mut c_void,
    input: *const u8,
    input_len: u32,
) -> AppLayerResult {
    let state = cast_pointer!(state, ProtocolState);
    let data = std::slice::from_raw_parts(input, input_len as usize);
    
    match state.parse(data) {
        Ok(_) => AppLayerResult::ok(),
        Err(e) => AppLayerResult::err(),
    }
}
```

**Pattern 2: Using Macros for Transaction Data**
```rust
export_tx_data_get!(rs_protocol_get_tx_data, ProtocolTransaction);
```

Expands to:
```rust
unsafe extern "C" fn rs_protocol_get_tx_data(
    tx: *mut c_void
) -> *mut AppLayerTxData {
    let tx = &mut *(tx as *mut ProtocolTransaction);
    &mut tx.tx_data.0
}
```

**Sources:** [rust/src/applayer.rs:192-201](), [rust/src/applayer.rs:204-213]()

### Calling C from Rust

**Pattern 1: Direct C Function Call**
```rust
use suricata_sys::sys::SCLogDebug;

pub fn log_debug(msg: &str) {
    let c_msg = std::ffi::CString::new(msg).unwrap();
    unsafe {
        SCLogDebug(c_msg.as_ptr());
    }
}
```

**Pattern 2: Using Generated Bindings**
```rust
use suricata_sys::sys::{
    AppLayerParser,
    SCAppLayerRegisterParser,
};

pub fn register_parser(parser: &RustParser, alproto: AppProto) {
    let c_parser = AppLayerParser {
        // ... field mapping ...
    };
    unsafe {
        SCAppLayerRegisterParser(&c_parser, alproto);
    }
}
```

**Sources:** [rust/src/applayer.rs:390-436]()

### Pointer Safety Utilities

**Macro for Pointer Casting:**
```rust
#[macro_export]
macro_rules! cast_pointer {
    ($ptr:ident, $ty:ty) => ( 
        &mut *($ptr as *mut $ty) 
    );
}
```

**Usage:**
```rust
unsafe extern "C" fn handler(state: *mut c_void) {
    let state = cast_pointer!(state, ProtocolState);
    state.process();
}
```

**Slice Creation:**
```rust
#[macro_export]
macro_rules! build_slice {
    ($buf:ident, $len:expr) => ( 
        std::slice::from_raw_parts($buf, $len) 
    );
}
```

**Sources:** [rust/src/applayer.rs:42-48](), [rust/src/applayer.rs:344-347]()

## Testing FFI Integration

### Unit Testing Strategies

**Rust-Side Tests:**
```rust
#[cfg(test)]
mod tests {
    use super::*;
    
    #[test]
    fn test_stream_slice_from_slice() {
        let data = b"test data";
        let slice = StreamSlice::from_slice(data, 0, 0);
        assert_eq!(slice.as_slice(), data);
        assert!(!slice.is_gap());
    }
    
    #[test]
    fn test_app_layer_result() {
        let ok = AppLayerResult::ok();
        assert!(ok.is_ok());
        
        let incomplete = AppLayerResult::incomplete(10, 5);
        assert!(incomplete.is_incomplete());
        assert_eq!(incomplete.consumed, 10);
    }
}
```

**C-Side Tests:**
C unit tests can invoke Rust functions through the generated FFI:
```c
static int TestRustParser(void) {
    void *state = rs_protocol_state_alloc(NULL, ALPROTO_PROTO);
    FAIL_IF_NULL(state);
    
    // Test parsing
    AppLayerResult result = rs_protocol_parse_ts(
        flow, state, pstate, stream_slice, data);
    FAIL_IF(!result.status == 0);
    
    rs_protocol_state_free(state);
    PASS;
}
```

**Sources:** [rust/src/applayer.rs:52-72](), [rust/Makefile.am:125-129]()

### Binding Verification

The build system includes verification of generated bindings:

```bash
# Check if bindings are up to date
make check-bindgen-bindings
```

This compares freshly generated bindings against committed versions to detect drift.

**Sources:** [rust/Makefile.am:108-123]()

## Security and Safety Considerations

### Memory Safety at FFI Boundary

**Key Safety Rules:**

1. **All FFI functions must be `unsafe`** - Acknowledges unchecked invariants
2. **Validate all pointers before dereferencing** - Check for NULL
3. **Never pass Rust references across boundary** - Use raw pointers only
4. **All allocations freed on same side** - Rust allocates, Rust frees
5. **No panics across FFI** - Use `std::panic::catch_unwind` if needed

**Example of Safe Wrapper:**
```rust
pub unsafe extern "C" fn rs_safe_function(
    ptr: *mut c_void
) -> c_int {
    if ptr.is_null() {
        return -1;
    }
    
    let result = std::panic::catch_unwind(|| {
        let obj = &mut *(ptr as *mut MyObject);
        obj.process()
    });
    
    match result {
        Ok(Ok(_)) => 0,
        _ => -1,
    }
}
```

**Sources:** [rust/src/applayer.rs:42-48](), [rust/src/applayer.rs:154-161]()

### Type Safety

**Opaque Types Pattern:**
C code treats Rust state as opaque:
```c
// C header
typedef struct ProtocolState_ ProtocolState;

// C code never accesses fields directly
ProtocolState *state = rs_protocol_state_alloc();
```

Rust maintains the actual structure:
```rust
pub struct ProtocolState {
    transactions: Vec<Transaction>,
    state_data: AppLayerStateData,
    // ... other fields ...
}
```

**Sources:** [src/app-layer-parser.h:34-40]()

### Preventing Use-After-Free

**Transaction Lifetime Tracking:**
```rust
impl State<Transaction> for ProtocolState {
    fn get_transaction_by_index(&self, index: usize) -> Option<&Transaction> {
        self.transactions.get(index)
    }
}
```

C code must not cache transaction pointers across parse calls, as the vector may reallocate.

**Sources:** [rust/src/applayer.rs:576-601](), [src/app-layer-parser.c:909-1000]()

## Debugging FFI Issues

### Common Issues and Solutions

| Issue | Symptoms | Solution |
|-------|----------|----------|
| Missing `#[no_mangle]` | Undefined symbol at link time | Add `#[no_mangle]` to Rust function |
| Wrong calling convention | Segfault or stack corruption | Ensure `extern "C"` on Rust side |
| Null pointer dereference | Immediate crash | Check pointer validity before use |
| Memory leak | Growing memory usage | Verify all allocations are freed |
| ABI mismatch | Corruption or wrong values | Check struct layout and padding |
| Binding out of date | Compilation errors | Regenerate with `make update-bindings` |

**Debugging Commands:**
```bash
# Check symbol exports
nm -D rust/target/release/libsuricata.a | grep rs_protocol

# Verify struct layouts match
gdb -batch -ex "ptype StreamSlice" suricata
```

**Sources:** [rust/Makefile.am:134-174]()

### Logging from Rust

Rust code can use C logging functions:

```rust
#[macro_export]
macro_rules! SCLogDebug {
    ($($arg:tt)*) => {
        // Expands to call C SCLogDebug
    };
}

// Usage
SCLogDebug!("Processing transaction {}", tx_id);
```

**Sources:** Logging macros are generated in [rust/sys/src/sys.rs]()

## Summary

The C-Rust FFI in Suricata provides a robust bidirectional interface that allows:

- **Protocol parsers in Rust** to integrate with the C application layer framework
- **Automatic binding generation** through bindgen and cbindgen
- **Type-safe abstractions** via Rust traits while maintaining C compatibility
- **Memory safety** through careful ownership rules and lifetime management
- **Build system integration** that handles both C and Rust compilation seamlessly

The FFI design enables gradual migration of protocol parsers to Rust while maintaining compatibility with existing C code, providing memory safety benefits without requiring a complete rewrite of the codebase.

**Sources:** [configure.ac:1-305](), [rust/Makefile.am:1-219](), [rust/src/applayer.rs:1-740](), [src/app-layer-parser.c:1-100](), [src/app-layer-parser.h:1-600](), [src/app-layer-register.c:1-230](), [src/bindgen.h:1-70]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/authors.yml](.github/workflows/authors.yml)
- [.github/workflows/builds.yml](.github/workflows/builds.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/codeqlpy.yml](.github/workflows/codeqlpy.yml)
- [.github/workflows/commits.yml](.github/workflows/commits.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/formatting.yml](.github/workflows/formatting.yml)
- [.github/workflows/nix.yml](.github/workflows/nix.yml)
- [.github/workflows/prepare-deps.yml](.github/workflows/prepare-deps.yml)
- [.github/workflows/rust-checks.yml](.github/workflows/rust-checks.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.github/workflows/scan-build.yml](.github/workflows/scan-build.yml)
- [.github/workflows/scorecards-analysis.yml](.github/workflows/scorecards-analysis.yml)

</details>



This page documents the GitHub Actions workflows located in `.github/workflows/` that automate building, testing, quality analysis, and security scanning. The workflows execute on push/pull request events and scheduled intervals. For build system configuration details, see page 7.1. For C-Rust FFI integration, see page 7.2.

## Workflow File Organization

The `.github/workflows/` directory contains 14 YAML workflow files:

| Workflow File | Primary Purpose | Trigger Events |
|---------------|-----------------|----------------|
| `builds.yml` | Multi-platform compilation and testing | push, pull_request, workflow_dispatch |
| `prepare-deps.yml` | Dependency artifact preparation | workflow_call (reusable) |
| `formatting.yml` | clang-format-14 style validation | push (non-main), pull_request |
| `commits.yml` | Per-commit build validation | pull_request |
| `rust.yml` | Rust linting and binding validation | push, pull_request |
| `scan-build.yml` | Clang static analyzer | push, pull_request |
| `codeql.yml` | CodeQL security analysis (C/C++/Rust) | push (main), pull_request, schedule |
| `codeqlpy.yml` | CodeQL security analysis (Python) | push (main), pull_request, schedule |
| `scorecards-analysis.yml` | OSSF Scorecard supply chain security | push (main), schedule |
| `docs.yml` | Documentation generation (Sphinx, LaTeX) | push (doc/**), pull_request, workflow_dispatch |
| `authors.yml` | New author detection | pull_request |
| `rust-checks.yml` | cargo audit and dependency updates | schedule, pull_request, workflow_dispatch |
| `nix.yml` | Nix environment build validation | push, pull_request |
| `cifuzz.yml` | ClusterFuzzLite fuzzing | pull_request, schedule |

Sources: [.github/workflows/builds.yml:1-3](), [.github/workflows/prepare-deps.yml:1-2](), [.github/workflows/formatting.yml:1-15](), [.github/workflows/commits.yml:1-4](), [.github/workflows/rust.yml:1-11](), [.github/workflows/scan-build.yml:1-11](), [.github/workflows/codeql.yml:1-16](), [.github/workflows/codeqlpy.yml:1-16](), [.github/workflows/scorecards-analysis.yml:1-8](), [.github/workflows/docs.yml:1-15](), [.github/workflows/authors.yml:1-4](), [.github/workflows/rust-checks.yml:1-10](), [.github/workflows/nix.yml:1-4]()

### Workflow Dependencies and Artifact Flow

```mermaid
graph TB
    prepare_deps["prepare-deps.yml<br/>Job: prepare-deps<br/>Artifact: prep"]
    prepare_cbindgen["builds.yml<br/>Job: prepare-cbindgen<br/>Artifact: cbindgen"]
    
    builds_almalinux10["builds.yml<br/>Job: almalinux-10<br/>Container: almalinux:10"]
    builds_almalinux9["builds.yml<br/>Job: almalinux-9<br/>Container: almalinux:9"]
    builds_fedora43["builds.yml<br/>Job: fedora-43-clang<br/>Container: fedora:43"]
    builds_centos["builds.yml<br/>Job: centos-stream9<br/>Container: quay.io/centos/centos:stream9"]
    
    ubuntu_dist["docs.yml<br/>Job: ubuntu-22-04-dist<br/>Artifact: dist"]
    rpms["builds.yml<br/>Job: rpms<br/>Matrix: almalinux:9, fedora:43"]
    
    prepare_deps --> builds_almalinux10
    prepare_deps --> builds_almalinux9
    prepare_deps --> builds_fedora43
    prepare_deps --> builds_centos
    
    prepare_cbindgen --> builds_almalinux10
    prepare_cbindgen --> builds_almalinux9
    prepare_cbindgen --> builds_fedora43
    
    ubuntu_dist --> rpms
```

**Dependency Graph of GitHub Actions Jobs**

The `prepare-deps` job creates a `prep` artifact containing `suricata-update.tar.gz` and `suricata-verify.tar.gz`. The `prepare-cbindgen` job builds a static x86_64 Linux binary of cbindgen and uploads it as the `cbindgen` artifact. Build jobs download these artifacts using `actions/download-artifact`.

Sources: [.github/workflows/builds.yml:42-44](), [.github/workflows/builds.yml:46-68](), [.github/workflows/prepare-deps.yml:10-103](), [.github/workflows/docs.yml:31-33](), [.github/workflows/docs.yml:59-143]()

## builds.yml - Main Build Workflow

The `builds.yml` workflow defines 12 jobs that build and test Suricata on different Linux distributions with various compiler and feature configurations.

### Job Definitions

```mermaid
graph TB
    subgraph "Primary Build Jobs"
        alma10["almalinux-10<br/>./configure --enable-warnings<br/>make distcheck<br/>DISTCHECK_CONFIGURE_FLAGS:<br/>--enable-unittests --enable-debug<br/>--enable-geoip --enable-dpdk"]
        alma9["almalinux-9<br/>Same as almalinux-10"]
        alma9_tpl["almalinux-9-templates<br/>Test ./scripts/setup-app-layer.py<br/>Verify rustfmt and clippy"]
        alma8["almalinux-8<br/>./configure (basic)<br/>make check"]
    end
    
    subgraph "Compiler Variants"
        fed_clang["fedora-43-clang<br/>CC=clang<br/>CFLAGS: -Wshadow -fsanitize=address<br/>--enable-rust-strict --enable-hiredis"]
        fed_gcc["fedora-43-gcc<br/>CC=gcc<br/>CFLAGS: -flto=auto -O2 -fsanitize=address<br/>--enable-vectorscan"]
    end
    
    subgraph "Coverage and Testing"
        fed_codecov["fedora-43-sv-codecov<br/>CC=clang<br/>CFLAGS: -fprofile-instr-generate<br/>RUSTFLAGS: -Cinstrument-coverage<br/>llvm-profdata merge<br/>llvm-cov show"]
        centos["centos-stream9<br/>./configure --enable-ndpi<br/>--with-ndpi path"]
    end
    
    subgraph "Package Building"
        rpms["rpms<br/>Matrix: almalinux:9, fedora:43<br/>suricata-rpms/devel/Makefile"]
    end
```

**Job Configuration Matrix**

Sources: [.github/workflows/builds.yml:70-160](), [.github/workflows/builds.yml:247-409](), [.github/workflows/builds.yml:414-501](), [.github/workflows/builds.yml:503-575](), [.github/workflows/builds.yml:577-663](), [.github/workflows/builds.yml:665-763](), [.github/workflows/builds.yml:765-858](), [.github/workflows/builds.yml:860-959](), [.github/workflows/builds.yml:961-1056]()

### Common Build Sequence

Most build jobs follow this execution sequence:

1. **Package Installation**: Use `dnf` or `apt` to install system dependencies (autoconf, automake, gcc, cargo, jansson-devel, libpcap-devel, pcre2-devel, etc.)
2. **Checkout**: `actions/checkout@de0fac2e4500dabe0009e67214ff5f5447ce83dd`
3. **Artifact Download**: `actions/download-artifact` retrieves `prep` (suricata-update, suricata-verify) and `cbindgen` artifacts
4. **Configure**: Run `./autogen.sh` followed by `./configure` with job-specific flags
5. **Build**: Execute `make -j ${{ env.CPUS }}` or `make distcheck`
6. **Test**: Run unit tests (`make check`), Suricata Verify (`python3 ./suricata-verify/run.py`), or plugin tests
7. **Install**: Execute `make install`, `make install-conf`, `make install-headers`, `make install-library` as needed

**Environment Variables**

- `DEFAULT_CFLAGS`: `"-Wall -Wextra -Werror -Wno-unused-parameter -Wno-unused-function"`
- `DEBIAN_FRONTEND`: `"noninteractive"`
- `RUST_VERSION_KNOWN`: `"1.93.0"`
- `CPUS`: Determined by `nproc --all` in each job

Sources: [.github/workflows/builds.yml:29-38](), [.github/workflows/builds.yml:83-160](), [.github/workflows/builds.yml:152-160]()

### Plugin and Library Testing

The `almalinux-10` and `almalinux-9` jobs test plugin functionality:

**C Capture Plugin Test**
```yaml
working-directory: examples/plugins/ci-capture
run: |
  make
  ../../../src/suricata -S /dev/null --set plugins.0=./capture.so \
    --capture-plugin=ci-capture --runmode=single -l . -c ../../../suricata.yaml
  test $(cat eve.json | jq -c 'select(.dns)' | wc -l) = "1"
```

**Rust App-Layer Plugin Test**
```yaml
working-directory: examples/plugins/altemplate
run: |
  cargo build
  ../../../src/suricata -S altemplate.rules \
    --set plugins.0=./target/debug/libsuricata_altemplate.so \
    --runmode=single -l . -c altemplate.yaml -k none \
    -r ../../../rust/src/applayertemplate/template.pcap
  test $(cat eve.json | jq -c 'select(.altemplate)' | wc -l) = "3"
```

**Library Installation Tests**
- `make install-headers`: Installs headers to `/usr/local/include/suricata/`
- `make install-library`: Installs `libsuricata_c.a`, `libsuricata_rust.a`, `libsuricata-config` binary
- Tests compile `examples/lib/simple` and `examples/lib/custom` against installed headers

Sources: [.github/workflows/builds.yml:179-194](), [.github/workflows/builds.yml:196-220](), [.github/workflows/builds.yml:208-239]()

### Code Coverage Analysis (fedora-43-sv-codecov)

This job instruments Suricata with Clang coverage flags and runs Suricata Verify to generate coverage data:

| Step | Command/Action | Purpose |
|------|----------------|---------|
| Configure | `CC=clang` `CFLAGS="-fprofile-instr-generate -fcoverage-mapping -O0"` `RUSTFLAGS="-Cinstrument-coverage"` | Enable instrumentation |
| Build | `RUSTC_WRAPPER="$(pwd)/scripts/rustc.py" make` | Compile with coverage |
| Test | `python3 ./suricata-verify/run.py` | Execute test suite, generate .profraw files |
| Merge | `llvm-profdata merge -o default.profdata $(find suricata-verify/tests/ -name '*.profraw')` | Combine coverage data |
| Report | `llvm-cov show ./src/suricata -instr-profile=default.profdata --show-instantiations --ignore-filename-regex="^/root/.*" > coverage.txt` | Generate coverage report |
| Upload | `codecov/codecov-action@671740ac38dd9b0130fbe1cec585b89eea48d3de` | Send to Codecov |

Sources: [.github/workflows/builds.yml:765-858](), [.github/workflows/builds.yml:837-858]()

## formatting.yml - Code Style Validation

The formatting workflow runs `clang-format-14` to check C code style compliance. It uses the `check-branch` mode of `./scripts/clang-format.sh`.

**Merge Commit Handling**

GitHub automatically creates merge commits for pull requests from forks. The workflow detects and skips these:

```bash
last_commit_subject=$(git log --pretty=%s -1)
second_last_commit_sha=$(git log --pretty=%H -2 |tail -1)
echo "$last_commit_subject" | grep -e "^Merge $second_last_commit_sha into [0-9a-fA-F]*$"
if [ $? -eq 0 ]; then
    git checkout $second_last_commit_sha
fi
```

**Format Check Execution**

```bash
./scripts/clang-format.sh check-branch --diffstat --show-commits
```

Exit codes:
- 0: Formatting compliant
- 1: Formatting violations found
- Other: Script error

Sources: [.github/workflows/formatting.yml:29-155](), [.github/workflows/formatting.yml:109-132](), [.github/workflows/formatting.yml:133-154]()

## commits.yml - Per-Commit Build Validation

This workflow builds each commit in a pull request individually to ensure each commit compiles.

**Build Process**

```bash
for rev in $(git rev-list --reverse origin/${GITHUB_BASE_REF}...); do
    git checkout $rev
    ./autogen.sh
    CC="sccache gcc" ./configure --enable-warnings --enable-unittests --disable-lua
    make -j2
done
```

Uses `sccache` version 0.2.13 for incremental compilation caching. The cache key is `commit-check-cargo`.

Sources: [.github/workflows/commits.yml:17-104](), [.github/workflows/commits.yml:66-71](), [.github/workflows/commits.yml:83-97]()

## rust.yml - Rust Toolchain Checks

This workflow validates Rust code quality and FFI binding consistency.

**Check Sequence**

```mermaid
graph LR
    bindgen_check["bindgen 0.66.0<br/>make check-bindgen-bindings<br/>Verify rust/sys/src/sys.rs<br/>matches src/bindgen.h"]
    
    clippy_fix["cargo clippy --all-features<br/>--fix --allow-no-vcs<br/>Verify no changes"]
    
    clippy_lint["cargo clippy --all-features<br/>--all-targets<br/>cargo clippy (no debug)"]
    
    fmt_check["cargo fmt --check<br/>suricatactl, suricatasc, sys, htp"]
    
    cargo_lock["Compare rust/Cargo.lock<br/>to rust/Cargo.lock.in"]
    
    bindgen_check --> clippy_fix
    clippy_fix --> clippy_lint
    clippy_lint --> fmt_check
    fmt_check --> cargo_lock
```

**Bindgen Version Consistency**

The workflow installs `bindgen-cli` version 0.66.0 and regenerates `rust/sys/src/sys.rs`. Any diff indicates outdated bindings.

Sources: [.github/workflows/rust.yml:21-115](), [.github/workflows/rust.yml:64-82](), [.github/workflows/rust.yml:83-101](), [.github/workflows/rust.yml:103-111]()

## scan-build.yml - Clang Static Analysis

This workflow runs `scan-build-20` (Clang 20 static analyzer) on the C codebase. Rust code is excluded via `--exclude rust`.

**Enabled Checkers**

The workflow explicitly enables 20+ security and quality checkers:

| Checker Category | Checkers |
|------------------|----------|
| `valist.*` | `Uninitialized`, `CopyToSelf`, `Unterminated` |
| `security.insecureAPI.*` | `bcmp`, `bcopy`, `bzero`, `rand`, `strcpy`, `decodeValueOfObjCType` |
| `security.*` | `FloatLoopCounter`, `MmapWriteExec`, `PointerSub`, `PutenvStackArray`, `SetgidSetuidOrder` |
| `security.cert.env.*` | `InvalidPtr` |
| `optin.portability.*` | `UnixAPI` |
| `optin.performance.*` | `GCDAntipattern`, `Padding` |
| `nullability.*` | `NullableReturnedFromNonnull`, `NullablePassedToNonnull`, `NullableDereferenced` |

**Disabled Checkers**

- `security.insecureAPI.DeprecatedOrUnsafeBufferHandling`: Explicitly disabled, requires significant refactoring

**Execution**

```bash
scan-build-20 --status-bugs --exclude rust \
    -o scan-build-report/ \
    -enable-checker valist.Uninitialized \
    -enable-checker valist.CopyToSelf \
    # ... (18 more -enable-checker flags)
    -disable-checker security.insecureAPI.DeprecatedOrUnsafeBufferHandling \
    make
```

The `--status-bugs` flag causes the command to exit with non-zero if bugs are found.

Sources: [.github/workflows/scan-build.yml:20-117](), [.github/workflows/scan-build.yml:76-108]()

## codeql.yml and codeqlpy.yml - CodeQL Security Scanning

These workflows run GitHub's CodeQL semantic analysis tool to detect security vulnerabilities.

**Language Matrix**

| Workflow | Language | Build Required | Query Suite |
|----------|----------|----------------|-------------|
| `codeql.yml` | `cpp`, `rust` | Yes | `security-extended` |
| `codeqlpy.yml` | `python` | Yes (for context) | `security-extended` |

**Execution Sequence**

```mermaid
graph LR
    init["github/codeql-action/init<br/>queries: security-extended"]
    deps["Install dependencies<br/>libyaml-dev, libssl-dev,<br/>libpcre2-dev, libjansson-dev,<br/>libpcap-dev, libnuma-dev"]
    build["./autogen.sh<br/>./configure --enable-warnings<br/>make"]
    analyze["github/codeql-action/analyze"]
    
    init --> deps
    deps --> build
    build --> analyze
```

**codeqlpy.yml Note**: Although analyzing Python, the workflow clones `libhtp` and builds Suricata to provide full context for Python script analysis.

**Scheduling**: Both workflows run on a schedule (`cron: '18 21 * * 1'`) every Monday at 21:18 UTC, in addition to push/PR triggers.

Sources: [.github/workflows/codeql.yml:24-66](), [.github/workflows/codeqlpy.yml:24-68](), [.github/workflows/codeql.yml:3-22]()

## scorecards-analysis.yml - Supply Chain Security

This workflow runs the OSSF Scorecard action to assess supply chain security practices.

**Configuration**

- Action: `ossf/scorecard-action@4eaacf0543bb3f2c246792bd56e8cdeffafb205a` (v2.4.3)
- Output: SARIF format uploaded to GitHub Code Scanning dashboard
- Schedule: Weekly Saturday at 22:28 UTC (`cron: '28 22 * * 6'`)
- Permissions: `security-events: write`, `id-token: write`

The `publish_results: true` setting allows OSSF to use this workflow's results for their public dataset.

Sources: [.github/workflows/scorecards-analysis.yml:17-57](), [.github/workflows/scorecards-analysis.yml:30-41]()

## docs.yml - Documentation Building

This workflow builds Sphinx HTML documentation and PDF user guide.

**Job: ubuntu-22-04-dist**

Builds documentation and creates distribution archive:

```bash
./autogen.sh
./configure
make dist
test -e doc/userguide/suricata.1
test -e doc/userguide/userguide.pdf
cd doc/userguide && make html
```

Dependencies: `sphinx-doc`, `sphinx-common`, `texlive-latex-base`, `texlive-fonts-recommended`, `texlive-fonts-extra`, `texlive-latex-extra`

**Schema Validation**

The job also validates the EVE JSON schema:
- `./scripts/schema-sort.py --check ./etc/schema.json`: Verifies alphabetical ordering
- `jq` check: Ensures all objects have `additionalProperties` defined

Sources: [.github/workflows/docs.yml:59-143](), [.github/workflows/docs.yml:131-143]()

## rust-checks.yml - Cargo Audit and Dependency Updates

This workflow runs weekly security audits and dependency update tests.

**Job: audit**

Runs `cargo audit` with ignored vulnerabilities:

```bash
IGNORES=(
    --ignore RUSTSEC-2020-0036  # failure crate, via bendy
    --ignore RUSTSEC-2019-0036  # failure crate, via bendy
    --ignore RUSTSEC-2026-0009  # time crate update
)
cargo audit -D warnings "${IGNORES[@]}"
```

**Job: update**

Tests compatibility with MSRV (Minimum Supported Rust Version):

```bash
# Extract MSRV from rust/Cargo.toml.in
curl https://sh.rustup.rs -sSf | sh -s -- -y --default-toolchain $(awk -F '"' '/rust-version/ { print $2 }' rust/Cargo.toml.in)
./autogen.sh
./configure --enable-warnings
cd rust
cargo update
cargo build --all-features --all-targets
```

Purpose: Detect early if dependency patch updates pull in a higher MSRV.

Sources: [.github/workflows/rust-checks.yml:22-94](), [.github/workflows/rust-checks.yml:100-162]()

## authors.yml - New Author Detection

This workflow checks for new Git authors in pull requests and creates an artifact for manual review.

**Process**

```bash
git log --format="%an <%ae>" origin/main | sort | uniq > authors.txt
git log --format="%an <%ae>" ${{ github.event.pull_request.base.sha }}... | sort | uniq > commit-authors.txt
# Compare and identify new authors
```

Output: `new-authors` artifact containing `new-authors.txt` and `pr-number.txt`

Sources: [.github/workflows/authors.yml:13-48](), [.github/workflows/authors.yml:23-38]()

## nix.yml - Nix Environment Build

This workflow validates that Suricata builds in a Nix environment.

**Steps**

```bash
nix-shell --run ./scripts/bundle.sh
nix-shell --run ./autogen.sh
nix-shell --run "./configure CC=clang"
nix-shell --run make
nix-shell --run "src/suricata -V"
nix-shell --run "make compile-commands"
```

Uses `cachix/install-nix-action@v31` with `nixpkgs=channel:nixos-24.11`.

Sources: [.github/workflows/nix.yml:6-20]()

## prepare-deps.yml - Dependency Preparation (Reusable Workflow)

This reusable workflow fetches external dependencies and creates artifacts for other workflows.

**Inputs and Environment Parsing**

The workflow accepts repository/branch inputs via PR body or workflow dispatch:
- `SU_REPO`/`SU_BRANCH`: suricata-update repository and branch
- `SV_REPO`/`SV_BRANCH`: suricata-verify repository and branch

Default: `https://github.com/OISF/suricata-verify`, branch `master`

**Artifact Creation**

```bash
# suricata-update
DESTDIR=./bundle ./scripts/bundle.sh suricata-update
tar zcf suricata-update.tar.gz -C bundle suricata-update

# suricata-verify
git clone --depth 1 ${SV_REPO} suricata-verify
cd suricata-verify
git fetch --depth 1 origin ${SV_BRANCH}
git checkout FETCH_HEAD
cd ..
tar zcf suricata-verify.tar.gz suricata-verify
```

Output: `prep` artifact containing both tarballs.

**Pull Request Support**

Supports specifying suricata-verify PRs via `SV_BRANCH` formats:
- `pr/NNN` or `pull/NNN`
- `https://github.com/OISF/suricata-verify/pull/NNN`

These are converted to `refs/pull/NNN/head`.

Sources: [.github/workflows/prepare-deps.yml:1-104](), [.github/workflows/prepare-deps.yml:19-64](), [.github/workflows/prepare-deps.yml:76-96]()

## Workflow Triggers and Concurrency

**Path Filters**

Most workflows exclude documentation changes:
```yaml
paths-ignore:
  - "doc/**"
  - "etc/schema.json"
```

Exception: `docs.yml` uses `paths: ["doc/**", "etc/schema.json"]` to only run when documentation changes.

**Concurrency Control**

All workflows implement concurrency cancellation:
```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

This cancels older runs when new commits are pushed to the same branch.

**Scheduled Workflows**

| Workflow | Cron Expression | Frequency |
|----------|-----------------|-----------|
| `codeql.yml` | `'18 21 * * 1'` | Monday 21:18 UTC |
| `codeqlpy.yml` | `'18 21 * * 1'` | Monday 21:18 UTC |
| `rust-checks.yml` | `'0 11 * * 1'` | Monday 11:00 UTC |
| `scorecards-analysis.yml` | `'28 22 * * 6'` | Saturday 22:28 UTC |

Sources: [.github/workflows/builds.yml:23-25](), [.github/workflows/codeql.yml:15-22](), [.github/workflows/rust-checks.yml:4-6](), [.github/workflows/scorecards-analysis.yml:5-8]()

## Workflow Configuration and Environment

### Environment Variables and Defaults

The CI/CD system defines consistent environment variables across workflows:

```yaml
DEFAULT_CFLAGS: "-Wall -Wextra -Werror -Wno-unused-parameter -Wno-unused-function"
DEBIAN_FRONTEND: "noninteractive"
RUST_VERSION_KNOWN: "1.80.0"
```

### Concurrency and Resource Management

All workflows implement concurrency control to prevent resource conflicts and optimize CI resource usage:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

This configuration ensures that when multiple runs of the same workflow are triggered for the same branch, older runs are automatically cancelled to preserve CI resources.

Sources: [.github/workflows/builds.yml:23-25](), [.github/workflows/builds.yml:29-38]()