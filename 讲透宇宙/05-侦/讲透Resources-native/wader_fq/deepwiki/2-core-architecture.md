<!-- source: DeepWiki mcp.deepwiki.com · repo wader/fq · page 2 Core Architecture · fetched 2026-11-16 -->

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

