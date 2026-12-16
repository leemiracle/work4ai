# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/formats.md](doc/formats.md)
- [doc/formats.svg](doc/formats.svg)
- [doc/formats_diagram.jq](doc/formats_diagram.jq)
- [format/all/all.fqtest](format/all/all.fqtest)
- [format/all/all.go](format/all/all.go)
- [format/bits/testdata/test.fqtest](format/bits/testdata/test.fqtest)
- [format/bzip2/bzip2.go](format/bzip2/bzip2.go)
- [format/flac/flac.go](format/flac/flac.go)
- [format/flac/flac_frame.go](format/flac/flac_frame.go)
- [format/format.go](format/format.go)
- [format/gif/gif.go](format/gif/gif.go)
- [format/gzip/gzip.go](format/gzip/gzip.go)
- [format/id3/id3v2.go](format/id3/id3v2.go)
- [format/id3/testdata/txxx-wxxx](format/id3/testdata/txxx-wxxx)
- [format/id3/testdata/txxx-wxxx.fqtest](format/id3/testdata/txxx-wxxx.fqtest)
- [format/json/json.go](format/json/json.go)
- [format/mpeg/avc_nalu.go](format/mpeg/avc_nalu.go)
- [format/mpeg/hevc_nalu.go](format/mpeg/hevc_nalu.go)
- [format/mpeg/mp3_frame.go](format/mpeg/mp3_frame.go)
- [format/ogg/ogg_page.go](format/ogg/ogg_page.go)
- [format/png/png.go](format/png/png.go)
- [format/toml/testdata/toml.fqtest](format/toml/testdata/toml.fqtest)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/colorjson/encoder.go](internal/colorjson/encoder.go)
- [pkg/decode/decode.go](pkg/decode/decode.go)
- [pkg/interp/binary.go](pkg/interp/binary.go)
- [pkg/interp/binary.jq](pkg/interp/binary.jq)
- [pkg/interp/decode.go](pkg/interp/decode.go)
- [pkg/interp/decode.jq](pkg/interp/decode.jq)
- [pkg/interp/testdata/argvars.fqtest](pkg/interp/testdata/argvars.fqtest)
- [pkg/interp/testdata/binary.fqtest](pkg/interp/testdata/binary.fqtest)
- [pkg/interp/testdata/completion.fqtest](pkg/interp/testdata/completion.fqtest)
- [pkg/interp/testdata/gojq.fqtest](pkg/interp/testdata/gojq.fqtest)

</details>



This document describes the fundamental architecture of fq, explaining the core components that enable binary data inspection and manipulation. It covers the high-level design, decoder framework, value representation, and processing pipeline.

