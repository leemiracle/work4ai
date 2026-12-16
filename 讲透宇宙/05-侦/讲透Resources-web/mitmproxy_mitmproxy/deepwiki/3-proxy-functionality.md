<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/mitmproxy · page 3 Proxy Functionality · fetched 2026-11-16 -->

# Proxy Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/proxy/commands.py](mitmproxy/proxy/commands.py)
- [mitmproxy/proxy/context.py](mitmproxy/proxy/context.py)
- [mitmproxy/proxy/events.py](mitmproxy/proxy/events.py)
- [mitmproxy/proxy/layer.py](mitmproxy/proxy/layer.py)
- [mitmproxy/proxy/layers/__init__.py](mitmproxy/proxy/layers/__init__.py)
- [mitmproxy/proxy/tunnel.py](mitmproxy/proxy/tunnel.py)
- [test/mitmproxy/proxy/test_commands.py](test/mitmproxy/proxy/test_commands.py)
- [test/mitmproxy/proxy/test_events.py](test/mitmproxy/proxy/test_events.py)
- [test/mitmproxy/proxy/test_layer.py](test/mitmproxy/proxy/test_layer.py)
- [test/mitmproxy/proxy/test_tunnel.py](test/mitmproxy/proxy/test_tunnel.py)
- [test/mitmproxy/test_hooks.py](test/mitmproxy/test_hooks.py)

</details>



The proxy functionality is the core mechanism of mitmproxy that establishes connections with clients, intercepts and processes network traffic, and forwards it to destination servers. This page provides a high-level overview of how mitmproxy's proxy subsystem works, explaining the proxy server implementation, connection handling, protocol detection, and protocol-specific processing.

For detailed information on specific subsystems, refer to the child pages covering server handling, protocol detection, TLS, HTTP, and DNS.

## Proxy Server Architecture and Connection Handling

Mitmproxy's proxy server architecture coordinates TCP and UDP server sockets, runtime configurations, and connection lifecycles using `Context` [mitmproxy/proxy/context.py:10-32]() and event handlers. When client connections arrive, handlers wrap sockets and drive the core event-driven layer state machine.

Title: "Proxy Core Architecture and Event Flow"
```mermaid
graph TD
    subgraph "mitmproxy.proxy.context"
        CTX["Context"] -->|holds| CL["Client Connection"]
        CTX -->|holds| SR["Server Connection"]
    end

    subgraph "mitmproxy.proxy.layer"
        LY["Layer"] -->|receives| EV["events.Event"]
        LY -->|yields| CMD["commands.Command"]
    end

    subgraph "mitmproxy.proxy.events"
        EV -->|subclass| DRE["DataReceived"]
        EV -->|subclass| SCC["ConnectionClosed"]
    end

    subgraph "mitmproxy.proxy.commands"
        CMD -->|subclass| OCN["OpenConnection"]
        CMD -->|subclass| SND["SendData"]
    end

    EV -.->|handled by| LY
    LY -.->|emits| CMD
```
Sources:
- [mitmproxy/proxy/context.py:10-44]()
- [mitmproxy/proxy/layer.py:44-63]()
- [mitmproxy/proxy/events.py:20-62]()
- [mitmproxy/proxy/commands.py:23-93]()

For complete details on proxy server configuration, `mode_servers`, and platform-specific transparent proxies, see [Proxy Server and Connection Handling](#3.1).

## Protocol Detection and Layer Selection

Mitmproxy employs a sans-IO layer architecture where protocol handling is decomposed into stackable `Layer` instances [mitmproxy/proxy/layer.py:44-63](). The protocol stack utilizes `TunnelLayer` [mitmproxy/proxy/tunnel.py:21-25]() for handling tunneling protocols such as SOCKS or upstream HTTP proxies, while protocol layers like `HttpLayer` and `DNSLayer` handle application traffic [mitmproxy/proxy/layers/__init__.py:1-12]().

Title: "Layer Stack and Tunnel Abstraction"
```mermaid
graph TD
    subgraph "mitmproxy.proxy.layer"
        L["Layer._handle_event()"] -->|yields| C["CommandGenerator"]
    end

    subgraph "mitmproxy.proxy.tunnel"
        TL["TunnelLayer"] -->|wraps| TN["tunnel_connection"]
        TL -->|manages| CL["child_layer"]
    end

    subgraph "mitmproxy.proxy.layers"
        HL["HttpLayer"] -- inherits --- L
        DL["DNSLayer"] -- inherits --- L
    end

    TL -- inherits --- L
```
Sources:
- [mitmproxy/proxy/layer.py:44-127]()
- [mitmproxy/proxy/tunnel.py:21-50]()
- [mitmproxy/proxy/layers/__init__.py:1-12]()

For detailed documentation on protocol detection, the layer state machine, and the tunnel abstraction, see [Protocol Detection and Layer Selection](#3.2).

## TLS and Certificate Management

TLS interception, certificate generation via `CertStore`, ALPN negotiation, and cipher configuration are managed through the `TlsConfig` addon and TLS layers [mitmproxy/proxy/layers/__init__.py:9-10](). Mitmproxy generates on-the-fly leaf certificates matching client SNI indications to seamlessly decrypt secure connections.

For detailed information, see [TLS and Certificate Management](#3.3).

## HTTP Protocol Support

Mitmproxy supports HTTP/1.x, HTTP/2, and HTTP/3 via dedicated protocol handlers encapsulated in `HttpLayer` [mitmproxy/proxy/layers/__init__.py:3](). It handles connection management, request/response streaming, body size limits, and header rewriting options.

For detailed information, see [HTTP Protocol Support](#3.4).

## DNS Resolution and DNS Layer

DNS proxying and message manipulation are handled via the `DnsResolver` addon and the `DNSLayer` [mitmproxy/proxy/layers/__init__.py:2](). This allows mitmproxy to intercept, resolve, or spoof DNS queries over UDP and TCP.

For detailed information, see [DNS Resolution and DNS Layer](#3.5).

---

