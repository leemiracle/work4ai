<!-- source: DeepWiki mcp.deepwiki.com · repo robertdavidgraham/masscan · page 5 Banner Grabbing and Protocol Parsing · fetched 2026-11-19 -->

# Banner Grabbing and Protocol Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/masscan-app.c](src/masscan-app.c)
- [src/masscan-app.h](src/masscan-app.h)
- [src/proto-banner1.c](src/proto-banner1.c)
- [src/proto-banner1.h](src/proto-banner1.h)

</details>



## Purpose and Scope

This document describes Masscan's banner grabbing and protocol parsing subsystem, which identifies and extracts information from application layer protocols during scanning operations. Banner grabbing occurs after port discovery, where Masscan attempts to identify the service running on an open port and collect identifying information about it.

The system described here is responsible for:
- Identifying application protocols based on initial response patterns
- Parsing protocol-specific data to extract meaningful information
- Managing the state of banner grabbing connections
- Integrating with Masscan's asynchronous scanning architecture

For details on how banner data is reported in output files, see [Output and Reporting](#6). For information about how network connections are established, see [Network Interface Management](#4).

## Architecture Overview

The banner grabbing subsystem consists of three main components: the protocol identification system, protocol-specific parsers, and the connection state management system. These components work together to identify and extract meaningful information from network services.

```mermaid
flowchart TD
    subgraph "Banner Grabbing System"
        Banner1["Banner1 Structure"] --> SMACK["SMACK Pattern Matcher"]
        Banner1 --> ProtocolParsers["Protocol Parsers"]
        Banner1 --> PayloadTable["Protocol Payloads Table"]
        
        SMACK --> |"Identifies Protocol"| PatternList["Pattern List (patterns[])"]
        ProtocolParsers --> |"Contains"| HTTP["HTTP Parser"]
        ProtocolParsers --> |"Contains"| SSL["SSL Parser"]
        ProtocolParsers --> |"Contains"| SSH["SSH Parser"]
        ProtocolParsers --> |"Contains"| SMB["SMB Parser"]
        ProtocolParsers --> |"Contains"| OtherParsers["Other Parsers..."]
    end
    
    RawData["Raw Network Data"] --> |"banner1_parse()"| SMACK
    SMACK --> |"Protocol identified"| ProtocolParsers
    ProtocolParsers --> BannerOutput["Banner Output"]
```

The core structure `Banner1` manages all aspects of banner grabbing and contains references to protocol patterns and parsers. During scanning, when a response is received from a target, the `banner1_parse()` function is called to process the data, first identifying the protocol and then extracting relevant information.

Sources: [src/proto-banner1.h:22-45](), [src/proto-banner1.c:495-636](), [src/proto-banner1.c:113-325]()

## System Initialization

The banner grabbing system is initialized by the `banner1_create()` function, which sets up the pattern matcher and registers parsers for various protocols.

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant Banner1 as "banner1_create()"
    participant SMACK as "SMACK Pattern Matcher"
    participant Parsers as "Protocol Parsers"
    
    Main->>Banner1: Call to initialize
    Banner1->>SMACK: smack_create("banner1", SMACK_CASE_INSENSITIVE)
    loop For each protocol pattern
        Banner1->>SMACK: smack_add_pattern(pattern, length, id, is_anchored)
    end
    Banner1->>SMACK: smack_compile()
    
    loop For each protocol port
        Banner1->>Parsers: Register parser for port (e.g., HTTP on 80, SSL on 443)
    end
    
    loop For each protocol parser
        Banner1->>Parsers: Call init function (e.g., banner_http.init())
    end
    
    Banner1-->>Main: Return initialized Banner1 structure
```

The initialization process:
1. Creates a `Banner1` structure
2. Initializes the SMACK pattern matcher with protocol identification patterns
3. Associates protocol parsers with their standard ports (e.g., HTTP on port 80)
4. Initializes each protocol parser

Sources: [src/proto-banner1.c:495-636]()

## Protocol Identification

Masscan uses pattern matching to identify protocols from the first few bytes of a connection response. This is handled by the SMACK pattern matcher, which is configured with patterns for various protocols.

### Pattern Matching System

The protocol identification system uses a table of patterns defined in `patterns[]` array:

```
struct Patterns {
    const char *pattern;        // String pattern to match
    unsigned pattern_length;    // Length of the pattern
    unsigned id;                // Protocol ID when matched
    unsigned is_anchored;       // Whether pattern must match at beginning
    unsigned extra;             // Additional protocol-specific flags
};
```

For example, HTTP is identified by the pattern "HTTP/1.", SSH by "SSH-1." or "SSH-2.", and SSL by various binary patterns that match SSL handshake messages.

Sources: [src/proto-banner1.c:34-106](), [src/proto-banner1.h:310-333]()

### Protocol Identification Process

```mermaid
flowchart TD
    Start["Receive Data"] --> FirstPass["First Pass Processing"]
    FirstPass --> ProtoCheck{"Protocol Already\nIdentified?"}
    
    ProtoCheck -->|"No (PROTO_NONE or PROTO_HEUR)"| SmackSearch["SMACK Search for Pattern"]
    ProtoCheck -->|"Yes"| SpecificParser["Call Protocol-Specific Parser"]
    
    SmackSearch --> MatchFound{"Pattern Match\nFound?"}
    MatchFound -->|"No"| StoreHeur["Store as Heuristic Data"]
    MatchFound -->|"Yes"| SetProto["Set app_proto to Matched Protocol"]
    
    SetProto --> ReProcess["Reprocess Data with Protocol Parser"]
    ReProcess --> SpecificParser
    
    SpecificParser --> Done["Processing Complete"]
```

When data is received:
1. If the protocol is not yet identified (state is `PROTO_NONE` or `PROTO_HEUR`), the SMACK matcher searches for protocol patterns
2. If a pattern is matched, the protocol is identified and the state is updated
3. The data is then passed to the appropriate protocol-specific parser
4. If no pattern matches, the data is stored for later identification when more data arrives

Sources: [src/proto-banner1.c:113-186]()

## Banner Parsing Flow

Once a protocol is identified, banner parsing follows this general flow:

```mermaid
flowchart TD
    Start["Banner1_parse() Called"] --> ProtocolCheck{"Check Protocol\nState"}
    
    ProtocolCheck -->|"PROTO_NONE/PROTO_HEUR"| IdentifyProtocol["Identify Protocol\nvia Pattern Matching"]
    ProtocolCheck -->|"Known Protocol"| SpecificParser["Call Protocol-Specific Parser"]
    
    IdentifyProtocol --> ProtocolMatch{"Pattern\nMatched?"}
    ProtocolMatch -->|"No"| StoreBuffer["Store in Buffer\nfor Later Matching"]
    ProtocolMatch -->|"Yes"| UpdateState["Update Protocol State"]
    
    UpdateState --> ReprocessBuffer["Reprocess Any\nBuffered Data"]
    ReprocessBuffer --> SpecificParser
    
    SpecificParser --> HTTP["HTTP Parser"]
    SpecificParser --> SSL["SSL Parser"]
    SpecificParser --> SSH["SSH Parser"]
    SpecificParser --> SMB["SMB Parser"]
    SpecificParser --> Other["Other Parsers..."]
    
    HTTP --> Extract["Extract Protocol-Specific\nInformation"]
    SSL --> Extract
    SSH --> Extract
    SMB --> Extract
    Other --> Extract
    
    Extract --> AddOutput["Add to Banner Output"]
    
    AddOutput --> Done["Return"]
```

The `banner1_parse()` function handles this flow, delegating to protocol-specific parsers once a protocol is identified.

Sources: [src/proto-banner1.c:113-325]()

## Protocol-Specific Parsers

Each supported protocol has a dedicated parser that extracts relevant information. These parsers are implemented as `ProtocolParserStream` structures:

```c
struct ProtocolParserStream {
    const char *name;           // Name of the parser
    unsigned port;              // Default port
    const void *hello;          // Initial probe message
    size_t hello_length;        // Length of hello message
    enum StreamFlags flags;     // Parser flags
    int (*selftest)(void);      // Self-test function
    void *(*init)(struct Banner1 *); // Initialization function
    void (*parse)(...);         // Main parsing function
    void (*cleanup)(...);       // Cleanup function
    void (*transmit_hello)(...); // Function to send hello message
    struct ProtocolParserStream *next; // For linked list of parsers
};
```

The protocol parsers are registered in the `Banner1` structure and are called when their specific protocol is identified.

### Main Protocol Parsers

Masscan includes parsers for many common protocols, including:

| Protocol | Description | Key Information Extracted |
|----------|-------------|---------------------------|
| HTTP     | Web server protocol | Server header, title, HTML content |
| SSL/TLS  | Secure communications | Certificate details, SSL version |
| SSH      | Secure Shell | SSH version, server software |
| SMB      | Windows file sharing | Server information, domain |
| FTP      | File Transfer Protocol | Server banner, version |
| SMTP     | Simple Mail Transfer | Server version, greeting |
| Telnet   | Remote terminal | Login banner |
| RDP      | Remote Desktop | Server details |
| VNC      | Virtual Network Computing | Version information |
| Memcached | Memory caching system | Server statistics |

Sources: [src/proto-banner1.c:187-316](), [src/proto-banner1.h:277-303]()

## Connection State Management

Banner grabbing connections maintain state through the `StreamState` structure:

```c
struct StreamState {
    unsigned state;             // Current parse state
    unsigned remaining;         // Remaining bytes to process
    unsigned short port;        // Port number
    unsigned short app_proto;   // Identified protocol
    unsigned is_sent_sslhello:1; // Flag for SSL hello status
    struct BannerBase64 base64; // For base64 decoding
    
    union {
        struct SSLRECORD ssl;   // SSL-specific state
        struct VNCSTUFF vnc;    // VNC-specific state
        struct FTPSTUFF ftp;    // FTP-specific state
        // Other protocol-specific states...
    } sub;
};
```

This structure maintains both general connection state and protocol-specific state (in the `sub` union), allowing parsers to resume where they left off when more data arrives.

Sources: [src/proto-banner1.h:244-264]()

## Protocol Payloads and Probes

For active banner grabbing, Masscan sends protocol-specific probe messages to elicit responses from services. These probes are defined in the `ProtocolParserStream` structures:

```mermaid
flowchart TD
    subgraph "Banner1 Structure"
        PayloadTable["payloads.tcp[port]"]
    end
    
    subgraph "Protocol Probes"
        HTTP_Probe["HTTP: GET / HTTP/1.1\r\n\r\n"]
        SSL_Probe["SSL: Client Hello"]
        SSH_Probe["SSH: No initial probe"]
        Other_Probes["Other Protocol Probes"]
    end
    
    PayloadTable -->|"Port 80"| HTTP_Parser["HTTP Parser"]
    PayloadTable -->|"Port 443"| SSL_Parser["SSL Parser"]
    PayloadTable -->|"Port 22"| SSH_Parser["SSH Parser"]
    PayloadTable -->|"Other Ports"| Other_Parsers["Other Parsers"]
    
    HTTP_Parser -->|"hello field"| HTTP_Probe
    SSL_Parser -->|"hello field"| SSL_Probe
    SSH_Parser -->|"hello field"| SSH_Probe
    Other_Parsers -->|"hello field"| Other_Probes
```

The probe messages are registered during initialization in the `banner1_create()` function, which associates parsers with specific ports.

Sources: [src/proto-banner1.c:330-469](), [src/proto-banner1.c:522-608]()

## Protocol Enumeration and Naming

Protocols are identified by enum values defined in `ApplicationProtocol`:

```c
enum ApplicationProtocol {
    PROTO_NONE,        // No protocol identified
    PROTO_HEUR,        // In heuristic identification mode
    PROTO_SSH1,        // SSH version 1
    PROTO_SSH2,        // SSH version 2
    PROTO_HTTP,        // HTTP protocol
    PROTO_FTP,         // File Transfer Protocol
    // ... many more protocols
};
```

These enum values are used throughout the banner grabbing system to identify which protocol a connection is using, and to tag the banner data appropriately in the output.

Sources: [src/masscan-app.h:8-49](), [src/masscan-app.c:8-57]()

## Integration with Main Scanning Process

The banner grabbing system integrates with Masscan's main scanning process as follows:

```mermaid
sequenceDiagram
    participant Scanner as "Main Scanner"
    participant Adapter as "Network Adapter"
    participant RxThread as "Receive Thread"
    participant BannerSys as "Banner System"
    participant Output as "Output System"
    
    Scanner->>Adapter: Send SYN Packet
    Adapter-->>RxThread: Receive SYN-ACK
    RxThread->>Scanner: Report Open Port
    
    alt Banner Grabbing Enabled
        Scanner->>Adapter: Complete TCP Handshake
        Scanner->>Adapter: Send Protocol Probe
        Adapter-->>RxThread: Receive Banner Response
        RxThread->>BannerSys: banner1_parse(data)
        BannerSys->>BannerSys: Identify Protocol
        BannerSys->>BannerSys: Parse Protocol Data
        BannerSys->>Output: Report Banner Results
    end
```

When a port is found open and banner grabbing is enabled:
1. Masscan completes the TCP connection
2. It sends an appropriate protocol probe for the port
3. When a response is received, it's passed to `banner1_parse()`
4. The identified protocol and extracted information are reported in the output

Sources: [src/proto-banner1.c:113-325]()

## Adding New Protocol Support

To add support for a new protocol, you need to:

1. Add a new protocol enum value in `ApplicationProtocol`
2. Create a protocol parser structure (`ProtocolParserStream`)
3. Implement the parser's initialization and parsing functions
4. Add protocol identification patterns to the `patterns[]` array
5. Register the parser in `banner1_create()`

This extensible architecture allows Masscan to be easily extended with support for additional protocols.

Sources: [src/proto-banner1.c:495-636](), [src/proto-banner1.c:34-106]()

## Self-Testing Mechanism

The banner grabbing system includes a self-testing mechanism that verifies the correct functionality of the system. The `banner1_selftest()` function tests the core functionality, and each protocol parser typically includes its own self-test function.

These tests ensure that protocol identification and parsing work correctly, particularly after code changes.

Sources: [src/proto-banner1.c:705-842]()

## Conclusion

The banner grabbing and protocol parsing subsystem is a core component of Masscan that provides rich information about services running on open ports. Its modular architecture supports many common protocols and can be extended to support additional ones.

The system's integration with Masscan's asynchronous scanning architecture allows for efficient banner grabbing without sacrificing scanning speed, making it a powerful tool for network reconnaissance and service identification.

---