For details about the JQ-compatible query language, see [JQ Query Language and Interpreter](#2.1). For information about the bit-level decoding system, see [Bitstream Decoding Framework](#2.2).

## System Overview

fq is built around a flexible architecture that enables precise binary format decoding, structured data representation, and powerful query capabilities. The system processes data through several key phases: binary input, format detection, decoding, and query execution.

```mermaid
flowchart TD
    subgraph "User Interaction"
        CLI["Command Line Interface"]
        Query["JQ-compatible Query"]
    end

    subgraph "Core Subsystems"
        Decoder["Decoder Framework"]
        Registry["Format Registry"]
        Interpreter["Query Interpreter"]
        ValueSystem["Value System"]
    end

    subgraph "Binary Processing"
        BitIO["Bit-level I/O"]
        Formats["Format Decoders"]
    end

    CLI --> Decoder
    CLI --> Query
    Query --> Interpreter
    
    Decoder --> BitIO
    Decoder --> Registry
    Registry --> Formats
    Decoder --> ValueSystem
    
    Interpreter --> ValueSystem
    BitIO --> Formats
    
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Core Subsystems core;
```

Sources: [pkg/decode/decode.go:20-1830](), [format/format.go:1-412](), [pkg/interp/decode.go:1-739]()

The high-level workflow consists of:

1. User invokes fq with a file and optional query
2. The system identifies the appropriate decoder
3. Binary data is decoded into a structured representation
4. Queries are executed against the decoded data
5. Results are displayed to the user

## Registry and Format System

The format registry is a central component that manages all available decoders and determines which to use for a given binary input.

```mermaid
classDiagram
    class Group {
        Name string
        Formats []*Format
        DefaultInArg any
    }
    
    class Format {
        Name string
        Description string
        RootName string
        RootArray bool
        ProbeOrder int
        DecodeFn function
        Dependencies []Dependency
        Groups []*Group
        DefaultInArg any
    }
    
    class Registry {
        RegisterFormat(Group, Format)
        Group(name) *Group
        Groups() []*Group
    }
    
    Registry "1" --> "*" Group : manages
    Group "1" --> "*" Format : contains
    Format "*" --> "*" Group : belongs to
```

Sources: [format/format.go:38-191](), [pkg/interp/decode.go:39-155](), [format/all/all.go:1-71]()

The registry system:

1. **Format Groups**: Formats are organized into groups (like "image", "audio", etc.)
2. **Format Registration**: Each format decoder registers itself with the registry
3. **Format Discovery**: The system determines which format to use based on probing
4. **Dependencies**: Formats can depend on other formats (e.g., an MP4 decoder depends on various video codec decoders)

The format registration code can be seen in multiple format implementation files, following this pattern:

```
interp.RegisterFormat(
    format.FORMAT_NAME,
    &decode.Format{
        Description: "Format description",
        Groups: []*decode.Group{format.Group1, format.Group2},
        DecodeFn: formatDecodeFunction,
        Dependencies: []decode.Dependency{...},
    })
```

Sources: [format/flac/flac.go:16-33](), [format/id3/id3v2.go:22-34](), [format/gzip/gzip.go:22-33]()

## Decoding Framework

The decoding framework is responsible for transforming binary data into a structured representation that can be queried.

```mermaid
flowchart TD
    Input["Binary Input"]
    Probe["Format Probing"]
    Decoder["Format Decoder"]
    ValueTree["Decoded Value Tree"]
    
    Input --> Probe
    Probe --> Decoder
    Decoder --> ValueTree
    
    subgraph "Decoding Process"
        D["Decoder (D struct)"]
        BB["BitIO Reader"]
        FieldMethods["Field Methods\n- FieldU8\n- FieldStruct\n- FieldArray\n- etc."]
        ValueBuilding["Value Building"]
    end
    
    Decoder --> D
    D --> BB
    D --> FieldMethods
    FieldMethods --> ValueBuilding
    ValueBuilding --> ValueTree
```

Sources: [pkg/decode/decode.go:44-176](), [pkg/decode/decode.go:177-876]()

The key components of the decoding framework are:

1. **Format Probing**: Determining which decoder to use for a given binary input
2. **Decoder (D struct)**: The main interface for format decoders to read binary data
3. **Bit-level I/O**: Precision reading of binary data at the bit level
4. **Field Methods**: Helper methods for reading common data structures
5. **Value Building**: Constructing a hierarchical tree of decoded values

## Value Representation

Decoded binary data is represented through a structured value system that maintains metadata about the decoded values.

```mermaid
classDiagram
    class Value {
        Name string
        V ValueValue
        Format *Format
        Parent *Value
        Range Range
        RootReader BitReader
        IsRoot bool
    }
    
    class Compound {
        IsArray bool
        Children []*Value
        ByName map[string]*Value
        Description string
    }
    
    class Scalar {
        <<interface>>
        ScalarValue() any
        ScalarActual() any
        ScalarSym() any
        ScalarFlags() uint
        ScalarDescription() string
    }
    
    Value "1" --> "1" ValueValue : contains
    ValueValue <|-- Compound
    ValueValue <|-- Scalar
    Compound "1" --> "*" Value : children
```

Sources: [pkg/decode/decode.go:44-176](), [pkg/interp/decode.go:330-437]()

The value system:

1. **Value**: The main structure representing a decoded value
2. **Compound Values**: Represent structured data (arrays or objects)
3. **Scalar Values**: Represent primitive values with potential symbolic representations
4. **Range and Position**: Each value maintains its position in the original binary data
5. **Hierarchy**: Values form a tree structure reflecting the structure of the decoded data

## Query Processing Pipeline

Queries are processed through an interpreter that extends the gojq library to work with binary decoded values.

```mermaid
flowchart TD
    Query["Query String"]
    Parser["Query Parser"]
    AST["Abstract Syntax Tree"]
    Interpreter["Query Interpreter"]
    Results["Query Results"]
    
    Query --> Parser
    Parser --> AST
    AST --> Interpreter
    
    DecodedValue["Decoded Value Tree"]
    Interpreter --> Results
    DecodedValue --> Interpreter
    
    subgraph "Binary Value Extensions"
        ExtFunctions["Binary-specific Functions"]
        ExtOperators["Extended Operators"]
        ValueConversion["Value Conversion"]
    end
    
    ExtFunctions --> Interpreter
    ExtOperators --> Interpreter
    ValueConversion --> Interpreter
```

Sources: [pkg/interp/decode.go:156-187](), [pkg/interp/decode.go:288-507]()

The query processing system:

1. **Query Parsing**: Parsing the JQ-compatible query language
2. **AST Processing**: Working with the abstract syntax tree of the query
3. **Extended Functions**: Binary-specific functions added to the query language
4. **Value Conversion**: Converting between fq's value system and gojq's value system
5. **Query Execution**: Executing the query against the decoded value tree

## Interaction Between Components

The core architecture components interact in a pipeline that processes binary data from input to query result:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Registry as "Format Registry"
    participant Decoder as "Decoder Framework"
    participant ValueSystem as "Value System"
    participant Interpreter as "Query Interpreter"
    
    User->>CLI: fq 'query' file.bin
    CLI->>Registry: Determine format
    Registry-->>CLI: Selected decoder
    
    CLI->>Decoder: Decode binary
    Decoder->>Registry: Resolve dependencies
    Registry-->>Decoder: Required format decoders
    
    Decoder->>ValueSystem: Build value tree
    ValueSystem-->>CLI: Decoded structure
    
    CLI->>Interpreter: Execute query
    Interpreter->>ValueSystem: Access decoded values
    ValueSystem-->>Interpreter: Value data
    Interpreter-->>CLI: Query result
    CLI-->>User: Display result
```

Sources: [pkg/interp/decode.go:175-296](), [pkg/decode/decode.go:44-176]()

## Format Extension System

fq is designed to be extensible with new binary format decoders. The format registration system allows for easy addition of new decoders.

| Component | Purpose | Example |
|-----------|---------|---------|
| Format Registration | Registers a new format decoder | `interp.RegisterFormat(format.MP3, &decode.Format{...})` |
| Format Group Association | Assigns the format to groups | `Groups: []*decode.Group{format.Probe, format.Audio}` |
| Decode Function | Function that decodes the binary format | `DecodeFn: mp3Decode` |
| Format Dependencies | Other formats this format depends on | `Dependencies: []decode.Dependency{...}` |
| Format Options | Configurable options for the decoder | `DefaultInArg: format.MP3_In{...}` |

Sources: [format/id3/id3v2.go:22-34](), [format/flac/flac.go:21-33](), [format/mp3/mp3.go:22-35]()

The combination of these components creates a flexible and powerful system for working with binary data, allowing fq to support a wide range of formats while maintaining a consistent interface for querying and manipulating the decoded data.

---

# Page: JQ Query Language and Interpreter

# JQ Query Language and Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/usage.md](doc/usage.md)
- [format/bits/testdata/test.fqtest](format/bits/testdata/test.fqtest)
- [format/json/jq.jq](format/json/jq.jq)
- [format/json/json.go](format/json/json.go)
- [format/json/testdata/jq.fqtest](format/json/testdata/jq.fqtest)
- [internal/colorjson/encoder.go](internal/colorjson/encoder.go)
- [pkg/interp/.jq-lsp.jq](pkg/interp/.jq-lsp.jq)
- [pkg/interp/binary.go](pkg/interp/binary.go)
- [pkg/interp/binary.jq](pkg/interp/binary.jq)
- [pkg/interp/decode.go](pkg/interp/decode.go)
- [pkg/interp/decode.jq](pkg/interp/decode.jq)
- [pkg/interp/eval.jq](pkg/interp/eval.jq)
- [pkg/interp/funcs.jq](pkg/interp/funcs.jq)
- [pkg/interp/init.jq](pkg/interp/init.jq)
- [pkg/interp/internal.jq](pkg/interp/internal.jq)
- [pkg/interp/interp.go](pkg/interp/interp.go)
- [pkg/interp/interp.jq](pkg/interp/interp.jq)
- [pkg/interp/options.jq](pkg/interp/options.jq)
- [pkg/interp/query.jq](pkg/interp/query.jq)
- [pkg/interp/repl.jq](pkg/interp/repl.jq)
- [pkg/interp/testdata/args.fqtest](pkg/interp/testdata/args.fqtest)
- [pkg/interp/testdata/argvars.fqtest](pkg/interp/testdata/argvars.fqtest)
- [pkg/interp/testdata/binary.fqtest](pkg/interp/testdata/binary.fqtest)
- [pkg/interp/testdata/completion.fqtest](pkg/interp/testdata/completion.fqtest)
- [pkg/interp/testdata/debug.fqtest](pkg/interp/testdata/debug.fqtest)
- [pkg/interp/testdata/exitcode.fqtest](pkg/interp/testdata/exitcode.fqtest)
- [pkg/interp/testdata/hexdump.fqtest](pkg/interp/testdata/hexdump.fqtest)
- [pkg/interp/testdata/incudepath.fqtest](pkg/interp/testdata/incudepath.fqtest)
- [pkg/interp/testdata/inputs.fqtest](pkg/interp/testdata/inputs.fqtest)
- [pkg/interp/testdata/options.fqtest](pkg/interp/testdata/options.fqtest)
- [pkg/interp/testdata/raw.fqtest](pkg/interp/testdata/raw.fqtest)
- [pkg/interp/testdata/repl.fqtest](pkg/interp/testdata/repl.fqtest)

</details>



This page documents the JQ query language implementation and interpreter in fq. As a core component of fq, the interpreter executes queries that inspect, filter, and transform binary data representations. While based on the popular [jq](https://stedolan.github.io/jq/) query language, fq extends it with capabilities specific to binary format handling.

For information about the Bitstream Decoding Framework that processes binary data before querying, see [Bitstream Decoding Framework](#2.2).

## Architecture Overview

The JQ interpreter in fq uses a modified version of the [gojq](https://github.com/itchyny/gojq) library as its foundation. This provides a complete implementation of the jq language with several fq-specific extensions to handle binary data.

```mermaid
flowchart TD
    UserQuery["User Query"] --> Parser["Query Parser"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> Compiler["Query Compiler"]
    Compiler --> CompiledQuery["Compiled Query"]
    
    InputData["Input Data"] --> Decoder["Format Decoder"]
    Decoder --> DecodedData["Decoded Data Structure"]
    
    CompiledQuery --> ExecutionEngine["Execution Engine"]
    DecodedData --> ExecutionEngine
    RegisteredFunctions["Registered Functions"] --> ExecutionEngine
    
    ExecutionEngine --> QueryResult["Query Result"]
    QueryResult --> OutputFormatter["Output Formatter"]
    OutputFormatter --> Display["Display (JSON, Tree, etc.)"]
    
    subgraph "Function Registration System"
        FunctionRegistry["Function Registry"]
        CoreFunctions["Core JQ Functions"]
        BinaryFunctions["Binary-specific Functions"]
        DecodeFunctions["Decode Functions"]
        DisplayFunctions["Display Functions"]
        
        CoreFunctions --> FunctionRegistry
        BinaryFunctions --> FunctionRegistry
        DecodeFunctions --> FunctionRegistry
        DisplayFunctions --> FunctionRegistry
    end
    
    FunctionRegistry --> RegisteredFunctions
```

Sources: [pkg/interp/interp.go:1-110](), [pkg/interp/interp.go:301-439]()

## Interpreter Components

The interpreter consists of several key components working together to process queries:

| Component | Purpose |
|-----------|---------|
| Parser | Converts jq query strings into an abstract syntax tree |
| Compiler | Transforms the AST into an executable form |
| Execution Engine | Runs the compiled query against input data |
| Function Registry | Manages built-in and user-defined functions |
| Module System | Handles including and importing other jq files |
| REPL | Provides interactive query execution interface |

Sources: [pkg/interp/interp.go:110-300](), [pkg/interp/repl.jq:1-50]()

### The Interp Structure

The central component is the `Interp` struct, which coordinates the execution of JQ queries:

```mermaid
classDiagram
    class Interp {
        +Registry *Registry
        +OS OS
        -initQuery *gojq.Query
        -includeCache map[string]*gojq.Query
        -interruptStack *ctxstack.Stack
        -state *any
        +EvalInstance EvalInstance
        +New()
        +Stop()
        +Main()
        +Eval()
        +EvalFunc()
    }
    
    class EvalInstance {
        +Ctx context.Context
        +Output io.Writer
        +IsCompleting bool
        -includeSeen map[string]struct{}
    }
    
    class Registry {
        +EnvFuncFns []func
        +Formats []*Format
        +Groups() []*Group
    }
    
    class OS {
        +Platform()
        +Stdin()
        +Stdout()
        +Stderr()
        +InterruptChan()
        +Args()
        +Environ()
        +ConfigDir()
        +FS()
        +Readline()
        +History()
    }
    
    Interp --> "1" EvalInstance : contains
    Interp --> "1" Registry : contains
    Interp --> "1" OS : contains
```

Sources: [pkg/interp/interp.go:128-343]()

## Query Execution Flow

When a query is executed, it follows a specific flow through the interpreter:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Interp as "Interpreter"
    participant Parser as "Parser"
    participant Compiler as "Compiler"
    participant Exec as "Execution Engine"
    participant FuncReg as "Function Registry"
    
    User->>+Interp: Submit Query
    Interp->>+Parser: Parse Query
    Parser-->>-Interp: Return AST
    
    Interp->>+Compiler: Compile AST
    Compiler->>+FuncReg: Get Registered Functions
    FuncReg-->>-Compiler: Return Functions
    Compiler-->>-Interp: Return Compiled Query
    
    Interp->>+Exec: Execute Query on Input
    Exec-->>-Interp: Return Results
    
    Interp-->>-User: Display Results
```

Sources: [pkg/interp/interp.go:784-985](), [pkg/interp/interp.go:986-1027]()

## Extended Type System

fq extends jq's type system to handle binary data effectively:

### Decode Value Type

The most important extension is the `DecodeValue` type, which represents decoded binary data:

```mermaid
classDiagram
    class DecodeValue {
        +dv *decode.Value
        +out any
        +DecodeValue() *decode.Value
        +Display() error
        +ToBinary() Binary
        +ExtType() string
        +ExtKeys() []string
    }
    
    class ArrayDecodeValue {
        +decodeValueBase
        +Base gojqx.Base
        +*decode.Compound
        +JQValueSliceLen()
        +JQValueLength()
        +JQValueIndex()
        +JQValueSlice()
    }
    
    class StructDecodeValue {
        +decodeValueBase
        +Base gojqx.Base
        +*decode.Compound
        +JQValueLength()
        +JQValueKey()
        +JQValueEach()
        +JQValueKeys()
    }
    
    class Binary {
        +br bitio.ReaderAtSeeker
        +r ranges.Range
        +unit int
        +pad int64
        +ExtType() string
        +ExtKeys() []string
        +ToBinary() Binary
    }
    
    DecodeValue <|-- ArrayDecodeValue
    DecodeValue <|-- StructDecodeValue
    DecodeValue --> Binary : converts to
```

Sources: [pkg/interp/decode.go:32-617](), [pkg/interp/binary.go:27-450]()

### Binary Type

The `Binary` type represents raw binary data with operations to extract and manipulate:

| Binary Operation | Description |
|-----------------|-------------|
| `tobits` | Convert input to binary with bit as unit |
| `tobytes` | Convert input to binary with byte as unit |
| `tobitsrange` | Convert input to binary with bit as unit preserving source range |
| `tobytesrange` | Convert input to binary with byte as unit preserving source range |
| Indexing (`.[i]`) | Access bit or byte at index i |
| Slicing (`.[i:j]`) | Extract range of bits or bytes |
| `explode` | Convert to array of integer values |

Sources: [pkg/interp/binary.go:293-450](), [pkg/interp/binary.jq:1-7](), [doc/usage.md:386-430]()

## Function Registration System

fq extends jq with numerous functions through a registration system:

```mermaid
flowchart TD
    FunctionRegistry["Function Registry"] --> CoreFuncs["Core JQ Functions"]
    FunctionRegistry --> BinaryFuncs["Binary Functions"]
    FunctionRegistry --> DecodeFuncs["Decode Functions"]
    FunctionRegistry --> DisplayFuncs["Display Functions"]
    FunctionRegistry --> EncodingFuncs["Encoding Functions"]
    
    subgraph "Binary Functions"
        toBits["tobits/tobitsrange"]
        toBytes["tobytes/tobytesrange"]
        binary["binary operations"]
    end
    
    subgraph "Decode Functions"
        decode["decode/from_FORMAT"]
        probe["probe"]
        tovalue["tovalue"]
        toactual["toactual"]
        format["format"]
    end
    
    subgraph "Display Functions"
        display["display/d/da/dd/dv"]
        hexdump["hexdump/hd"]
    end
    
    RegisterFunc["RegisterFunc/RegisterIter"] --> |"Registers"| FunctionRegistry
    
    InitFunc["init() function"] --> RegisterFunc
```

Sources: [pkg/interp/interp.go:56-79](), [pkg/interp/decode.go:24-28](), [pkg/interp/binary.go:22-25]()

## Module System

The interpreter includes a module system that allows including external JQ files:

```mermaid
flowchart TD
    UserQuery["User Query with include"] --> Parser["Parser"]
    Parser --> ModuleProcessor["Module Processor"]
    
    ModuleProcessor --> PathResolver["Path Resolver"]
    
    PathResolver --> BuiltinFS["@builtin/ Path"]
    PathResolver --> ConfigFS["@config/ Path"]
    PathResolver --> RelativeFS["Relative Paths"]
    
    BuiltinFS --> EmbeddedFiles["Embedded JQ Files"]
    ConfigFS --> UserConfig["User Config Directory"]
    RelativeFS --> WorkingDir["Working Directory"]
    RelativeFS --> IncludePaths["Include Paths (-L)"]
    
    BuiltinFS --> ModuleCache["Module Cache"]
    ConfigFS --> ModuleCache
    RelativeFS --> ModuleCache
    
    ModuleCache --> ModuleCompiler["Module Compiler"]
    ModuleCompiler --> CompiledModule["Compiled Module"]
```

Sources: [pkg/interp/interp.go:724-776](), [pkg/interp/interp.go:825-946]()

## REPL (Read-Eval-Print Loop)

The interpreter includes an interactive REPL for executing queries:

```mermaid
flowchart TD
    UserInput["User Input"] --> ReadExpr["Read Expression"]
    ReadExpr --> EvalExpr["Evaluate Expression"]
    EvalExpr --> DisplayResult["Display Result"]
    DisplayResult --> PromptUser["Prompt User"]
    PromptUser --> UserInput
    
    UserInput --> |"Ctrl+D"| Exit["Exit REPL"]
    UserInput --> |"Interrupt"| Cancel["Cancel Current Evaluation"]
    Cancel --> PromptUser
    
    ReadExpr --> |"Tab Completion"| Completion["Completion Engine"]
    Completion --> CompletionOptions["Completion Options"]
    CompletionOptions --> ReadExpr
```

Sources: [pkg/interp/repl.jq:110-239](), [doc/usage.md:177-231]()

## Query Language Features

In addition to standard jq functionality, fq adds several extensions to the language:

### Extended JQ Syntax

| Feature | Description |
|---------|-------------|
| Raw Strings | Using backticks ``` \`string\` ``` for unprocessed strings |
| Integer Literals | Support for hexadecimal `0xab`, octal `0o77`, and binary `0b101` |
| Try Include | Using `include "file?"` for optional inclusion |
| Hidden Keys | Some values have keys hidden from normal `keys` function |
| Extension Types | Additional types like binary and decode value |

Sources: [doc/usage.md:348-358]()

### Key Differences from jq

fq extends jq's capability while maintaining compatibility:

1. Includes all standard jq functionality
2. Adds arbitrary-precision integers via gojq
3. Provides binary data manipulation functions
4. Integrates with the binary decoding system
5. Adds interactive features for binary inspection

Sources: [doc/usage.md:348-358](), [doc/usage.md:359-387]()

## Display Functions

fq provides specialized display functions for visualizing binary data:

| Function | Description |
|---------|-------------|
| `d`/`d($opts)` | Display value and truncate long arrays/binaries |
| `da`/`da($opts)` | Don't truncate arrays |
| `dd`/`dd($opts)` | Don't truncate arrays or binaries |
| `dv`/`dv($opts)` | Verbose display, don't truncate arrays |
| `ddv`/`ddv($opts)` | Verbose display, don't truncate arrays or binaries |
| `hd`/`hexdump` | Hexdump of value |

Sources: [pkg/interp/interp.jq:35-57](), [doc/usage.md:124-175]()

## Function Categories

The interpreter includes several categories of built-in functions:

### Binary Functions
- `tobits`/`tobytes` - Convert to binary representation
- `tobitsrange`/`tobytesrange` - Convert preserving source range
- Binary operations - Indexing, slicing, exploding

### Decode Functions
- `decode`/`decode("<format>")` - Decode as specific format
- `probe` - Auto-detect and decode format
- Format-specific functions - `mp3`, `mp4`, etc.

### Display Functions
- `d`/`display` - Display formatted output
- `hexdump`/`hd` - Display hexdump

### Additional General Functions
- `grep_by` - Recursively select using filter 
- `count`/`count_by` - Count groups
- `diff` - Produce diff between values
- `repl` - Nested REPL
- Bitwise operations - `band`, `bor`, etc.

Sources: [doc/usage.md:432-481](), [pkg/interp/funcs.jq:1-161]()

## Interpreter Implementation

The interpreter is implemented primarily in Go, with core functionality defined in JQ files that are embedded in the binary:

```mermaid
flowchart TB
    subgraph "Go Implementation"
        InterpGo["interp.go"]
        DecodeGo["decode.go"]
        BinaryGo["binary.go"]
        RegisterGo["registry.go"]
    end
    
    subgraph "JQ Implementation"
        InterpJQ["interp.jq"]
        DecodejQ["decode.jq"]
        BinaryJQ["binary.jq"]
        FuncsJQ["funcs.jq"]
        ReplJQ["repl.jq"]
        HelpJQ["help.jq"]
        InitJQ["init.jq"]
    end
    
    InterpGo --> |"embeds"| InterpJQ
    InterpGo --> |"embeds"| DecodejQ
    InterpGo --> |"embeds"| BinaryJQ
    InterpGo --> |"embeds"| FuncsJQ
    InterpGo --> |"embeds"| ReplJQ
    InterpGo --> |"embeds"| HelpJQ
    InterpGo --> |"embeds"| InitJQ
    
    InterpGo --> |"registers"| RegisteredFunctions["Registered Functions"]
    DecodeGo --> |"registers"| RegisteredFunctions
    BinaryGo --> |"registers"| RegisteredFunctions
```

Sources: [pkg/interp/interp.go:36-53](), [pkg/interp/interp.go:57-78]()

## Evaluation Process

When a query is evaluated, it goes through a specific process:

1. Parse the query string to an AST using gojq
2. Compile the AST with registered functions
3. Setup module loading for imports
4. Create execution context
5. Execute the compiled query against input data
6. Format and display results

Sources: [pkg/interp/interp.go:784-985]()

## Integration with Decode System

The interpreter integrates closely with the decode system to query binary data:

```mermaid
flowchart LR
    BinaryFile["Binary File"] --> Probe["Format Probe"]
    Probe --> FormatDecoder["Format Decoder"]
    FormatDecoder --> DecodeValue["Decode Value Tree"]
    
    UserQuery["JQ Query"] --> Parser["Query Parser"]
    Parser --> Compiler["Query Compiler"]
    Compiler --> CompiledQuery["Compiled Query"]
    
    DecodeValue --> ExecutionEngine["Execution Engine"]
    CompiledQuery --> ExecutionEngine
    
    ExecutionEngine --> |"filter/transform"| QueryResult["Query Result"]
    QueryResult --> Formatter["Output Formatter"]
    Formatter --> Display["Display"]
    
    subgraph "Decode Value Operations"
        ToValue["tovalue()"]
        ToActual["toactual()"]
        ToSym["tosym()"]
        ToDescription["todescription()"]
        ToBits["tobits()"]
        ToBytes["tobytes()"]
    end
    
    DecodeValue --> ToValue
    DecodeValue --> ToActual
    DecodeValue --> ToSym
    DecodeValue --> ToDescription
    DecodeValue --> ToBits
    DecodeValue --> ToBytes
```

Sources: [pkg/interp/decode.go:29-169](), [pkg/interp/decode.jq:1-112]()

## Options System

The interpreter includes a comprehensive options system that controls behavior:

| Option Category | Examples |
|-----------------|----------|
| Display Options | `array_truncate`, `string_truncate`, `depth`, `verbose` |
| Binary Options | `bits_format`, `display_bytes`, `line_bytes` |
| Formatting Options | `color`, `unicode`, `compact` |
| Decode Options | `force`, `skip_gaps` |

Options can be set via command line arguments or in queries:

```
# Command line
fq -o array_truncate=10 -o color=true ...

# In query
d({array_truncate: 10, color: true})
```

Sources: [pkg/interp/options.jq:1-150](), [pkg/interp/interp.go:1029-1155]()

## Conclusion

The JQ Query Language and Interpreter in fq provides a powerful way to query, manipulate, and display binary data. Building on the foundation of jq, it extends the language with features specifically designed for working with binary formats while maintaining compatibility with standard jq syntax.

While the standard jq language is well-documented, fq's extensions provide additional capabilities that make it uniquely suited for binary format inspection and manipulation.

---

# Page: Bitstream Decoding Framework

# Bitstream Decoding Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [format/bits/testdata/test.fqtest](format/bits/testdata/test.fqtest)
- [format/bzip2/bzip2.go](format/bzip2/bzip2.go)
- [format/flac/flac.go](format/flac/flac.go)
- [format/flac/flac_frame.go](format/flac/flac_frame.go)
- [format/gif/gif.go](format/gif/gif.go)
- [format/gzip/gzip.go](format/gzip/gzip.go)
- [format/id3/id3v2.go](format/id3/id3v2.go)
- [format/id3/testdata/txxx-wxxx](format/id3/testdata/txxx-wxxx)
- [format/id3/testdata/txxx-wxxx.fqtest](format/id3/testdata/txxx-wxxx.fqtest)
- [format/json/json.go](format/json/json.go)
- [format/mpeg/avc_nalu.go](format/mpeg/avc_nalu.go)
- [format/mpeg/hevc_nalu.go](format/mpeg/hevc_nalu.go)
- [format/mpeg/mp3_frame.go](format/mpeg/mp3_frame.go)
- [format/ogg/ogg_page.go](format/ogg/ogg_page.go)
- [format/png/png.go](format/png/png.go)
- [internal/colorjson/encoder.go](internal/colorjson/encoder.go)
- [pkg/decode/decode.go](pkg/decode/decode.go)
- [pkg/interp/binary.go](pkg/interp/binary.go)
- [pkg/interp/binary.jq](pkg/interp/binary.jq)
- [pkg/interp/decode.go](pkg/interp/decode.go)
- [pkg/interp/decode.jq](pkg/interp/decode.jq)
- [pkg/interp/testdata/argvars.fqtest](pkg/interp/testdata/argvars.fqtest)
- [pkg/interp/testdata/binary.fqtest](pkg/interp/testdata/binary.fqtest)
- [pkg/interp/testdata/completion.fqtest](pkg/interp/testdata/completion.fqtest)

</details>



The Bitstream Decoding Framework is the core system in fq that enables bit-level decoding of binary formats into structured data representations. It operates with bit-level precision rather than byte-level, making it suitable for parsing complex binary formats where data fields can span byte boundaries or use unusual bit alignments. For information about how decoders are registered and discovered, see [Format Registry and Discovery](#2.3).

## Core Architecture

The Bitstream Decoding Framework provides a structured approach to decode binary data with precise bit-level control. Its key components include:

1. The Decoder (`D`) - Main decoder object for navigating and extracting data
2. Value representation - A hierarchical data structure for representing decoded binary data
3. Format definition - Metadata describing a binary format and its decoding method
4. Error handling - Robust error capture and reporting during decoding

```mermaid
flowchart TD
    subgraph "Decode Process"
        Binary["Binary Input"] --> Decoder["Decoder (D)"]
        Decoder --> ValueTree["Value Tree"]
        
        Decoder -- "reads bits/bytes" --> Binary
        Decoder -- "builds" --> ValueTree
    end
    
    subgraph "Decoder Components"
        D_struct["struct D {
          Ctx     context.Context
          Endian  Endian
          Value   *Value
          Options Options
          bitBuf  bitio.ReaderAtSeeker
          ...
        }"]
        
        Bit_methods["Bit Methods:
          - UintBits
          - S (signed)
          - U (unsigned)
          - FieldU8/U16/etc."]
        
        Field_methods["Field Methods:
          - FieldStruct
          - FieldArray
          - FieldRawLen
          - etc."]
        
        Navigation["Navigation:
          - SeekRel
          - SeekAbs
          - Pos/Len"] 
    end
    
    ValueTree --> ValueTypes
    
    subgraph "Value Types"
        Compound["Compound Values
                 (structs/arrays)"]
        Scalar["Scalar Values
               (numbers, strings, etc.)"]
        Raw["Raw Binary Data"]
    end
    
    Decoder --> D_struct
    D_struct --> Bit_methods
    D_struct --> Field_methods
    D_struct --> Navigation
```

Sources: [pkg/decode/decode.go:1-384](), [pkg/decode/decode.go:178-222](), [pkg/interp/decode.go:1-67]()

## The Decoder Interface

The primary interface for format decoding is the `D` struct (Decoder) which provides methods for reading and organizing binary data at the bit level.

### Basic Operations

The decoder provides numerous methods for extracting data from binary streams:

| Operation Category | Key Methods | Description |
|-------------------|-------------|-------------|
| Basic Reading | `UintBits`, `Bits` | Read n bits from buffer |
| Numbers | `U8`, `U16`, `U32`, etc. | Read unsigned integers of different widths |
| | `S8`, `S16`, `S32`, etc. | Read signed integers of different widths |
| Fields | `FieldU8`, `FieldS16`, etc. | Create a named field with scalar value |
| | `FieldStruct`, `FieldArray` | Create structured fields |
| Navigation | `Pos()`, `Len()` | Get current position or length |
| | `SeekRel()`, `SeekAbs()` | Seek relative to current pos or absolute |
| | `BitsLeft()` | Number of bits left until end |
| Validation | `AssertBitBuf()` | Validate content matches expected |
| | `UintAssert()`, `StrAssert()` | Validate values match expected |

Sources: [pkg/decode/decode.go:385-500](), [pkg/decode/decode.go:600-717](), [pkg/decode/decode.go:731-789]()

### Field Operations

Field operations are a key part of the decoding framework - they create the hierarchical structure of the decoded data:

```mermaid
flowchart TD
    subgraph "Field Hierarchy Example"
        Root["Root Value"] --> Field1["Field 1"]
        Root --> Field2["Field 2 (Struct)"]
        Field2 --> Field2_1["Field 2.1"]
        Field2 --> Field2_2["Field 2.2"]
        Root --> Field3["Field 3 (Array)"]
        Field3 --> Field3_1["Field 3[0]"]
        Field3 --> Field3_2["Field 3[1]"]
    end
    
    subgraph "Field Creation Methods"
        FieldStructValue["FieldStructValue(name)
        - Creates empty struct field"]
        
        FieldStruct["FieldStruct(name, fn)
        - Creates struct field
        - Calls function to fill it"]
        
        FieldArrayValue["FieldArrayValue(name)
        - Creates empty array field"]
        
        FieldArray["FieldArray(name, fn)
        - Creates array field
        - Calls function to fill it"]
        
        FieldArrayLoop["FieldArrayLoop(name, condFn, fn)
        - Loop until condition false"]
        
        FieldStructNArray["FieldStructNArray(name, structName, count, fn)
        - Creates N struct elements"]
    end
```

Sources: [pkg/decode/decode.go:789-897](), [pkg/decode/decode.go:839-882]()

## Value Representation

The framework uses a hierarchical Value structure to represent decoded data:

```mermaid
classDiagram
    class Value {
        Name string
        V interface{}
        Range Range
        Parent *Value
        RootReader bitio.ReaderAtSeeker
        Format *Format
        Err error
        Index int
        IsRoot bool
    }
    
    class Compound {
        IsArray bool
        Children []*Value
        ByName map[string]*Value
        Description string
    }
    
    class scalar.Scalarable {
        <<interface>>
        ScalarValue() any
        ScalarActual() any
        ScalarSym() any
        ScalarFlags() scalar.Flag
        ScalarDescription() string
    }
    
    Value --> Compound: V (struct/array)
    Value --> scalar.Scalarable: V (scalar values)
    Value --> Value: Parent
```

Each Value object contains:
- Structural information (name, parent, position in array)
- Content (primitive or compound)
- Position and size information (Range)
- Access to the original binary data (RootReader)

Sources: [pkg/interp/decode.go:30-437]()

## Decoding Process

The framework uses a systematic approach to decode binary data:

1. **Create decoder** - Initialize a decoder with the binary data
2. **Define structure** - Add fields in a hierarchical structure
3. **Read values** - Extract primitive values at appropriate bit positions
4. **Build compound objects** - Organize fields into arrays and structs
5. **Post-process** - Handle references, validate checksums, decode nested formats

This process is often recursive, with compound fields containing other fields:

```mermaid
sequenceDiagram
    participant Caller
    participant Decode as decode.Decode()
    participant Format as Format.DecodeFn
    participant Decoder as Decoder (D)
    participant Value as Value Tree
    
    Caller->>Decode: Decode(br, group, opts)
    Decode->>Decoder: newDecoder(format, br, opts)
    Decode->>Format: DecodeFn(d)
    
    loop Field Creation
        Format->>Decoder: d.FieldStruct("header", fn)
        Decoder->>Value: Create struct value
        Format->>Decoder: d.FieldU8("version")
        Decoder->>Value: Add scalar field
        Format->>Decoder: d.FieldArray("entries", fn)
        Decoder->>Value: Create array value
    end
    
    Format-->>Decode: Return decoded value
    Decode->>Value: Post-process
    Decode-->>Caller: Return value
```

Sources: [pkg/decode/decode.go:42-175](), [format/flac/flac_frame.go:104-650](), [format/id3/id3v2.go:103-330]()

## Format Implementation

Implementing a format involves defining a decode function and registering it with the framework:

```go
// Registration example
func init() {
    interp.RegisterFormat(
        format.FLAC_Frame,
        &decode.Format{
            Description: "FLAC frame",
            DecodeFn:    frameDecode,
            DefaultInArg: format.FLAC_Frame_In{
                BitsPerSample: 16,
            },
        })
}

// Decode function signature
func frameDecode(d *decode.D) any {
    // Use d to decode the binary format
    // Return format-specific output
}
```

A typical decoder implementation follows this pattern:
1. Read magic numbers or signature to validate the format
2. Extract header fields with format metadata
3. Use conditional logic to handle format variants
4. Decode the content data blocks
5. Validate checksums and other integrity data
6. Return format-specific output data if needed

Sources: [format/flac/flac_frame.go:15-26](), [format/flac/flac_frame.go:104-650](), [format/id3/id3v2.go:22-34]()

## Integration with Interpreter

The decoded values are exposed to the JQ language through special wrappers that implement the JQ value interfaces:

```mermaid
flowchart TD
    subgraph "Value Conversion Flow"
        DecodeValue["decode.Value"] --> MakeDecodeValue["makeDecodeValue()"]
        MakeDecodeValue --> |Compound| ArrayDecodeValue["ArrayDecodeValue"]
        MakeDecodeValue --> |Compound| StructDecodeValue["StructDecodeValue"]
        MakeDecodeValue --> |Scalar| ScalarDecodeValue["decodeValue (scalar)"]
        
        ArrayDecodeValue --> JQValue["gojq.JQValue interface"]
        StructDecodeValue --> JQValue
        ScalarDecodeValue --> JQValue
    end
    
    subgraph "JQ Operations"
        JQValue --> ToGoJQ["JQValueToGoJQ()"]
        JQValue --> Keys["JQValueKeys()"]
        JQValue --> Length["JQValueLength()"]
        JQValue --> Index["JQValueIndex()"]
        JQValue --> Display["Display()"]
    end
```

Key features of the interpreter integration:
- Decode values implement JQ value interfaces
- Special access to binary data via `_bits` and `_bytes`
- Metadata access via `_start`, `_stop`, `_len`, etc.
- Structural navigation via `_parent`, `_root`, etc.
- Display formatting for human-readable output

Sources: [pkg/interp/decode.go:329-437](), [pkg/interp/decode.go:651-734](), [pkg/interp/binary.go:289-334]()

## Error Handling

The framework provides robust error handling:

1. **IOError** - For errors encountered during reading/seeking
2. **DecoderError** - For format-specific validation failures
3. **FormatError** - For tracking errors from specific format decoders
4. **FormatsError** - For collecting multiple format decoding attempts

Errors include contextual information:
- Position in the binary data where error occurred
- Format and operation that caused the error
- Detailed error message
- Stack trace for debugging

The framework supports both fatal errors (using `Fatalf`) that immediately abort decoding and non-fatal errors (using `Errorf`) that can be ignored with the `Force` option.

Sources: [pkg/decode/decode.go:370-381](), [pkg/interp/decode.go:261-321]()

## Practical Example: Decoding a Binary Format

Here's a simplified example of how a format decoder typically works:

```go
func exampleFormatDecode(d *decode.D) any {
    // 1. Read format signature/magic
    d.FieldUTF8("magic", 4, d.StrAssert("MAGIC"))
    
    // 2. Extract header fields
    version := d.FieldU8("version")
    flags := d.FieldU8("flags")
    entryCount := d.FieldU16("entry_count")
    
    // 3. Decode content based on header info
    d.FieldArray("entries", func(d *decode.D) {
        for i := uint64(0); i < entryCount; i++ {
            d.FieldStruct("entry", func(d *decode.D) {
                d.FieldU16("id")
                d.FieldU32("offset")
                d.FieldU32("size")
                
                // 4. Handle variant parts of the format
                if flags&0x01 != 0 {
                    d.FieldU32("checksum")
                }
            })
        }
    })
    
    // 5. Read footer if present
    if !d.End() {
        d.FieldU32("footer_magic", d.UintAssert(0xDEADBEEF))
    }
    
    // 6. Return format-specific output if needed
    return nil
}
```

This pattern is used throughout the format decoders in fq, providing a consistent approach to binary decoding.

Sources: [format/flac/flac_frame.go:104-650](), [format/id3/id3v2.go:326-438](), [format/gzip/gzip.go:63-130]()

## Performance Considerations

The framework includes several optimizations to improve decoding performance:

- Buffer reuse for read operations to reduce memory allocations
- Lazy evaluation of large binary data sections
- Caching of decoded values
- Efficient bit manipulation operations
- Streamed decoding where possible

For large binary files, the framework can also show progress indicators during decoding using the progress tracking functionality.

Sources: [pkg/interp/decode.go:142-218](), [pkg/interp/binary.go:195-286]()

---

# Page: Format Registry and Discovery

# Format Registry and Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/formats.md](doc/formats.md)
- [doc/formats.svg](doc/formats.svg)
- [doc/formats_diagram.jq](doc/formats_diagram.jq)
- [format/all/all.fqtest](format/all/all.fqtest)
- [format/all/all.go](format/all/all.go)
- [format/bits/testdata/test.fqtest](format/bits/testdata/test.fqtest)
- [format/format.go](format/format.go)
- [format/json/json.go](format/json/json.go)
- [internal/colorjson/encoder.go](internal/colorjson/encoder.go)
- [pkg/interp/binary.go](pkg/interp/binary.go)
- [pkg/interp/binary.jq](pkg/interp/binary.jq)
- [pkg/interp/decode.go](pkg/interp/decode.go)
- [pkg/interp/decode.jq](pkg/interp/decode.jq)
- [pkg/interp/testdata/argvars.fqtest](pkg/interp/testdata/argvars.fqtest)
- [pkg/interp/testdata/binary.fqtest](pkg/interp/testdata/binary.fqtest)
- [pkg/interp/testdata/completion.fqtest](pkg/interp/testdata/completion.fqtest)

</details>



This page describes how fq manages and discovers various binary format decoders. The Format Registry is a central component that organizes all supported formats, while the Format Discovery system determines which decoder to use when analyzing files. For information about implementation details of specific format decoders, see [Format Decoders](#3).

## Overview

The Format Registry and Discovery system serves several critical functions in fq:

1. **Registration** - Provides a framework for registering binary format decoders
2. **Organization** - Groups related formats (e.g., image formats, network protocols)
3. **Discovery** - Selects appropriate decoders based on file content, extension, and user specifications
4. **Options** - Manages format-specific decoding options

This system enables fq to support over 160 different binary formats while providing a consistent interface for users.

```mermaid
flowchart TB
    subgraph "Format Registry and Discovery System"
        Registry["Format Registry"]
        Registry -->|"contains"| Groups["Format Groups"]
        Registry -->|"contains"| Formats["Format Decoders"]
        Registry -->|"manages"| Options["Format Options"]
        
        Groups -->|"organize"| Formats
        Formats -->|"implement"| DecodeFn["Decode Functions"]
        Formats -->|"have"| Dependencies["Format Dependencies"]
        Formats -->|"define"| ProbeOrder["Probe Order"]
        
        Discovery["Format Discovery"]
        Discovery -->|"consults"| Registry
        Discovery -->|"uses"| ProbeLogic["Probing Logic"]
        Discovery -->|"applies"| Heuristics["Format Heuristics"]
        
        ProbeLogic -->|"considers"| ProbeOrder
        ProbeLogic -->|"considers"| FileExtension["File Extension"]
        ProbeLogic -->|"considers"| Magic["Magic Bytes"]
    end
    
    User -->|"requests format via"| CLI["-d flag"]
    CLI -->|"specifies"| Registry
    
    BinaryData["Binary Data"] -->|"analyzed by"| Discovery
    Discovery -->|"selects"| Formats
    Formats -->|"decode"| DecodedStructure["Decoded Structure"]
```

Sources: [format/format.go:10-16](), [pkg/interp/decode.go:19-156](), [README.md:2-15]()

## Format Registry Structure

The Format Registry maintains information about all available format decoders and their relationships. It consists of these key components:

### Format Groups

Format groups organize related decoders and provide a way to categorize formats by their purpose or domain. For example, all image formats belong to the `image` group, and network protocols to the `inet_packet` group.

```mermaid
classDiagram
    class Registry {
        Groups() []*Group
        Group(name string) (*Group, error)
    }
    
    class Group {
        Name string
        Formats []*Format
        DefaultInArg interface{}
    }
    
    class Format {
        Name string
        Description string
        ProbeOrder int
        Groups []*Group
        Dependencies []*Dependency
        DecodeFn func(*decode.D) any
        Functions []string
        DefaultInArg interface{}
    }
    
    Registry "1" --> "*" Group: contains
    Group "1" --> "*" Format: contains
    Format "*" --> "*" Group: belongs to
```

The predefined groups include:

| Group Name | Purpose | Examples |
|------------|---------|----------|
| `image` | Image formats | gif, jpeg, png |
| `inet_packet` | Internet protocol packets | IPv4, IPv6 |
| `ip_packet` | IP protocol packets | TCP, UDP, ICMP |
| `link_frame` | Link layer protocols | Ethernet, BSD loopback |
| `probe` | Auto-detectable formats | Most formats |
| `probe_args` | Formats with arguments | Various formats |
| `tcp_stream` | TCP-based protocols | DNS, TLS, RTMP |
| `udp_payload` | UDP-based protocols | DNS |

Sources: [format/format.go:46-59](), [format/all/all.fqtest:1-50]()

### Format Definitions

Each format is defined by a `Format` structure that contains:

- **Name**: Unique identifier for the format
- **Description**: Human-readable description
- **ProbeOrder**: Priority for auto-detection
- **Groups**: List of groups the format belongs to
- **Dependencies**: Other formats it depends on
- **DecodeFn**: Function to parse binary data
- **Options**: Format-specific decoding options

Here's an example of how the JSON format is registered:

```go
interp.RegisterFormat(
    format.JSON,
    &decode.Format{
        Description: "JavaScript Object Notation",
        ProbeOrder:  format.ProbeOrderTextJSON,
        Groups:      []*decode.Group{format.Probe},
        DecodeFn:    decodeJSON,
        Functions:   []string{"_todisplay"},
    })
```

Sources: [format/json/json.go:23-32](), [pkg/interp/decode.go:29-121]()

### Format Dependencies

Formats can depend on other formats, creating a hierarchical structure. For example:

- `mp4` depends on various codecs like `aac_frame`, `avc_au`, etc.
- `jpeg` depends on `exif` and `icc_profile`

These dependencies enable nested format decoding, allowing fq to parse complex binary structures with format-specific inner content.

```mermaid
flowchart TD
    mp4["mp4 (Container)"] -->|"depends on"| aac["aac_frame (Audio)"]
    mp4 -->|"depends on"| avc["avc_au (Video)"]
    mp4 -->|"depends on"| hevc["hevc_au (Video)"]
    mp4 -->|"depends on"| vorbis["vorbis_packet (Audio)"]
    mp4 -->|"depends on"| jpeg["jpeg (Image)"]
    mp4 -->|"depends on"| png["png (Image)"]
    
    jpeg -->|"depends on"| exif["exif (Metadata)"]
    jpeg -->|"depends on"| icc["icc_profile (Color)"]
    
    matroska["matroska (Container)"] -->|"depends on"| aac
    matroska -->|"depends on"| avc
    matroska -->|"depends on"| vorbis
```

Sources: [doc/formats.md:82-91](), [doc/formats.md:130-137]()

## Format Discovery

The Format Discovery system is responsible for determining which format decoder to use when analyzing a binary file.

### Probe Order

Formats have a probe order value that determines the priority during auto-detection:

```go
const (
    ProbeOrderBinUnique = 0   // binary with unlikely overlap
    ProbeOrderBinFuzzy  = 100 // binary with possible overlap
    ProbeOrderTextJSON  = 200 // text json has prio as yaml overlap
    ProbeOrderTextFuzzy = 300 // text with possible overlap
)
```

Lower numbers indicate higher priority. This helps resolve ambiguity when multiple formats could potentially match the same file.

Sources: [format/format.go:10-16]()

### Format Probing

When auto-detecting formats, fq:

1. Examines the file's contents for format-specific markers
2. Considers the file extension (through `Probe_In.HasExt`)  
3. Tries formats in order of their `ProbeOrder` values
4. Applies format-specific validation to confirm a match

```mermaid
flowchart TB
    Input["Input Binary"] -->|"read header"| ProbeProcess["Probe Process"]
    
    ProbeProcess -->|"check for"| MagicBytes["Magic Bytes"]
    ProbeProcess -->|"consider"| FileExt["File Extension"]
    
    ProbeProcess -->|"consult"| Registry["Format Registry"]
    Registry -->|"provides"| OrderedFormats["Formats by ProbeOrder"]
    
    OrderedFormats -->|"attempt to decode with"| FormatA["Format A"]
    OrderedFormats -->|"if failed, try"| FormatB["Format B"]
    OrderedFormats -->|"if failed, try"| FormatC["Format C"]
    
    FormatA -->|"success"| DecodeA["Decode with Format A"]
    FormatB -->|"success"| DecodeB["Decode with Format B"]
    FormatC -->|"success"| DecodeC["Decode with Format C"]
    
    DecodeA --> DecodedOutput["Decoded Structure"]
    DecodeB --> DecodedOutput
    DecodeC --> DecodedOutput
```

Sources: [format/format.go:26-38](), [pkg/interp/decode.go:230-262]()

## Format Options

Many formats support options that control their decoding behavior:

### Global Options

The global option `force` can be used to ignore some format assertion errors:

```
fq -d mp4 -o force=true file.mp4
fq -d bytes 'mp4({force: true})' file.mp4
```

### Format-Specific Options

Format-specific options are defined in their respective `*_In` structs:

```go
type MP4_In struct {
    DecodeSamples  bool `doc:"Decode track samples"`
    SkipSamples    bool `doc:"Skip track samples"`
    AllowTruncated bool `doc:"Allow box to be truncated"`
}
```

These options can be accessed through JQ queries and used to customize format decoding.

Sources: [doc/formats.md:150-157](), [format/format.go:195-411]()

## Registry Implementation

The registry is implemented as a global system within the interpreter that maintains all available formats and their relationships.

### Registration Process

Format decoders register themselves at initialization time, typically in each format package's `init()` function:

```go
func init() {
    interp.RegisterFormat(
        format.JSON,
        &decode.Format{
            Description: "JavaScript Object Notation",
            ProbeOrder:  format.ProbeOrderTextJSON,
            Groups:      []*decode.Group{format.Probe},
            DecodeFn:    decodeJSON,
            Functions:   []string{"_todisplay"},
        })
    interp.RegisterFS(jsonFS)
    interp.RegisterFunc1("_to_json", toJSON)
}
```

Each format module is imported in `format/all/all.go`, ensuring all formats are registered when fq starts.

Sources: [format/json/json.go:23-32](), [format/all/all.go:1-71]()

### Registry Access

The registry can be accessed through JQ functions:

- `_registry`: Returns information about all registered formats and groups
- `formats`: Returns format information in a JQ-friendly structure

```
$ fq -n _registry.groups.probe
[ 
  "adts",
  "apple_bookmark", 
  "ar",
  ...
]
```

Sources: [pkg/interp/decode.go:39-156](), [pkg/interp/decode.jq:88-90]()

## Extensibility

The Format Registry is designed to be extensible, allowing new formats to be added without modifying core code.

### Adding New Formats

To add a new format:

1. Create a new package in the `format/` directory
2. Implement a `decode.DecodeFn` function to parse the binary format
3. Register the format in the package's `init()`
4. Import the package in `format/all/all.go`

This modular design allows the fq ecosystem to grow with support for new formats.

```mermaid
flowchart LR
    NewFormat["New Format Package"] -->|"registers"| FormatRegistry["Format Registry"]
    
    subgraph "Format Registration Flow"
        RegisterFormat["RegisterFormat()"] -->|"adds to"| Registry["Registry"]
        RegisterFS["RegisterFS()"] -->|"adds docs to"| Registry
        RegisterFunc["RegisterFunc()"] -->|"adds functions to"| Interpreter["Interpreter"]
    end
    
    NewFormat -->|"calls"| RegisterFormat
    NewFormat -->|"calls"| RegisterFS
    NewFormat -->|"calls"| RegisterFunc
    
    FormatRegistry -->|"used by"| FormatDiscovery["Format Discovery"]
    FormatDiscovery -->|"selects"| Decoder["Format Decoder"]
    Decoder -->|"produces"| DecodedStruct["Decoded Structure"]
```

Sources: [format/all/all.go:1-71](), [format/json/json.go:23-32]()

## Summary

The Format Registry and Discovery system is a core component of fq that enables it to handle a wide variety of binary formats in a consistent way. It provides:

1. A centralized registry of format decoders
2. A discovery mechanism to select appropriate decoders
3. A flexible option system for customizing decoding behavior
4. An extensible architecture for adding new formats

This robust design allows fq to act as a universal tool for inspecting, analyzing, and manipulating binary data across numerous formats.

---

# Page: Format Decoders

# Format Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/formats.md](doc/formats.md)
- [doc/formats.svg](doc/formats.svg)
- [doc/formats_diagram.jq](doc/formats_diagram.jq)
- [format/all/all.fqtest](format/all/all.fqtest)
- [format/all/all.go](format/all/all.go)
- [format/bzip2/bzip2.go](format/bzip2/bzip2.go)
- [format/flac/flac.go](format/flac/flac.go)
- [format/flac/flac_frame.go](format/flac/flac_frame.go)
- [format/format.go](format/format.go)
- [format/gif/gif.go](format/gif/gif.go)
- [format/gzip/gzip.go](format/gzip/gzip.go)
- [format/id3/id3v2.go](format/id3/id3v2.go)
- [format/id3/testdata/txxx-wxxx](format/id3/testdata/txxx-wxxx)
- [format/id3/testdata/txxx-wxxx.fqtest](format/id3/testdata/txxx-wxxx.fqtest)
- [format/mpeg/avc_nalu.go](format/mpeg/avc_nalu.go)
- [format/mpeg/hevc_nalu.go](format/mpeg/hevc_nalu.go)
- [format/mpeg/mp3_frame.go](format/mpeg/mp3_frame.go)
- [format/ogg/ogg_page.go](format/ogg/ogg_page.go)
- [format/png/png.go](format/png/png.go)
- [pkg/decode/decode.go](pkg/decode/decode.go)

</details>



Format Decoders are the core components in fq that transform binary data into structured, queryable representations. They enable fq to support over 160 different file formats, protocols, and encodings, from media containers to network protocols. This page explains how the format decoder system works in fq and how it relates to the overall architecture. For information about using these decoders through the command line interface, see [Command-Line Interface](#4.1).

## Format Decoder Architecture

Format decoders in fq follow a consistent architecture that enables flexible, extensible binary format decoding with bit-level precision.

```mermaid
graph TD
    subgraph "Format Registry System"
        Registry["Format Registry"]
        Groups["Format Groups"]
        Probe["Probe Mechanism"]
    end
    
    subgraph "Format Decoder Components"
        Decoder["Format Decoder"]
        DecodeFn["Decode Function"]
        Options["Decoder Options"]
        Dependencies["Format Dependencies"]
    end
    
    subgraph "Decoding Process"
        Binary["Binary Data"]
        BitIO["Bit-level I/O"]
        Tree["Value Tree"]
    end
    
    Registry -->|"manages"| Decoder
    Decoder -->|"implements"| DecodeFn
    Decoder -->|"may have"| Options
    Decoder -->|"may have"| Dependencies
    Decoder -->|"belongs to"| Groups
    Groups -->|"enables"| Probe
    
    Binary -->|"read by"| BitIO
    BitIO -->|"used by"| DecodeFn
    DecodeFn -->|"builds"| Tree
```

Sources: [pkg/decode/decode.go:43-176](pkg/decode/decode.go:43-176), [format/format.go:46-190](format/format.go:46-190)

## Format Registry

The Format Registry is a centralized system that manages all available format decoders. It handles format registration, organization into groups, and format probing for automatic detection.

```mermaid
graph TD
    RegisterFormat["interp.RegisterFormat()"]
    FormatStruct["decode.Format struct"]
    Registry["Format Registry"]
    Groups["Format Groups"]
    
    RegisterFormat -->|"adds to"| Registry
    FormatStruct -->|"defines"| DecodeFn["Decode Function"]
    FormatStruct -->|"defines"| Description["Description"]
    FormatStruct -->|"defines"| GroupsField["Groups"]
    FormatStruct -->|"defines"| Dependencies["Dependencies"]
    FormatStruct -->|"defines"| DefaultInArg["Default Options"]
    
    GroupsField -->|"references"| Groups
    
    subgraph "Predefined Groups"
        Image["Image"]
        Audio["Audio"]
        Container["Media Container"]
        Network["Network Formats"]
        Probe["Probe"]
    end
```

Each format decoder is registered during initialization using the `interp.RegisterFormat` function. For example, here's how the PNG format is registered:

Sources: [format/png/png.go:21-33](format/png/png.go:21-33), [format/all/all.go:1-71](format/all/all.go:1-71)

### Format Groups

Format Groups organize decoders into logical categories that serve different purposes:

| Group | Purpose | Examples |
|-------|---------|----------|
| `Probe` | Formats that can be automatically detected | MP4, PNG, FLAC |
| `Image` | Image file formats | PNG, JPEG, GIF |
| `INET_Packet` | Internet protocol packets | IPv4, IPv6 |
| `IP_Packet` | IP protocol payloads | TCP, UDP, ICMP |
| `Link_Frame` | Link-layer frames | Ethernet, SLL |
| `TCP_Stream` | TCP-based protocols | HTTP, TLS |
| `UDP_Payload` | UDP-based protocols | DNS |

These groups not only organize formats logically but also enable the hierarchical decoding of nested formats. For instance, a PCAP file may contain Ethernet frames, which contain IP packets, which contain TCP segments, which contain TLS records.

Sources: [format/format.go:46-56](format/format.go:46-56)

## Decoder Implementation

A Format Decoder implements the logic to parse a specific binary format. Each decoder is defined by:

1. A **Decode Function** that reads and interprets binary data
2. Optional **Dependencies** on other format decoders
3. Optional **Options** for customizing decoding behavior

### Decode Function

The decode function is the core of a format decoder. It processes binary data bit by bit or byte by byte, interpreting it according to the format specification and building a structured representation:

```go
func flacDecode(d *decode.D) any {
    d.FieldUTF8("magic", 4, d.StrAssert("fLaC"))
    
    // Decode metadatablocks
    _, v := d.FieldFormat("metadatablocks", &flacMetadatablocksGroup, nil)
    
    // Decode frames
    d.FieldArray("frames", func(d *decode.D) {
        for d.NotEnd() {
            d.FieldFormat("frame", &flacFrameGroup, flacFrameIn)
        }
    })
    
    return nil
}
```

The decoder uses the `decode.D` context to read and interpret fields from the binary data with bit-level precision.

Sources: [format/flac/flac.go:35-85](format/flac/flac.go:35-85)

### Field Decoding Methods

Format decoders use various methods to read and interpret fields:

| Method | Description | Example |
|--------|-------------|---------|
| `FieldU8`, `FieldU16`, etc. | Read unsigned integers of various bit widths | `d.FieldU8("version")` |
| `FieldS8`, `FieldS16`, etc. | Read signed integers of various bit widths | `d.FieldS16("value")` |
| `FieldBool` | Read a 1-bit boolean field | `d.FieldBool("is_enabled")` |
| `FieldUTF8` | Read UTF-8 encoded text | `d.FieldUTF8("magic", 4)` |
| `FieldFormat` | Decode a nested format | `d.FieldFormat("payload", &someGroup, opts)` |
| `FieldStruct` | Group fields into a structure | `d.FieldStruct("header", func(d) {...})` |
| `FieldArray` | Create an array of fields | `d.FieldArray("entries", func(d) {...})` |

These methods enable decoders to handle complex binary structures while building a queryable representation.

Sources: [pkg/decode/decode.go:384-1159](pkg/decode/decode.go:384-1159)

### Dependencies

Formats often depend on other formats for decoding nested structures. For example, an MP4 file contains various audio and video formats:

```go
Dependencies: []decode.Dependency{
    {Groups: []*decode.Group{format.AAC_Frame}, Out: &aacFrameGroup},
    {Groups: []*decode.Group{format.AVC_AU}, Out: &avcAUGroup},
    {Groups: []*decode.Group{format.HEVC_AU}, Out: &hevcAUGroup},
    // Additional dependencies...
}
```

These dependencies allow fq to handle complex nested formats while maintaining modularity in the codebase.

Sources: [format/mp4/mp4.go:22-50](format/mp4/mp4.go:22-50)

### Options

Format options allow customizing decoding behavior. They are defined as Go structs with field tags:

```go
type MP4_In struct {
    DecodeSamples  bool `doc:"Decode track samples"`
    SkipSamples    bool `doc:"Skip track samples"`
    AllowTruncated bool `doc:"Allow box to be truncated"`
}
```

These options can be specified when invoking a decoder, either programmatically or through the command line using `-o` flags.

Sources: [format/format.go:359-363](format/format.go:359-363)

## The Decoding Process

The decoding process in fq follows these key steps:

```mermaid
sequenceDiagram
    participant Input as "Binary Input"
    participant Probe as "Format Probing"
    participant Registry as "Format Registry"
    participant Decoder as "Format Decoder"
    participant BitIO as "Bit-level I/O"
    participant Value as "Value Tree"
    
    Input->>Probe: Binary data
    Probe->>Registry: Identify format
    Registry->>Decoder: Select appropriate decoder
    Decoder->>BitIO: Read binary data
    BitIO->>Decoder: Provide bit-level access
    Decoder->>Value: Build structured representation
    Value->>Decoder: Return decoded structure
```

1. **Format Selection**: Either explicitly specified by the user or automatically detected through probing
2. **Bit-level Reading**: Reading binary data with bit-level precision
3. **Field Decoding**: Interpreting binary data as structured fields
4. **Dependency Handling**: Invoking nested format decoders
5. **Value Tree Construction**: Building a queryable representation

Sources: [pkg/decode/decode.go:44-176](pkg/decode/decode.go:44-176)

### Bit-level Precision

A key strength of fq is its bit-level precision in decoding. Unlike many tools that operate at byte level, fq can read and interpret data at the bit level:

```go
// Example from MP3 frame header decoding
d.FieldU11("sync", d.UintAssert(0x7ff), scalar.UintBin)
d.FieldU2("mpeg_version", mpegVersionNames)
d.FieldU2("layer", layerNames)
d.FieldU1("protection_absent")
```

This precision is essential for formats where field boundaries don't align with byte boundaries, such as video codecs and audio formats.

Sources: [format/mpeg/mp3_frame.go:400-550](format/mpeg/mp3_frame.go:400-550)

## Supported Format Categories

fq supports an extensive range of binary formats across multiple categories:

### Media Container Formats
- MP4 (ISOBMFF, QuickTime)
- Matroska
- AVI
- OGG

### Audio Formats
- MP3
- FLAC
- AAC
- Vorbis

### Image Formats
- PNG
- JPEG
- GIF
- WebP

### Video Codecs
- H.264/AVC
- H.265/HEVC
- VP8/VP9
- AV1

### Network Protocols
- TCP/IP
- DNS
- TLS

### Compression Formats
- gzip
- bzip2
- zip

### Database Formats
- PostgreSQL heap/btree/control files

### Serialization Formats
- JSON
- CBOR
- Protobuf
- XML
- YAML

The full list of supported formats can be viewed with `fq --help formats`.

Sources: [README.md:32-166](README.md:32-166), [doc/formats.md:1-148](doc/formats.md:1-148)

## Format Decoder Hierarchy

The format decoders in fq form a hierarchical structure where formats can depend on other formats for nested decoding:

```mermaid
graph TD
    subgraph "Container Formats"
        MP4["MP4"]
        Matroska["Matroska"]
        PCAP["PCAP"]
    end
    
    subgraph "Audio Codecs"
        AAC["AAC"]
        MP3["MP3"]
        FLAC["FLAC"]
    end
    
    subgraph "Video Codecs"
        AVC["H.264/AVC"]
        HEVC["H.265/HEVC"]
        VP9["VP9"]
    end
    
    subgraph "Network Protocols"
        Ethernet["Ethernet"]
        IPv4["IPv4"]
        TCP["TCP"]
        TLS["TLS"]
    end
    
    MP4 -->|contains| AAC
    MP4 -->|contains| AVC
    MP4 -->|contains| HEVC
    
    Matroska -->|contains| FLAC
    Matroska -->|contains| AVC
    
    PCAP -->|contains| Ethernet
    Ethernet -->|contains| IPv4
    IPv4 -->|contains| TCP
    TCP -->|contains| TLS
```

This hierarchical structure allows fq to decode complex nested formats while maintaining a modular codebase.

Sources: [format/format.go:46-190](format/format.go:46-190), [doc/formats.md:1-146](doc/formats.md:1-146)

## Creating Custom Format Decoders

To create a custom format decoder for fq:

1. Create a new Go package in the `format/` directory
2. Implement a decode function that reads and interprets the binary format
3. Register the format during initialization
4. Add any necessary dependencies and options

Here's a skeleton example:

```go
package myformat

import (
    "github.com/wader/fq/format"
    "github.com/wader/fq/pkg/decode"
    "github.com/wader/fq/pkg/interp"
)

func init() {
    interp.RegisterFormat(
        format.MyFormat, // Define this in format/format.go
        &decode.Format{
            Description: "My Custom Format",
            Groups:      []*decode.Group{format.Probe}, // Add to probe group for auto-detection
            DecodeFn:    myFormatDecode,
        })
}

func myFormatDecode(d *decode.D) any {
    // Magic signature check for probing
    d.FieldUTF8("signature", 4, d.StrAssert("MYCF"))
    
    // Version information
    d.FieldU8("version")
    
    // Main content decoding
    d.FieldStruct("content", func(d *decode.D) {
        // Format-specific decoding logic...
    })
    
    return nil // Or return specific information if needed
}
```

For detailed information on implementing new decoders, refer to the development documentation in [Adding New Format Decoders](#5.1).

Sources: [README.md:274-277](README.md:274-277), [doc/dev.md](doc/dev.md)

## Format Options

Most format decoders support options to customize their behavior. These options can be specified when invoking fq through the command line:

```
fq -d mp4 -o decode_samples=false file.mp4
```

Or when using a format decoder in a query:

```
fq 'mp4({decode_samples: false})' file.mp4
```

The global `force` option can be used with any format to ignore some format assertion errors:

```
fq -d mp4 -o force=true file.mp4
```

Sources: [doc/formats.md:150-157](doc/formats.md:150-157)

## Format Probing

Format probing allows fq to automatically detect the appropriate format for a file when not explicitly specified. Formats in the `Probe` group implement probing logic that checks for signatures, magic numbers, or structural patterns.

Probing follows a priority order to handle formats with similar signatures:

```go
const (
    ProbeOrderBinUnique = 0   // binary with unlikely overlap
    ProbeOrderBinFuzzy  = 100 // binary with possible overlap
    ProbeOrderTextJSON  = 200 // text json has prio as yaml overlap
    ProbeOrderTextFuzzy = 300 // text with possible overlap
)
```

This ensures that the most specific formats are tried before more general ones.

Sources: [format/format.go:10-16](format/format.go:10-16)

## Conclusion

Format Decoders are the foundation of fq's ability to work with binary data. They provide a flexible, extensible framework for decoding a wide variety of formats with bit-level precision. By understanding how these decoders work, users can better utilize fq for binary data analysis and developers can extend fq with new format support.

For information on how to use these decoders through the command line interface, see [Command-Line Interface](#4.1). For details on specific formats, use `fq --help formats` or refer to the formats documentation.

---

# Page: Media Container Formats

# Media Container Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [format/matroska/testdata/aac.fqtest](format/matroska/testdata/aac.fqtest)
- [format/matroska/testdata/av1.fqtest](format/matroska/testdata/av1.fqtest)
- [format/matroska/testdata/avc.fqtest](format/matroska/testdata/avc.fqtest)
- [format/matroska/testdata/flac.fqtest](format/matroska/testdata/flac.fqtest)
- [format/matroska/testdata/hevc.fqtest](format/matroska/testdata/hevc.fqtest)
- [format/matroska/testdata/mp3.fqtest](format/matroska/testdata/mp3.fqtest)
- [format/matroska/testdata/mpeg2.fqtest](format/matroska/testdata/mpeg2.fqtest)
- [format/matroska/testdata/opus.fqtest](format/matroska/testdata/opus.fqtest)
- [format/matroska/testdata/vorbis.fqtest](format/matroska/testdata/vorbis.fqtest)
- [format/matroska/testdata/vp8.fqtest](format/matroska/testdata/vp8.fqtest)
- [format/matroska/testdata/vp9.fqtest](format/matroska/testdata/vp9.fqtest)
- [format/mp4/boxes.go](format/mp4/boxes.go)
- [format/mp4/mp4.go](format/mp4/mp4.go)
- [format/mp4/testdata/aac.fqtest](format/mp4/testdata/aac.fqtest)
- [format/mp4/testdata/av1.fqtest](format/mp4/testdata/av1.fqtest)
- [format/mp4/testdata/avc.fqtest](format/mp4/testdata/avc.fqtest)
- [format/mp4/testdata/dash.fqtest](format/mp4/testdata/dash.fqtest)
- [format/mp4/testdata/flac.fqtest](format/mp4/testdata/flac.fqtest)
- [format/mp4/testdata/fragmented.fqtest](format/mp4/testdata/fragmented.fqtest)
- [format/mp4/testdata/hevc.fqtest](format/mp4/testdata/hevc.fqtest)
- [format/mp4/testdata/mp3.fqtest](format/mp4/testdata/mp3.fqtest)
- [format/mp4/testdata/mpeg2.fqtest](format/mp4/testdata/mpeg2.fqtest)
- [format/mp4/testdata/opus.fqtest](format/mp4/testdata/opus.fqtest)
- [format/mp4/testdata/vorbis.fqtest](format/mp4/testdata/vorbis.fqtest)
- [format/mp4/testdata/vp9.fqtest](format/mp4/testdata/vp9.fqtest)
- [format/opentimestamps/opentimestamps.go](format/opentimestamps/opentimestamps.go)
- [format/opentimestamps/opentimestamps.md](format/opentimestamps/opentimestamps.md)
- [format/xml/xml.go](format/xml/xml.go)
- [internal/script/script.go](internal/script/script.go)
- [pkg/decode/value.go](pkg/decode/value.go)
- [pkg/interp/registry.go](pkg/interp/registry.go)
- [pkg/interp/testdata/noconfigdir.fqtest](pkg/interp/testdata/noconfigdir.fqtest)
- [pkg/ranges/ranges.go](pkg/ranges/ranges.go)
- [pkg/ranges/ranges_test.go](pkg/ranges/ranges_test.go)

</details>



This page documents the media container formats supported by fq and how they're decoded. Container formats like MP4 and Matroska encapsulate encoded media such as audio and video streams, along with metadata, into a single file. This document focuses on the container format structure and decoding, not the individual media codecs contained within them (for codec-specific information, see the respective codec pages).

## Overview of Media Container Formats

Media container formats serve as wrappers for audio, video, and other data streams. They define the overall structure of a file, including how data is organized, indexed, and can be accessed. The container format is independent of the actual encoding of the media it contains, allowing flexibility in combining different codecs.

```mermaid
flowchart TB
    subgraph "Container Formats"
        MP4["MP4/ISOBMFF"]
        MKV["Matroska (MKV)"]
        OGG["OGG"]
    end

    subgraph "Video Codecs"
        AVC["H.264/AVC"]
        HEVC["H.265/HEVC"]
        AV1["AV1"]
        VP9["VP9"]
    end

    subgraph "Audio Codecs"
        AAC["AAC"]
        MP3["MP3"]
        FLAC["FLAC"]
        OPUS["Opus"]
        VORBIS["Vorbis"]
    end

    MP4 -->|"can contain"| AVC
    MP4 -->|"can contain"| HEVC
    MP4 -->|"can contain"| AV1
    MP4 -->|"can contain"| AAC
    MP4 -->|"can contain"| MP3
    MP4 -->|"can contain"| FLAC

    MKV -->|"can contain"| AVC
    MKV -->|"can contain"| HEVC
    MKV -->|"can contain"| VP9
    MKV -->|"can contain"| AAC
    MKV -->|"can contain"| OPUS
    MKV -->|"can contain"| VORBIS
    MKV -->|"can contain"| FLAC

    OGG -->|"can contain"| VORBIS
    OGG -->|"can contain"| OPUS
    OGG -->|"can contain"| FLAC
```

*Diagram: Relationship between container formats and media codecs*

Sources:
- [format/mp4/mp4.go:3-16]()
- [format/mp4/mp4.go:60-103]()

## Supported Container Formats

fq supports several media container formats, with MP4/ISOBMFF and Matroska (MKV) being the most comprehensively implemented. Here's an overview of the supported formats:

| Container Format | Description | Primary File Extensions |
|------------------|-------------|------------------------|
| MP4/ISOBMFF      | ISO Base Media File Format, used by MP4, QuickTime, and others | .mp4, .m4a, .m4v, .mov |
| Matroska         | Open standard container format | .mkv, .mka, .webm |

### MP4/ISOBMFF

The MP4 container format (based on ISO Base Media File Format, or ISOBMFF) organizes data into a hierarchy of "boxes" (also called "atoms" in QuickTime). Each box has a 4-byte type identifier and size information, followed by the box's data.

```mermaid
flowchart TD
    subgraph "MP4 File Structure"
        direction TB
        File["MP4 File"]
        FTYP["ftyp (File Type Box)"]
        MOOV["moov (Movie Box)"]
        MDAT["mdat (Media Data Box)"]
        FREE["free (Free Space Box)"]
        
        MVHD["mvhd (Movie Header)"]
        TRAK["trak (Track Box)"]
        UDTA["udta (User Data)"]
        
        TKHD["tkhd (Track Header)"]
        MDIA["mdia (Media Box)"]
        
        MDHD["mdhd (Media Header)"]
        HDLR["hdlr (Handler Reference)"]
        MINF["minf (Media Information)"]
        
        STBL["stbl (Sample Table)"]
        
        STSD["stsd (Sample Description)"]
        STTS["stts (Time-to-Sample)"]
        STSC["stsc (Sample-to-Chunk)"]
        STSZ["stsz (Sample Size)"]
        STCO["stco (Chunk Offset)"]
        
        File --> FTYP
        File --> MOOV
        File --> MDAT
        File --> FREE
        
        MOOV --> MVHD
        MOOV --> TRAK
        MOOV --> UDTA
        
        TRAK --> TKHD
        TRAK --> MDIA
        
        MDIA --> MDHD
        MDIA --> HDLR
        MDIA --> MINF
        
        MINF --> STBL
        
        STBL --> STSD
        STBL --> STTS
        STBL --> STSC
        STBL --> STSZ
        STBL --> STCO
    end
```

*Diagram: MP4/ISOBMFF box structure*

Sources:
- [format/mp4/boxes.go:18-31]()
- [format/mp4/mp4.go:3-16]()
- [format/mp4/testdata/avc.fqtest]()

### Matroska (MKV)

Matroska is a container format that uses EBML (Extensible Binary Meta Language) for its structure. EBML is a binary format inspired by XML, where data is organized into hierarchical elements with IDs, sizes, and values.

```mermaid
flowchart TD
    subgraph "Matroska File Structure"
        direction TB
        File["Matroska File"]
        EBML["EBML Header"]
        Segment["Segment"]
        
        SeekHead["SeekHead (Index)"]
        Info["Info (File Information)"]
        Tracks["Tracks"]
        Clusters["Clusters (Data)"]
        Cues["Cues (Index Points)"]
        Attachments["Attachments"]
        Chapters["Chapters"]
        Tags["Tags (Metadata)"]
        
        TrackEntry["TrackEntry"]
        
        TrackNumber["TrackNumber"]
        TrackUID["TrackUID"]
        TrackType["TrackType"]
        CodecID["CodecID"]
        CodecPrivate["CodecPrivate"]
        
        File --> EBML
        File --> Segment
        
        Segment --> SeekHead
        Segment --> Info
        Segment --> Tracks
        Segment --> Clusters
        Segment --> Cues
        Segment --> Attachments
        Segment --> Chapters
        Segment --> Tags
        
        Tracks --> TrackEntry
        
        TrackEntry --> TrackNumber
        TrackEntry --> TrackUID
        TrackEntry --> TrackType
        TrackEntry --> CodecID
        TrackEntry --> CodecPrivate
    end
```

*Diagram: Matroska element structure*

Sources:
- [format/matroska/testdata/avc.fqtest]()
- [format/matroska/testdata/hevc.fqtest]()

## Container Format Decoding Flow

When fq encounters a binary file, it attempts to identify and decode the container format, then processes the inner media streams according to their codec specifications. Here's how the decoding process works for container formats:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "fq CLI"
    participant Decoder as "Format Decoder"
    participant MP4Decoder as "MP4 Decoder"
    participant MatroskaDecoder as "Matroska Decoder"
    participant CodecDecoder as "Codec Decoders"
    
    User->>CLI: fq -d mp4 file.mp4
    CLI->>Decoder: Parse with MP4 format
    Decoder->>MP4Decoder: Decode file
    MP4Decoder->>MP4Decoder: Identify box structure
    MP4Decoder->>MP4Decoder: Parse boxes (ftyp, moov, mdat, etc.)
    MP4Decoder->>CodecDecoder: Decode media samples (optional)
    CodecDecoder-->>MP4Decoder: Return decoded samples
    MP4Decoder-->>Decoder: Return decoded structure
    Decoder-->>CLI: Format output
    CLI-->>User: Display decoded structure
    
    User->>CLI: fq -d matroska file.mkv
    CLI->>Decoder: Parse with Matroska format
    Decoder->>MatroskaDecoder: Decode file
    MatroskaDecoder->>MatroskaDecoder: Identify EBML structure
    MatroskaDecoder->>MatroskaDecoder: Parse elements
    MatroskaDecoder->>CodecDecoder: Decode media frames (optional)
    CodecDecoder-->>MatroskaDecoder: Return decoded frames
    MatroskaDecoder-->>Decoder: Return decoded structure
    Decoder-->>CLI: Format output
    CLI-->>User: Display decoded structure
```

*Diagram: Container format decoding flow*

Sources:
- [format/mp4/mp4.go:461-499]()
- [internal/script/script.go:254-280]()

## MP4/ISOBMFF Format Implementation

The MP4 format decoder in fq handles various flavors of the ISO Base Media File Format, including standard MP4, QuickTime MOV, and fragmented MP4 variants used in streaming.

### Key Components of MP4 Decoding

The MP4 decoder works with the following main components:

1. **Box Structure Parsing**: MP4 files consist of nested boxes, each with a type and size. The decoder recursively processes these boxes to build a hierarchical representation.

2. **Track Management**: MP4 files contain one or more tracks (video, audio, etc.). The decoder extracts information about each track, including codec details and sample data.

3. **Sample Decoding**: When requested, the decoder can extract and decode individual media samples using the appropriate codec decoder.

```mermaid
classDiagram
    class decodeContext {
        +opts MP4_In
        +path []pathEntry
        +tracks []*track
    }
    
    class track {
        +id int
        +subType string
        +sampleDescriptions []sampleDescription
        +stco []int64
        +stsc []stsc
        +stsz []stsz
        +formatInArg any
        +objectType int
        +moofs []*moof
    }
    
    class moof {
        +offset int64
        +defaultSampleSize int64
        +defaultSampleDescriptionIndex int
        +truns []trun
    }
    
    class trun {
        +dataOffset int64
        +samplesSizes []int64
    }
    
    class sampleDescription {
        +dataFormat string
        +originalFormat string
    }
    
    decodeContext --> track : contains
    track --> sampleDescription : contains
    track --> moof : contains
    moof --> trun : contains
```

*Diagram: MP4 decoder class structure*

Sources:
- [format/mp4/mp4.go:105-154]()
- [format/mp4/mp4.go:220-459]()
- [format/mp4/boxes.go:15-17]()

### Box Decoding Process

The MP4 decoder identifies and processes boxes based on their 4-character type code. Each box type has a specific decoding function to extract its data.

Example of box types and their purposes:

| Box Type | Description | Function |
|----------|-------------|----------|
| `ftyp`   | File Type Box - identifies the file format and compatibility | Identifies container type |
| `moov`   | Movie Box - contains all metadata | Contains track information |
| `mdat`   | Media Data Box - contains actual media data | Contains encoded media samples |
| `trak`   | Track Box - contains a single media track | Describes one audio/video stream |
| `stsd`   | Sample Description Box - describes codec parameters | Provides codec configuration |
| `avcC`   | AVC Configuration Box - H.264 decoder configuration | Configures H.264 decoder |
| `hvcC`   | HEVC Configuration Box - H.265 decoder configuration | Configures H.265 decoder |

Sources:
- [format/mp4/boxes.go:18-31]()
- [format/mp4/boxes.go:383-766]()

### MP4 Sample Extraction

To extract and decode media samples, the MP4 decoder navigates a complex series of index structures:

1. `stsc` (Sample-to-Chunk): Maps samples to chunks
2. `stco`/`co64` (Chunk Offset): Provides the byte offset of each chunk
3. `stsz`/`stz2` (Sample Size): Contains the size of each sample
4. `stts` (Time-to-Sample): Maps decode time to sample number

For fragmented MP4 files, the decoder processes `moof` (Movie Fragment) boxes to find sample locations.

Sources:
- [format/mp4/mp4.go:345-405]()
- [format/mp4/mp4.go:407-456]()
- [format/mp4/boxes.go:776-808]()

## Matroska Format Implementation

Matroska files use EBML (Extensible Binary Meta Language) to structure their data. EBML is a binary format somewhat similar to XML, with a hierarchical element structure where each element has an ID, size, and payload.

The Matroska decoder processes this structure to extract track information, codec data, and media samples. It supports a wide range of codecs, including AVC (H.264), HEVC (H.265), VP8, VP9, and various audio formats.

Similar to MP4, the decoder can extract and decode individual media frames when requested.

Sources:
- [format/matroska/testdata/avc.fqtest]()
- [format/matroska/testdata/hevc.fqtest]()
- [format/matroska/testdata/vp9.fqtest]()

## Integration with Media Codecs

Container formats are closely integrated with media codecs to provide a complete media playback experience. When fq decodes a container format, it identifies the codec used for each track and can optionally decode the media data using the appropriate codec decoder.

```mermaid
flowchart TD
    subgraph "Container Format Decoder"
        MP4["MP4 Decoder"]
        MKV["Matroska Decoder"]
    end
    
    subgraph "Codec Decoders"
        AVC["AVC/H.264 Decoder"]
        HEVC["HEVC/H.265 Decoder"]
        AAC["AAC Decoder"]
        FLAC["FLAC Decoder"]
        VP9["VP9 Decoder"]
        AV1["AV1 Decoder"]
        OPUS["Opus Decoder"]
    end
    
    MP4 -->|"avc1"| AVC
    MP4 -->|"hev1/hvc1"| HEVC
    MP4 -->|"mp4a (AAC)"| AAC
    MP4 -->|"fLaC"| FLAC
    MP4 -->|"vp09"| VP9
    MP4 -->|"av01"| AV1
    
    MKV -->|"V_MPEG4/ISO/AVC"| AVC
    MKV -->|"V_MPEGH/ISO/HEVC"| HEVC
    MKV -->|"A_AAC"| AAC
    MKV -->|"A_FLAC"| FLAC
    MKV -->|"V_VP9"| VP9
    MKV -->|"A_OPUS"| OPUS
```

*Diagram: Container format and codec integration*

Sources:
- [format/mp4/mp4.go:255-299]()

## Using fq with Media Container Formats

Here are some common ways to use fq with media container formats:

### Basic File Inspection

To examine the structure of a media file:

```
fq -d mp4 dv file.mp4
fq -d matroska dv file.mkv
```

### Extracting Specific Box/Element Information

To query specific box or element information:

```
# Get all tracks in an MP4 file
fq '.tracks' -d mp4 file.mp4

# Get duration information from a Matroska file
fq '.elements[] | select(.id=="segment") | .elements[] | select(.id=="info") | .elements[] | select(.id=="duration")' -d matroska file.mkv
```

### Analyzing Media Samples

To analyze individual media samples:

```
# Display the first 10 video samples from an MP4 file
fq '.tracks[] | select(.data_format=="avc1") | .samples[0:10]' -d mp4 file.mp4
```

Sources:
- [format/mp4/testdata/avc.fqtest]()
- [format/mp4/testdata/fragmented.fqtest]()
- [format/matroska/testdata/avc.fqtest]()

## Summary

Media container formats are a crucial part of fq's functionality, enabling the inspection and analysis of various media files. The MP4 and Matroska decoders provide deep insight into the structure of these files, including metadata and media sample information.

The container format decoders work in conjunction with codec-specific decoders to provide a comprehensive view of media files, making fq a powerful tool for media file analysis and debugging.

Sources:
- [format/mp4/mp4.go]()
- [format/mp4/boxes.go]()
- [pkg/decode/value.go]()

---

# Page: Audio Formats

# Audio Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [format/midi/metaevents.go](format/midi/metaevents.go)
- [format/midi/midi.go](format/midi/midi.go)
- [format/midi/midi.md](format/midi/midi.md)
- [format/midi/midievents.go](format/midi/midievents.go)
- [format/midi/sysex.go](format/midi/sysex.go)
- [format/midi/testdata/README.md](format/midi/testdata/README.md)
- [format/midi/testdata/format-0.fqtest](format/midi/testdata/format-0.fqtest)
- [format/midi/testdata/format-1.fqtest](format/midi/testdata/format-1.fqtest)
- [format/midi/testdata/format-2.fqtest](format/midi/testdata/format-2.fqtest)
- [format/midi/testdata/help_midi.fqtest](format/midi/testdata/help_midi.fqtest)
- [format/midi/testdata/keys.fqtest](format/midi/testdata/keys.fqtest)
- [format/midi/testdata/tempo.fqtest](format/midi/testdata/tempo.fqtest)
- [pkg/interp/testdata/value.fqtest](pkg/interp/testdata/value.fqtest)
- [pkg/interp/testdata/value_array.fqtest](pkg/interp/testdata/value_array.fqtest)
- [pkg/interp/testdata/value_boolean.fqtest](pkg/interp/testdata/value_boolean.fqtest)
- [pkg/interp/testdata/value_json_array.fqtest](pkg/interp/testdata/value_json_array.fqtest)
- [pkg/interp/testdata/value_json_object.fqtest](pkg/interp/testdata/value_json_object.fqtest)
- [pkg/interp/testdata/value_null.fqtest](pkg/interp/testdata/value_null.fqtest)
- [pkg/interp/testdata/value_number.fqtest](pkg/interp/testdata/value_number.fqtest)
- [pkg/interp/testdata/value_object.fqtest](pkg/interp/testdata/value_object.fqtest)
- [pkg/interp/testdata/value_string.fqtest](pkg/interp/testdata/value_string.fqtest)

</details>



## Purpose and Scope

This document describes the audio format decoders implemented in fq for inspecting and analyzing audio file formats. Audio format decoders parse binary audio files into structured data that can be queried using fq's JQ-like syntax. The document focuses on the design and implementation of audio format decoders, with a particular emphasis on the MIDI decoder as a reference implementation.

For information about media container formats that may contain audio (like MP4, Matroska, OGG), see [Media Container Formats](#3.1).

## Supported Audio Formats

The fq tool supports decoding and analyzing the following audio formats:

| Format | Description | Implementation Status |
|--------|-------------|----------------------|
| MIDI   | Standard MIDI files (SMF) | Complete implementation of MIDI 1.0 |
| MP3    | MPEG-1/2 Audio Layer III | Referenced in tests |

## Audio Format Decoder Architecture

Below is a diagram showing how audio format decoders fit into the overall fq architecture:

```mermaid
flowchart TD
    User["User"] -->|"Runs"| CLI["fq Command Line"]
    CLI -->|"Uses"| FormatRegistry["Format Registry"]
    FormatRegistry -->|"Registers"| AudioDecoders["Audio Format Decoders"]
    
    AudioDecoders -->|"Contains"| MIDIDecoder["MIDI Decoder"]
    AudioDecoders -->|"Contains"| MP3Decoder["MP3 Decoder"]
    AudioDecoders -->|"Contains"| OtherDecoders["Other Audio Decoders"]
    
    subgraph "Decoding Process"
        InputFile["Audio File"] -->|"Probed by"| FormatProbe["Format Probe"]
        FormatProbe -->|"Identifies"| Decoder["Appropriate Decoder"]
        Decoder -->|"Decodes"| DecodedData["Structured Data"]
        DecodedData -->|"Queried with"| JQQuery["JQ Query"]
        JQQuery -->|"Produces"| Results["Results"]
    end
    
    MIDIDecoder -->|"Implements"| Decoder
    MP3Decoder -->|"Implements"| Decoder
```

Sources: [format/midi/midi.go:39-48]()

## MIDI Decoder Implementation

The MIDI decoder is a complete implementation for Standard MIDI Files (SMF), supporting the MIDI 1.0 specification. The decoder is registered with the format registry and added to the 'probe' group, allowing fq to automatically detect and decode MIDI files.

```mermaid
flowchart TD
    MIDIFile["MIDI File"] -->|"Read by"| DecodeMIDI["decodeMIDI function"]
    
    DecodeMIDI -->|"Parses"| MThd["MThd Chunk"]
    DecodeMIDI -->|"Parses"| MTrk["MTrk Chunks"]
    
    MThd -->|"Contains"| HeaderInfo["Header Information"]
    HeaderInfo -->|"Specifies"| Format["MIDI Format (0,1,2)"]
    HeaderInfo -->|"Specifies"| Tracks["Number of Tracks"]
    HeaderInfo -->|"Specifies"| Division["Time Division"]
    
    MTrk -->|"Contains"| Events["MIDI Events"]
    
    Events -->|"Types"| MetaEvents["Meta Events"]
    Events -->|"Types"| MIDIEvents["MIDI Events"]
    Events -->|"Types"| SysExEvents["SysEx Events"]
    
    MetaEvents -->|"Examples"| Tempo["Tempo"]
    MetaEvents -->|"Examples"| TrackName["Track Name"]
    MetaEvents -->|"Examples"| KeySig["Key Signature"]
    
    MIDIEvents -->|"Examples"| NoteOn["Note On"]
    MIDIEvents -->|"Examples"| NoteOff["Note Off"]
    MIDIEvents -->|"Examples"| Controller["Controller"]
    
    SysExEvents -->|"Examples"| SysExMsg["SysEx Message"]
    SysExEvents -->|"Examples"| SysExEsc["SysEx Escape"]
```

Sources: [format/midi/midi.go:51-83](), [format/midi/metaevents.go:8-28](), [format/midi/midievents.go:11-19](), [format/midi/sysex.go:8-15]()

### MIDI File Structure

The MIDI decoder parses MIDI files according to the Standard MIDI File specification. The decoder handles the following structure:

1. **MThd Chunk** - The header chunk containing:
   - Format type (0, 1, or 2)
   - Number of tracks
   - Time division (ticks per quarter note or SMPTE-based)

2. **MTrk Chunks** - Track chunks containing:
   - Sequence of events, each with a delta time and event data

3. **Other Chunks** - Non-MIDI chunks are decoded as raw data

The decoder is implemented in the `format/midi` package and uses the FQ decoding framework to parse binary data at the bit level.

Sources: [format/midi/midi.go:51-83](), [format/midi/midi.go:85-121](), [format/midi/midi.go:123-148]()

### MIDI Event Types

The MIDI decoder handles three main types of events:

#### Meta Events

Meta events provide metadata about the MIDI sequence, such as tempo, track name, or key signature.

| Event Type       | Description                                     |
|------------------|-------------------------------------------------|
| Sequence Number  | Identifies a sequence number                    |
| Text             | General text information                        |
| Copyright        | Copyright notice                                |
| Track Name       | Name of the track                               |
| Instrument Name  | Name of the instrument                          |
| Tempo            | Sets the tempo in microseconds per quarter note |
| Time Signature   | Sets the time signature                         |
| Key Signature    | Sets the key signature                          |
| End of Track     | Marks the end of a track                        |

Sources: [format/midi/metaevents.go:8-28](), [format/midi/metaevents.go:74-94]()

#### MIDI Events

MIDI events represent musical performance data, such as notes, controllers, and program changes.

| Event Type           | Description                           |
|----------------------|---------------------------------------|
| Note Off             | Stops a note from playing             |
| Note On              | Starts playing a note                 |
| Polyphonic Pressure  | Per-note pressure/aftertouch          |
| Controller           | Control change event                  |
| Program Change       | Changes the instrument program        |
| Channel Pressure     | Channel-wide pressure/aftertouch      |
| Pitch Bend           | Bends the pitch up or down            |

Sources: [format/midi/midievents.go:11-19](), [format/midi/midievents.go:41-74]()

#### System Exclusive Events

System Exclusive (SysEx) events allow for manufacturer-specific data to be included in the MIDI file.

| Event Type      | Description                            |
|-----------------|----------------------------------------|
| SysEx Message   | Manufacturer-specific message          |
| SysEx Escape    | Special purpose SysEx event            |
| SysEx Continuation | Continuation of a SysEx message     |

Sources: [format/midi/sysex.go:8-15](), [format/midi/sysex.go:17-51]()

### Decoding Context

The MIDI decoder maintains a context during decoding to track the current state, including the current tick (absolute time), running status (for MIDI events), and Casio-specific flags for SysEx events.

```mermaid
classDiagram
    class Context {
        +uint64 tick
        +uint8 running
        +bool casio
    }
    
    class DecodeMIDI {
        +Parse MThd
        +Parse MTrk
        +Parse Events
    }
    
    class EventDecoder {
        +DecodeMetaEvent(d, event, ctx)
        +DecodeMIDIEvent(d, status, ctx)
        +DecodeSysExEvent(d, status, ctx)
    }
    
    DecodeMIDI --> Context : creates
    EventDecoder --> Context : updates
```

Sources: [format/midi/midi.go:30-36](), [format/midi/midi.go:143-145]()

## Sample MIDI Queries

The MIDI decoder enables powerful queries for extracting and analyzing information from MIDI files. Here are some common examples:

### Extracting Track Names

To extract all track names from a MIDI file:

```
fq -d midi '.. | select(.event=="track_name")? | "\(.track_name)"' file.mid
```

### Extracting Tempo Changes

To extract all tempo changes from a MIDI file:

```
fq -d midi '.. | select(.event=="tempo")?.tempo' file.mid
```

### Extracting Key Signatures

To extract all key signature changes from a MIDI file:

```
fq -d midi '.. | select(.event=="key_signature")?.key_signature' file.mid
```

### Extracting Note Events

To extract all note-on events with their timing and note values:

```
fq -d midi 'grep_by(.event=="note_on") | [.time.tick, .note_on.note] | join(" ")' file.mid
```

Sources: [format/midi/midi.md:9-27](), [format/midi/testdata/help_midi.fqtest:18-34]()

## MIDI Decoder Limitations

The MIDI decoder has the following limitations:

1. Only supports MIDI 1.0 files
2. Only supports MThd and MTrk chunks
3. Performs only basic validation on the MIDI file structure

These limitations are documented in the code and should be considered when using the decoder for MIDI files.

Sources: [format/midi/midi.go:2-12](), [format/midi/midi.md:1-5]()

## Format Probing and Detection

The MIDI decoder is registered with the format registry and added to the 'probe' group, which allows fq to automatically detect and decode MIDI files. This is done in the `init` function of the MIDI package:

```mermaid
sequenceDiagram
    participant App as "FQ Application"
    participant Registry as "Format Registry"
    participant MIDIDecoder as "MIDI Decoder"
    participant Probe as "Format Probe"
    participant MIDIFile as "MIDI File"
    
    App->>Registry: Initialize
    Registry->>MIDIDecoder: Register Format
    MIDIDecoder->>Registry: Register "midi" format
    MIDIDecoder->>Probe: Add to probe group
    
    App->>MIDIFile: Open file
    App->>Probe: Probe file format
    Probe->>MIDIFile: Read header bytes
    Probe->>Registry: Find matching format
    Registry->>MIDIDecoder: Select decoder
    MIDIDecoder->>MIDIFile: Decode file
    MIDIDecoder->>App: Return structured data
```

Sources: [format/midi/midi.go:38-49]()

## Decoding Process

The MIDI decoder follows these steps to decode a MIDI file:

1. Parse the MThd header chunk to get the format, number of tracks, and time division
2. Parse each track chunk (MTrk) and other chunks
3. For each track, decode the sequence of events
4. For each event, determine the event type (meta, MIDI, or SysEx) and decode accordingly
5. Build a structured representation of the MIDI file that can be queried

This structured approach allows for efficient parsing and querying of MIDI files.

Sources: [format/midi/midi.go:51-83](), [format/midi/midi.go:85-121](), [format/midi/midi.go:123-148]()

## Conclusion

The audio format decoders in fq, particularly the MIDI decoder, provide powerful capabilities for inspecting and analyzing audio files. By transforming binary audio data into structured representations, fq enables users to extract specific information using JQ-like queries.

The MIDI decoder serves as a reference implementation for audio format decoders in fq, demonstrating how to register a format decoder, parse binary data, and build a structured representation that can be queried.

---

# Page: Database and System Formats

# Database and System Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [format/luajit/luajit.go](format/luajit/luajit.go)
- [format/luajit/luajit.md](format/luajit/luajit.md)
- [format/luajit/opcodes.go](format/luajit/opcodes.go)
- [format/luajit/testdata/negative.fqtest](format/luajit/testdata/negative.fqtest)
- [format/luajit/testdata/negative.lua](format/luajit/testdata/negative.lua)
- [format/luajit/testdata/negative.luac](format/luajit/testdata/negative.luac)
- [format/luajit/testdata/simple.fqtest](format/luajit/testdata/simple.fqtest)
- [format/luajit/testdata/simple.lua](format/luajit/testdata/simple.lua)
- [format/luajit/testdata/simple.luac](format/luajit/testdata/simple.luac)
- [format/luajit/testdata/simple_stripped.fqtest](format/luajit/testdata/simple_stripped.fqtest)
- [format/luajit/testdata/simple_stripped.luac](format/luajit/testdata/simple_stripped.luac)
- [format/postgres/common/checksum.go](format/postgres/common/checksum.go)
- [format/postgres/common/pg_btree/postgres/pg_btree.go](format/postgres/common/pg_btree/postgres/pg_btree.go)
- [format/postgres/common/pg_control.go](format/postgres/common/pg_control.go)
- [format/postgres/common/pg_heap.go](format/postgres/common/pg_heap.go)
- [format/postgres/common/pg_heap/pgproee/decode.go](format/postgres/common/pg_heap/pgproee/decode.go)
- [format/postgres/common/pg_heap/postgres/decode.go](format/postgres/common/pg_heap/postgres/decode.go)
- [format/postgres/common/pg_heap/postgres/pg_heap.go](format/postgres/common/pg_heap/postgres/pg_heap.go)
- [format/postgres/common/utils.go](format/postgres/common/utils.go)
- [format/postgres/common/utils_test.go](format/postgres/common/utils_test.go)
- [format/postgres/flavours/pgpro10/pg_control.go](format/postgres/flavours/pgpro10/pg_control.go)
- [format/postgres/flavours/pgpro11/pg_control.go](format/postgres/flavours/pgpro11/pg_control.go)
- [format/postgres/flavours/pgpro12/pg_control.go](format/postgres/flavours/pgpro12/pg_control.go)
- [format/postgres/flavours/pgpro13/pg_control.go](format/postgres/flavours/pgpro13/pg_control.go)
- [format/postgres/flavours/pgpro14/pg_control.go](format/postgres/flavours/pgpro14/pg_control.go)
- [format/postgres/flavours/pgproee10/pg_control.go](format/postgres/flavours/pgproee10/pg_control.go)
- [format/postgres/flavours/pgproee11/pg_control.go](format/postgres/flavours/pgproee11/pg_control.go)
- [format/postgres/flavours/pgproee12/pg_control.go](format/postgres/flavours/pgproee12/pg_control.go)
- [format/postgres/flavours/pgproee13/pg_control.go](format/postgres/flavours/pgproee13/pg_control.go)
- [format/postgres/flavours/pgproee14/pg_control.go](format/postgres/flavours/pgproee14/pg_control.go)
- [format/postgres/flavours/postgres10/pg_control.go](format/postgres/flavours/postgres10/pg_control.go)
- [format/postgres/flavours/postgres11/pg_control.go](format/postgres/flavours/postgres11/pg_control.go)
- [format/postgres/flavours/postgres14/pg_control.go](format/postgres/flavours/postgres14/pg_control.go)
- [format/postgres/pg_btree.go](format/postgres/pg_btree.go)
- [format/postgres/pg_control.go](format/postgres/pg_control.go)
- [format/postgres/pg_heap.go](format/postgres/pg_heap.go)

</details>



This page documents the database and system formats supported by fq, focusing on how fq decodes and represents various database file formats and bytecode systems. These formats typically have complex binary structures that require specialized knowledge to interpret.

## PostgreSQL Database Files

fq provides comprehensive support for inspecting PostgreSQL database files, including control files, heap files, and B-tree indexes. The support spans multiple PostgreSQL versions and flavors, including PostgreSQL, Postgres Pro Standard, and Postgres Pro Enterprise.

```mermaid
flowchart TD
    subgraph "PostgreSQL File Formats"
        PG["PostgreSQL Database Files"]
        PGControl["Control Files\npg_control"]
        PGHeap["Heap Files\npg_heap"]
        PGBTree["B-Tree Index Files\npg_btree"]
        
        PG --> PGControl
        PG --> PGHeap
        PG --> PGBTree
    end
    
    subgraph "Version Support"
        PGVersions["PostgreSQL Versions"]
        PG10["PostgreSQL 10"]
        PG11["PostgreSQL 11"]
        PG12["PostgreSQL 12"]
        PG13["PostgreSQL 13"]
        PG14["PostgreSQL 14"]
        PG15["PostgreSQL 15"]
        
        PGPRO["Postgres Pro Variants"]
        PGPROS["Postgres Pro Standard"]
        PGPROE["Postgres Pro Enterprise"]
        
        PGVersions --> PG10
        PGVersions --> PG11
        PGVersions --> PG12
        PGVersions --> PG13
        PGVersions --> PG14
        PGVersions --> PG15
        
        PGPRO --> PGPROS
        PGPRO --> PGPROE
    end
    
    PG --- PGVersions
    PG --- PGPRO
```

Sources:
- [format/postgres/pg_control.go]()
- [format/postgres/pg_heap.go]()
- [format/postgres/pg_btree.go]()

### Control Files (pg_control)

PostgreSQL control files contain critical system-wide configuration and state information required for database operation. The `pg_control` format in fq allows examination of these files across different PostgreSQL versions.

```mermaid
flowchart TD
    PGControl["pg_control Format"]
    
    subgraph "Structure"
        Header["Header Section"]
        CheckPoint["CheckPoint Information"]
        SystemConfig["System Configuration"]
        StorageParams["Storage Parameters"]
        Checksums["Checksums"]
        
        Header --> SystemIdentifier["system_identifier"]
        Header --> ControlVersion["pg_control_version"]
        Header --> CatalogVersion["catalog_version_no"]
        Header --> DBState["state"]
        
        CheckPoint --> Redo["redo pointer"]
        CheckPoint --> Timeline["timeline ID"]
        CheckPoint --> TransactionIDs["transaction IDs"]
        
        SystemConfig --> MaxConnections["max_connections"]
        SystemConfig --> WALLevel["wal_level"]
        
        StorageParams --> BlockSize["blcksz"]
        StorageParams --> SegmentSize["relseg_size"]
        StorageParams --> XLogBlockSize["xlog_blcksz"]
    end
    
    Decode["decodePgControl()"] --> FlavorDetection["Flavor Detection"]
    FlavorDetection --> PG10Decode["postgres10.DecodePgControl()"]
    FlavorDetection --> PG11Decode["postgres11.DecodePgControl()"]
    FlavorDetection --> PGPRODecode["pgpro*.DecodePgControl()"]
    
    PGControl --> Structure
    PGControl --> Decode
```

The control file structure varies between PostgreSQL versions and flavors. fq handles this by providing specific decoders for each version, with automatic version detection where possible.

Sources:
- [format/postgres/pg_control.go:31-42]()
- [format/postgres/pg_control.go:73-171]()
- [format/postgres/flavours/postgres11/pg_control.go:9-220]()
- [format/postgres/flavours/postgres14/pg_control.go:9-216]()
- [format/postgres/flavours/pgproee14/pg_control.go:9-228]()

### Heap Files (pg_heap)

Heap files store the actual table data in PostgreSQL. fq can decode these complex files, revealing page headers, tuple data, and internal metadata.

```mermaid
flowchart TD
    PGHeap["pg_heap Format"]
    
    subgraph "Page Structure"
        PageHeader["Page Header"]
        ItemIDs["Item IDs"]
        Tuples["Tuples (Rows)"]
        SpecialSpace["Special Space"]
        
        PageHeader --> LSN["pd_lsn"]
        PageHeader --> Checksum["pd_checksum"]
        PageHeader --> Lower["pd_lower"]
        PageHeader --> Upper["pd_upper"]
        PageHeader --> Special["pd_special"]
        
        Tuples --> TupleHeader["Tuple Header"]
        Tuples --> TupleData["Tuple Data"]
        
        TupleHeader --> Xmin["t_xmin"]
        TupleHeader --> Xmax["t_xmax"]
        TupleHeader --> CtID["t_ctid"]
        TupleHeader --> InfoMask["t_infomask"]
    end
    
    decodePgheap["decodePgheap()"] --> DecodeHeapPages["decodeHeapPages()"]
    DecodeHeapPages --> DecodeHeapPage["decodeHeapPage()"]
    DecodeHeapPage --> DecodeTuples["decodeTuples()"]
    
    PGHeap --> PageStructure
    PGHeap --> decodePgheap
```

The heap file decoder handles various PostgreSQL versions and includes support for different page layouts and tuple formats.

Sources:
- [format/postgres/pg_heap.go:16-71]()
- [format/postgres/common/pg_heap/postgres/pg_heap.go:13-413]()

### B-Tree Index Files (pg_btree)

B-tree indexes are used by PostgreSQL for efficient data retrieval. fq supports decoding these complex structures, revealing the index metadata, organization, and entries.

```mermaid
flowchart TD
    PGBTree["pg_btree Format"]
    
    subgraph "B-Tree Structure"
        MetaPage["Meta Page"]
        BranchPages["Branch Pages"]
        LeafPages["Leaf Pages"]
        
        MetaPage --> Magic["btm_magic"]
        MetaPage --> Version["btm_version"]
        MetaPage --> Root["btm_root"]
        MetaPage --> Level["btm_level"]
        
        BranchPages --> PageHeader["Page Header"]
        BranchPages --> PageItems["Page Items"]
        BranchPages --> PageOpaque["Page Opaque Data"]
        
        LeafPages --> IndexTuples["Index Tuples"]
        IndexTuples --> KeyData["Key Data"]
        IndexTuples --> RowPointers["Row Pointers"]
    end
    
    DecodePgBTree["DecodePgBTree()"] --> DecodeBTreeMetaPage["decodeBTreeMetaPage()"]
    DecodePgBTree --> DecodeBTreePage["decodeBTreePage()"]
    DecodeBTreePage --> DecodeIndexTuples["decodeIndexTuples()"]
    
    PGBTree --> BTreeStructure
    PGBTree --> DecodePgBTree
```

The B-tree index decoder handles the complex structure of PostgreSQL indexes, including meta pages, branch pages, and leaf pages with their associated tuples.

Sources:
- [format/postgres/pg_btree.go:16-37]()
- [format/postgres/common/pg_btree/postgres/pg_btree.go:9-245]()

### Version and Flavor Support

fq supports multiple PostgreSQL versions (10-15) and different flavors:

```mermaid
flowchart LR
    subgraph "PostgreSQL Support Matrix"
        Original["PostgreSQL Original Versions"]
        ProStandard["Postgres Pro Standard"]
        ProEnterprise["Postgres Pro Enterprise"]
        
        Original --> PG10["PostgreSQL 10"]
        Original --> PG11["PostgreSQL 11"]
        Original --> PG12["PostgreSQL 12"]
        Original --> PG13["PostgreSQL 13"]
        Original --> PG14["PostgreSQL 14"]
        Original --> PG15["PostgreSQL 15"]
        
        ProStandard --> PGPRO10["PG Pro 10"]
        ProStandard --> PGPRO11["PG Pro 11"]
        ProStandard --> PGPRO12["PG Pro 12"]
        ProStandard --> PGPRO13["PG Pro 13"]
        ProStandard --> PGPRO14["PG Pro 14"]
        ProStandard --> PGPRO15["PG Pro 15"]
        
        ProEnterprise --> PGPROEE10["PG Pro EE 10"]
        ProEnterprise --> PGPROEE11["PG Pro EE 11"]
        ProEnterprise --> PGPROEE12["PG Pro EE 12"]
        ProEnterprise --> PGPROEE13["PG Pro EE 13"]
        ProEnterprise --> PGPROEE14["PG Pro EE 14"]
        ProEnterprise --> PGPROEE15["PG Pro EE 15"]
    end
    
    Detection["Version Detection Mechanism"]
    VersionConstants["PG_CONTROL_VERSION Constants"]
    FlavorConstants["PG_FLAVOUR_* Constants"]
    
    Detection --- VersionConstants
    Detection --- FlavorConstants
```

The version detection mechanism in fq allows it to automatically identify the PostgreSQL version and flavor based on the control file structure, making it easier to work with different PostgreSQL variants.

Sources:
- [format/postgres/pg_control.go:43-50]()
- [format/postgres/pg_control.go:52-71]()
- [format/postgres/common/pg_control.go:92-146]()

## LuaJIT Bytecode Format

fq also supports decoding LuaJIT bytecode files, providing insights into the structure and contents of compiled Lua code.

```mermaid
flowchart TD
    LuaJIT["LuaJIT Bytecode Format"]
    
    subgraph "Bytecode Structure"
        Header["Header"]
        Protos["Prototypes (Functions)"]
        EndMarker["End Marker (0U)"]
        
        Header --> Magic["Magic (ESC 'L' 'J')"]
        Header --> Version["Version"]
        Header --> Flags["Flags"]
        Header --> SourceName["Source Name (Optional)"]
        
        Protos --> Length["Length"]
        Protos --> ProtoData["Proto Data"]
        
        ProtoData --> ProtoHead["Proto Header"]
        ProtoData --> BCIns["Bytecode Instructions"]
        ProtoData --> UVData["Upvalue Data"]
        ProtoData --> Constants["Constants (KGC, KNUM)"]
        ProtoData --> Debug["Debug Info (Optional)"]
        
        ProtoHead --> FuncFlags["Flags"]
        ProtoHead --> NumParams["numparams"]
        ProtoHead --> FrameSize["framesize"]
        ProtoHead --> NumUV["numuv"]
    end
    
    LuaJITDecode["LuaJITDecode()"] --> DecodeHeader["LuaJITDecodeHeader()"]
    LuaJITDecode --> DecodeProto["LuaJITDecodeProto()"]
    DecodeProto --> DecodeBCIns["LuaJITDecodeBCIns()"]
    DecodeProto --> DecodeKGC["LuaJITDecodeKGC()"]
    DecodeProto --> DecodeKNum["LuaJITDecodeKNum()"]
    
    LuaJIT --> BytecodeStructure
    LuaJIT --> LuaJITDecode
```

The LuaJIT bytecode decoder handles the binary format of compiled Lua code, revealing its structure, opcodes, and constants.

Sources:
- [format/luajit/luajit.go:3-22]()
- [format/luajit/luajit.go:46-57]()
- [format/luajit/luajit.go:79-101]()
- [format/luajit/luajit.go:103-125]()
- [format/luajit/luajit.go:377-406]()

### Bytecode Instructions and Opcodes

LuaJIT bytecode consists of a series of instructions with specific opcodes and operands. fq can decode these instructions and display them in a human-readable format.

```mermaid
flowchart TD
    BCIns["Bytecode Instructions"]
    
    subgraph "Instruction Format"
        InstrFormat["32-bit Instruction Format"]
        OpField["OP (8 bits)"]
        AField["A (8 bits)"]
        CField["C (8 bits)"]
        BField["B (8 bits)"]
        
        InstrFormat --> OpField
        InstrFormat --> AField
        InstrFormat --> CField
        InstrFormat --> BField
        
        DFormat["Merged B/C as D (16 bits)"]
        OpField --> DFormat
        
        AField --> DstReg["Destination Register"]
        BField --> SrcReg["Source Register/Constant"]
        CField --> SrcReg2["Source Register/Constant"]
        DFormat --> JumpOffset["Jump Offset"]
    end
    
    subgraph "Opcode Categories"
        Comparison["Comparison (ISLT, ISGE, etc.)"]
        Arithmetic["Arithmetic (ADD, SUB, MUL, etc.)"]
        Control["Control Flow (JMP, LOOP, etc.)"]
        Constants["Constants (KSTR, KNUM, etc.)"]
        Tables["Table Operations (TNEW, TDUP, etc.)"]
        Calls["Function Calls (CALL, RET, etc.)"]
    end
    
    BCIns --> InstructionFormat
    BCIns --> OpcodeCategories
    
    DecodeBCIns["LuaJITDecodeBCIns()"] --> OpcodeHandling["Opcode-specific Handling"]
    OpcodeHandling --> JumpHandling["Jump Instruction Handling"]
    OpcodeHandling --> RegularHandling["Regular Instruction Handling"]
```

The bytecode instruction decoder identifies the opcode and operands, handling different instruction formats appropriately.

Sources:
- [format/luajit/luajit.go:110-125]()
- [format/luajit/opcodes.go:7-178]()

### Constants and Data Types

LuaJIT bytecode includes various types of constants, which fq can decode and display.

```mermaid
flowchart TD
    Constants["LuaJIT Constants"]
    
    subgraph "Constant Types"
        KGC["Garbage-Collected Constants (KGC)"]
        KNUM["Numeric Constants (KNUM)"]
        
        KGC --> Tables["Tables"]
        KGC --> Strings["Strings"]
        KGC --> Complex["Complex Numbers"]
        KGC --> Functions["Child Functions"]
        KGC --> I64["64-bit Integers"]
        KGC --> U64["64-bit Unsigned Integers"]
        
        KNUM --> Int32["32-bit Integers"]
        KNUM --> Float64["64-bit Floating Point"]
    end
    
    subgraph "Table Structure"
        Table["Table"]
        Array["Array Part"]
        Hash["Hash Part"]
        
        Table --> Array
        Table --> Hash
        
        Array --> ArrayElements["Array Elements"]
        Hash --> HashPairs["Key-Value Pairs"]
    end
    
    DecodeKGC["LuaJITDecodeKGC()"] --> KGCType["kgctype Detection"]
    KGCType --> TableDecoder["LuaJITDecodeTab()"]
    KGCType --> ComplexDecoder["LuaJITDecodeComplex()"]
    KGCType --> Int64Decoder["LuaJITDecodeI64()"]
    KGCType --> StringDecoder["String Decoding"]
    
    DecodeKNum["LuaJITDecodeKNum()"] --> NumType["LSB Detection"]
    NumType --> Int32Decoder["32-bit Integer Decoding"]
    NumType --> Float64Decoder["64-bit Float Decoding"]
    
    Constants --> ConstantTypes
    Constants --> TableStructure
```

fq can decode various constant types in LuaJIT bytecode, including complex numbers, tables with array and hash parts, and different numeric formats.

Sources:
- [format/luajit/luajit.go:127-173]()
- [format/luajit/luajit.go:174-221]()
- [format/luajit/luajit.go:223-259]()
- [format/luajit/luajit.go:261-291]()

## Using fq with Database and System Formats

Here are some examples of how to use fq with the formats described in this document:

### PostgreSQL Control File Example

```
$ fq 'dv' pg_control_file
```

This command will decode and display the PostgreSQL control file, showing system identifiers, checkpoint information, and configuration parameters.

### PostgreSQL Heap File Example

```
$ fq -d pg_heap -i 'flavour="postgres14",page=0' 'dv' table_file
```

This command decodes a PostgreSQL heap file using the PostgreSQL 14 flavor, starting from page 0.

### LuaJIT Bytecode Example

```
$ fq 'dv' luajit_bytecode_file
```

This command decodes and displays the LuaJIT bytecode file, showing functions, instructions, and constants.

## Integration with Other Formats

The database and system formats integrate with the broader fq format ecosystem:

```mermaid
flowchart TD
    subgraph "fq Format Ecosystem"
        FormatRegistry["Format Registry"]
        DecodingSystem["Decoding System"]
        QueryLanguage["JQ Query Language"]
        
        FormatRegistry --> DatabaseFormats["Database Formats"]
        FormatRegistry --> MediaFormats["Media Formats"]
        FormatRegistry --> NetworkFormats["Network Formats"]
        FormatRegistry --> SystemFormats["System Formats"]
        
        DatabaseFormats --> PostgreSQL["PostgreSQL"]
        DatabaseFormats --> SQLite["SQLite"]
        
        SystemFormats --> LuaJIT["LuaJIT Bytecode"]
        SystemFormats --> OtherExec["Other Executable Formats"]
    end
    
    subgraph "PostgreSQL Support"
        PGSupport["PostgreSQL Support"]
        PGControl["Control Files"]
        PGHeap["Heap Files"]
        PGBTree["B-Tree Indexes"]
        
        PGSupport --> PGControl
        PGSupport --> PGHeap
        PGSupport --> PGBTree
    end
    
    DatabaseFormats --- PGSupport
    
    User["User"] --> QueryLanguage
    QueryLanguage --> FormatRegistry
```

The database and system formats described in this document are part of fq's larger ecosystem, which includes support for media, network, and other formats.

Sources:
- [format/postgres/pg_control.go:31-40]()
- [format/postgres/pg_btree.go:16-27]()
- [format/postgres/pg_heap.go:20-33]()
- [format/luajit/luajit.go:46-57]()

## Summary

fq provides comprehensive support for examining complex database and system binary formats, enabling detailed inspection of:

1. **PostgreSQL database files**:
   - Control files with system-wide configuration
   - Heap files containing table data
   - B-tree index files for efficient data retrieval
   - Support for multiple PostgreSQL versions and flavors

2. **LuaJIT bytecode**:
   - Bytecode header and structure
   - Function prototypes and instructions
   - Constants and data types
   - Debug information (when available)

These capabilities make fq a powerful tool for database administrators, developers, and forensic analysts who need to examine binary formats at a detailed level.

---

# Page: Using fq

# Using fq

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/demo.svg](doc/demo.svg)
- [doc/display_decode_value.svg](doc/display_decode_value.svg)
- [doc/display_decode_value_d.svg](doc/display_decode_value_d.svg)
- [doc/display_decode_value_dv.svg](doc/display_decode_value_dv.svg)
- [doc/display_decode_value_dv2.svg](doc/display_decode_value_dv2.svg)
- [doc/display_json.svg](doc/display_json.svg)
- [doc/usage.md](doc/usage.md)
- [internal/shquote/shquote.go](internal/shquote/shquote.go)
- [internal/shquote/shquote_test.go](internal/shquote/shquote_test.go)
- [pkg/cli/cli.go](pkg/cli/cli.go)
- [pkg/fqtest/fqtest.go](pkg/fqtest/fqtest.go)
- [pkg/interp/funcs.jq](pkg/interp/funcs.jq)
- [pkg/interp/internal.jq](pkg/interp/internal.jq)
- [pkg/interp/interp.go](pkg/interp/interp.go)
- [pkg/interp/interp.jq](pkg/interp/interp.jq)
- [pkg/interp/options.jq](pkg/interp/options.jq)
- [pkg/interp/testdata/args.fqtest](pkg/interp/testdata/args.fqtest)
- [pkg/interp/testdata/color.fqtest](pkg/interp/testdata/color.fqtest)
- [pkg/interp/testdata/debug.fqtest](pkg/interp/testdata/debug.fqtest)
- [pkg/interp/testdata/hexdump.fqtest](pkg/interp/testdata/hexdump.fqtest)
- [pkg/interp/testdata/options.fqtest](pkg/interp/testdata/options.fqtest)
- [pkg/interp/testdata/raw.fqtest](pkg/interp/testdata/raw.fqtest)
- [pkg/interp/testdata/version.fqtest](pkg/interp/testdata/version.fqtest)

</details>



This page provides a comprehensive guide to using fq from the command line. It covers basic command-line usage, display options, interactive mode, working with binary data, and common examples. For information about fq's core architecture and internals, see [Core Architecture](#2).

## Command-line Basics

fq uses a jq-like syntax for processing binary files. The basic command structure is:

```
fq [OPTIONS] [--] [EXPR] [FILE...]
```

There are multiple ways to provide input to fq:

```sh
fq . file                         # Process a specific file
fq < file                         # Process stdin
cat file | fq                     # Pipe to fq
fq . *.png *.mp3                  # Process multiple files
fq '.frames[0]' *.mp3             # Apply a specific query
fq '.frames[-1] | tobytes' file.mp3 > last_frame  # Extract and save data
```

### Command-Line Flow

The following diagram illustrates how data flows through fq from input to output:

```mermaid
flowchart TD
    Input["Input Sources"] --> CLI["Command Line Interface"]
    CLI --> Interp["fq Interpreter"]
    Interp --> Output["Output Methods"]
    
    subgraph "Input Sources"
        Files["Files\n(*.mp3, *.mp4, etc.)"]
        StdIn["Standard Input"]
        NullInput["Null Input (-n)"]
        StringInput["String Input (-R)"]
    end
    
    subgraph "Command Line Interface"
        Options["Options\n(-d, -o, -V, etc.)"]
        Query["JQ Query\n(.frames[0], etc.)"]
        REPL["Interactive Mode (-i)"]
    end
    
    subgraph "fq Interpreter"
        Probe["Format Probing\nor Explicit Decode"]
        JQExec["JQ Expression\nExecution"]
        Decode["Binary Decoding"]
        Functions["Format and Utility\nFunctions"]
    end
    
    subgraph "Output Methods"
        DisplayFunc["display/d Functions"]
        ToValue["tovalue (-V)"]
        RawOutput["Raw Output (-r)"]
        HexDump["hexdump/hd"]
    end
    
    Files --> CLI
    StdIn --> CLI
    NullInput --> CLI
    StringInput --> CLI
    Options --> CLI
    Query --> CLI
    REPL --> CLI
    CLI --> Probe
    Probe --> Decode
    Decode --> JQExec
    Functions --> JQExec
    JQExec --> DisplayFunc
    JQExec --> ToValue
    JQExec --> RawOutput
    JQExec --> HexDump
```

Sources: [pkg/interp/interp.go:344-439](), [pkg/cli/cli.go:264-287]()

### Common Command-Line Options

fq supports many command-line options, including:

| Option | Description |
|--------|-------------|
| `-d NAME` | Force decoding as a specific format |
| `-i` | Start interactive REPL |
| `-V` | Output JSON value instead of decode tree |
| `-Vr` | Output raw string for string values |
| `-o KEY=VALUE` | Set option (global or format-specific) |
| `-n` | Null input mode |
| `-s` | Slurp all inputs into an array |
| `-r` | Raw string output (no quotes) |
| `-c` | Compact output |
| `-C` | Force color output |
| `-M` | Force monochrome output |

For a complete list of options, run `fq -h`.

Sources: [pkg/interp/options.jq:382-519](), [pkg/interp/testdata/args.fqtest:1-126]()

## Display Options

The `display` function (shorthand: `d`) is the primary function for viewing decoded data. When no output function is explicitly used, `display` is used by default.

### Display Function Variants

fq provides several display function variants for different viewing needs:

| Function | Description | Equivalent To |
|----------|-------------|---------------|
| `d` / `display` | Standard display with truncated arrays | `display({})` |
| `da` | Display without truncated arrays | `display({array_truncate: 0, string_truncate: 0})` |
| `dd` | Display without truncating arrays or raw bytes | `display({array_truncate: 0, string_truncate: 0, display_bytes: 0})` |
| `dv` | Verbose display with bit ranges | `display({array_truncate: 0, string_truncate: 0, verbose: true})` |
| `ddv` | Verbose display without any truncation | `display({array_truncate: 0, string_truncate: 0, display_bytes: 0, verbose: true})` |
| `hexdump` / `hd` | Hexadecimal dump only | `hexdump({})` |

Sources: [pkg/interp/interp.jq:5-58](), [doc/usage.md:15-176]()

### Display Output Components

When displaying decode values, the output typically contains several components:

```mermaid
flowchart TD
    Input["Input Data"] --> IsDecodeValue{"Is Decode Value?"}
    IsDecodeValue -->|"Yes"| DisplayOptions["Display Functions"]
    IsDecodeValue -->|"No"| JSONOutput["JSON Output\n(or Raw String)"]
    
    DisplayOptions --> DisplayDefault["d/display\nDefault Display"]
    DisplayOptions --> DisplayArray["da\nNo Array Truncation"]
    DisplayOptions --> DisplayBytes["dd\nNo Truncation"]
    DisplayOptions --> DisplayVerbose["dv\nVerbose Display"]
    DisplayOptions --> DisplayVerboseBytes["ddv\nVerbose, No Truncation"]
    DisplayOptions --> HexDump["hexdump/hd\nHexadecimal Dump"]
    
    DisplayDefault --> OutputComponents
    DisplayArray --> OutputComponents
    DisplayBytes --> OutputComponents
    DisplayVerbose --> OutputComponents
    DisplayVerboseBytes --> OutputComponents
    HexDump --> HexOutput["Hexadecimal\nDump Only"]
    
    subgraph "OutputComponents"
        AddressColumn["Address Column\n(Byte Offset)"]
        HexColumn["Hex Column\n(Binary Data)"]
        ASCIIColumn["ASCII Column\n(Printable Chars)"]
        TreeView["Value Tree View\n(Decoded Structure)"]
    end
    
    JSONOutput --> FinalOutput["Final Output"]
    OutputComponents --> FinalOutput
    HexOutput --> FinalOutput
```

Sources: [doc/usage.md:124-175](), [doc/display_decode_value.svg](), [doc/display_decode_value_d.svg](), [doc/display_decode_value_dv.svg]()

### Display Examples

Here's how different display functions affect output:

1. Default display (accessing a specific path):
   ```sh
   fq '.frames[1].header' file.mp3
   ```
   Shows only the root level of the header.

2. Full tree display:
   ```sh
   fq '.frames[1].header | d' file.mp3
   ```
   Shows the full tree structure of the header.

3. Verbose display with bit ranges:
   ```sh
   fq '.frames[1].header | dv' file.mp3
   ```
   Shows the full tree with bit ranges and additional information.

4. Hexadecimal dump:
   ```sh
   fq '.frames[1].header | hexdump' file.mp3
   ```
   Shows only the hexadecimal representation.

Sources: [doc/display_decode_value.svg](), [doc/display_decode_value_d.svg](), [doc/display_decode_value_dv.svg](), [pkg/interp/testdata/hexdump.fqtest:1-12]()

## Interactive REPL

fq provides an interactive Read-Eval-Print Loop (REPL) for exploring and manipulating binary data.

### Starting the REPL

```sh
# Start REPL with null input
fq -i

# Start REPL with a file
fq -i . file.mp3

# Start REPL with a specific query
fq -i '.frames[0]' file.mp3
```

### REPL Workflow

The REPL allows you to interactively explore data with nested REPL levels:

```mermaid
stateDiagram-v2
    [*] --> REPL_Start: "fq -i [file]"
    
    REPL_Start --> Main_REPL: "Initialize"
    Main_REPL --> Evaluating: "Enter query"
    Evaluating --> Result_Display: "Process query"
    Result_Display --> Main_REPL: "Show result"
    
    Main_REPL --> Sub_REPL: "query | repl"
    Sub_REPL --> Sub_Evaluating: "Enter sub-query"
    Sub_Evaluating --> Sub_Result_Display: "Process sub-query"
    Sub_Result_Display --> Sub_REPL: "Show result"
    
    Sub_REPL --> Main_REPL: "Ctrl-D (Exit sub-REPL)"
    Main_REPL --> [*]: "Ctrl-D (Exit REPL)"
    
    Evaluating --> Main_REPL: "Ctrl-C (Interrupt)"
    Sub_Evaluating --> Sub_REPL: "Ctrl-C (Interrupt)"
```

Sources: [doc/usage.md:177-234](), [pkg/interp/testdata/args.fqtest:49-60]()

### REPL Example

Here's a sample REPL session:

```
$ fq -i . file.mp3
mp3> .frames[0]                # Access the first frame
mp3> .frames[0] | repl         # Start a nested REPL for the first frame
> .frames[0] mp3_frame> .header   # Access the header of the first frame
> .frames[0] mp3_frame> ^D     # Exit nested REPL
mp3> ^D                        # Exit main REPL
```

Within the REPL, you can:
- Execute any jq expression
- Use `query | repl` to start a nested REPL focused on a specific part of the data
- Press Ctrl-D to exit the current REPL level
- Press Ctrl-C to interrupt the current evaluation

Sources: [doc/usage.md:177-234](), [pkg/interp/repl.jq](), [pkg/interp/interp.go:452-517]()

## Working with Binary Data

fq provides various functions for working with binary data, allowing you to manipulate, transform, and extract bits and bytes.

### Binary Functions

```mermaid
flowchart TD
    Data["Input Data"] --> BinaryFunctions["Binary Functions"]
    
    subgraph "BinaryFunctions"
        ToBits["tobits\n(Convert to bits)"]
        ToBytes["tobytes\n(Convert to bytes)"]
        ToBitsRange["tobitsrange\n(Preserve source range)"]
        ToBytesRange["tobytesrange\n(Preserve source range)"]
    end
    
    BinaryFunctions --> Operations["Binary Operations"]
    
    subgraph "Operations"
        Index["[index]\n(Access bit/byte)"]
        Slice["[start:end]\n(Slice bits/bytes)"]
        Explode["explode\n(Convert to array)"]
    end
    
    Operations --> Usage["Usage Examples"]
    
    subgraph "Usage"
        ExtractData["Extract Data\n(tobytes > file)"]
        Transform["Transform\n(slice, modify, etc.)"]
        Decode["Decode as Format\n(tobytes | format)"]
    end
```

Sources: [doc/usage.md:361-430](), [pkg/interp/testdata/raw.fqtest:1-6]()

### Binary Data Examples

Here are some examples of working with binary data:

```sh
# Access byte at index 1
fq -n '[0x12, 0x34, 0x56] | tobytes[1]'  # Results in 0x34

# Slice bits from index 4 to 12
fq -n '[0x12, 0x34, 0x56] | tobits[4:12]'  # Results in 0x23

# Extract first JPEG found in file
fq 'first(.. | select(format=="jpeg")) | tobytes' file > file.jpeg

# Extract binary data from a specific range
fq '.somefield | tobytesrange[10:20] | tobytes' file > extracted_data
```

For advanced operations, fq also supports binary arrays where you can combine numbers, strings, and other binaries:

```sh
# Create binary from concatenated elements
fq -n '[0, 123, 255] | tobytes'

# Concatenate bytes with nested arrays
fq -n '[0, [123, 255]] | tobytes'

# Create binary from bits
fq -n '[0, 1, 1, 0, 0, 1, 1, 0 | tobits]'  # Results in byte 0x66 ("f")
```

Sources: [doc/usage.md:378-429]()

## Format Decoding

fq can decode various binary formats, either through automatic probing or explicit format specification.

### Using Format Decoders

```sh
# Let fq auto-detect the format (default)
fq . file

# Force decoding as a specific format
fq -d mp4 file.mp4

# Ignore validity assertions for potentially corrupted files
fq -o force=true -d mp4 file.mp4

# Decode a specific byte range as MP3 frame
fq -d bytes '.[100:] | mp3_frame | d' file.mp3
```

### Format-specific Options

Many formats support additional options that can be set via `-o`:

```sh
# Set MP3-specific option to limit sync seek
fq -d mp3 -o max_sync_seek=100 . file.mp3

# Equivalent using function syntax
fq -d bytes 'mp3({max_sync_seek: 100})' file.mp3
```

To see available options for a format, use `fq -h mp3` or `help(mp3)` in the REPL.

Sources: [doc/usage.md:87-92](), [pkg/interp/funcs.jq:483-499]()

## Practical Examples

The following examples demonstrate common fq use cases:

### Extracting and Transforming Metadata

```sh
# Get MP3 frame header as JSON
fq -V '.frames[1].header' file.mp3

# Get byte positions for the first 10 MP3 frames
fq '.frames[0:10] | map(tobytesrange.start)' file.mp3

# Get encoder software used in an MP3 file
fq -r '.frames[0].tag.encoder | tovalue' file.mp3
```

### Finding and Comparing Data

```sh
# Compare AVC SPS between two MP4 files
fq -n 'def f: .. | select(format=="avc_sps"); diff(input|f; input|f)' a.mp4 b.mp4

# Find TCP streams with HTTP GET requests in a PCAP file
fq '.tcp_connections | grep("GET /.* HTTP/1.?")' file.pcap

# Find the widest PNG in a directory
fq -rn '[inputs | [input_filename, first(.chunks[] | select(.type=="IHDR") | .width)]] | max_by(.[1]) | .[0]' *.png
```

### Format Conversion

```sh
# Convert YAML to JSON
fq -r 'tojson({indent:2})' file.yml

# Add token to URL
echo -n "https://host.org" | fq -Rsr 'from_url | .user.username="token" | tourl'

# Extract JSON and base64 encoded URL parameter
echo 'https://host?p=eyJhIjoiaGVsbG8ifQ%3D%3D' | fq -R 'from_url.query.p | from_base64 | fromjson'
```

### Data Analysis

```sh
# Generate histogram of sample sizes
fq '.. | select(.type=="stsz")? as $stsz | .entries | count | max_by(.[1])[1] as $m | ($stsz | topath | path_to_expr), (.[] | "\(.[0]): \((100*.[1]/$m)*"=") \(.[1])") | println' file.mp4

# Find values that include a specific byte position
fq '.. | select(scalars and in_bytes_range(0x123))' file
```

Sources: [doc/usage.md:235-315](), [doc/demo.svg:1-74]()

## Configuration

fq can be configured through various methods:

### Command-line Options

Use `-o KEY=VALUE` to set options:

```sh
# Set display bytes to 32
fq -o display_bytes=32 . file

# Use byte arrays instead of base64 for binary JSON
fq -o bits_format=byte_array -V . file
```

### Environment Variables

- `NO_COLOR`: Disable color output
- `CLIUNICODE`: Enable unicode characters in output
- `LOGFILE`: Redirect logging to a file (development)

### Configuration File

Add custom functions by creating an `init.fq` file in:
- `$HOME/.config/fq` (Linux, BSD)
- `$HOME/Library/Application Support/fq` (macOS)
- `%AppData%` (Windows)

This file will be automatically loaded when fq starts.

Sources: [doc/usage.md:897-955](), [pkg/cli/cli.go:153-175]()

## Summary

This guide covered the main aspects of using fq from the command line:

1. **Basic Command-line Usage**: Running queries on binary files
2. **Display Options**: Different ways to visualize decoded data
3. **Interactive REPL**: Exploring data interactively
4. **Binary Data Manipulation**: Working with bits and bytes
5. **Format Decoding**: Supporting various binary formats
6. **Practical Examples**: Real-world use cases
7. **Configuration**: Customizing fq behavior

To learn more about fq's query language, see the [JQ Query Language and Interpreter](#2.1) page. For information about supported formats, see the [Format Decoders](#3) page.

Sources: [doc/usage.md:1-13](), [pkg/interp/interp.go:377-439]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/demo.svg](doc/demo.svg)
- [doc/display_decode_value.svg](doc/display_decode_value.svg)
- [doc/display_decode_value_d.svg](doc/display_decode_value_d.svg)
- [doc/display_decode_value_dv.svg](doc/display_decode_value_dv.svg)
- [doc/display_decode_value_dv2.svg](doc/display_decode_value_dv2.svg)
- [doc/display_json.svg](doc/display_json.svg)
- [doc/usage.md](doc/usage.md)
- [internal/shquote/shquote.go](internal/shquote/shquote.go)
- [internal/shquote/shquote_test.go](internal/shquote/shquote_test.go)
- [pkg/cli/cli.go](pkg/cli/cli.go)
- [pkg/fqtest/fqtest.go](pkg/fqtest/fqtest.go)
- [pkg/interp/funcs.jq](pkg/interp/funcs.jq)
- [pkg/interp/internal.jq](pkg/interp/internal.jq)
- [pkg/interp/interp.go](pkg/interp/interp.go)
- [pkg/interp/interp.jq](pkg/interp/interp.jq)
- [pkg/interp/options.jq](pkg/interp/options.jq)
- [pkg/interp/testdata/args.fqtest](pkg/interp/testdata/args.fqtest)
- [pkg/interp/testdata/color.fqtest](pkg/interp/testdata/color.fqtest)
- [pkg/interp/testdata/debug.fqtest](pkg/interp/testdata/debug.fqtest)
- [pkg/interp/testdata/hexdump.fqtest](pkg/interp/testdata/hexdump.fqtest)
- [pkg/interp/testdata/options.fqtest](pkg/interp/testdata/options.fqtest)
- [pkg/interp/testdata/raw.fqtest](pkg/interp/testdata/raw.fqtest)
- [pkg/interp/testdata/version.fqtest](pkg/interp/testdata/version.fqtest)

</details>



This page documents the command-line interface (CLI) of fq, which is the primary way users interact with the tool to inspect, analyze, and manipulate binary data formats. It covers command-line options, usage patterns, and how the CLI interacts with the rest of the system. For information about the interactive mode, see [Interactive Mode and REPL](#4.2).

## CLI Architecture

The CLI implementation in fq follows a clean design that separates the command-line processing from the core interpreter functionality:

```mermaid
graph TD
    User["User"] -->|"invokes"| CLI["Main CLI Entry Point"]
    CLI -->|"creates"| StdOS["stdOS"]
    CLI -->|"creates"| Interp["Interpreter"]
    StdOS -->|"implements"| OSInterface["OS Interface"]
    OSInterface -->|"provides"| IO["I/O (stdin/stdout/stderr)"]
    OSInterface -->|"provides"| FSAccess["File System Access"]
    OSInterface -->|"monitors"| Interrupts["Interrupts (Ctrl-C)"]
    Interp -->|"uses"| Registry["Format Registry"]
    CLI -->|"calls"| InterpMain["Interp.Main()"]
    InterpMain -->|"processes"| Args["Command-Line Args"]
    InterpMain -->|"evaluates"| JQExpr["JQ Expression"]
    InterpMain -->|"outputs to"| OutputWriter["Output Writer"]
```

Sources: [pkg/cli/cli.go:264-287](), [pkg/interp/interp.go:377-439]()

## Command-Line Arguments Flow

Command-line arguments flow through several processing stages before execution:

```mermaid
flowchart LR
    User["User Input"] -->|"provides args"| CLI["CLI Command (os.Args)"]
    CLI -->|"parsed by"| ArgsHandler["_main Function"]
    ArgsHandler -->|"processes"| Options["Options"]
    ArgsHandler -->|"evaluates"| Expression["Expression"]
    ArgsHandler -->|"opens"| InputFiles["Input Files"]
    Options -->|"controls"| Interpreter["Interpreter Behavior"]
    Expression -->|"evaluated by"| EvalFunc["Eval() Function"]
    InputFiles -->|"decoded by"| Decoder["Format Decoders"]
    EvalFunc -->|"uses"| DisplayFunc["display() Function"]
    DisplayFunc -->|"controls"| OutputFormat["Output Formatting"]
```

Sources: [pkg/interp/interp.go:784-985](), [pkg/interp/interp.jq:15-37]()

## Basic Usage

fq follows a design similar to jq, with a straightforward syntax:

```
fq [OPTIONS] [--] [EXPR] [FILE...]
```

Where:
- `OPTIONS` are command-line flags that control fq's behavior
- `EXPR` is a jq-compatible expression to evaluate
- `FILE...` are the input files to process

Common usage patterns include:

```sh
# Process a single file
fq . file.mp3

# Read from standard input
fq < file.mp3
cat file.mp3 | fq

# Process multiple files
fq . *.png *.mp3

# Extract specific data
fq '.frames[0]' *.mp3

# Extract and save binary data
fq '.frames[-1] | tobytes' file.mp3 > last_frame
```

Sources: [doc/usage.md:3-13]()

## Command-Line Options

fq provides numerous command-line options organized into functional categories:

### Input Control Options

| Option | Description |
|--------|-------------|
| `-d, --decode NAME` | Force a specific format decoder instead of probing |
| `-n, --null-input` | Use null as input (instead of reading files) |
| `-R, --raw-input` | Read input as raw strings (don't decode) |
| `-s, --slurp` | Read all inputs into a single array or string (-Rs) |
| `-o force=true` | Ignore validity assertions when decoding |

### Output Control Options

| Option | Description |
|--------|-------------|
| `-c, --compact-output` | Compact output (no pretty printing) |
| `-V, --value-output` | Output JSON value (same as `tovalue`) |
| `-r, --raw-output` | Raw string output (without quotes) |
| `-j, --join-output` | No newline between outputs |
| `--raw-output0` | NUL byte separator between outputs |
| `-C, --color-output` | Force color output |
| `-M, --monochrome-output` | Force monochrome output |
| `-U, --unicode-output` | Force unicode output |

### Execution Control Options

| Option | Description |
|--------|-------------|
| `-f, --from-file PATH` | Read expression from file |
| `-L, --include-path PATH` | Add include search path |
| `-i, --repl` | Start interactive REPL |
| `-o KEY=VALUE/@PATH` | Set option (e.g., `-o color=true`) |

### Variable Definition Options

| Option | Description |
|--------|-------------|
| `--arg NAME VALUE` | Set variable $NAME to string VALUE |
| `--argjson NAME JSON` | Set variable $NAME to JSON |
| `--argdecode NAME PATH` | Set variable $NAME to decode of PATH |
| `--raw-file NAME PATH` | Set variable $NAME to string content of file |

### Information Options

| Option | Description |
|--------|-------------|
| `-h, --help [TOPIC]` | Show help for TOPIC (e.g., `-h formats`, `-h mp4`) |
| `-v, --version` | Show version |

Sources: [doc/usage.md:94-102](), [pkg/interp/options.jq:383-519](), [pkg/interp/testdata/args.fqtest:5-57]()

## Display Output Control

fq offers several functions and options to control how data is displayed:

### Display Functions

| Function | Description |
|----------|-------------|
| `d` or `display` | Display with default settings (truncate arrays) |
| `da` | Display all (don't truncate arrays) |
| `dd` | Display with no truncation of arrays or raw bytes |
| `dv` | Display verbosely (don't truncate arrays) |
| `ddv` | Display verbosely with no truncation |
| `hd` or `hexdump` | Display as hexdump |

### Display Output Format

When using the display functions on decoded binary data, the output is structured into columns:

```
     │00 01 02 03 04 05 06 07 08 09 0a 0b 0c 0d 0e 0f│0123456789abcdef│
0xd60│               00 00 00 1c                     │     ...       │  size: 28
0xd60│                           65 6c 73 74         │         elst   │  type: "elst" (An edit list)
```

These columns represent:
1. Address column (hex offset into the file)
2. Hex representation of bytes 
3. ASCII representation of bytes
4. Decoded structure tree with values and descriptions

Sources: [doc/usage.md:124-176](), [pkg/interp/interp.jq:5-57](), [doc/display_decode_value.svg](), [doc/display_decode_value_d.svg]()

### Display Options

These options can be set via `-o KEY=VALUE`:

| Option | Description | Default |
|--------|-------------|---------|
| `array_truncate` | Truncate arrays longer than N elements | 50 |
| `string_truncate` | Truncate strings longer than N characters | 50 |
| `display_bytes` | Number of bytes to display per line | 16 |
| `bits_format` | Format for binary data (base64, hex, etc.) | "string" |
| `color` | Enable color output | terminal dependent |
| `unicode` | Enable unicode output | environment dependent |
| `skip_gaps` | Skip gap fields when displaying | false |

Sources: [pkg/interp/options.jq:6-72](), [pkg/interp/testdata/options.fqtest:3-230]()

## Common Usage Patterns

Here are some common usage patterns for fq:

### Display and Inspection

```sh
# Recursively display decode tree with truncated arrays
fq d file

# Display all bytes for each value
fq dd file

# Display with specific byte limit
fq 'd({display_bytes: 200})' file

# Display a specific decode tree one level
fq '.path[1].to.value' file

# Display a specific decode tree all levels
fq '.path[1].to.value | d' file
```

### Data Extraction and Conversion

```sh
# Get JSON representation of whole file
fq tovalue file
# Or use -V (--value-output)
fq -V . file

# Extract specific path and output as JSON
fq -V '.some[1].path' file

# Extract binary data
fq 'first(.. | select(format=="jpeg")) | tobytes' file > file.jpeg
```

### Searching and Filtering

```sh
# Search whole tree by value
fq 'grep("^prefix")' file
fq 'grep(123)' file

# Search by condition
fq 'grep_by(. >= 100 and . =< 100)' file

# Look for specific format
fq 'grep_by(format=="jpeg")' file

# Find values at specific byte offset
fq '.. | select(scalars and in_bytes_range(0x123))' file
```

Sources: [doc/usage.md:17-83](), [doc/usage.md:237-315]()

## CLI Implementation Details

The CLI implementation consists of several key components working together:

```mermaid
graph TD
    Main["Main()"] -->|"creates"| StdOS["stdOS"]
    Main -->|"creates"| Interp["Interpreter"]
    Main -->|"calls"| InterpMain["Interp.Main()"]
    
    StdOS -->|"implements"| OSInterface["OS Interface"]
    OSInterface -->|"provides"| Stdin["Stdin() (Input)"]
    OSInterface -->|"provides"| Stdout["Stdout() (Output)"]
    OSInterface -->|"provides"| Stderr["Stderr() (Output)"]
    OSInterface -->|"provides"| InterruptChan["InterruptChan()"]
    OSInterface -->|"provides"| FSAccess["FS() (Filesystem)"]
    OSInterface -->|"provides"| ReadlineFn["Readline()"]
    
    Interp -->|"uses"| Registry["Format Registry"]
    Interp -->|"contains"| EvalFunc["Eval() Function"]
    Interp -->|"contains"| IncludeCache["includeCache"]
    Interp -->|"contains"| State["state (Global State)"]
    
    InterpMain -->|"processes"| Args["Command-Line Args"]
    InterpMain -->|"evaluates"| EvalFunc
    InterpMain -->|"handles"| Errors["Errors & Exit Codes"]
```

### Key Components

1. **Main Entry Point** - The `Main()` function in `pkg/cli/cli.go` is the entry point that:
   - Creates a standard OS interface
   - Instantiates the interpreter
   - Calls the interpreter's `Main()` method
   - Handles exit codes

2. **OS Interface** - The `stdOS` struct implements the `OS` interface, providing:
   - Standard I/O (stdin, stdout, stderr)
   - File system access
   - Interrupt handling
   - Readline functionality for the REPL

3. **Interpreter** - The `Interp` struct implements the core functionality:
   - Processes command-line options
   - Evaluates JQ expressions
   - Manages format decoding
   - Controls output formatting

Sources: [pkg/cli/cli.go:30-262](), [pkg/interp/interp.go:127-185](), [pkg/interp/interp.go:345-370]()

## Error Handling and Exit Codes

fq uses specific exit codes to indicate different types of errors:

| Exit Code | Meaning |
|-----------|---------|
| 0 | Success |
| 2 | Command-line argument error or input I/O error |
| 3 | Expression compilation error |
| 4 | Input decoding error |
| 5 | Expression evaluation error |

Error messages are typically output to stderr, with the main output going to stdout.

Sources: [pkg/interp/internal.jq:36-49]()

## Environment Variables

fq's behavior can be influenced by several environment variables:

| Variable | Effect |
|----------|--------|
| `NO_COLOR` | Disable color output if set |
| `CLIUNICODE` | Enable Unicode output if set |
| `COMPLETION_TIMEOUT` | Set timeout for completion in REPL |
| `NO_DECODE_PROGRESS` | Disable decode progress if set |
| `LOGFILE` | Redirect logs to file (for debugging) |

Sources: [pkg/cli/cli.go:22-29](), [pkg/interp/options.jq:26-46]()

## Using fq as a Script Interpreter

fq can be used as a script interpreter by making scripts executable and adding a shebang:

```sh
#!/usr/bin/env fq -d mp3 -rf
[.frames[].header | .sample_count / .sample_rate] | add
```

This allows creating reusable scripts for common binary processing tasks.

Sources: [doc/usage.md:957-965]()

---

# Page: Interactive Mode and REPL

# Interactive Mode and REPL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/usage.md](doc/usage.md)
- [format/json/jq.jq](format/json/jq.jq)
- [format/json/testdata/jq.fqtest](format/json/testdata/jq.fqtest)
- [pkg/interp/.jq-lsp.jq](pkg/interp/.jq-lsp.jq)
- [pkg/interp/eval.jq](pkg/interp/eval.jq)
- [pkg/interp/funcs.jq](pkg/interp/funcs.jq)
- [pkg/interp/init.jq](pkg/interp/init.jq)
- [pkg/interp/internal.jq](pkg/interp/internal.jq)
- [pkg/interp/interp.go](pkg/interp/interp.go)
- [pkg/interp/interp.jq](pkg/interp/interp.jq)
- [pkg/interp/options.jq](pkg/interp/options.jq)
- [pkg/interp/query.jq](pkg/interp/query.jq)
- [pkg/interp/repl.jq](pkg/interp/repl.jq)
- [pkg/interp/testdata/args.fqtest](pkg/interp/testdata/args.fqtest)
- [pkg/interp/testdata/debug.fqtest](pkg/interp/testdata/debug.fqtest)
- [pkg/interp/testdata/exitcode.fqtest](pkg/interp/testdata/exitcode.fqtest)
- [pkg/interp/testdata/hexdump.fqtest](pkg/interp/testdata/hexdump.fqtest)
- [pkg/interp/testdata/incudepath.fqtest](pkg/interp/testdata/incudepath.fqtest)
- [pkg/interp/testdata/inputs.fqtest](pkg/interp/testdata/inputs.fqtest)
- [pkg/interp/testdata/options.fqtest](pkg/interp/testdata/options.fqtest)
- [pkg/interp/testdata/raw.fqtest](pkg/interp/testdata/raw.fqtest)
- [pkg/interp/testdata/repl.fqtest](pkg/interp/testdata/repl.fqtest)

</details>



This page documents fq's interactive Read-Eval-Print Loop (REPL), which provides an interactive shell for exploring and manipulating binary data. The REPL enables real-time querying, data inspection, and experimentation with fq's query language.

## Starting the REPL

The REPL can be started in several ways using the `-i` or `--repl` flag:

```bash
# Start REPL with null input
fq -i
# or with explicit null input
fq -ni

# Start REPL with a file as input
fq -i . file.mp3

# Start REPL with multiple files as input
fq -i . file1.mp3 file2.mp3

# Start REPL with a specific expression and input
fq -i '.frames[0]' file.mp3

# Start REPL with JSON value as input
fq -i 123
```

Sources: [doc/usage.md:104-108](), [pkg/interp/testdata/args.fqtest:49-60]()

## REPL Prompt

The REPL prompt provides contextual information about the current input data:

```
mp3> 
```

The prompt includes information about:

1. The current data type (e.g., `mp3`, `number`, `string`, etc.)
2. The path to the current value in nested REPLs
3. Size indicators for arrays and multi-value inputs

For example:
- `null>` - Null input
- `mp3>` - MP3 file input
- `.frames[0] mp3_frame>` - Positioned at first frame of an MP3 file
- `[number, ...][0:3]>` - Array with numbers, indices 0 to 3

Sources: [pkg/interp/repl.jq:113-184](), [pkg/interp/testdata/repl.fqtest:27-45]()

## REPL Architecture

```mermaid
flowchart TD
    subgraph "REPL Process"
        direction TB
        ReadLine["Readline\n_readline()"] --> |"input expression"| Eval["Evaluate\n_repl_eval()"]
        Eval --> |"result"| Display["Display\n_repl_display()"]
        Display --> ReadLine
    end

    subgraph "Core Components"
        InputHandling["Input Handling\n- Command history\n- Auto-completion\n- Interrupt handling"] --> ReadLine
        CompletionEngine["Completion Engine\n_complete()"] --> ReadLine
        EvalEngine["Evaluation Engine\neval()"] --> Eval
        ErrorHandling["Error Handling\n_repl_on_expr_error()\n_repl_on_compile_error()"] --> Eval
        DisplaySystem["Display System\ndisplay()"] --> Display
    end

    User["User"] ---|"enters query"| ReadLine
    ReadLine ---|"sends completion request"| CompletionEngine
    Display ---|"shows results"| User
```

Sources: [pkg/interp/repl.jq:235-282](), [pkg/interp/interp.go:452-517]()

## Basic REPL Operations

### Expression Evaluation

In the REPL, expressions are evaluated interactively. Each expression is executed against the current input data.

```
mp3> .frames[0].header.layer
3
mp3> .frames[0].header.layer * 2
6
```

To see the symbolic value:
```
mp3> .frames[0].header.layer | tosym
3
```

To see the actual underlying decoded value:
```
mp3> .frames[0].header.layer | toactual
1
```

Sources: [doc/usage.md:196-228](), [pkg/interp/testdata/repl.fqtest:21-39]()

### Navigation and Path Information

The REPL includes commands to:
- Navigate through data structures
- Access parent elements with `parent`
- Access the path with `topath`
- Execute JQ expressions on the current data

```
mp3> .frames[0] | repl
> .frames[0] mp3_frame> .header
{...}
> .frames[0] mp3_frame> ^D
mp3> 
```

Sources: [doc/usage.md:211-215](), [pkg/interp/testdata/repl.fqtest:27-32]()

## Special REPL Features

### Nested REPLs

You can start a nested REPL by ending a query with `| repl`. This starts a new REPL with the result of the query as input:

```
mp3> .frames[0] | repl
> .frames[0] mp3_frame> 
```

Press Ctrl-D to exit the nested REPL and return to the parent REPL.

Nested REPLs can handle:
- Single values: `123 | repl`
- Multiple values: `1,2,3 | repl`
- Arrays: `[1,2,3] | repl`
- Complex objects: `.frames[0] | repl`

You can also configure the nested REPL with options:
```
mp3> repl({compact: true})
```

Sources: [doc/usage.md:106-108](), [pkg/interp/testdata/repl.fqtest:26-99](), [pkg/interp/repl.jq:283-316]()

### Auto-completion

The REPL features context-aware auto-completion. Press Tab to see available options:

- Function names
- Field names for the current object
- Keywords and operators

```mermaid
sequenceDiagram
    participant User
    participant REPL as "REPL Prompt"
    participant Completion as "Completion Engine\n_complete()"
    participant Context as "Evaluation Context"
    
    User->>REPL: Types partial command<br>and presses Tab
    REPL->>Completion: _readline() with completion
    Completion->>Context: Analyze current context<br>and input position
    Context-->>Completion: Available completions
    Completion-->>REPL: Completion options
    REPL-->>User: Display completions<br>or auto-complete
```

Sources: [pkg/interp/repl.jq:10-109](), [pkg/interp/interp.go:457-505]()

### Slurp and Spew

The REPL supports capturing and reusing output with `slurp` and `spew`:

```
mp3> 1,2,3 | slurp("numbers")
mp3> $numbers
[
  1,
  2,
  3
]
mp3> $numbers[] * 2
2
4
6
```

- `slurp("name")` - Capture outputs and store them in `$name`
- `spew("name")` - Output previously slurped values
- `spew` - Display all available slurps

Sources: [pkg/interp/repl.jq:333-344](), [pkg/interp/funcs.jq:469-481]()

## Error Handling

The REPL handles various types of errors gracefully:

1. Syntax errors - Displayed with caret pointing to the error location
2. Runtime errors - Displayed with error message
3. Interrupted evaluations - Cleanly aborted with Ctrl-C

Example of syntax error:
```
null> )
      ^ unexpected token ")"
```

Example of runtime error:
```
null> 1+"a"
error: cannot add: number (1) and string ("a")
```

Sources: [pkg/interp/repl.jq:185-219](), [pkg/interp/testdata/repl.fqtest:10-18]()

## REPL Implementation Details

The REPL implementation follows a classic Read-Eval-Print Loop pattern:

1. **Read**: Get user input with `_readline()`
2. **Eval**: Evaluate the expression with `_repl_eval()`
3. **Print**: Display the result with `_repl_display()`
4. **Loop**: Continue until exit (Ctrl-D)

Key components:
- `_readline()` - Handles input with completion
- `_complete()` - Provides context-aware completion
- `_prompt()` - Generates the appropriate prompt
- `_repl_eval()` - Evaluates expressions safely
- `_repl_display()` - Formats and displays results

Sources: [pkg/interp/repl.jq:235-282](), [pkg/interp/interp.go:452-517]()

## Working with Binary Data in the REPL

The REPL is particularly useful for exploring binary data structures:

```
# Examine an MP3 file interactively
$ fq -i . file.mp3
mp3> .frames | length
203
mp3> .frames[0] | d
     |00 01 02 03 04 05 06 07 08 09 0a 0b 0c 0d 0e 0f|0123456789abcdef|.
0x660|ff fb 92 64                                    |...d            |mp3_frame
0x660|ff fb 92 64                                    |...d            |  header: {sync: 2047, version: "MPEG Version 1", layer: 3, protection: false, bitrate: 320000, ...}
0x664|            00 00 ... 00 00                    |                |  data: raw bits 0x664-0xad0 (1132)
```

You can:
- Navigate complex binary structures
- Inspect specific fields with `d`, `dd`, or `dv`
- Convert data with functions like `tobytes` and `tovalue`
- Use format-specific functions for the binary data

Sources: [doc/usage.md:154-176](), [doc/usage.md:196-228]()

## Advanced Usage

### Multiple Input Handling

The REPL can work with multiple inputs:

```
$ fq -i . file1.mp3 file2.mp3
mp3, ...[0:2][]> .format
"mp3"
"mp3"
```

You can use this to compare files or process batches of inputs.

### Custom REPL Options

You can customize the REPL behavior with options:

```
$ fq -i
null> repl({compact: true})
> null> tovalue
null
```

Available options include:
- `compact`: Use compact output format
- `color`: Enable/disable colored output
- Various display options for binary data

Sources: [pkg/interp/testdata/repl.fqtest:94-99](), [pkg/interp/repl.jq:271-282]()

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Tab | Auto-complete command |
| Ctrl-D | Exit current REPL (or shell if top-level) |
| Ctrl-C | Interrupt current evaluation |
| Up/Down | Navigate command history |

Sources: [doc/usage.md:233-234]()

## Integration with Command Line

The REPL integrates with fq's command-line features:

```bash
# Use options before starting REPL
fq -d mp3 -o force=true -i . file.mp3

# Pass raw data to REPL
echo '{"key":"value"}' | fq -i
```

This allows for flexible workflows combining fq's command-line tools and interactive exploration.

Sources: [pkg/interp/init.jq:237-280](), [pkg/interp/testdata/args.fqtest:49-60]()

## REPL Workflow for Binary Analysis

```mermaid
flowchart TD
    Start["Start REPL\nfq -i . file.bin"] --> Probe["Probe Format\n.format"]
    Probe --> Inspect["Inspect Structure\n. | d"]
    Inspect --> Navigate["Navigate Structure\n.specific.path"]
    Navigate --> |"Find interesting data"| Extract["Extract Data\n. | tobytes > extracted.bin"]
    Navigate --> |"Need deeper inspection"| SubREPL["Start Sub-REPL\n. | repl"]
    SubREPL --> SubInspect["Inspect Sub-Element\n. | d"]
    SubInspect --> |"Return to parent"| ExitSub["Exit Sub-REPL\nCtrl-D"]
    ExitSub --> Navigate
    Extract --> End["Exit REPL\nCtrl-D"]
    Navigate --> |"Analysis complete"| End
```

Sources: [doc/usage.md:177-234](), [pkg/interp/testdata/repl.fqtest:86-107]()

---

# Page: Display Options and Formatting

# Display Options and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/demo.svg](doc/demo.svg)
- [doc/display_decode_value.svg](doc/display_decode_value.svg)
- [doc/display_decode_value_d.svg](doc/display_decode_value_d.svg)
- [doc/display_decode_value_dv.svg](doc/display_decode_value_dv.svg)
- [doc/display_decode_value_dv2.svg](doc/display_decode_value_dv2.svg)
- [doc/display_json.svg](doc/display_json.svg)
- [internal/ansi/ansi.go](internal/ansi/ansi.go)
- [internal/columnwriter/columnwriter.go](internal/columnwriter/columnwriter.go)
- [pkg/interp/dump.go](pkg/interp/dump.go)
- [pkg/interp/grep.jq](pkg/interp/grep.jq)
- [pkg/interp/testdata/binary_stdout.fqtest](pkg/interp/testdata/binary_stdout.fqtest)
- [pkg/interp/testdata/display.fqtest](pkg/interp/testdata/display.fqtest)
- [pkg/interp/testdata/grep.fqtest](pkg/interp/testdata/grep.fqtest)
- [pkg/interp/testdata/slurp.fqtest](pkg/interp/testdata/slurp.fqtest)
- [pkg/interp/testdata/value.fqtest](pkg/interp/testdata/value.fqtest)
- [pkg/interp/testdata/value_array.fqtest](pkg/interp/testdata/value_array.fqtest)
- [pkg/interp/testdata/value_boolean.fqtest](pkg/interp/testdata/value_boolean.fqtest)
- [pkg/interp/testdata/value_json_array.fqtest](pkg/interp/testdata/value_json_array.fqtest)
- [pkg/interp/testdata/value_json_object.fqtest](pkg/interp/testdata/value_json_object.fqtest)
- [pkg/interp/testdata/value_null.fqtest](pkg/interp/testdata/value_null.fqtest)
- [pkg/interp/testdata/value_number.fqtest](pkg/interp/testdata/value_number.fqtest)
- [pkg/interp/testdata/value_object.fqtest](pkg/interp/testdata/value_object.fqtest)
- [pkg/interp/testdata/value_string.fqtest](pkg/interp/testdata/value_string.fqtest)

</details>



This document explains the display options and formatting capabilities in `fq`, which control how binary data is visualized in the output. These features allow users to customize the presentation of both raw binary data and decoded structural information.

For information about the command-line interface, see [Command-Line Interface](#4.1).
For information about the interactive mode, see [Interactive Mode and REPL](#4.2).

## Display System Architecture

The display system in `fq` transforms decoded binary values into formatted terminal output:

```mermaid
flowchart TD
    Query["JQ Query"] --> Decoder["Binary Decoder"]
    Decoder --> DecodeValue["decode.Value"]
    DecodeValue --> DisplayFn["Display Function (d, dv, dd, da)"]
    DisplayFn --> DumpFn["dump() Function"]
    DumpFn --> DumpExFn["dumpEx() Function"]
    DumpExFn --> ColumnWriter["columnwriter.Writer"]
    ColumnWriter --> Terminal["Terminal Output"]
    
    DisplayOpts["Display Options"] ---> DumpFn
    
    subgraph "Column Output Structure"
        ColumnWriter --> AddrCol["Address Column"]
        ColumnWriter --> Bar1["|"]
        ColumnWriter --> HexCol["Hex Dump Column"]
        ColumnWriter --> Bar2["|"]
        ColumnWriter --> ASCIICol["ASCII Column"]
        ColumnWriter --> Bar3["|"]
        ColumnWriter --> FieldCol["Field Structure Column"]
    end
```

The display process:
1. A binary file is decoded into a structured `decode.Value`
2. A display function (`d`, `dv`, etc.) processes this value
3. The `dump()` function configures output formatting
4. `dumpEx()` formats each individual value
5. The `columnwriter` organizes output into columns
6. The formatted result is displayed in the terminal

Sources: [pkg/interp/dump.go:339-411](), [pkg/interp/dump.go:64-338]()

## Display Commands

`fq` provides several display commands for different visualization needs:

| Command | Description | Example |
|---------|-------------|---------|
| `d` | Standard display with hex dump | `.header \| d` |
| `dv` | Verbose display with byte ranges | `.header \| dv` |
| `dd` | Deep display (fully expanded arrays) | `.frames \| dd` |
| `da` | Array display (with indices) | `.frames \| da` |

These commands accept an optional options object to customize the display:

```
.frames[0].header | d({depth: 2, line_bytes: 8})
```

Sources: [pkg/interp/display.jq]()

## Display Options

The following options control how binary data is formatted:

```mermaid
classDiagram
    class DisplayOptions {
        +depth: int
        +line_bytes: int
        +display_bytes: int
        +addrbase: int
        +sizebase: int
        +array_truncate: int
        +verbose: bool
        +color: bool
        +width: int
        +decorator: Decorator
    }
```

| Option | Description | Default | Effect |
|--------|-------------|---------|--------|
| `depth` | Maximum nesting depth to display | 0 (unlimited) | Controls how deeply nested structures are shown |
| `line_bytes` | Bytes per line in hex dump | 16 | Controls the width of hex and ASCII columns |
| `display_bytes` | Maximum bytes to display | 0 (unlimited) | Limits total bytes shown for large values |
| `addrbase` | Base for address display (10, 16) | 16 | Controls format of address column (decimal/hex) |
| `sizebase` | Base for size display (10, 16) | 10 | Controls format of size values (decimal/hex) |
| `array_truncate` | Array elements to show | 0 (unlimited) | Limits elements shown in large arrays |
| `verbose` | Show detailed information | false | Adds additional metadata like byte ranges |
| `color` | Use color in output | true | Enables/disables ANSI color output |
| `width` | Terminal width | Auto-detected | Controls column widths for formatting |

Example usage:
```
.frames | d({
  depth: 2, 
  line_bytes: 8,
  display_bytes: 64,
  addrbase: 16,
  array_truncate: 10
})
```

Sources: [pkg/interp/dump.go:27-38](), [pkg/interp/dump.go:47-54]()

## Column Structure

The display is organized into four main columns:

```mermaid
flowchart LR
    A["Address Column:<br>Shows byte offset"] --> B["|"]
    B --> C["Hex Dump Column:<br>Shows hex byte values"]
    C --> D["|"]
    D --> E["ASCII Column:<br>Shows ASCII representation"]
    E --> F["|"]
    F --> G["Field Column:<br>Shows structured data"]
```

Each column has a specific role:

1. **Address Column**: Shows the byte offset in the file (in hex or decimal)
2. **Hex Dump Column**: Displays raw bytes in hexadecimal format
3. **ASCII Column**: Shows printable ASCII representation of bytes
4. **Field Column**: Displays structured data with field names and values

The column layout is managed by the `columnwriter` package, which handles alignment and formatting.

Sources: [pkg/interp/dump.go:27-34](), [internal/columnwriter/columnwriter.go:9-149]()

## Implementation Details

### Dump Context

The `dumpCtx` structure maintains context during the display process:

```mermaid
classDiagram
    class dumpCtx {
        +opts *Options
        +buf []byte
        +cw *columnwriter.Writer
        +hexHeader string
        +asciiHeader string
    }
```

This context is created in `dump()` and passed to `dumpEx()` for each value in the structure.

Sources: [pkg/interp/dump.go:48-54]()

### Column Writer

The `columnwriter.Writer` organizes output into columns:

```mermaid
classDiagram
    class Writer {
        +Columns []Column
        +w io.Writer
        +Flush() error
    }
    
    class Column {
        <<interface>>
        +Write(p []byte) (int, error)
        +Lines() int
        +PreFlush()
        +FlushLine(w io.Writer, lines int, lastColumn bool) error
        +Reset()
    }
    
    class MultiLineColumn {
        +Width int
        +Wrap bool
        +LenFn func(s string) int
        +SliceFn func(s string, start, stop int) string
        +lines []string
        +buf bytes.Buffer
    }
    
    class BarColumn {
        +string
    }
    
    Writer "1" --> "many" Column : contains
    Column <|-- MultiLineColumn : implements
    Column <|-- BarColumn : implements
```

The `columnwriter` handles:
- Aligning content across columns
- Multi-line formatting
- Width constraints
- Column separation

Sources: [internal/columnwriter/columnwriter.go:9-206]()

### Display Process Flow

The display process follows these steps:

1. User invokes a display command (`d`, `dv`, etc.) on a value
2. The command calls `dump()` with the value and options
3. `dump()` creates a `dumpCtx` and sets up column formatting
4. `dump()` walks the value tree with `v.WalkPreOrder()`
5. For each value, `dumpEx()` formats its representation:
   - Formats the value's name and path
   - Determines if it's a compound value (array/object)
   - Handles array indices and descriptions
   - Formats the binary representation
   - Handles error information
6. Output is written to columns and flushed to the terminal

Sources: [pkg/interp/dump.go:339-411](), [pkg/interp/dump.go:64-338]()

## Examples

### Standard Display (`d`)

This example shows a basic display of an MP3 frame header:

```
$ fq '.frames[0].header | d' file.mp3
   |00 01 02 03 04 05 06 07 08 09 0a 0b 0c 0d 0e 0f|0123456789abcdef|.frames[0].header{}:
0x0|ff fb 40 c0                                    |..@.            |  sync: 2047 (valid)
0x0|ff fb 40 c0                                    |..@.            |  mpeg_version: "1" (MPEG Version 1)
0x0|ff fb 40 c0                                    |..@.            |  layer: 3 (MPEG Layer 3)
0x0|ff fb 40 c0                                    |..@.            |  protection_absent: true (No CRC)
0x0|ff fb 40 c0                                    |..@.            |  bitrate: 56000 (4)
0x0|ff fb 40 c0                                    |..@.            |  sample_rate: 44100 (0)
```

### Verbose Display with Ranges (`dv`)

The `dv` command adds byte range information:

```
$ fq '.frames[0].header | dv' file.mp3
   |00 01 02 03 04 05 06 07 08 09 0a 0b 0c 0d 0e 0f|0123456789abcdef|.frames[0].header{}: 0x0-0x4 (4)
0x0|ff fb 40 c0                                    |..@.            |  sync: 2047 (valid) 0x0-0x1.3 (1.3)
0x0|ff fb 40 c0                                    |..@.            |  mpeg_version: "1" (MPEG Version 1) 0x1.3-0x1.5 (0.2)
0x0|ff fb 40 c0                                    |..@.            |  layer: 3 (MPEG Layer 3) 0x1.5-0x1.7 (0.2)
0x0|ff fb 40 c0                                    |..@.            |  protection_absent: true (No CRC) 0x1.7-0x2 (0.1)
```

### Custom Display Options

Using custom display options:

```
$ fq '.frames[0] | d({depth: 1, line_bytes: 8, addrbase: 10})' file.mp3
   |00 01 02 03 04 05 06 07|01234567|.frames[0]{}: frame (mp3_frame)
  0|ff fb 40 c0 00 00 00 00|..@.....|  header{}:
  8|00 00 00 00 00 00 00 00|........|  side_info{}:
 16|49 6e 66 6f 00 00 00 0f|Info....|  tag{}: (mp3_frame_xing)
 24|00 00 00 02 00 00 02 57|.......W|  audio_data: raw bits
```

### Deep Array Display (`dd`)

Using the `dd` command to fully expand arrays:

```
$ fq '.frames[0].tag.toc | dd' file.mp3
     |00 01 02 03 04 05 06 07 08 09 0a 0b 0c 0d 0e 0f|0123456789abcdef|.frames[0].tag.toc[0:100]:
0x050|      00                                       |  .             |  [0]: 0
0x050|         a6                                    |   .            |  [1]: 166
0x050|            a6                                 |    .           |  [2]: 166
...
0x0a0|               ff                              |     .          |  [83]: 255
0x0a0|                  ff                           |      .         |  [84]: 255
```

Sources: [doc/display_decode_value_d.svg](), [doc/display_decode_value.svg](), [doc/display_decode_value_dv.svg](), [doc/display_decode_value_dv2.svg]()

## Advanced Usage

### Hexdump of Raw Binary Data

For viewing raw binary data without decoding:

```
$ fq -d bytes '. | d' file.bin
```

### Using grep with Display Commands

Combining search with formatted display:

```
$ fq 'grep_by(.type == "elst") | d' file.mp4
```

### Controlling JSON Output Display

For JSON data, the display commands show the structured output:

```
$ fq -n '"hello" | d'
"hello"
```

Sources: [pkg/interp/testdata/display.fqtest:1-73](), [doc/display_json.svg]()

## Custom Display in Interactive Mode

In interactive mode, you can save display preferences:

```
$ fq -i -d mp3 . file.mp3
mp3> display({depth: 1, line_bytes: 8})
```

This will set the display options for all subsequent outputs in the current session.

Sources: [pkg/interp/testdata/display.fqtest:31-48]()

The display and formatting system in `fq` provides flexible ways to visualize binary data, allowing users to customize the presentation to suit their needs. By combining different display commands with options, you can control both the scope and format of the output.

---

# Page: Development and Extension

# Development and Extension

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
- [fq.go](fq.go)
- [pkg/bitio/readwrite64_test.go](pkg/bitio/readwrite64_test.go)
- [pkg/interp/testdata/help.fqtest](pkg/interp/testdata/help.fqtest)

</details>



This page provides information for developers who want to extend or contribute to the fq tool. It covers setting up a development environment, understanding the architecture, adding new format decoders, building and testing, and the CI/CD pipeline.

For information about using fq as an end user, see [Using fq](#4).

## Setting Up the Development Environment

To develop for fq, you'll need:

- Go 1.22 or later
- `make` for using the Makefile
- For testing the CLI, `expect` is needed

To set up your development environment:

```sh
# Clone the repository
git clone https://github.com/wader/fq.git
cd fq

# Install dependencies
go mod download
```

You can build and run fq directly using Go:

```sh
# Build and run
go run .

# Build and run with arguments
go run . -d mp3 . file.mp3

# Just build
go build -o fq .
```

Sources: [README.md:245-272](), [Makefile:1-14]()

## Project Architecture Overview

### Core Architecture Diagram

```mermaid
graph TD
    User["User"] -->|"uses"| CLI["Command Line Interface"]
    CLI -->|"interprets"| QueryLanguage["JQ-like Query Language"]
    CLI -->|"processes"| BinaryData["Binary Data Files"]
    
    QueryLanguage -->|"executed by"| Interpreter["Interpreter"]
    BinaryData -->|"decoded by"| DecodingSystem["Decoding System"]
    
    DecodingSystem -->|"supports"| FormatRegistry["Format Registry"]
    FormatRegistry -->|"registers"| FormatDecoders["Format Decoders"]
    
    Interpreter -->|"uses"| DecodingSystem
    Interpreter -->|"evaluates"| JQFunctions["JQ Functions"]
```

The architecture of fq consists of several key components:

1. **Command Line Interface (CLI)**: The entry point for users to interact with fq
2. **Query Language**: A JQ-compatible language for querying binary data
3. **Interpreter**: Executes queries against decoded binary data
4. **Decoding System**: Transforms binary data into structured representations
5. **Format Registry**: Manages the available format decoders
6. **Format Decoders**: Format-specific modules for decoding binary data

Sources: [fq.go:1-14](), [format/format.go:1-39](), [README.md:13-25]()

### Format Registry and Groups

```mermaid
graph TD
    Registry["Registry"] -->|"contains"| Groups["Groups"]
    Groups -->|"contains"| Formats["Formats"]
    Formats -->|"has"| DecoderFunction["Decoder Function"]
    Formats -->|"has"| Description["Description"]
    Formats -->|"has"| Dependencies["Dependencies"]
    
    DecoderFunction -->|"uses"| decode.D["decode.D"]
```

The Format Registry organizes decoders into groups. In the code, groups are defined in `format/format.go` as `decode.Group` variables:

```go
var (
    Image          = &decode.Group{Name: "image"}
    INET_Packet    = &decode.Group{Name: "inet_packet", DefaultInArg: INET_Packet_In{}}
    IP_Packet      = &decode.Group{Name: "ip_packet", DefaultInArg: INET_Packet_In{}}
    Link_Frame     = &decode.Group{Name: "link_frame", DefaultInArg: Link_Frame_In{}}
    MP3_Frame_Tags = &decode.Group{Name: "mp3_frame_tags"}
    Probe          = &decode.Group{Name: "probe", DefaultInArg: Probe_In{}}
    // ...and many more format groups
)
```

Sources: [format/format.go:46-191](), [format/all/all.go:1-71]()

## Adding New Format Decoders

### Process Overview

```mermaid
graph TD
    Start["Start"] --> CreateDir["Create directory format/<name>"]
    CreateDir --> CopyTemplate["Copy similar decoder"]
    CopyTemplate --> UpdateRegister["Update format/format.go"]
    UpdateRegister --> AddImport["Add import to format/all/all.go"]
    AddImport --> ImplementDecoder["Implement Decoder"]
    ImplementDecoder --> AddTests["Add Tests"]
    AddTests --> Documentation["Add Documentation"]
    Documentation --> MakeTest["Run 'make test'"]
    MakeTest --> Done["Done"]
```

The process for adding a new format decoder involves:

1. Create a directory for your format: `format/<name>`
2. Copy a similar decoder (e.g., `format/bson/bson.go`) to `format/<name>/<name>.go`
3. Update the register struct in `format/format.go`
4. Add an import to `format/all/all.go` 
5. Implement the decoder
6. Add tests
7. Add documentation

Sources: [doc/dev.md:1-34](), [README.md:276-277]()

### Decoder Implementation Flow

```mermaid
graph TD
    Start["Start"] --> CreateDecoder["Create decoder function"]
    CreateDecoder --> ReadMagic["Read magic bytes/signature"]
    ReadMagic --> ValidateFormat["Validate format"]
    ValidateFormat --> DecodeStructure["Decode structure"]
    DecodeStructure --> DecodeFields["Decode fields"]
    DecodeFields --> MapSymbolicValues["Map values to symbols"]
    MapSymbolicValues --> NestedFormats["Handle nested formats"]
    NestedFormats --> End["End"]
```

When implementing a decoder, you'll typically:
1. Create a decoder function that takes a `*decode.D` parameter
2. Read and validate magic bytes or signatures
3. Decode the structure of the format
4. Map numeric values to symbolic names
5. Handle nested formats when necessary

Sources: [doc/dev.md:55-91](), [format/matroska/matroska.go:123-198]()

### Value and Type Relationship

```mermaid
graph TD
    D["decode.D"] -->|"creates"| Value["decode.Value"]
    Value -->|"if struct or array"| Compound["decode.Compound"]
    Value -->|"if scalar value"| Scalar["scalar.S"]
    Compound -->|"contains array of"| Value
```

The decoder produces a tree structure of `decode.Value` objects, which can contain:
- Scalar values (`scalar.S`) for simple types like integers, strings, etc.
- Compound values (`decode.Compound`) for structures and arrays

Sources: [doc/dev.md:156-195]()

### Format Registration

```mermaid
graph TD
    RegisterFormat["interp.RegisterFormat"] -->|"registers"| Format["decode.Format"]
    Format -->|"has"| Groups["decode.Group[]"]
    Format -->|"has"| DecodeFn["func(*decode.D)"]
    Format -->|"has"| Dependencies["decode.Dependency[]"]
    
    Dependencies -->|"references"| OtherGroups["Other decode.Group"]
    
    RegisterFS["interp.RegisterFS"] -->|"registers"| Documentation["Format Documentation"]
```

To register a format, use the `interp.RegisterFormat` function in an `init()` function:

```go
func init() {
    interp.RegisterFormat(
        format.Matroska,
        &decode.Format{
            Description: "Matroska file",
            Groups:      []*decode.Group{format.Probe},
            DecodeFn:    matroskaDecode,
            DefaultInArg: format.Matroska_In{
                DecodeSamples: true,
            },
            Dependencies: []decode.Dependency{
                {Groups: []*decode.Group{format.AAC_Frame}, Out: &aacFrameGroup},
                // ...additional dependencies...
            },
        })
    interp.RegisterFS(matroskaFS)
}
```

Sources: [format/matroska/matroska.go:54-87]()

### Decoder API Overview

The Decoder API is centered around the `*decode.D` type, which provides methods for reading and adding fields to the decoded structure.

Field method naming convention:
```
<Field>?(<reader<length>?>|<type>Fn>)(...[, scalar.Mapper...]) <type>
```

For example:
```go
// Read 4 byte UTF8 string and add it as "magic", return a string
d.FieldUTF8("magic", 4)

// Create a new struct and add it as "headers", returns a *decode.D
d.FieldStruct("headers", func(d *decode.D) {
    // Read 8 bit unsigned integer, map it and add it as "type", returns a uint64
    d.FieldU8("type", scalar.UintMapSymStr{
        1: "start",
        // ...
    })
})
```

The key types used by decoders are:

| Type | Purpose |
|------|---------|
| `*decode.D` | Main decoder context for reading data and building structures |
| `*decode.Value` | Represents a decoded value in the tree |
| `*decode.Compound` | Represents a struct or array of values |
| `scalar.S` | Represents a scalar value (int, string, etc.) |

Sources: [doc/dev.md:56-157]()

### Tips for Decoder Implementation

- Focus on producing a user-friendly tree structure
- Use the same names, symbols, and constant number bases as in the format specification
- Decode only ranges you know what they are
- Break complex structures into smaller, more manageable components
- Map numeric values to symbolic names where appropriate
- Validate and assert format invariants

Sources: [doc/dev.md:13-34]()

## Building and Testing

### Build and Test Process

```mermaid
graph TD
    Start["Start"] --> Build["Build fq"]
    Build --> Test["Run tests"]
    Test --> Lint["Lint code"]
    Lint --> Document["Generate documentation"]
    Document --> Release["Create release"]
    
    Test -->|"if failed"| FixIssues["Fix issues"]
    FixIssues --> Test
    
    Release -->|"push tag"| DeployBinaries["Deploy binaries"]
```

The build and test process is managed through the Makefile. Common commands include:

```sh
# Run all tests and build binary
make test fq

# Run all tests
make test

# Run all Go tests
go test ./...

# Run tests for a specific format
go test -run TestFormats/mp4 ./format/

# Update expected outputs for tests
go test ./pkg/interp ./format -update

# Lint source code
make lint

# Generate documentation
make doc
```

Sources: [Makefile:1-36](), [doc/dev.md:203-257]()

## CI/CD Pipeline

```mermaid
graph TD
    Push["Push to GitHub"] --> CI["GitHub Actions CI"]
    CI --> Lint["golangci-lint"]
    CI --> TestMatrix["Test Matrix"]
    TestMatrix --> TestLinux["Test Linux"]
    TestMatrix --> TestMacOS["Test macOS"]
    TestMatrix --> TestWindows["Test Windows"]
    TestLinux --> TestAMD64["Test amd64"]
    TestLinux --> Test386["Test 386"]
    
    Tag["Git Tag v*"] --> Release["GitHub Actions Release"]
    Release --> GoReleaser["GoReleaser"]
    GoReleaser --> BuildBinaries["Build Binaries"]
    GoReleaser --> CreateRelease["Create GitHub Release"]
    GoReleaser --> UpdateHomebrew["Update Homebrew Tap"]
```

fq uses GitHub Actions for continuous integration and delivery:

1. **CI Workflow**: Triggered on pushes to the master branch and pull requests
   - Runs linting using golangci-lint
   - Runs tests on multiple platforms (Linux, macOS, Windows) and architectures (amd64, 386)

2. **Release Workflow**: Triggered on tags with the format `v*`
   - Uses goreleaser to create platform-specific binaries
   - Creates a GitHub release
   - Updates the Homebrew tap

### Release Process

To create a new release:

```sh
make release VERSION=1.2.3
```

This command guides you through the release process, including updating version numbers, tagging repositories, and creating release notes.

Sources: [.github/workflows/ci.yml:1-61](), [.github/workflows/release.yml:1-26](), [.goreleaser.yml:1-68](), [Makefile:96-125]()

## Debugging and Development Tips

### Development Tips

- Use verbose mode during development: `go run . -d <format> dv file`
- For nested formats, extract the bits first:
  ```sh
  fq '.tracks[0].samples[1234] | tobytes' file.mp4 > aac_frame_1234
  fq -d aac_frame dv aac_frame_1234
  ```
- Use tools like `watchexec` or `modd` for more comfortable development

### Debugging Options

- Split debug and normal output: `LOGFILE=/tmp/log go run . ... 2>>/tmp/log`
- Debug gojq execution: `GOJQ_DEBUG=1 go run -tags debug . ...`
- Profile memory and CPU usage:
  ```sh
  make memprof ARGS=". file"
  make cpuprof ARGS=". test.mp3"
  ```

Sources: [doc/dev.md:202-278](), [doc/TODO.md:1-18]()

---

# Page: Adding New Format Decoders

# Adding New Format Decoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/formats.md](doc/formats.md)
- [doc/formats.svg](doc/formats.svg)
- [doc/formats_diagram.jq](doc/formats_diagram.jq)
- [format/all/all.fqtest](format/all/all.fqtest)
- [format/all/all.go](format/all/all.go)
- [format/bzip2/bzip2.go](format/bzip2/bzip2.go)
- [format/flac/flac.go](format/flac/flac.go)
- [format/flac/flac_frame.go](format/flac/flac_frame.go)
- [format/format.go](format/format.go)
- [format/gif/gif.go](format/gif/gif.go)
- [format/gzip/gzip.go](format/gzip/gzip.go)
- [format/id3/id3v2.go](format/id3/id3v2.go)
- [format/id3/testdata/txxx-wxxx](format/id3/testdata/txxx-wxxx)
- [format/id3/testdata/txxx-wxxx.fqtest](format/id3/testdata/txxx-wxxx.fqtest)
- [format/mpeg/avc_nalu.go](format/mpeg/avc_nalu.go)
- [format/mpeg/hevc_nalu.go](format/mpeg/hevc_nalu.go)
- [format/mpeg/mp3_frame.go](format/mpeg/mp3_frame.go)
- [format/ogg/ogg_page.go](format/ogg/ogg_page.go)
- [format/png/png.go](format/png/png.go)
- [pkg/decode/decode.go](pkg/decode/decode.go)

</details>



This guide explains how to extend fq by implementing support for new binary formats. Format decoders are the components that parse, interpret, and provide structure to binary data formats, enabling fq to decode and display them in a meaningful way. For information about building and testing fq, see [Building and Testing](#5.2).

## Overview of Format Decoders

Format decoders in fq are responsible for converting raw binary data into structured, queryable representations. Each decoder implements parsing logic for a specific file format (like MP3, PNG, or ZIP), allowing fq to understand the internal structure of these formats.

```mermaid
graph TD
    User["User"] -->|"uses"| CLI["Command Line Interface"]
    CLI -->|"processes"| BinaryFile["Binary File"]
    CLI -->|"executes"| Query["JQ Query"]
    
    BinaryFile -->|"decoded by"| FormatDecoder["Format Decoder"]
    FormatDecoder -->|"produces"| DecodedValue["Decoded Value Tree"]
    
    Query -->|"runs on"| DecodedValue
    DecodedValue -->|"displayed as"| Output["Output (JSON, Tree View)"]
    
    FormatDecoder -->|"registered in"| FormatRegistry["Format Registry"]
    FormatRegistry -->|"manages"| AllFormats["All Available Formats"]
```

Sources:
- [README.md:1-15]()
- [pkg/decode/decode.go:41-47]()

## Format Decoder Architecture

Format decoders in fq are built on a bit-precise decoding framework that provides granular control over binary data. This architecture enables handling complex format structures with nested elements and bit-level fields.

```mermaid
graph TD
    subgraph "Format Registry System"
        RegisterFormat["interp.RegisterFormat()"] -->|"registers"| Format["decode.Format struct"]
        Format -->|"contains"| Description["Description"]
        Format -->|"contains"| DecodeFn["DecodeFn function"]
        Format -->|"contains"| Dependencies["Dependencies"]
        Format -->|"associated with"| FormatGroup["format.Group (e.g., format.PNG)"]
    end
    
    subgraph "Decoding Process"
        DecodeFn -->|"receives"| Decoder["decode.D instance"]
        Decoder -->|"uses"| BitIO["Bit-level IO"]
        BitIO -->|"reads"| BinaryData["Binary Data"]
        Decoder -->|"builds"| ValueTree["Structured Value Tree"]
    end
    
    subgraph "Format Dependencies"
        Format -->|"may depend on"| OtherFormats["Other Format Decoders"]
        Dependencies -->|"specifies"| OtherFormats
    end
```

Sources:
- [pkg/decode/decode.go:177-220]()
- [format/format.go:39-56]()

## Creating a New Format Decoder

Adding a new format decoder to fq involves several steps, from creating the package to implementing the decode function and registering the format.

### Step 1: Create a New Package

Create a new package under the `format/` directory that will contain your format decoder:

```mermaid
graph LR
    format["format/ directory"] -->|"contains"| all["all/ package"]
    format -->|"contains"| png["png/ package"]
    format -->|"contains"| mp3["mp3/ package"]
    format -->|"contains"| newformat["yourformat/ package"]
    
    newformat -->|"contains"| mainfile["yourformat.go"]
    newformat -->|"may contain"| additionalfiles["additional files"]
```

Sources:
- [format/all/all.go:1-71]()

### Step 2: Define Format Group Constants

Format groups are defined in `format/format.go`. If your format requires a new group, add it to this file:

```go
var YourFormat = &decode.Group{Name: "yourformat"}
```

If your format requires input parameters, define an input struct:

```go
type YourFormat_In struct {
    Parameter1 int `doc:"Description of parameter 1"`
    Parameter2 bool `doc:"Description of parameter 2"`
}
```

Sources:
- [format/format.go:47-190]()
- [format/format.go:195-411]()

### Step 3: Implement the Decoder

Create your main decoder file (`yourformat.go`) with:

1. An `init()` function that registers the format
2. A decode function that implements the parsing logic

Here's the basic structure:

```go
package yourformat

import (
    "github.com/wader/fq/format"
    "github.com/wader/fq/pkg/decode"
    "github.com/wader/fq/pkg/interp"
)

func init() {
    interp.RegisterFormat(
        format.YourFormat,
        &decode.Format{
            Description: "Description of your format",
            Groups: []*decode.Group{format.Probe}, // Optional
            DecodeFn: yourFormatDecode,
            DefaultInArg: format.YourFormat_In{    // Optional
                // Default values for parameters
            },
            Dependencies: []decode.Dependency{     // Optional
                // Dependencies on other formats
            },
        })
}

func yourFormatDecode(d *decode.D) any {
    // Implementation of your decode function
    return nil // or return any additional data 
}
```

Sources:
- [format/flac/flac_frame.go:1-28]()
- [format/gzip/gzip.go:1-34]()

### Step 4: Add to All Formats

Add your package to `format/all/all.go` to include it in the build:

```go
import (
    // ...
    _ "github.com/wader/fq/format/yourformat"
    // ...
)
```

Sources:
- [format/all/all.go:1-71]()

## Implementing the Decode Function

The decode function is the core of a format decoder. It uses the `decode.D` type to read bits and bytes from binary data and build a structured representation.

### The Decoder Interface

The `decode.D` type provides methods for:

- Reading bits and bytes (`U8`, `U16`, `Bits`, etc.)
- Navigating the data (`Pos`, `SeekRel`, `End`, etc.)
- Creating structured data (`FieldStruct`, `FieldArray`, etc.)
- Validating data (`Errorf`, `Fatalf`, etc.)

```mermaid
graph TD
    DecodeFn["yourFormatDecode function"] -->|"receives"| DecoderD["decode.D pointer"]
    
    subgraph "decode.D Methods"
        Reading["Reading Methods"] 
        Reading -->|"includes"| U8["U8() - Read 8 bits"]
        Reading -->|"includes"| U16["U16() - Read 16 bits"]
        Reading -->|"includes"| Bits["Bits() - Read n bits"]
        
        Structure["Structure Methods"]
        Structure -->|"includes"| FieldStruct["FieldStruct() - Create struct field"]
        Structure -->|"includes"| FieldArray["FieldArray() - Create array field"]
        Structure -->|"includes"| Field["Field*() methods"]
        
        Navigation["Navigation Methods"]
        Navigation -->|"includes"| Pos["Pos() - Current position"]
        Navigation -->|"includes"| SeekRel["SeekRel() - Seek relative"]
        Navigation -->|"includes"| End["End() - Check if at end"]
        
        Validation["Validation Methods"]
        Validation -->|"includes"| Errorf["Errorf() - Format error"]
        Validation -->|"includes"| Fatalf["Fatalf() - Fatal error"]
    end
    
    DecoderD -->|"uses"| Reading
    DecoderD -->|"uses"| Structure
    DecoderD -->|"uses"| Navigation
    DecoderD -->|"uses"| Validation
    
    DecoderD -->|"builds"| ValueTree["Value Tree"]
```

Sources:
- [pkg/decode/decode.go:177-1126]()

### Basic Decoding Pattern

A typical decode function follows this pattern:

1. Set up any necessary state (e.g., endianness)
2. Read and validate magic values or headers
3. Decode structures, fields, and arrays
4. Handle any nested formats
5. Return any auxiliary data

Example:

```go
func yourFormatDecode(d *decode.D) any {
    // Set endianness if needed
    d.Endian = decode.LittleEndian
    
    // Check magic/signature
    d.FieldUTF8("signature", 4, d.StrAssert("ABCD"))
    
    // Decode header
    d.FieldStruct("header", func(d *decode.D) {
        d.FieldU32("version")
        d.FieldU16("flags")
        // ...
    })
    
    // Decode content
    d.FieldArray("blocks", func(d *decode.D) {
        for d.NotEnd() {
            d.FieldStruct("block", func(d *decode.D) {
                blockType := d.FieldU8("type")
                blockSize := d.FieldU32("size")
                
                // Read block data
                d.FieldRawLen("data", int64(blockSize)*8)
            })
        }
    })
    
    return nil
}
```

Sources:
- [format/png/png.go:81-159]()
- [format/gzip/gzip.go:63-130]()

### Using Format Dependencies

If your format contains embedded formats or needs to use another decoder:

```go
func init() {
    interp.RegisterFormat(
        format.YourFormat,
        &decode.Format{
            // ...
            Dependencies: []decode.Dependency{
                {Groups: []*decode.Group{format.SomeOtherFormat}, Out: &someOtherFormatGroup},
            },
        })
}

func yourFormatDecode(d *decode.D) any {
    // ...
    
    // Decode embedded format
    d.FieldFormat("embedded_data", &someOtherFormatGroup, nil)
    
    // ...
}
```

Sources:
- [format/flac/flac.go:18-34]()
- [format/gzip/gzip.go:20-33]()

## Best Practices for Format Decoders

### 1. Handle Format Variations

Many formats have variants or optional components. Design your decoder to handle these gracefully:

```go
// Handle different format versions
version := d.FieldU8("version")
if version == 1 {
    // Handle version 1 specifics
} else if version == 2 {
    // Handle version 2 specifics
} else {
    d.Errorf("unsupported version: %d", version)
}
```

### 2. Provide Informative Error Messages

Use `d.Errorf()` for recoverable errors and `d.Fatalf()` for unrecoverable errors:

```go
if checksum != calculatedChecksum {
    d.Errorf("invalid checksum, expected 0x%x, got 0x%x", 
             calculatedChecksum, checksum)
}
```

Sources:
- [pkg/decode/decode.go:372-381]()

### 3. Use Format Options

For flexible decoders, use input arguments to customize behavior:

```go
func yourFormatDecode(d *decode.D) any {
    var options format.YourFormat_In
    if d.ArgAs(&options) {
        // Use options to customize decoding
    }
    
    // ...
}
```

Sources:
- [format/flac/flac_frame.go:103-116]()

### 4. Document Your Format

Add documentation and references to help users understand the format:

```go
// https://example.com/format-specification.html
// TODO: Add support for feature X
func yourFormatDecode(d *decode.D) any {
    // ...
}
```

## Example: Simple Format Decoder

Here's a simple example of a format decoder for a hypothetical file format:

```go
package simpleformat

import (
    "github.com/wader/fq/format"
    "github.com/wader/fq/pkg/decode"
    "github.com/wader/fq/pkg/interp"
)

func init() {
    interp.RegisterFormat(
        format.SimpleFormat,
        &decode.Format{
            Description: "Simple demo format",
            DecodeFn:    simpleFormatDecode,
        })
}

func simpleFormatDecode(d *decode.D) any {
    d.FieldUTF8("magic", 4, d.StrAssert("SMPL"))
    
    version := d.FieldU8("version")
    recordCount := d.FieldU16("record_count")
    
    d.FieldArray("records", func(d *decode.D) {
        for i := uint64(0); i < recordCount; i++ {
            d.FieldStruct("record", func(d *decode.D) {
                d.FieldU8("id")
                
                // Version-specific field
                if version >= 2 {
                    d.FieldU8("flags")
                }
                
                dataSize := d.FieldU16("size")
                d.FieldUTF8("data", int(dataSize))
            })
        }
    })
    
    return nil
}
```

Sources:
- [format/gzip/gzip.go:63-130]()

## Example: Format with Dependencies

This example shows a format that contains embedded data in another format:

```go
package containerformat

import (
    "github.com/wader/fq/format"
    "github.com/wader/fq/pkg/decode"
    "github.com/wader/fq/pkg/interp"
)

var probeGroup decode.Group

func init() {
    interp.RegisterFormat(
        format.ContainerFormat,
        &decode.Format{
            Description: "Container format with embedded data",
            DecodeFn:    containerFormatDecode,
            Dependencies: []decode.Dependency{
                {Groups: []*decode.Group{format.Probe}, Out: &probeGroup},
            },
        })
}

func containerFormatDecode(d *decode.D) any {
    d.FieldUTF8("signature", 4, d.StrAssert("CONT"))
    
    d.FieldStruct("header", func(d *decode.D) {
        d.FieldU16("version")
        d.FieldU32("flags")
    })
    
    dataOffset := d.FieldU32("data_offset")
    dataSize := d.FieldU32("data_size")
    
    // Seek to data position and try to decode using probe
    d.SeekAbs(int64(dataOffset*8), func(d *decode.D) {
        dataBitBuf := d.BitBufRange(int64(dataOffset*8), int64(dataSize*8))
        dv, _, _ := d.TryFieldFormatBitBuf("data", dataBitBuf, &probeGroup, format.Probe_In{})
        if dv == nil {
            // If probe fails, just show as raw data
            d.FieldRawLen("data", int64(dataSize*8))
        }
    })
    
    return nil
}
```

Sources:
- [format/bzip2/bzip2.go:113-127]()
- [format/gzip/gzip.go:143-158]()

## Testing Your Format Decoder

Create test files in a `testdata` directory within your format package and add test cases that verify your decoder works correctly. Test files should include:

1. Valid examples of the format
2. Examples with different format versions or options
3. Edge cases that test error handling

You can use the `fqtest` framework to test your decoder:

```
$ fq -d yourformat 'field_path | expected_value' testfile
```

For more information about building and testing fq, see [Building and Testing](#5.2).

Sources:
- [format/id3/testdata/txxx-wxxx.fqtest:1-10]()

## Conclusion

Adding new format decoders to fq enables the tool to support more binary formats, making them accessible and queryable. The decoder framework provides powerful primitives for bit-level operations and structured data representation, allowing you to implement even complex formats with relative ease.

When implementing a new format decoder, remember to:

1. Follow the established patterns and best practices
2. Handle errors and variations gracefully
3. Document the format's structure and specifications
4. Add comprehensive tests

With these guidelines, you can contribute to expanding fq's capabilities and make more binary formats accessible to users.

---

# Page: Building and Testing

# Building and Testing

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
- [doc/TODO.md](doc/TODO.md)
- [doc/dev.md](doc/dev.md)
- [format/matroska/ebml/ebml.go](format/matroska/ebml/ebml.go)
- [format/matroska/matroska.go](format/matroska/matroska.go)
- [fq.go](fq.go)
- [pkg/bitio/readwrite64_test.go](pkg/bitio/readwrite64_test.go)
- [pkg/interp/testdata/help.fqtest](pkg/interp/testdata/help.fqtest)

</details>



This document provides comprehensive instructions for building fq from source code and running its test suite. It's targeted at developers who want to contribute to the project or build custom versions of fq.

For information about the CI/CD pipeline used by the project, see [CI/CD Pipeline](#5.3).

## Prerequisites

Before building or testing fq, ensure you have the following installed:

- **Go 1.24.2 or later** (required for building)
- **expect** package (required for CLI tests)
- **Graphviz** (optional, for documentation generation)
- **FFmpeg** (optional, for documentation generation)

fq is developed in Go and builds with `CGO_ENABLED=0` by default, which produces a statically linked binary.

Sources: [Dockerfile:1-9](), [Makefile:10](), [.github/workflows/ci.yml:16-18]()

## Build Process Overview

The diagram below illustrates the various build methods available for fq:

```mermaid
flowchart TD
    subgraph "Source Code"
        src["fq Go Source"]
    end

    subgraph "Build Methods"
        direction LR
        local["Local Build\nmake fq"]
        docker["Docker Build\ndocker build"]
        ci["CI Build\nGitHub Actions"]
    end

    subgraph "Artifacts"
        direction LR
        binary["Native Binary\n(fq executable)"]
        image["Docker Image\n(container with fq)"]
        releases["Release Artifacts\n(multiple platforms)"]
    end

    src --> local
    src --> docker
    src --> ci
    
    local --> binary
    docker --> image
    ci --> releases
```

Sources: [Makefile:9-10](), [Dockerfile:1-28](), [.github/workflows/release.yml:1-26]()

## Building from Source

### Basic Build

The simplest way to build fq is using the provided Makefile:

```sh
# Clone the repository
git clone https://github.com/wader/fq
cd fq

# Build the binary
make fq
```

This creates an executable named `fq` in the current directory. The build command uses the following flags:

```sh
CGO_ENABLED=0 go build -o fq -ldflags "-s -w" -trimpath .
```

Where `-trimpath` removes file system paths from the binary, and `-s -w` strip debugging information to reduce binary size.

Sources: [Makefile:9-10]()

### Build Options

You can customize the build by setting environment variables:

```sh
# Enable verbose Go build output
GO_BUILD_FLAGS="-v" make fq

# Set custom build flags
GO_BUILD_LDFLAGS="-X main.version=custom" make fq
```

Sources: [Makefile:1-2]()

### Docker Build

To build within a container, use the included Dockerfile:

```sh
# Build an image with fq
docker build -t fq .

# Run fq from the container
docker run --rm -ti fq
```

For development, a dev target is available:

```sh
# Build a development container
docker build --target dev -t fq-dev - < Dockerfile

# Run with the current directory mounted
docker run --rm -ti -v "$PWD:/$PWD" -w "$PWD" fq-dev
```

Sources: [Dockerfile:10-28]()

## Testing

fq has a comprehensive test suite that includes different types of tests. Run all tests with:

```sh
make test
```

This runs three test categories in sequence: Go tests, JQ tests, and CLI tests.

Sources: [Makefile:12-13]()

### Testing Architecture

The diagram below shows how the different test types are organized:

```mermaid
flowchart TD
    subgraph "Test Command"
        make_test["make test"]
    end

    subgraph "Test Types"
        testgo["make testgo\nGo Unit Tests"]
        testjq["make testjq\nJQ Functional Tests"]
        testcli["make testcli\nCLI Interface Tests"]
    end

    subgraph "Test Assets"
        go_test_files["*_test.go\nGo Test Files"]
        jq_test_files["*.jq.test\nJQ Test Files"]
        cli_test_scripts["test_repl.exp\ntest_cli_ctrlc.exp\ntest_cli_ctrld.exp"]
    end

    make_test --> testgo
    make_test --> testjq
    make_test --> testcli

    testgo --> go_test_files
    testjq --> jq_test_files
    testcli --> cli_test_scripts
```

Sources: [Makefile:12-31](), [pkg/cli/test_exp.sh]()

### Test Types in Detail

#### Go Tests

Standard Go unit tests verify individual components:

```sh
# Run all Go tests
make testgo

# Run Go tests with race detection
make testgo-race

# Run tests for a specific package
go test ./pkg/interp
```

Sources: [Makefile:15-21]()

#### JQ Tests

Tests written in JQ format verify behavior of JQ functions:

```sh
# Run all JQ tests
make testjq
```

JQ tests are identified by the `.jq.test` file extension and executed by fq itself.

Sources: [Makefile:23-26]()

#### CLI Tests

Tests that verify the command-line interface using expect scripts:

```sh
# Run all CLI tests
make testcli
```

These tests simulate user interaction with the fq command-line tool.

Sources: [Makefile:28-31]()

### Running Specific Tests

To run tests for a specific format:

```sh
# Test a specific format decoder
go test -run TestFormats/mp4 ./format/
```

### Updating Test Expectations

Some tests compare actual output against expected output. To update expectations:

```sh
# Update all test expectations
go test ./pkg/interp ./format -update

# Update expectations for a specific format
go test -run TestFormats/mp4 ./format/ -update
```

Sources: [doc/dev.md:241-245]()

### Code Coverage

To measure code coverage:

```sh
make cover
```

This generates an HTML report (`cover.out.html`) and prints a summary of coverage by file.

Sources: [Makefile:33-36]()

### Fuzzing

Fuzzing tests help find bugs by feeding random data to format decoders:

```sh
# Fuzz all formats
make fuzz

# Fuzz a specific format or group
make fuzz GROUP=mp4
```

Sources: [Makefile:92-94]()

## Continuous Integration

fq uses GitHub Actions for continuous integration. The CI pipeline runs on every push to master and on pull requests.

### CI Test Matrix

The CI pipeline tests across multiple platforms:

| OS | Architecture | CGO | Race Detection |
|----|--------------|-----|----------------|
| Ubuntu | amd64 | Enabled | Yes |
| Ubuntu | 386 | Disabled | No |
| macOS | amd64 | Disabled | No |
| Windows | amd64 | Disabled | No |

Race detection is only enabled for Linux amd64 as it requires CGO.

Sources: [.github/workflows/ci.yml:24-45]()

### CI Workflow

The CI workflow consists of two main jobs:

1. **Lint**: Checks code style and quality using golangci-lint
2. **Test**: Builds and tests fq across the platform matrix

```mermaid
flowchart TD
    subgraph "GitHub Events"
        push["Push to master"]
        pr["Pull Request"]
    end

    subgraph "CI Jobs"
        lint["Lint Job\ngolangci-lint v2.1.2"]
        test["Test Job\nGo 1.24.2"]
    end

    subgraph "Test Matrix"
        ubuntu_amd64["Ubuntu + amd64\nwith race detection"]
        ubuntu_386["Ubuntu + 386"]
        macos["macOS + amd64"]
        windows["Windows + amd64"]
    end

    push --> lint
    pr --> lint
    
    push --> test
    pr --> test
    
    test --> ubuntu_amd64
    test --> ubuntu_386
    test --> macos
    test --> windows
```

Sources: [.github/workflows/ci.yml:1-60]()

## Advanced Build Options

### Profiling

For performance profiling:

```sh
# Memory profiling
make memprof ARGS=". test.mp3"

# CPU profiling
make cpuprof ARGS=". test.mp3"
```

This builds fq with profiling tags, runs it with the specified arguments, and opens the results in a browser.

Sources: [Makefile:69-77]()

### Dependency Graph

To generate a dependency graph:

```sh
make depgraph.svg
```

Sources: [Makefile:66-67]()

## Release Process

### Automatic Releases

When a git tag in the format `vX.Y.Z` is pushed, GitHub Actions automatically:

1. Runs GoReleaser to build binaries for multiple platforms
2. Creates archives (.tar.gz for Linux, .zip for macOS/Windows)
3. Generates checksums
4. Updates the Homebrew tap repository

```mermaid
flowchart TD
    tag["Git Tag\n(vX.Y.Z)"]
    
    subgraph "GitHub Actions"
        release["Release Workflow"]
        goreleaser["GoReleaser"]
    end
    
    subgraph "Artifacts"
        binaries["Platform Binaries\nLinux/macOS/Windows\namd64/arm64"]
        archives["Archives\n(.tar.gz/.zip)"]
        checksums["Checksums"]
        homebrew["Homebrew Tap\nUpdate"]
    end
    
    tag --> release
    release --> goreleaser
    goreleaser --> binaries
    goreleaser --> archives
    goreleaser --> checksums
    goreleaser --> homebrew
```

Sources: [.goreleaser.yml:1-68](), [.github/workflows/release.yml:1-26]()

### Manual Release Preparation

To prepare a new release:

```sh
make release VERSION=x.y.z
```

This command provides guidance through the steps to tag and push a new release, including:

1. Updating version in source code 
2. Creating a git tag
3. Pushing to trigger the release workflow

Sources: [Makefile:96-125]()

## Troubleshooting

### Common Issues

- **Go Version**: Ensure you're using Go 1.24.2 or later
- **Test Failures**: Try `make clean` before rebuilding
- **Expect Missing**: CLI tests require the `expect` package (`sudo apt-get install expect` on Ubuntu)
- **Lint Errors**: Run `make lint` to check for code quality issues

For more details, see the error messages or consult the [developer documentation](doc/dev.md).

Sources: [doc/dev.md:202-231](), [.github/workflows/ci.yml:49-51]()

## Further Development Resources

For adding new format decoders or extending fq, see [Adding New Format Decoders](#5.1).

For understanding the CI/CD pipeline in more detail, see [CI/CD Pipeline](#5.3).

Sources: [doc/dev.md:1-58]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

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
- [doc/TODO.md](doc/TODO.md)
- [doc/dev.md](doc/dev.md)
- [format/matroska/ebml/ebml.go](format/matroska/ebml/ebml.go)
- [format/matroska/matroska.go](format/matroska/matroska.go)
- [fq.go](fq.go)
- [pkg/bitio/readwrite64_test.go](pkg/bitio/readwrite64_test.go)
- [pkg/interp/testdata/help.fqtest](pkg/interp/testdata/help.fqtest)

</details>



This document describes the Continuous Integration and Continuous Delivery pipeline for the fq project, covering the automated processes that ensure code quality, test reliability, and streamlined releases. For information on building fq locally for development, see [Building and Testing](#5.2).

## Overview

The fq project uses GitHub Actions to power its CI/CD pipeline, with three primary workflows:

1. CI Workflow - Triggered on pushes to master and pull requests
2. Release Workflow - Triggered when version tags are pushed
3. Bump Workflow - Scheduled to run daily for dependency updates

The pipeline is complemented by the project's Makefile, which provides standardized commands for local development that mirror those used in CI/CD.

**CI/CD Pipeline Diagram**

```mermaid
flowchart TD
    Developer["Developer"] -->|"pushes code"| GitHub["GitHub Repository"]
    GitHub -->|"triggers on\npush to master\nor PR"| CI["CI Workflow"]
    CI -->|"runs"| Lint["Code Linting"]
    CI -->|"runs"| Tests["Tests (multiple platforms)"]
    
    Developer -->|"runs\nmake release"| VersionUpdate["Version Update"]
    VersionUpdate -->|"creates and\npushes tag"| Tag["Git Tag v*.*.*"]
    
    Tag -->|"triggers"| Release["Release Workflow"]
    Release -->|"uses"| GoReleaser["GoReleaser"]
    GoReleaser -->|"creates"| Binaries["Platform Binaries"]
    GoReleaser -->|"updates"| Homebrew["Homebrew Tap"]
    GoReleaser -->|"creates"| GHRelease["GitHub Release"]
    
    Schedule["Daily Schedule"] -->|"triggers"| Bump["Bump Workflow"]
    Bump -->|"updates"| Dependencies["Dependencies"]
    Bump -->|"creates"| PRs["Pull Requests"]
    
    subgraph "Test Infrastructure"
    TestGo["Go Tests"]
    TestJQ["JQ Tests"]
    TestCLI["CLI Tests"]
    end
    
    Tests -->|"includes"| TestGo
    Tests -->|"includes"| TestJQ
    Tests -->|"includes"| TestCLI
```

Sources: [.github/workflows/ci.yml](), [.github/workflows/release.yml](), [.github/workflows/bump.yml](), [Makefile]()

## CI Workflow

The CI workflow is configured in [.github/workflows/ci.yml]() and runs automatically on:
- Pushes to the master branch
- Any pull request to the repository

**CI Workflow Details**

```mermaid
flowchart TD
    Trigger["Trigger:\n- Push to master\n- Pull request"] -->|"start"| CI["CI Workflow"]
    
    CI -->|"job"| Lint["lint job"]
    CI -->|"job"| Test["test job (matrix)"]
    
    Lint -->|"step"| SetupGo1["Setup Go"]
    SetupGo1 -->|"step"| Checkout1["Checkout code"]
    Checkout1 -->|"step"| RunLint["Run golangci-lint"]
    
    Test -->|"matrix include"| Platform1["ubuntu-latest\namd64 (race detection)"]
    Test -->|"matrix include"| Platform2["ubuntu-latest\n386 (32-bit)"]
    Test -->|"matrix include"| Platform3["macos-latest\namd64"]
    Test -->|"matrix include"| Platform4["windows-latest\namd64"]
    
    Platform1 -->|"step"| InstallExpect["Install expect"]
    InstallExpect -->|"step"| SetupGo2["Setup Go"]
    SetupGo2 -->|"step"| Checkout2["Checkout code"]
    Checkout2 -->|"step"| RunTest1["make test-race"]
    
    Platform2 -->|"step"| SetupGo3["Setup Go"]
    SetupGo3 -->|"step"| Checkout3["Checkout code"] 
    Checkout3 -->|"step"| RunTest2["make test"]
    
    Platform3 -->|"step"| SetupGo4["Setup Go"]
    SetupGo4 -->|"step"| Checkout4["Checkout code"]
    Checkout4 -->|"step"| RunTest3["make test"]
    
    Platform4 -->|"step"| SetupGo5["Setup Go"]
    SetupGo5 -->|"step"| Checkout5["Checkout code"]
    Checkout5 -->|"step"| RunTest4["make test"]
```

Sources: [.github/workflows/ci.yml]()

The CI workflow consists of two parallel jobs:

### Linting Job

1. Sets up the Go environment with the required version (defined in [.github/workflows/ci.yml:18]())
2. Checks out the code
3. Runs `golangci-lint` with the configured version to ensure code quality

### Testing Matrix Job

Tests fq on multiple platforms and architectures with the following matrix:

| Operating System | Architecture | CGO_ENABLED | Test Target  | Description |
|-----------------|--------------|-------------|--------------|-------------|
| ubuntu-latest   | amd64        | 1           | test-race    | Race detection enabled |
| ubuntu-latest   | 386 (32-bit) | 0           | test         | 32-bit build |
| macos-latest    | amd64        | 0           | test         | macOS build |
| windows-latest  | amd64        | 0           | test         | Windows build |

The `test` and `test-race` targets run three types of tests:
- `testgo` - Go unit tests
- `testjq` - JQ specification tests
- `testcli` - CLI tests using expect scripts

Sources: [.github/workflows/ci.yml:24-45](), [Makefile:12-31]()

## Release Workflow

The release workflow is triggered when a Git tag matching the pattern `v*` is pushed to the repository.

**Release Process Diagram**

```mermaid
flowchart TD
    Tag["Git Tag (v*)"] -->|"triggers"| ReleaseWorkflow["Release Workflow"]
    
    ReleaseWorkflow -->|"step"| SetupGo["Setup Go"]
    SetupGo -->|"step"| Checkout["Checkout code"]
    Checkout -->|"step"| GoReleaser["Run GoReleaser"]
    
    GoReleaser -->|"configured by"| GRConfig[".goreleaser.yml"]
    
    GRConfig -->|"defines"| Builds["Build Configuration"]
    GRConfig -->|"defines"| Archives["Archive Configuration"]
    GRConfig -->|"defines"| Homebrew["Homebrew Formula"]
    
    Builds -->|"multiple platforms"| BuildMatrix["Matrix:\n- linux/amd64\n- linux/arm64\n- darwin/amd64\n- darwin/arm64\n- windows/amd64\n- windows/arm64"]
    
    GoReleaser -->|"creates"| Binaries["Platform Binaries"]
    GoReleaser -->|"creates"| Checksums["Checksums"]
    GoReleaser -->|"creates"| GitHubRelease["GitHub Draft Release"]
    GoReleaser -->|"updates"| HomebrewTap["Homebrew Tap Repository"]
```

Sources: [.github/workflows/release.yml](), [.goreleaser.yml]()

The release process consists of:

1. Setting up the Go environment with the required version
2. Checking out the code with the tag
3. Running [GoReleaser](https://goreleaser.com/) to:
   - Build fq for multiple platforms and architectures
   - Create archives for each platform
   - Generate checksums for verification
   - Create a draft release on GitHub
   - Update the Homebrew tap with the new formula

The GoReleaser configuration in [.goreleaser.yml]() defines:
- Build targets for multiple platforms (Linux, macOS, Windows) and architectures (amd64, arm64)
- Archive naming convention and format
- Homebrew formula specifics
- Changelog generation rules

## Bump Workflow

The bump workflow automatically updates dependencies in the codebase and is configured in [.github/workflows/bump.yml]().

**Bump Workflow Diagram**

```mermaid
flowchart TD
    Schedule["Schedule:\nDaily at 16:00 UTC"] -->|"triggers"| BumpWorkflow["Bump Workflow"]
    Manual["Manual Trigger:\nworkflow_dispatch"] -->|"triggers"| BumpWorkflow
    
    BumpWorkflow -->|"step"| Checkout["Checkout code"]
    Checkout -->|"step"| RunBump["Run Bump action"]
    
    RunBump -->|"uses"| BumpConfig["Bumpfile Configuration"]
    BumpConfig -->|"defines"| TargetFiles["Target Files:\n- Dockerfile\n- Makefile\n- go.mod\n- CI/CD workflows"]
    
    RunBump -->|"creates"| PRs["Pull Requests for updates"]
    PRs -->|"when merged"| UpdatedDeps["Updated Dependencies"]
```

Sources: [.github/workflows/bump.yml](), [Bumpfile]()

The bump workflow:
1. Runs daily at 16:00 UTC and can also be triggered manually
2. Uses the [wader/bump](https://github.com/wader/bump) action to check for updates to:
   - Go version
   - golangci-lint version
   - Other dependencies defined in [Bumpfile]()
3. Creates pull requests with the updates when new versions are available

## Manual Release Process

The manual release process is initiated by a developer and leverages the automated release workflow.

**Manual Release Process**

```mermaid
flowchart TD
    Developer["Developer"] -->|"runs"| MakeRelease["make release VERSION=x.y.z"]
    
    MakeRelease -->|"executes"| UpdateVersion["Update version in fq.go"]
    UpdateVersion -->|"executes"| Commit["Commit changes"]
    Commit -->|"executes"| Push["Push to master"]
    Push -->|"executes"| CreateTag["Create tag v{VERSION}"]
    CreateTag -->|"executes"| PushTag["Push tag"]
    
    PushTag -->|"triggers"| ReleaseWorkflow["Release Workflow"]
    ReleaseWorkflow -->|"creates"| Draft["GitHub Draft Release"]
    
    Developer -->|"edits"| Draft
    Draft -->|"becomes"| Release["Published Release"]
```

Sources: [Makefile:96-125]()

The `make release VERSION=x.y.z` command outlined in [Makefile:96-125]() performs these steps:
1. Updates the version in [fq.go]()
2. Commits the change
3. Pushes to the master branch
4. Creates a tag for the version
5. Pushes the tag to the repository
6. Creates additional tags for dependencies if needed

When the tag is pushed, it triggers the release workflow automatically.

## Docker Build Process

The Docker build process is defined in [Dockerfile]() and provides a containerized environment for running fq.

**Docker Build Process**

```mermaid
flowchart TD
    Dockerfile["Dockerfile"] -->|"defines"| BaseStage["base stage"]
    Dockerfile -->|"defines"| BuilderStage["builder stage"]
    Dockerfile -->|"defines"| FinalStage["final stage"]
    
    BaseStage -->|"uses"| GolangImage["golang:{version}-bookworm"]
    BaseStage -->|"installs"| Expect["expect tool"]
    
    BuilderStage -->|"extends"| BaseStage
    BuilderStage -->|"copies"| SourceCode["Source Code"]
    BuilderStage -->|"runs"| MakeTest["make test"]
    BuilderStage -->|"runs"| MakeFQ["make fq"]
    BuilderStage -->|"produces"| FQBinary["fq binary"]
    
    FinalStage -->|"starts from"| Scratch["scratch (empty image)"]
    FinalStage -->|"copies"| FQBinary
    FinalStage -->|"sets"| Entrypoint["ENTRYPOINT ['/fq']"]
    
    FinalStage -->|"results in"| FinalImage["Final Docker Image"]
```

Sources: [Dockerfile]()

The Docker build uses a multi-stage approach:
1. Base stage:
   - Uses the official Golang Docker image
   - Installs the `expect` tool required for CLI tests
2. Builder stage:
   - Copies source code into the image
   - Runs tests and builds the fq binary
3. Final stage:
   - Creates a minimal image starting from scratch
   - Includes only the fq binary
   - Sets the entrypoint to the fq command

## Testing Infrastructure

The CI/CD pipeline uses a comprehensive testing strategy with three main components:

**Testing Infrastructure**

```mermaid
flowchart TD
    MakeTest["make test"] -->|"runs"| TestGo["testgo: Go unit tests"]
    MakeTest -->|"runs"| TestJQ["testjq: JQ specification tests"]
    MakeTest -->|"runs"| TestCLI["testcli: CLI interactive tests"]
    
    TestGo -->|"uses"| GoPkgs["Go test packages"]
    TestGo -->|"handles"| Coverage["Coverage reporting"]
    
    TestJQ -->|"uses"| JQTestFiles["*.jq.test files"]
    TestJQ -->|"validates"| JQFunctionality["JQ functionality"]
    
    TestCLI -->|"uses"| ExpectScripts["expect scripts"]
    TestCLI -->|"test"| InteractiveFeatures["Interactive REPL features"]
    TestCLI -->|"test"| KeyboardInterrupts["Keyboard interrupts"]
```

Sources: [Makefile:12-31](), [pkg/cli/test_exp.sh]()

The testing infrastructure consists of:

1. Go unit tests (`testgo`):
   - Runs tests for all Go packages with test files
   - Can run with race detection enabled via `testgo-race`
   - Supports code coverage reporting

2. JQ specification tests (`testjq`):
   - Uses `.jq.test` files to test JQ functionality
   - Ensures fq's JQ implementation behaves correctly

3. CLI tests (`testcli`):
   - Uses expect scripts to test interactive features
   - Tests keyboard interrupt handling (Ctrl+C)
   - Tests graceful termination (Ctrl+D)

## Conclusion

The fq project's CI/CD pipeline provides:

1. Automated quality assurance through linting and testing across multiple platforms
2. Streamlined release process with automated binary building and distribution
3. Continuous dependency updates to keep the project up-to-date
4. Containerization support for consistent deployment

This infrastructure allows for rapid, reliable development while maintaining high quality standards.