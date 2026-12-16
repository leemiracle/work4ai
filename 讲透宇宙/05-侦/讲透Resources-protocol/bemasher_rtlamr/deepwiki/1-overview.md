<!-- source: DeepWiki mcp.deepwiki.com · repo bemasher/rtlamr · page 1 Overview · fetched 2026-11-16 -->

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

