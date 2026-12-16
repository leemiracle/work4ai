<!-- source: DeepWiki mcp.deepwiki.com · repo bradleyjkemp/grpc-tools · page 4 grpc-fixture · fetched 2026-11-16 -->

# grpc-fixture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.svg](demo.svg)
- [grpc-dump/README.md](grpc-dump/README.md)
- [grpc-fixture/README.md](grpc-fixture/README.md)
- [grpc-fixture/grpc-fixture.go](grpc-fixture/grpc-fixture.go)
- [grpc-proxy/README.md](grpc-proxy/README.md)
- [grpc-replay/README.md](grpc-replay/README.md)
- [grpc-replay/grpc-replay.go](grpc-replay/grpc-replay.go)
- [internal/proxy_settings/toggle.go](internal/proxy_settings/toggle.go)
- [internal/proxy_settings/toggle_darwin.go](internal/proxy_settings/toggle_darwin.go)

</details>



This page covers the `grpc-fixture` binary: its purpose, CLI flags, and how it reads a dump file to serve pre-recorded gRPC responses without contacting a real upstream server. For information about how the dump file is structured, see [Dump File Format](#2). For information about how traffic is originally captured to produce a dump file, see [grpc-dump](#3). For information about replaying recorded *requests* against a live server rather than serving canned responses, see [grpc-replay](#5).

---

## Overview

`grpc-fixture` acts as a local HTTP/gRPC proxy that intercepts outgoing gRPC calls and answers them directly using responses previously recorded by `grpc-dump`. No connection is made to any upstream gRPC server at runtime.

**Primary use cases:**

- Running tests with real client code but without a live server dependency.
- Reproducing client-side bugs deterministically.
- Demonstrating applications offline with predictable, repeatable responses.

`grpc-fixture` is built on the `grpc-proxy` library (see [grpc-proxy Library](#6)), using the same `Configurator` pattern and proxy infrastructure as `grpc-dump`. The difference is that instead of forwarding requests upstream and recording the exchange, `grpc-fixture` installs an interceptor that looks up a matching recorded response and returns it directly.

Sources: [grpc-fixture/README.md:1-8](), [README.md:69-89](), [grpc-fixture/grpc-fixture.go:1-27]()

---

## Position in the Tool Ecosystem

**Request/response flow with grpc-fixture:**

```mermaid
flowchart LR
    dumpfile["\"my-app.dump\"\n(newline-delimited JSON)"]
    grpcdump["\"grpc-dump\"\n(records traffic)"]
    server["\"Upstream gRPC Server\""]
    client["\"gRPC Client\"\n(your application)"]
    fixture["\"grpc-fixture\"\n(fixture.Run)"]

    grpcdump -->|"writes to"| dumpfile
    dumpfile -->|"read at startup by"| fixture
    client -->|"http_proxy=...\noutgoing requests"| fixture
    fixture -->|"served from dump,\nno upstream contact"| client
    grpcdump <-->|"proxied traffic"| server
```

Sources: [README.md:69-89](), [grpc-fixture/grpc-fixture.go:1-27]()

---

## Installation and Quick Start

```bash
# 1. Record traffic with grpc-dump
grpc-dump --port=12345 > my-app.dump

# 2. In another terminal, run the app through the proxy
http_proxy=http://localhost:12345 my-app

# 3. Start grpc-fixture pointing at the recorded dump
grpc-fixture --port=12345 --dump=my-app.dump

# 4. Run the app again; all responses come from the dump
http_proxy=http://localhost:12345 my-app
```

Sources: [README.md:71-85]()

---

## CLI Flags

`grpc-fixture` accepts two groups of flags: its own flags declared in [grpc-fixture/grpc-fixture.go:13-17](), and the shared proxy flags registered by `grpc_proxy.RegisterDefaultFlags()` at [grpc-fixture/grpc-fixture.go:19]().

| Flag | Source | Default | Description |
|---|---|---|---|
| `--dump` | grpc-fixture | `""` | Path to the grpc-dump output file to serve responses from. |
| `--proto_roots` | grpc-fixture | `""` | Comma-separated list of directories to search for `.proto` service definitions. |
| `--proto_descriptors` | grpc-fixture | `""` | Comma-separated list of pre-compiled proto descriptor files. |
| `--port` | grpc-proxy | auto | Port the proxy listens on. |
| `--cert` | grpc-proxy | `""` | TLS certificate file. Required for intercepting TLS connections. |
| `--key` | grpc-proxy | `""` | TLS private key file. Required for intercepting TLS connections. |
| `--system_proxy` | grpc-proxy | `false` | Automatically configure the OS to route all connections through this proxy. |

The `--proto_roots` and `--proto_descriptors` flags are optional. Without them, `grpc-fixture` encodes responses using the raw protobuf bytes (`raw_message`) stored in the dump file. Providing proto definitions enables human-readable `message` field decoding, which is used when re-encoding responses (see [Message Encoding](#7.3)).

Sources: [grpc-fixture/grpc-fixture.go:13-21](), [grpc-fixture/README.md:11-24]()

---

## Code Structure

**Entry point and initialization:**

```mermaid
flowchart TD
    main["\"main()\"\ngrpc-fixture/grpc-fixture.go"]
    regflags["\"grpc_proxy.RegisterDefaultFlags()\"\nregisters --port, --cert, --key, --system_proxy"]
    parse["\"flag.Parse()\""]
    fixturerun["\"fixture.Run(protoRoots, protoDescriptors, dumpPath, DefaultFlags())\"\ngrpc-fixture/fixture/"]
    proxyserver["\"grpc_proxy.New(...)\"\n+ proxy.Start()"]
    interceptor["\"fixture interceptor\"\n(grpc.StreamServerInterceptor)"]

    main --> regflags
    regflags --> parse
    parse --> fixturerun
    fixturerun --> proxyserver
    proxyserver --> interceptor
```

Sources: [grpc-fixture/grpc-fixture.go:1-27]()

The `main` function follows the two-phase flag workflow required by `grpc-proxy`:
1. `grpc_proxy.RegisterDefaultFlags()` must be called **before** `flag.Parse()` — it registers the proxy-level flags with Go's `flag` package.
2. `grpc_proxy.DefaultFlags()` is called **after** `flag.Parse()` — it reads the parsed flag values and returns a `Configurator` slice for `grpc_proxy.New`.

This pattern is documented in detail in [Configuration API](#6.1).

Sources: [grpc-fixture/grpc-fixture.go:19-21]()

---

## How grpc-fixture Serves Responses

**Data flow through the fixture interceptor:**

```mermaid
sequenceDiagram
    participant client as "gRPC Client"
    participant proxy as "grpc-proxy server"
    participant interceptor as "fixture interceptor"
    participant dump as "dump file (fixture.Run)"

    Note over dump: Loaded into memory at startup
    client->>proxy: "gRPC stream (service/method)"
    proxy->>interceptor: "grpc.StreamServerInfo{FullMethod}"
    interceptor->>dump: "look up matching RPC entry\n(service + method)"
    dump-->>interceptor: "[]messages from dump"
    interceptor-->>proxy: "server messages (re-encoded)\n+ trailers/status"
    proxy-->>client: "gRPC response stream"
```

At startup, `fixture.Run` reads the entire dump file. Each newline-delimited JSON object describes one recorded RPC, identified by its `service` and `method` fields. These records are indexed so that when a client makes a request, the interceptor can find the corresponding recorded entry.

For each incoming stream, the interceptor:
1. Identifies the target RPC from `grpc.StreamServerInfo.FullMethod`.
2. Finds the matching dump entry.
3. Sends each recorded server-origin message back to the client.
4. Returns any recorded error status to close the stream.

Response messages are re-encoded from the dump's `message` field (human-readable JSON) using the proto encoding pipeline (see [Message Encoding](#7.3)), or fall back to the `raw_message` bytes if no decoded form is available.

Sources: [grpc-fixture/grpc-fixture.go:21](), [grpc-fixture/README.md:1-8](), [README.md:79-85]()

---

## TLS Support

`grpc-fixture` supports the same TLS interception mechanism as `grpc-dump`. When `--cert` and `--key` are provided (or `mkcert`-generated certificates are auto-detected in the current directory), the proxy performs TLS termination and re-encryption so that clients connecting over HTTPS are served correctly.

For applications that expect a TLS server:

```bash
# Generate locally-trusted certificates with mkcert
mkcert mydomain.com *.mydomain.com

# Run grpc-fixture with the generated cert and key
grpc-fixture --port=12345 --dump=my-app.dump \
  --cert=mydomain.com.pem --key=mydomain.com-key.pem
```

The TLS multiplexing mechanism that handles both TLS and plaintext on the same port is described in [TLS Multiplexing](#6.3).

Sources: [README.md:87-88](), [grpc-fixture/README.md:20-23]()

---

## Relationship to grpc-proxy

`grpc-fixture` is one of two user-facing tools built directly on the `grpc-proxy` library (the other being `grpc-dump`). The proxy library handles all TCP connection management, TLS demultiplexing, HTTP CONNECT tunneling, and gRPC stream routing. `grpc-fixture` contributes only the interceptor that substitutes recorded responses for upstream communication.

| Concern | Handled by |
|---|---|
| TCP listening and connection routing | `grpc-proxy` library |
| TLS termination and certificate detection | `grpc-proxy` library |
| HTTP CONNECT proxy protocol | `grpc-proxy` library |
| gRPC stream proxying infrastructure | `grpc-proxy` library |
| Response lookup and replay | `grpc-fixture/fixture` package |
| Proto decoding / encoding | `proto-decoder` package (see [Protocol Buffer Decoding](#7)) |

Sources: [grpc-fixture/grpc-fixture.go:1-27](), [README.md:13](), [grpc-proxy/README.md:1-8]()

---

