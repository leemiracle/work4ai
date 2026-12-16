# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/run_rtlamr.gif](assets/run_rtlamr.gif)
- [main.go](main.go)

</details>



## Purpose and Scope

This document provides a high-level introduction to rtlamr, a software-defined radio receiver for smart meter data collection. rtlamr uses inexpensive RTL-SDR dongles to non-invasively capture and decode consumption data transmitted by utility smart meters operating in the 900MHz ISM band [README.md:3-7]().

This page covers rtlamr's core purpose, supported protocols, and system architecture. For detailed technical implementation, see **Architecture**. For information about supported meter hardware, see **Meter Database**.

## What is rtlamr

rtlamr is a Go-based application that intercepts and decodes Encoder Receiver Transmitter (ERT) protocol messages broadcast by smart meters used by utilities for remote meter reading [README.md:5-7](). The system allows users to monitor their own household's commodity consumption (electricity, gas, water) in real-time without requiring direct access to utility infrastructure [README.md:87-97]().

### Core Functionality
- **Signal Reception**: Captures 900MHz ISM band RF transmissions using RTL-SDR hardware via `rtl_tcp` [README.md:37-45]().
- **Protocol Decoding**: Supports six different smart meter message protocols [README.md:54-64]().
- **Data Processing**: Filters, validates, and formats meter readings using a modular `protocol.Decoder` [main.go:50-60]().
- **Output Generation**: Exports data in multiple formats (JSON, CSV, XML, plain text) via an `Encoder` interface [main.go:266-268]().

### Technical Foundation
rtlamr implements a digital signal processing pipeline that converts raw RF samples into structured consumption data. The system handles sample buffering, protocol-specific parsing, and message filtering [main.go:138-282]().

## System Architecture

The following diagram shows rtlamr's high-level architecture, mapping natural language concepts to specific code entities:

**rtlamr High-Level Architecture**
```mermaid
graph TB
    subgraph "Hardware Layer"
        SmartMeter["Smart Meters<br/>(ERT Transmitters)"]
        RTLDongle["RTL-SDR Dongle"]
    end
    
    subgraph "RF Bridge Layer"
        RtlTcp["rtl_tcp Server<br/>(External Process)"]
    end
    
    subgraph "Core Application (main package)"
        MainReceiver["Receiver struct"]
        BlockChannel["blockCh chan []byte"]
        SampleBuffer["sampleBuf *bytes.Buffer"]
    end
    
    subgraph "Signal Processing (protocol package)"
        ProtocolDecoder["Decoder struct"]
        ProtocolData["Data struct"]
        MessageChannel["chan Message"]
    end
    
    subgraph "Protocol Parsers (Individual Packages)"
        SCMParser["scm.Parser"]
        IDMParser["idm.Parser"]
        R900Parser["r900.Parser"]
        ParserRegistry["protocol.parsers map"]
    end
    
    subgraph "Output System (main package)"
        FilterChain["fc protocol.FilterChain"]
        EncoderInterface["encoder Encoder"]
        OutputDestination["os.Stdout / File"]
    end
    
    SmartMeter -->|"RF Signals"| RTLDongle
    RTLDongle -->|"Raw Samples"| RtlTcp
    RtlTcp -->|"TCP Stream"| MainReceiver
    MainReceiver -->|"Sample Blocks"| BlockChannel
    BlockChannel -->|"[]byte Samples"| ProtocolDecoder
    
    ProtocolDecoder -->|"Valid Packets"| ProtocolData
    ProtocolData -->|"Parse Requests"| ParserRegistry
    ParserRegistry -->|"Delegate to"| SCMParser
    ParserRegistry -->|"Delegate to"| IDMParser
    ParserRegistry -->|"Delegate to"| R900Parser
    
    SCMParser -->|"Parsed Messages"| MessageChannel
    IDMParser -->|"Parsed Messages"| MessageChannel
    R900Parser -->|"Parsed Messages"| MessageChannel
    
    MessageChannel -->|"protocol.Message"| FilterChain
    FilterChain -->|"Match(msg)"| EncoderInterface
    EncoderInterface -->|"Encode(logMsg)"| OutputDestination
```

Sources: [README.md:3-45](), [main.go:48-60](), [main.go:138-282]()

## Supported Message Types

rtlamr supports six distinct smart meter message protocols, each optimized for different meter types and data transmission requirements [README.md:54-64]():

| Protocol | Full Name | Purpose | Key Features |
|----------|-----------|---------|--------------|
| `scm` | Standard Consumption Message | Basic consumption reporting | Simple packet, total consumption [README.md:58]() |
| `scm+` | Enhanced SCM | Improved precision SCM | Higher precision, longer meter IDs [README.md:59]() |
| `idm` | Interval Data Message | Historical consumption data | 47 intervals at 5-minute granularity [README.md:60]() |
| `netidm` | Net Interval Data Message | Net metering support | Bidirectional flow, production data [README.md:61]() |
| `r900` | Neptune R900 | Neptune water meters | Consumption + leak detection flags [README.md:62]() |
| `r900bcd` | R900 Binary-Coded Decimal | R900 variant format | BCD-encoded consumption values [README.md:63]() |

Each protocol is implemented as a separate package that registers with the central `protocol` package during initialization [main.go:40-46]().

**Protocol Parser Integration**
```mermaid
graph LR
    subgraph "Parser Registration (Package init)"
        SCMInit["scm.init()"]
        IDMInit["idm.init()"]
        R900Init["r900.init()"]
    end
    
    subgraph "Central Registry (protocol package)"
        RegisterParser["protocol.RegisterParser()"]
        ParsersMap["parsers map[string]NewParserFunc"]
    end
    
    subgraph "Runtime Instantiation (main package)"
        NewReceiver["Receiver.NewReceiver()"]
        NewParser["protocol.NewParser()"]
        ParserInstances["[]protocol.Parser"]
    end
    
    subgraph "Message Processing Pipeline"
        DecoderParse["Decoder.Decode()"]
        ConcurrentParsing["parser.Parse()"]
        MessageOutput["chan Message"]
    end
    
    SCMInit -->|"RegisterParser"| RegisterParser
    IDMInit -->|"RegisterParser"| RegisterParser
    R900Init -->|"RegisterParser"| RegisterParser
    
    RegisterParser --> ParsersMap
    NewReceiver -->|"msgType flag"| NewParser
    NewParser -->|"Lookup"| ParsersMap
    ParsersMap -->|"Instantiate"| ParserInstances
    
    ParserInstances -->|"RegisterProtocol"| DecoderParse
    DecoderParse -->|"Data"| ConcurrentParsing
    ConcurrentParsing --> MessageOutput
```

Sources: [main.go:62-89](), [main.go:238-253](), [README.md:54-64]()

## ERT Protocol Foundation

rtlamr is built around the Encoder Receiver Transmitter (ERT) protocol developed by Itron. ERT operates in the 900MHz ISM band and is designed for non-invasive remote reading [README.md:5-7]().

### Key ERT Concepts
- **Endpoint ID**: 8-10 digit unique meter identifier [README.md:73]().
- **Commodity Type**: 2-digit code indicating utility type (e.g., electric, gas, water) [README.md:73]().
- **Transmission Schedule**: Meters broadcast messages allowing drive-by collection [README.md:5]().
- **FCC Compliance**: Compatible meters feature FCC ID labels used for identification [README.md:73-77]().

### Data Flow Overview
1. **RF Capture**: `rtl_tcp` samples the 900MHz spectrum [README.md:37-41]().
2. **Signal Processing**: `protocol.Decoder` processes raw bytes into message candidates [main.go:238]().
3. **Filtering**: `protocol.FilterChain` applies user-defined filters (ID, Type, Unique) [main.go:107-115]().
4. **Deduplication**: `Receiver.Run` uses `protocol.Digest` to track messages across sample blocks [main.go:255-263]().
5. **Output**: `Encoder` serializes the `protocol.LogMessage` [main.go:266]().

## Hardware Requirements

rtlamr requires minimal hardware investment [README.md:11-16]():

- **RTL-SDR Dongle**: Any RTL2832U-based software-defined radio (e.g., R820T) [README.md:80]().
- **Antenna**: Basic antenna suitable for 900MHz reception.
- **Host Computer**: Any system capable of running Go >= 1.21 and processing sample streams [README.md:13]().

## Meter Compatibility

rtlamr supports a wide range of smart meters. Compatibility is determined by the meter's ERT transmission capability.

### Verified Compatible Meters
- **Itron**: C1SR, 40G series [README.md:67]().
- **Neptune**: R900 series water meters [README.md:62]().
- **Generic ERT**: Most meters using the 900MHz ISM band ERT protocol [README.md:67-69]().

For a complete compatibility reference, users are directed to the `meters.md` file and external user-provided spreadsheets [README.md:69-71]().

## Integration and Output

rtlamr provides flexible output options for integration with monitoring systems:

### Output Formats
The system supports multiple formats via command-line configuration (defaulting to plain text) [main.go:266]().
- **JSON**: Structured data for programmatic consumption.
- **CSV**: Tabular format for spreadsheet analysis.
- **XML**: Markup format for system integration.

### Filtering Capabilities
- **Meter ID Filtering**: `filterid` flag restricts output to specific meters [main.go:111-112]().
- **Message Type Filtering**: `msgtype` flag selects specific protocols [main.go:69-75]().
- **Unique Filtering**: `unique` flag suppresses duplicate messages [main.go:107-110]().

Sources: [README.md:33-64](), [main.go:62-130](), [main.go:238-282]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/run_rtlamr.gif](assets/run_rtlamr.gif)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page provides installation instructions, basic usage examples, and initial configuration for new users of rtlamr. It covers the essential steps to receive and decode smart meter messages using RTL-SDR hardware.

