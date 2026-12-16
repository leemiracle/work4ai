<!-- source: DeepWiki mcp.deepwiki.com · repo arkadiyt/protodump · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/protodump/main.go](cmd/protodump/main.go)
- [demo/demo.gif](demo/demo.gif)
- [pkg/protodump/proto.go](pkg/protodump/proto.go)

</details>



Protodump is a specialized utility designed to extract embedded protobuf `FileDescriptorProto` payloads from arbitrary binary files and reconstruct them back into readable, valid `.proto` source files [README.md:1-3](). This documentation covers the architecture, repository layout, and high-level execution flow of the tool.

For detailed setup and usage instructions, see [Getting Started](#1.1). For a deep dive into the internal transformation pipeline, see [End-to-End Pipeline](#1.2).

## Architecture at a Glance

The `protodump` architecture is split cleanly into a core library package (`pkg/protodump`) and a command-line interface binary (`cmd/protodump`). The library handles binary heuristic scanning and AST-like text reconstruction of reflection metadata, while the CLI handles file I/O, user flag parsing, and directory containment safety.

```mermaid
graph TD
    BinaryFile[""Binary File""] -->|"ScanFile()"| ScanSubsystem[""pkg/protodump/scan.go""]
    ScanSubsystem -->|"Descriptors"| ProtoSubsystem[""pkg/protodump/proto.go""]
    ProtoSubsystem -->|"ProtoDefinition"| CLIApp[""cmd/protodump/main.go""]
    CLIApp -->|"writeFile()"| OutputDirectory[""Reconstructed .proto Files""]
```

Sources: [cmd/protodump/main.go:39-68](), [README.md:1-3]()

## Repository Layout

The codebase is organized into modular packages separating core protocol buffer manipulation logic from the CLI application interface:

* `cmd/protodump/`: Contains the main entrypoint and orchestration logic for the command-line utility.
* `pkg/protodump/`: Core library package containing binary descriptor scanning heuristics (`scan.go`) and `.proto` file formatting/reconstruction (`proto.go`).
* `fixtures/`: Test binaries and reference `.proto` files used for round-trip validation.

Sources: [cmd/protodump/main.go:1-69](), [pkg/protodump/proto.go:1-248]()

## End-to-End Pipeline Overview

The execution of `protodump` follows a sequential pipeline starting from raw binary input and ending with validated text files written to the target output directory [cmd/protodump/main.go:39-68](). 

```mermaid
graph LR
    Input[""os.Args""] -->|"ScanFile()"| Scan[""protodump.ScanFile()""]
    Scan -->|"[]byte results"| Parse[""protodump.NewFromBytes()""]
    Parse -->|"ProtoDefinition"| Render[""ProtoDefinition.String()""]
    Render -->|"[]byte content"| Write[""main.writeFile()""]
```

1. **Scanning**: The CLI invokes `protodump.ScanFile()` on the target binary, which sweeps through memory buffers using protobuf wire-format heuristics to locate embedded `FileDescriptorProto` messages [cmd/protodump/main.go:39]().
2. **Parsing**: Each discovered byte slice is passed to `protodump.NewFromBytes()`, initializing a `ProtoDefinition` struct backed by Go's official protobuf reflection types [cmd/protodump/main.go:51]().
3. **Reconstruction**: The `ProtoDefinition` stringifies its internal descriptor tree via `String()`, mapping messages, enums, services, and fields back into standard `.proto syntax` [cmd/protodump/main.go:58](), [pkg/protodump/proto.go:18-85]().
4. **Persistence**: The CLI securely writes the generated content to disk using path-sanitized output routines [cmd/protodump/main.go:58]().

For a step-by-step trace of this pipeline, see [End-to-End Pipeline](#1.2).

Sources: [cmd/protodump/main.go:39-68](), [pkg/protodump/proto.go:18-85]()

---

