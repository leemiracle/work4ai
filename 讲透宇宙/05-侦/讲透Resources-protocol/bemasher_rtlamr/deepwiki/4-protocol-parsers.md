<!-- source: DeepWiki mcp.deepwiki.com · repo bemasher/rtlamr · page 4 Protocol Parsers · fetched 2026-11-16 -->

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

