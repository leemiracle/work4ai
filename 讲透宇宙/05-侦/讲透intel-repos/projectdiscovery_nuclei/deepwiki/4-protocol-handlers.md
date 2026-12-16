<!-- source: DeepWiki mcp.deepwiki.com · repo projectdiscovery/nuclei · page 4 Protocol Handlers · fetched 2026-11-19 -->

# Protocol Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SYNTAX-REFERENCE.md](SYNTAX-REFERENCE.md)
- [nuclei-jsonschema.json](nuclei-jsonschema.json)
- [pkg/js/compiler/compiler.go](pkg/js/compiler/compiler.go)
- [pkg/js/compiler/init.go](pkg/js/compiler/init.go)
- [pkg/protocols/code/code.go](pkg/protocols/code/code.go)
- [pkg/protocols/code/code_test.go](pkg/protocols/code/code_test.go)
- [pkg/protocols/dns/dns.go](pkg/protocols/dns/dns.go)
- [pkg/protocols/dns/dns_test.go](pkg/protocols/dns/dns_test.go)
- [pkg/protocols/dns/dns_types.go](pkg/protocols/dns/dns_types.go)
- [pkg/protocols/dns/dns_types_test.go](pkg/protocols/dns/dns_types_test.go)
- [pkg/protocols/dns/operators.go](pkg/protocols/dns/operators.go)
- [pkg/protocols/file/operators.go](pkg/protocols/file/operators.go)
- [pkg/protocols/headless/operators.go](pkg/protocols/headless/operators.go)
- [pkg/protocols/javascript/js.go](pkg/protocols/javascript/js.go)
- [pkg/protocols/network/operators.go](pkg/protocols/network/operators.go)
- [pkg/protocols/offlinehttp/operators.go](pkg/protocols/offlinehttp/operators.go)
- [pkg/protocols/offlinehttp/operators_test.go](pkg/protocols/offlinehttp/operators_test.go)
- [pkg/protocols/protocols.go](pkg/protocols/protocols.go)
- [pkg/templates/fuzz_harness.go](pkg/templates/fuzz_harness.go)
- [pkg/templates/templates_doc.go](pkg/templates/templates_doc.go)

</details>



Protocol Handlers are the core execution units of Nuclei, enabling the engine to communicate over diverse network layers. They provide a unified interface for template execution while encapsulating protocol-specific implementation details, such as connection pooling, handshake logic, and response parsing.

## Overview

Protocol Handlers serve as the bridge between the declarative YAML template syntax and concrete network operations. Each handler translates template fields into protocol-specific requests, manages the lifecycle of those requests, and processes the resulting data through the matchers and extractors defined in the template.

Nuclei supports a wide array of protocols to ensure comprehensive security testing coverage:

- **HTTP/HTTPS**: Comprehensive web testing including raw requests, fuzzing, and pipeline mode.
- **DNS**: Record enumeration and resolver testing for A, AAAA, CNAME, MX, TXT, etc. [pkg/protocols/dns/dns.go:39-39]()
- **Network (TCP/UDP)**: Raw socket communication with hex support and multi-step interactions. [SYNTAX-REFERENCE.md:220-226]()
- **SSL/TLS**: Handshake analysis, certificate extraction, and cipher suite enumeration. [SYNTAX-REFERENCE.md:285-292]()
- **WebSocket**: Full-duplex communication testing and message frame analysis. [SYNTAX-REFERENCE.md:298-305]()
- **WHOIS**: Domain registration data retrieval. [SYNTAX-REFERENCE.md:310-318]()
- **Code**: Multi-engine execution (Python, Shell, etc.) via `gozero`. [pkg/protocols/code/code.go:64-77]()
- **JavaScript**: Embedded JS execution using the `goja` runtime and custom protocol libraries. [pkg/protocols/javascript/js.go:68-69]()
- **Headless**: Browser-based automation and DOM interaction using Chromium. [SYNTAX-REFERENCE.md:272-279]()

Sources: [pkg/protocols/protocols.go:133-143](), [SYNTAX-REFERENCE.md:5-357]()

## Core Interfaces

The protocol system relies on two primary interfaces defined in `pkg/protocols/protocols.go`. These interfaces ensure that the engine can treat different protocols polymorphically.

### The Executer Interface
The `Executer` is responsible for the high-level orchestration of a template's protocol blocks. It handles compilation of the template logic and manages the execution flow across targets.

```mermaid
classDiagram
    class Executer {
        <<interface>>
        +Compile() error
        +Requests() int
        +Execute(ctx *ScanContext) (bool, error)
        +ExecuteWithResults(ctx *ScanContext) ([]*ResultEvent, error)
    }
    note for Executer "Implemented by template executors \nthat manage protocol blocks"
```

### The Request Interface
The `Request` interface (not explicitly defined as a single named interface in the provided snippet but implemented by protocol request structs) defines how an individual request is built and executed. For example, every protocol request must implement a `Compile` and `ExecuteWithResults` logic to be compatible with the engine.

