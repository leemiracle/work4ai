<!-- source: DeepWiki mcp.deepwiki.com · repo bradleyjkemp/grpc-tools · page 3 grpc-dump · fetched 2026-11-16 -->

# grpc-dump

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.svg](demo.svg)
- [grpc-dump/README.md](grpc-dump/README.md)
- [grpc-dump/dump/dump.go](grpc-dump/dump/dump.go)
- [grpc-dump/dump/dump_interceptor.go](grpc-dump/dump/dump_interceptor.go)
- [grpc-dump/dump/recorded_server_stream.go](grpc-dump/dump/recorded_server_stream.go)
- [grpc-dump/main.go](grpc-dump/main.go)
- [grpc-fixture/README.md](grpc-fixture/README.md)
- [grpc-proxy/README.md](grpc-proxy/README.md)
- [grpc-replay/README.md](grpc-replay/README.md)
- [internal/dump.go](internal/dump.go)
- [internal/proto_decoder/fuzz.go](internal/proto_decoder/fuzz.go)
- [internal/proto_descriptor/protos.go](internal/proto_descriptor/protos.go)
- [internal/proxy_settings/toggle.go](internal/proxy_settings/toggle.go)
- [internal/proxy_settings/toggle_darwin.go](internal/proxy_settings/toggle_darwin.go)

</details>



`grpc-dump` is a transparent intercepting proxy for gRPC traffic. It sits between a client application and its upstream gRPC server, recording all RPC calls — including request and response messages, metadata, and status codes — and emitting them as a newline-delimited JSON stream to standard output.

