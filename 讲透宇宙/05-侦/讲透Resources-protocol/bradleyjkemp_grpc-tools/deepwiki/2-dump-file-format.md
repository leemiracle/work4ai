<!-- source: DeepWiki mcp.deepwiki.com · repo bradleyjkemp/grpc-tools · page 2 Dump File Format · fetched 2026-11-16 -->

# Dump File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [grpc-dump/README.md](grpc-dump/README.md)
- [grpc-dump/dump/recorded_server_stream.go](grpc-dump/dump/recorded_server_stream.go)
- [grpc-fixture/README.md](grpc-fixture/README.md)
- [integration_test/.snapshots/TestIntegration.json](integration_test/.snapshots/TestIntegration.json)
- [integration_test/test-dump.json](integration_test/test-dump.json)
- [internal/dump.go](internal/dump.go)
- [internal/proto_decoder/encode.go](internal/proto_decoder/encode.go)
- [internal/proxy_settings/toggle.go](internal/proxy_settings/toggle.go)
- [internal/proxy_settings/toggle_darwin.go](internal/proxy_settings/toggle_darwin.go)

</details>



This page documents the newline-delimited JSON format written by `grpc-dump` and consumed by `grpc-fixture` and `grpc-replay`. It is the sole data exchange format between the three tools. For information on how `grpc-dump` produces this format, see [grpc-dump](#3). For how `grpc-fixture` and `grpc-replay` read and decode it, see [grpc-fixture](#4) and [grpc-replay](#5) respectively. For the message encoding/decoding pipeline that processes the `message` and `raw_message` fields, see [Protocol Buffer Decoding](#7).

---

## Overview

Each intercepted gRPC call is serialized as a single JSON object. Multiple calls are appended sequentially, one object per line, forming a newline-delimited JSON (NDJSON) stream. This makes the file easy to process with standard tools such as `jq`.

**File characteristics:**

| Property | Value |
|---|---|
| Encoding | UTF-8 |
| Record separator | newline (`\n`) |
| Record format | JSON object |
| One record represents | One complete gRPC RPC call (all messages) |

The Go type that backs each record is `RPC`, defined in [internal/dump.go:10-18]().

---

## Top-Level Record Structure

Each line in the file is a JSON object with the following fields:

| Field | Go field | JSON key | Type | Required | Description |
|---|---|---|---|---|---|
| Service | `RPC.Service` | `service` | string | yes | Fully-qualified gRPC service name |
| Method | `RPC.Method` | `method` | string | yes | gRPC method name (unqualified) |
| Messages | `RPC.Messages` | `messages` | array | yes | Ordered list of messages exchanged during the call |
| Request metadata | `RPC.Metadata` | `metadata` | object | yes | gRPC incoming metadata (request headers) |
| Response headers | `RPC.MetadataRespHeaders` | `metadata_response_headers` | object | yes | gRPC response headers sent by the server |
| Response trailers | `RPC.MetadataRespTrailers` | `metadata_response_trailers` | object | yes | gRPC response trailers sent by the server |
| Error/Status | `RPC.Status` | `error` | object | no | Present only when the gRPC status code is not OK |

Sources: [internal/dump.go:10-18]()

---

## Field Details

### `service` and `method`

`service` is the fully-qualified protobuf service name, e.g. `bradleyjkemp.github.io.TestService`. `method` is the unqualified method name, e.g. `TestUnaryClientRequest`.

Together they form the full gRPC stream name. The helper method `RPC.StreamName()` reconstructs this as `/<service>/<method>` ([internal/dump.go:25-27]()).

---

### `messages`

An ordered array of all messages exchanged in the RPC, interleaved from both client and server. Each element is a `Message` struct ([internal/dump.go:36-41]()).

#### Message Object Fields

| Field | Go field | JSON key | Type | Required | Description |
|---|---|---|---|---|---|
| Origin | `Message.MessageOrigin` | `message_origin` | string | no | `"client"` or `"server"` |
| Raw bytes | `Message.RawMessage` | `raw_message` | string | no | Base64-encoded raw protobuf wire bytes |
| Decoded | `Message.Message` | `message` | object | no | Human-readable decoded protobuf content |
| Timestamp | `Message.Timestamp` | `timestamp` | string | no | RFC 3339 timestamp of when the message was captured |

The `MessageOrigin` type ([internal/dump.go:29-34]()) has two constants: `ClientMessage = "client"` and `ServerMessage = "server"`.

#### `message_origin`

Indicates which party sent the message. For unary RPCs there will be exactly one `"client"` message followed by one `"server"` message. For streaming RPCs, any combination is possible, in the order they were observed.

#### `raw_message`

The raw protobuf wire encoding of the message, base64-encoded. This field is always present in files written by `grpc-dump` (unless the message was empty, in which case it is an empty byte slice). It is the authoritative source for re-encoding: `grpc-fixture` and `grpc-replay` use this field when `message` is absent.

#### `message`

The human-readable decoded form of the protobuf message. This field is populated only when `grpc-dump` is given a `.proto` file or descriptor that describes the message type. When the schema is unknown, the decoder falls back to a heuristic wire-type-based representation that uses field numbers as keys (e.g., `{"1": {"3": "ServerMessage1", "4": "3"}, "2": "3"}`). When no schema is available at all, this field is omitted entirely.

The `message` and `raw_message` fields are independent:

| `raw_message` present | `message` present | Meaning |
|---|---|---|
| yes | no | Schema was unavailable; raw bytes are the only representation |
| yes | yes | Both representations available; `message` was decoded from `raw_message` |
| no | yes | Input dump was hand-authored; `message` is the sole source for re-encoding |
| no | no | Invalid; encoder returns an error |

The encode path in `messageEncoder.Encode` ([internal/proto_decoder/encode.go:32-52]()) handles all four cases explicitly.

#### `timestamp`

An RFC 3339 timestamp recorded at message capture time. Populated by `recordedServerStream.SendMsg` and `RecvMsg` using `time.Now()` ([grpc-dump/dump/recorded_server_stream.go:43-74]()). Timestamps in snapshot files may be normalized to a fixed value for reproducibility.

---

### `metadata`, `metadata_response_headers`, `metadata_response_trailers`

All three are `metadata.MD` values ([internal/dump.go:15-17]()), which serialize as a JSON object where each key maps to an array of strings (since gRPC metadata keys can have multiple values).

```json
"metadata": {
  ":authority": ["bradleyjkemp.github.io:444"],
  "content-type": ["application/grpc"],
  "user-agent": ["grpc-go/1.26.0"]
}
```

| Field | gRPC concept | When populated |
|---|---|---|
| `metadata` | Incoming request metadata (headers) | Always |
| `metadata_response_headers` | Response headers sent by server | Always |
| `metadata_response_trailers` | Response trailers sent by server | Always |

The `forwarded` key in `metadata` (e.g., `"forwarded": ["proto=https"]`) is an internal marker injected by the proxy layer to indicate whether the intercepted connection was TLS. See [TLS Markers](#8.3) for details.

Sources: [internal/dump.go:15-17](), [integration_test/.snapshots/TestIntegration.json:1-5](), [integration_test/test-dump.json:1-57]()

---

### `error`

Present only when the gRPC call ended with a non-OK status. Omitted entirely on success (`json:"error,omitempty"`).

The `Status` struct ([internal/dump.go:20-23]()):

| Field | JSON key | Type | Description |
|---|---|---|---|
| `Status.Code` | `code` | string | gRPC status code name, e.g. `"NOT_FOUND"` |
| `Status.Message` | `message` | string | The error message string |

Example:
```json
"error": {
  "code": "UNAVAILABLE",
  "message": "upstream connection refused"
}
```

Sources: [internal/dump.go:14](), [internal/dump.go:20-23]()

---

## Data Model Diagram

**Diagram: RPC Record — Go types to JSON keys**

```mermaid
erDiagram
    RPC {
        string service "json:service"
        string method "json:method"
        Status error "json:error omitempty"
        metadata_MD metadata "json:metadata"
        metadata_MD metadata_response_headers "json:metadata_response_headers"
        metadata_MD metadata_response_trailers "json:metadata_response_trailers"
    }
    Message {
        MessageOrigin message_origin "json:message_origin omitempty"
        bytes raw_message "json:raw_message base64"
        interface message "json:message omitempty"
        time_Time timestamp "json:timestamp"
    }
    Status {
        string code "json:code"
        string message "json:message"
    }
    RPC ||--o{ Message : "messages"
    RPC ||--o| Status : "error"
```

Sources: [internal/dump.go:10-41]()

---

## Flow: How a Record is Produced and Consumed

**Diagram: Dump file lifecycle across tools**

```mermaid
flowchart LR
    subgraph grpc_dump["grpc-dump"]
        rss["recordedServerStream\n(SendMsg / RecvMsg)"]
        interceptor["dump interceptor\n(grpc-dump/dump)"]
        decoder["proto_decoder.NewDecoder\n(optional schema)"]
        rpc_struct["internal.RPC struct"]
        stdout["stdout NDJSON stream"]
    end

    subgraph dumpfile["Dump File (NDJSON)"]
        line["one JSON line per RPC\ninternal.RPC serialized"]
    end

    subgraph consumers["Consumers"]
        fixture["grpc-fixture\nreads messages array\nserves raw_message or\nencodes from message"]
        replay["grpc-replay\nreads messages array\nre-encodes client messages\nsends to live server"]
    end

    rss -->|"captures raw bytes\n+ timestamp"| interceptor
    decoder -->|"populates Message.message\nif schema available"| interceptor
    interceptor -->|"assembles"| rpc_struct
    rpc_struct -->|"json.Marshal"| stdout
    stdout -->|"redirect or pipe"| line

    line -->|"json.Unmarshal"| fixture
    line -->|"json.Unmarshal"| replay
```

Sources: [internal/dump.go:10-41](), [grpc-dump/dump/recorded_server_stream.go:1-74](), [internal/proto_decoder/encode.go:32-52]()

---

## Complete Annotated Example

The following is a real record from the integration test snapshot ([integration_test/.snapshots/TestIntegration.json:1-1]()):

```json
{
  "service": "bradleyjkemp.github.io.TestService",
  "method": "TestUnaryClientRequest",
  "messages": [
    {
      "message_origin": "client",
      "raw_message": "ChEaDUNsaWVudFJlcXVlc3QgARAB",
      "message": {
        "outerValue": {"innerValue": "ClientRequest", "innerNum": "1"},
        "outerNum": "1"
      },
      "timestamp": "2019-06-24T19:19:46.644943+01:00"
    },
    {
      "message_origin": "server",
      "raw_message": "ChIaDlNlcnZlclJlc3BvbnNlIAIQAg==",
      "message": {
        "outerValue": {"innerValue": "ServerResponse", "innerNum": "2"},
        "outerNum": "2"
      },
      "timestamp": "2019-06-24T19:19:46.644943+01:00"
    }
  ],
  "metadata": {
    ":authority": ["bradleyjkemp.github.io:444"],
    "content-type": ["application/grpc"],
    "user-agent": ["grpc-go/1.26.0"],
    "via": ["HTTP/2.0 127.0.0.1:16354"]
  },
  "metadata_response_headers": {
    "content-type": ["application/grpc"],
    "trailer": ["Grpc-Status", "Grpc-Message", "Grpc-Status-Details-Bin"]
  },
  "metadata_response_trailers": {}
}
```

Note that `error` is absent because the call succeeded.

---

## Hand-Authoring Dump Files

Dump files can be written by hand for use with `grpc-fixture` and `grpc-replay`. The `test-dump.json` integration fixture ([integration_test/test-dump.json:1-85]()) demonstrates two valid forms for a message:

1. **Raw only** — provide `raw_message` (base64-encoded protobuf bytes); no schema required at playback time.
2. **Human-readable only** — provide `message` (a JSON object matching the protobuf field names); a matching `.proto` file or descriptor must be supplied so the encoder can convert back to wire bytes via `messageEncoder.encodeFromHumanReadable` ([internal/proto_decoder/encode.go:54-86]()).
3. **Both** — if both are present, the encoder prefers re-encoding from `message` and falls back to `raw_message` on error.

The `timestamp` field is optional in hand-authored files; it is only used for informational display.

Sources: [integration_test/test-dump.json:1-85](), [internal/proto_decoder/encode.go:32-52]()

---

