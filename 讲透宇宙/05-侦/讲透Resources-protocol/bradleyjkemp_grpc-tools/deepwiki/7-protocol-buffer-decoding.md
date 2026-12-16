<!-- source: DeepWiki mcp.deepwiki.com · repo bradleyjkemp/grpc-tools · page 7 Protocol Buffer Decoding · fetched 2026-11-16 -->

# Protocol Buffer Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grpc-dump/dump/dump_interceptor.go](grpc-dump/dump/dump_interceptor.go)
- [internal/proto_decoder/decode.go](internal/proto_decoder/decode.go)
- [internal/proto_descriptor/protos.go](internal/proto_descriptor/protos.go)

</details>



This page describes the overall message decoding pipeline used to convert raw protobuf bytes captured by the proxy into human-readable, structured messages. It covers how `NewDecoder` chains resolvers, how the `unknownFieldResolver` enriches descriptors, and where decoding is invoked within the dump interceptor.

For details on the individual `MessageResolver` implementations, see [Message Resolvers](#7.1). For the unknown field enrichment algorithm, see [Unknown Field Resolution](#7.2). For the reverse path — encoding structured messages back to raw bytes — see [Message Encoding](#7.3).

---

## Purpose

gRPC traffic captured by `grpc-proxy` is raw protobuf bytes. Before `grpc-dump` can write human-readable JSON to its output, those bytes must be interpreted. This requires:

1. Finding a `*desc.MessageDescriptor` that describes the message's type.
2. Optionally enriching that descriptor with fields inferred from wire-type inspection (for messages with no known schema).
3. Unmarshalling the raw bytes into a `*dynamic.Message`.

The `internal/proto_decoder` package implements all three steps.

---

## Decoding Pipeline

**Diagram: `messageDecoder` pipeline from raw bytes to `*dynamic.Message`**

```mermaid
flowchart TD
    raw["raw []byte\n(internal.Message.RawMessage)"]
    resolvers["resolvers []MessageResolver\n(priority-ordered chain)"]
    desc1["*desc.MessageDescriptor\n(from first successful resolver)"]
    enrich["unknownFieldResolver.enrichDecodeDescriptor\n(wire-type inspection)"]
    enriched["enriched *desc.MessageDescriptor"]
    dynmsg["dynamic.NewMessage(descriptor)"]
    unmarshal["proto.Unmarshal(RawMessage, dyn)"]
    result["*dynamic.Message"]

    raw --> resolvers
    resolvers -->|"first resolver returning nil error"| desc1
    desc1 --> enrich
    enrich -->|"success"| enriched
    enrich -->|"failure (warning logged)"| desc1
    enriched --> dynmsg
    desc1 -->|"enrich failed"| dynmsg
    dynmsg --> unmarshal
    unmarshal --> result
```

*Sources: [internal/proto_decoder/decode.go:42-70]()*

---

## `messageDecoder` and `NewDecoder`

The entry point is `NewDecoder` [internal/proto_decoder/decode.go:34-40](), which constructs a `messageDecoder` struct:

```
type messageDecoder struct {
    logger       logrus.FieldLogger
    resolvers    []MessageResolver
    unknownField unknownFieldResolver
}
```

`NewDecoder` accepts a variadic list of `MessageResolver` values and always appends `emptyResolver{}` at the end as a guaranteed fallback. This means the resolver chain **never** exhausts without producing a descriptor — `emptyResolver` returns an empty descriptor for any method it does not recognise.

| Field | Type | Role |
|---|---|---|
| `logger` | `logrus.FieldLogger` | Warns on enrichment failures |
| `resolvers` | `[]MessageResolver` | Priority-ordered chain of descriptor sources |
| `unknownField` | `unknownFieldResolver` | Infers fields from wire types at runtime |

*Sources: [internal/proto_decoder/decode.go:1-40]()*

---

## `Decode` Method

`Decode` [internal/proto_decoder/decode.go:42-70]() implements the `MessageDecoder` interface:

```
type MessageDecoder interface {
    Decode(fullMethod string, message *internal.Message) (*dynamic.Message, error)
}
```

The method:

1. **Iterates** `resolvers` calling `resolveEncoded(fullMethod, message)` on each; stops at the first `nil` error.
2. **Calls** `unknownField.enrichDecodeDescriptor(descriptor, message)` to add any fields present in the wire data but absent from the schema. Failures are logged as warnings, not returned as errors.
3. **Unmarshals** with `proto.Unmarshal(message.RawMessage, dyn)` using the (possibly enriched) descriptor wrapped in `dynamic.NewMessage`.

---

## Resolver Priority Chain

**Diagram: resolver chain inside `messageDecoder`**

```mermaid
flowchart LR
    call["Decode(fullMethod, message)"]
    r1["resolvers[0]\n(e.g. descriptorResolver\nfrom --proto_roots)"]
    r2["resolvers[1]\n(e.g. descriptorResolver\nfrom --proto_descriptors)"]
    rN["resolvers[N]\nemptyResolver{}\n(always appended by NewDecoder)"]
    out["*desc.MessageDescriptor"]

    call --> r1
    r1 -->|"nil error"| out
    r1 -->|"error"| r2
    r2 -->|"nil error"| out
    r2 -->|"error"| rN
    rN --> out
```

The chain is populated by the caller when constructing the decoder. In `grpc-dump`, the command builds the resolver list from command-line flags before passing it to `NewDecoder`. `emptyResolver` is always the terminator.

*Sources: [internal/proto_decoder/decode.go:34-40]()*

---

## Invocation in the Dump Interceptor

`dumpInterceptor` in [grpc-dump/dump/dump_interceptor.go:43-85]() wires the decoder into the gRPC stream interceptor lifecycle:

1. After the RPC completes, the interceptor iterates over all recorded `*internal.Message` events.
2. For each message, it calls `decoder.Decode(info.FullMethod, rpc.Messages[i])`.
3. The resulting `*dynamic.Message` is stored in `rpc.Messages[i].Message` wrapped in a `pbm` struct that implements `MarshalJSON` via `MarshalJSONPB`.
4. The full RPC record is then marshalled to JSON and written to the output writer.

**Diagram: dump interceptor integration with `messageDecoder`**

```mermaid
sequenceDiagram
    participant "grpc.ServerStream" as stream
    participant "recordedServerStream" as rss
    participant "dumpInterceptor" as interceptor
    participant "messageDecoder.Decode" as decoder
    participant "json.Marshal" as marshaler
    participant "io.Writer" as output

    stream->>rss: "SendMsg / RecvMsg (recorded)"
    rss->>interceptor: "handler(srv, dss) returns"
    interceptor->>decoder: "Decode(fullMethod, messages[i])"
    decoder-->>interceptor: "*dynamic.Message"
    interceptor->>interceptor: "wrap in pbm{} for JSON marshalling"
    interceptor->>marshaler: "json.Marshal(rpc)"
    marshaler-->>output: "newline-delimited JSON line"
```

*Sources: [grpc-dump/dump/dump_interceptor.go:43-85]()*

---

## Proto Descriptor Loading

Before `NewDecoder` is called, descriptors must be loaded from disk. The `internal/proto_descriptor` package provides two loading functions:

| Function | Input | Behaviour |
|---|---|---|
| `LoadProtoDirectories` | Directory paths | Walks directories, parses `.proto` files, skips those without service definitions |
| `LoadProtoDescriptors` | Compiled descriptor paths | Uses `desc.LoadFileDescriptor` for pre-compiled `.pb` files |

Both return `map[string]*desc.MethodDescriptor` keyed by the gRPC full method name format `/service.Name/MethodName`. This map is consumed by `descriptorResolver` (see [Message Resolvers](#7.1)).

A package-level global `MsgDesc` [internal/proto_descriptor/protos.go:26-31]() accumulates all loaded `*desc.MessageDescriptor` values, keyed by fully-qualified name. This is used by `pbm.MarshalJSON` in the dump interceptor to resolve `google.protobuf.Any` fields during JSON serialisation.

*Sources: [internal/proto_descriptor/protos.go:1-109]()*

---

## Summary of Types

| Type / Interface | File | Role |
|---|---|---|
| `MessageDecoder` | `internal/proto_decoder/decode.go` | Interface: `Decode(fullMethod, message)` |
| `messageDecoder` | `internal/proto_decoder/decode.go` | Concrete implementation; chains resolvers |
| `MessageResolver` | `internal/proto_decoder/decode.go` | Interface: `resolveEncoded` / `resolveDecoded` |
| `unknownFieldResolver` | `internal/proto_decoder/` | Enriches descriptors via wire-type inspection |
| `emptyResolver` | `internal/proto_decoder/` | Fallback; always terminates the chain |
| `NewDecoder` | `internal/proto_decoder/decode.go` | Constructor; appends `emptyResolver` automatically |
| `dumpInterceptor` | `grpc-dump/dump/dump_interceptor.go` | Consumer of `MessageDecoder` |
| `pbm` | `grpc-dump/dump/dump_interceptor.go` | `MarshalJSON` wrapper over `*dynamic.Message` |
| `LoadProtoDirectories` | `internal/proto_descriptor/protos.go` | Loads descriptors from `.proto` file trees |
| `LoadProtoDescriptors` | `internal/proto_descriptor/protos.go` | Loads descriptors from compiled descriptor files |
| `MsgDesc` | `internal/proto_descriptor/protos.go` | Global registry of `*desc.MessageDescriptor` |

---

