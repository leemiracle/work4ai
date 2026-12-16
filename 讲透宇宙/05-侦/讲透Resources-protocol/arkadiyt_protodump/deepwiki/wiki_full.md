# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [cmd/protodump/main.go](cmd/protodump/main.go)
- [demo/demo.gif](demo/demo.gif)

</details>



## Purpose and Scope

This page details the installation procedures, build workflows via the `Makefile`, command-line interface (CLI) flags, and operational usage for `protodump`. It acts as the primary onboarding guide for users and developers working with the binary extraction and `.proto` reconstruction utility.

Sources: [README.md:1-12](), [cmd/protodump/main.go:1-69]()

---

## Installation

`protodump` can be installed directly using the Go toolchain by pulling the latest release from the main branch:

```bash
go install github.com/arkadiyt/protodump/cmd/protodump@latest
```

Alternatively, developers can clone the repository and compile the binary locally using the provided build tools.

Sources: [README.md:9-12]()

---

## Makefile Targets

The repository includes a `Makefile` to automate common developer workflows, compilation, formatting, and testing.

| Target | Command | Description |
| :--- | :--- | :--- |
| `build` | `go build -o bin/protodump ./cmd/protodump` | Compiles the CLI binary and outputs it to `bin/protodump` [Makefile:1-2](). |
| `fmt` | `go fmt ./...` | Formats all Go source files in the module recursively [Makefile:4-5](). |
| `test` | `go test -v ./...` | Executes the entire test suite in verbose mode [Makefile:7-8](). |

Sources: [Makefile:1-8]()

---

## Command-Line Interface and Flags

The CLI entry point is defined in `cmd/protodump/main.go` [cmd/protodump/main.go:22-69](). It accepts several command-line flags to control file input, destination directories, and verbosity:

- `-file` (`string`): The target binary file to scan and extract protobuf file descriptors from [cmd/protodump/main.go:28](). If omitted, the usage instructions and flag defaults are printed [cmd/protodump/main.go:33-37]().
- `-output` (`string`): The target output directory where reconstructed `*.proto` files are written [cmd/protodump/main.go:29](). If the directory does not exist, it is created [README.md:11](). Defaults to the current working directory (`cwd`) [cmd/protodump/main.go:23-29]().
- `-v` (`bool`): Enables verbose debug logging [cmd/protodump/main.go:30](). When active, internal operations route through the `Debug` function [cmd/protodump/main.go:15-20]().

Sources: [cmd/protodump/main.go:13-37]()

---

## Example Usage and Demo

To extract embedded protobuf definitions from a compiled binary or image, invoke the utility specifying the target input and destination folder:

```bash
./protodump -file /path/to/binary -output ./extracted_protos
```

An animated demonstration of the tool scanning binaries and dumping `.proto` files is available in the repository root:

