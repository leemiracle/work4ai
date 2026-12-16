<!-- source: DeepWiki mcp.deepwiki.com · repo bradleyjkemp/grpc-tools · page 8 Internal Utilities · fetched 2026-11-16 -->

# Internal Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grpc-dump/README.md](grpc-dump/README.md)
- [grpc-fixture/README.md](grpc-fixture/README.md)
- [internal/codec/codec.go](internal/codec/codec.go)
- [internal/connPool.go](internal/connPool.go)
- [internal/marker/tls.go](internal/marker/tls.go)
- [internal/peekconn/mock_test.go](internal/peekconn/mock_test.go)
- [internal/peekconn/peeker.go](internal/peekconn/peeker.go)
- [internal/peekconn/peeker_test.go](internal/peekconn/peeker_test.go)
- [internal/proxy_settings/toggle.go](internal/proxy_settings/toggle.go)
- [internal/proxy_settings/toggle_darwin.go](internal/proxy_settings/toggle_darwin.go)
- [internal/tlsmux/forward_connection.go](internal/tlsmux/forward_connection.go)

</details>



This page provides an orientation to the internal packages that underpin the `grpc-proxy` library and the tool binaries. It covers the role each package plays and how they relate to one another.

For documentation on how these packages are assembled into a working proxy pipeline, see the grpc-proxy library overview ([6]()) and its sub-pages on connection processing ([6.2]()), TLS multiplexing ([6.3]()), HTTP handling ([6.4]()), and gRPC stream proxying ([6.5]()). The sub-pages listed below document each utility package in full detail.

---

## Package Inventory

The following table lists every internal package, the Go package path, and the primary exported symbol(s) it provides.

| Package path | Primary symbol(s) | Role |
|---|---|---|
| `internal/` | `ConnPool`, `NewConnPool` | Caches `*grpc.ClientConn` per destination |
| `internal/peekconn/` | `peeker`, `New` | Non-destructive byte inspection on a `net.Conn` |
| `internal/codec/` | `NoopCodec` | Raw `[]byte` pass-through gRPC codec |
| `internal/marker/` | `AddHTTPSMarker`, `IsTLSRPC`, `IsTLSRequest`, `RemoveHTTPSMarker` | Propagates TLS protocol info via `Forwarded` header |
| `internal/proxy_settings/` | `EnableProxy` | Configures the OS system proxy (macOS only) |
| `internal/tlsmux/` | `tlsMuxListener`, `nonHTTPBouncer`, `forwardConnection` | Demultiplexes TLS vs plaintext on a single listener |
| `internal/proxydialer/` | context dialer | Respects `HTTP_PROXY` env var when dialing upstream |

The `tlsmux` and `proxydialer` packages are documented as part of the proxy pipeline pages ([6.3](), [6.5]()) rather than as standalone utility sub-pages. The remaining packages have dedicated sub-pages as listed in the next section.

Sources: [internal/connPool.go:1-59](), [internal/peekconn/peeker.go:1-100](), [internal/codec/codec.go:1-18](), [internal/marker/tls.go:1-42](), [internal/proxy_settings/toggle_darwin.go:1-103](), [internal/proxy_settings/toggle.go:1-11](), [internal/tlsmux/forward_connection.go:1-52]()

---

## Package Dependency Map

The diagram below shows which higher-level components consume each internal package.

**Diagram: Internal package consumers**

```mermaid
graph TD
    grpc_handler["grpc_handler.go\n(proxyHandler)"]
    http_handler["http_handler.go\n(newHttpServer)"]
    tlsmux_pkg["internal/tlsmux\n(tlsMuxListener)"]
    listener["listener.go\n(proxyListener)"]
    proxy_server["proxy.server"]

    subgraph internal_pkgs["Internal Packages"]
        connpool["internal/connPool.go\n(ConnPool)"]
        peekconn["internal/peekconn\n(peeker)"]
        codec["internal/codec\n(NoopCodec)"]
        marker["internal/marker\n(AddHTTPSMarker / IsTLSRPC)"]
        proxy_settings["internal/proxy_settings\n(EnableProxy)"]
        proxydialer["internal/proxydialer\n(contextDialer)"]
    end

    grpc_handler -->|"GetClientConn"| connpool
    grpc_handler -->|"IsTLSRPC"| marker
    grpc_handler -->|"NoopCodec"| codec
    http_handler -->|"AddHTTPSMarker / IsTLSRequest"| marker
    tlsmux_pkg -->|"New / PeekMatch"| peekconn
    listener -->|"New / PeekMatch"| peekconn
    connpool -->|"dialer field"| proxydialer
    proxy_server -->|"EnableProxy"| proxy_settings
```

Sources: [internal/connPool.go:1-59](), [internal/peekconn/peeker.go:1-100](), [internal/codec/codec.go:1-18](), [internal/marker/tls.go:1-42](), [internal/proxy_settings/toggle_darwin.go:1-103]()

---

## How the Packages Fit Into the Connection Pipeline

The diagram below maps each internal package to its specific stage in the per-connection processing sequence.

**Diagram: Internal packages in the connection lifecycle**

```mermaid
flowchart TD
    tcp["Inbound TCP Connection"]

    tcp --> A["internal/peekconn\npeeker.PeekMatch\n(detect TLS vs plaintext)"]
    A --> B["internal/tlsmux\nforwardConnection\n(forward non-interceptable conns)"]
    A --> C["HTTP/gRPC dispatch"]

    C --> D["internal/marker\nAddHTTPSMarker\n(tag TLS origin in Forwarded header)"]
    D --> E["internal/codec\nNoopCodec\n(raw byte gRPC frames)"]
    E --> F["internal/connPool\nGetClientConn\n(reuse upstream *grpc.ClientConn)"]
    F --> G["internal/proxydialer\n(dial via HTTP_PROXY if set)"]

    H["CLI startup\nproxy_settings.EnableProxy\n(macOS only)"] --> tcp
```

Sources: [internal/peekconn/peeker.go:64-78](), [internal/connPool.go:42-58](), [internal/marker/tls.go:17-41](), [internal/codec/codec.go:1-18](), [internal/proxy_settings/toggle_darwin.go:23-103]()

---

## Sub-pages

Each internal package is documented in full on the following sub-pages:

- **[8.1]() — Connection Pool**: `ConnPool` struct, `GetClientConn` method, mutex-based thread safety, and the `contextDialer` type alias.
- **[8.2]() — Peek Connection and NoopCodec**: `peeker` type, `PeekMatch`, buffered `Read`, `CloseRead`/`CloseWrite` delegation, `OriginalDestination` forwarding, and `NoopCodec` raw byte pass-through.
- **[8.3]() — TLS Markers**: `AddHTTPSMarker`, `IsTLSRequest`, `IsTLSRPC`, `RemoveHTTPSMarker`, and the `Forwarded: proto=https` header convention.
- **[8.4]() — System Proxy Settings**: `EnableProxy` on macOS via `networksetup`, the temporary `grpc-proxy (enabled)` network location pattern, and the non-macOS stub.

---