Sources: [pkg/protocols/protocols.go:48-58](), [pkg/protocols/dns/dns.go:140-145](), [pkg/protocols/code/code.go:86-90]()

## Protocol Handler Architecture

The architecture maps declarative template fields to internal Go structures. Each protocol (HTTP, DNS, Code, etc.) defines its own `Request` struct that mirrors the YAML schema.

### From Template to Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace_YAML"
        TPL["Template_YAML"]
        HTTP_B["http_block"]
        DNS_B["dns_block"]
        CODE_B["code_block"]
        JS_B["javascript_block"]
    end

    subgraph "CodeEntitySpace_Go"
        direction TB
        EO["ExecutorOptions_struct"]
        
        subgraph "Implementations"
            HR["http.Request"]
            DR["dns.Request"]
            CR["code.Request"]
            JR["javascript.Request"]
        end
    end

    TPL --> EO
    HTTP_B --> HR
    DNS_B --> DR
    CODE_B --> CR
    JS_B --> JR
    
    EO -- injected_into --> HR
    EO -- injected_into --> DR
    EO -- injected_into --> CR
    EO -- injected_into --> JR
```

Sources: [pkg/protocols/protocols.go:71-160](), [pkg/protocols/dns/dns.go:23-102](), [pkg/protocols/code/code.go:55-83](), [pkg/protocols/javascript/js.go:46-101]()

## Execution Flow

When a template is executed, the protocol handler follows a structured pipeline:

1.  **Compilation**: The `Compile()` method initializes payload generators, compiles regex matchers, and prepares protocol clients. [pkg/protocols/dns/dns.go:140-150]()
2.  **Pre-Condition Evaluation**: For protocols like `code` and `javascript`, a `pre-condition` block may be evaluated before execution. [pkg/protocols/code/code.go:68-68](), [pkg/protocols/javascript/js.go:62-62]()
3.  **Variable Evaluation**: Template variables and constants are merged into the request context. [pkg/js/compiler/compiler.go:58-61]()
4.  **Network I/O**: The handler performs the actual network operation (e.g., DNS lookup or HTTP request).
5.  **Response Transformation**: Raw responses are converted into an `InternalEvent` (DSL Map) for matching and extraction. [pkg/protocols/offlinehttp/operators.go:105-131]()

### Request Pipeline Diagram

```mermaid
sequenceDiagram
    participant E as Executer
    participant R as Request_Handler
    participant P as Payload_Generator
    participant O as Operators_Engine

    E->>R: Compile(ExecutorOptions)
    R->>P: New(Payloads)
    E->>R: ExecuteWithResults(target)
    R->>R: responseToDSLMap()
    R->>O: Match/Extract(InternalEvent)
    O-->>R: Result
    R-->>E: ResultEvent
```

Sources: [pkg/protocols/javascript/js.go:104-135](), [pkg/protocols/offlinehttp/operators.go:21-48]()

## Protocol-Specific Details

For in-depth technical documentation on each protocol's implementation, refer to the following child pages:

- **[HTTP Protocol](#4.1)**: Details on request building, methods, and the `retryablehttp` integration.
- **[DNS Protocol](#4.2)**: Details on `retryabledns` integration and support for various record types like `A`, `CNAME`, `TXT`. [pkg/protocols/dns/dns_types.go:15-53]()
- **[Network and TCP Protocol](#4.3)**: Details on raw socket communication and hex support.
- **[SSL/TLS Protocol](#4.4)**: Details on certificate metadata extraction and handshake analysis.
- **[WebSocket Protocol](#4.5)**: Details on full-duplex message frame analysis.
- **[Code and JavaScript Protocols](#4.6)**: Details on the `gozero` multi-engine execution and `goja` JS runtime with `Init` and `PreCondition` blocks. [pkg/protocols/code/code.go:64-77](), [pkg/protocols/javascript/js.go:58-69]()
- **[Headless Browser Protocol](#4.7)**: Details on Chromium-based browser automation and DOM interaction.

## Shared Resources

Protocol handlers share several critical resources managed via the `ExecutorOptions` struct:
- **Rate Limiter**: Controls the velocity of outgoing requests. [pkg/protocols/protocols.go:98-98]()
- **Interactsh Client**: Facilitates out-of-band interaction detection. [pkg/protocols/protocols.go:106-106]()
- **Host Errors Cache**: Prevents scanning unresponsive hosts. [pkg/protocols/protocols.go:108-108]()
- **Custom Fastdialer**: Provides high-performance DNS resolution and connection dialing. [pkg/protocols/protocols.go:157-157]()
- **AuthProvider**: Manages authentication strategies across requests. [pkg/protocols/protocols.go:145-145]()
- **JS Compiler**: Provides the execution environment for JavaScript-based logic. [pkg/protocols/protocols.go:141-143]()

Sources: [pkg/protocols/protocols.go:72-160]()

---

