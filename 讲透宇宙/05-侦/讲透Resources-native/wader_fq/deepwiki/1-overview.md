<!-- source: DeepWiki mcp.deepwiki.com · repo wader/fq · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bump.yml](.github/workflows/bump.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.golangci.yml](.golangci.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [Bumpfile](Bumpfile)
- [CHANGES.md](CHANGES.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [doc/TODO.md](doc/TODO.md)
- [doc/dev.md](doc/dev.md)
- [doc/formats.md](doc/formats.md)
- [doc/formats.svg](doc/formats.svg)
- [doc/formats_diagram.jq](doc/formats_diagram.jq)
- [format/all/all.fqtest](format/all/all.fqtest)
- [format/all/all.go](format/all/all.go)
- [format/format.go](format/format.go)
- [format/matroska/ebml/ebml.go](format/matroska/ebml/ebml.go)
- [format/matroska/matroska.go](format/matroska/matroska.go)
- [format/toml/testdata/toml.fqtest](format/toml/testdata/toml.fqtest)
- [fq.go](fq.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/bitio/readwrite64_test.go](pkg/bitio/readwrite64_test.go)
- [pkg/interp/testdata/gojq.fqtest](pkg/interp/testdata/gojq.fqtest)
- [pkg/interp/testdata/help.fqtest](pkg/interp/testdata/help.fqtest)

</details>



fq is a command-line tool for inspecting, analyzing, and manipulating binary data formats. It provides a powerful query language to parse, transform, and extract information from binary files. fq is inspired by [jq](https://jqlang.github.io/jq/) (a tool for processing JSON data) but extends its functionality to work with binary formats like MP3, MP4, PNG, and many others.

The tool combines the capabilities of several common utilities like jq, hexdump, dd, and gdb into a unified interface for binary file analysis. fq aims to make binary formats more accessible, queryable, and sliceable with a comfortable command-line experience.

For information about using fq in practice, see [Using fq](#4). For details on extending fq with new format decoders, see [Development and Extension](#5).

Sources: [README.md:1-15](), [README.md:16-27]()

## System Architecture

fq's architecture is designed around the concept of decoding binary data into structured representations that can be queried using a JQ-compatible syntax.

```mermaid
flowchart TD
    subgraph "User Interface"
        User["User"] -->|uses| CLI["Command Line Interface"]
        User -->|defines| Query["JQ Query"]
        CLI -->|processes| BinaryFile["Binary File"]
        CLI -->|evaluates| Query
    end

    subgraph "Core Processing"
        BinaryFile -->|input to| FormatRegistry["Format Registry"]
        FormatRegistry -->|selects| FormatDecoder["Format Decoder"]
        FormatDecoder -->|produces| DecodedValue["Decoded Value Tree"]
        Query -->|applied to| DecodedValue
        DecodedValue -->|transformed by| Interpreter["JQ Interpreter"]
        Interpreter -->|produces| Result["Query Result"]
    end

    subgraph "Output"
        Result -->|formatted as| Display["Display (JSON, Tree, etc.)"]
    end
```

The system is composed of several key components:

1. **Command Line Interface**: The entry point for users to interact with fq.
2. **Format Registry**: A central registry that maintains all available format decoders.
3. **Format Decoders**: Format-specific modules that understand how to parse binary formats.
4. **Decoded Value Tree**: A structured representation of the binary data.
5. **JQ Interpreter**: Executes JQ-compatible queries against the decoded value tree.
6. **Display System**: Presents results in various formats (JSON, tree view, etc.).

Sources: [fq.go:1-14](), [README.md:181-214]()

## Decoding Pipeline

Binary data processing in fq follows a pipeline from raw bytes to structured data:

```mermaid
flowchart LR
    Input["Input Binary Data"] --> Probe["Format Probing"]
    Probe -->|auto-detection| Decoder["Format Decoder"]
    Decoder -->|bit-level processing| DecodedValue["Decoded Value Tree"]
    DecodedValue --> JQEval["JQ Expression Evaluation"]
    JQEval --> Output["Output/Display"]
    
    Query["User JQ Query"] --> JQEval
    
    subgraph "Bit-level I/O"
        BitIO["BitIO Library"]
        SectionReader["Section Reader"]
        RangeTracking["Range Tracking"]
    end
    
    Decoder -->|uses| BitIO
    Decoder -->|uses| SectionReader
    Decoder -->|uses| RangeTracking
```

Key aspects of the decoding pipeline:

1. **Format Probing**: fq can automatically detect file formats based on signatures and structure.
2. **Bit-level Precision**: Unlike many tools that operate at byte level, fq's decoder system works at the bit level.
3. **Range Tracking**: fq tracks the bit range of each decoded value, enabling precise navigation within binary structures.
4. **Nested Decoding**: Formats can contain other formats (e.g., MP4 containing AVC), and fq handles these hierarchical relationships.

Sources: [format/format.go:1-39](), [pkg/bitio/readwrite64_test.go:1-72]()

## Format Registry System

The format registry is a central component that manages all format decoders and handles format selection:

```mermaid
flowchart TB
    Registry["Format Registry"]
    Registry -->|contains| FormatGroups["Format Groups"]
    
    FormatGroups --> MediaContainer["Media Container Formats"]
    FormatGroups --> Audio["Audio Formats"]
    FormatGroups --> Video["Video Codecs"]
    FormatGroups --> Image["Image Formats"]
    FormatGroups --> Network["Network Protocols"]
    FormatGroups --> Database["Database Formats"]
    
    MediaContainer -->|includes| MP4["MP4"]
    MediaContainer -->|includes| Matroska["Matroska"]
    Audio -->|includes| MP3["MP3"]
    Audio -->|includes| FLAC["FLAC"]
    Video -->|includes| AVC["H.264/AVC"]
    Image -->|includes| PNG["PNG"]
    Network -->|includes| IPv4["IPv4 Packet"]
    Database -->|includes| Postgres["PostgreSQL"]
    
    Registry -->|enables| FormatDiscovery["Format Discovery"]
    FormatDiscovery -->|uses| ProbeOrder["Probe Order"]
    ProbeOrder -->|prioritizes| BinUnique["Binary Unique"]
    ProbeOrder -->|then| BinFuzzy["Binary Fuzzy"]
    ProbeOrder -->|then| TextJSON["Text JSON"]
    ProbeOrder -->|then| TextFuzzy["Text Fuzzy"]
```

The registry system provides:

1. **Format Organization**: Formats are organized into logical groups (Media, Audio, Video, etc.)
2. **Format Discovery**: Automatic detection of appropriate format decoders for a given binary input
3. **Probe Priority**: Formats have discovery priority to handle ambiguous cases
4. **Extensibility**: New formats can be registered without modifying core code

Sources: [format/format.go:40-191](), [format/all/all.go:1-71](), [doc/formats.md:1-148]()

## Query Language and Interpreter

fq extends the JQ language to work with binary data:

```mermaid
flowchart LR
    Query["User Query"] --> Parser["Query Parser"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> Rewriter["Query Rewriter"]
    Rewriter --> Compiler["Query Compiler"]
    Compiler --> ExecutionEngine["Execution Engine"]
    
    subgraph "Function System"
        CoreFuncs["Core JQ Functions"]
        BinaryFuncs["Binary-specific Functions"]
        DisplayFuncs["Display Functions"]
        UtilityFuncs["Utility Functions"]
    end
    
    ExecutionEngine -->|uses| CoreFuncs
    ExecutionEngine -->|uses| BinaryFuncs
    ExecutionEngine -->|uses| DisplayFuncs
    ExecutionEngine -->|uses| UtilityFuncs
    
    DecodedData["Decoded Binary Data"] --> ExecutionEngine
    ExecutionEngine --> Results["Query Results"]
```

Key features of the query system:

1. **JQ Compatibility**: fq maintains compatibility with standard JQ syntax
2. **Binary Extensions**: Additional functions for working with binary data
3. **Interactive Mode**: A REPL for interactive exploration of binary data
4. **Value Navigation**: Special syntax for navigating within bit ranges

Sources: [pkg/interp/testdata/gojq.fqtest:1-166](), [pkg/interp/testdata/help.fqtest:1-66]()

## Supported Formats

fq supports a wide range of binary formats across different categories:

| Category | Example Formats |
|----------|----------------|
| Media Containers | MP4, Matroska, AVI, MPEG TS |
| Audio | MP3, FLAC, AAC, MIDI |
| Video | H.264/AVC, H.265/HEVC, VP8, VP9 |
| Images | PNG, JPEG, GIF, WebP |
| Network | IPv4, TCP, DNS, TLS |
| Databases | PostgreSQL, SQLite |
| Archives | ZIP, TAR, GZIP, BZIP2 |
| Documents | PDF, XML, JSON, CBOR |

The format system is highly extensible, with over 140 supported formats that can be accessed through a consistent query interface.

Sources: [README.md:32-167](), [format/all/all.fqtest:1-183]()

## Build and Release System

fq employs a robust build and release system:

```mermaid
flowchart TD
    Developer["Developer"] -->|pushes| GitHub["GitHub Repository"]
    
    GitHub -->|triggers| CI["GitHub Actions CI"]
    CI -->|runs| Lint["Code Linting"]
    CI -->|runs| Tests["Unit & Integration Tests"]
    
    Tag["Git Tag"] -->|triggers| Release["Release Workflow"]
    Release -->|uses| GoReleaser["GoReleaser"]
    GoReleaser -->|creates| Binaries["Platform Binaries"]
    GoReleaser -->|updates| Homebrew["Homebrew Tap"]
    
    Makefile["Makefile"] -->|provides| BuildCommands["Build Commands"]
    BuildCommands -->|includes| Test["make test"]
    BuildCommands -->|includes| Build["make build"]
    BuildCommands -->|includes| Doc["make doc"]
    
    Schedule["Daily Schedule"] -->|triggers| Bump["Dependency Updates"]
```

The build system provides:

1. **Continuous Integration**: Automated testing and linting for code quality
2. **Cross-platform Builds**: Builds for macOS, Linux, and Windows
3. **Package Distribution**: Integration with package managers like Homebrew
4. **Dependency Management**: Automatic updates of dependencies

Sources: [.github/workflows/ci.yml:1-61](), [.github/workflows/release.yml:1-26](), [.github/workflows/bump.yml:1-19](), [.goreleaser.yml:1-68](), [Makefile:1-125]()

## Summary

fq provides a powerful and flexible framework for working with binary data formats. By combining jq's query language with a bit-level decoding system and extensive format support, it enables sophisticated binary data analysis from the command line. The architecture emphasizes extensibility, making it easy to add support for new formats while maintaining a consistent interface for querying and transforming binary data.

Sources: [README.md:309-334](), [doc/TODO.md:1-17]()

---