This page covers the `grpc-dump` binary specifically: its CLI, its internal implementation, and how it produces output. For details on the shared dump file format consumed by the other tools, see [Dump File Format](#2). For the underlying proxy library that `grpc-dump` is built on, see [grpc-proxy Library](#6).

---

## Overview

`grpc-dump` requires no changes to either the client or the server. It works by acting as an HTTP(S) proxy: the client is configured to route traffic through it (via `http_proxy` or `https_proxy` environment variables, or system proxy settings), and the proxy intercepts the gRPC streams in flight.

**Data flow at a glance:**

```mermaid
flowchart LR
    app["Client Application"]
    dump["grpc-dump process\n(grpc-dump/main.go)"]
    server["Upstream gRPC Server"]
    stdout["stdout\n(JSON stream)"]
    stderr["stderr\n(info/warn logs)"]

    app -->|"HTTP CONNECT tunnel\n+ gRPC stream"| dump
    dump -->|"forwarded gRPC stream"| server
    server -->|"response messages"| dump
    dump -->|"one JSON object per RPC"| stdout
    dump -->|"logrus messages"| stderr
```

Sources: `grpc-dump/main.go`, `grpc-dump/dump/dump.go`, `grpc-dump/README.md`

---

## Installation and Basic Usage

```bash
# Via Homebrew
brew install bradleyjkemp/formulae/grpc-tools

# From source
go install github.com/bradleyjkemp/grpc-tools/...
```

**Minimal run:**

```bash
grpc-dump --port=12345
```

**Point the client at the proxy:**

```bash
http_proxy=http://localhost:12345 my-app
```

Each completed RPC is written to stdout as a single line of JSON. Human-readable logs go to stderr.

Sources: `README.md`, `grpc-dump/README.md`

---

## CLI Flags

`grpc-dump` registers flags from two sources: its own `main.go` and the shared `grpc_proxy` library (via `RegisterDefaultFlags`).

| Flag | Type | Description |
|------|------|-------------|
| `--port` | `int` | Port to listen on. If omitted, a free port is chosen automatically. |
| `--cert` | `string` | TLS certificate file for intercepting HTTPS/gRPC-TLS traffic. |
| `--key` | `string` | TLS private key file paired with `--cert`. |
| `--destination` | `string` | Fallback upstream server for clients that do not use HTTP proxy CONNECT (direct-connect fallback mode). |
| `--proto_roots` | `string` | Comma-separated list of directories to scan for `.proto` files. Enables human-readable message decoding. |
| `--proto_descriptors` | `string` | Comma-separated list of pre-compiled proto descriptor files. Alternative to `--proto_roots`. |
| `--system_proxy` | `bool` | Automatically configure the OS to route all traffic through this proxy (macOS only). |

The flags `--port`, `--cert`, `--key`, `--destination`, and `--system_proxy` are registered by `grpc_proxy.RegisterDefaultFlags()` and consumed by `grpc_proxy.DefaultFlags()`. The `--proto_roots` and `--proto_descriptors` flags are declared directly in [grpc-dump/main.go:14-15]().

> **Note:** `RegisterDefaultFlags()` must be called before `flag.Parse()`, and `DefaultFlags()` must be called after. This two-phase pattern is required by the grpc-proxy configuration API (see [Configuration API](#6.1)).

Sources: `grpc-dump/main.go`, `grpc-dump/README.md`

---

## TLS Interception

Without TLS credentials, `grpc-dump` can only intercept plaintext gRPC traffic. For TLS, certificates covering the target domains must be provided.

The recommended approach uses [`mkcert`](https://github.com/FiloSottile/mkcert) to generate locally-trusted certificates. `grpc-dump` will automatically detect `mkcert` certificates in the current working directory if `--cert` and `--key` are not provided explicitly.

```bash
mkcert -install
mkcert mydomain.com "*.mydomain.com"
grpc-dump --cert=mydomain.com.pem --key=mydomain.com-key.pem
```

The TLS demultiplexing logic that decides whether to intercept a connection is in the `grpc-proxy` library — see [TLS Multiplexing](#6.3).

Sources: `README.md`, `grpc-dump/README.md`

---

## Internal Architecture

**Component map — code entities:**

```mermaid
graph TD
    main["grpc-dump/main.go\nmain()"]
    run["grpc-dump/dump/dump.go\ndump.Run()"]
    proxy["grpc-proxy\ngrpc_proxy.New()"]
    interceptor["grpc-dump/dump/dump_interceptor.go\ndumpInterceptor()"]
    stream["grpc-dump/dump/recorded_server_stream.go\nrecordedServerStream"]
    decoder["internal/proto_decoder\nproto_decoder.NewDecoder()"]
    rpc["internal/dump.go\ninternal.RPC"]

    main -->|"calls"| run
    run -->|"creates resolvers, then calls\ngrpc_proxy.WithInterceptor()"| proxy
    proxy -->|"calls interceptor\nper RPC"| interceptor
    interceptor -->|"wraps stream with"| stream
    interceptor -->|"decodes messages via"| decoder
    interceptor -->|"marshals to JSON"| rpc
    rpc -->|"json.Marshal → fmt.Fprintln(output)"| stdout["stdout\nio.Writer"]
```

Sources: `grpc-dump/main.go`, `grpc-dump/dump/dump.go`, `grpc-dump/dump/dump_interceptor.go`, `grpc-dump/dump/recorded_server_stream.go`, `internal/dump.go`

### `dump.Run()`

[grpc-dump/dump/dump.go:11-43]()

`Run` is the library entry point for `grpc-dump`. It accepts an `io.Writer` for JSON output (bound to `os.Stdout` by `main`), the raw `protoRoots` and `protoDescriptors` strings, and a variadic slice of `grpc_proxy.Configurator` values.

It:
1. Splits comma-separated `protoRoots` and `protoDescriptors` strings and constructs `MessageResolver` implementations.
2. Builds a `proto_decoder.MessageDecoder` via `proto_decoder.NewDecoder()`.
3. Creates a `dumpInterceptor` and wraps it in a `grpc_proxy.WithInterceptor()` configurator.
4. Creates and starts the proxy with `grpc_proxy.New(opts...).Start()`.

### `dumpInterceptor`

[grpc-dump/dump/dump_interceptor.go:43-85]()

`dumpInterceptor` is a `grpc.StreamServerInterceptor`. For every intercepted RPC, it:

1. Wraps the incoming `grpc.ServerStream` in a `recordedServerStream`.
2. Calls the downstream `handler` — this drives the actual proxying.
3. After the handler returns, assembles an `internal.RPC` struct from the recorded messages, response metadata, and any error status.
4. Attempts to decode each raw protobuf message using `decoder.Decode()`.
5. Serializes the `internal.RPC` to JSON with `json.Marshal` and writes it as a single line to the output writer.

The `pbm` wrapper type [grpc-dump/dump/dump_interceptor.go:23-41]() implements `json.Marshaler` by delegating to `jsonpb.Marshaler` with a custom `AnyResolver` backed by the globally registered message descriptors in `proto_descriptor.MsgDesc`.

### `recordedServerStream`

[grpc-dump/dump/recorded_server_stream.go:14-74]()

`recordedServerStream` embeds `grpc.ServerStream` and overrides the four message/metadata methods:

| Method | What it records |
|--------|----------------|
| `SendMsg(m)` | Appends an `internal.Message` with `MessageOrigin: ServerMessage` and the raw bytes. |
| `RecvMsg(m)` | After delegating to the underlying stream, appends an `internal.Message` with `MessageOrigin: ClientMessage`. |
| `SendHeader(md)` | Accumulates response headers into `dss.headers`. |
| `SetTrailer(md)` | Stores response trailers in `dss.trailers`. |

All mutations are protected by a `sync.Mutex` embedded in the struct.

---

## Message Decoding

`grpc-dump` attempts to produce a human-readable `message` field in addition to the raw base64 protobuf bytes. The decoding pipeline is:

```mermaid
flowchart TD
    raw["raw []byte\n(from recordedServerStream)"]
    decoder["proto_decoder.NewDecoder()\n(chains MessageResolvers)"]
    file_resolver["FileResolver\n(from --proto_roots)"]
    desc_resolver["DescriptorResolver\n(from --proto_descriptors)"]
    unknown_resolver["unknownFieldResolver\n(heuristic fallback)"]
    dynamic["dynamic.Message\n(jhump/protoreflect)"]
    pbm["pbm wrapper\njsonpb.Marshaler"]

    raw --> decoder
    decoder --> file_resolver
    decoder --> desc_resolver
    decoder --> unknown_resolver
    file_resolver --> dynamic
    desc_resolver --> dynamic
    unknown_resolver --> dynamic
    dynamic --> pbm
    pbm -->|"json.RawMessage"| message_field["RPC.Messages[i].Message"]
```

If a resolver chain successfully identifies the method's input/output descriptor, the message is fully decoded with field names. Without `.proto` files or descriptors, the `unknownFieldResolver` infers field types from wire format, producing numbered field keys (e.g. `{"1": "hello"}`).

For a full description of the decoding pipeline, see [Protocol Buffer Decoding](#7).

Sources: `grpc-dump/dump/dump.go`, `grpc-dump/dump/dump_interceptor.go`

---

## Output Format

`grpc-dump` writes one JSON object per completed RPC to stdout. The schema is defined by `internal.RPC` in [internal/dump.go:10-18]().

```jsonc
{
  "service": "echo",
  "method": "Hi",
  "messages": [
    {
      "message_origin": "client",
      "timestamp": "2024-01-01T00:00:00Z",
      "raw_message": "<base64 protobuf bytes>",
      "message": { "1": "hello" }
    },
    {
      "message_origin": "server",
      "timestamp": "2024-01-01T00:00:00.001Z",
      "raw_message": "<base64 protobuf bytes>",
      "message": { "1": "hello" }
    }
  ],
  "error": {
    "code": "NOT_FOUND",
    "message": "resource not found"
  },
  "metadata": {
    ":authority": ["example.com:443"],
    "content-type": ["application/grpc"]
  },
  "metadata_response_headers": {},
  "metadata_response_trailers": {}
}
```

| Field | JSON key | Notes |
|-------|----------|-------|
| `Service` | `service` | gRPC service name (no leading `/`) |
| `Method` | `method` | gRPC method name |
| `Messages` | `messages` | Ordered list of client and server messages |
| `Status` | `error` | Omitted if the RPC completed with `OK`. Contains `code` and `message`. |
| `Metadata` | `metadata` | Incoming gRPC metadata from the client request context. |
| `MetadataRespHeaders` | `metadata_response_headers` | Response headers sent by the server. |
| `MetadataRespTrailers` | `metadata_response_trailers` | Response trailers sent by the server. |

The `message` field within each entry is omitted when decoding fails. The `raw_message` field is always present.

For full field-by-field documentation of this format, see [Dump File Format](#2).

Sources: `internal/dump.go`, `grpc-dump/dump/dump_interceptor.go`, `grpc-dump/README.md`

---

## Sequence: Single RPC End-to-End

**Sequence of calls for one intercepted RPC:**

```mermaid
sequenceDiagram
    participant C as "Client App"
    participant P as "grpc-proxy\n(grpc_handler.go)"
    participant I as "dumpInterceptor"
    participant R as "recordedServerStream"
    participant S as "Upstream Server"
    participant O as "stdout (io.Writer)"

    C->>P: "gRPC stream open"
    P->>I: "StreamServerInterceptor call"
    I->>R: "wrap ServerStream"
    I->>P: "handler(srv, rss)"
    P->>R: "RecvMsg (client → server)"
    R->>R: "append ClientMessage"
    P->>S: "forward request"
    S->>P: "response message"
    P->>R: "SendMsg (server → client)"
    R->>R: "append ServerMessage"
    P->>R: "SendHeader / SetTrailer"
    R->>R: "record metadata"
    P->>I: "handler returns (rpcErr)"
    I->>I: "decode each Message via decoder"
    I->>I: "json.Marshal(internal.RPC)"
    I->>O: "fmt.Fprintln(output, json)"
```

Sources: `grpc-dump/dump/dump_interceptor.go`, `grpc-dump/dump/recorded_server_stream.go`, `grpc-dump/dump/dump.go`

---

## Fallback Mode (No HTTP Proxy Support)

If the client does not support HTTP proxy configuration, `grpc-dump` can operate as a direct proxy server. Point the client at the `grpc-dump` address and set `--destination` to the real upstream server:

```bash
grpc-dump --port=12345 --destination=myserver.example.com:443
```

In this mode the client connects directly to `grpc-dump`, and all traffic is forwarded to the specified destination. The `--destination` flag value is used by the `calculateDestination` logic in `grpc_handler.go` when no authority header is available. See [gRPC Stream Proxying](#6.5) for details.

Sources: `grpc-dump/README.md`, `grpc-proxy/README.md`

---

