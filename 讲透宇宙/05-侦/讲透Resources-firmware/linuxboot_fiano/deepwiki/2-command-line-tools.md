<!-- source: DeepWiki mcp.deepwiki.com · repo linuxboot/fiano · page 2 Command-Line Tools · fetched 2026-11-16 -->

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [fiano-logo.svg](fiano-logo.svg)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)
- [scripts/pre-commit](scripts/pre-commit)

</details>



## Purpose and Scope

This page provides an overview of the command-line utilities provided by the fiano project. These tools form the primary user interface for firmware analysis and manipulation operations. Each tool is designed for a specific firmware format or operation: `utk` for UEFI firmware, `fmap` for flash map metadata, `cbfs` for Coreboot firmware, and `glzma` for compression operations.

For detailed documentation of individual tools:
- **utk** (UEFI Tool Kit): See [utk - UEFI Tool Kit](#2.1)
- **fmap** (Flash Map Parser): See [fmap - Flash Map Parser](#2.2)
- **cbfs** (Coreboot Tool): See [cbfs - Coreboot Tool](#2.3)
- **Other tools** (glzma, etc.): See [Other Tools](#2.4)

For information about the visitor pattern framework that powers these tools, see [Visitor Pattern Framework](#4).

## Command-Line Tool Suite

The fiano repository provides four primary command-line tools, each installed as a standalone executable:

| Tool | Primary Purpose | Input Types | Output Formats |
|------|----------------|-------------|----------------|
| `utk` | UEFI firmware manipulation | `.rom` files, directories | Modified ROM, JSON, tables, extracted files |
| `fmap` | Flash map analysis | Flash images with fmap metadata | JSON, checksums, extracted regions |
| `cbfs` | Coreboot filesystem operations | CBFS images | (Tool-specific operations) |
| `glzma` | LZMA compression/decompression | Any file | Compressed/decompressed data |

Sources: [README.md:19-96](), [cmds/utk/utk.go:1-115](), [cmds/fmap/fmap.go:1-373](), [cmds/glzma/glzma.go:1-73]()

## Tool Architecture

### Command Execution Flow

```mermaid
graph TD
    User["User invokes CLI<br/>e.g., 'utk rom.bin table'"]
    ParseArgs["Argument Parser<br/>flag.Parse()"]
    LoadImage["Image Loader<br/>os.ReadFile() or ParseDir"]
    ParseFW["Firmware Parser<br/>uefi.Parse()"]
    CLIParser["CLI Visitor Parser<br/>visitors.ParseCLI()"]
    VisitorReg["Visitor Registry<br/>visitorRegistry map"]
    CreateVis["Visitor Factory<br/>createVisitor()"]
    Execute["Visitor Executor<br/>visitors.ExecuteCLI()"]
    VisitorRun["Visitor.Run()<br/>for each visitor"]
    Result["Output<br/>stdout, modified file, or error"]
    
    User --> ParseArgs
    ParseArgs --> LoadImage
    LoadImage --> ParseFW
    ParseArgs --> CLIParser
    CLIParser --> VisitorReg
    VisitorReg --> CreateVis
    CreateVis --> Execute
    ParseFW --> Execute
    Execute --> VisitorRun
    VisitorRun --> Result
```

Sources: [pkg/utk/utk.go:16-59](), [pkg/visitors/cli.go:44-76](), [cmds/utk/utk.go:59-114]()

### Visitor Registration Mechanism

Each command-line operation is implemented as a visitor that registers itself with the CLI system at initialization time. This architecture enables modular, composable operations.

```mermaid
graph LR
    InitFunc["Visitor init() function<br/>e.g., visitors/table.go"]
    RegCall["RegisterCLI() call<br/>name, help, numArgs, factory"]
    Registry["visitorRegistry map<br/>map[string]visitorEntry"]
    Entry["visitorEntry struct<br/>{numArgs, help, createVisitor}"]
    ParseCLI["ParseCLI() function<br/>reads args, creates visitors"]
    Factory["createVisitor function<br/>returns uefi.Visitor"]
    VisitorInst["Visitor Instance<br/>e.g., &Table{W: os.Stdout}"]
    
    InitFunc --> RegCall
    RegCall --> Registry
    Registry --> Entry
    ParseCLI --> Registry
    Registry --> Factory
    Factory --> VisitorInst
```

Sources: [pkg/visitors/cli.go:29-42](), [pkg/visitors/cli.go:44-66]()

The registration system works as follows:

1. **Registration Phase** (at package initialization): Each visitor calls `RegisterCLI()` with:
   - `name`: Command name (e.g., `"table"`, `"json"`, `"find"`)
   - `help`: Synopsis text displayed in help output
   - `numArgs`: Expected number of command-line arguments
   - `createVisitor`: Factory function that constructs the visitor from arguments

2. **Parsing Phase** (at runtime): `ParseCLI()` processes the argument list:
   - Matches command names to registry entries
   - Validates argument counts
   - Invokes factory functions to create visitor instances
   - Returns a slice of visitors to execute in sequence

3. **Execution Phase**: `ExecuteCLI()` runs each visitor sequentially against the parsed firmware tree

Sources: [pkg/visitors/cli.go:29-93]()

### Backend System Integration

```mermaid
graph TB
    subgraph "Frontend: Command-Line Tools"
        UTK["utk<br/>cmds/utk/utk.go"]
        FMAP["fmap<br/>cmds/fmap/fmap.go"]
        CBFS["cbfs<br/>(tool binary)"]
        GLZMA["glzma<br/>cmds/glzma/glzma.go"]
    end
    
    subgraph "Middle Layer: Core Libraries"
        UTKPkg["utk.Run()<br/>pkg/utk/utk.go"]
        VisitorCLI["visitors.ParseCLI()<br/>visitors.ExecuteCLI()"]
        FmapPkg["fmap.Read()<br/>fmap.Write()"]
        CompressionPkg["compression.Compressor<br/>pkg/compression"]
    end
    
    subgraph "Backend: Parsing & Visitors"
        UEFIParse["uefi.Parse()<br/>pkg/uefi/flash.go"]
        ParseDir["visitors.ParseDir<br/>filesystem -> memory"]
        VisitorImpl["Visitor Implementations<br/>Table, JSON, Find, etc."]
        Assemble["visitors.Assemble<br/>memory -> binary"]
    end
    
    UTK --> UTKPkg
    UTKPkg --> UEFIParse
    UTKPkg --> ParseDir
    UTKPkg --> VisitorCLI
    VisitorCLI --> VisitorImpl
    VisitorImpl --> Assemble
    
    FMAP --> FmapPkg
    
    GLZMA --> CompressionPkg
```

Sources: [cmds/utk/utk.go:99-114](), [pkg/utk/utk.go:16-59](), [cmds/fmap/fmap.go:327-372](), [cmds/glzma/glzma.go:34-72]()

## Installation and Basic Usage

### Installation

All tools are installed using Go's standard package manager:

```bash
# Install utk
go install github.com/linuxboot/fiano/cmds/utk@latest

# Install fmap
go install github.com/linuxboot/fiano/cmds/fmap@latest

# Install other tools
go install github.com/linuxboot/fiano/cmds/glzma@latest
go install github.com/linuxboot/fiano/cmds/cbfs@latest
```

Executables are installed to `$HOME/go/bin`.

Sources: [README.md:84-96]()

### Command Composition Pattern

The `utk` tool supports composable command pipelines where operations are applied left-to-right:

```bash
# Chain multiple operations
utk firmware.rom \
  find Shell \
  remove DxeCore \
  replace_pe32 Shell linux.efi \
  save modified.rom
```

This architecture allows complex manipulations to be expressed as a sequence of simple transformations. Each visitor modifies the in-memory firmware tree before passing control to the next visitor.

Sources: [README.md:19-63](), [cmds/utk/utk.go:5-57](), [pkg/visitors/cli.go:68-76]()

## Command-Line Argument Processing

### UTK Argument Structure

```mermaid
graph LR
    Args["Command-line args<br/>[]string"]
    Input["args[0]<br/>Input file/directory"]
    StatCheck["os.Stat()<br/>IsDir()?"]
    FileLoad["os.ReadFile()<br/>Load ROM binary"]
    DirLoad["ParseDir{BasePath}<br/>Load from filesystem"]
    Parse["uefi.Parse(image)<br/>Binary -> Structure"]
    Ops["args[1:]<br/>Operation sequence"]
    ParseOps["visitors.ParseCLI(ops)<br/>Create visitor chain"]
    Exec["visitors.ExecuteCLI()<br/>Apply visitors"]
    
    Args --> Input
    Args --> Ops
    Input --> StatCheck
    StatCheck -->|"File"| FileLoad
    StatCheck -->|"Directory"| DirLoad
    FileLoad --> Parse
    DirLoad --> Parse
    Ops --> ParseOps
    Parse --> Exec
    ParseOps --> Exec
```

Sources: [pkg/utk/utk.go:16-59](), [cmds/utk/utk.go:74-97]()

### FMAP Argument Structure

The `fmap` tool uses a fixed argument structure: `fmap COMMAND [ARGS...] FILE`

| Command | Arguments | Purpose |
|---------|-----------|---------|
| `checksum` | hash algorithm (`md5`, `sha1`, `sha256`) | Calculate flash map checksum |
| `extract` | index or area name | Extract specific flash region |
| `jget` | JSON output file | Export flash map to JSON |
| `jput` | JSON input file | Import flash map from JSON |
| `summary` | (none) | Print human-readable summary |
| `usage` | (none) | Display flash usage statistics |
| `verify` | (none) | Validate flash map integrity |

Sources: [cmds/fmap/fmap.go:5-61](), [README.md:72-82]()

## Visitor Pattern Integration

### Visitor Interface Contract

All command-line operations implement the `Visitor` interface defined in [pkg/uefi/visitor.go:27-36]():

```
type Visitor interface {
    Run(Firmware) error   // Setup, execute Visit(), teardown
    Visit(Firmware) error // Core operation logic
}
```

The separation between `Run()` and `Visit()` allows visitors to perform initialization and cleanup around the core traversal logic.

Sources: [pkg/uefi/visitor.go:1-36]()

### Command Registration Example

Each visitor registers itself via an `init()` function. The registration maps command names to visitor factory functions:

```
// Pseudocode structure (not actual code)
func init() {
    RegisterCLI(
        "command_name",           // CLI command
        "help text synopsis",     // Help message
        numExpectedArgs,          // Argument count
        func(args []string) (uefi.Visitor, error) {
            // Parse args and construct visitor
            return &VisitorType{...}, nil
        },
    )
}
```

The registry data structure in [pkg/visitors/cli.go:17-23]() stores:
- `numArgs`: Expected argument count for validation
- `help`: Synopsis text for usage display
- `createVisitor`: Factory function that constructs the visitor

Sources: [pkg/visitors/cli.go:17-42]()

## Error Handling and Exit Codes

Tools follow standard Unix conventions:
- Exit code `0`: Successful operation
- Exit code `1`: Operational error (parsing failure, file not found, etc.)
- Exit code `2`: Usage error (invalid arguments, unknown command)

Error messages are printed to stderr, while normal output goes to stdout.

Sources: [cmds/utk/utk.go:99-114](), [cmds/fmap/fmap.go:318-325]()

## Testing Infrastructure

The integration test suite validates command-line tool behavior by executing full command pipelines and comparing results:

### Extract-Assemble-Extract Pattern

The primary integration test validates that firmware can be round-tripped through extract and assemble operations:

```mermaid
graph LR
    ROM1["Original ROM<br/>test.rom"]
    Extract1["utk extract dir1"]
    Dir1["Directory 1<br/>Extracted files"]
    Assemble["utk save tmp.rom"]
    TmpROM["Temporary ROM<br/>tmp.rom"]
    Extract2["utk extract dir2"]
    Dir2["Directory 2<br/>Re-extracted files"]
    Compare["Compare dir1 vs dir2<br/>Must be identical"]
    
    ROM1 --> Extract1
    Extract1 --> Dir1
    Dir1 --> Assemble
    Assemble --> TmpROM
    TmpROM --> Extract2
    Extract2 --> Dir2
    Dir1 --> Compare
    Dir2 --> Compare
```

This test validates that:
1. Extraction produces correct filesystem representation
2. Assembly reconstructs logically equivalent firmware
3. Re-extraction produces identical results (proving correctness)

Note: Bitwise equality is not guaranteed due to compression algorithm differences, so the test compares the extracted representations instead.

Sources: [integration/utk_test.go:35-133]()

### JSON Regression Testing

A second integration test validates that JSON output remains stable across code changes. Golden JSON files are checked into the repository and compared against current output:

```bash
# Regenerate golden file after intentional changes
utk integration/roms/OVMF.rom json > integration/roms/OVMF.json

# Test compares output against golden file
diff integration/roms/OVMF.json <generated_output>
```

Sources: [integration/utk_test.go:135-184]()

## Tool Summary Table

| Tool | Entry Point | Core Package | Key Functions | Visitor Integration |
|------|-------------|--------------|---------------|---------------------|
| `utk` | [cmds/utk/utk.go:99-114]() | [pkg/utk/utk.go:16-59]() | `utk.Run()`, `uefi.Parse()` | Full visitor framework |
| `fmap` | [cmds/fmap/fmap.go:327-372]() | `pkg/fmap` | `fmap.Read()`, `fmap.Write()` | No visitor pattern |
| `glzma` | [cmds/glzma/glzma.go:34-72]() | `pkg/compression` | `Compressor.Encode()`, `Compressor.Decode()` | No visitor pattern |
| `cbfs` | Tool binary | `pkg/cbfs` | CBFS-specific operations | (See [cbfs - Coreboot Tool](#2.3)) |

Sources: [cmds/utk/utk.go:1-115](), [cmds/fmap/fmap.go:1-373](), [cmds/glzma/glzma.go:1-73]()

## Continuous Integration

All command-line tools are tested in the CI pipeline defined in [.circleci/config.yml:1-89](). The pipeline includes:

- **clean-code**: Code formatting (`gofmt`), linting, dependency verification
- **test**: Unit tests for all packages (`go test ./...`)
- **race**: Race condition detection (`go test -race ./...`)
- **coverage**: Code coverage reporting (uploaded to CodeCov)
- **check_licenses**: License header validation

The pre-commit script at [scripts/pre-commit:1-33]() enforces local quality checks before pushing.

Sources: [.circleci/config.yml:1-89](), [scripts/pre-commit:1-33](), [README.md:1-111]()

---

