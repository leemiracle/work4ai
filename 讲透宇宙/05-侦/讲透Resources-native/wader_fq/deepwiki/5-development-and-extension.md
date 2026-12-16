<!-- source: DeepWiki mcp.deepwiki.com · repo wader/fq · page 5 Development and Extension · fetched 2026-11-16 -->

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

