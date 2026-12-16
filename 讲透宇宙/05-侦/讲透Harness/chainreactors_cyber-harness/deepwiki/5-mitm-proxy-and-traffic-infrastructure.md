<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 5 MITM Proxy and Traffic Infrastructure · fetched 2026-11-13 -->

# MITM Proxy and Traffic Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aop/traffic/exchange.go](aop/traffic/exchange.go)
- [aop/traffic/exchange_test.go](aop/traffic/exchange_test.go)
- [tools/curl/cookies.go](tools/curl/cookies.go)
- [tools/proxy/hub.go](tools/proxy/hub.go)
- [tools/proxy/hub_auth_test.go](tools/proxy/hub_auth_test.go)
- [tools/proxy/hub_test.go](tools/proxy/hub_test.go)
- [tools/proxy/hub_traffic.go](tools/proxy/hub_traffic.go)
- [tools/proxy/hub_traffic_test.go](tools/proxy/hub_traffic_test.go)
- [tools/proxy/mitm.go](tools/proxy/mitm.go)
- [tools/proxy/mitm_test.go](tools/proxy/mitm_test.go)
- [tools/proxy/traffic_handler.go](tools/proxy/traffic_handler.go)

</details>



This page provides a high-level overview of the traffic infrastructure within the `aiscan` platform, focusing on the ProxyHub, traffic capture mechanisms, and flow management. This subsystem is crucial for observing and analyzing network interactions initiated by `aiscan` tools and agents.

The core components include:
*   **ProxyHub**: The central MITM proxy that all `aiscan` tools route their traffic through.
*   **FlowStore**: A ring-buffer storage for captured HTTP flows, including body persistence.
*   **TrafficHandler**: An AOP namespace handler for configuring and querying the traffic infrastructure.
*   **Exchange Model**: The canonical representation of an HTTP request/response pair.

This page will introduce these components and their interrelationships. For detailed technical specifications and implementation specifics, please refer to the linked child pages.

## ProxyHub: The Central Traffic Interception Point

The ProxyHub (`proxy.ProxyHub` [tools/proxy/hub.go:31-65]()) acts as the stable, long-lived Man-in-the-Middle (MITM) proxy for all network traffic originating from `aiscan` tools. It is designed to be the single egress point, allowing for consistent traffic observation and control.

The ProxyHub supports two primary modes of operation:
*   **Capture Mode (mitm on)**: In this mode, the ProxyHub intercepts and records both HTTP and HTTPS traffic. For HTTPS, it performs MITM decryption, requiring clients to trust its generated CA certificate. This mode is essential for detailed traffic analysis.
*   **Relay Mode (mitm off)**: When capture is disabled, the ProxyHub acts as a pure relay. It routes traffic without interception, decryption, or recording. This mode is useful when only routing capabilities are needed, and no traffic observation is desired.

The ProxyHub's address and CA certificate path are injected into child processes and in-process HTTP clients, ensuring all traffic passes through it. The actual egress proxy chain, which can be dynamically swapped, is managed by the `proxy.State` [tools/proxy/hub.go:71-76]() component, allowing for live changes without restarting the hub or child processes.

For details on the ProxyHub's lifecycle, capture mechanisms, tool attribution, and routing modes, see [ProxyHub and MITM Capture](#5.1).

### ProxyHub Architecture

```mermaid
graph TD
    subgraph "aiscan Runtime"
        A[Tool/Agent HTTP Client] --> B(ProxyHub)
        B -- "Routes traffic via" --> C(proxy.State)
        C -- "Dynamically selects" --> D{Egress Proxy Chain}
        B -- "Captures traffic (if enabled)" --> E(proxy.FlowStore)
        E -- "Publishes events" --> F(core.eventbus)
        F -- "Subscribed by" --> G(proxy.TrafficHandler)
        G -- "AOP Namespace" --> H(aop.NamespaceMux)
    end

    subgraph "ProxyHub Internals"
        B -- "Uses mitmproxy.Proxy" --> I[mitmproxy.Proxy]
        I -- "Configured with" --> J(mitmproxy.Options)
        J -- "Custom Dialer" --> K(hub.dial)
        K -- "Resolves egress via" --> C
        I -- "Addon for capture" --> L(proxy.captureAddon)
        L -- "Ingests flows to" --> E
    end

    subgraph "Traffic Management"
        G -- "Handles aop/traffic messages" --> M(traffic.ProtocolMessage)
        M -- "Configures Hub/State" --> B
        M -- "Queries FlowStore" --> E
        M -- "Streams flows" --> N[AOP Client]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [tools/proxy/hub.go:31-65]()
- [tools/proxy/hub.go:71-76]()
- [tools/proxy/hub.go:173-184]()
- [tools/proxy/hub_traffic.go:14-30]()
- [tools/proxy/traffic_handler.go:33-35]()

## FlowStore and Exchange Model

The `proxy.FlowStore` is responsible for storing captured HTTP flows. It operates as a ring-buffer, retaining a configurable number of recent flows in memory. For larger request and response bodies, the FlowStore can persist them to disk, preventing unbounded memory usage.

Each captured HTTP interaction is represented by an `aop/traffic.Flow` [aop/traffic/exchange.go:13-42]() object. This is the canonical in-memory representation of an HTTP request and its optional response. The `Flow` model includes details such as the HTTP method, URL, headers, and body content. It also tracks whether the exchange was `Complete` and any `Error` that occurred. The `FlowFromHTTP` function [aop/traffic/exchange.go:13-42]() converts standard library HTTP requests and responses into this canonical format.

The `FlowStore` provides methods for querying stored flows based on various criteria (e.g., host, status code, content type) and for retrieving detailed information about individual flows, including their full request and response bodies.

For a deeper dive into the `FlowStore`'s implementation, body persistence, resource budgeting, and the `Flow` model, see [FlowStore, TrafficHandler, and Exchange Model](#5.2).

### FlowStore and Exchange Interaction

```mermaid
classDiagram
    class FlowStore {
        +Add(Flow)
        +Query(QueryOpts) []Flow
        +Get(int) Flow
        +SetBodyDir(string) error
        +flowToProto(Flow) traffic.Flow
    }

    class Flow {
        +Id string
        +Operation operationpb.Ref
        +Host string
        +ContentType string
        +Timestamp timestamppb.Timestamp
        +Request HttpRequest
        +Response HttpResponse
        +Error string
        +TLS bool
        +Complete bool
    }

    class HttpRequest {
        +Method string
        +Url string
        +Protocol string
        +Headers []Header
        +Body []byte
    }

    class HttpResponse {
        +StatusCode int32
        +ReasonPhrase string
        +Headers []Header
        +Body []byte
    }

    class Header {
        +Name string
        +Value string
    }

    FlowStore "1" -- "0..*" Flow : stores
    Flow "1" -- "1" HttpRequest : has
    Flow "1" -- "0..1" HttpResponse : has
    HttpRequest "1" -- "0..*" Header : has headers
    HttpResponse "1" -- "0..*" Header : has headers
