<!-- source: DeepWiki mcp.deepwiki.com · repo bemasher/rtlamr · page 6 Output and Data Formats · fetched 2026-11-16 -->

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