![Demo](https://raw.githubusercontent.com/arkadiyt/protodump/main/demo/demo.gif)

### Build and Execution Architecture

The following diagram bridges the natural language conceptual space of building and running `protodump` to the precise code entities responsible for implementation.

```mermaid
graph TD
    UserCLI["User CLI Invocation"] --> MainGo["cmd/protodump/main.go:main()"]
    MakefileTarget["Makefile build target"] --> GoBuild["go build -o bin/protodump ./cmd/protodump"]
    GoBuild --> BinBinary["bin/protodump Executable"]
    BinBinary --> MainGo
    
    subgraph "CLI Flags Processing"
        MainGo --> FileFlag["-file flag (string)"]
        MainGo --> OutputFlag["-output flag (string)"]
        MainGo --> VerboseFlag["-v flag (bool) -> Debug()"]
    end

    subgraph "Core Execution Pipeline"
        FileFlag --> ScanFileCall["protodump.ScanFile()"]
        OutputFlag --> OutputRoot["openOutputDir()"]
        ScanFileCall --> BytesLoop["Result Bytes Iteration"]
        BytesLoop --> ParseBytes["protodump.NewFromBytes()"]
        ParseBytes --> WriteFile["writeFile()"]
    end
```
Sources: [README.md:1-12](), [Makefile:1-8](), [cmd/protodump/main.go:22-69]()

---

# Page: End-to-End Pipeline

# End-to-End Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/protodump/main.go](cmd/protodump/main.go)
- [cmd/protodump/output.go](cmd/protodump/output.go)
- [pkg/protodump/proto.go](pkg/protodump/proto.go)
- [pkg/protodump/scan.go](pkg/protodump/scan.go)

</details>



## Purpose and Scope
This document traces the complete execution flow of `protodump` from raw binary inspection to reconstructed `.proto` file persistence. It details how the CLI runner in `cmd/protodump/main.go` invokes scanning routines in `pkg/protodump/scan.go`, parses descriptors using `pkg/protodump/proto.go`, and safely writes output files via `cmd/protodump/output.go`.

Sources: `cmd/protodump/main.go:1-70`, `pkg/protodump/scan.go:1-102`, `pkg/protodump/proto.go:1-96`, `cmd/protodump/output.go:1-56`

---

## Pipeline Architecture and Flow

The end-to-end pipeline bridges user-facing command-line execution with internal library scanning, wire-format parsing, reflection-based code generation, and secure file system emission.

```mermaid
graph TD
    subgraph CLI ["CLI Space (cmd/protodump)"]
        A["main.go:main"] --> B["output.go:openOutputDir"]
    end

    subgraph Scanning ["Scanning Subsystem (pkg/protodump/scan.go)"]
        A --> C["scan.go:ScanFile"]
        C --> D["scan.go:Scan"]
        D --> E["scan.go:consumeBytes"]
    end

    subgraph Reconstruction ["Reconstruction Subsystem (pkg/protodump/proto.go)"]
        D -->|"--[][]byte--"| F["proto.go:NewFromBytes"]
        F --> G["ProtoDefinition"]
        G --> H["proto.go:Filename"]
        G --> I["proto.go:String"]
    end

    subgraph Persistence ["Persistence Layer (cmd/protodump/output.go)"]
        B --> J["output.go:writeFile"]
        H --> J
        I --> J
    end

    style A fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style F fill:none,stroke:none
    style G fill:none,stroke:none
    style J fill:none,stroke:none
```
Sources: `cmd/protodump/main.go:22-69`, `pkg/protodump/scan.go:53-101`, `pkg/protodump/proto.go:18-95`, `cmd/protodump/output.go:11-55`

---

## Step 1: Binary Scanning (`ScanFile` and `Scan`)

Execution begins in `cmd/protodump/main.go` where `protodump.ScanFile(*file)` is invoked [cmd/protodump/main.go:39-42](). 

1. **File Read**: `ScanFile` reads the raw binary contents into memory via `os.ReadFile` [pkg/protodump/scan.go:53-59]().
2. **Marker Discovery**: `Scan` searches for the `.proto` filename suffix string marker within the byte slice [pkg/protodump/scan.go:65-68]().
3. **Magic Byte Boundary Alignment**: Upon locating the string, `Scan` scans backwards for `magicByte` (`0xa`, representing field 1 length-delimited wire type) to determine the start of the `FileDescriptorProto` record [pkg/protodump/scan.go:74-84]().
4. **Wire Consumption**: `consumeBytes` parses protobuf fields sequentially using `protowire.ConsumeField` until field boundaries or invalid numbers signal the end of the descriptor record [pkg/protodump/scan.go:15-51]().

Sources: `cmd/protodump/main.go:39-42`, `pkg/protodump/scan.go:13-101`

---

## Step 2: Decoding and Representation (`NewFromBytes` and `ProtoDefinition`)

For each extracted byte slice (`[][]byte`), the pipeline instantiates a parser structure:

1. **Parsing Descriptors**: `protodump.NewFromBytes(result)` decodes the raw binary record into a `descriptorpb.FileDescriptorProto` and wraps it into a `protoreflect.FileDescriptor` using protobuf reflection registries.
2. **Definition Struct**: The parsing routines populate the `ProtoDefinition` struct, which maintains internal string builders and state tracking for indentation [pkg/protodump/proto.go:18-24]().

```mermaid
graph TD
    S["scan.go:Scan"] -->|"[][]byte records"| N["protodump.NewFromBytes"]
    N --> PD["ProtoDefinition Struct"]
    PD --> FN["proto.go:Filename()"]
    PD --> STR["proto.go:String()"]
```
Sources: `cmd/protodump/main.go:50-58`, `pkg/protodump/proto.go:18-95`

---

## Step 3: Path Resolution and Serialization (`Filename` and `String`)

Before writing output, the runner queries metadata properties on the `ProtoDefinition` instance:

1. **Filename Resolution**: `definition.Filename()` inspects package options (such as `go_package`) and the descriptor path to determine the relative output file path [pkg/protodump/proto.go:87-95]().
2. **String Serialization**: `definition.String()` compiles the internal `strings.Builder` buffer containing the reconstructed `.proto` source text (emitting syntax declarations, imports, messages, enums, services, and fields) [pkg/protodump/proto.go:19-85]().

Sources: `cmd/protodump/main.go:56-58`, `pkg/protodump/proto.go:18-215`

---

## Step 4: Secure Disk Persistence (`openOutputDir` and `writeFile`)

The final phase persists the generated `.proto` text safely to the target directory:

1. **Root Directory Initialization**: `openOutputDir(*output)` resolves the absolute target path, creates missing directories using `os.MkdirAll`, and binds an `os.Root` handle to mitigate directory traversal vulnerabilities [cmd/protodump/output.go:11-25]().
2. **Path Validation**: `writeFile` validates filename suffixes and characters, localizes paths using `filepath.Localize`, and opens the destination file exclusively (`os.O_EXCL`) [cmd/protodump/output.go:27-44]().
3. **Write and Close**: Content bytes are written and flushed, returning the finalized destination path [cmd/protodump/output.go:46-54]().

Sources: `cmd/protodump/main.go:44-63`, `cmd/protodump/output.go:11-55`

---

# Page: Core Library (pkg/protodump)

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

# Page: Binary Scanning (scan.go)

# Binary Scanning (scan.go)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pkg/protodump/scan.go](pkg/protodump/scan.go)
- [pkg/protodump/scan_test.go](pkg/protodump/scan_test.go)

</details>



## Purpose and Scope

This page covers the technical implementation of binary scanning within `pkg/protodump/scan.go`. The scanning subsystem is responsible for locating and extracting embedded serialized Protocol Buffer `FileDescriptorProto` objects from arbitrary binary files or memory dumps. Because compiled binaries do not explicitly index these descriptors with metadata headers, `protodump` uses a combination of string marker heuristics (`.proto`), wire-format byte patterns (`magicByte 0xa`), and incremental protowire field consumption to accurately bound and extract each descriptor.

Sources: [pkg/protodump/scan.go:1-101]()

---

## 1. Core Scanning Pipeline and Functions

The binary scanning subsystem exposes three primary entry points and helper functions:

* `ScanFile(path string) ([][]byte, error)` [pkg/protodump/scan.go:53-59](): Reads the file at the specified filesystem path into a byte slice and delegates to `Scan`.
* `Scan(data []byte) [][]byte` [pkg/protodump/scan.go:61-101](): Scans a byte slice for embedded protobuf structures by looking for `.proto` filename markers and backtracking to find descriptor start offsets.
* `consumeBytes(data []byte, position int) (int, error)` [pkg/protodump/scan.go:15-51](): Iteratively consumes protocol buffer fields using `google.golang.org/protobuf/encoding/protowire` until a record boundary is reached.

```mermaid
graph TD
    A["ScanFile(path)"] -->|os.ReadFile| B["Scan(data)"]
    B -->|bytes.Index match '.proto'| C["Find magicByte 0xa"]
    C -->|consumeBytes(data, start)| D["protowire.ConsumeField"]
    D -->|Valid length & field rules| E["Extract []byte Descriptor"]
    E -->|Advance slice| B
    
    subgraph "pkg/protodump/scan.go"
    A
    B
    C
    D
    E
    end
```
*Figure 1: High-level data flow of the scanning pipeline.*

Sources: [pkg/protodump/scan.go:15-101]()

---

## 2. Heuristics and Magic Byte Detection

Protocol Buffer `FileDescriptorProto binary structures always begin with specific serialization patterns. In `protodump`, the scanner relies on two primary markers defined in [pkg/protodump/scan.go:12-13]():

```go
const scan = ".proto"
const magicByte = 0xa
```

### The Search and Backtracking Algorithm

1. **Marker Search**: `Scan` uses `bytes.Index` to locate the string `".proto"` within the binary blob [pkg/protodump/scan.go:65](). This corresponds to the filename field typically present as Field 1 in a `FileDescriptorProto`.
2. **Magic Byte Backtracking**: Once `.proto` is found at index `index`, the scanner searches backward using `bytes.LastIndexByte` for `magicByte` (`0x0a`) [pkg/protodump/scan.go:74](). 
   * `0x0a` represents a wire type 2 (Length-Delimited) field with field number 1 (`(1 << 3) | 2 = 0x0a`), which is standard for the `name` field in a `FileDescriptorProto`.
3. **Offset Edge-Case Correction**: If the filename preceding `.proto` is exactly 10 characters long, the found `0x0a` byte might actually represent the length prefix of the string rather than the start of the field header. The code checks for this offset and adjusts the start position back by 1 byte [pkg/protodump/scan.go:82-84]():

```go
if index-start == (magicByte-len(scan)+1) && start > 0 && data[start-1] == magicByte {
    start -= 1
}
```

Sources: [pkg/protodump/scan.go:12-85]()

---

## 3. Protowire Consumption and Boundary Detection

Once a potential start position is identified, `consumeBytes` [pkg/protodump/scan.go:15-51]() parses the stream sequentially using `protowire.ConsumeField` [pkg/protodump/scan.go:19]() to determine the exact length of the serialized `FileDescriptorProto`.

```mermaid
graph TD
    F["consumeBytes(data, position)"] --> G["protowire.ConsumeField(data[position:])"]
    G --> H{"length < 0?"}
    H -->|Yes: Invalid field number| I["Treat as End of Data (Return consumed length)"]
    H -->|Yes: Other parse error| J["Return Parse Error"]
    H -->|No| K{"length == 0?"}
    K -->|Yes| I
    K -->|No| L{"number == 1?"}
    L -->|Yes & consumedFieldOne already true| I
    L -->|Yes & first time| M["Set consumedFieldOne = true"]
    L -->|No| N["position += length"]
    M --> N
    N --> O{"position-start >= len(data)"}
    O -->|Yes| I
    O -->|No| G

    subgraph "pkg/protodump/scan.go"
    F
    G
    H
    I
    J
    K
    L
    M
    N
    O
    end
```
*Figure 2: Control flow of field consumption and boundary detection in `consumeBytes`.*

### Edge Cases Handled in Consumption

* **Adjacent Descriptors**: In compiled binaries, multiple `FileDescriptorProto` blobs are often packed consecutively in memory. Field 1 (`name`) appears at the start of each descriptor. If `consumeBytes` encounters `number == 1` a second time, it concludes that the previous descriptor has ended and terminates consumption [pkg/protodump/scan.go:37-42]().
* **Parse Errors**: Protobuf parsing errors like `"invalid field number"` are intercepted and treated as graceful boundaries (end of the current descriptor) rather than fatal errors [pkg/protodump/scan.go:21-25](). Other malformed wire errors are returned [pkg/protodump/scan.go:26-27]().
* **Bounds Safety**: Explicit checks prevent infinite loops when `length == 0` [pkg/protodump/scan.go:31-33]() and ensure reads do not exceed slice boundaries [pkg/protodump/scan.go:46-49]().

Sources: [pkg/protodump/scan.go:15-51]()

---

# Page: Proto Reconstruction (proto.go)

# Proto Reconstruction (proto.go)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/protodump/proto.go](pkg/protodump/proto.go)

</details>



## Purpose and Scope

This section covers the core machinery responsible for transforming raw binary descriptors or protobuf reflection objects back into valid, human-readable `.proto` source files. Located in `pkg/protodump/proto.go`, this module provides the `ProtoDefinition` type, which manages formatting, indentation, escaping, and structured serialization of services, messages, enums, and fields [pkg/protodump/proto.go:18-24]().

As a parent page, this document provides a high-level overview of the reconstruction architecture, filename resolution, and formatting utilities. For low-level specifics on nesting, syntax editions, and option handling, refer to the respective child pages:
- [Emitting Messages, Enums, Services](#2.2.1)
- [Syntax, Editions, Options and Escaping](#2.2.2)

Sources: [pkg/protodump/proto.go:1-24]()

---

## Core Data Structures: ProtoDefinition

The central entity in proto reconstruction is the `ProtoDefinition` struct [pkg/protodump/proto.go:18-24](). It encapsulates the state required to accumulate `.proto` syntax text while walking reflection descriptors:

```mermaid
graph TD
    A["Input Descriptor bytes"] -->|NewFromBytes| B[ProtoDefinition]
    B --> C["strings.Builder (builder)"]
    B --> D["FileDescriptorProto (pb)"]
    B --> E["FileDescriptor (descriptor)"]
    C --> F["String() Output"]

    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: `ProtoDefinition` state management and composition.*

- `builder`: A `strings.Builder` that accumulates the generated `.proto` file content [pkg/protodump/proto.go:19]().
- `indendation`: Tracks the current nesting depth for proper code formatting [pkg/protodump/proto.go:20]().
- `pb`: A pointer to `descriptorpb.FileDescriptorProto` representing the raw schema structure [pkg/protodump/proto.go:21]().
- `descriptor`: A `protoreflect.FileDescriptor` providing reflection APIs for traversal [pkg/protodump/proto.go:22]().
- `filename`: The resolved target filename for output writing [pkg/protodump/proto.go:23]().

Sources: [pkg/protodump/proto.go:18-24]()

---

## Filename Resolution and Path Utilities

When writing reconstructed `.proto` files to disk, `protodump` determines the target path using metadata stored within the file descriptor. The `Filename()` method evaluates the `go_package` option to adjust directory hierarchies or falls back to the descriptor's internal path [pkg/protodump/proto.go:87-95]().

```mermaid
graph TD
    Start["Filename()"] --> GetGoPkg["pd.pb.GetOptions().GetGoPackage()"]
    GetGoPkg --> CheckSemicolon{"Contains ';'?"}
    CheckSemicolon -->|Yes| ExtractImport["Extract path before ';' and join with base descriptor path"]
    CheckSemicolon -->|No| Fallback["pd.descriptor.Path()"]
    ExtractImport --> Output["Return Filename String"]
    Fallback --> Output

    style Start fill:#fff,stroke:#333,stroke-width:2px
    style GetGoPkg fill:#fff,stroke:#333,stroke-width:2px
    style CheckSemicolon fill:#fff,stroke:#333,stroke-width:2px
    style ExtractImport fill:#fff,stroke:#333,stroke-width:2px
    style Fallback fill:#fff,stroke:#333,stroke-width:2px
    style Output fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Control flow for `Filename()` resolution.*

Additionally, string utilities like `escapeProtoString` handle non-printable characters, quotes, and backslashes to ensure safe string literal emissions in default value declarations [pkg/protodump/proto.go:26-47]().

Sources: [pkg/protodump/proto.go:26-95]()

---

## Component Emission Subsystems

The reconstruction process delegates specific protobuf elements to dedicated writer functions on `ProtoDefinition`. Because these systems involve intricate details regarding nesting, synthetic oneofs, map types, editions, and options, they are documented in detail in the child pages:

1. **Messages, Enums, and Services**: Covered in [Emitting Messages, Enums, Services](#2.2.1), detailing `writeMessage`, `writeEnum`, `writeService`, `writeOneof`, and `writeType` [pkg/protodump/proto.go:97-248]().
2. **Syntax, Options, and Escaping**: Covered in [Syntax, Editions, Options and Escaping](#2.2.2), detailing version identifiers (`proto2`, `proto3`, editions), options emission, and `escapeProtoString`.

Sources: [pkg/protodump/proto.go:26-248]()

---

# Page: Emitting Messages, Enums, Services

# Emitting Messages, Enums, Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/protodump/proto.go](pkg/protodump/proto.go)

</details>



## Purpose and Scope

This section covers the core reconstruction logic within `pkg/protodump/proto.go`, focusing on how high-level Protocol Buffers schema elements—specifically messages, enums, services, RPC methods, fields, maps, oneofs, and reserved ranges—are emitted into valid `.proto` syntax from reflection descriptors (`protoreflect` and `descriptorpb`). 

The engine centers around the `ProtoDefinition` struct, which maintains an internal string builder and indentation state to format the schema text.

Sources: `[pkg/protodump/proto.go:18-24]()`, `[pkg/protodump/proto.go:97-248]()`

---

## 1. Indentation and String Buffer Management

The reconstruction process relies heavily on state tracking within `ProtoDefinition`. Indentation levels are dynamically adjusted when entering or leaving nested scopes like messages, services, enums, and oneofs.

Key helper functions manage string accumulation and quoting:
- `ProtoDefinition.indent()` and `ProtoDefinition.dedent()`: Modify the `indendation` integer counter `[pkg/protodump/proto.go:60-66]()`.
- `ProtoDefinition.writeIndented(s string)`: Prepends spaces according to the current indentation level before writing text `[pkg/protodump/proto.go:68-71]()`.
- `ProtoDefinition.writeQuoted(s string)`: Wraps strings in double quotes while escaping special characters using `escapeProtoString` `[pkg/protodump/proto.go:77-81]()`.

### Architecture: Emission Flow

```mermaid
graph TD
    A["ProtoDefinition"] --> B["indent / dedent"]
    A --> C["writeIndented"]
    A --> D["writeQuoted"]
    C --> E["strings.Builder"]
    D --> F["escapeProtoString"]
    F --> E
```
*Figure 1: Buffer and indentation management via `ProtoDefinition` methods.*

Sources: `[pkg/protodump/proto.go:18-85]()`

---

## 2. Message Emission and Reserved Ranges

Messages are processed by `ProtoDefinition.writeMessage()`, which iterates over a `protoreflect.MessageDescriptor` to write out nested fields, nested types, and reserved constraints.

### Reserved Names and Ranges
Before writing fields, `writeMessage` processes reserved specifications:
1. **Reserved Names**: Iterates over `message.ReservedNames()` and outputs quoted name entries `[pkg/protodump/proto.go:224-229]()`.
2. **Reserved Ranges**: Iterates over `message.ReservedRanges()`. The implementation handles boundary normalization (swapping reversed bounds), adjusts protobuf exclusive range bounds (`reservedRange[1] -= 1`), and correctly formats `to max` when hitting `protowire.MaxValidNumber` `[pkg/protodump/proto.go:231-248]()`.

Sources: `[pkg/protodump/proto.go:217-248]()`

---

## 3. Fields, Types, and Map Handling

Fields and data types are converted using `ProtoDefinition.writeField()` and `ProtoDefinition.writeType()`. 

### Type Resolution (`writeType`)
`writeType` evaluates the `protoreflect.FieldDescriptor` kind:
- **Messages & Enums**: Prepends a leading dot to fully qualify names (e.g., `.package.MessageName`) `[pkg/protodump/proto.go:132-137]()`.
- **Maps**: Recursively calls `writeType` for key and value types inside `map<K, V>` `[pkg/protodump/proto.go:138-143]()`.
- **Primitives**: Emits the standard type kind string (e.g., `int32`, `string`) `[pkg/protodump/proto.go:144-146]()`.

### Cardinality and Defaults (`writeField`)
`writeField` determines field modifier keywords:
- `optional`: Applied if `field.HasOptionalKeyword()` is true `[pkg/protodump/proto.go:170-171]()`.
- `repeated`: Applied if cardinality is `repeated` `[pkg/protodump/proto.go:172-173]()`.
- `required`: Applied if cardinality is `required` under `proto2` syntax `[pkg/protodump/proto.go:174-176]()`.

Default values are serialized with type-specific formatting (string/bytes quoting, enum name resolution) if `field.HasDefault()` is true `[pkg/protodump/proto.go:182-196]()`.

### Natural Language to Code Entity Space: Type Pipeline

```mermaid
graph TD
    A["ProtobufFieldDefinition"] --> B["ProtoDefinition.writeField"]
    B --> C["ProtoDefinition.writeType"]
    C --> D{"FieldKind"}
    D -->|message| E["FieldDescriptor.Message"]
    D -->|enum| F["FieldDescriptor.Enum"]
    D -->|map| G["FieldDescriptor.MapKey/Value"]
    D -->|primitive| H["FieldDescriptor.Kind"]
```
*Mapping field definitions through `writeField` and `writeType`.*

Sources: `[pkg/protodump/proto.go:129-198]()`

---

## 4. Oneofs and Synthetic Oneof Handling

The `ProtoDefinition.writeOneof()` function handles `protoreflect.OneofDescriptor` entities. 

Proto3 optional fields generate *synthetic oneofs* in the reflection layer. `writeOneof` checks `oneof.IsSynthetic()`; if true, it bypasses the `oneof` block wrapper and directly emits the underlying field using `writeField` `[pkg/protodump/proto.go:151-153]()`. Otherwise, it outputs a standard named `oneof` block with indented member fields `[pkg/protodump/proto.go:154-164]()`.

Sources: `[pkg/protodump/proto.go:149-165]()`

---

## 5. Enums, Services, and RPC Methods

Services and enums complete the structural emission capabilities of `ProtoDefinition`:

- **Enums (`writeEnum`)**: Iterates through `enum.Values()`, outputting name-to-number mappings `[pkg/protodump/proto.go:200-215]()`.
- **Services (`writeService`)**: Iterates through `service.Methods()`, delegating individual RPC declarations to `writeMethod` `[pkg/protodump/proto.go:116-127]()`.
- **Methods (`writeMethod`)**: Reconstructs unary and streaming RPC signatures by checking `method.IsStreamingClient()` and `method.IsStreamingServer()`, appending fully-qualified input and output message types `[pkg/protodump/proto.go:97-114]()`.

### Natural Language to Code Entity Space: Service & Enum Pipeline

```mermaid
graph TD
    A["ServiceOrEnumDefinition"] --> B["ProtoDefinition.writeService"]
    A --> C["ProtoDefinition.writeEnum"]
    B --> D["ServiceDescriptor.Methods"]
    D --> E["ProtoDefinition.writeMethod"]
    C --> F["EnumDescriptor.Values"]
```
*Mapping service and enum schema components to emission functions.*

Sources: `[pkg/protodump/proto.go:97-127]()`, `[pkg/protodump/proto.go:200-215]()`

---

# Page: Syntax, Editions, Options and Escaping

# Syntax, Editions, Options and Escaping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/protodump/fixtures/edition.proto](pkg/protodump/fixtures/edition.proto)
- [pkg/protodump/fixtures/escaping.proto2](pkg/protodump/fixtures/escaping.proto2)
- [pkg/protodump/proto.go](pkg/protodump/proto.go)

</details>



This section details how `protodump` handles protobuf syntax versions (proto2, proto3, editions), string escaping mechanics, and filename resolution within the reconstruction subsystem.

---

## String Escaping Implementation

The reconstruction engine converts raw string and byte slice values from descriptors back into valid `.proto` source representations. This requires careful escaping of control characters, quotes, backslashes, and high-bit bytes.

The core escaping logic resides in `escapeProtoString`, which iterates over the input string byte by byte [pkg/protodump/proto.go:26-47]():
- Backslashes (`\`) and double quotes (`"`) are escaped with a leading backslash [pkg/protodump/proto.go:30-33]().
- Newlines (`\n`), carriage returns (`\r`), and tabs (`\t`) are mapped to their respective escape sequences [pkg/protodump/proto.go:34-39]().
- Control characters (`c < 0x20`) and high-bit bytes (`c >= 0x7f`) are formatted into three-digit octal escape sequences (`\%03o`) using `fmt.Fprintf` [pkg/protodump/proto.go:40-41]().
- All other standard ASCII characters are written directly [pkg/protodump/proto.go:42-44]().

Additionally, `ProtoDefinition.writeQuoted` wraps strings in double quotes by invoking `escapeProtoString` [pkg/protodump/proto.go:77-81]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawString["Raw String Containing Control or Special Characters"]
    end
    subgraph "CodeEntitySpace"
        RawString --> escapeProtoString["escapeProtoString(s string)"]
        escapeProtoString --> Eval{"Byte Evaluation"}
        Eval -->|c == '\\' or '\"'| EscapeLiteral["Write Escaped Literal"]
        Eval -->|c == '\n', '\r', '\t'| EscapeControl["Write Escape Sequence"]
        Eval -->|c < 0x20 or c >= 0x7f| EscapeOctal["fmt.Fprintf(&b, \\%03o, c)"]
        Eval -->|Default ASCII| WriteByte["b.WriteByte(c)"]
        EscapeLiteral --> Builder["strings.Builder"]
        EscapeControl --> Builder
        EscapeOctal --> Builder
        WriteByte --> Builder
    end
```
Sources: `[pkg/protodump/proto.go:26-47]`, `[pkg/protodump/proto.go:77-81]()`

---

## Editions and Syntax Handling

Protobuf files can declare syntax via `syntax = "proto2";`, `syntax = "proto3";`, or newer edition declarations such as `edition = "2023";` as seen in test fixtures [pkg/protodump/fixtures/edition.proto:1]().

The function `editionString(d protoreflect.FileDescriptor)` inspects a file descriptor to resolve edition strings [pkg/protodump/proto.go:49-58]():
1. It converts the descriptor into a `FileDescriptorProto` using `protodesc.ToFileDescriptorProto(d)` and fetches the edition string [pkg/protodump/proto.go:50]().
2. It strips the `EDITION_` prefix (e.g., converting `EDITION_2023` to `2023`) [pkg/protodump/proto.go:51-52]().
3. It validates the remainder as a numeric string using `strconv.Atoi` before returning [pkg/protodump/proto.go:53-57]().

Sources: `[pkg/protodump/proto.go:49-58]`, `[pkg/protodump/fixtures/edition.proto:1-1]`

---

## Filename Resolution

When emitting reconstructed `.proto` files, `protodump` determines the output file path using `ProtoDefinition.Filename()` [pkg/protodump/proto.go:87-95](). 

The method inspects the `go_package` option from the underlying file descriptor proto (`pd.pb.GetOptions().GetGoPackage()`) [pkg/protodump/proto.go:88](). If a semicolon separator is present, it extracts the directory path preceding the semicolon and joins it with the base name of the descriptor path using `path.Join` [pkg/protodump/proto.go:89-94](). Otherwise, it falls back directly to `pd.descriptor.Path()` [pkg/protodump/proto.go:90-91]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Descriptor["FileDescriptor / FileDescriptorProto"]
    end
    subgraph "CodeEntitySpace"
        Descriptor --> Filename["pd.Filename()"]
        Filename --> GetGoPackage["pd.pb.GetOptions().GetGoPackage()"]
        GetGoPackage --> CheckIndex["strings.Index(goPackage, ';')"]
        CheckIndex -->|Found| PathJoin["path.Join(goPackage[:index], path.Base(pd.descriptor.Path()))"]
        CheckIndex -->|NotFound| DescriptorPath["pd.descriptor.Path()"]
        
        Descriptor --> editionString["editionString(d protoreflect.FileDescriptor)"]
        editionString --> ToFileDescriptorProto["protodesc.ToFileDescriptorProto(d)"]
        ToFileDescriptorProto --> GetEdition["GetEdition().String()"]
        GetEdition --> TrimPrefix["strings.TrimPrefix(edition, 'EDITION_')"]
    end
```
Sources: `[pkg/protodump/proto.go:49-58]`, `[pkg/protodump/proto.go:87-95]()`

---

# Page: Command-Line Application (cmd/protodump)

# Command-Line Application (cmd/protodump)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/protodump/main.go](cmd/protodump/main.go)
- [cmd/protodump/output.go](cmd/protodump/output.go)

</details>



The `cmd/protodump` package provides the command-line interface binary for the `protodump` utility. It acts as the orchestration layer, accepting a target binary file path, invoking core library routines to scan and parse embedded protobuf definitions, and securely writing the reconstructed `.proto` files to disk.

Sources: `[cmd/protodump/main.go:1-70]`, `[cmd/protodump/output.go:1-55]()`

---

## 3.1. main.go: Flags and Orchestration

The entry point of the CLI application resides in `[cmd/protodump/main.go:22]()`, which parses user-supplied command-line flags such as `-file`, `-output`, and the verbose flag `-v`. It initiates the workflow by calling `protodump.ScanFile` to locate candidate descriptors, iterates through the resulting byte slices, handles errors gracefully without crashing the entire batch on a parse failure, and filters out non-proto outputs by inspecting filenames.

For details, see [main.go: Flags and Orchestration](#3.1).

Sources: `[cmd/protodump/main.go:22-69]()`

---

## 3.2. Secure Output Writing

To prevent path traversal vulnerabilities and malicious overwrites when extracting files from untrusted binaries, the CLI uses handle-based operations centered around `os.Root`. The `openOutputDir` function validates the platform and initializes a secure root handle, while `writeFile` validates filenames, sanitizes paths using `filepath.Localize`, creates nested directories inside the root, and writes files exclusively.

For details, see [Secure Output Writing](#3.2).

Sources: `[cmd/protodump/output.go:11-55]()`

---

### CLI Execution Flow

```mermaid
graph TD
    A["main()"] --> B["flag.Parse()"]
    B --> C["protodump.ScanFile()"]
    C --> D["openOutputDir()"]
    D --> E["protodump.NewFromBytes()"]
    E --> F["definition.Filename()"]
    F --> G["writeFile()"]
```
Sources: `[cmd/protodump/main.go:22-68]`, `[cmd/protodump/output.go:11-54]()`

---

# Page: main.go: Flags and Orchestration

# main.go: Flags and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/protodump/main.go](cmd/protodump/main.go)

</details>



## Purpose and Scope
This page documents `cmd/protodump/main.go`, the command-line entry point for the `protodump` application [cmd/protodump/main.go:1-69](). It covers CLI flag definitions, working directory resolution, verbose debug logging, invocation of the core scanning and parsing subsystems, error tolerance during descriptor processing, and output file filtering.

Sources: [cmd/protodump/main.go:1-69]()

---

## Command-Line Flag Parsing and Initialization
The application initializes by determining the current working directory via `os.Getwd()` to serve as the default destination for extracted `.proto` files [cmd/protodump/main.go:22-26](). It then defines three command-line flags using the standard `flag` package [cmd/protodump/main.go:28-31]():
- `-file`: Specifies the target binary file to extract definitions from [cmd/protodump/main.go:28]().
- `-output`: Specifies the destination directory for reconstructed definitions, defaulting to the current working directory [cmd/protodump/main.go:29]().
- `-v`: Enables verbose debug logging globally [cmd/protodump/main.go:30]().

If the `-file` flag is omitted, the application prints usage instructions and exits [cmd/protodump/main.go:33-37]().

```mermaid
graph TD
    A["Start main()"] --> B["os.Getwd()"]
    B --> C["Define flags: -file, -output, -v"]
    C --> D["flag.Parse()"]
    D --> E{Is *file empty?}
    E -- Yes --> F["Print usage & exit"]
    E -- No --> G["protodump.ScanFile(*file)"]

    subgraph "CLI Initialization"
    A
    B
    C
    D
    E
    F
    end
    
    Sources: [cmd/protodump/main.go:22-37]()
```

Sources: [cmd/protodump/main.go:22-37]()

---

## Scan, Parse, and Filter Orchestration
Once the target binary file is validated, `main()` orchestrates the extraction pipeline by invoking `protodump.ScanFile` to locate embedded descriptors [cmd/protodump/main.go:39-42](). It then establishes a secure output root directory via `openOutputDir` [cmd/protodump/main.go:44-48]().

For each binary byte slice returned by the scanner, `main()` attempts to parse it into a structured definition using `protodump.NewFromBytes` [cmd/protodump/main.go:50-51]().

```mermaid
graph TD
    CLI["cmd/protodump/main.go:main()"] -->|Calls| SF["protodump.ScanFile()"]
    SF -->|Returns [][]byte| Results["Scan Results Iteration"]
    Results -->|Calls| NFB["protodump.NewFromBytes()"]
    NFB -->|Returns *ProtoDefinition| PD["definition.Filename()"]
    PD -->|Filters .proto| WF["cmd/protodump/main.go:writeFile()"]

    Sources: [cmd/protodump/main.go:39-58]()
```

Sources: [cmd/protodump/main.go:39-58]()

---

## Error Tolerance and Debug Logging
To handle malformed or partial descriptor matches gracefully, the orchestration loop exhibits strong error tolerance:
- **Debug Logging**: The package-level `debug` boolean flag [cmd/protodump/main.go:13]() controls the `Debug` helper function [cmd/protodump/main.go:15-20](). When verbose mode (`-v`) is enabled, formatting messages are written to standard output [cmd/protodump/main.go:16-18]().
- **Non-Fatal Parsing Failures**: If `protodump.NewFromBytes` encounters an error when processing a scanned byte sequence, the error is caught, logged via `Debug`, and execution continues to the next result rather than terminating the entire process [cmd/protodump/main.go:51-54]().

Sources: [cmd/protodump/main.go:13-20](), [cmd/protodump/main.go:50-54]()

---

## Output Filtering and Writing
Before writing a reconstructed definition to disk, `main()` inspects the filename resolved by the definition via `definition.Filename()` [cmd/protodump/main.go:56](). 

It performs a suffix check to ensure the filename ends with `.proto` [cmd/protodump/main.go:57](). If the filter passes, the definition string is serialized and written using `writeFile` [cmd/protodump/main.go:58-63](). Unrecognized or non-proto entries are currently skipped for future investigation [cmd/protodump/main.go:64-67]().

Sources: [cmd/protodump/main.go:56-68]()

---

# Page: Secure Output Writing

# Secure Output Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/protodump/output.go](cmd/protodump/output.go)
- [cmd/protodump/output_test.go](cmd/protodump/output_test.go)

</details>



## Purpose and Scope
This page details the secure output writing mechanism implemented in `cmd/protodump/output.go` [cmd/protodump/output.go:1-55]() and tested in `cmd/protodump/output_test.go` [cmd/protodump/output_test.go:1-191](). The subsystem is responsible for safely creating output directories, enforcing containment guarantees against path traversal and symlink escapes, validating reconstructed `.proto` filenames, and writing file contents atomically without risking overwrites or security vulnerabilities.

Sources: `cmd/protodump/output.go`, `cmd/protodump/output_test.go`

---

## Output Directory Initialization (`openOutputDir`)

The output root directory is established via `openOutputDir(dir string) (*os.Root, error)` [cmd/protodump/output.go:11-25](). This function initializes a secure handle-based directory root using Go's `os.Root` abstraction (introduced in modern Go versions to prevent race-resistant path traversal attacks).

### Implementation Details
1. **Platform Support Check**: Operating systems that lack handle-based, race-resistant root support (`js` and `plan9`) are immediately rejected with an error [cmd/protodump/output.go:13-15]().
2. **Absolute Path Resolution**: The target directory path is converted to an absolute path using `filepath.Abs` [cmd/protodump/output.go:17-20]().
3. **Directory Creation**: The directory is created with restrictive permissions (`0700`) via `os.MkdirAll` [cmd/protodump/output.go:21-23]().
4. **Root Handle Opening**: An `os.Root` handle is obtained via `os.OpenRoot(dir)`, which scopes all subsequent file operations inside this directory descriptor [cmd/protodump/output.go:24]().

```mermaid
graph TD
    A["UserCall: openOutputDir"] --> B["CheckPlatform: runtime.GOOS"]
    B -->|JS / Plan9| C["ReturnError: secure output not supported"]
    B -->|Supported OS| D["ResolvePath: filepath.Abs"]
    D --> E["CreateDir: os.MkdirAll"]
    E --> F["OpenRootHandle: os.OpenRoot"]
    F --> G["ReturnOutputRoot: *os.Root"]

    subgraph "Code Entity Space"
    A
    B
    D
    E
    F
    end
```
*Diagram 1: Data flow of `openOutputDir` connecting natural language flow to code entities.*

Sources: `cmd/protodump/output.go:11-25`

---

## File Path Validation and Localization (`writeFile`)

Once an `os.Root` handle is open, reconstructed `.proto` files are written using `writeFile(output *os.Root, filename string, content []byte) (string, error)` [cmd/protodump/output.go:27-55]().

### Validation Rules
Before any filesystem mutation occurs, `writeFile` subjects the target `filename` to strict lexical checks:
* **Extension Check**: The filename must end with `.proto` [cmd/protodump/output.go:29]().
* **Character Restrictions**: The filename must not contain backslashes (`\`) or colons (`:`) [cmd/protodump/output.go:29]().
* **Localization**: `filepath.Localize(filename)` translates slash-separated descriptor paths into platform-native relative paths safely [cmd/protodump/output.go:32-35]().

```mermaid
graph TD
    A["Input: filename"] --> B{"Contains \\ or : or lacks .proto?"}
    B -->|Yes| C["ReturnError: invalid proto filename"]
    B -->|No| D["LocalizePath: filepath.Localize"]
    D -->|Error| E["ReturnError: localization failed"]
    D -->|Success| F["CreateSubdirs: output.MkdirAll"]
    F --> G["OpenFile: output.OpenFile with O_EXCL"]
    G --> H["WriteAndClose: file.Write & file.Close"]

    subgraph "Code Entity Space"
    D
    F
    G
    H
    end
```
*Diagram 2: Validation and file creation pipeline within `writeFile`.*

Sources: `cmd/protodump/output.go:27-55`

---

## Containment and Security Guarantees

Protodump prevents multiple attack vectors through a combination of `os.Root` filesystem APIs and strict flag configurations:

1. **Symlink Escape Mitigation**: By utilizing `os.Root`, path lookups are bound to the root file descriptor. Even if internal symlinks point to external directories or absolute paths, directory creation and file opening operations (`output.MkdirAll`, `output.OpenFile`) fail when attempting to break containment. As demonstrated in `TestWriteFileRejectsExternalDirectoryLinks` [cmd/protodump/output.go:37](), symlinks targeting locations outside the root are properly rejected.
2. **Atomic Exclusive Creation**: Files are opened using `os.O_WRONLY|os.O_CREATE|os.O_EXCL` flags [cmd/protodump/output.go:41](). This guarantees that `writeFile` will fail with `os.ErrExist` if a file already exists at the destination, preventing accidental overwrites of existing assets [cmd/protodump/output_test.go:72-83]().
3. **Windows Device Name Filtering**: Platform-specific device names (such as `NUL`, `CON`, `COM1`) are blocked during name validation and file opening.

Sources: `cmd/protodump/output.go:37-44`, `cmd/protodump/output_test.go:72-138`

---

## Testing Strategy

The test suite in `cmd/protodump/output_test.go` exercises various edge cases to ensure robustness:
* **`TestWriteFileCreatesProto`**: Validates successful writes for flat files, nested directories, and paths containing spaces [cmd/protodump/output_test.go:22-34]().
* **`TestWriteFileRejectsInvalidNamesBeforeCreatingDirectories`**: Ensures that traversal attempts (`../`, absolute paths, empty names, null bytes) are rejected before any directories are created [cmd/protodump/output_test.go:36-54]().
* **`TestWriteFileRejectsExternalDirectoryLinks`**: Verifies that attempts to write through symlinks pointing outside the output root fail securely [cmd/protodump/output_test.go:85-110]().
* **`TestWriteFileAllowsInternalDirectoryLinks`**: Confirms that symlinks confined entirely *within* the root directory function correctly [cmd/protodump/output_test.go:140-150]().

Sources: `cmd/protodump/output_test.go:1-192`

---

# Page: Testing and Build Infrastructure

# Testing and Build Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [pkg/protodump/proto_test.go](pkg/protodump/proto_test.go)

</details>



The testing and build infrastructure of `protodump` ensures correct functionality across multiple operating systems, Go versions, and protocol buffer editions. It combines automated round-trip serialization tests using real `.proto` fixtures with a multi-platform continuous integration (CI) pipeline powered by GitHub Actions [.github/workflows/build.yml:1-14](). 

The following diagram illustrates how natural language testing requirements and build processes map to code entities in the repository:

```mermaid
graph TD
  subgraph "Testing & Build Architecture"
    TestReq["RoundTripTesting"] -->|implementedIn| ProtoTest["pkg/protodump/proto_test.go"]
    ProtoTest -->|drives| Converter["convertProtoToFileDescriptor"]
    ProtoTest -->|validates| Fixtures["pkg/protodump/fixtures/"]
    CIWorkflow[".github/workflows/build.yml"] -->|orchestrates| MatrixBuild["build.matrix.os"]
    MatrixBuild -->|installs| Protoc["protoc-28.1"]
  end
```

Sources: [.github/workflows/build.yml:1-48](), [pkg/protodump/proto_test.go:1-65]()

---

## 4.1 Test Suite and Fixtures

The test suite validates `protodump`'s ability to reconstruct valid `.proto` source representations from compiled binary `FileDescriptorProto` structures [pkg/protodump/proto_test.go:18-65](). It leverages the system `protoc` compiler to dynamically compile test fixtures into descriptor sets, passes them through `NewFromDescriptor`, and asserts strict equality between the original source files and the reconstructed output string [pkg/protodump/proto_test.go:46-65]().

For deep technical details on round-trip testing procedures, fixture formats (`test.proto2`, `test.proto3`, editions, and escaping), and specific test modules like `scan_test.go` or `output_test.go`, see [Test Suite and Fixtures](#4.1).

Sources: [pkg/protodump/proto_test.go:1-65]()

---

## 4.2 CI, Makefile and Dependencies

The project relies on a GitHub Actions matrix workflow to build and verify code integrity across Linux, macOS, and Windows environments [.github/workflows/build.yml:9-14](). The CI script automatically fetches and provisions the required `protoc` compiler release, installs standard protobuf Go plugins, and runs race-detector-enabled test suites (`go test -race ./...`) along with static analysis (`go vet ./...`) [.github/workflows/build.yml:24-48]().

The following diagram details the CI execution flow and its touchpoints with build tooling:

```mermaid
graph TD
  subgraph "CI Execution Flow"
    CI["build.yml"] -->|setupOS| MatrixOS["ubuntu-latest macos-latest windows-latest"]
    MatrixOS -->|downloadProtoc| ProtocInstall["protoc-28.1-archive.zip"]
    ProtocInstall -->|executesTest| GoTest["go test -race ./..."]
    GoTest -->|executesVet| GoVet["go vet ./..."]
    GoVet -->|executesBuild| GoBuild["go build ./cmd/protodump"]
  end
```

For complete information regarding Makefile automation targets, dependency management via `go.mod` and `go.sum`, and repository hygiene settings (`.gitignore`, `.gitattributes`), see [CI, Makefile and Dependencies](#4.2).

Sources: [.github/workflows/build.yml:1-48]()

---

# Page: Test Suite and Fixtures

# Test Status and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [cmd/protodump/output_test.go](cmd/protodump/output_test.go)
- [pkg/protodump/fixtures/test.proto2](pkg/protodump/fixtures/test.proto2)
- [pkg/protodump/fixtures/test.proto3](pkg/protodump/fixtures/test.proto3)
- [pkg/protodump/proto_test.go](pkg/protodump/proto_test.go)
- [pkg/protodump/scan_test.go](pkg/protodump/scan_test.go)

</details>



## Purpose and Scope

This page documents the testing infrastructure, round-trip test suites, fixture files, and security validation tests for `protodump`. The testing suite ensures that `protodump` can correctly ingest binary descriptors generated by `protoc`, accurately reconstruct `.proto` source files across various syntax versions (proto2, proto3, and editions), and safely write files to disk while defending against path traversal and symlink attacks.

---

## 1. Round-Trip Testing Architecture (`proto_test.go`)

The core library tests are located in `pkg/protodump/proto_test.go`. The test suite implements a round-trip validation workflow: it takes raw `.proto` test fixtures, compiles them using the official Google `protoc` compiler into binary `FileDescriptorSet` descriptors, feeds those descriptors into `protodump`'s reconstruction engine (`NewFromDescriptor`), and asserts that the resulting `.proto` text output matches the original fixture files byte-for-byte.

### Key Functions

*   `convertProtoToFileDescriptor(filePath string) (*descriptorpb.FileDescriptorProto, error)`: Spawns the `protoc` compiler via `os/exec` to compile a given fixture into a temporary directory using `--descriptor_set_out`, then unmarshals the resulting bytes into a `descriptorpb.FileDescriptorSet` [pkg/protodump/proto_test.go:18-44].
*   `TestDefinitions(t *testing.T)`: Iterates over all files in the `fixtures/` directory, compiles each via `convertProtoToFileDescriptor`, invokes `NewFromDescriptor`, and compares `actual.String()` against the original file content [pkg/protodump/proto_test.go:46-65].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Test Fixture File (.proto)"]
        B["Reconstructed .proto String"]
    end

    subgraph "Code Entity Space"
        C["convertProtoToFileDescriptor(filePath)"]
        D["protoc CLI"]
        E["descriptorpb.FileDescriptorSet"]
        F["NewFromDescriptor(descriptor)"]
        G["ProtoDefinition.String()"]
        H["TestDefinitions(t *testing.T)"]
    end

    A --> H
    H --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> B
    B --> H

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [pkg/protodump/proto_test.go:1-65]()

---

## 2. Test Fixtures (`fixtures/`)

The `pkg/protodump/fixtures/` directory houses reference `.proto` files used to validate complex language features, edge cases, and distinct syntax versions.

### Proto3 Fixture (`test.proto3`)
The `test.proto3` file validates modern protobuf features [pkg/protodump/fixtures/test.proto3:1-54]:
*   **Syntax Declaration**: `syntax = "proto3";` [pkg/protodump/fixtures/test.proto3:1]
*   **Packages and Options**: Custom packages and file-level options like `go_package` and `php_namespace` [pkg/protodump/fixtures/test.proto3:3-6].
*   **Services & Streaming**: RPC service definitions with unary requests and server-streaming (`stream`) responses [pkg/protodump/fixtures/test.proto3:8-11].
*   **Reserved Ranges and Names**: Field and enum value reservation blocks (`reserved "foo";`, `reserved 4 to 7;`, `reserved 10 to max;`) [pkg/protodump/fixtures/test.proto3:13-22].
*   **Nested Definitions**: Nested messages, nested enums, and fully qualified type references [pkg/protodump/fixtures/test.proto3:24-44].
*   **Explicit Optional Fields**: Explicitly declared `optional` fields under proto3 semantics [pkg/protodump/fixtures/test.proto3:37].

### Proto2 Fixture (`test.proto2`)
The `test.proto2` file exercises legacy proto2 language constructs [pkg/protodump/fixtures/test.proto2:1-19]:
*   **Syntax Declaration**: `syntax = "proto2";` [pkg/protodump/fixtures/test.proto2:1]
*   **Default Values**: Field default value annotations (`[default = "hello"]`, `[default = CORPUS_UNIVERSAL]`, `[default = true]`) [pkg/protodump/fixtures/test.proto2:8-12].
*   **Enums**: Explicit enum declarations with zero-values and named constants [pkg/protodump/fixtures/test.proto2:15-18].

Sources: [pkg/protodump/fixtures/test.proto2:1-19](), [pkg/protodump/fixtures/test.proto3:1-53]()

---

## 3. Output Security and Directory Validation (`output_test.go`)

The command-line application testing suite (`cmd/protodump/output_test.go`) verifies the security hardening of `writeFile` and `openOutputDir`. It ensures that path traversal attempts, symlink escapes, invalid path characters, and reserved Windows device names are strictly rejected.

### Key Test Cases

*   `TestWriteFileCreatesProto`: Verifies successful file creation for normal paths, nested directories, and paths containing spaces [cmd/protodump/output_test.go:22-34].
*   `TestWriteFileRejectsInvalidNamesBeforeCreatingDirectories`: Ensures absolute paths, traversal indicators (`..`), empty names, control characters, and invalid path separators are rejected before directory creation occurs [cmd/protodump/output_test.go:36-54].
*   `TestWriteFileRejectsWindowsDevices`: On Windows platforms, ensures device namespaces like `NUL`, `CON`, and `COM1` are rejected [cmd/protodump/output_test.go:56-70].
*   `TestWriteFileRejectsExternalDirectoryLinks`: Asserts that writing through a symlink pointing to an external directory outside the output root is intercepted and blocked [cmd/protodump/output_test.go:85-109].
*   `TestWriteFilePreservesFileLinks`: Validates behavior when target files are hard links, symlinks, or dangling symlinks [cmd/protodump/output_test.go:111-138].

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["testOutput(t)"]
        B["openOutputDir(path)"]
        C["writeFile(root, name, content)"]
        D["os.Root containment checks"]
    end

    A --> B
    B --> C
    C --> D
    D -- "Valid internal path" --> E["Create / Write File"]
    D -- "Traversal / Symlink escape / Invalid name" --> F["Return Error / Abort"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [cmd/protodump/output_test.go:1-191]()

---

## 4. Scanning Tests (`scan_test.go`)

The `pkg/protodump/scan_test.go` file currently serves as a stub package test file for binary scanning helper logic [pkg/protodump/scan_test.go:1-2].

Sources: [pkg/protodump/scan_test.go:1]()

---

# Page: CI, Makefile and Dependencies

# CI, Pump, Makefile and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Makefile](Makefile)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page details the build infrastructure, continuous integration (CI) workflows, Makefile task definitions, external module dependencies, and repository attributes for `protodump`. It provides an exhaustive account of how the project is compiled, tested across multiple operating systems, and managed via `go.mod` and `.gitattributes`.

---

## 1. GitHub Actions CI Pipeline

The project uses GitHub Actions for continuous integration, defined in [.github/workflows/build.yml](). The workflow triggers on every push and pull request [.github/workflows/build.yml:1-3] with read-only contents permissions [.github/workflows/build.yml:5-6].

The pipeline utilizes a matrix strategy across three major operating systems without failing fast [.github/workflows/build.yml:10-13]:
* `ubuntu-latest`
* `macos-latest`
* `windows-latest`

All jobs run inside a Bash shell environment [.github/workflows/build.yml:15-17] executing the following sequential tasks:
1. **Checkout**: Uses `actions/checkout@v4` to fetch the repository [.github/workflows/build.yml:19].
2. **Go Setup**: Uses `actions/setup-go@v5` configured with the Go version specified in `go.mod` [.github/workflows/build.yml:20-23].
3. **Protoc Installation**: Dynamically detects the runner operating system and architecture, downloads Protocol Buffer compiler v28.1 from GitHub Releases, extracts the binaries, updates `$GITHUB_PATH`, and installs `protoc-gen-go` [.github/workflows/build.yml:24-42].
4. **Testing**: Executes race-detector-enabled tests via `go test -race ./...` [.github/workflows/build.yml:43-44].
5. **Static Analysis**: Runs `go vet ./...` [.github/workflows/build.yml:45-46].
6. **Compilation**: Builds the command-line interface binary via `go build ./cmd/protodump` [.github/workflows/build.yml:47-48].

```mermaid
graph TD
    Trigger["PushOrPullRequest"] --> MatrixJob["GitHubActionsMatrixJob"]
    MatrixJob --> Checkout["actions/checkout@v4"]
    Checkout --> SetupGo["actions/setup-go@v5"]
    SetupGo --> InstallProtoc["DownloadAndExtractProtoc28.1"]
    InstallProtoc --> InstallGenGo["goInstallProtocGenGo"]
    InstallGenGo --> Test["goTestRace"]
    Test --> Vet["goVet"]
    Vet --> Build["goBuildProtodump"]

    sub:CI["Code Entity Space: .github/workflows/build.yml"]
    style sub:CI fill:none,stroke:none
```
*Sources: [.github/workflows/build.yml:1-49]*

---

## 2. Makefile Targets and Development Automation

Local development tasks are managed via a lightweight `Makefile` [Makefile:1-9]. It provides three principal targets for compilation, code formatting, and running the test suite.

| Target | Command | Description |
| :--- | :--- | :--- |
| `build` | `go build -o bin/protodump ./cmd/protodump` | Compiles the CLI binary and places the output into `bin/protodump` [Makefile:1-2]. |
| `fmt` | `go fmt ./...` | Formats all Go source files within the module recursively [Makefile:4-5]. |
| `test` | `go test -v ./...` | Executes all package tests in verbose mode [Makefile:7-8]. |

```mermaid
graph LR
    MakeBuild["make-build"] --> GoBuild["go-build-cmd-protodump"]
    MakeFmt["make-fmt"] --> GoFmt["go-fmt-all"]
    MakeTest["make-test"] --> GoTest["go-test-verbose"]

    sub:Make["Code Entity Space: Makefile"]
    style sub:Make fill:none,stroke:none
```
*Sources: [Makefile:1-9]*

---

## 3. Module Dependencies (`go.mod` and `go.sum`)

The Go module is declared under `github.com/arkadiyt/protodump` with Go version `1.26.8` [go.mod:1-3]. External dependencies are managed explicitly to support testing and protocol buffer reflection parsing.

### Direct Dependencies
* **`github.com/stretchr/testify` (`v1.8.1`)**: Used extensively throughout the test suite for assertions and mocking [go.mod:6].
* **`google.golang.org/protobuf` (`v1.34.2`)**: The core Protocol Buffers library utilized for parsing `FileDescriptorProto`, interacting with protowire fields, and managing reflection options [go.mod:7].

### Indirect Dependencies
Indirect requirements include support libraries for testing diffs and formatting, such as `github.com/davecgh/go-spew`, `github.com/google/go-cmp`, `github.com/pmezard/go-difflib`, and `gopkg.in/yaml.v3` [go.mod:10-15].

```mermaid
graph TD
    ProtodumpMod["github.com/arkadiyt/protodump"] --> Testify["github.com/stretchr/testify-v1.8.1"]
    ProtodumpMod --> Protobuf["google.golang.org/protobuf-v1.34.2"]
    Protobuf --> IndirectCmp["github.com/google/go-cmp"]
    Testify --> IndirectSpew["github.com/davecgh/go-spew"]
    Testify --> IndirectDiff["github.com/pmezard/go-difflib"]
    Testify --> IndirectYaml["gopkg.in/yaml.v3"]

    sub:Deps["Code Entity Space: go.mod"]
    style sub:Deps fill:none,stroke:none
```
*Sources: [go.mod:1-15], [go.sum:1-22]*

---

## 4. Repository Attributes (`.gitattributes`)

To maintain cross-platform consistency—especially during round-trip testing involving test fixtures across Linux, macOS, and Windows runners—line endings for test fixtures are explicitly normalized via [.gitattributes]() [.gitattributes:1-2].

```ini
pkg/protodump/fixtures/* text eol=lf
```

This configuration ensures that all files under `pkg/protodump/fixtures/` use Unix-style LF line endings (`eol=lf`), preventing parsing discrepancies when test assertions compare reconstructed `.proto` definitions against expected fixture files on Windows environments.

*Sources: [.gitattributes:1-2]*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/protodump/output.go](cmd/protodump/output.go)
- [pkg/protodump/proto.go](pkg/protodump/proto.go)
- [pkg/protodump/scan.go](pkg/protodump/scan.go)

</details>



## Purpose and Scope

This wiki page defines domain-specific protobuf terminology and codebase-specific types, constants, and functions used across `protodump`. It provides precise technical definitions paired with exact code pointers to aid navigation and architectural understanding of the binary scanning, descriptor decoding, and secure file reconstruction subsystems.

---

## Core Data Structures and Descriptors

### `ProtoDefinition`
`ProtoDefinition` is the core state container and code generator struct defined in `[pkg/protodump/proto.go:18-24]()`. It accumulates reconstructed `.proto` text via an internal `strings.Builder`, tracks indentation levels, and holds references to both the raw protobuf descriptor proto (`*descriptorpb.FileDescriptorProto`) and the runtime file descriptor (`protoreflect.FileDescriptor`).

```mermaid
graph TD
    A["ProtoDefinition"] --> B["builder (strings.Builder)"]
    A --> C["indendation (int)"]
    A --> D["pb (*descriptorpb.FileDescriptorProto)"]
    A --> E["descriptor (protoreflect.FileDescriptor)"]
    A --> F["filename (string)"]

    sub5["Sources: pkg/protodump/proto.go:18-24"]
    style sub5 fill:none,stroke:none
```
Sources: `[pkg/protodump/proto.go:18-24]()`

### `FileDescriptorProto`
`descriptorpb.FileDescriptorProto` is the protobuf-defined schema message (from `google.golang.org/protobuf/types/descriptorpb`) representing a complete `.proto` file structure. `protodump` uses this structure as an intermediate representation when wrapping raw bytes via reflection and generating textual `.proto` output (`[pkg/protodump/proto.go:21]()`).

Sources: `[pkg/protodump/proto.go:3-16]()`, `[pkg/protodump/proto.go:21]()`

---

## Binary Scanning and Low-Level Parsing

### `magicByte`
`magicByte` is a package-level constant set to `0xa` (`10` decimal) in `[pkg/protodump/scan.go:13]()`. In protobuf binary wire format, `0xa` represents field number 1 (the `name` string field of a `FileDescriptorProto`) encoded with wire type 2 (length-delimited). The scanner uses `magicByte` as a heuristic anchor to locate embedded file descriptors within compiled binaries.

Sources: `[pkg/protodump/scan.go:12-14]()`

### `protowire`
`protowire` refers to the `google.golang.org/protobuf/encoding/protowire` package [pkg/protodump/scan.go:9](), which provides low-level binary parsing primitives. `protodump` utilizes `protowire.ConsumeField` inside `consumeBytes` (`[pkg/protodump/scan.go:19]()`) to iteratively parse TLV (Tag-Length-Value) records without requiring a fully compiled schema.

Sources: `[pkg/protodump/scan.go:9]()`, `[pkg/protodump/scan.go:15-51]()`

### `Scan` and `ScanFile`
`Scan` (`[pkg/protodump/scan.go:61-101]`) and `ScanFile` (`[pkg/protodump/scan.go:53-59]()`) implement the primary heuristic byte-scanning engine. They search binary data for the `.proto` string suffix [pkg/protodump/scan.go:12](), trace backward to locate the `magicByte` anchor, and consume valid protobuf field streams to isolate embedded descriptor blocks.

```mermaid
graph TD
    NaturalInput["Binary File / Memory Dump"] --> CodeScanFile["ScanFile (path string)"]
    CodeScanFile --> CodeScan["Scan (data []byte)"]
    CodeScan --> CodeIndex["bytes.Index (.proto)"]
    CodeIndex --> CodeMagic["bytes.LastIndexByte (magicByte 0xa)"]
    CodeMagic --> CodeConsume["consumeBytes (protowire.ConsumeField)"]
    CodeConsume --> ResultList["Extracted Descriptor Byte Slices"]

    subScanSources["Sources: pkg/protodump/scan.go:53-101"]
    style subScanSources fill:none,stroke:none
```
Sources: `[pkg/protodump/scan.go:12-101]()`

---

## Protobuf Evolution and Schema Features

### Editions
Editions are modern protobuf version specifiers introduced to replace fixed `proto2` and `proto3` syntax declarations. `protodump` handles editions via `editionString()` (`[pkg/protodump/proto.go:49-58]()`), which inspects the `FileDescriptorProto` edition enum value and normalizes it into a version string.

Sources: `[pkg/protodump/proto.go:49-58]()`

### Synthetic Oneof
A synthetic oneof is an implementation detail in protobuf reflection where optional fields in `proto3` (or fields defined with explicit presence) are modeled under the hood as a single-element `oneof` construct. `protodump` detects synthetic oneofs in `writeOneof` (`[pkg/protodump/proto.go:151-165]()`) and unwraps them to emit standard field declarations rather than rendering artificial `oneof` blocks in the reconstructed source.

Sources: `[pkg/protodump/proto.go:149-165]()`

---

## Security and File System Operations

### `os.Root`
`os.Root` is a capability-based directory handle introduced in Go standard library (`os.OpenRoot`) used by `protodump` to perform secure file system operations. Defined in `[cmd/protodump/output.go:11-25]()` (`openOutputDir`), `os.Root` restricts all subsequent file creations and directory lookups to the designated output root directory, defending against path traversal vulnerabilities (such as malicious symlink escapes or absolute path injections in descriptor filenames).

```mermaid
graph TD
    CLIInput["CLI Output Directory Flag"] --> CodeOpenRoot["openOutputDir (os.OpenRoot)"]
    CodeOpenRoot --> OSContainer["os.Root Directory Handle"]
    OSContainer --> CodeWriteFile["writeFile (output.OpenFile)"]
    CodeWriteFile --> ValidatedOutput["Contained File on Disk"]

    subOutputSources["Sources: cmd/protodump/output.go:11-55"]
    style subOutputSources fill:none,stroke:none
```
Sources: `[cmd/protodump/output.go:11-55]()`