```
Sources:
- [tools/proxy/mitm.go:169-170]()
- [tools/proxy/mitm.go:175-178]()
- [tools/proxy/hub_traffic.go:99-113]()
- [aop/traffic/exchange.go:13-42]()
- [aop/traffic/exchange.go:20-27]()
- [aop/traffic/exchange.go:32-37]()
- [aop/traffic/exchange.go:15-18]()
- [tools/proxy/hub_traffic.go:113]()

## TrafficHandler and AOP Integration

The `proxy.trafficHandler` [tools/proxy/traffic_handler.go:21-22]() is a crucial component for integrating the traffic infrastructure with the Agent Operations Protocol (AOP). It registers itself with the `aop.NamespaceMux` [tools/proxy/traffic_handler.go:39-47]() to handle messages within the `aop/traffic` namespace.

This handler allows external clients (such as the `aiscan` web UI or other agents) to:
*   **Configure** the ProxyHub's routing and capture settings (`traffic.ProtocolMessage_Configure` [tools/proxy/traffic_handler.go:54-56]()).
*   **Query** the current state of the traffic infrastructure and retrieve captured flows (`traffic.ProtocolMessage_Query` [tools/proxy/traffic_handler.go:57-59]()).
*   **Stream** captured flows in real-time, providing a live feed of network activity (`sendFlow` [tools/proxy/traffic_handler.go:84-95]()).

The `trafficHandler` translates AOP messages into actions on the `proxy.State` [tools/proxy/traffic_handler.go:55-58]() and `proxy.ProxyHub` [tools/proxy/traffic_handler.go:60-63]() components, and formats responses back into AOP messages. This enables programmatic control and observation of the `aiscan` network traffic.

For more details on the `trafficHandler`'s role, its integration with the AOP namespace, and the protobuf definitions for traffic messages, see [FlowStore, TrafficHandler, and Exchange Model](#5.2).

## MitmCommand: CLI for Traffic Inspection

The `proxy.MitmCommand` [tools/proxy/mitm.go:30-34]() provides a command-line interface (CLI) for interacting with the traffic infrastructure. It allows users to inspect, analyze, and manage captured flows directly from the `aiscan` terminal.

Key functionalities of the `mitm` command include:
*   `mitm flows`: Lists captured flows, with options for filtering by host, status, content type, and quantity (`queryFlows` [tools/proxy/mitm.go:134-141]()).
*   `mitm flow <id>`: Displays detailed information (headers and bodies) for a specific captured flow (`flowDetail` [tools/proxy/mitm.go:143-156]()).
*   `mitm analyze`: Provides a summary analysis of captured traffic (`analyze` [tools/proxy/mitm.go:158-168]()).
*   `mitm clear`: Clears the entire flow capture store (`clear` [tools/proxy/mitm.go:94-95]()).
*   `mitm <command> [args...]`: Executes another `aiscan` command and reports the flows captured during its execution (`execWithCapture` [tools/proxy/mitm.go:109-125]()).

The `MitmCommand` is initialized with a shared `FlowStore` and `ProxyHub` [tools/proxy/mitm.go:37-42](), ensuring that CLI operations reflect the traffic captured by all `aiscan` tools.

Sources:
- [tools/proxy/mitm.go:30-34]()
- [tools/proxy/mitm.go:134-141]()
- [tools/proxy/mitm.go:143-156]()
- [tools/proxy/mitm.go:158-168]()
- [tools/proxy/mitm.go:94-95]()
- [tools/proxy/mitm.go:109-125]()
- [tools/proxy/mitm.go:37-42]()

---

