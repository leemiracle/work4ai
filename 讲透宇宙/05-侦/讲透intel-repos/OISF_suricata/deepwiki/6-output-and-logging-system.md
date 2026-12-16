<!-- source: DeepWiki mcp.deepwiki.com · repo OISF/suricata · page 6 Output and Logging System · fetched 2026-11-19 -->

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