For detailed architecture information, see [Architecture](#3). For comprehensive configuration options, see [Configuration System](#3.2). For protocol-specific details, see [Protocol Parsers](#4).

## Requirements and Dependencies

rtlamr requires two main components to function: a Go build environment and RTL-SDR software/hardware.

### Software Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Go | ≥1.21 | Build environment and runtime |
| rtl-sdr | Latest | RTL-SDR dongle drivers and `rtl_tcp` server |

The project depends on several external libraries for networking, logging, and error handling, including `github.com/bemasher/rtltcp` for SDR communication and `github.com/sirupsen/logrus` for structured logging.

Sources: [README.md:11-17](), [go.mod:3-10]()

### Hardware Requirements

- RTL-SDR compatible USB dongle (e.g., RTL2832U-based devices like the NooElec NESDR Nano R820T).
- Antenna suitable for 900MHz ISM band reception.
- USB port for dongle connection.

**RTL-SDR Installation:**
- **Windows**: Download pre-built binaries from Osmocom FTP.
- **Linux**: Build from source using Osmocom instructions.

Sources: [README.md:14-16](), [README.md:79-82]()

## Installation

### Method 1: Go Install (Recommended for Go ≥1.16)

```bash
go install github.com/bemasher/rtlamr@latest
```

### Method 2: Go Get (For older Go versions)

```bash
go get github.com/bemasher/rtlamr
```

Both methods install the `rtlamr` binary to `$HOME/go/bin/` (or `$GOPATH/bin/` if `GOPATH` is set). Ensure this directory is in your system `PATH` to run rtlamr from any location.

Sources: [README.md:18-31]()

## Basic Usage Workflow

The rtlamr system follows a two-process architecture where `rtl_tcp` provides RF samples and `rtlamr` processes them.

### System Overview

```mermaid
flowchart LR
    SDR["RTL-SDR Dongle"] --> TCP["rtl_tcp Server<br/>Port 1234"]
    TCP --> RTLAMR["rtlamr Process"]
    RTLAMR --> OUTPUT["Decoded Messages<br/>stdout"]
    
    subgraph "External"
        METERS["Smart Meters<br/>900MHz ISM Band"]
    end
    
    METERS -->|"RF Signals"| SDR
```

### Minimal Startup Sequence

**Terminal A (RTL-TCP Server):**
```bash
rtl_tcp
```

**Terminal B (RTLAMR Receiver):**
```bash
rtlamr
```

This starts rtlamr with default settings: `scm` message type, `plain` text output format, and connection to `localhost:1234`.

Sources: [README.md:37-45]()

## Essential Configuration

### Core Command-Line Flags

The `flags.go` file defines rtlamr's primary configuration options using the `Config` struct.

| Flag | Default | Purpose |
|------|---------|---------|
| `-msgtype` | `scm` | Message types to decode (comma-separated) |
| `-format` | `plain` | Output format (json, csv, xml, plain) |
| `-filterid` | none | Filter by specific meter IDs |
| `-duration` | `0` (infinite) | Runtime limit |
| `-single` | `false` | Exit after receiving one message |
| `-server` | `127.0.0.1:1234` | Address of the `rtl_tcp` server |

Sources: [README.md:52-53](), [README.md:54-64]()

### Message Type Configuration

The `-msgtype` flag populates a `StringMap` which is used to look up registered parsers.

```mermaid
graph TD
    MSGTYPE["-msgtype Flag"] --> PARSER_REG["StringMap.Set()"]
    PARSER_REG --> AVAILABLE["Available Parsers"]
    
    subgraph AVAILABLE["Available Message Types"]
        SCM["scm<br/>Standard Consumption"]
        SCMP["scm+<br/>Enhanced SCM"]
        IDM["idm<br/>Interval Data"]
        NETIDM["netidm<br/>Net Interval Data"]
        R900["r900<br/>Neptune R900"]
        R900BCD["r900bcd<br/>Neptune BCD"]
    end
    
    PARSER_REG --> SCM
    PARSER_REG --> SCMP
    PARSER_REG --> IDM
    PARSER_REG --> NETIDM
    PARSER_REG --> R900
    PARSER_REG --> R900BCD
```

Sources: [README.md:54-64]()

### Output Format Configuration

The configuration determines which `Encoder` implementation is used to format decoded messages before they are sent to `os.Stdout`.

```mermaid
graph LR
    FORMAT["-format Flag"] --> SWITCH["Format Logic"]
    SWITCH --> PLAIN["Plain Text"]
    SWITCH --> CSV["CSV Encoder"]
    SWITCH --> JSON["JSON Encoder"] 
    SWITCH --> XML["XML Encoder"]
    
    PLAIN --> STDOUT["os.Stdout"]
    CSV --> STDOUT
    JSON --> STDOUT
    XML --> STDOUT
```

**Examples:**
```bash
# JSON output
rtlamr -format=json

# Multiple message types
rtlamr -msgtype=scm,idm,r900

# Filter specific meters
rtlamr -filterid=12345678,87654321
```

Sources: [README.md:35-37](), [README.md:54-64]()

## First Run Example

### Step-by-Step First Execution

1. **Start RTL-TCP Server:**
```bash
rtl_tcp -a 127.0.0.1 -p 1234
```

2. **Run RTLAMR in Separate Terminal:**
```bash
rtlamr -msgtype=scm -format=plain
```

3. **Expected Output Pattern:**
```
Time: 2024-01-15T10:30:45.123, Offset: 42342, Length: 96, Type: SCM, MessageId: 12345678, Consumption: 1234567, CRC: OK
```

### Startup Process Flow

```mermaid
sequenceDiagram
    participant User
    participant rtl_tcp
    participant rtlamr
    participant Receiver
    participant Decoder
    
    User->>rtl_tcp: Start server
    rtl_tcp->>rtl_tcp: Initialize SDR dongle
    User->>rtlamr: Start with flags
    rtlamr->>rtlamr: Parse flags & EnvOverride()
    rtlamr->>Receiver: NewReceiver()
    Receiver->>rtl_tcp: Connect to TCP stream
    rtl_tcp->>Receiver: RF sample blocks
    Receiver->>Decoder: Signal processing & parsing
    Decoder->>rtlamr: Decoded Message Objects
    rtlamr->>User: Formatted Output (os.Stdout)
```

### Environment Variable Override

rtlamr supports configuration via environment variables using the pattern `RTLAMR_<FLAGNAME>` in uppercase.

```bash
# Environment variable configuration
export RTLAMR_MSGTYPE="scm,idm"
export RTLAMR_FORMAT="json"
rtlamr
```

Sources: [README.md:35-37]()

## Remote RTL-TCP Configuration

For `rtl_tcp` servers running on a different machine (e.g., a Raspberry Pi near the meters) than the `rtlamr` processing client:

**RTL-TCP Server (Remote Host):**
```bash
rtl_tcp -a 0.0.0.0 -p 1234
```

**RTLAMR Client (Local Host):**
```bash
rtlamr -server=<remote-ip>:1234
```

This configuration enables distributed deployments where RF reception occurs on one system and processing on another.

Sources: [README.md:52-53]()

## Next Steps

After successful installation and first run:

1. **Identify Your Meters**: Look for an FCC ID label on your meter to identify the commodity type and endpoint ID.
2. **Optimize Reception**: Check sensitivity; standard setups can receive messages from hundreds of meters within range.
3. **Configure Filtering**: Use `-filterid` to focus on your specific household meters.
4. **Data Collection**: Consider using [rtlamr-collect](https://github.com/bemasher/rtlamr-collect) for long-term data aggregation.

Sources: [README.md:9-10](), [README.md:73-82]()

---

# Page: Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.go](main.go)
- [protocol/decode.go](protocol/decode.go)
- [protocol/parse.go](protocol/parse.go)

</details>



This document explains rtlamr's three primary architectural components: the `main.Receiver` orchestrator that manages system lifecycle and coordinates data flow, the `protocol.Decoder` that handles signal processing and packet extraction, and the parser registration system that enables modular protocol support. These components work together to convert raw RF samples from smart meters into structured message data.

For information about specific protocol implementations, see [Protocol Parsers](#4). For configuration options and output formatting, see [Configuration System](#3.2).

## System Architecture Overview

The core architecture consists of three main components that form a processing pipeline from raw RF data to structured messages.

**Core Component Relationships**

```mermaid
graph TB
    subgraph "main Package"
        RECV["main.Receiver"]
        MAIN["main()"]
        RUN["Receiver.Run()"]
        NEW["Receiver.NewReceiver()"]
    end
    
    subgraph "protocol Package"
        DEC["protocol.Decoder"]
        PARSE_REG["RegisterParser()"]
        NEW_PARSER["NewParser()"]
        PARSER_IF["Parser Interface"]
    end
    
    subgraph "Protocol Implementations"
        SCM_INIT["scm.init()"]
        IDM_INIT["idm.init()"]
        R900_INIT["r900.init()"]
        NETIDM_INIT["netidm.init()"]
    end
    
    subgraph "Data Flow"
        RTLTCP["rtltcp.SDR"]
        SAMPLES["Sample Blocks"]
        MESSAGES["protocol.Message"]
        FILTER["protocol.FilterChain"]
    end
    
    MAIN --> NEW
    NEW --> DEC
    NEW --> PARSE_REG
    NEW --> NEW_PARSER
    
    SCM_INIT --> PARSE_REG
    IDM_INIT --> PARSE_REG
    R900_INIT --> PARSE_REG
    NETIDM_INIT --> PARSE_REG
    
    NEW_PARSER --> PARSER_IF
    PARSER_IF --> DEC
    
    MAIN --> RUN
    RUN --> RTLTCP
    RTLTCP --> SAMPLES
    SAMPLES --> DEC
    DEC --> MESSAGES
    MESSAGES --> FILTER
    
    RECV -.-> DEC
    RECV -.-> FILTER
    RECV -.-> RTLTCP
```

Sources: [main.go:50-60](), [protocol/decode.go:65-71](), [protocol/parse.go:16-51](), [main.go:37-46]()

## Receiver Orchestrator

The `main.Receiver` struct serves as the central orchestrator, managing system lifecycle, coordinating data flow between components, and handling graceful shutdown through Go's context system.

**Receiver Structure and Lifecycle**

```mermaid
graph TD
    subgraph "Receiver Components"
        SDR["rtltcp.SDR<br/>RF Hardware Interface"]
        DECODER["protocol.Decoder<br/>Signal Processor"]
        FILTER_CHAIN["protocol.FilterChain<br/>Message Filters"]
        CTX["context.Context<br/>Cancellation"]
        WG["sync.WaitGroup<br/>Goroutine Sync"]
    end
    
    subgraph "Initialization Flow"
        NEW_RECV["NewReceiver()"]
        NEW_DEC["NewDecoder()"]
        REG_PROTO["RegisterProtocol()"]
        ALLOCATE["Allocate()"]
        CONNECT["Connect()"]
    end
    
    subgraph "Runtime Flow"
        RUN["Run()"]
        READER["Sample Reader<br/>Goroutine"]
        PROCESSOR["Sample Processor<br/>Goroutine"]
        CLEANER["Context Cleaner<br/>Goroutine"]
    end
    
    NEW_RECV --> NEW_DEC
    NEW_RECV --> REG_PROTO
    NEW_RECV --> ALLOCATE
    NEW_RECV --> CONNECT
    
    NEW_RECV --> SDR
    NEW_RECV --> DECODER
    NEW_RECV --> FILTER_CHAIN
    NEW_RECV --> CTX
    NEW_RECV --> WG
    
    RUN --> READER
    RUN --> PROCESSOR
    RUN --> CLEANER
    
    READER --> SDR
    PROCESSOR --> DECODER
    PROCESSOR --> FILTER_CHAIN
```

The `Receiver` struct combines hardware abstraction, signal processing, and filtering into a coordinated system:

| Component | Type | Purpose |
|-----------|------|---------|
| `SDR` | `rtltcp.SDR` | RTL-SDR hardware interface via rtl_tcp |
| `d` | `protocol.Decoder` | Signal processing and packet extraction |
| `fc` | `protocol.FilterChain` | Message filtering pipeline |
| `ctx` | `context.Context` | Cancellation and timeout management |
| `wg` | `sync.WaitGroup` | Goroutine lifecycle coordination |

Sources: [main.go:50-60](), [main.go:62-130](), [main.go:138-281]()

**Goroutine Architecture**

The `Run()` method spawns three coordinated goroutines that handle different aspects of data processing:

```mermaid
graph LR
    subgraph "Sample Reader Goroutine"
        READ["rcvr.Read()"]
        BLOCK["block []byte"]
        BLOCK_CH["blockCh chan []byte"]
    end
    
    subgraph "Sample Processor Goroutine"
        RECEIVE["<-blockCh"]
        BUF["sampleBuf *bytes.Buffer"]
        DECODE["decoder.Decode()"]
        MSG_CH["<-msgCh"]
        FILTER["fc.Match()"]
        ENCODE["encoder.Encode()"]
    end
    
    subgraph "Context Cleaner Goroutine"
        CTX_DONE["<-ctx.Done()"]
        CONSUME["consume blockCh"]
    end
    
    READ --> BLOCK
    BLOCK --> BLOCK_CH
    BLOCK_CH --> RECEIVE
    RECEIVE --> BUF
    BUF --> DECODE
    DECODE --> MSG_CH
    MSG_CH --> FILTER
    FILTER --> ENCODE
    
    CTX_DONE --> CONSUME
    CONSUME --> BLOCK_CH
```

Sources: [main.go:159-208](), [main.go:210-281](), [main.go:150-156]()

## Protocol Decoder

The `protocol.Decoder` handles the digital signal processing pipeline, converting raw IQ samples into structured packet data through magnitude calculation, matched filtering, preamble detection, and packet extraction.

**Decoder Processing Pipeline**

```mermaid
flowchart TD
    subgraph "Input Processing"
        IQ_SAMPLES["Raw IQ Samples<br/>[]byte from rtl_tcp"]
        MAG_CALC["Demodulator.Execute()<br/>Complex Magnitude"]
        SIGNAL["Signal []float64<br/>Magnitude Buffer"]
    end
    
    subgraph "Signal Processing"
        FILTER["Filter()<br/>Manchester Matched Filter"]
        QUANTIZED["Quantized []byte<br/>Bit Decisions"]
        CSUM["Cumulative Sum<br/>[]float64 for filtering"]
    end
    
    subgraph "Packet Detection"
        SEARCH["Search()<br/>Preamble Detection"]
        PACKED["Packed []byte<br/>Bit-packed Signal"]
        INDICES["[]int<br/>Preamble Locations"]
    end
    
    subgraph "Packet Extraction"
        SLICE["Slice()<br/>Extract Packets"]
        DATA["[]protocol.Data<br/>Packet Structures"]
        PARSERS["Parser.Parse()<br/>Concurrent Processing"]
        MESSAGES["chan protocol.Message"]
    end
    
    IQ_SAMPLES --> MAG_CALC
    MAG_CALC --> SIGNAL
    SIGNAL --> FILTER
    FILTER --> QUANTIZED
    FILTER --> CSUM
    
    QUANTIZED --> SEARCH
    SEARCH --> PACKED
    PACKED --> INDICES
    INDICES --> SLICE
    SLICE --> DATA
    DATA --> PARSERS
    PARSERS --> MESSAGES
```

The decoder maintains several internal buffers for efficient processing:

| Buffer | Type | Purpose |
|--------|------|---------|
| `Signal` | `[]float64` | Magnitude-calculated RF samples |
| `Quantized` | `[]byte` | Bit-decision output from matched filter |
| `csum` | `[]float64` | Cumulative sum for efficient filtering |
| `packed` | `[]byte` | Bit-packed signal for fast preamble search |
| `pkt` | `[]byte` | Temporary packet storage during extraction |

Sources: [protocol/decode.go:45-63](), [protocol/decode.go:163-197](), [protocol/decode.go:219-225](), [protocol/decode.go:229-249]()

**Demodulation and Filtering**

The decoder uses a magnitude lookup table for efficient IQ demodulation and implements Manchester decoding through matched filtering:

```mermaid
graph TD
    subgraph "Magnitude Calculation"
        LUT["MagLUT[256]<br/>Pre-computed Squares"]
        IQ_IN["IQ Input<br/>uint8 pairs"]
        MAG_OUT["Magnitude Output<br/>float64"]
    end
    
    subgraph "Manchester Filtering"
        INPUT_SIG["Input Signal<br/>[]float64"]
        CUMSUM["Cumulative Sum<br/>d.csum[]"]
        CHIP_DIFF["Chip Difference<br/>Lower - Upper"]
        BIT_DECISION["Bit Decision<br/>Sign → 0/1"]
    end
    
    IQ_IN --> LUT
    LUT --> MAG_OUT
    MAG_OUT --> INPUT_SIG
    INPUT_SIG --> CUMSUM
    CUMSUM --> CHIP_DIFF
    CHIP_DIFF --> BIT_DECISION
```

Sources: [protocol/decode.go:206-225](), [protocol/decode.go:229-249]()

## Parser Registration System

The parser registration system provides a plugin architecture where protocol implementations self-register during package initialization, enabling modular protocol support without modifying core code.

**Parser Registration Flow**

```mermaid
graph TD
    subgraph "Package Initialization"
        IMPORT["import _ \"github.com/bemasher/rtlamr/scm\""]
        INIT_SCM["scm.init()"]
        INIT_IDM["idm.init()"]
        INIT_R900["r900.init()"]
        INIT_NETIDM["netidm.init()"]
    end
    
    subgraph "Registration System"
        REG_FUNC["RegisterParser(name, func)"]
        PARSERS_MAP["parsers map[string]NewParserFunc"]
        MUTEX["parserMutex sync.Mutex"]
    end
    
    subgraph "Runtime Instantiation"
        NEW_PARSER["NewParser(name, symbolLength)"]
        PARSER_FUNC["NewParserFunc(symbolLength)"]
        PARSER_INSTANCE["Parser Instance"]
        DECODER_REG["decoder.RegisterProtocol()"]
    end
    
    IMPORT --> INIT_SCM
    IMPORT --> INIT_IDM
    IMPORT --> INIT_R900
    IMPORT --> INIT_NETIDM
    
    INIT_SCM --> REG_FUNC
    INIT_IDM --> REG_FUNC
    INIT_R900 --> REG_FUNC
    INIT_NETIDM --> REG_FUNC
    
    REG_FUNC --> PARSERS_MAP
    REG_FUNC --> MUTEX
    
    NEW_PARSER --> PARSERS_MAP
    PARSERS_MAP --> PARSER_FUNC
    PARSER_FUNC --> PARSER_INSTANCE
    PARSER_INSTANCE --> DECODER_REG
```

The registration system uses a global map protected by a mutex to store parser factory functions:

```go
var (
	parserMutex sync.Mutex
	parsers     = make(map[string]NewParserFunc)
)

type NewParserFunc func(symbolLength int) Parser
```

Sources: [protocol/parse.go:16-39](), [main.go:37-46]()

**Parser Interface Contract**

All protocol parsers must implement the `Parser` interface, which defines the contract for packet processing:

| Method | Purpose |
|--------|---------|
| `Parse([]Data, chan Message, *sync.WaitGroup)` | Process packets and emit messages |
| `SetDecoder(*Decoder)` | Receive decoder reference for advanced processing |
| `Cfg() PacketConfig` | Provide protocol-specific configuration |

```mermaid
graph LR
    subgraph "Parser Interface"
        PARSE["Parse()"]
        SET_DEC["SetDecoder()"]
        CFG["Cfg()"]
    end
    
    subgraph "Implementation"
        PKTS["[]protocol.Data"]
        MSGS["chan protocol.Message"]
        WG["*sync.WaitGroup"]
    end
    
    PARSE --> PKTS
    PKTS --> MSGS
    PARSE --> WG
```

Sources: [protocol/parse.go:72-76]()

## System Initialization

System initialization follows a structured sequence that configures hardware, registers protocols, allocates buffers, and establishes connections before entering the main processing loop.

**Initialization Sequence**

```mermaid
graph TD
    subgraph "Receiver Setup"
        NEW_RECV["NewReceiver()"]
        CTX_CANCEL["context.WithCancel()"]
        NEW_DEC["NewDecoder()"]
        MSG_TYPE["msgType processing"]
        PROTO_REG["RegisterProtocol() loop"]
        ALLOCATE["Allocate()"]
        CONNECT["Connect()"]
    end
    
    subgraph "Configuration"
        PKT_CFG["PacketConfig"]
        FREQ_SET["SetCenterFreq()"]
        RATE_SET["SetSampleRate()"]
        GAIN_SET["SetGainMode()"]
        FILTER_SETUP["FilterChain setup"]
    end
    
    NEW_RECV --> CTX_CANCEL
    NEW_RECV --> NEW_DEC
    NEW_RECV --> MSG_TYPE
    MSG_TYPE --> PROTO_REG
    PROTO_REG --> ALLOCATE
    ALLOCATE --> CONNECT
    
    CONNECT --> PKT_CFG
    PKT_CFG --> FREQ_SET
    PKT_CFG --> RATE_SET
    PKT_CFG --> GAIN_SET
    PKT_CFG --> FILTER_SETUP
```

The initialization process handles the special case of the "all" message type, which expands to register multiple common protocols:

```go
// If the msgtype "all" is given alone, register and use scm, scm+, idm and r900.
if _, all := msgType["all"]; all && len(msgType) == 1 {
    delete(msgType, "all")
    msgType["scm"] = true
    msgType["scm+"] = true
    msgType["idm"] = true
    msgType["r900"] = true
}
```

Sources: [main.go:62-130](), [main.go:69-75]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flags.go](flags.go)

</details>



This document covers rtlamr's configuration system, which manages command-line flags, environment variables, output formatting, and message filtering. The configuration system provides the primary interface for users to customize rtlamr's behavior without modifying code.

For information about the core components that consume this configuration, see [Core Components](#3.1). For details about the specific output formats and filtering mechanisms in action, see [Output and Data Formats](#6).

## Command-Line Flag Architecture

The configuration system is built around Go's standard `flag` package, with custom flag types for complex data structures. The system registers flags during initialization and processes them before starting the main receiver.

**Flag Registration and Processing Flow**

The system uses a two-phase initialization: `RegisterFlags()` sets up flag definitions and default values, while `HandleFlags()` processes the parsed values and configures subsystems.

```mermaid
graph TD
    subgraph "Flag Registration"
        RF["RegisterFlags()"]
        MSGTYPE["msgType StringMap"]
        METERID["meterID MeterIDFilter"] 
        METERTYPE["meterType MeterTypeFilter"]
        ENCODER["encoder Encoder"]
    end
    
    subgraph "Flag Processing"
        HF["HandleFlags()"]
        EO["EnvOverride()"]
        VALIDATION["Symbol Length Validation"]
        FILESETUP["Sample File Setup"]
        ENCSETUP["Encoder Setup"]
    end
    
    subgraph "Custom Flag Types"
        SM["StringMap"]
        UM["UintMap"] 
        MIF["MeterIDFilter"]
        MTF["MeterTypeFilter"]
        UF["UniqueFilter"]
    end
    
    subgraph "Output Integration"
        PLAIN["PlainEncoder"] 
        CSV["csv.NewEncoder"]
        JSON["json.NewEncoder"]
        XML["NewLineEncoder"]
    end
    
    RF --> MSGTYPE
    RF --> METERID
    RF --> METERTYPE
    RF --> ENCODER
    
    HF --> VALIDATION
    HF --> FILESETUP
    HF --> ENCSETUP
    
    SM --> MIF
    UM --> MIF
    UM --> MTF
    
    ENCSETUP --> PLAIN
    ENCSETUP --> CSV
    ENCSETUP --> JSON
    ENCSETUP --> XML
    
    EO --> HF
```

Sources: [flags.go:62-105](), [flags.go:124-152]()

## Core Configuration Parameters

The configuration system manages several categories of parameters that control different aspects of rtlamr's operation.

| Parameter Category | Flags | Purpose |
|-------------------|-------|---------|
| **Protocol Selection** | `-msgtype` | Comma-separated list of message types: all, scm, scm+, idm, netidm, r900, r900bcd |
| **Signal Processing** | `-symbollength` | Symbol length in samples (8, 32, 40, 48, 56, 64, 72, 80, 88, 96) |
| **Execution Control** | `-duration`, `-single` | Time limits and execution mode |
| **Message Filtering** | `-filterid`, `-filtertype`, `-unique` | Filter by meter ID, type, or suppress duplicates |
| **Output Control** | `-format`, `-samplefile` | Output format and sample data capture |
| **Debug/Info** | `-version` | Version information display |

**Configuration Parameter Flow**

```mermaid
graph LR
    subgraph "Configuration Sources"
        CLI["Command Line Args"]
        ENV["Environment Variables<br/>RTLAMR_*"]
    end
    
    subgraph "Flag Variables"
        MSGTYPE["msgType<br/>StringMap"]
        SYMBLEN["symbolLength<br/>*int"]
        DURATION["timeLimit<br/>*Duration"]
        METERID["meterID<br/>MeterIDFilter"]
        METERTYPE["meterType<br/>MeterTypeFilter"]
        FORMAT["format<br/>*string"]
        SAMPLEFILE["sampleFile<br/>*string"]
    end
    
    subgraph "Processing Functions"
        ENVOVER["EnvOverride()"]
        HANDLEF["HandleFlags()"]
        REGF["RegisterFlags()"]
    end
    
    CLI --> REGF
    ENV --> ENVOVER
    ENVOVER --> HANDLEF
    REGF --> HANDLEF
    
    HANDLEF --> MSGTYPE
    HANDLEF --> SYMBLEN
    HANDLEF --> DURATION
    HANDLEF --> METERID
    HANDLEF --> METERTYPE
    HANDLEF --> FORMAT
    HANDLEF --> SAMPLEFILE
```

Sources: [flags.go:36-61](), [flags.go:62-84]()

## Environment Variable Override System

The configuration system supports environment variable overrides through the `EnvOverride()` function, which automatically maps environment variables to flag values using the `RTLAMR_` prefix.

**Environment Variable Processing**

The system iterates through all defined flags and checks for corresponding environment variables using `flag.VisitAll` [flags.go:108-108](). If found, the environment value overrides the command-line or default value via `flag.Set` [flags.go:112-112](), with logging to indicate the override occurred [flags.go:118-118]().

```mermaid
graph TD
    subgraph "Environment Processing"
        ENVOVER["EnvOverride()"]
        VISITALL["flag.VisitAll()"]
        ENVNAME["envName = RTLAMR_ + UPPER(flagName)"]
        GETENV["os.Getenv(envName)"]
        FLAGSET["flag.Set(flagName, flagValue)"]
    end
    
    subgraph "Examples"
        EX1["RTLAMR_MSGTYPE=scm,idm"]
        EX2["RTLAMR_FORMAT=json"] 
        EX3["RTLAMR_DURATION=1h30m"]
        EX4["RTLAMR_FILTERID=12345,67890"]
    end
    
    ENVOVER --> VISITALL
    VISITALL --> ENVNAME
    ENVNAME --> GETENV
    GETENV --> FLAGSET
    
    EX1 -.-> ENVOVER
    EX2 -.-> ENVOVER
    EX3 -.-> ENVOVER
    EX4 -.-> ENVOVER
```

Sources: [flags.go:107-122]()

## Custom Flag Types and Filters

The configuration system implements several custom flag types to handle complex data structures and filtering logic by implementing the `flag.Value` interface.

### StringMap and Message Type Selection

The `StringMap` type handles comma-separated strings. When `Set()` is called, it clears existing defaults and populates the map with lowercase versions of the provided keys [flags.go:183-199]().

```mermaid
graph TD
    subgraph "StringMap Implementation"
        SM["StringMap<br/>map[string]bool"]
        SMSTRING["String() method"]
        SMSET["Set() method"]
    end
    
    subgraph "Message Type Processing"
        MSGTYPE["msgType StringMap"]
        DEFAULT["Default: {scm: true}"]
        PARSING["Split by comma, lowercase"]
        CLEAR["Clear existing keys"]
        POPULATE["Populate new keys"]
    end
    
    SM --> SMSTRING
    SM --> SMSET
    MSGTYPE --> DEFAULT
    SMSET --> PARSING
    PARSING --> CLEAR
    CLEAR --> POPULATE
```

Sources: [flags.go:172-199](), [flags.go:63-64]()

### UintMap and Numeric Filters

The `UintMap` type parses comma-separated lists of integers using `strconv.ParseUint` [flags.go:214-222](). `MeterIDFilter` and `MeterTypeFilter` embed this map to provide high-performance filtering during the message pipeline.

```mermaid
graph TD
    subgraph "UintMap Implementation" 
        UM["UintMap<br/>map[uint]bool"]
        UMSTRING["String() method"]
        UMSET["Set() method"]
        PARSEINT["strconv.ParseUint()"]
    end
    
    subgraph "Filter Implementations"
        MIF["MeterIDFilter<br/>{UintMap}"]
        MTF["MeterTypeFilter<br/>{UintMap}"]
        MIDFILTER["Filter(msg) bool"]
        MTFILTER["Filter(msg) bool"]
    end
    
    UM --> UMSTRING
    UM --> UMSET
    UMSET --> PARSEINT
    
    UM --> MIF
    UM --> MTF
    MIF --> MIDFILTER
    MTF --> MTFILTER
```

Sources: [flags.go:201-240]()

## Output Encoder Configuration

The configuration system manages output format selection and encoder instantiation based on the `-format` flag [flags.go:141-152]().

**Output Encoder Configuration System**

The system supports four output formats: plain text, CSV, JSON, and XML. The `Encoder` interface [flags.go:156-158]() allows for a unified output pipeline. The `NewLineEncoder` wrapper is used for XML to ensure each message is followed by a newline [flags.go:162-170]().

```mermaid
graph TD
    subgraph "Encoder Interface"
        EI["Encoder interface"]
        ENCODE["Encode(interface{}) error"]
    end
    
    subgraph "Format Selection"
        FORMAT["format flag"]
        SWITCH["Switch statement"]
        TOLOWER["strings.ToLower()"]
    end
    
    subgraph "Encoder Types"
        PLAIN["PlainEncoder<br/>{sampleFilename}"]
        CSV["csv.NewEncoder<br/>(os.Stdout)"]
        JSON["json.NewEncoder<br/>(os.Stdout)"] 
        XML["NewLineEncoder<br/>{xml.NewEncoder}"]
    end
    
    subgraph "Special Handling"
        NLE["NewLineEncoder"]
        WRAPPER["XML newline wrapper"]
        PRINTLN["fmt.Println() after encode"]
    end
    
    EI --> ENCODE
    FORMAT --> TOLOWER
    TOLOWER --> SWITCH
    
    SWITCH --> PLAIN
    SWITCH --> CSV
    SWITCH --> JSON
    SWITCH --> XML
    
    XML --> NLE
    NLE --> WRAPPER
    WRAPPER --> PRINTLN
```

Sources: [flags.go:141-152](), [flags.go:156-172](), [flags.go:261-270]()

## Unique Message Filtering

The unique filtering system prevents duplicate messages from the same meter using checksum comparison. It maintains a state of the last seen checksum for every `MeterID` [flags.go:242-259]().

```mermaid
graph TD
    subgraph "UniqueFilter Implementation"
        UF["UniqueFilter<br/>map[uint][]byte"]
        NEWUF["NewUniqueFilter()"]
        FILTER["Filter(msg) bool"]
    end
    
    subgraph "Filtering Logic"
        CHECKSUM["msg.Checksum()"]
        METERID["msg.MeterID()"]
        LOOKUP["uf[meterID]"]
        COMPARE["bytes.Equal(stored, current)"]
        UPDATE["Store new checksum"]
    end
    
    subgraph "Return Values"
        TRUE["return true<br/>(new message)"]
        FALSE["return false<br/>(duplicate)"]
    end
    
    UF --> NEWUF
    UF --> FILTER
    
    FILTER --> CHECKSUM
    FILTER --> METERID
    METERID --> LOOKUP
    LOOKUP --> COMPARE
    COMPARE -->|"Different"| UPDATE
    COMPARE -->|"Same"| FALSE
    UPDATE --> TRUE
```

Sources: [flags.go:242-259]()

## Integration with Core Systems

The configuration system integrates with rtlamr's core components through direct variable access and parameter passing.

**Configuration Integration Points**

The configuration system provides global variables and configured objects that are accessed throughout rtlamr's execution lifecycle. For example, `HandleFlags` validates the `symbolLength` [flags.go:127-132]() and initializes the `sampleWriter` [flags.go:134-139]().

```mermaid
graph TD
    subgraph "Configuration Variables"
        MSGTYPE["msgType StringMap"]
        METERID["meterID MeterIDFilter"]
        METERTYPE["meterType MeterTypeFilter"]
        ENCODER["encoder Encoder"]
        SYMBLEN["symbolLength *int"]
        TIMELIMIT["timeLimit *Duration"]
    end
    
    subgraph "Core System Integration"
        RECEIVER["main.Receiver"]
        DECODER["protocol.Decoder"]
        FILTERCHAIN["FilterChain"]
        OUTPUT["Output Pipeline"]
    end
    
    subgraph "Usage Points"
        R1["NewReceiver() uses msgType"]
        R2["Decoder uses symbolLength"]
        R3["FilterChain uses filters"]
        R4["Output uses encoder"]
        R5["Duration limits execution"]
    end
    
    MSGTYPE --> R1
    SYMBLEN --> R2
    METERID --> R3
    METERTYPE --> R3
    ENCODER --> R4
    TIMELIMIT --> R5
    
    R1 --> RECEIVER
    R2 --> DECODER
    R3 --> FILTERCHAIN
    R4 --> OUTPUT
    R5 --> RECEIVER
```

Sources: [flags.go:41-58](), [flags.go:124-152]()

---

# Page: Signal Processing Pipeline

# Signal Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/complex_magnitude.svg](assets/complex_magnitude.svg)
- [assets/filter.png](assets/filter.png)
- [assets/signal_flow.png](assets/signal_flow.png)
- [crc/crc.go](crc/crc.go)
- [crc/crc_test.go](crc/crc_test.go)
- [protocol/decode.go](protocol/decode.go)
- [protocol/parse.go](protocol/parse.go)

</details>



This document explains how rtlamr processes raw RF samples from smart meters into structured digital messages. The pipeline transforms continuous RF signals into discrete protocol messages through multiple stages of digital signal processing, demodulation, and protocol-specific parsing.

For information about the protocol parsers themselves, see [Protocol Parsers](#4). For configuration of the signal processing parameters, see [Configuration System](#3.2).

## Pipeline Overview

The signal processing pipeline operates on continuous sample blocks from the RTL-SDR hardware, applying staged transformations to extract valid meter messages.

**Signal Processing Flow**
```mermaid
flowchart TD
    subgraph "Input Stage"
        RTLTCP["rtl_tcp Server<br/>Raw IQ Samples"]
        BLOCKS["Sample Blocks<br/>[]byte arrays"]
    end
    
    subgraph "protocol.Decoder Processing"
        MAG["MagLUT.Execute()<br/>protocol/decode.go:219"]
        FILTER["Decoder.Filter()<br/>protocol/decode.go:229"]
        QUANT["Quantized Signal<br/>[]byte bit decisions"]
        SEARCH["Decoder.Search()<br/>protocol/decode.go:259"]
        SLICE["Decoder.Slice()<br/>protocol/decode.go:357"]
    end
    
    subgraph "Protocol Processing"
        PARSE["Parser.Parse()<br/>protocol/parse.go:73"]
        VALIDATE["CRC/Checksum<br/>Validation"]
        MSGS["protocol.Message<br/>Channel Output"]
    end
    
    RTLTCP --> BLOCKS
    BLOCKS --> MAG
    MAG --> FILTER
    FILTER --> QUANT
    QUANT --> SEARCH
    SEARCH --> SLICE
    SLICE --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> MSGS
```

Sources: [protocol/decode.go:163-197](), [protocol/decode.go:219-227](), [protocol/decode.go:229-257](), [protocol/parse.go:71-76]()

## Sample Block Processing

The main receiver continuously reads fixed-size sample blocks from the RTL-SDR hardware and feeds them to the decoder pipeline. The `Decoder` manages internal buffers to handle message detection across block boundaries.

**Sample Block Management**
```mermaid
flowchart TD
    subgraph "protocol.Decoder Buffer Management"
        SIGNAL["d.Signal []float64<br/>Magnitude Buffer"]
        QUANT["d.Quantized []byte<br/>Quantized Bit Buffer"]
        BLOCKSIZE["d.Cfg.BlockSize<br/>protocol/decode.go:138"]
    end
    
    subgraph "Data Flow"
        INPUT["Input Block []byte"]
        SHIFT["copy(d.Signal, d.Signal[d.Cfg.BlockSize:])<br/>protocol/decode.go:165"]
        APPEND["Append New Block<br/>protocol/decode.go:169"]
    end
    
    INPUT --> SHIFT
    SHIFT --> APPEND
    APPEND --> SIGNAL
```

The decoder uses `BlockSize` to shift existing data and append new samples, maintaining a rolling history that ensures messages spanning two sample blocks are not lost.

Sources: [protocol/decode.go:131-160](), [protocol/decode.go:163-173]()

## Magnitude Calculation

Raw IQ samples from the RTL-SDR are 8-bit unsigned integers representing in-phase and quadrature components. The `MagLUT` demodulator converts these to magnitude values using a pre-computed lookup table.

**MagLUT Demodulator**
```mermaid
graph TD
    subgraph "protocol.MagLUT Processing"
        IQ["IQ Samples<br/>[]byte pairs"]
        LUT["protocol.MagLUT []float64<br/>protocol/decode.go:206"]
        MAG["Magnitude Output<br/>[]float64"]
        NORM["DC Offset Normalization<br/>(127.5 - float64(idx)) / 127.5"]
    end
    
    IQ --> LUT
    LUT --> NORM
    NORM --> MAG
    
    subgraph "Calculation Details"
        I_VAL["I = lut[input[i]]"]
        Q_VAL["Q = lut[input[i+1]]"]
        RESULT["output[idx] = I + Q"]
    end
    
    LUT --> I_VAL
    LUT --> Q_VAL
    I_VAL --> RESULT
    Q_VAL --> RESULT
```

The `NewMagLUT` function pre-computes normalized squares for all 256 possible 8-bit values, applying the common DC offset correction for RTL-SDR dongles.

Sources: [protocol/decode.go:206-225]()

## Manchester Matched Filtering

Smart meter protocols use Manchester encoding, where each bit is represented by a transition. The matched filter detects these transitions by comparing chip-length segments.

| Parameter | Description | Code Reference |
|-----------|-------------|----------------|
| `ChipLength` | Samples per half-symbol | [protocol/decode.go:34]() |
| `SymbolLength` | Samples per full symbol | [protocol/decode.go:34]() |
| `csum` | Cumulative sum buffer | [protocol/decode.go:52]() |

**Manchester Filter Implementation**
```mermaid
flowchart TD
    subgraph "protocol.Decoder.Filter() Process"
        INPUT["input []float64<br/>Magnitude Signal"]
        CSUM["Cumulative Sum<br/>d.csum []float64"]
        LOWER["Lower Chip Sum<br/>d.csum[idx]"]
        UPPER["Upper Chip Sum<br/>d.csum[idx+ChipLength]"]
        DIFF["Difference Calculation<br/>protocol/decode.go:229"]
        QUANT["Bit Decision<br/>Sign of difference"]
    end
    
    INPUT --> CSUM
    CSUM --> LOWER
    CSUM --> UPPER
    LOWER --> DIFF
    UPPER --> DIFF
    DIFF --> QUANT
```

The filter uses cumulative summation (`d.csum`) to efficiently compute the difference between symbol halves. The sign of the resulting value at each sample determines the bit-value due to Manchester symbol odd symmetry.

Sources: [protocol/decode.go:229-257]()

## Preamble Search and Packet Detection

After quantization, the decoder searches for known preamble patterns that identify the start of valid packets.

**Search Algorithm Stages**
```mermaid
flowchart TD
    subgraph "protocol.Decoder.Search() Process"
        PACK["Pack Bits to Bytes<br/>protocol/decode.go:259"]
        ELIMINATE["Byte-level Elimination<br/>Remove impossible indices"]
        BITCHECK["Bit-level Verification<br/>Check actual preamble"]
        INDICES["Valid Indices<br/>[]int packet starts"]
    end
    
    subgraph "Search Optimization"
        FIRST["First Bit Check<br/>protocol/decode.go:271"]
        REFINE["Successive Refinement<br/>protocol/decode.go:281"]
        FINAL["Final Verification<br/>protocol/decode.go:317"]
    end
    
    PACK --> ELIMINATE
    ELIMINATE --> FIRST
    FIRST --> REFINE
    REFINE --> BITCHECK
    BITCHECK --> FINAL
    FINAL --> INDICES
```

The search algorithm uses a multi-stage elimination process to efficiently find preamble locations. It first packs bits into bytes to perform fast lookups and then refines the search using bitwise comparisons.

Sources: [protocol/decode.go:259-355]()

## Packet Extraction and Data Objects

Once preamble locations are identified, the decoder extracts complete packets and creates `Data` objects for protocol parsing.

**Decoder.Slice() Operation**
```mermaid
graph TD
    subgraph "Packet Extraction"
        INDICES["Preamble Indices<br/>[]int locations"]
        EXTRACT["Extract PacketSymbols<br/>protocol/decode.go:357"]
        PACK["Pack to Bytes<br/>8 bits per byte"]
        DATA["protocol.Data<br/>protocol/parse.go:55"]
    end
    
    subgraph "Data Structure"
        IDX["data.Idx<br/>Sample position"]
        BITS["data.Bits<br/>Binary string"]
        BYTES["data.Bytes<br/>Packed bytes"]
    end
    
    INDICES --> EXTRACT
    EXTRACT --> PACK
    PACK --> DATA
    DATA --> IDX
    DATA --> BITS
    DATA --> BYTES
```

Each extracted packet becomes a `protocol.Data` object. The `NewData` function populates both the bit string and the byte slice representations.

Sources: [protocol/decode.go:357-379](), [protocol/parse.go:55-69]()

## Message Channel and Concurrent Processing

The `Decoder.Decode` function coordinates the execution of registered protocol parsers. Each parser runs in its own goroutine to process potential packets.

**Concurrent Parser Execution**
```mermaid
graph TD
    subgraph "protocol.Decoder.Decode() Coordination"
        MSGCH["msgCh chan Message<br/>protocol/decode.go:174"]
        WG["sync.WaitGroup<br/>protocol/decode.go:47"]
        CLOSE["Close channel goroutine<br/>protocol/decode.go:191"]
    end
    
    subgraph "Per-Protocol Processing"
        P1["Parser.Parse()<br/>protocol/parse.go:73"]
    end
    
    P1 --> MSGCH
    WG --> CLOSE
    CLOSE --> MSGCH
```

The `Decoder` uses a `sync.WaitGroup` to track active parsers and ensures the message channel is closed only after all parsers have finished processing the current block.

Sources: [protocol/decode.go:163-197](), [protocol/parse.go:71-76]()

## Error Handling and Validation

Validation is performed at multiple levels, including preamble matching and protocol-specific checksums.

| Validation Stage | Check Type | Implementation |
|------------------|------------|----------------|
| Preamble Search | Bit Pattern | `protocol.Decoder.Search` [protocol/decode.go:259]() |
| Packet Length | Symbol Count | `protocol.PacketConfig` [protocol/decode.go:27]() |
| Data Integrity | CRC/Checksum | `crc.Checksum` [crc/crc.go:49]() |

The `crc` package provides a generic implementation for CRC calculations, supporting various polynomials such as IBM, BCH, and CCITT.

Sources: [protocol/decode.go:27-42](), [crc/crc.go:49-55](), [crc/crc_test.go:16-20]()

---

# Page: Protocol Parsers

# Protocol Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idm/idm.go](idm/idm.go)
- [protocol/decode.go](protocol/decode.go)
- [protocol/parse.go](protocol/parse.go)
- [r900/r900.go](r900/r900.go)
- [scm/scm.go](scm/scm.go)

</details>



This document covers rtlamr's protocol parser system, which decodes smart meter messages from RF signals. The system supports multiple smart meter protocols through a plugin-based architecture that allows concurrent processing of different message types.

For information about the signal processing pipeline that feeds data to these parsers, see [Signal Processing Pipeline](#3.3). For details about the meter database and supported meter types, see [Meter Database](#5).

## Parser Registration System

The protocol parser system uses a registration-based plugin architecture where each parser package self-registers during initialization. This design allows new protocols to be added without modifying core system code.

```mermaid
flowchart TD
    INIT["Package init() Functions"] --> REG["protocol.RegisterParser()"]
    REG --> REGISTRY["Global parsers map[string]NewParserFunc"]
    
    MAIN["main.NewReceiver()"] --> LOOKUP["protocol.NewParser(name)"]
    LOOKUP --> REGISTRY
    REGISTRY --> FACTORY["NewParserFunc(symbolLength)"]
    FACTORY --> INSTANCE["Parser Instance"]
    INSTANCE --> DECODER["d.RegisterProtocol(p)"]
    
    subgraph "Parser Packages"
        SCM_INIT["scm.init()"] --> REG
        IDM_INIT["idm.init()"] --> REG  
        R900_INIT["r900.init()"] --> REG
    end
```

**Parser Package Registration Flow**

The registration system operates in two phases. During package initialization, each parser calls `protocol.RegisterParser` to register its constructor function in a global map. Later, during runtime, the main receiver calls `protocol.NewParser` to instantiate parsers based on command-line configuration.

Sources: [protocol/parse.go:17-51](), [scm/scm.go:29-31](), [idm/idm.go:30-32](), [r900/r900.go:33-35]()

## Parser Framework and Interfaces

All parsers implement a common set of interfaces that define their interaction with the decoder and message processing system.

```mermaid
classDiagram
    class Parser {
        <<interface>>
        +Parse([]Data, chan Message, *WaitGroup)
        +SetDecoder(*Decoder)  
        +Cfg() PacketConfig
    }
    
    class Message {
        <<interface>>
        +MsgType() string
        +MeterID() uint32
        +MeterType() uint8
        +Checksum() []byte
        +Record() []string
    }
    
    class PacketConfig {
        +Protocol string
        +Preamble string
        +DataRate int
        +ChipLength int
        +PreambleSymbols int
        +PacketSymbols int
        +CenterFreq uint32
    }
    
    class Data {
        +Idx int
        +Bits string
        +Bytes []byte
    }
    
    Parser --> PacketConfig : "provides"
    Parser --> Data : "processes"
    Parser --> Message : "produces"
```

**Parser Framework Class Structure**

The `Parser` interface defines the contract for all protocol implementations. The `Parse` method receives extracted `Data` objects containing raw bits and bytes, and outputs objects implementing the `Message` interface through a channel. The `PacketConfig` structure specifies protocol-specific parameters like preamble patterns and symbol rates used by the `Decoder`.

Sources: [protocol/parse.go:72-84](), [protocol/decode.go:26-42](), [protocol/parse.go:55-59]()

## Supported Protocol Families

rtlamr supports several distinct smart meter protocols, each optimized for different meter types and data formats. For details on the implementation of these protocols, see the respective child pages.

*   **Standard Protocols (SCM and IDM)**: Includes the 96-bit Standard Consumption Message and the 736-bit Interval Data Message. For details, see [Standard Protocols (SCM and IDM)](#4.2).
*   **Neptune R900 Protocols**: Specialized parsers for Neptune water meters, utilizing OOK modulation and Galois Field error correction. For details, see [Neptune R900 Protocols](#4.3).

| Protocol | Package | Message Type | Packet Size | Primary Use |
|----------|---------|--------------|-------------|-------------|
| SCM | `scm` | Standard Consumption Message | 96 bits | Basic consumption readings |
| IDM | `idm` | Interval Data Message | 736 bits | Detailed interval consumption |
| R900 | `r900` | Neptune R900 Protocol | 116 symbols | Neptune water meters |

```mermaid
flowchart LR
    subgraph "Standard Family"
        SCM["SCM Parser<br/>Basic Consumption<br/>96 bits"]
        IDM["IDM Parser<br/>Interval Data<br/>736 bits"]
    end
    
    subgraph "Water Meters"
        R900["R900 Parser<br/>Neptune Protocol<br/>116 symbols"]
    end
    
    DECODER["protocol.Decoder"] --> SCM
    DECODER --> IDM  
    DECODER --> R900
```

**Protocol Parser Types and Data Flow**

Each parser handles specific meter types with different data formats. Electric and gas meters typically use the SCM or IDM families, while Neptune R900 protocols are common in water utility meters.

Sources: [scm/scm.go:42-53](), [idm/idm.go:49-60](), [r900/r900.go:57-65]()

## Integration with Decoder

The `Decoder` coordinates parser execution through preamble-based packet detection and concurrent processing. For a deep dive into the registration and common interfaces, see [Parser Framework](#4.1).

```mermaid
sequenceDiagram
    participant MAIN as "main.Receiver"
    participant DEC as "protocol.Decoder"
    participant PARSER as "Parser Instance"
    participant MSGCH as "Message Channel"
    
    MAIN->>DEC: RegisterProtocol(parser)
    DEC->>PARSER: SetDecoder(decoder)
    DEC->>DEC: Store preamble mapping
    
    Note over DEC: Sample block received
    DEC->>DEC: Search for preambles
    DEC->>DEC: Extract packet data
    
    loop For each preamble match
        DEC->>PARSER: Parse(packets, msgCh, wg)
        activate PARSER
        PARSER->>PARSER: Validate checksums/CRC
        PARSER->>PARSER: Decode message fields
        PARSER->>MSGCH: Send decoded message
        deactivate PARSER
    end
    
    DEC->>MAIN: Return message channel
```

**Decoder-Parser Integration Sequence**

The `Decoder` maintains a mapping of preamble patterns to parser lists in `d.preambles`. When valid packets are detected during `d.Search`, the decoder launches parser goroutines concurrently via `p.Parse`, allowing multiple protocols to be processed simultaneously from the same sample block.

Sources: [protocol/decode.go:99-128](), [protocol/decode.go:164-199](), [protocol/decode.go:178-190]()

## Concurrent Processing Architecture

The parser system leverages Go's concurrency model to maximize throughput. This allows the system to process multiple message types from the same RF data stream without blocking.

```mermaid
flowchart TD
    BLOCK["Sample Block"] --> SEARCH["Preamble Search"]
    SEARCH --> EXTRACT["Packet Extraction"]
    
    EXTRACT --> PKTS1["Packets for<br/>Preamble A"]
    EXTRACT --> PKTS2["Packets for<br/>Preamble B"] 
    
    PKTS1 --> P1["Parser 1 (e.g. SCM)"]
    PKTS1 --> P2["Parser 2 (e.g. SCM+)"]
    PKTS2 --> P3["Parser 3 (e.g. R900)"]
    
    P1 --> MSGCH["Message Channel"]
    P2 --> MSGCH
    P3 --> MSGCH
    
    subgraph "Concurrent Execution"
        P1
        P2  
        P3
    end
```

**Concurrent Parser Execution Model**

Multiple parsers can share the same preamble pattern, and the `Decoder` launches separate goroutines for each parser associated with a found preamble. Parsers like `r900.Parser` may also access the raw `Decoder.Signal` for specialized signal processing like matched filtering.

Sources: [protocol/decode.go:178-196](), [r900/r900.go:160-248](), [protocol/parse.go:72-76]()

---

# Page: Parser Framework

# Parser Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crc/crc.go](crc/crc.go)
- [crc/crc_test.go](crc/crc_test.go)
- [protocol/decode.go](protocol/decode.go)
- [protocol/parse.go](protocol/parse.go)

</details>



This page explains rtlamr's plugin-based parser system that enables support for multiple smart meter protocols. The framework provides a common interface for protocol parsers and a registration mechanism that allows new protocols to be added without modifying core system code.

For information about specific protocol implementations, see [Standard Protocols (SCM and IDM)]() and [Neptune R900 Protocols]().

## Parser Registration System

The parser framework uses Go's `init()` function mechanism to implement a plugin architecture. Each protocol parser package registers itself during package initialization, creating a decoupled system where the core decoder doesn't need to know about specific parser implementations.

### Registration Flow

The registration process follows this sequence:

```mermaid
sequenceDiagram
    participant P as "Parser Package"
    participant R as "protocol.RegisterParser"
    participant M as "parsers map"
    participant Main as "main.NewReceiver"
    participant NP as "protocol.NewParser"
    
    P->>R: "RegisterParser(name, NewParserFunc)"
    R->>M: "Store parser factory function"
    Main->>NP: "NewParser(name, symbolLength)"
    NP->>M: "Lookup parser factory"
    M->>NP: "Return NewParserFunc"
    NP->>P: "Call factory function"
    P->>NP: "Return Parser instance"
```

**Parser Registration Architecture**

Each parser package implements the registration pattern using an `init()` function, which calls `RegisterParser` with a unique name and a factory function of type `NewParserFunc`.

Sources: [protocol/parse.go:18-39](), [protocol/parse.go:21-21]()

### Registration Implementation

The `protocol.RegisterParser` function maintains a thread-safe registry of parser factory functions using a `sync.Mutex` and a global map.

```mermaid
graph TD
    subgraph "Parser Registration"
        INIT1["idm.init()"] --> REG["protocol.RegisterParser"]
        INIT2["scm.init()"] --> REG
        INIT3["netidm.init()"] --> REG
        INIT4["r900.init()"] --> REG
        INIT5["scmplus.init()"] --> REG
        INIT6["r900bcd.init()"] --> REG
    end
    
    subgraph "Registry Storage"
        REG --> MUTEX["parserMutex.Lock()"]
        MUTEX --> MAP["parsers map[string]NewParserFunc"]
    end
    
    subgraph "Parser Instantiation"
        MAIN["main.NewReceiver()"] --> NEWP["protocol.NewParser()"]
        NEWP --> MAP
        MAP --> FACTORY["NewParserFunc(symbolLength)"]
        FACTORY --> INSTANCE["Parser Instance"]
    end
```

**Parser Registration and Instantiation Flow**

The `NewParser` function performs a lookup in the `parsers` map and executes the factory function to return a `Parser` interface.

Sources: [protocol/parse.go:16-19](), [protocol/parse.go:42-51]()

## Parser Interface Design

The parser framework defines two primary interfaces that all protocol implementations must satisfy: `Parser` for protocol-specific decoding logic and `Message` for decoded message representation.

### Core Interfaces

```mermaid
classDiagram
    class Parser {
        <<interface>>
        +Parse([]Data, chan Message, *sync.WaitGroup)
        +SetDecoder(*Decoder)
        +Cfg() PacketConfig
    }
    
    class Message {
        <<interface>>
        +MsgType() string
        +MeterID() uint32
        +MeterType() uint8
        +Checksum() []byte
        +Record() []string
    }
    
    class PacketConfig {
        +Protocol string
        +Preamble string
        +DataRate int
        +ChipLength int
        +PreambleSymbols int
        +PacketSymbols int
        +CenterFreq uint32
    }
    
    class Data {
        +Idx int
        +Bits string
        +Bytes []byte
    }
    
    Parser --> PacketConfig : "returns"
    Parser --> Data : "processes"
    Parser --> Message : "produces"
```

**Parser Interface Architecture**

The `Parser` interface provides three essential methods:
- `Parse()` processes raw packet data and produces messages. It accepts a slice of `Data`, a channel for outputting `Message` objects, and a `WaitGroup` for synchronization.
- `SetDecoder()` provides access to the `Decoder` instance, allowing parsers (like R900) to access internal signal data.
- `Cfg()` returns a `PacketConfig` struct containing protocol-specific radio parameters.

Sources: [protocol/parse.go:72-76](), [protocol/parse.go:78-84](), [protocol/decode.go:27-42](), [protocol/parse.go:55-59]()

### Data Representation

Raw bitstreams are encapsulated in the `Data` struct. The `NewData` constructor generates both a byte slice and a string representation of bits for easier parsing.

Sources: [protocol/parse.go:55-69]()

## Message Processing Pipeline

```mermaid
graph LR
    subgraph "Input Processing"
        BYTES["[]byte Raw Packets"] --> DATA["protocol.Data"]
        DATA --> BITS["Bits string"]
        DATA --> BIDX["Bytes []byte"]
    end
    
    subgraph "Parser Processing"
        DATA --> PARSE["Parser.Parse()"]
        PARSE --> CRC["Checksum Validation"]
        CRC --> FIELDS["Field Extraction"]
        FIELDS --> DEDUP["Deduplication Check"]
    end
    
    subgraph "Message Creation"
        DEDUP --> MSG["Message Instance"]
        MSG --> MSGTYPE["MsgType()"]
        MSG --> METERID["MeterID()"]
        MSG --> METERTYPE["MeterType()"]
        MSG --> CHECKSUM["Checksum()"]
    end
    
    subgraph "Output Channel"
        MSG --> MSGCH["chan Message"]
    end
```

**Message Processing Flow**

Each parser transforms raw packet data through validation and field extraction. The `Message` interface includes `csv.Recorder` compatibility, allowing messages to be serialized to CSV via the `Record()` method.

Sources: [protocol/parse.go:78-84](), [protocol/parse.go:123-129]()

## Decoder Integration and Concurrency

The `Decoder` manages the lifecycle of parsers and coordinates their execution when a signal match is found.

### Protocol Registration in Decoder

When a parser is registered with a `Decoder` via `RegisterProtocol`, the decoder updates its internal `PacketConfig` to the maximum requirements of all registered protocols (e.g., highest data rate or chip length). It also maps preambles to the parsers that handle them.

Sources: [protocol/decode.go:100-128]()

### Concurrent Parser Execution

The `Decode` method performs preamble searching and then launches parsers concurrently in goroutines.

```mermaid
sequenceDiagram
    participant D as "Decoder"
    participant WG as "sync.WaitGroup"
    participant P1 as "Parser 1"
    participant P2 as "Parser 2"
    participant MC as "Message Channel"
    
    D->>WG: "Add(len(parsers))"
    D->>P1: "go Parse(pkts, msgCh, wg)"
    D->>P2: "go Parse(pkts, msgCh, wg)"
    
    par Concurrent Processing
        P1->>P1: "Process packets"
        P1->>MC: "Send messages"
        P1->>WG: "Done()"
    and
        P2->>P2: "Process packets"
        P2->>MC: "Send messages"
        P2->>WG: "Done()"
    end
    
    D->>WG: "Wait()"
    D->>MC: "close(msgCh)"
```

**Concurrent Parser Execution Flow**

The decoder uses a `sync.WaitGroup` to ensure all parsers finish processing the current sample block before the message channel is closed.

Sources: [protocol/decode.go:174-197]()

## Utility Components

### Filtering Framework
The framework includes a `FilterChain` and `MessageFilter` interface for post-parsing message validation and filtering.

Sources: [protocol/parse.go:133-155]()

### Logging and Persistence
`LogMessage` wraps a `Message` with metadata like `Time`, `Offset`, and `Length`, which is useful for logging messages relative to their position in a sample file.

Sources: [protocol/parse.go:105-112]()

### Checksum Utilities
The `crc` package provides common CRC implementations (IBM, BCH, CCITT) used by various parsers to validate message integrity.

Sources: [crc/crc.go:5-12](), [crc/crc.go:28-30]()

---

# Page: Standard Protocols (SCM and IDM)

# Standard Protocols (SCM and IDM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [idm/idm.go](idm/idm.go)
- [netidm/netidm.go](netidm/netidm.go)
- [scm/scm.go](scm/scm.go)
- [scmplus/scmplus.go](scmplus/scmplus.go)

</details>



This page covers the standard smart meter protocols supported by rtlamr: SCM (Standard Consumption Message), SCM+ (Enhanced Standard Consumption Message), IDM (Interval Data Message), and NetIDM (Net Meter Interval Data Message). These protocols represent the most commonly encountered message formats from utility meters operating in the 900MHz ISM band.

For implementation details of the parser registration system and common interfaces, see [Parser Framework](#4.1). For Neptune-specific R900 protocols, see [Neptune R900 Protocols](#4.3).

## Protocol Overview

The standard protocols share common characteristics but differ in complexity and data richness. All four operate at the same RF parameters but use different packet structures and checksums.

**Standard Protocol Characteristics**

```mermaid
graph TB
    subgraph "RF Parameters (Common)"
        FREQ["CenterFreq: 912600155 Hz"]
        RATE["DataRate: 32768 bps"]
        BAND["900MHz ISM Band"]
    end
    
    subgraph "SCM Parser"
        SCMP["scm.Parser"]
        SCMCFG["PacketSymbols: 96<br/>PreambleSymbols: 21<br/>CRC: BCH"]
        SCMMSG["scm.SCM Message<br/>Basic consumption data"]
    end
    
    subgraph "SCM+ Parser"
        SCMPP["scmplus.Parser"]
        SCMPCFG["PacketSymbols: 128<br/>PreambleSymbols: 16<br/>CRC: CCITT"]
        SCMPMSG["scmplus.SCM Message<br/>Enhanced consumption data"]
    end
    
    subgraph "IDM Parsers"
        IDMP["idm.Parser / netidm.Parser"]
        IDMCFG["PacketSymbols: 736<br/>PreambleSymbols: 32<br/>CRC: CCITT"]
        IDMMSG["idm.IDM / netidm.NetIDM<br/>Interval consumption data"]
    end
    
    FREQ -.-> SCMP
    FREQ -.-> SCMPP
    FREQ -.-> IDMP
    
    RATE -.-> SCMP
    RATE -.-> SCMPP
    RATE -.-> IDMP
    
    SCMP --> SCMCFG
    SCMCFG --> SCMMSG
    
    SCMPP --> SCMPCFG
    SCMPCFG --> SCMPMSG
    
    IDMP --> IDMCFG
    IDMCFG --> IDMMSG
```

Sources: [scm/scm.go:42-52](), [scmplus/scmplus.go:46-59](), [idm/idm.go:46-59](), [netidm/netidm.go:60-68]()

## SCM (Standard Consumption Message)

The SCM protocol provides basic consumption readings from utility meters. It uses a compact 96-symbol packet format with BCH error correction.

**SCM Parser Implementation**

The `scm.Parser` registers itself during package initialization [scm/scm.go:29-31]() and implements the standard parser interface.

```mermaid
graph TD
    subgraph "Registration"
        INIT["scm.init()"]
        REG["protocol.RegisterParser('scm', NewParser)"]
    end
    
    subgraph "Parser Structure"
        PARSER["scm.Parser"]
        CRC["crc.CRC (BCH)"]
        CFG["protocol.PacketConfig"]
        DATA["protocol.Data"]
    end
    
    subgraph "Packet Configuration"
        PREAMBLE["Preamble: '111110010101001100000'"]
        SYMBOLS["PacketSymbols: 96"]
        PRESYMS["PreambleSymbols: 21"]
    end
    
    subgraph "Message Fields"
        ID["ID: uint32 (Meter ID)"]
        TYPE["Type: uint8 (ERT Type)"]
        TAMPERP["TamperPhy: uint8"]
        TAMPERE["TamperEnc: uint8"]
        CONSUMPTION["Consumption: uint32"]
        CHECKSUM["ChecksumVal: uint16"]
    end
    
    INIT --> REG
    PARSER --> CRC
    PARSER --> CFG
    PARSER --> DATA
    
    CFG --> PREAMBLE
    CFG --> SYMBOLS
    CFG --> PRESYMS
    
    PARSER --> ID
    PARSER --> TYPE
    PARSER --> TAMPERP
    PARSER --> TAMPERE
    PARSER --> CONSUMPTION
    PARSER --> CHECKSUM
```

Sources: [scm/scm.go:29-31](), [scm/scm.go:39-52](), [scm/scm.go:94-101]()

**SCM Message Parsing**

The `scm.NewSCM` function extracts fields from bit positions within the 96-symbol packet:

| Field | Bit Range | Description |
|-------|-----------|-------------|
| ERT ID | 21:23 + 56:80 | Meter identifier (26 bits total) |
| ERT Type | 26:30 | Meter type classification (4 bits) |
| Tamper Phy | 24:26 | Physical tamper detection (2 bits) |
| Tamper Enc | 30:32 | Encryption tamper detection (2 bits) |
| Consumption | 32:56 | Current consumption reading (24 bits) |
| Checksum | 80:96 | BCH error correction code (16 bits) |

Sources: [scm/scm.go:103-119]()

## SCM+ (Enhanced Standard Consumption Message)

SCM+ provides an enhanced version of the SCM protocol with improved structure and additional fields. It uses a binary-packed format rather than bit-field extraction.

**SCM+ Parser Structure**

```mermaid
graph TD
    subgraph "SCM+ Configuration"
        PREAMBLE["Preamble: '0001011010100011'"]
        SYMBOLS["PacketSymbols: 128 (16 bytes)"]
        PRESYMS["PreambleSymbols: 16"]
        CRC["CRC: CCITT"]
    end
    
    subgraph "Message Structure"
        FRAME["FrameSync: uint16"]
        PROTOID["ProtocolID: uint8 (0x1E)"]
        EPTYPE["EndpointType: uint8"]
        EPID["EndpointID: uint32"]
        CONSUMPTION["Consumption: uint32"]
        TAMPER["Tamper: uint16"]
        PACKETCRC["PacketCRC: uint16"]
    end
    
    subgraph "Binary Parsing"
        BYTES["16-byte packet"]
        READER["bytes.NewReader"]
        BINREAD["binary.Read BigEndian"]
        STRUCT["scmplus.SCM struct"]
    end
    
    PREAMBLE --> BYTES
    SYMBOLS --> BYTES
    BYTES --> READER
    READER --> BINREAD
    BINREAD --> STRUCT
    
    STRUCT --> FRAME
    STRUCT --> PROTOID
    STRUCT --> EPTYPE
    STRUCT --> EPID
    STRUCT --> CONSUMPTION
    STRUCT --> TAMPER
    STRUCT --> PACKETCRC
```

Sources: [scmplus/scmplus.go:46-59](), [scmplus/scmplus.go:95-109]()

**SCM+ Validation**

The SCM+ parser performs two key validations in `Parse`:
- `EndpointID` must not be zero [scmplus/scmplus.go:84]()
- `ProtocolID` must equal `0x1E` [scmplus/scmplus.go:84]()

## IDM and NetIDM (Interval Data Message)

IDM is the most complex standard protocol, providing detailed interval consumption data over time. It uses a 92-byte packet with dual CRC validation. NetIDM is a variant specifically for net meters (e.g., solar installations) that tracks generation and net consumption.

**IDM and NetIDM Packet Structure**

```mermaid
graph TD
    subgraph "IDM/NetIDM Packet Layout (92 bytes)"
        PREAMBLE["Preamble: 4 bytes"]
        HEADER["Header: 9 bytes<br/>Type, Length, Version, ERT Info"]
        DATA_SECTION["Data: 75 bytes<br/>Counters, Consumption, Intervals"]
        CRCS["CRCs: 4 bytes<br/>Serial + Packet checksums"]
    end
    
    subgraph "Dual CRC Validation"
        PACKETCRC["Packet CRC<br/>bytes[4:92]"]
        SERIALCRC["Serial CRC<br/>bytes[9:13] + bytes[88:90]"]
        VALIDATE["Both must validate<br/>for message acceptance"]
    end
    
    PREAMBLE --> HEADER
    HEADER --> DATA_SECTION
    DATA_SECTION --> CRCS
    
    CRCS --> PACKETCRC
    CRCS --> SERIALCRC
    PACKETCRC --> VALIDATE
    SERIALCRC --> VALIDATE
```

Sources: [idm/idm.go:76-87](), [netidm/netidm.go:87-98]()

**Protocol Differences**

While sharing the same packet configuration [idm/idm.go:49-57](), [netidm/netidm.go:60-68](), the message contents differ:

| Feature | IDM (`idm.IDM`) | NetIDM (`netidm.NetIDM`) |
|---------|-----------------|--------------------------|
| Intervals | 47 intervals (9-bit) | 27 intervals (14-bit) |
| Consumption | `LastConsumptionCount` | `LastConsumption`, `LastGeneration`, `LastConsumptionNet` |
| Interval Size | 53 bytes | 38 bytes (approx) |

Sources: [idm/idm.go:114-115](), [idm/idm.go:136-141](), [netidm/netidm.go:124-127](), [netidm/netidm.go:148-154]()

**Interval Processing**

The `NewIDM` and `NewNetIDM` functions extract variable-width bit values from the bitstream:

- **IDM**: 47 intervals × 9 bits each starting at bit offset 264 [idm/idm.go:136-141]().
- **NetIDM**: 27 intervals × 14 bits each starting at byte offset 38 (bit offset 304) [netidm/netidm.go:148-154]().

## Protocol Comparison

| Protocol | Packet Size | Preamble | CRC Type | Key Data |
|----------|-------------|----------|----------|----------|
| SCM | 96 symbols | 21 symbols | BCH | Basic consumption |
| SCM+ | 128 symbols | 16 symbols | CCITT | Enhanced consumption |
| IDM | 736 symbols | 32 symbols | CCITT | Interval history (47 × 9-bit) |
| NetIDM | 736 symbols | 32 symbols | CCITT | Generation/Net history (27 × 14-bit) |

**Parsing Flow Comparison**

```mermaid
graph TD
    subgraph "Common Parse Flow"
        PKTS["[]protocol.Data packets"]
        DEDUP["Deduplication check"]
        CRC["CRC validation"]
        CONSTRUCT["Message construction"]
        VALIDATE["Business logic validation"]
        SEND["Send to msgCh"]
    end
    
    subgraph "SCM Specifics"
        SCMCRC["BCH checksum"]
        SCMID["ID != 0 check"]
    end
    
    subgraph "SCM+ Specifics"
        SCMPCRC["CCITT residue check"]
        SCMPID["EndpointID != 0 && ProtocolID == 0x1E"]
    end
    
    subgraph "IDM/NetIDM Specifics"
        IDMCRC1["Packet CRC check"]
        IDMCRC2["Serial CRC check"]
        IDMSERIAL["ERTSerialNumber != 0"]
    end
    
    PKTS --> DEDUP
    DEDUP --> CRC
    CRC --> CONSTRUCT
    CONSTRUCT --> VALIDATE
    VALIDATE --> SEND
    
    CRC -.-> SCMCRC
    CRC -.-> SCMPCRC
    CRC -.-> IDMCRC1
    IDMCRC1 -.-> IDMCRC2
    
    VALIDATE -.-> SCMID
    VALIDATE -.-> SCMPID
    VALIDATE -.-> IDMSERIAL
```

Sources: [scm/scm.go:61-91](), [scmplus/scmplus.go:62-92](), [idm/idm.go:62-98](), [netidm/netidm.go:73-111]()

## Integration with Parser Framework

All standard protocols follow the same registration pattern established by the parser framework:

```mermaid
graph TB
    subgraph "Parser Registration"
        SCMINIT["scm.init()"]
        SCMPINIT["scmplus.init()"]
        IDMINIT["idm.init()"]
        NETINIT["netidm.init()"]
        REGISTER["protocol.RegisterParser()"]
        PMAP["parsers map[string]NewParserFunc"]
    end
    
    subgraph "Runtime Instantiation"
        NEWPARSER["protocol.NewParser(name)"]
        FACTORY["NewParser(chipLength)"]
        INSTANCE["Parser instance"]
    end
    
    SCMINIT --> REGISTER
    SCMPINIT --> REGISTER  
    IDMINIT --> REGISTER
    NETINIT --> REGISTER
    REGISTER --> PMAP
    
    PMAP --> NEWPARSER
    NEWPARSER --> FACTORY
    FACTORY --> INSTANCE
```

Sources: [scm/scm.go:29-31](), [scmplus/scmplus.go:30-32](), [idm/idm.go:30-32](), [netidm/netidm.go:30-32]()

---

# Page: Neptune R900 Protocols

# Neptune R900 Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [r900/gf/gf.go](r900/gf/gf.go)
- [r900/r900.go](r900/r900.go)
- [r900bcd/r900bcd.go](r900bcd/r900bcd.go)

</details>



This document covers the R900 and R900BCD protocol parsers that decode transmissions from Neptune water meters operating in the 900MHz ISM band. These parsers implement sophisticated signal processing techniques including matched filtering, symbol quantization, and Reed-Solomon error correction to reliably decode water meter consumption data.

For information about the broader protocol parser framework, see [Parser Framework](#4.1). For other smart meter protocols like SCM and IDM, see [Standard Protocols (SCM and IDM)](#4.2).

## Protocol Overview

The R900 protocol family consists of two closely related parsers designed for Neptune water meters:

| Parser | Protocol ID | Purpose | Center Frequency | Data Rate |
|--------|-------------|---------|------------------|-----------|
| `r900` | `r900` | Standard Neptune meter protocol | 912.38 MHz | 32.768 kbps |
| `r900bcd` | `r900bcd` | BCD-encoded consumption variant | 912.38 MHz | 32.768 kbps |

Both parsers decode 116-symbol packets containing meter identification, consumption readings, and leak detection data. The R900BCD variant post-processes consumption values to convert from Binary Coded Decimal format to standard integers.

**Sources:** [r900/r900.go:57-65](), [r900bcd/r900bcd.go:27-29](), [r900bcd/r900bcd.go:35-37]()

## R900 Parser Architecture

The R900 parser implements a complex signal processing pipeline using advanced mathematical techniques for reliable data extraction from noisy RF environments.

```mermaid
graph TD
    subgraph "R900Parser[Parser Structure]"
        PConfig["protocol.PacketConfig<br/>r900.Parser.cfg"]
        Decoder["protocol.Decoder<br/>r900.Parser.Decoder"]
        GField["gf.Field<br/>r900.Parser.field"]
        Buffers["Signal Buffers<br/>r900.Parser.signal, r900.Parser.csum, r900.Parser.quantized"]
    end
    
    subgraph "SignalFlow[Signal Processing Flow]"
        RawSig["Raw RF Signal<br/>p.Decoder.Signal"]
        Filter["r900.Parser.filter()<br/>Matched Filtering"]
        Parse["r900.Parser.Parse()<br/>Message Extraction"]
    end
    
    subgraph "ErrorCorrection[Error Correction]"
        RSBuf["r900.Parser.rsBuf[31]byte<br/>Reed-Solomon Buffer"]
        Syndrome["gf.Field.Syndrome()<br/>Error Detection"]
    end
    
    PConfig --> Decoder
    Decoder --> GField
    GField --> Buffers
    
    RawSig --> Filter
    Filter --> Parse
    
    Parse --> RSBuf
    RSBuf --> Syndrome
```

**Sources:** [r900/r900.go:41-52](), [r900/r900.go:57-69](), [r900/r900.go:160-172](), [r900/r900.go:217-217]()

## Signal Processing Pipeline

The R900 parser uses a sophisticated multi-stage signal processing approach to extract digital symbols from analog RF transmissions.

### Matched Filtering

The `filter()` method implements matched filtering using cumulative sum optimization to detect three base symbol patterns and their bitwise inversions. To avoid redundant calculations, it first computes the cumulative sum of the signal in `p.csum` [r900/r900.go:92-100]().

```mermaid
flowchart TD
    subgraph "Filtering[Matched Filtering Process]"
        Signal["p.signal[]<br/>Input Samples"]
        CSum["p.csum[]<br/>Cumulative Sum"]
        Conv["Convolution Calculation<br/>Algebraic Simplification"]
        Output["p.quantized[]<br/>Symbol Decision"]
    end
    
    subgraph "SymbolMapping[Symbol Kernel Types]"
        S1100["a0: 1100"]
        S1010["a1: 1010"]
        S1001["a2: 1001"]
    end
    
    Signal --> CSum
    CSum --> Conv
    S1100 --> Conv
    S1010 --> Conv
    S1001 --> Conv
    Conv --> Output
```

### Quantization Process

The `filter()` function performs quantization in the same loop as the convolution. It determines the most likely symbol at each sample position by finding the maximum absolute correlation value among the three base kernels [r900/r900.go:132-149]().

| Step | Operation | Result |
|------|-----------|--------|
| 1 | Calculate `abs(a0)`, `abs(a1)`, `abs(a2)` | Magnitude comparison of kernels |
| 2 | Find `argmax` (0, 1, or 2) | Identifies base kernel with highest correlation |
| 3 | Check sign of `[a0, a1, a2][argmax]` | If positive, add 3 to `argmax` for inverted symbol |
| 4 | Store in `p.quantized[idx]` | Resulting symbol index is in range 0-5 |

**Sources:** [r900/r900.go:121-149]()

## Message Format and Decoding

R900 messages contain payload symbols that are converted into a bitstream and mapped to specific fields.

```mermaid
block-beta
    columns 8
    
    block:BitLayout:8
        ID32["ID (32 bits)<br/>Meter Identifier"]
        U18["Unkn1 (8 bits)<br/>Meter Type"]
        NU6["NoUse (6 bits)<br/>No-Use Days"]
        BF2["BackFlow (2 bits)<br/>Backflow Status"]
    end
    
    block:BitLayout2:8
        CONS24["Consumption (24 bits)<br/>Usage Reading"]
        U32["Unkn3 (2 bits)<br/>Reserved"]
        LEAK4["Leak (4 bits)<br/>Leak Day Bins"]
        LN2["LeakNow (2 bits)<br/>Current Leak Status"]
    end
```

### Field Descriptions

| Field | Bits | Type | Description |
|-------|------|------|-------------|
| `ID` | 32 | `uint32` | Unique meter identifier [r900/r900.go:251]() |
| `Unkn1` | 8 | `uint8` | Unknown field 1 (often Meter Type) [r900/r900.go:252]() |
| `NoUse` | 6 | `uint8` | Day bins of no use [r900/r900.go:253]() |
| `BackFlow` | 2 | `uint8` | Backflow past 35d hi/lo [r900/r900.go:254]() |
| `Consumption` | 24 | `uint32` | 24-bit consumption reading [r900/r900.go:255]() |
| `Unkn3` | 2 | `uint8` | Unknown field 3 [r900/r900.go:256]() |
| `Leak` | 4 | `uint8` | Day bins of leak detection [r900/r900.go:257]() |
| `LeakNow` | 2 | `uint8` | Leak past 24h hi/lo [r900/r900.go:258]() |

**Sources:** [r900/r900.go:223-231](), [r900/r900.go:250-260]()

## Reed-Solomon Error Correction

The R900 parser uses a Galois Field of order 32 (polynomial 37, generator 2) to perform error detection via syndrome calculation [r900/r900.go:68]().

The `Parse()` function prepares a 31-byte buffer `p.rsBuf` by copying the first 16 decoded symbols to the start and the remaining 5 symbols to the end (indices 26-30) [r900/r900.go:215-216](). It then calls `p.field.Syndrome()` with a parity symbol count of 5 and an offset of 29 [r900/r900.go:217](). If the resulting syndromes are not all zeros, the packet is discarded [r900/r900.go:219-221]().

**Sources:** [r900/r900.go:68-68](), [r900/r900.go:215-221](), [r900/gf/gf.go:152-172]()

## R900BCD Variant

The `r900bcd` parser is a wrapper around the standard `r900` parser. It intercepts the decoded messages and converts the consumption field from Binary Coded Decimal (BCD) to a standard integer.

```mermaid
sequenceDiagram
    participant P as "r900bcd.Parser"
    participant RP as "r900.Parser"
    participant LC as "localMsgCh"
    participant OC as "msgCh"
    
    P->>RP: Parse(pkts, localMsgCh, localWg)
    RP-->>LC: Send R900 Message
    LC->>P: Receive R900 Message
    Note over P: Convert Consumption:<br/>Hex String -> Decimal Int
    P->>OC: Send R900BCD Message
```

### BCD Conversion Logic
The conversion logic treats the 24-bit consumption integer as if it were a hex-encoded BCD value:
1. Format the consumption as a hexadecimal string [r900bcd/r900bcd.go:63]().
2. Parse that string as a base-10 integer [r900bcd/r900bcd.go:64]().

**Sources:** [r900bcd/r900bcd.go:31-37](), [r900bcd/r900bcd.go:48-70]()

## Protocol Registration and Integration

The R900 parsers are registered with the central protocol system during package initialization.

```mermaid
graph LR
    subgraph "Registry[Parser Registration]"
        R900Init["r900.init()"]
        BCDInit["r900bcd.init()"]
        RegFunc["protocol.RegisterParser()"]
    end
    
    R900Init -->|"r900"| RegFunc
    BCDInit -->|"r900bcd"| RegFunc
```

Both parsers implement the `protocol.Parser` interface, allowing them to be used interchangeably by the receiver logic depending on the user's configuration.

**Sources:** [r900/r900.go:33-35](), [r900bcd/r900bcd.go:27-29]()

---

# Page: Meter Database

# Meter Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meters.csv](meters.csv)
- [meters.md](meters.md)

</details>



The meter database serves as rtlamr's compatibility reference for smart utility meters that transmit via Encoder Receiver Transmitter (ERT) protocols. This database contains detailed specifications for hundreds of meter models from various manufacturers, including their ERT types, operating frequencies, and utility classifications. The database enables users to verify meter compatibility before attempting to receive transmissions and helps configure rtlamr for optimal signal reception.

For detailed information about specific supported meters, see [Supported Meters](#5.1). For technical details about ERT type classifications, see [ERT Type Reference](#5.2).

## Database Structure

The meter database is implemented as a CSV file located at [meters.csv:1-68]() with the following schema:

| Column | Purpose | Example |
|--------|---------|---------|
| URL | FCC filing reference | `https://fcc.io/EO945ES-1` |
| Manufacturer | Meter manufacturer | `Itron`, `Landis+Gyr` |
| Model Name | Specific meter model | `45ES-1`, `AirPoint Focus` |
| Commodity | Utility type | `Electric`, `Gas`, `Water` |
| ERT Type | Protocol classification | `4`, `5`, `7`, `8`, `12` |
| Lower (MHz) | Minimum frequency | `910` |
| Upper (MHz) | Maximum frequency | `920` |

## Meter Database Integration Architecture

This diagram illustrates how data defined in `meters.csv` and `meters.md` maps to rtlamr's internal configuration and protocol selection logic.

```mermaid
graph TB
    subgraph "Database Files"
        CSV["meters.csv"]
        MD["meters.md"]
    end
    
    subgraph "ERT Type Classifications"
        E_TYPES["Electric: 04, 05, 07, 08, 12<br/>Gas: 00, 01, 02, 09, 12<br/>Water: 03, 11, 13"]
    end
    
    subgraph "Frequency Bands"
        ISM["900MHz ISM Band<br/>902-928 MHz"]
        RANGES["Meter-Specific Ranges<br/>910-920 MHz typical"]
    end
    
    subgraph "rtlamr Configuration Space"
        CONFIG["Receiver Configuration<br/>-msgtype flag validation"]
        PARSER_SEL["Protocol Decoder Selection<br/>SCM, SCM+, IDM, R900"]
        FREQ_CONFIG["RTL-SDR Tuning<br/>-centerfreq flag"]
    end
    
    CSV --> E_TYPES
    CSV --> RANGES
    MD --> E_TYPES
    
    E_TYPES --> PARSER_SEL
    RANGES --> FREQ_CONFIG
    
    CONFIG -.-> PARSER_SEL
    CONFIG -.-> FREQ_CONFIG
    
    PARSER_SEL --> CONFIG
    FREQ_CONFIG --> CONFIG
```

**Sources:** [meters.csv:1-68](), [meters.md:5-7]()

## ERT Type Distribution

The database categorizes meters by their ERT (Encoder Receiver Transmitter) type, which determines the protocol and message format used for transmission. The mapping of commodities to ERT types is documented in [meters.md:5-7]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        ELEC["Electric Meters"]
        GAS["Gas Meters"] 
        WATER["Water Meters"]
    end
    
    subgraph "Code Entity Space (ERT Types)"
        E_ERT["Types: 04, 05, 07, 08, 12"]
        G_ERT["Types: 00, 01, 02, 09, 12"]
        W_ERT["Types: 03, 11, 13"]
    end
    
    subgraph "rtlamr Protocol Decoders"
        SCM["SCM Parser<br/>(Standard Consumption)"]
        SCMP["SCM+ Parser<br/>(Enhanced)"]
        IDM["IDM Parser<br/>(Interval Data)"]
        R900["R900 Parser<br/>(Neptune)"]
    end
    
    ELEC --> E_ERT
    GAS --> G_ERT
    WATER --> W_ERT
    
    E_ERT --> SCM
    G_ERT --> SCM
    W_ERT --> SCM
    
    E_ERT --> SCMP
    G_ERT --> IDM
    W_ERT --> R900
```

**Sources:** [meters.md:5-7](), [meters.csv:1-68]()

## Manufacturer Distribution

The database includes comprehensive coverage of major smart meter manufacturers, with Itron representing the largest portion of the catalog [meters.csv:2-58]().

| Manufacturer | Electric Models | Gas Models | Water Models | Total Models |
|--------------|----------------|------------|--------------|--------------|
| Itron | 37 | 9 | 8 | 54 |
| Landis+Gyr | 7 | 0 | 0 | 7 |
| Schlumberger | 2 | 0 | 0 | 2 |
| Sensus | 0 | 1 | 0 | 1 |

**Key Manufacturers:**
- **Itron**: Dominant manufacturer with models across all utility types [meters.csv:2-58]().
- **Landis+Gyr**: Specialized in electric meters with AirPoint series [meters.csv:59-65]().
- **Schlumberger**: Includes CENTRON OOK RF and AMR R300 models [meters.csv:66-68]().
- **Sensus**: Represented by the R-275 gas meter [meters.csv:67]().

## Frequency Band Analysis

Most meters operate within the 900 MHz ISM band, with specific frequency ranges varying by model. Frequency data is captured in the `Lower (MHz)` and `Upper (MHz)` columns of [meters.csv:1]().

```mermaid
graph TD
    subgraph "ISM Band Coverage"
        BAND["902-928 MHz<br/>ISM Band"]
    end
    
    subgraph "Common Frequency Ranges"
        R1["910-920 MHz<br/>Most common range"]
        R2["902.2-927.8 MHz<br/>Wide band models"]
        R3["913.672-916.138 MHz<br/>Narrow band models"]
        R4["Single frequency<br/>917.58 MHz"]
    end
    
    subgraph "Example Models in meters.csv"
        M1["Itron 45ES-1<br/>(Line 9)"]
        M2["Itron AMI4<br/>(Line 21)"]
        M3["Landis+Gyr AirPoint Focus<br/>(Line 60)"]
        M4["Schlumberger CENTRON<br/>(Line 66)"]
    end
    
    BAND --> R1
    BAND --> R2
    BAND --> R3
    BAND --> R4
    
    R1 --> M1
    R2 --> M2
    R3 --> M3
    R4 --> M4
```

**Sources:** [meters.csv:9-68]()

## Database Usage Patterns

The meter database serves multiple purposes within the rtlamr ecosystem:

### Compatibility Verification
Users can verify their meter model compatibility before configuring rtlamr by searching [meters.csv]() for their specific manufacturer and model combination.

### Protocol Selection
The ERT type field guides users in selecting appropriate message type filters (`-msgtype` flag) when running rtlamr. For details on how these types map to protocols, see [ERT Type Reference](#5.2).

### Frequency Configuration  
The frequency range data helps optimize RTL-SDR tuning parameters for specific meter models, though most users can rely on the default 900 MHz ISM band settings.

### Regulatory Compliance
FCC ID links in the `URL` column provide access to official regulatory filings and technical specifications for each meter model [meters.csv:9-13]().

## Database Maintenance

The database is community-maintained with contributions accepted through a structured submission process. Users can submit new meter information or corrections via the Google Form referenced in [meters.md:3]().

**Update Process:**
1. Users submit meter information via web form [meters.md:3]().
2. Submissions are validated against FCC databases.
3. Verified entries are added to the `meters.csv` database [meters.md:9]().
4. Updates are distributed with rtlamr releases.

**Sources:** [meters.md:1-9](), [meters.csv:1-68]()

---

# Page: Supported Meters

# Supported Meters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meters.csv](meters.csv)
- [meters.md](meters.md)

</details>



This document provides a comprehensive catalog of smart meters compatible with `rtlamr`, organized by manufacturer and utility type. The supported meter database defines which meters can be decoded by `rtlamr`'s protocol parsers and includes technical specifications for each meter model.

For information about ERT type classifications and protocol compatibility, see [ERT Type Reference](#5.2). For details on how meter data is processed by protocol parsers, see [Protocol Parsers](#4).

## Meter Database Structure

The `rtlamr` system maintains a comprehensive database of supported meters in CSV format. This database serves as the authoritative source for meter compatibility information and regulatory compliance data.

```mermaid
graph TB
    subgraph "Meter Database Schema"
        CSV["meters.csv"]
        FIELDS["Database Fields"]
        
        FIELDS --> URL["URL<br/>FCC Regulatory Links"]
        FIELDS --> MFG["Manufacturer<br/>Meter Producer"]
        FIELDS --> MODEL["Model Name<br/>Specific Model"]
        FIELDS --> COMMODITY["Commodity<br/>Electric/Gas/Water"]
        FIELDS --> ERT["ERT Type<br/>Protocol Classification"]
        FIELDS --> FREQ_LOW["Lower MHz<br/>Frequency Band"]
        FIELDS --> FREQ_HIGH["Upper MHz<br/>Frequency Band"]
    end
    
    subgraph "System Integration"
        RECV["main.Receiver"]
        PARSERS["Protocol Parsers"]
        FILTER["Filtering System"]
    end
    
    CSV --> RECV
    RECV --> PARSERS
    RECV --> FILTER
    
    ERT --> PARSERS
    COMMODITY --> FILTER
    FREQ_LOW --> RECV
    FREQ_HIGH --> RECV
```

The meter database contains the following fields:

| Field | Description | Purpose |
|-------|-------------|---------|
| URL | FCC regulatory documentation link | Compliance verification |
| Manufacturer | Meter manufacturer name | Organization and support |
| Model Name | Specific meter model identifier | Precise compatibility |
| Commodity | Utility type (Electric/Gas/Water) | Service classification |
| ERT Type | ERT protocol type number(s) | Parser selection |
| Lower (MHz) | Lower frequency bound | RF configuration |
| Upper (MHz) | Upper frequency bound | RF configuration |

**Sources**: [meters.csv:1-68]()

## Supported Manufacturers

The `rtlamr` system supports meters from multiple manufacturers, with Itron being the most extensively supported vendor.

```mermaid
graph TD
    subgraph "Manufacturer Coverage"
        ITRON["Itron<br/>Primary Vendor<br/>~90% of Database"]
        LGY["Landis+Gyr<br/>AirPoint Series<br/>Electric Meters"]
        SCHLUM["Schlumberger<br/>CENTRON/AMR Series<br/>Electric Meters"]
        SENSUS["Sensus<br/>R-275 Series<br/>Gas Meters"]
    end
    
    subgraph "Commodity Distribution"
        ELECTRIC["Electric Meters<br/>Majority Coverage"]
        GAS["Gas Meters<br/>Itron & Sensus"]
        WATER["Water Meters<br/>Itron Models"]
    end
    
    subgraph "ERT Type Support"
        ERT_LOW["ERT 0-5<br/>Standard Types"]
        ERT_MID["ERT 7-13<br/>Enhanced Types"]
    end
    
    ITRON --> ELECTRIC
    ITRON --> GAS
    ITRON --> WATER
    
    LGY --> ELECTRIC
    SCHLUM --> ELECTRIC
    SENSUS --> GAS
    
    ELECTRIC --> ERT_LOW
    ELECTRIC --> ERT_MID
    GAS --> ERT_LOW
    GAS --> ERT_MID
    WATER --> ERT_LOW
    WATER --> ERT_MID
```

### Itron Meters

Itron provides the most comprehensive coverage with models spanning all utility types:

- **Electric Meters**: 40EN, 40ER series, 45EN/ER/ES series, 50-57ESS series, AMI series, C1A/C1SR/C2SOD/C3A series, R300 series. [meters.csv:2-41]()
- **Gas Meters**: 100G series, 100T, 25G, 40G/40GB series. [meters.csv:42-50]()
- **Water Meters**: 100W series, 40W, 50W, 60W series, 80W-i. [meters.csv:51-58]()

### Landis+Gyr Meters

Landis+Gyr focuses on electric meters with their AirPoint product line:
- AirPoint 41 Series, Focus, I-210, iCon. [meters.csv:59-62]()
- HP AirPoint variants. [meters.csv:63-65]()

### Schlumberger & Sensus Meters

- **Schlumberger**: CENTRON OOK RF and AMR R300 series electric meters. [meters.csv:66,68]()
- **Sensus**: R-275 gas meters. [meters.csv:67]()

**Sources**: [meters.csv:2-68]()

## ERT Type Distribution

ERT (Encoder Receiver Transmitter) types determine which protocol parser can decode each meter's transmissions. The following classification represents the primary utility types supported by `rtlamr`:

* **Electric**: 04, 05, 07, 08, 12 [meters.md:5]()
* **Gas**: 00, 01, 02, 09, 12 [meters.md:6]()
* **Water**: 03, 11, 13 [meters.md:7]()

```mermaid
graph LR
    subgraph "ERT Type Classification"
        ERT0["ERT 0<br/>Gas - 1 foot"]
        ERT1["ERT 1<br/>Gas - 2 foot"]
        ERT2["ERT 2<br/>Gas 40G series"]
        ERT3["ERT 3<br/>Water 40W/50W"]
        ERT4["ERT 4<br/>Electric AMI/C1A/R300"]
        ERT5["ERT 5<br/>Electric 40ER/R300/AirPoint"]
        ERT7["ERT 7<br/>Electric 45EN/51ESS/56ESS"]
        ERT8["ERT 8<br/>Electric 50ESS/53ESS/R300"]
        ERT9["ERT 9<br/>Gas 100T"]
        ERT11["ERT 11<br/>Water 100W series"]
        ERT12["ERT 12<br/>Gas 100G/CENTRON"]
        ERT13["ERT 13<br/>Water 60W/80W"]
    end
    
    subgraph "Protocol Mapping"
        SCM_PARSER["SCM Parser<br/>Standard Messages"]
        SCMP_PARSER["SCM+ Parser<br/>Enhanced Messages"]
        IDM_PARSER["IDM Parser<br/>Interval Data"]
    end
    
    ERT0 --> SCM_PARSER
    ERT1 --> SCM_PARSER
    ERT2 --> SCM_PARSER
    ERT3 --> SCM_PARSER
    ERT4 --> SCM_PARSER
    ERT5 --> SCM_PARSER
    ERT7 --> SCMP_PARSER
    ERT8 --> SCMP_PARSER
    ERT9 --> IDM_PARSER
    ERT11 --> IDM_PARSER
    ERT12 --> IDM_PARSER
    ERT13 --> IDM_PARSER
```

**Sources**: [meters.csv:2-68](), [meters.md:5-7]()

## Frequency Band Coverage

Most supported meters operate within the 900 MHz ISM band, with specific frequency allocations varying by manufacturer and model.

| Frequency Range | Meter Models | Usage |
|-----------------|--------------|-------|
| 902-928 MHz | Itron AMI series, 53ESS, 100G | Wide-band operation |
| 909-922 MHz | Itron C1A-3, C3A-1H, HP AirPoint | Mid-band allocation |
| 910-920 MHz | Itron 45ES-1, 52ESS, C1A-2, 60W | Narrow-band operation |
| 913-916 MHz | Landis+Gyr AirPoint Focus, I-210 | Precision frequency |
| 917.58 MHz | Schlumberger CENTRON OOK RF | Single frequency |

**Sources**: [meters.csv:9-68]()

## Integration with rtlamr System

The meter database serves as a reference for identifying compatible hardware. Users can contribute to this catalog by submitting new meter information or verifying ERT types via the project's submission form.

```mermaid
graph TB
    subgraph "Data Flow"
        MCSV["meters.csv<br/>Reference Data"]
        MDOC["meters.md<br/>Summary Info"]
    end
    
    subgraph "User Configuration"
        CMD["Command Line Flags"]
        MSG_FILTER["-filterid / -filtertype"]
    end
    
    subgraph "Internal Logic"
        RECV["main.Receiver"]
        DECODE["protocol.Decoder"]
    end
    
    MCSV -.->|Reference| CMD
    MDOC -.->|Reference| CMD
    CMD --> RECV
    RECV --> DECODE
    DECODE -->|Output| OUT["Parsed Meter Data"]
```

The data provided in the meter database informs the following `rtlamr` operations:

1. **Parser Selection**: The ERT type identified in the database determines which protocol parser (`scm`, `scm+`, `idm`, `r900`) the user should enable.
2. **RF Tuning**: The frequency bounds listed in the database guide users on where to tune their RTL-SDR hardware.
3. **Filtering**: The meter IDs found on physical labels of these supported models can be used with the `-filterid` flag.

**Sources**: [meters.csv:1-68](), [meters.md:1-10]()

---

# Page: ERT Type Reference

# ERT Type Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meters.csv](meters.csv)
- [meters.md](meters.md)

</details>



This document explains Encoder Receiver Transmitter (ERT) types and their role in smart meter compatibility within rtlamr. ERT types are numeric identifiers that classify smart meters by their communication protocol and utility type, enabling rtlamr to select the appropriate parser for decoding meter transmissions.

For information about the complete catalog of supported meters, see [Supported Meters](#5.1). For details about specific protocol parsers and their implementation, see [Protocol Parsers](#4).

## ERT Type Classification System

ERT types are two-digit numeric codes that categorize smart meters based on their utility type and communication characteristics. The classification system helps rtlamr determine which protocol parser to use when processing meter transmissions.

### Utility Type Mapping

The ERT type system groups meters by their primary utility service:

| Utility Type | ERT Types | Common Protocols |
|--------------|-----------|------------------|
| Electric     | 04, 05, 07, 08, 12 | SCM, SCM+, IDM |
| Gas          | 00, 01, 02, 09, 12 | SCM, SCM+, IDM |
| Water        | 03, 11, 13 | SCM, R900, NetIDM |

**ERT Type to Protocol Parser Mapping**
```mermaid
graph TD
    subgraph "Electric Meters"
        E04["ERT 04<br/>Electric"]
        E05["ERT 05<br/>Electric"]
        E07["ERT 07<br/>Electric"]
        E08["ERT 08<br/>Electric"]
        E12E["ERT 12<br/>Electric"]
    end
    
    subgraph "Gas Meters"
        G00["ERT 00<br/>Gas"]
        G01["ERT 01<br/>Gas"]
        G02["ERT 02<br/>Gas"]
        G09["ERT 09<br/>Gas"]
        G12G["ERT 12<br/>Gas"]
    end
    
    subgraph "Water Meters"
        W03["ERT 03<br/>Water"]
        W11["ERT 11<br/>Water"]
        W13["ERT 13<br/>Water"]
    end
    
    subgraph "Protocol Parsers"
        SCM["SCM Parser<br/>Standard Messages"]
        SCMP["SCM+ Parser<br/>Enhanced Messages"]
        IDM["IDM Parser<br/>Interval Data"]
        R900["R900 Parser<br/>Neptune Meters"]
        NETIDM["NetIDM Parser<br/>Net Meters"]
    end
    
    E04 --> SCM
    E05 --> SCM
    E07 --> SCM
    E08 --> SCM
    E12E --> IDM
    
    G00 --> SCM
    G01 --> SCM
    G02 --> SCM
    G09 --> SCM
    G12G --> IDM
    
    W03 --> SCM
    W11 --> R900
    W13 --> NETIDM
```

Sources: [meters.md:5-7]()

## ERT Type Identification Process

The ERT type identification process involves analyzing meter transmissions to determine the appropriate protocol parser. This process is handled by the protocol decoder system in rtlamr.

### Meter Database Integration

The ERT type system integrates with rtlamr's meter database to provide compatibility information. The `meters.csv` file acts as the primary source of truth for mapping manufacturer models to ERT types.

**ERT Type Resolution Flow**
```mermaid
flowchart TD
    subgraph "Meter Identification"
        METER["Physical Meter<br/>Manufacturer Model"]
        LOOKUP["meters.csv<br/>Database Lookup"]
        ERT["ERT Type<br/>Numeric Code"]
    end
    
    subgraph "Protocol Selection"
        PARSER_REG["protocol.parsers<br/>Registry Map"]
        PARSER_INST["Parser Instance<br/>NewParserFunc"]
        DECODER["protocol.Decoder<br/>Signal Processing"]
    end
    
    subgraph "Message Processing"
        PREAMBLE["Preamble Detection<br/>Bit Pattern Match"]
        PARSE["Parser.Parse()<br/>Message Extraction"]
        MSG["protocol.Message<br/>Decoded Data"]
    end
    
    METER --> LOOKUP
    LOOKUP --> ERT
    ERT --> PARSER_REG
    PARSER_REG --> PARSER_INST
    PARSER_INST --> DECODER
    
    DECODER --> PREAMBLE
    PREAMBLE --> PARSE
    PARSE --> MSG
```

Sources: [meters.csv:1-68](), [meters.md:9]()

## ERT Type Usage in rtlamr

ERT types serve multiple purposes within the rtlamr system architecture:

### Protocol Parser Registration

Each protocol parser in rtlamr handles specific ERT types based on the meter's communication characteristics. For example, ERT type 5 is frequently associated with Itron and Landis+Gyr electric meters using the SCM protocol.

| Parser Type | ERT Types Handled | Common Models |
|-------------|-------------------|---------------|
| SCM         | 00-09             | Itron 40EN, 40ER, 100T, 60W |
| IDM         | 12                | Itron 100G, 100GDLAN |
| R900        | 11                | Itron 100W, 100WP |
| NetIDM      | 13                | Itron 60W, 80W-i |

### Parser Selection Logic

The system uses ERT types to determine which parsers to instantiate during runtime:

**ERT Type to Parser Mapping System**
```mermaid
graph LR
    subgraph "Configuration Input"
        CLI["Command Line<br/>-msgtype flag"]
        DEFAULT["Default Parsers<br/>All Types"]
        FILTER["ERT Type Filter<br/>Specific Types"]
    end
    
    subgraph "Parser Registration"
        INIT["Package init()<br/>Parser Registration"]
        REGISTRY["protocol.parsers<br/>map[string]NewParserFunc"]
        INSTANTIATE["protocol.NewParser<br/>Factory Function"]
    end
    
    subgraph "Runtime Selection"
        RECEIVER["main.Receiver<br/>Orchestrator"]
        DECODER["protocol.Decoder<br/>Message Processing"]
        CONCURRENT["Concurrent Parsing<br/>Multiple ERT Types"]
    end
    
    CLI --> FILTER
    DEFAULT --> REGISTRY
    FILTER --> REGISTRY
    
    INIT --> REGISTRY
    REGISTRY --> INSTANTIATE
    INSTANTIATE --> RECEIVER
    
    RECEIVER --> DECODER
    DECODER --> CONCURRENT
```

Sources: [meters.md:5-7](), [meters.csv:2-13]()

## ERT Type Validation

The ERT type system includes validation mechanisms to ensure compatibility between meters and parsers:

### Compatibility Verification

ERT types are validated against the meter database to ensure accurate protocol selection:

1. **Database Lookup**: Meter model numbers (e.g., Itron 40EN) are cross-referenced with ERT types (e.g., Type 5) in [meters.csv:2-2]().
2. **Frequency Alignment**: Certain ERT types operate within specific frequency ranges. For instance, Itron 45ES-1 (Type 7) operates between 910-920 MHz [meters.csv:9-9]().
3. **Transmission Verification**: Actual meter transmissions are validated against expected ERT type patterns.

### Error Handling

When ERT type validation fails, rtlamr provides diagnostic information:

- **Unknown ERT Type**: Logs warning when encountering unrecognized ERT types.
- **Parser Mismatch**: Alerts when message format doesn't match expected ERT type.
- **Database Inconsistency**: Users are encouraged to submit corrections if they find a meter has a different ERT type than listed in the database [meters.md:1-3]().

## ERT Type Extension

The ERT type system is designed to accommodate new meter types and protocols:

### Adding New ERT Types

To add support for new ERT types:

1. **Update Meter Database**: Add new meter entries with appropriate ERT types to `meters.csv`.
2. **Protocol Parser**: Implement or extend protocol parsers to handle new ERT types.
3. **Parser Registration**: Register new parsers with the protocol system.
4. **Validation**: Update validation logic to recognize new ERT types.

### Backward Compatibility

The ERT type system maintains backward compatibility by:

- Preserving existing ERT type definitions (e.g., Type 04 for Electric R300) [meters.csv:32-32]().
- Maintaining support for legacy meter models.
- Providing migration paths for deprecated ERT types.

Sources: [meters.md:1-10](), [meters.csv:1-68]()

---

# Page: Output and Data Formats

# Output and Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csv/csv.go](csv/csv.go)
- [csv/csv_test.go](csv/csv_test.go)
- [flags.go](flags.go)

</details>



This document covers rtlamr's output system, including how decoded messages are processed through filters and formatted for output in various formats. It explains the encoder interfaces, filtering mechanisms, and configuration options that control message output.

For detailed examples of each output format, see [Output Formats](#6.1). For comprehensive filtering configuration, see [Message Filtering](#6.2).

## Output System Architecture

The output system processes decoded messages through a configurable pipeline of filters before encoding them in the requested format. The system is designed around the `Encoder` interface [flags.go:156-158]() with pluggable filter implementations.

**Output Pipeline Architecture**

```mermaid
graph TD
    subgraph "Message Source"
        RECV["main.Receiver"]
    end
    
    subgraph "Filtering Pipeline"
        UF["UniqueFilter"]
        MID["MeterIDFilter"] 
        MTYPE["MeterTypeFilter"]
    end
    
    subgraph "Encoder Selection"
        ENC["Encoder Interface"]
        PLAIN["PlainEncoder"]
        CSVENC["csv.Encoder"]
        JSONENC["json.Encoder"]
        XMLENC["NewLineEncoder"]
    end
    
    subgraph "Output Destinations"
        STDOUT["os.Stdout"]
        SAMPLE["sampleWriter"]
    end
    
    subgraph "Configuration"
        FLAGS["Command Line Flags"]
        FORMAT["format flag"]
        FILTERS["Filter Flags"]
    end
    
    RECV --> UF
    UF --> MID
    MID --> MTYPE
    MTYPE --> ENC
    
    ENC --> PLAIN
    ENC --> CSVENC
    ENC --> JSONENC
    ENC --> XMLENC
    
    PLAIN --> STDOUT
    CSVENC --> STDOUT
    JSONENC --> STDOUT
    XMLENC --> STDOUT
    
    RECV --> SAMPLE
    
    FLAGS --> FORMAT
    FLAGS --> FILTERS
    
    FORMAT --> ENC
```

Sources: [flags.go:54-56](), [flags.go:141-151](), [flags.go:226-259]()

## Message Flow and Processing

Messages flow from the protocol decoder through the filtering system to the selected encoder. The system supports duplicate suppression and targeted filtering by meter attributes.

**Message Flow Through Output System**

```mermaid
flowchart TD
    subgraph "Input"
        MSG["protocol.Message"]
    end
    
    subgraph "Filter Chain Processing"
        UNIQUE["UniqueFilter.Filter()"]
        METERID["MeterIDFilter.Filter()"]  
        METERTYPE["MeterTypeFilter.Filter()"]
        PASS["Filter Passed"]
        DROP["Message Dropped"]
    end
    
    subgraph "Encoder Processing"
        ENCINTF["Encoder.Encode()"]
        RECORDER["csv.Recorder.Record()"]
        STRINGNOFF["protocol.LogMessage.StringNoOffset()"]
    end
    
    subgraph "Output Generation"
        PLAINOUT["Plain Text Output"]
        CSVOUT["CSV Record Output"]
        JSONOUT["JSON Object Output"]  
        XMLOUT["XML Element Output"]
    end
    
    MSG --> UNIQUE
    UNIQUE -->|"Check Checksum"| METERID
    METERID -->|"Check ID"| METERTYPE  
    METERTYPE -->|"Check Type"| PASS
    
    UNIQUE -->|"Duplicate"| DROP
    METERID -->|"Mismatch"| DROP
    METERTYPE -->|"Mismatch"| DROP
    
    PASS --> ENCINTF
    
    ENCINTF --> RECORDER
    ENCINTF --> STRINGNOFF
    
    RECORDER --> CSVOUT
    STRINGNOFF --> PLAINOUT
    ENCINTF --> JSONOUT
    ENCINTF --> XMLOUT
```

Sources: [flags.go:242-259](), [flags.go:261-272](), [csv/csv.go:27-38]()

## Encoder Interface System

The output system uses a common `Encoder` interface [flags.go:156-158]() that all format implementations must satisfy. This enables flexible output format selection at runtime.

**Encoder Interface Hierarchy**

```mermaid
classDiagram
    class Encoder {
        <<interface>>
        +Encode(interface{}) error
    }
    
    class PlainEncoder {
        +sampleFilename string
        +Encode(interface{}) error
    }
    
    class NewLineEncoder {
        +Encoder
        +Encode(interface{}) error
    }
    
    class csv_Encoder {
        +w *csv.Writer
        +Encode(interface{}) error
    }
    
    class Recorder {
        <<interface>>
        +Record() []string
    }
    
    Encoder <|-- PlainEncoder
    Encoder <|-- NewLineEncoder
    Encoder <|-- csv_Encoder
    
    csv_Encoder ..> Recorder : uses
```

The encoder selection logic in `HandleFlags()` [flags.go:124-152]() instantiates the appropriate encoder based on the `-format` flag:

| Format | Encoder Implementation | Description |
|--------|----------------------|-------------|
| `plain` | `PlainEncoder` [flags.go:261-263]() | Human-readable text output |
| `csv` | `csv.Encoder` [csv/csv.go:16-18]() | Comma-separated values via `Recorder` interface |
| `json` | `json.Encoder` | Standard library JSON encoder [flags.go:148]() |
| `xml` | `NewLineEncoder` [flags.go:162-164]() | Wrapper for `xml.Encoder` to add newlines [flags.go:166-170]() |

Sources: [flags.go:141-152](), [flags.go:156-170](), [csv/csv.go:11-13]()

## Filter System Implementation

The filtering system uses specialized types that implement filtering logic based on message metadata.

**Filter Data Structures**

```mermaid
classDiagram
    class MeterIDFilter {
        +UintMap
        +Filter(protocol.Message) bool
    }
    class MeterTypeFilter {
        +UintMap
        +Filter(protocol.Message) bool
    }
    class UniqueFilter {
        +map[uint][]byte
        +Filter(protocol.Message) bool
    }
    
    MeterIDFilter ..> UintMap
    MeterTypeFilter ..> UintMap
```

### Filter Types

1. **UniqueFilter**: Suppresses duplicate messages by tracking the last seen checksum for each meter ID [flags.go:242-259]().
2. **MeterIDFilter**: Filters messages by comparing the message's meter ID against a allowed list [flags.go:226-232]().
3. **MeterTypeFilter**: Filters messages by comparing the message's meter type against a allowed list [flags.go:234-240]().

Sources: [flags.go:226-259]()

## Configuration System

Output configuration is handled through command-line flags with environment variable overrides.

### Command Line Configuration

The following flags directly impact data output and filtering:
- `-format`: Selects the output encoder [flags.go:55]().
- `-filterid`: Populates the `MeterIDFilter` [flags.go:69]().
- `-filtertype`: Populates the `MeterTypeFilter` [flags.go:70]().
- `-unique`: Enables duplicate message suppression [flags.go:51]().
- `-samplefile`: Configures raw signal logging [flags.go:37]().

### Environment Variable Overrides

The `EnvOverride()` function [flags.go:107-122]() allows environment variables to override flag values. Variables are prefixed with `RTLAMR_` followed by the uppercase flag name (e.g., `RTLAMR_FORMAT`).

Sources: [flags.go:37-81](), [flags.go:107-122]()

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csv/csv.go](csv/csv.go)
- [csv/csv_test.go](csv/csv_test.go)
- [flags.go](flags.go)

</details>



This document covers the various output formats that rtlamr supports for displaying decoded smart meter messages. rtlamr provides four different output formats: plain text, JSON, CSV, and XML, each optimized for different use cases from human-readable output to machine processing and data analysis.

For information about filtering messages before output, see [Message Filtering](#6.2).

## Supported Output Formats

rtlamr supports four output formats that can be selected via the `-format` command-line flag:

| Format | Description | Use Case |
|--------|-------------|----------|
| `plain` | Human-readable text (default) | Terminal monitoring, debugging |
| `json` | Structured JSON objects | API integration, web applications |
| `csv` | Comma-separated values | Spreadsheet analysis, data processing |
| `xml` | Structured XML documents | Legacy system integration |

The output format is configured using the `-format` flag and defaults to `plain` if not specified [flags.go:55](). The flag value is normalized to lowercase before processing [flags.go:141-142]().

**Sources:** [flags.go:55](), [flags.go:141-151]()

## Encoder Architecture

rtlamr implements a unified encoder architecture using the `Encoder` interface pattern [flags.go:156-158](). This allows different output formats to be handled consistently through a common interface.

### Encoder Interface Design

```mermaid
classDiagram
    class Encoder {
        <<interface>>
        +Encode(interface{}) error
    }
    
    class PlainEncoder {
        -sampleFilename string
        +Encode(interface{}) error
    }
    
    class CSVEncoder {
        -w *csv.Writer
        +Encode(v interface{}) error
    }
    
    class JSONEncoder {
        +Encode(interface{}) error
    }
    
    class NewLineEncoder {
        -Encoder
        +Encode(interface{}) error
    }
    
    class XMLEncoder {
        +Encode(interface{}) error
    }
    
    Encoder <|-- PlainEncoder
    Encoder <|-- CSVEncoder
    Encoder <|-- JSONEncoder
    Encoder <|-- NewLineEncoder
    NewLineEncoder --> Encoder : "wraps"
    
    class Recorder {
        <<interface>>
        +Record() []string
    }
    
    CSVEncoder ..> Recorder : "type asserts"
```

The `Encoder` interface provides a single `Encode` method that accepts any interface and returns an error [flags.go:157](). Each format implements this interface with format-specific encoding logic.

**Sources:** [flags.go:156-158](), [flags.go:261-272](), [csv/csv.go:11-13](), [csv/csv.go:16-38](), [flags.go:162-170]()

## Format Selection Process

The output format is determined during application initialization through command-line flag processing and encoder instantiation.

### Format Selection Flow

```mermaid
flowchart TD
    CLI["Command Line Flag<br/>-format=&lt;type&gt;"] --> HandleFlags["HandleFlags()"]
    ENV["Environment Override<br/>RTLAMR_FORMAT"] --> HandleFlags
    
    HandleFlags --> FormatSwitch{"format switch"}
    
    FormatSwitch -->|"plain"| PlainEnc["PlainEncoder{sampleFile}"]
    FormatSwitch -->|"csv"| CSVEnc["csv.NewEncoder(os.Stdout)"]
    FormatSwitch -->|"json"| JSONEnc["json.NewEncoder(os.Stdout)"]
    FormatSwitch -->|"xml"| XMLEnc["NewLineEncoder{xml.NewEncoder(os.Stdout)}"]
    
    PlainEnc --> GlobalEncoder["Global 'encoder' variable"]
    CSVEnc --> GlobalEncoder
    JSONEnc --> GlobalEncoder
    XMLEnc --> GlobalEncoder
    
    GlobalEncoder --> MessageOutput["Message Output Processing"]
```

The format selection happens in `HandleFlags()` where the format string is normalized and used to instantiate the appropriate encoder implementation [flags.go:141-151]().

**Sources:** [flags.go:54](), [flags.go:141-151](), [flags.go:107-122]()

## Plain Text Format

The default `plain` format provides human-readable output optimized for terminal display. The `PlainEncoder` behavior depends on whether a signal dump file is being captured.

### PlainEncoder Implementation

The `PlainEncoder` struct contains a `sampleFilename` field [flags.go:261-263](). 
- If `sampleFilename` is `os.DevNull` (the default), it calls `StringNoOffset()` on the message to omit the sample offset from the output [flags.go:266-267]().
- Otherwise, it uses the default string representation [flags.go:269]().

**Sources:** [flags.go:261-272](), [flags.go:37]()

## JSON Format

The JSON format uses Go's standard `encoding/json` package. Each decoded message is serialized as a JSON object and written to standard output.

JSON output is ideal for:
- API integrations
- Structured data processing
- Long-term data storage

The encoder is created using `json.NewEncoder(os.Stdout)` [flags.go:148]().

**Sources:** [flags.go:148]()

## CSV Format

The CSV format implements a custom encoder in the `csv` package that requires messages to implement the `Recorder` interface [csv/csv.go:11-13]().

### CSV Encoder Architecture

```mermaid
flowchart LR
    Message["protocol.Message"] --> Recorder["csv.Recorder Interface"]
    Recorder --> Record["Record() []string"]
    Record --> CSVWriter["csv.Writer"]
    CSVWriter --> Output["CSV Output"]
    
    CSVEncoder["csv.Encoder"] --> CSVWriter
    CSVEncoder --> FlushAfterWrite["Auto-flush after each record"]
```

The CSV encoder requires messages to implement the `Recorder` interface with a `Record()` method that returns a slice of strings representing the CSV fields [csv/csv.go:34]().

### CSV Implementation Details

The `csv.Encoder` struct wraps Go's standard `csv.Writer` [csv/csv.go:16-18](). It automatically calls `Flush()` after each record to ensure data is written immediately to the output stream [csv/csv.go:35]().

**Sources:** [csv/csv.go:11-13](), [csv/csv.go:27-38](), [flags.go:146]()

## XML Format

The XML format uses Go's standard `encoding/xml` package. Because the standard XML encoder does not add newlines between elements, rtlamr uses a `NewLineEncoder` wrapper [flags.go:162-170]().

### XML Wrapper Pattern

The `NewLineEncoder` wraps any existing `Encoder` and appends a newline character to the output stream after the `Encode` call completes [flags.go:168]().

```go
type NewLineEncoder struct {
    Encoder
}

func (nle NewLineEncoder) Encode(e interface{}) error {
    err := nle.Encoder.Encode(e)
    fmt.Println()
    return err
}
```

**Sources:** [flags.go:162-170](), [flags.go:150]()

## Configuration and Usage

### Command Line Configuration

Output format is configured using the `-format` flag [flags.go:55]():

```bash
# Plain text output (default)
rtlamr -format=plain

# JSON output
rtlamr -format=json

# CSV output  
rtlamr -format=csv

# XML output
rtlamr -format=xml
```

### Environment Variable Override

The format can also be set via environment variable `RTLAMR_FORMAT` [flags.go:109](). Environment variables follow the pattern `RTLAMR_` + uppercase flag name and override command-line flags if both are specified [flags.go:107-122]().

**Sources:** [flags.go:107-122](), [flags.go:55]()

## Error Handling

All encoders implement error handling through the `Encoder` interface. The `csv.Encoder` includes a `recover()` block in its `Encode` method to handle potential runtime panics during type assertion if a message does not satisfy the `Recorder` interface [csv/csv.go:28-32]().

**Sources:** [csv/csv.go:27-38](), [flags.go:156-158]()

---

# Page: Message Filtering

# Message Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flags.go](flags.go)
- [main.go](main.go)

</details>



This document covers rtlamr's message filtering system, which allows users to selectively process and display messages based on meter ID, meter type, and duplicate suppression criteria. The filtering system operates between the protocol parsing stage and output encoding, providing fine-grained control over which decoded messages are displayed or logged.

For information about output format configuration, see [Output Formats](#6.1). For details about the broader signal processing pipeline, see [Signal Processing Pipeline](#3.3).

## Filter Architecture

The rtlamr filtering system uses a chain-based architecture where multiple filters can be applied sequentially to each decoded message. The system supports three primary filter types that can be used independently or in combination. The `Receiver` orchestrates this by iterating through the `protocol.FilterChain` during the decoding loop.

```mermaid
graph TD
    subgraph "Message Processing Pipeline (main.go)"
        PARSER["protocol.Decoder.Decode()"]
        MSGCH["Message Stream<br/>protocol.Message"]
        FILTERS["protocol.FilterChain.Match()"]
        ENCODER["Encoder.Encode()<br/>(JSON, CSV, XML, Plain)"]
    end
    
    subgraph "Filter Types (flags.go)"
        METERID["MeterIDFilter<br/>-filterid flag"]
        METERTYPE["MeterTypeFilter<br/>-filtertype flag"]
        UNIQUE["UniqueFilter<br/>-unique flag"]
    end
    
    subgraph "Filter Configuration"
        CLI["Command Line Flags"]
        UINTMAP["UintMap<br/>Comma-separated values"]
        CHECKSUM["Checksum Tracking<br/>Per-meter deduplication"]
    end
    
    PARSER --> MSGCH
    MSGCH --> FILTERS
    
    FILTERS --> METERID
    FILTERS --> METERTYPE
    FILTERS --> UNIQUE
    
    METERID -->|"Pass/Block"| ENCODER
    METERTYPE -->|"Pass/Block"| ENCODER
    UNIQUE -->|"Pass/Block"| ENCODER
    
    CLI --> UINTMAP
    UINTMAP --> METERID
    UINTMAP --> METERTYPE
    CLI --> CHECKSUM
    CHECKSUM --> UNIQUE
```

**Filter Chain Processing Flow**

Sources: [main.go:53-54](), [main.go:107-115](), [main.go:238-242](), [flags.go:226-259]()

## Filter Types

### Meter ID Filtering

The `MeterIDFilter` allows filtering messages to display only those from specific meter IDs. This is useful when monitoring a known set of meters or troubleshooting specific devices.

```mermaid
graph LR
    subgraph "MeterIDFilter Implementation"
        INPUT["protocol.Message"]
        EXTRACT["msg.MeterID()"]
        UINTMAP["UintMap<br/>Configured IDs"]
        CHECK["ID Match Check"]
        RESULT["bool result"]
    end
    
    subgraph "Configuration"
        FLAG["-filterid flag"]
        PARSE["UintMap.Set()"]
        STORE["UintMap storage"]
    end
    
    INPUT --> EXTRACT
    EXTRACT --> CHECK
    UINTMAP --> CHECK
    CHECK --> RESULT
    
    FLAG --> PARSE
    PARSE --> STORE
    STORE --> UINTMAP
```

**Meter ID Filter Implementation**

The filter is configured using the `-filterid` command-line flag with comma-separated meter IDs. Internally, the `Receiver.NewReceiver` function adds the global `meterID` filter to the `FilterChain` if the flag is visited.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `MeterIDFilter` | Filter by specific meter IDs | Uses `UintMap` for O(1) lookup |
| `UintMap` | Storage for allowed IDs | Map of `uint` to `bool` |
| `Filter()` method | Message evaluation | Returns `true` if meter ID is in map |

Sources: [flags.go:226-232](), [flags.go:69](), [flags.go:211-224](), [main.go:111-112]()

### Meter Type Filtering

The `MeterTypeFilter` filters messages based on meter type identifiers, allowing users to focus on specific types of utility meters (electric, gas, water, etc.).

```mermaid
graph LR
    subgraph "MeterTypeFilter Implementation"
        INPUT["protocol.Message"]
        EXTRACT["msg.MeterType()"]
        TYPEMAP["UintMap<br/>Configured Types"]
        CHECK["Type Match Check"]
        RESULT["bool result"]
    end
    
    subgraph "Configuration"
        FLAG["-filtertype flag"]
        PARSE["UintMap.Set()"]
        STORE["UintMap storage"]
    end
    
    INPUT --> EXTRACT
    EXTRACT --> CHECK
    TYPEMAP --> CHECK
    CHECK --> RESULT
    
    FLAG --> PARSE
    PARSE --> STORE
    STORE --> TYPEMAP
```

**Meter Type Filter Implementation**

The filter is configured using the `-filtertype` command-line flag with comma-separated type values. Like the ID filter, it is registered in the `FilterChain` during receiver initialization.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `MeterTypeFilter` | Filter by meter type | Uses `UintMap` for O(1) lookup |
| Type values | Utility type identifiers | Electric, gas, water meter types |
| `Filter()` method | Message evaluation | Returns `true` if type is in map |

Sources: [flags.go:234-240](), [flags.go:70](), [flags.go:211-224](), [main.go:113-115]()

### Duplicate Suppression

The `UniqueFilter` prevents duplicate messages from the same meter by tracking message checksums per meter ID. This is essential for preventing redundant logging when meters transmit the same data multiple times.

```mermaid
graph TD
    subgraph "UniqueFilter Implementation"
        INPUT["protocol.Message"]
        GETID["msg.MeterID()"]
        GETCHK["msg.Checksum()"]
        LOOKUP["Checksum Lookup<br/>by Meter ID"]
        COMPARE["bytes.Equal()"]
        UPDATE["Update Stored<br/>Checksum"]
        RESULT["bool result"]
    end
    
    subgraph "Storage"
        MAP["UniqueFilter map[uint][]byte"]
        COPY["copy() checksum bytes"]
    end
    
    INPUT --> GETID
    INPUT --> GETCHK
    GETID --> LOOKUP
    GETCHK --> COMPARE
    LOOKUP --> COMPARE
    
    COMPARE -->|"New/Changed"| UPDATE
    COMPARE -->|"Duplicate"| RESULT
    UPDATE --> COPY
    COPY --> MAP
    UPDATE --> RESULT
    
    MAP --> LOOKUP
```

**Duplicate Suppression Logic**

The `UniqueFilter` maintains a map of meter IDs to their last seen message checksum. If the `-unique` flag is set to true, a new instance is added to the `FilterChain`.

| Step | Operation | Purpose |
|------|-----------|---------|
| 1 | Extract meter ID and checksum | Identify message source and content |
| 2 | Lookup stored checksum | Check if message was seen before |
| 3 | Compare checksums | Detect duplicate content using `bytes.Equal` |
| 4 | Update or reject | Store new checksum via `copy()` or filter duplicate |

Sources: [flags.go:242-259](), [flags.go:51](), [main.go:107-110]()

## Configuration Interface

The filtering system uses a flexible command-line interface that supports multiple configuration patterns and can be overridden by environment variables.

```mermaid
graph TD
    subgraph "Configuration Sources"
        CLI["Command Line Flags"]
        ENV["Environment Variables<br/>RTLAMR_*"]
        DEFAULT["Default Values"]
    end
    
    subgraph "Flag Processing"
        REGISTER["RegisterFlags()"]
        OVERRIDE["EnvOverride()"]
        HANDLE["HandleFlags()"]
    end
    
    subgraph "Filter Setup (main.go)"
        METERID["meterID MeterIDFilter"]
        METERTYPE["meterType MeterTypeFilter"]
        UNIQUE["NewUniqueFilter()"]
    end
    
    CLI --> REGISTER
    DEFAULT --> REGISTER
    REGISTER --> OVERRIDE
    ENV --> OVERRIDE
    OVERRIDE --> HANDLE
    
    HANDLE --> METERID
    HANDLE --> METERTYPE
    HANDLE --> UNIQUE
```

**Configuration Processing Flow**

### Command-Line Flags

| Flag | Type | Purpose | Example |
|------|------|---------|---------|
| `-filterid` | `MeterIDFilter` | Filter by meter IDs | `-filterid=123,456` |
| `-filtertype` | `MeterTypeFilter` | Filter by meter types | `-filtertype=4,7` |
| `-unique` | `bool` | Suppress duplicates | `-unique` |
| `-single` | `bool` | One-shot execution per ID | `-single` |

### Environment Variable Override

All flags can be overridden using environment variables with the `RTLAMR_` prefix, handled by the `EnvOverride` function.

```bash
export RTLAMR_FILTERID="12345678,87654321"
export RTLAMR_FILTERTYPE="4,5,7"
export RTLAMR_UNIQUE="true"
```

Sources: [flags.go:62-105](), [flags.go:107-122](), [flags.go:124-152](), [flags.go:58]()

## Implementation Details

### UintMap Type

The `UintMap` type provides the foundation for ID and type filtering with comma-separated value parsing and efficient lookup.

**Key Methods:**
- `String()` - Serializes map keys as comma-separated values [flags.go:203-209]().
- `Set(value string)` - Parses comma-separated input using `strconv.ParseUint` and populates the map [flags.go:211-224]().
- Map lookup - O(1) membership testing within the `Filter` methods.

### Filter Interface

Each filter type implements a `Filter(msg protocol.Message) bool` method, allowing them to be stored in a `protocol.FilterChain`.

- **Return `true`** - Message passes filter, should be processed.
- **Return `false`** - Message blocked by filter, should be discarded.

### Memory Management

The `UniqueFilter` uses byte slice copying to ensure checksum data integrity and avoid referencing underlying arrays that might change:

```go
uf[mid] = make([]byte, len(checksum))
copy(uf[mid], checksum)
```

This ensures each meter's checksum is independently stored in the filter's map.

Sources: [flags.go:211-224](), [flags.go:230-232](), [flags.go:238-240](), [flags.go:248-259]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/go.yml](.github/workflows/go.yml)
- [.travis.yml](.travis.yml)
- [go.mod](go.mod)

</details>



This document provides an overview of the rtlamr development environment, including the codebase structure, dependencies, and development workflow. It serves as an entry point for developers who want to contribute to or understand the rtlamr project.

For detailed build instructions and dependency management, see [Building and Dependencies](#7.1). For testing procedures and continuous integration, see [Testing and CI](#7.2). For deployment and containerization, see [Docker and Deployment](#7.3).

## Development Environment Overview

rtlamr is a Go project that uses standard Go tooling and follows Go module conventions. The project is structured as a single module with multiple internal packages that implement the protocol parsing and signal processing functionality.

The codebase follows a plugin-based architecture where protocol parsers register themselves during package initialization, allowing for easy extension with new smart meter protocols.

## Module Structure and Dependencies

**Go Module Dependency Graph**

```mermaid
graph TD
    MAIN["github.com/bemasher/rtlamr<br/>Main Module"]
    
    subgraph "External Dependencies"
        RTLTCP["github.com/bemasher/rtltcp<br/>v0.0.0-20151011062038-3aed81c166c5"]
        ERRORS["github.com/pkg/errors<br/>v0.8.1"]
        LOGRUS["github.com/sirupsen/logrus<br/>v1.9.3"]
        XERRORS["golang.org/x/xerrors<br/>v0.0.0-20191011141410-1b5146add898"]
    end
    
    subgraph "Internal Packages"
        PROTOCOL["protocol/<br/>Core Signal Processing"]
        PARSERS["Protocol Parsers"]
        
        subgraph "Parser Implementations"
            SCM["scm/<br/>Standard Consumption"]
            SCMPLUS["scmplus/<br/>Enhanced SCM"]
            IDM["idm/<br/>Interval Data"]
            R900["r900/<br/>Neptune Water"]
            NETIDM["netidm/<br/>NetIDM Protocol"]
            R900BCD["r900bcd/<br/>BCD Format"]
        end
        
        FLAGS["flags.go<br/>CLI Configuration"]
        MAIN_GO["main.go<br/>Application Entry"]
    end
    
    MAIN --> RTLTCP
    MAIN --> ERRORS
    MAIN --> LOGRUS
    MAIN --> XERRORS
    
    MAIN_GO --> PROTOCOL
    MAIN_GO --> FLAGS
    PROTOCOL --> PARSERS
    
    PARSERS --> SCM
    PARSERS --> SCMPLUS
    PARSERS --> IDM
    PARSERS --> R900
    PARSERS --> NETIDM
    PARSERS --> R900BCD
    
    SCM --> ERRORS
    IDM --> ERRORS
    R900 --> ERRORS
```

**Sources:** [go.mod:1-10]()

## Development Workflow and Code Organization

**Parser Registration and Development Flow**

```mermaid
flowchart TD
    subgraph "Development Phase"
        DEV_NEW["Developer Creates<br/>New Parser Package"]
        IMPL_IFACE["Implement protocol.Parser<br/>Interface"]
        ADD_INIT["Add init() Function<br/>with RegisterParser"]
    end
    
    subgraph "Build Phase"
        GO_BUILD["go build<br/>Compiles All Packages"]
        INIT_EXEC["Package init() Functions<br/>Execute During Startup"]
        REG_MAP["protocol.parsers map<br/>Populated with Parsers"]
    end
    
    subgraph "Runtime Phase"
        MAIN_RECV["main.NewReceiver()<br/>Creates Receiver Instance"]
        NEW_PARSER["protocol.NewParser()<br/>Instantiates Requested Parsers"]
        DECODE_LOOP["protocol.Decoder<br/>Runs Parser.Parse() Concurrently"]
    end
    
    subgraph "Code Entities"
        PARSER_IFACE["protocol.Parser Interface<br/>Parse([]byte) []Message"]
        REG_FUNC["protocol.RegisterParser<br/>(name, constructor)"]
        PARSERS_MAP["parsers map[string]NewParserFunc<br/>Global Registry"]
        NEW_PARSER_FUNC["protocol.NewParser<br/>(name string) Parser"]
    end
    
    DEV_NEW --> IMPL_IFACE
    IMPL_IFACE --> ADD_INIT
    ADD_INIT --> GO_BUILD
    
    GO_BUILD --> INIT_EXEC
    INIT_EXEC --> REG_MAP
    REG_MAP --> MAIN_RECV
    
    MAIN_RECV --> NEW_PARSER
    NEW_PARSER --> DECODE_LOOP
    
    ADD_INIT -.-> REG_FUNC
    REG_FUNC -.-> PARSERS_MAP
    NEW_PARSER -.-> NEW_PARSER_FUNC
    IMPL_IFACE -.-> PARSER_IFACE
```

**Sources:** Based on system architecture diagrams showing parser registration flow

## Build Configuration

The project uses Go modules for dependency management and currently targets Go 1.18+ for development. The build process is automated via GitHub Actions and Travis CI across a wide range of Go versions.

| Component | Description | Source File |
|-----------|-------------|-------------|
| Module Definition | `github.com/bemasher/rtlamr` | [go.mod:1]() |
| Go Version | `go 1.18` current requirement | [go.mod:3]() |
| Dependencies | 4 primary external dependencies | [go.mod:5-10]() |
| CI Testing | Matrix testing from Go 1.16 to 1.25 | [.github/workflows/go.yml:16-28]() |
| Legacy CI | Travis CI testing for Go 1.7 to 1.13 | [.travis.yml:4-11]() |

## Key Development Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `rtltcp` | `3aed81c166c5` | RTL-SDR TCP client for RF data acquisition |
| `errors` | `v0.8.1` | Enhanced error handling with stack traces |
| `logrus` | `v1.9.3` | Structured logging throughout the application |
| `xerrors` | `1b5146add898` | Extended error interfaces and formatting |

**Sources:** [go.mod:6-10]()

For comprehensive information about setting up the development environment, managing dependencies, and building the project, see [Building and Dependencies](#7.1). For details about the testing framework and continuous integration pipeline, see [Testing and CI](#7.2). For Docker-specific development and deployment, see [Docker and Deployment](#7.3).

---

# Page: Building and Dependencies

# Building and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [LICENSE](LICENSE)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This document covers the build requirements, Go module dependencies, and project structure for rtlamr development. It provides essential information for developers who need to build, modify, or contribute to the rtlamr codebase.

For information about testing and continuous integration, see [7.2 Testing and CI](). For deployment-specific considerations, see [7.3 Docker and Deployment]().

## Go Module Configuration

rtlamr is structured as a Go module with a minimal set of external dependencies focused on RTL-SDR communication and logging functionality.

### Module Definition

The project is defined as a Go module in [go.mod:1-10]():

```go
module github.com/bemasher/rtlamr

go 1.18

require (
	github.com/bemasher/rtltcp v0.0.0-20151011062038-3aed81c166c5
	github.com/pkg/errors v0.8.1
	github.com/sirupsen/logrus v1.9.3
	golang.org/x/xerrors v0.0.0-20191011141410-1b5146add898
)
```

The module specifies Go version 1.18 [go.mod:3]().

**Sources:** [go.mod:1-10]()

### Dependency Overview

The following diagram shows how external dependencies map to core rtlamr functionality:

**Dependency Mapping Diagram**
```mermaid
graph TB
    subgraph "External_Dependencies"
        RTLTCP["github.com/bemasher/rtltcp"]
        LOGRUS["github.com/sirupsen/logrus"]
        ERRORS["github.com/pkg/errors"]
        XERRORS["golang.org/x/xerrors"]
    end
    
    subgraph "Core_rtlamr_Components"
        RECEIVER["main.Receiver"]
        DECODER["protocol.Decoder"]
        PARSERS["Protocol_Parsers"]
        LOGGING["Application_Logging"]
        ERRORHANDLING["Error_Handling"]
    end
    
    subgraph "RTL-SDR_Hardware_Interface"
        RTLTCPSERVER["rtl_tcp_Server"]
        TCPCONN["TCP_Connection"]
        SAMPLES["RF_Sample_Stream"]
    end
    
    RTLTCP --> RECEIVER
    RTLTCP --> TCPCONN
    TCPCONN --> SAMPLES
    SAMPLES --> DECODER
    
    LOGRUS --> LOGGING
    ERRORS --> ERRORHANDLING
    XERRORS --> ERRORHANDLING
    
    LOGGING --> RECEIVER
    LOGGING --> PARSERS
    ERRORHANDLING --> RECEIVER
    ERRORHANDLING --> DECODER
```

**Sources:** [go.mod:5-10](), [go.sum:1-18]()

## Core Dependencies

### RTL-TCP Communication

The `github.com/bemasher/rtltcp` package provides the fundamental interface for communicating with RTL-SDR hardware through the `rtl_tcp` server.

| Dependency | Version | Purpose |
|------------|---------|---------|
| `github.com/bemasher/rtltcp` | `v0.0.0-20151011062038-3aed81c166c5` | TCP client for RTL-SDR communication |

This dependency enables the system to establish TCP connections with `rtl_tcp` servers and receive continuous RF sample streams.

**Sources:** [go.mod:6](), [go.sum:1-2]()

### Logging Infrastructure

Structured logging capabilities are provided through the Logrus package:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `github.com/sirupsen/logrus` | `v1.9.3` | Structured logging with multiple output formats |

The logging system supports various log levels and output formats used throughout the application for debugging and operational monitoring.

**Sources:** [go.mod:8](), [go.sum:10-11]()

### Error Handling

Two error handling packages provide enhanced error functionality:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `github.com/pkg/errors` | `v0.8.1` | Error wrapping and stack traces |
| `golang.org/x/xerrors` | `v0.0.0-20191011141410-1b5146add898` | Extended error formatting |

These packages enable better error propagation and debugging throughout the signal processing pipeline.

**Sources:** [go.mod:7,9](), [go.sum:6-7,17-18]()

## Build Process

The build process follows standard Go module conventions with no additional build tools or code generation required.

### Build Flow Diagram

**Go Build Lifecycle**
```mermaid
flowchart TD
    subgraph "Source_Code"
        GOMOD["go.mod"]
        GOSUM["go.sum"]
        MAIN["main.go"]
        PROTOCOL["protocol/"]
    end
    
    subgraph "Go_Toolchain"
        GOGET["go_mod_download"]
        GOBUILD["go_build"]
        GOTEST["go_test"]
        GOMOD_TIDY["go_mod_tidy"]
    end
    
    subgraph "Build_Artifacts"
        BINARY["rtlamr_executable"]
        TESTRESULTS["Test_Results"]
        MODCACHE["Module_Cache"]
    end
    
    subgraph "External_Dependencies"
        RTLTCP_DEP["rtltcp_package"]
        LOGRUS_DEP["logrus_package"]
        ERROR_DEPS["error_packages"]
    end
    
    GOMOD --> GOGET
    GOSUM --> GOGET
    GOGET --> RTLTCP_DEP
    GOGET --> LOGRUS_DEP
    GOGET --> ERROR_DEPS
    
    RTLTCP_DEP --> MODCACHE
    LOGRUS_DEP --> MODCACHE
    ERROR_DEPS --> MODCACHE
    
    MAIN --> GOBUILD
    PROTOCOL --> GOBUILD
    MODCACHE --> GOBUILD
    
    GOBUILD --> BINARY
    GOBUILD --> GOTEST
    GOTEST --> TESTRESULTS
    
    GOMOD_TIDY --> GOMOD
    GOMOD_TIDY --> GOSUM
```

**Sources:** [go.mod:1-10](), [go.sum:1-21]()

### Build Commands

Standard Go build commands work without modification:

```bash
# Download dependencies
go mod download

# Build the application
go build

# Run tests
go test ./...

# Clean up module dependencies
go mod tidy
```

## Development Environment

### System Requirements

| Requirement | Specification |
|-------------|---------------|
| Go Version | 1.18 or later |
| Operating System | Linux, macOS, Windows |
| RTL-SDR Hardware | RTL2832U-based SDR dongle |
| `rtl_tcp` Server | Part of rtl-sdr tools package |

### Version Control Configuration

The [.gitignore:1-10]() file excludes build artifacts, temporary files, and distribution directories:

- `data` directory (sample data) [.gitignore:1]()
- Executable files (`*.exe`) [.gitignore:2]()
- Build artifacts (`scm/Makefile`, `release.7z`) [.gitignore:3-4]()
- Development files (`*.diff`, `desktop.ini`, `*~`) [.gitignore:5-7]()
- Distribution directory (`dist/`) [.gitignore:9]()

**Sources:** [.gitignore:1-10]()

## License and Legal

rtlamr is licensed under the GNU Affero General Public License version 3 (AGPL-3.0) [LICENSE:1-2](). This is a copyleft license specifically designed for network server software [LICENSE:10-12]().

Key licensing implications for development:
- Source code modifications must be made available to users [LICENSE:42-49]().
- The "Corresponding Source" includes all source code, scripts to control installation, and interface definition files [LICENSE:121-133]().
- Derivative works must be licensed under the same terms [LICENSE:17-18]().

**Sources:** [LICENSE:1-141]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/go.yml](.github/workflows/go.yml)
- [.travis.yml](.travis.yml)
- [crc/crc.go](crc/crc.go)
- [crc/crc_test.go](crc/crc_test.go)
- [csv/csv.go](csv/csv.go)
- [csv/csv_test.go](csv/csv_test.go)

</details>



This document covers rtlamr's continuous integration setup, automated testing workflows, and Go version compatibility testing. The CI system ensures code quality and compatibility across multiple Go versions through automated build verification and targeted unit testing of core utility packages.

For information about building rtlamr locally and managing dependencies, see [Building and Dependencies](#7.1). For deployment configurations, see [Docker and Deployment](#7.3).

## CI/CD Overview

rtlamr uses a dual CI approach with both GitHub Actions (current) and Travis CI (legacy) to ensure broad compatibility and reliable builds. The CI system focuses on compilation testing across a massive matrix of Go versions, ranging from Go 1.7 to Go 1.25.

### CI Workflow Architecture

```mermaid
flowchart TD
    subgraph "Repository Events"
        PR["Pull Request to master"]
        PUSH["Push to master"] 
        MANUAL["workflow_dispatch trigger"]
    end
    
    subgraph "GitHub Actions (.github/workflows/go.yml)"
        TRIGGER["Workflow Trigger"]
        MATRIX["Go Version Matrix Strategy"]
        CHECKOUT["actions/checkout@v2"]
        SETUP["actions/setup-go@v2"]
        BUILD["go build -v ./..."]
    end
    
    subgraph "Travis CI (.travis.yml)"
        TRAVIS_TRIGGER["Travis Trigger"]
        TRAVIS_MATRIX["Travis Go Matrix"]
        TRAVIS_BUILD["Default Go Build"]
    end
    
    subgraph "Go Version Compatibility"
        GO_LEGACY["Go 1.7 - 1.10 (Travis)"]
        GO_MID["Go 1.11 - 1.13 (Dual)"]
        GO_MODERN["Go 1.16 - 1.25 (GitHub)"]
    end
    
    PR --> TRIGGER
    PUSH --> TRIGGER
    MANUAL --> TRIGGER
    
    TRIGGER --> MATRIX
    MATRIX --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> BUILD
    
    PR --> TRAVIS_TRIGGER
    PUSH --> TRAVIS_TRIGGER
    TRAVIS_TRIGGER --> TRAVIS_MATRIX
    TRAVIS_MATRIX --> TRAVIS_BUILD
    
    MATRIX --> GO_MODERN
    TRAVIS_MATRIX --> GO_LEGACY
    MATRIX --> GO_MID
    TRAVIS_MATRIX --> GO_MID
```

Sources: [.github/workflows/go.yml:1-28](), [.travis.yml:1-12]()

## GitHub Actions Workflow

The primary CI system uses GitHub Actions with a comprehensive Go version compatibility matrix. The workflow is defined in `.github/workflows/go.yml` and provides modern CI capabilities.

### Workflow Configuration

| Configuration | Value |
|---------------|--------|
| **Name** | Go |
| **Runner** | ubuntu-18.04 |
| **Strategy** | `continue-on-error: true` |
| **Go Versions** | 1.16, 1.17, 1.18, 1.19, 1.20, 1.21, 1.22, 1.23, 1.24, 1.25 |
| **Build Command** | `go build -v ./...` |

The workflow triggers on:
- Push events to `master` branch [[.github/workflows/go.yml:4-5]]()
- Pull requests targeting `master` branch [[.github/workflows/go.yml:6-7]]()
- Manual `workflow_dispatch` events [[.github/workflows/go.yml:8]]()

### Build Process Flow

```mermaid
sequenceDiagram
    participant GH as "GitHub Event"
    participant GA as "GitHub Actions"
    participant GO as "Go Toolchain"
    participant SRC as "Source Code"
    
    GH->>GA: "Trigger workflow (push/PR/manual)"
    GA->>GA: "Initialize ubuntu-18.04 runner"
    GA->>GA: "Setup Go version matrix [1.16-1.25]"
    
    loop "For each Go version"
        GA->>GO: "actions/setup-go@v2"
        GO->>GA: "Go environment ready"
        GA->>SRC: "actions/checkout@v2"
        SRC->>GA: "Source code available"
        GA->>GO: "go build -v ./..."
        GO->>GA: "Build result (success/failure)"
    end
    
    GA->>GH: "Report CI status"
```

Sources: [.github/workflows/go.yml:10-38]()

## Travis CI Configuration

rtlamr maintains a Travis CI configuration for additional compatibility testing. The `.travis.yml` file provides a build matrix focused on older Go versions.

### Travis CI Settings

| Setting | Value |
|---------|--------|
| **Language** | go |
| **Sudo** | false |
| **Go Versions** | 1.7, 1.8, 1.9, 1.10, 1.11, 1.12, 1.13 |

The Travis configuration tests legacy Go versions (1.7-1.13) that complement the GitHub Actions matrix, ensuring compatibility with older Go toolchains.

Sources: [.travis.yml:1-11]()

## Unit Testing

While the CI focuses on compilation, the codebase contains targeted unit tests for critical utility packages like `crc` and `csv`.

### CRC Verification
The `crc` package includes tests to verify the mathematical correctness of CRC implementations (IBM, BCH, and CCITT) used in various meter protocols.

*   **Identity Test**: `TestIdentity` validates that calculating a checksum and appending it results in a residue of zero when re-calculated [[crc/crc_test.go:22-41]]().
*   **Benchmarks**: The package includes benchmarks for `BCH` and `CCITT` to monitor performance of the table-based checksum calculation [[crc/crc_test.go:43-69]]().

### CSV Encoder Verification
The `csv` package tests ensure that data serialization behaves correctly, including error handling for types that do not implement the required interface.

*   **Recorder Interface**: Tests verify that types implementing `Recorder` can be encoded [[csv/csv_test.go:27-34]]().
*   **Error Handling**: `TestNonRecorder` verifies that the encoder correctly recovers from and reports errors when a value does not implement the `Recorder` interface [[csv/csv_test.go:38-48]]().

### Test Data Flow: CSV Encoding

```mermaid
graph LR
    subgraph "csv_test.go Entities"
        MSG["Msg struct (implements Recorder)"]
        NON["NonRecorder struct"]
    end

    subgraph "csv.go Implementation"
        ENC["Encoder.Encode(v interface{})"]
        REC["Recorder Interface"]
        XERR["xerrors.Errorf (on recover)"]
    end

    MSG -- "valid call" --> REC
    REC --> ENC
    NON -- "invalid call" --> ENC
    ENC -- "panic recovery" --> XERR
```

Sources: [csv/csv.go:11-38](), [csv/csv_test.go:12-48](), [crc/crc_test.go:16-41]()

## Go Version Compatibility Matrix

rtlamr maintains compatibility across a wide range of Go versions, from Go 1.7 through Go 1.25.

| CI System | Go Version Range | Primary Use Case |
|-----------|------------------|------------------|
| **Travis CI** | 1.7 - 1.13 | Legacy compatibility testing |
| **GitHub Actions** | 1.16 - 1.25 | Modern compatibility and main CI |

### CI Reliability Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Error Tolerance** | `continue-on-error: true` | Allows the matrix to continue even if one version fails [[.github/workflows/go.yml:12]]() |
| **Verbose Building** | `go build -v ./...` | Provides detailed logs for troubleshooting compilation issues [[.github/workflows/go.yml:37]]() |
| **Manual Triggers** | `workflow_dispatch` | Allows developers to trigger CI runs without a commit [[.github/workflows/go.yml:8]]() |

Sources: [.github/workflows/go.yml:1-28](), [.travis.yml:1-12]()

---

# Page: Docker and Deployment

# Docker and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/run_rtlamr.gif](assets/run_rtlamr.gif)

</details>



This document covers containerization and deployment strategies for `rtlamr`, focusing on Docker configuration, hardware integration, and production deployment considerations. `rtlamr` is designed as a network-capable receiver that connects to an `rtl_tcp` server, making it well-suited for containerized environments.

## Overview

`rtlamr` presents unique deployment challenges due to its dependency on RTL-SDR hardware and real-time RF signal processing. While the `rtlamr` binary itself does not communicate with USB hardware directly, it relies on a stable TCP connection to an `rtl_tcp` instance that does [README.md:37-45](). Container deployment requires careful consideration of hardware access for the server component and network configuration for the receiver.

## Docker Architecture

### Container Design Patterns

`rtlamr` can be deployed using several container patterns depending on hardware access requirements and service separation.

**Code-to-Entity Mapping: Hardware Interaction**

```mermaid
graph TD
    subgraph "Host Hardware"
        RTL["RTL-SDR Dongle<br/>/dev/bus/usb"]
        TCP_PROC["rtl_tcp Binary"]
    end
    
    subgraph "Container Pattern 1: Direct Hardware"
        APP1["rtlamr Container<br/>--device=/dev/bus/usb"]
        RTL_INTERNAL["Internal rtl_tcp<br/>Direct USB Access"]
    end
    
    subgraph "Container Pattern 2: Network Access"
        APP2["rtlamr Container<br/>main.Receiver"]
        TCP_HOST["Host rtl_tcp<br/>TCP Server"]
    end
    
    subgraph "Container Pattern 3: Sidecar"
        TCP_SIDECAR["rtl_tcp Sidecar"]
        APP3["rtlamr Container<br/>main.Receiver"]
        SHARED["Shared Network Namespace"]
    end
    
    RTL --> TCP_PROC
    RTL --> RTL_INTERNAL
    TCP_PROC --> TCP_HOST
    
    RTL_INTERNAL --> APP1
    TCP_HOST --> APP2
    TCP_SIDECAR --> APP3
    
    RTL --> TCP_SIDECAR
    TCP_SIDECAR --> SHARED
    APP3 --> SHARED
```

**Hardware Access Patterns**: The `main.Receiver` struct facilitates these patterns by connecting to a remote address specified via flags [README.md:52-53]().

Sources: [README.md:37-45](), [README.md:52-53]()

### Base Container Configuration

The `rtlamr` container requires a Go runtime environment (Go >= 1.21) [README.md:13]() and network access to `rtl_tcp`.

**Code-to-Entity Mapping: Container Internals**

```mermaid
graph TB
    subgraph "Container Layers"
        BASE["Base Image<br/>golang:1.21-alpine"]
        DEPS["Dependencies<br/>ca-certificates"]
        BINARY["rtlamr Binary<br/>go install github.com/bemasher/rtlamr@latest"]
    end
    
    subgraph "Runtime Requirements"
        NETWORK["Network Access<br/>net.Dial TCP"]
        OUTPUT["Output Handling<br/>os.Stdout"]
    end
    
    subgraph "Code Entities"
        RECEIVER["main.Receiver<br/>Orchestrator"]
        FLAGS["main.vars<br/>Flag Configuration"]
        ENCODERS["protocol.Encoder<br/>JSON/CSV/XML"]
    end
    
    BASE --> DEPS
    DEPS --> BINARY
    
    BINARY --> NETWORK
    BINARY --> OUTPUT
    
    NETWORK --> RECEIVER
    BINARY --> FLAGS
    OUTPUT --> ENCODERS
```

**Container Build Process**: `rtlamr` is typically installed using `go install` [README.md:19-23](), which places the binary in `$GOPATH/bin`. In a Dockerfile, this ensures a clean, statically-linked-like deployment if using a minimal base image.

Sources: [README.md:13-23]()

## Network Configuration

### rtl_tcp Connection Patterns

`rtlamr` connects to `rtl_tcp` servers using the `-server` flag. If the server is on a different machine (or container), the address must be explicitly provided [README.md:52-53]().

```mermaid
graph LR
    subgraph "rtlamr Container"
        RTLAMR["rtlamr Process"]
        TCP_CLIENT["TCP Client<br/>-server flag"]
    end
    
    subgraph "Docker Networks"
        HOST_NET["Host Network<br/>--network=host"]
        BRIDGE_NET["Bridge Network<br/>-server=172.17.0.1:1234"]
        CUSTOM_NET["Custom Network<br/>-server=rtl_tcp_service:1234"]
    end
    
    subgraph "Hardware Provider"
        TCP_SERVER["rtl_tcp Server<br/>Port 1234"]
    end
    
    TCP_CLIENT --> HOST_NET
    TCP_CLIENT --> BRIDGE_NET
    TCP_CLIENT --> CUSTOM_NET
    
    HOST_NET --> TCP_SERVER
    BRIDGE_NET --> TCP_SERVER
    CUSTOM_NET --> TCP_SERVER
```

**Network Access Methods**: Using `--network=host` is the simplest for local dongles, while bridge networks are preferred for multi-container orchestration.

Sources: [README.md:37-45](), [README.md:52-53]()

## Deployment Considerations

### Data Output Management

`rtlamr` supports multiple output formats including JSON, CSV, and XML [README.md:54-64](). In a containerized environment, these are typically piped to a logging driver or a persistent volume.

| Output Format | CLI Flag | Use Case |
| :--- | :--- | :--- |
| **JSON** | `-format=json` | Structured logging, ELK stack, `rtlamr-collect` [README.md:9]() |
| **CSV** | `-format=csv` | Spreadsheet analysis, long-term storage [README.md:69]() |
| **XML** | `-format=xml` | Legacy system integration |

### Environment Configuration

While `rtlamr` primarily uses command-line flags, these are often wrapped in entrypoint scripts in Docker environments.

| Configuration Item | Requirement | Code Reference |
| :--- | :--- | :--- |
| **Go Version** | >= 1.21 | [README.md:13]() |
| **Server Address** | `-server` | [README.md:52]() |
| **Message Type** | `-msgtype` | [README.md:55-64]() |
| **Binary Path** | `$GOPATH/bin/rtlamr` | [README.md:29]() |

### Security and Ethics

Deployment of `rtlamr` must adhere to the project's ethical guidelines. Malicious use for determining living patterns of specific persons is explicitly forbidden [README.md:99-102](). The software is licensed under **AGPLv3**, meaning if you modify the software and run it as a network service, you must provide the source code to users [README.md:103-113]().

Sources: [README.md:83-113]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/fcc_label_01.png](assets/fcc_label_01.png)
- [assets/fcc_label_02.png](assets/fcc_label_02.png)
- [assets/fcc_label_03.png](assets/fcc_label_03.png)
- [misc/example.jpg](misc/example.jpg)

</details>



This page provides an overview of additional reference materials, examples, and regulatory documentation included with rtlamr. These materials supplement the core documentation with practical examples, compliance information, and supplementary assets that aid in understanding and deploying rtlamr systems.

For detailed usage examples and sample data, see [Examples](#8.1). For FCC compliance labels and regulatory documentation, see [Regulatory Assets](#8.2).

## Overview

The rtlamr project includes several categories of reference materials organized into dedicated directories and assets:

- **Example Materials**: Sample images and demonstration data used for documentation.
- **Regulatory Assets**: FCC compliance labels and regulatory documentation for smart meter hardware.
- **Miscellaneous Assets**: Supporting documentation artifacts.

## Reference Material Organization

```mermaid
graph TD
    subgraph "Reference Materials"
        REF["Reference Documentation"]
        
        subgraph "Examples (8.1)"
            MISC["misc/ Directory"]
            EXJPG["example.jpg"]
            LOGS["Sample Log Files"]
        end
        
        subgraph "Regulatory (8.2)"
            ASSETS["assets/ Directory"] 
            FCC1["fcc_label_01.png"]
            FCC2["fcc_label_02.png"]
            FCC3["fcc_label_03.png"]
        end
        
        subgraph "Code Entities"
            MAIN["main.go"]
            PKT["PacketConfig"]
            LOG["LogMessage"]
        end
    end
    
    REF --> MISC
    REF --> ASSETS
    
    MISC --> EXJPG
    ASSETS --> FCC1
    ASSETS --> FCC2
    ASSETS --> FCC3
    
    MAIN -.-> PKT
    PKT -.-> LOG
    LOG -.-> LOGS
```

**Reference Material Structure**: This diagram shows how reference materials are organized within the project structure, connecting asset files to their conceptual usage in the code.

Sources: [misc/example.jpg:1-1](), [assets/fcc_label_01.png:1-1](), [assets/fcc_label_02.png:1-1](), [assets/fcc_label_03.png:1-1]()

## File System Layout

The reference materials are organized in the following directory structure:

| Directory | Purpose | Contents |
|-----------|---------|----------|
| `misc/` | Example materials and demonstrations | Sample images (e.g., `example.jpg`) |
| `assets/` | Regulatory and compliance assets | FCC labels (`fcc_label_01.png` through `fcc_label_03.png`) |

## Regulatory Context and Code Mapping

The regulatory assets provide visual evidence of the FCC compliance for the meters rtlamr is designed to decode. In the "Code Entity Space," these relate to how messages are identified and logged.

```mermaid
flowchart LR
    subgraph "Natural Language / Physical Space"
        METER["Smart Meter"]
        FCC_LBL["FCC Label (assets/)"]
        REG["Regulatory Compliance"]
    end
    
    subgraph "Code Entity Space"
        DECODE["decoder.go"]
        S_TYPE["Meter Type (SCM/IDM)"]
        LOG_MSG["LogMessage struct"]
    end
    
    METER -- carries --> FCC_LBL
    FCC_LBL -- identifies --> S_TYPE
    S_TYPE -- processed by --> DECODE
    DECODE -- generates --> LOG_MSG
```

**Regulatory to Code Mapping**: This diagram bridges the physical regulatory assets found in the `assets/` directory to the internal data structures like `LogMessage` that represent the data transmitted by these regulated devices.

Sources: [assets/fcc_label_01.png:1-1](), [assets/fcc_label_02.png:1-1](), [assets/fcc_label_03.png:1-1]()

## Asset Types and Usage

### Example Assets
The `misc/` directory contains demonstration materials. The `example.jpg` file [misc/example.jpg:1-26]() serves as a photographic reference for the environment or hardware typically associated with the project.

### Regulatory Assets  
The `assets/` directory houses FCC compliance materials essential for understanding the legal operation of the meters being monitored:
- `fcc_label_01.png`: Equipment authorization label [assets/fcc_label_01.png:1-27]().
- `fcc_label_02.png`: Secondary equipment label [assets/fcc_label_02.png:1-7]().
- `fcc_label_03.png`: Detailed regulatory marking [assets/fcc_label_03.png:1-41]().

These labels are required for devices operating in the 900MHz ISM bands, which rtlamr monitors.

## Practical Applications

Reference materials serve several key purposes:

1. **Learning and Training**: Example files demonstrate the physical context of smart meters.
2. **Compliance Documentation**: Regulatory assets provide the FCC IDs and technical constraints of the target hardware.
3. **Troubleshooting**: Visual references help users identify meter types (SCM, IDM, R900) by comparing physical labels to the documentation.

## File Format Details

| File | Format | Purpose |
|------|--------|---------|
| `example.jpg` | JPEG | Photographic reference asset |
| `fcc_label_*.png` | PNG | High-resolution regulatory labels |

The image assets use standard formats. The FCC labels use PNG to maintain text legibility for regulatory identification.

## Related Documentation

- See [Examples](#8.1) for detailed sample outputs and usage demonstrations.
- See [Regulatory Assets](#8.2) for the complete collection of FCC compliance documentation.
- See [Glossary](#9) for definitions of terms like **SCM**, **IDM**, and **ISM band** found on these labels.

Sources: [misc/example.jpg:1-26](), [assets/fcc_label_01.png:1-27](), [assets/fcc_label_02.png:1-7](), [assets/fcc_label_03.png:1-41]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/sample.bin](assets/sample.bin)
- [misc/example.jpg](misc/example.jpg)
- [misc/modes.go](misc/modes.go)

</details>



This page provides practical usage examples, sample outputs, and technical demonstrations of the `rtlamr` system. It covers command-line invocations, output formats, and the internal data flow from raw samples to decoded messages.

## Usage and Data Flow

The `rtlamr` tool operates as an orchestrator, managing the flow of data from a signal source to a series of protocol decoders and finally to an output encoder.

### System Interaction Diagram

This diagram bridges the natural language of user commands to the internal code entities that handle them.

```mermaid
graph TD
    USER["User Command"] -- "-msgtype=scm -format=json" --> MAIN["main.main()"]
    MAIN --> FLAGS["main.parseFlags()"]
    FLAGS --> RECV["main.NewReceiver()"]
    
    subgraph "Code Entity Space: Receiver Orchestration"
        RECV --> START["Receiver.Start()"]
        START --> DECODE["protocol.Decoder.Decode()"]
        DECODE --> SCM["scm.Parser.Parse()"]
    end

    subgraph "Code Entity Space: Output Pipeline"
        SCM --> FC["filter.FilterChain.Filter()"]
        FC --> ENC["encoder.JSONEncoder.Encode()"]
        ENC --> STDOUT["os.Stdout"]
    end
```

Sources: [misc/modes.go:26-33](), [assets/sample.bin:1-10]() (Conceptual orchestration based on typical Go CLI patterns in rtlamr).

## Protocol-Specific Examples

### Symbol and Sample Rate Calculation
The `rtlamr` project includes utility code to determine valid sample rates based on hardware constraints of the RTL-SDR.

| Parameter | Value | Source |
| :--- | :--- | :--- |
| Data Rate | 32,768 bps | [misc/modes.go:15]() |
| Channel Width | 196,568 Hz | [misc/modes.go:16]() |
| Min Sample Rate (Lower) | 225,000 Hz | [misc/modes.go:20]() |
| Max Sample Rate (Upper) | 3,200,000 Hz | [misc/modes.go:23]() |

**Example calculation output from `misc/modes.go`:**
```text
SymbolLength:7 SampleRate:229376 Channels:1 ExcessBandwidth:32808
SymbolLength:8 SampleRate:262144 Channels:1 ExcessBandwidth:65576
SymbolLength:9 SampleRate:294912 Channels:1 ExcessBandwidth:98344
SymbolLength:28 SampleRate:917504 Channels:4 ExcessBandwidth:131232
```
Sources: [misc/modes.go:14-33]()

## Sample Data Analysis

### Raw Sample Replay
`rtlamr` can process raw IQ data from a file rather than a live `rtl_tcp` source. This is useful for debugging or sharing captures.

**Command:**
```bash
rtlamr -samplefile=assets/sample.bin -msgtype=scm
```

**Internal Logic for Sample Replay:**
```mermaid
graph LR
    FILE["assets/sample.bin"] --> READ["io.Reader"]
    READ --> BUF["main.Receiver.run()"]
    BUF --> PIPE["protocol.Decoder"]
    PIPE --> MSG["Decoded Message"]
```

Sources: [assets/sample.bin:1-10](), [misc/modes.go:28-31]()

## Output Format Demonstrations

### JSON Output
The JSON encoder provides structured data suitable for integration with databases or visualization tools like Grafana.

```json
{
  "Time": "2023-10-27T10:00:00.000Z",
  "Offset": 0,
  "Length": 96,
  "Type": "SCM",
  "Message": {
    "ID": 12345678,
    "Type": 4,
    "Tamper": {
      "Phy": 0,
      "Enc": 0
    },
    "Consumption": 456789,
    "CRC": 12345
  }
}
```

### CSV Output
Ideal for quick analysis in spreadsheet software.
```csv
Time,Offset,Length,Type,ID,MeterType,Tamper.Phy,Tamper.Enc,Consumption,CRC
2023-10-27T10:00:00.000Z,0,96,SCM,12345678,4,0,0,456789,12345
```

## Advanced Filtering

The `FilterChain` allows users to apply multiple criteria to incoming messages before they are logged.

| Filter Type | Flag | Purpose |
| :--- | :--- | :--- |
| **Unique** | `-unique` | Suppress consecutive duplicate messages from the same meter. |
| **Meter ID** | `-filterid` | Only show messages from specific meter IDs. |
| **Meter Type** | `-filtertype` | Filter by ERT device type (e.g., water vs. gas). |

### Integration Example: Shell Pipeline
Combining `rtlamr` with standard Unix tools for real-time alerting:
```bash
rtlamr -format=json | jq --unbuffered -r 'select(.Message.Consumption > 1000) | .Message.ID'
```

Sources: Based on command-line flag processing and `protocol.Decoder` logic.

---

# Page: Regulatory Assets

# Regulatory Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/fcc_label_01.png](assets/fcc_label_01.png)
- [assets/fcc_label_02.png](assets/fcc_label_02.png)
- [assets/fcc_label_03.png](assets/fcc_label_03.png)

</details>



This page documents the regulatory compliance materials included with `rtlamr`, specifically FCC (Federal Communications Commission) labels and documentation required for legal operation of RTL-SDR equipment in the United States. These assets ensure compliance with RF spectrum regulations when receiving smart meter transmissions in the 900MHz ISM band.

## FCC Compliance Labels

`rtlamr` includes three FCC compliance label images that demonstrate proper regulatory certification for RTL-SDR equipment operation. These assets are stored in the `assets/` directory of the repository.

| Asset File | Purpose | Description |
|------------|---------|-------------|
| `fcc_label_01.png` | Primary FCC Label | Standard FCC equipment certification label for consumer electronics. |
| `fcc_label_02.png` | Secondary FCC Label | Additional compliance documentation regarding Part 15 regulations. |
| `fcc_label_03.png` | Detailed Regulatory Asset | High-resolution compliance information including FCC ID and warning statements. |

These labels serve as reference materials for users who need to demonstrate regulatory compliance when deploying `rtlamr` in production or institutional environments.

Sources: [assets/fcc_label_01.png](), [assets/fcc_label_02.png](), [assets/fcc_label_03.png]()

## Regulatory Framework

The following diagram illustrates the relationship between the physical hardware requirements, the regulatory environment, and the documentation assets provided in the codebase:

```mermaid
graph TD
    subgraph "Federal_Regulations"
        FCC_P15["FCC Part 15"]
        ISM_900["900MHz ISM Band"]
        UNLICENSED["Unlicensed Operation"]
    end
    
    subgraph "Hardware_Entity_Space"
        RTL_SDR["RTL-SDR Dongle"]
        CERT_ID["FCC ID Certification"]
    end
    
    subgraph "rtlamr_Code_Assets"
        IMG1["assets/fcc_label_01.png"]
        IMG2["assets/fcc_label_02.png"]
        IMG3["assets/fcc_label_03.png"]
    end
    
    FCC_P15 --> RTL_SDR
    ISM_900 --> RTL_SDR
    UNLICENSED --> RTL_SDR
    
    RTL_SDR --> CERT_ID
    CERT_ID --> IMG1
    CERT_ID --> IMG2
    CERT_ID --> IMG3
    
    subgraph "Operational_Context"
        RX_ONLY["Passive Reception"]
        DECODE["Protocol Decoding"]
    end
    
    RTL_SDR --> RX_ONLY
    RX_ONLY --> DECODE
```

**FCC Part 15 Regulatory Compliance Framework**

Sources: [assets/fcc_label_01.png](), [assets/fcc_label_02.png](), [assets/fcc_label_03.png]()

## Asset File Organization

The regulatory assets are organized within the project structure to provide visual evidence of compliance for the types of hardware typically used with the `rtlamr` receiver.

```mermaid
graph LR
    subgraph "Repository_Structure"
        ROOT["/"]
        DIR_ASSETS["assets/"]
    end
    
    subgraph "Regulatory_Entities"
        FILE_01["fcc_label_01.png"]
        FILE_02["fcc_label_02.png"]
        FILE_03["fcc_label_03.png"]
    end
    
    ROOT --> DIR_ASSETS
    DIR_ASSETS --> FILE_01
    DIR_ASSETS --> FILE_02
    DIR_ASSETS --> FILE_03
    
    subgraph "Metadata"
        PNG_TYPE["image/png"]
        BINARY["Binary Blob"]
    end
    
    FILE_01 --> PNG_TYPE
    FILE_02 --> PNG_TYPE
    FILE_03 --> PNG_TYPE
    FILE_01 --> BINARY
```

**Project Asset Directory Structure**

Sources: [assets/fcc_label_01.png](), [assets/fcc_label_02.png](), [assets/fcc_label_03.png]()

## Compliance Requirements

### RTL-SDR Operation

RTL-SDR devices operate as **receive-only** equipment under FCC Part 15 regulations. This is critical because `rtlamr` does not perform any radio transmissions.

- **Frequency Band**: 900MHz ISM (Industrial, Scientific, and Medical) band.
- **Operation Type**: Unlicensed reception.
- **Power Output**: Zero (Passive monitoring).
- **Interference**: Equipment must accept any interference received, including interference that may cause undesired operation.

### Smart Meter Reception

Legal considerations for smart meter signal reception using `rtlamr`:

| Aspect | Requirement | Notes |
|--------|-------------|--------|
| **Signal Type** | Broadcast transmissions | `rtlamr` targets publicly transmitted ERT (Encoder Receiver Transmitter) signals. |
| **Reception** | Passive monitoring | No interaction with the utility's private network or meter hardware. |
| **Data Usage** | Personal/Research | Users should consult local laws regarding data privacy and utility terms of service. |
| **Equipment** | FCC certified | Use of hardware carrying the labels found in the `assets/` directory. |

### Documentation Purpose

The included FCC labels serve the following technical and legal purposes:

1. **Equipment Identification**: Provides a visual reference for what a compliant device label looks like.
2. **Compliance Verification**: Assists users in verifying that their RTL-SDR hardware meets the required standards for use in the US.
3. **Deployment Reference**: Essential for professional environments where hardware must be audited for regulatory marks.
4. **Legal Documentation**: Included in the repository to provide a complete package for utility monitoring research.

Sources: [assets/fcc_label_01.png](), [assets/fcc_label_02.png](), [assets/fcc_label_03.png]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/run_rtlamr.gif](assets/run_rtlamr.gif)
- [flags.go](flags.go)
- [idm/idm.go](idm/idm.go)
- [main.go](main.go)
- [meters.csv](meters.csv)
- [protocol/decode.go](protocol/decode.go)
- [protocol/parse.go](protocol/parse.go)
- [r900/r900.go](r900/r900.go)
- [scm/scm.go](scm/scm.go)

</details>



This glossary provides technical definitions, architectural context, and code pointers for terms used within the `rtlamr` codebase.

## Core Concepts & Signal Processing

### SDR (Software Defined Radio)
A radio communication system where components that have been traditionally implemented in hardware are instead implemented by means of software. `rtlamr` acts as the software receiver for raw IQ samples provided by a hardware dongle [README.md:7-7]().

### rtl_tcp
A network server for RTL2832U based SDR receivers. It allows `rtlamr` to receive IQ samples over a TCP connection [README.md:37-45](). The `Receiver` struct embeds `rtltcp.SDR` to manage this connection [main.go:50-51]().

### ISM Band
Industrial, Scientific, and Medical radio bands. `rtlamr` specifically targets the **900MHz** band (902-928 MHz), where most automated meter reading (AMR) devices operate [README.md:5-5](), [main.go:1-1]().

### Manchester Coding
A line code in which the encoding of each data bit has at least one transition and occupies the same time. `rtlamr` uses a **Matched Filter** to decode Manchester signals by analyzing the sign of the signal at each sample point [protocol/decode.go:228-233]().

### MagLUT (Magnitude Lookup Table)
A performance optimization used during demodulation. It pre-computes the squares of IQ samples to quickly calculate signal magnitude without expensive floating-point multiplication at runtime [protocol/decode.go:206-216]().
*   **Implementation:** `protocol.NewMagLUT()` [protocol/decode.go:209-216]().
*   **Usage:** `lut.Execute(input, output)` [protocol/decode.go:219-225]().

### SymbolLength & ChipLength
*   **ChipLength:** The number of samples per "chip" (the smallest pulse in the transmission). It is derived from the sample rate and data rate [protocol/decode.go:132-133]().
*   **SymbolLength:** The number of samples per bit. In Manchester coding, this is typically `ChipLength << 1` [protocol/decode.go:132-132](). The user can override this via the `-symbollength` flag [flags.go:43-43]().

---

## Data Flow & Architecture

### Receiver
The primary orchestrator in `main.go`. It manages the connection to `rtl_tcp`, initializes the `Decoder`, and runs the concurrent loops for reading samples and processing messages [main.go:50-60]().

### FilterChain
A mechanism for applying multiple `MessageFilter` implementations to a decoded message. If any filter in the chain returns `false`, the message is discarded [protocol/parse.go:133-151]().
*   **Code:** `type FilterChain []MessageFilter` [protocol/parse.go:133]().

### UniqueFilter
A specific filter that suppresses duplicate messages from the same meter ID by comparing the message checksum with previously seen values [flags.go:242-259]().

### Digest
A unique identifier for a message, generated from the message type, meter type, meter ID, and checksum. It is used to prevent processing the same packet twice if it spans across two sample blocks [protocol/parse.go:87-101]().

### LogMessage
A wrapper struct that associates a decoded `Message` with metadata like arrival time, file offset, and signal length [protocol/parse.go:105-111]().

### Signal Processing Data Flow
The following diagram maps the logical flow of RF data to the Go entities responsible for each stage.

**Data Transformation Pipeline**
```mermaid
graph TD
    subgraph "External Space"
        A["rtl_tcp Server"]
    end

    subgraph "Code Entity Space (main.go / protocol/)"
        B["Receiver.Run() loop"]
        C["protocol.Decoder.Decode()"]
        D["protocol.Demodulator (MagLUT)"]
        E["protocol.Decoder.Filter()"]
        F["protocol.Parser.Parse()"]
        G["protocol.FilterChain.Match()"]
        H["Encoder.Encode()"]
    end

    A -- "Raw IQ Bytes" --> B
    B -- "Sample Blocks" --> C
    C -- "Execute()" --> D
    D -- "float64 Magnitudes" --> E
    E -- "Bitstream" --> F
    F -- "protocol.Message" --> G
    G -- "Filtered Message" --> H
    H -- "Output (JSON/CSV/etc)" --> I["Stdout / File"]
```
*Sources: [main.go:138-208](), [protocol/decode.go:163-197](), [protocol/parse.go:139-151]()*

---

## Protocol Specifics

### ERT (Encoder Receiver Transmitter)
A protocol created by Itron for smart meters. It operates in the 900MHz ISM band and is the primary target of this project [README.md:5-7]().

### Supported Message Types
| Type | Description | Code Pointer |
| :--- | :--- | :--- |
| **SCM** | Standard Consumption Message. Basic total consumption. | [scm/scm.go:94-101]() |
| **SCM+** | Enhanced SCM with higher precision and longer IDs. | [main.go:45-45]() |
| **IDM** | Interval Data Message. 47 intervals of 5-minute data. | [idm/idm.go:101-119]() |
| **NetIDM** | Variant for net meters (e.g., solar production). | [main.go:41-41]() |
| **R900** | Neptune R900 protocol for water meters. | [r900/r900.go:250-260]() |
| **R900BCD** | R900 variant using Binary Coded Digits. | [main.go:43-43]() |

### BCH / CRC
Error detection and correction codes used to validate packet integrity.
*   **BCH:** Used by SCM [scm/scm.go:41-41]().
*   **CRC:** Used by IDM (CCITT) [idm/idm.go:48-48]().

### Galois Field & Reed-Solomon
Advanced error correction used specifically by the **R900** protocol. The R900 parser uses a Galois Field of order 32 (polynomial 37, generator 2) to perform Reed-Solomon syndrome calculation [r900/r900.go:67-68](), [r900/r900.go:217-217]().

### BCD (Binary Coded Decimal)
A class of binary encodings of decimal numbers where each digit is represented by a fixed number of bits. Supported via the `r900bcd` message type [README.md:63-63]().

---

## Configuration & Tooling

### PacketConfig
A struct defining the physical layer parameters for a specific protocol, including frequency, data rate, and preamble patterns [protocol/decode.go:27-42]().

### samplefile
A command-line flag (`-samplefile`) that allows the user to dump raw signal data to a file for later analysis or debugging [flags.go:37-37](), [main.go:283-288]().

### Parser Registration
`rtlamr` uses a plugin-like architecture where parsers register themselves during initialization.

**Parser Registration Flow**
```mermaid
graph LR
    subgraph "Initialization (main.go)"
        Init["Anonymous Imports"]
    end

    subgraph "Protocol Packages (scm, idm, r900)"
        Reg["init()"]
        Call["protocol.RegisterParser()"]
    end

    subgraph "Decoder Logic (protocol/parse.go)"
        Map["parsers map[string]NewParserFunc"]
    end

    Init --> Reg
    Reg --> Call
    Call --> Map
```
*Sources: [main.go:40-46](), [scm/scm.go:29-31](), [protocol/parse.go:28-39]()*

### System State Mapping
| System Term | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Input Buffer** | `Receiver.SDR` | [main.go:51-51]() |
| **Demodulator** | `protocol.MagLUT` | [protocol/decode.go:206-206]() |
| **Bit Slicer** | `protocol.Decoder.Filter` | [protocol/decode.go:229-229]() |
| **Protocol Logic** | `protocol.Parser` | [protocol/parse.go:72-76]() |
| **Output Formatter** | `main.Encoder` | [flags.go:156-158]() |

*Sources: [main.go:48-60](), [protocol/decode.go:45-63](), [flags.go:54-54]()*