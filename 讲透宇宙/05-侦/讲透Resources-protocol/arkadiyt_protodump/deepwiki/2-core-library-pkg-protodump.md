<!-- source: DeepWiki mcp.deepwiki.com · repo arkadiyt/protodump · page 2 Core Library (pkg/protodump) · fetched 2026-11-16 -->

# Core Library (pkg/protodump)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/protodump/proto.go](pkg/protodump/proto.go)
- [pkg/protodump/scan.go](pkg/protodump/scan.go)

</details>



The `pkg/protodump` package serves as the core engine of `protodump`. It provides the programmatic facilities necessary to scan arbitrary binary streams or compiled executables for embedded Google Protocol Buffer `FileDescriptorProto` structures, parse them using Go's `protowire` package, and reconstruct them into formatted, idiomatic `.proto` source code definitions.

The library architecture is cleanly split into two primary subsystems:
1. **Binary Scanning (`scan.go`)**: Responsible for heuristic-based discovery and boundary extraction of serialized descriptors within binary data.
2. **Proto Reconstruction (`proto.go`)**: Responsible for translating binary descriptors and Go reflection metadata back into source-level `.proto` syntax, including types, services, messages, options, and editions.

For deep technical details, see the child pages:
- [Binary Scanning (scan.go)](#2.1)
- [Proto Reconstruction (proto.go)](#2.2)

---

### Library Architecture and Code Entity Mapping

```mermaid
graph TD
    subgraph "Binary Scanning Subsystem"
        A["Binary Data File"] --> B["ScanFile(path) [pkg/protodump/scan.go:53-59]"]
        B --> C["Scan(data) [pkg/protodump/scan.go:61-101]"]
        C --> D["consumeBytes(data, position) [pkg/protodump/scan.go:15-51]"]
    end

    subgraph "Proto Reconstruction Subsystem"
        D --> E["FileDescriptorProto Bytes"]
        E --> F["NewFromBytes / NewFromDescriptor"]
        F --> G["ProtoDefinition [pkg/protodump/proto.go:18-24]"]
        G --> H["Filename() [pkg/protodump/proto.go:87-95]"]
        G --> I["String() [pkg/protodump/proto.go:83-85]"]
    end
```
*Sources: [pkg/protodump/scan.go:15-101](), [pkg/protodump/proto.go:18-95]()*

---

## 2.1. Binary Scanning (scan.go)

The binary scanning subsystem locates embedded protocol buffer descriptors inside arbitrary files or byte slices. Because compiled binaries, shared libraries, or statically linked Go binaries often embed reflection data without explicit symbol tables pointing to them, `protodump` relies on a heuristic signature search. 

The scanner searches for `.proto` file name markers (`.proto`), uses a magic byte (`0xa`) boundary-detection heuristic, and consumes valid protocol buffer fields via `google.golang.org/protobuf/encoding/protowire` to extract clean, self-contained descriptor byte slices.

For full implementation details, edge case handling, and record boundary detection rules, see [Binary Scanning (scan.go)](#2.1).

*Sources: [pkg/protodump/scan.go:1-101]()*

---

## 2.2. Proto Reconstruction (proto.go)

Once binary descriptor blocks are extracted, the reconstruction subsystem maps them back into text-based `.proto` definitions. The central data structure governing this process is `ProtoDefinition`, which wraps a descriptor protocol buffer object (`*descriptorpb.FileDescriptorProto`) alongside its reflection-based equivalent (`protoreflect.FileDescriptor`).

```go
type ProtoDefinition struct {
	builder     strings.Builder
	indendation int
	pb          *descriptorpb.FileDescriptorProto
	descriptor  protoreflect.FileDescriptor
	filename    string
}
```
*Sources: [pkg/protodump/proto.go:18-24]*

The reconstruction engine handles syntax levels, editions, messages, enums, fields, nested structures, maps, oneofs, services, and file-level options.

For comprehensive details on generation logic, formatting, and emission pipelines, see [Proto Reconstruction (proto.go)](#2.2).

*Sources: [pkg/protodump/proto.go:1-416]()*

---

