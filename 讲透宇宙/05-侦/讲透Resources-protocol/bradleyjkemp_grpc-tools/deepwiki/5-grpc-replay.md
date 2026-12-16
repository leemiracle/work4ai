<!-- source: DeepWiki mcp.deepwiki.com · repo bradleyjkemp/grpc-tools · page 5 grpc-replay · fetched 2026-11-16 -->

# grpc-replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo.svg](demo.svg)
- [grpc-fixture/grpc-fixture.go](grpc-fixture/grpc-fixture.go)
- [grpc-proxy/README.md](grpc-proxy/README.md)
- [grpc-replay/README.md](grpc-replay/README.md)
- [grpc-replay/grpc-replay.go](grpc-replay/grpc-replay.go)

</details>



`grpc-replay` is a command-line tool that reads a dump file produced by `grpc-dump` and replays the recorded client-side requests against a live gRPC server. It is the load/regression-testing counterpart to `grpc-dump` in the grpc-tools suite.

This page covers the purpose, CLI flags, and internal execution flow of `grpc-replay`. For the format of the dump file it consumes, see [Dump File Format](#2). For the tool that serves recorded *responses* instead of replaying *requests*, see [grpc-fixture](#4). For the tool that originally records traffic, see [grpc-dump](#3).

---

## Overview

`grpc-replay` does not use the `grpc-proxy` library at all. Rather than acting as an intercepting proxy, it is a standalone gRPC client that:

1. Opens a dump file (newline-delimited JSON).
2. For each recorded RPC, extracts the client-originating messages and destination metadata.
3. Dials the target gRPC server directly.
4. Sends the recorded requests.

The destination server can be inferred automatically from the `:authority` metadata recorded in the dump, or overridden via the `--destination` flag.

**Relationship to the other tools:**

```mermaid
flowchart LR
    A["grpc-dump\n(records traffic)"] -->|"writes newline-delimited JSON"| B[("dump file")]
    B -->|"--dump flag"| C["grpc-replay\n(replays requests)"]
    C -->|"live gRPC calls"| D["Upstream gRPC Server"]
    B -->|"--dump flag"| E["grpc-fixture\n(serves responses)"]
```

Sources: [grpc-replay/grpc-replay.go:1-28](), [grpc-replay/README.md:1-12](), [README.md:11-12]()

---

## Installation

```bash
# Homebrew
brew install bradleyjkemp/formulae/grpc-tools

# From source
go install github.com/bradleyjkemp/grpc-tools/...
```

Sources: [README.md:17-28]()

---

## CLI Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--dump` | `string` | `""` | Path to the gRPC dump file to replay requests from. |
| `--destination` | `string` | `""` | Override the target server for all RPCs. If omitted, the destination is auto-detected from each RPC's recorded metadata. |
| `--proto_roots` | `string` | `""` | Comma-separated list of directories to search for `.proto` service definitions. |
| `--proto_descriptors` | `string` | `""` | Comma-separated list of pre-compiled proto descriptor files. |

`--proto_roots` and `--proto_descriptors` are optional. When provided, they enable the tool to re-encode human-readable `message` fields back into raw protobuf bytes for transmission. When omitted, the tool falls back to the `raw_message` (base64 bytes) stored in the dump. See [Message Encoding](#7.3) and [Message Resolvers](#7.1) for details on how these flags are used.

The `--destination` flag enables a "fallback mode" where all RPCs are directed to a single server regardless of what was recorded in the dump metadata. This is useful when the original server address is different from the target environment.

Sources: [grpc-replay/grpc-replay.go:13-19](), [grpc-replay/README.md:6-12]()

---

## Entry Point

The `main` function in [grpc-replay/grpc-replay.go:13-28]() registers four flags, calls `flag.Parse()`, then delegates to `replay.Run`.

**Execution path diagram:**

```mermaid
flowchart TD
    main["main()\ngrpc-replay/grpc-replay.go"] --> flagparse["flag.Parse()"]
    flagparse --> replayRun["replay.Run(\n  protoRoots,\n  protoDescriptors,\n  dumpPath,\n  destinationOverride,\n  proxyDialer\n)"]
    replayRun --> proxydialer["proxydialer.NewProxyDialer(\n  httpproxy.FromEnvironment().ProxyFunc()\n)"]
    replayRun --> openDump["open dump file\n(newline-delimited JSON)"]
    openDump --> decodeLoop["for each RPC entry:\ndecode JSON → rpcDump struct"]
    decodeLoop --> resolveDestination{"--destination\nflag set?"}
    resolveDestination -->|"yes"| useOverride["use destinationOverride"]
    resolveDestination -->|"no"| useAuthority["extract from\n:authority metadata"]
    useOverride --> dialServer["grpc.Dial(destination)"]
    useAuthority --> dialServer
    dialServer --> invokeRPC["invoke RPC with\nclient messages"]
    invokeRPC --> nextEntry["next entry"]
```

Sources: [grpc-replay/grpc-replay.go:1-28]()

---

## Proxy Dialer

`grpc-replay` respects standard HTTP proxy environment variables (`http_proxy`, `https_proxy`, `all_proxy`) when dialing upstream servers. This is wired in `main` via:

```
proxydialer.NewProxyDialer(httpproxy.FromEnvironment().ProxyFunc())
```

See [grpc-replay/grpc-replay.go:22]() for the call site. The `proxydialer` package is documented in [Internal Utilities](#8).

Sources: [grpc-replay/grpc-replay.go:7-22]()

---

## Message Encoding

When replaying, each entry in the dump file may contain:

- A `raw_message` field: base64-encoded raw protobuf bytes captured at intercept time.
- A `message` field: a human-readable JSON representation of the protobuf message.

`replay.Run` uses the `MessageEncoder` interface (see [Message Encoding](#7.3)) to convert dump entries back into wire-format protobuf bytes. If `--proto_roots` or `--proto_descriptors` are provided and the schema is resolvable, the encoder uses the `message` field via `jsonpb.UnmarshalString` + `proto.Marshal`. Otherwise it falls back to the `raw_message` bytes directly.

**Data flow for a single message:**

```mermaid
flowchart LR
    dumpEntry["dump file entry\n(JSON)"] --> rawMsg["raw_message\n(base64 bytes)"]
    dumpEntry --> humanMsg["message\n(JSON object)"]
    rawMsg --> encoder["MessageEncoder"]
    humanMsg --> encoder
    protoRoots["--proto_roots /\n--proto_descriptors"] --> resolver["MessageResolver"]
    resolver --> encoder
    encoder -->|"proto bytes"| grpcCall["gRPC client call\nto destination server"]
```

Sources: [grpc-replay/grpc-replay.go:16-22]()

---

## Destination Resolution

For each RPC in the dump, the target server address is resolved in the following priority order:

| Priority | Source | Notes |
|----------|--------|-------|
| 1 | `--destination` flag | Overrides all dump metadata; all RPCs go to this address. |
| 2 | `:authority` in dump `metadata` | The `:authority` pseudo-header captured by `grpc-dump` during interception. Contains the original `host:port`. |

The `:authority` header is always present in dumps captured by `grpc-dump` because the proxy records all gRPC metadata verbatim. See [Dump File Format](#2) for field definitions.

Sources: [grpc-replay/grpc-replay.go:15](), [grpc-replay/README.md:8-10]()

---

## Comparison with grpc-fixture

Both `grpc-replay` and `grpc-fixture` consume the same dump file format, but their roles are inverse:

| Aspect | `grpc-replay` | `grpc-fixture` |
|--------|--------------|----------------|
| Role | Sends recorded *requests* to a live server | Serves recorded *responses* to a live client |
| Requires live server | Yes | No |
| Uses `grpc-proxy` library | No | Yes |
| Acts as a proxy | No | Yes |
| Typical use case | Regression testing, load replay | Offline development, mocking |

Sources: [grpc-replay/grpc-replay.go:1-28](), [grpc-fixture/grpc-fixture.go:1-27](), [README.md:10-13]()

---

