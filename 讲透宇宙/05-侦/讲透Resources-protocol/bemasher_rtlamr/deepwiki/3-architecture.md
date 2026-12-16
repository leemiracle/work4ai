<!-- source: DeepWiki mcp.deepwiki.com · repo bemasher/rtlamr · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.go](main.go)
- [protocol/decode.go](protocol/decode.go)
- [protocol/parse.go](protocol/parse.go)

</details>



This document provides a comprehensive overview of rtlamr's internal architecture and core components. It explains how the system's major subsystems interact to receive RF signals from smart meters, process them through digital signal processing pipelines, and output decoded messages in various formats.

For detailed information about specific core components like the Receiver and Decoder, see [Core Components](#3.1). For configuration mechanisms including command-line flags and filtering, see [Configuration System](#3.2). For the technical details of signal processing, see [Signal Processing Pipeline](#3.3).

## System Overview

rtlamr follows a layered architecture that separates concerns between RF signal acquisition, digital signal processing, protocol parsing, and output formatting. The system is built around a central orchestrator that coordinates these layers.

**System Architecture Overview**

```mermaid
graph TB
    subgraph "Hardware Layer"
        RTL["RTL-SDR Hardware"]
        TCP["rtl_tcp Server"]
    end
    
    subgraph "Application Layer"
        MAIN["main()"]
        RECV["main.Receiver"]
        SDR["rtltcp.SDR"]
    end
    
    subgraph "Signal Processing Layer"
        DEC["protocol.Decoder"]
        DEMOD["protocol.MagLUT"]
        FILTER["protocol.Decoder.Filter"]
        SEARCH["protocol.Decoder.Search"]
    end
    
    subgraph "Protocol Layer" 
        REG["protocol.RegisterParser"]
        PARSERS["Parser Instances"]
        SCM["scm.Parser"]
        IDM["idm.Parser"] 
        R900["r900.Parser"]
        NETIDM["netidm.Parser"]
    end
    
    subgraph "Output Layer"
        FC["protocol.FilterChain"]
        ENC["protocol.LogMessage"]
        OUT["Terminal/File Output"]
    end
    
    RTL --> TCP
    TCP --> SDR
    SDR --> RECV
    MAIN --> RECV
    RECV --> DEC
    
    DEC --> DEMOD
    DEC --> FILTER  
    DEC --> SEARCH
    
    REG --> PARSERS
    PARSERS --> SCM
    PARSERS --> IDM
    PARSERS --> R900
    PARSERS --> NETIDM
    
    SEARCH --> PARSERS
    PARSERS --> FC
    FC --> ENC
    ENC --> OUT
```

Sources: [main.go:50-60](), [main.go:62-130](), [protocol/decode.go:45-63](), [protocol/parse.go:16-51]()

## Core Component Relationships

The system's core components form a well-defined dependency hierarchy. The `main.Receiver` acts as the primary orchestrator, managing the lifecycle of signal processing and protocol decoding components.

**Component Interaction Diagram**

```mermaid
graph LR
    subgraph "main Package"
        RECV["main.Receiver<br/>{rtltcp.SDR, protocol.Decoder, protocol.FilterChain}"]
        MAIN_INIT["main.Receiver.NewReceiver()"]
        MAIN_RUN["main.Receiver.Run()"]
    end
    
    subgraph "protocol Package"
        DEC["protocol.Decoder<br/>{parsers, preambles, Signal[], Quantized[]}"]
        NEW_DEC["protocol.NewDecoder()"]
        REG_PROTO["protocol.Decoder.RegisterProtocol()"]
        DECODE_FUNC["protocol.Decoder.Decode()"]
    end
    
    subgraph "rtltcp Package"
        SDR["rtltcp.SDR"]
        CONNECT["rtltcp.SDR.Connect()"]
    end
    
    subgraph "Parser Registration"
        NEW_PARSER["protocol.NewParser()"]
        PARSER_MAP["protocol.parsers map[string]NewParserFunc"]
        INIT_FUNCS["package init() functions"]
    end
    
    MAIN_INIT --> NEW_DEC
    MAIN_INIT --> NEW_PARSER
    MAIN_INIT --> CONNECT
    NEW_PARSER --> PARSER_MAP
    INIT_FUNCS --> PARSER_MAP
    MAIN_INIT --> REG_PROTO
    MAIN_RUN --> DECODE_FUNC
    
    RECV --> DEC
    RECV --> SDR
```

Sources: [main.go:48-60](), [main.go:62-130](), [protocol/decode.go:65-71](), [protocol/decode.go:100-128](), [protocol/parse.go:18-51]()

## Protocol Parser Registration System

rtlamr uses a plugin-based architecture for protocol parsers. Each protocol package registers itself during initialization, creating a flexible system where new protocols can be added without modifying core code.

**Parser Registration Flow**

```mermaid
sequenceDiagram
    participant MAIN as "main.Receiver"
    participant INIT as "Package init()"
    participant REG as "protocol.RegisterParser()"
    participant MAP as "protocol.parsers map"
    participant NEW as "protocol.NewParser()"
    participant DEC as "protocol.Decoder"
    
    Note over INIT: Import side-effects
    INIT->>REG: RegisterParser("scm", NewParser)
    INIT->>REG: RegisterParser("idm", NewParser) 
    INIT->>REG: RegisterParser("r900", NewParser)
    REG->>MAP: Store parser constructors
    
    Note over MAIN: Runtime initialization
    MAIN->>NEW: NewParser("scm", symbolLength)
    NEW->>MAP: Lookup constructor function
    MAP->>NEW: Return parser instance
    NEW->>MAIN: scm.Parser instance
    MAIN->>DEC: RegisterProtocol(parser)
```

The registration system uses underscore imports in `main.go` to trigger `init()` functions in protocol packages.

Sources: [main.go:40-46](), [protocol/parse.go:17-39](), [protocol/parse.go:42-51](), [protocol/decode.go:100-128]()

## Signal Processing Architecture

The signal processing pipeline transforms raw RF samples through multiple stages to extract digital messages. The `protocol.Decoder` coordinates this pipeline using specialized processing stages.

**Signal Processing Pipeline**

```mermaid
graph TD
    subgraph "Input Stage"
        INPUT["Raw IQ Samples<br/>[]byte from rtl_tcp"]
        BUF["Sample Buffer<br/>blockCh chan []byte"]
    end
    
    subgraph "protocol.Decoder Processing"
        MAG["protocol.MagLUT.Execute()<br/>IQ → Magnitude"]
        SIG_BUF["protocol.Decoder.Signal<br/>[]float64"]
        FILT["protocol.Decoder.Filter()<br/>Manchester Matched Filter"]
        QUANT["protocol.Decoder.Quantized<br/>[]byte bit decisions"]
    end
    
    subgraph "Packet Detection"
        SEARCH["protocol.Decoder.Search()<br/>Preamble Detection"]
        SLICE["protocol.Decoder.Slice()<br/>Packet Extraction"]
        DATA["protocol.Data<br/>{Idx, Bits, Bytes}"]
    end
    
    subgraph "Protocol Processing"
        PARSE["protocol.Parser.Parse()<br/>Concurrent Processing"]
        MSG["protocol.Message<br/>Structured Output"]
    end
    
    INPUT --> BUF
    BUF --> MAG
    MAG --> SIG_BUF
    SIG_BUF --> FILT
    FILT --> QUANT
    QUANT --> SEARCH
    SEARCH --> SLICE
    SLICE --> DATA
    DATA --> PARSE
    PARSE --> MSG
```

The decoder maintains circular buffers to handle continuous signal processing:

| Buffer | Type | Purpose |
|--------|------|---------|
| `Signal` | `[]float64` | Magnitude values for filtering [protocol/decode.go:49]() |
| `Quantized` | `[]byte` | Bit decisions from matched filter [protocol/decode.go:50]() |
| `csum` | `[]float64` | Cumulative sum for efficient filtering [protocol/decode.go:52]() |
| `pkt` | `[]byte` | Packed packet bits [protocol/decode.go:59]() |

Sources: [protocol/decode.go:131-160](), [protocol/decode.go:163-197](), [protocol/decode.go:219-225](), [protocol/decode.go:229-245]()

## Configuration and Control Flow

The system's configuration flows through multiple stages, from command-line arguments to runtime decoder configuration. The initialization process coordinates between multiple subsystems.

**Configuration Flow Diagram**

```mermaid
graph TD
    subgraph "Initialization Phase"
        CLI["Command Line Args<br/>flag.Parse()"]
        FLAGS["main.Receiver.NewReceiver() Flag Processing"]
    end
    
    subgraph "Receiver Setup"
        NEW_RECV["main.Receiver.NewReceiver()"]
        NEW_DEC["protocol.NewDecoder()"]
        MSG_TYPE["msgType StringMap"]
        NEW_PARSER["protocol.NewParser()"]
    end
    
    subgraph "Decoder Configuration"
        REG_PROTO["protocol.Decoder.RegisterProtocol()"]
        PKT_CFG["protocol.PacketConfig"]
        ALLOC["protocol.Decoder.Allocate()"]
        SDR_CFG["rtltcp.SDR Configuration"]
    end
    
    subgraph "Filter Chain Setup"
        FILTER_CHAIN["protocol.FilterChain"]
        UNIQUE["NewUniqueFilter()"]
        METER_ID["meterID"]  
        METER_TYPE["meterType"]
    end
    
    CLI --> NEW_RECV
    NEW_RECV --> FLAGS
    NEW_RECV --> NEW_DEC
    NEW_RECV --> MSG_TYPE
    MSG_TYPE --> NEW_PARSER
    NEW_PARSER --> REG_PROTO
    REG_PROTO --> PKT_CFG
    PKT_CFG --> ALLOC
    PKT_CFG --> SDR_CFG
    
    FLAGS --> FILTER_CHAIN
    FILTER_CHAIN --> UNIQUE
    FILTER_CHAIN --> METER_ID
    FILTER_CHAIN --> METER_TYPE
```

Sources: [main.go:62-130](), [protocol/decode.go:100-128](), [protocol/decode.go:131-160](), [protocol/parse.go:131-151]()

## Runtime Execution Model

The system uses a concurrent execution model with multiple goroutines handling different aspects of signal processing and message output.

**Concurrent Execution Model**

```mermaid
graph TD
    subgraph "Main Goroutine"
        MAIN_START["main()"]
        RUN["main.Receiver.Run()"]
    end
    
    subgraph "Sample Reader Goroutine"
        READ_LOOP["Sample Read Loop [main.go:159-208]"]
        READ_BLOCK["main.Receiver.Read()"]
        SEND_BLOCK["blockCh <- block"]
    end
    
    subgraph "Decoder Goroutine"  
        DECODE_LOOP["Decode Loop [main.go:210-314]"]
        DECODE_BLOCK["protocol.Decoder.Decode()"]
        FILTER_MSG["protocol.FilterChain.Match()"]
        ENCODE_MSG["encoder.Encode()"]
    end
    
    subgraph "Parser Goroutines"
        PARSE_N["protocol.Parser.Parse()"]
        MSG_CH["msgCh chan protocol.Message"]
    end
    
    subgraph "Cleanup Goroutine"
        CLEANUP["Context Cleanup [main.go:150-156]"]
    end
    
    MAIN_START --> RUN
    RUN --> READ_LOOP
    RUN --> DECODE_LOOP
    RUN --> CLEANUP
    
    READ_LOOP --> READ_BLOCK
    READ_BLOCK --> SEND_BLOCK
    
    DECODE_LOOP --> DECODE_BLOCK
    DECODE_BLOCK --> PARSE_N
    PARSE_N --> MSG_CH
    MSG_CH --> FILTER_MSG
    FILTER_MSG --> ENCODE_MSG
```

The system uses `sync.WaitGroup` for coordinating parser goroutines and `context.Context` for clean shutdown coordination.

Sources: [main.go:138-315](), [protocol/decode.go:163-197](), [protocol/parse.go:72-76]()

---

