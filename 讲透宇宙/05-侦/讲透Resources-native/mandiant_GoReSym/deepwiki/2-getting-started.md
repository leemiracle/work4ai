<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/GoReSym · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build_all.sh](build_all.sh)
- [main.go](main.go)

</details>



This page guides you through installing GoReSym, running it for the first time, and understanding basic usage patterns. For detailed information about all CLI flags and options, see [Command-Line Interface](#2.1). For a comprehensive explanation of the output structure, see [Understanding the Output](#2.2). For background on what GoReSym does and why, see [Overview](#1).

## Installation

### Pre-built Binaries

Download platform-specific binaries from the [GitHub Releases page](https://github.com/mandiant/GoReSym/releases/):

| Platform | Binary Name | Architecture |
|----------|-------------|--------------|
| Linux | `GoReSym_lin` | x86_64 |
| Windows | `GoReSym_win.exe` | x86_64 |
| macOS | `GoReSym_mac` | x86_64 |

After downloading, make the binary executable (Linux/macOS):
```bash
chmod +x GoReSym_lin
```

### Building from Source

If you have a recent Go compiler (1.16+), build from source using:

```bash
go build
```

This produces a `GoReSym` executable (or `GoReSym.exe` on Windows) in the current directory. The build process is defined in [main.go:1-463]() and uses standard Go package imports.

For cross-compilation to multiple platforms, refer to [build_all.sh:1-8](), which demonstrates building for Linux, Windows, and macOS:

```bash
export GOOS=linux && go build && mv GoReSym GoReSym_lin
export GOOS=windows && go build && mv GoReSym.exe GoReSym_win.exe
export GOOS=darwin && go build && mv GoReSym GoReSym_mac
```

Sources: [README.md:16-22](), [build_all.sh:1-8]()

## Basic Usage Pattern

```mermaid
graph LR
    Input["Go Binary<br/>(ELF/PE/Mach-O)"]
    CLI["GoReSym CLI<br/>main()"]
    Processing["main_impl()<br/>Extraction Logic"]
    Output["JSON or Human<br/>Readable Output"]
    
    Input -->|"File Path"| CLI
    CLI -->|"Parse Flags"| Processing
    Processing -->|"ExtractMetadata"| Output
    
    CLI -.->|"-t flag"| Types["Extract Types"]
    CLI -.->|"-p flag"| Files["Extract File Paths"]
    CLI -.->|"-d flag"| StdPkgs["Include Std Packages"]
    CLI -.->|"--human flag"| HumanView["Format as Text"]
    
    Types --> Processing
    Files --> Processing
    StdPkgs --> Processing
    HumanView --> Output
```

**Workflow: Command Line to Output**

Sources: [main.go:419-463](), [main.go:87-313]()

### Command Syntax

```bash
GoReSym [flags] <path-to-binary>
```

The binary path is mandatory and must be the final argument [main.go:447-450](). All flags are optional and modify what metadata is extracted and how it's formatted.

### Common Flag Combinations

| Use Case | Command | Description |
|----------|---------|-------------|
| Basic extraction | `GoReSym binary.exe` | Functions and basic metadata only (JSON) |
| Full extraction | `GoReSym -t -p -d binary.exe` | Types, file paths, standard packages (JSON) |
| Human-readable | `GoReSym -t --human binary.exe` | Types in flat text format |
| IDA Pro prep | `GoReSym -t binary.exe > output.json` | JSON with types for IDA script |
| Specific type | `GoReSym -m 0x4a5b60 binary.exe` | Parse single type at virtual address |

Sources: [main.go:426-434](), [README.md:71-79]()

## Your First Run

### Example 1: Basic Extraction

Run GoReSym on a Go binary without any flags:

```bash
./GoReSym /path/to/binary.exe
```

This executes [main_impl:87-313]() which performs the following operations:

```mermaid
sequenceDiagram
    participant CLI as main()
    participant Impl as main_impl()
    participant ObjFile as objfile.Open()
    participant PclnTab as PCLineTable()
    participant ModData as ModuleDataTable()
    participant Output as JSON Output
    
    CLI->>Impl: Execute with file path
    Impl->>ObjFile: Open binary
    ObjFile-->>Impl: file handle
    Impl->>PclnTab: Extract pclntab
    PclnTab-->>Impl: PclntabCandidate
    Impl->>ModData: Locate moduledata
    ModData-->>Impl: ModuleData struct
    Impl->>Output: Serialize ExtractMetadata
    Output-->>CLI: JSON to stdout
```

**Sequence: Basic Extraction Flow**

The output includes:

```json
{
    "Version": "1.18.5",
    "BuildId": "abc123...",
    "Arch": "amd64",
    "OS": "linux",
    "TabMeta": {
        "VA": 5242880,
        "Version": "1.18",
        "Endianess": "LittleEndian",
        "CpuQuantum": 1,
        "PointerSize": 8
    },
    "ModuleMeta": {
        "VA": 5678816,
        "Types": 4845568,
        "TextVA": 4198400
    },
    "UserFunctions": [ ... ],
    "StdFunctions": []
}
```

Key fields extracted by [main_impl:88-116]():
- **Version**: Go compiler version (detected from buildinfo or bruteforce)
- **BuildId**: Unique build identifier from [buildid.ReadFile]()
- **Arch**: CPU architecture (amd64, arm64, etc.)
- **TabMeta**: PC-line table metadata with virtual address and layout version
- **ModuleMeta**: Runtime moduledata location and type system pointers

Sources: [main.go:87-116](), [main.go:54-67]()

### Example 2: Extracting Types

To extract Go type structures, add the `-t` flag:

```bash
./GoReSym -t /path/to/binary.exe
```

This triggers type parsing logic at [main.go:266-276](), which calls:
- `file.ParseTypeLinks()` for all types referenced in the type system
- `file.ParseITabLinks()` for all interface types

The output now includes reconstructed type definitions:

```json
{
    "Types": [
        {
            "VA": 4915200,
            "Str": "main.Config",
            "Kind": 25,
            "Reconstructed": "type main.Config struct {\n    Host string\n    Port int\n}",
            "CReconstructed": "struct main_Config {\n    GoString Host;\n    int64_t Port;\n};"
        }
    ],
    "Interfaces": [
        {
            "VA": 4920320,
            "Str": "io.Reader",
            "Kind": 20,
            "Reconstructed": "type io.Reader interface {\n    Read([]uint8) (int, error)\n}"
        }
    ]
}
```

Each type includes:
- **VA**: Virtual address of the `runtime._type` structure
- **Str**: Fully qualified type name
- **Kind**: Type kind constant (struct=25, interface=20, etc.)
- **Reconstructed**: Go-style definition for human readability
- **CReconstructed**: C-style definition for IDA Pro import

Sources: [main.go:266-282](), [main.go:54-67]()

### Example 3: Human-Readable Output

For easier reading, use the `--human` flag:

```bash
./GoReSym -t -p --human /path/to/binary.exe
```

This invokes [printForHuman:315-403]() instead of JSON serialization:

```
----GoReSym----
Version:             1.18.5
Arch:                amd64
OS:                  linux

-BUILD INFO-
GoVersion            go1.18.5
Path                 example.com/myapp
Main.Path            example.com/myapp
Main.Version         (devel)

-TYPE STRUCTURES-
VA: 0x4b0000
type main.Config struct {
    Host string
    Port int
    Timeout time.Duration
}

-Files-
/home/user/project/main.go
/home/user/project/config.go

-User Functions-
UserFunc0.StartVA:   0x401000
UserFunc0.EndVA:     0x401234
UserFunc0.Package:   main
UserFunc0.Name:      init
```

This format omits some technical details but is more readable for manual review. For complete data preservation, always use JSON output.

Sources: [main.go:315-403](), [main.go:457-461]()

## Flag to Code Mapping

```mermaid
graph TB
    subgraph "CLI Flags (main.go:426-434)"
        FlagT["-t<br/>printTypes"]
        FlagD["-d<br/>printStdPkgs"]
        FlagP["-p<br/>printFilePaths"]
        FlagM["-m &lt;addr&gt;<br/>typeAddress"]
        FlagV["-v &lt;version&gt;<br/>versionOverride"]
        FlagHuman["--human<br/>humanView"]
        FlagNoFuncs["--nofuncs<br/>noPrintFunctions"]
    end
    
    subgraph "main_impl Branches"
        TypeBranch["if printTypes<br/>ParseTypeLinks()<br/>ParseITabLinks()"]
        ManualBranch["if typeAddress != 0<br/>ParseType(addr)"]
        FileBranch["if printFilePaths<br/>append Files"]
        FuncBranch["if !noPrintFunctions<br/>loop Funcs"]
        StdBranch["if printStdPkgs<br/>append StdFunctions"]
        VersionBranch["if versionOverride<br/>set Version"]
    end
    
    subgraph "Output Formatting"
        JSONPath["DataToJson()<br/>ExtractMetadata"]
        HumanPath["printForHuman()<br/>Flat Text"]
    end
    
    FlagT --> TypeBranch
    FlagM --> ManualBranch
    FlagP --> FileBranch
    FlagNoFuncs --> FuncBranch
    FlagD --> StdBranch
    FlagV --> VersionBranch
    
    TypeBranch --> JSONPath
    ManualBranch --> JSONPath
    FileBranch --> JSONPath
    FuncBranch --> JSONPath
    StdBranch --> JSONPath
    
    FlagHuman --> HumanPath
    JSONPath -.->|"else"| HumanPath
```

**Diagram: CLI Flag to Code Execution Paths**

| Flag | Code Line | Condition | Effect |
|------|-----------|-----------|--------|
| `-t` | [main.go:266-270]() | `printTypes && manualTypeAddress == 0` | Calls `ParseTypeLinks()` and `ParseITabLinks()` |
| `-d` | [main.go:293]() | `isStdPackage(pkg) && printStdPkgs` | Includes standard library functions in output |
| `-p` | [main.go:284-288]() | `printFilePaths` | Appends all source file paths to `Files` array |
| `-m` | [main.go:277-282]() | `manualTypeAddress != 0` | Parses single type at specified VA |
| `-v` | [main.go:200-202]() | `len(versionOverride) > 0` | Overrides detected version |
| `--human` | [main.go:457-461]() | `*humanView` | Routes to `printForHuman()` instead of JSON |
| `--nofuncs` | [main.go:290]() | `!noPrintFunctions` | Skips function enumeration entirely |

Sources: [main.go:426-434](), [main.go:266-310](), [main.go:457-461]()

## Understanding Output Destinations

GoReSym writes all output to `stdout` [main.go:420-421](). This design allows flexible redirection:

```bash
# View in terminal
./GoReSym -t binary.exe

# Save to file for IDA Pro
./GoReSym -t binary.exe > metadata.json

# Pipe to jq for filtering
./GoReSym -t binary.exe | jq '.Types[] | select(.Str | contains("main"))'
```

Error messages are written to `stderr` via the `log` package [main.go:423-424](), so they don't corrupt JSON output.

Sources: [main.go:420-424]()

## Common First-Run Issues

### Issue: "invalid file" Error

**Symptom**: 
```json
{"error": "Failed to parse file: invalid file: ..."}
```

**Cause**: The file is not a recognized binary format (PE/ELF/Mach-O) or is corrupted.

**Solution**: Verify the file is a Go binary using `file` command:
```bash
file binary.exe
# Should show: ELF 64-bit LSB executable, x86-64 (or similar)
```

Sources: [main.go:90-93]()

### Issue: "no valid pclntab found" Error

**Symptom**:
```json
{"error": "Failed to parse file: no valid pclntab found"}
```

**Cause**: GoReSym couldn't locate the PC-line table. Common in heavily obfuscated binaries or very old Go versions (<1.2).

**Solution**: 
1. Try with version override: `./GoReSym -v 1.18 binary.exe`
2. Check if binary is actually a Go binary
3. For obfuscated binaries, see [Handling Obfuscated Binaries](#10.1)

Sources: [main.go:256-258]()

### Issue: Empty Functions Array

**Symptom**: Output shows `"UserFunctions": []` even though binary has functions.

**Cause**: Either the binary is stripped or `--nofuncs` flag was used.

**Solution**: Remove `--nofuncs` flag. Even stripped binaries retain function metadata in the pclntab.

Sources: [main.go:290-310]()

## Next Steps

Now that you can run GoReSym, explore these topics:

- **[Command-Line Interface](#2.1)**: Complete reference of all flags, including advanced options like `-m` for manual type parsing
- **[Understanding the Output](#2.2)**: Deep dive into `ExtractMetadata` structure and field meanings
- **[IDA Pro Integration](#3)**: Learn how to import GoReSym's JSON output into IDA Pro for enhanced reverse engineering
- **[Version Compatibility](#9)**: Check which Go versions are supported and known limitations
- **[Handling Obfuscated Binaries](#10.1)**: Techniques for working with stripped or obfuscated Go binaries

For architectural details about how GoReSym works internally, see [Architecture Overview](#4).

Sources: [main.go:1-463](), [README.md:1-132]()

---

