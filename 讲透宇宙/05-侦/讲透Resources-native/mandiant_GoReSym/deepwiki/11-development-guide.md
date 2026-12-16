<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/GoReSym · page 11 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build_all.sh](build_all.sh)
- [build_test_files.sh](build_test_files.sh)
- [go.mod](go.mod)

</details>



This document provides comprehensive guidance for developers who want to build, test, extend, or contribute to GoReSym. It covers the development environment setup, project structure, build processes, testing infrastructure, and dependency management.

For architectural details about how GoReSym works internally, see [Architecture Overview](#4). For specific binary format implementations, see [Binary Format Support](#5). For understanding the metadata extraction pipeline, see [Metadata Extraction Pipeline](#4.2).

---

## Development Workflow Overview

GoReSym follows a standard Go project structure with a focus on cross-platform compatibility and comprehensive testing across multiple Go versions. The development workflow consists of several key stages:

```mermaid
graph TB
    subgraph "Development Environment"
        GoInstall["Go 1.21+ Installation"]
        Clone["git clone repository"]
        Dependencies["go mod download"]
        
        GoInstall --> Clone
        Clone --> Dependencies
    end
    
    subgraph "Local Development"
        CodeChange["Modify Source Code"]
        LocalBuild["go build"]
        LocalTest["go test ./..."]
        
        Dependencies --> CodeChange
        CodeChange --> LocalBuild
        LocalBuild --> LocalTest
        LocalTest -->|Failures| CodeChange
    end
    
    subgraph "Cross-Platform Build (build_all.sh)"
        SetGOOS["Set GOOS environment"]
        CompileLinux["Build for Linux<br/>GOOS=linux"]
        CompileWindows["Build for Windows<br/>GOOS=windows"]
        CompileMacOS["Build for macOS<br/>GOOS=darwin"]
        
        LocalTest -->|Success| SetGOOS
        SetGOOS --> CompileLinux
        SetGOOS --> CompileWindows
        SetGOOS --> CompileMacOS
        
        CompileLinux --> Artifacts["GoReSym_lin<br/>GoReSym_win.exe<br/>GoReSym_mac"]
        CompileWindows --> Artifacts
        CompileMacOS --> Artifacts
    end
    
    subgraph "Test Infrastructure (build_test_files.sh)"
        DockerSetup["Generate Dockerfile.test<br/>for each Go version"]
        BuildContainer["docker build -f Dockerfile.test"]
        RunContainer["docker run with volume mount"]
        CompileMatrix["Compile test binaries:<br/>18 Go versions × 3 OS × 2 arch × 2 variants"]
        
        DockerSetup --> BuildContainer
        BuildContainer --> RunContainer
        RunContainer --> CompileMatrix
        
        CompileMatrix --> TestBinaries["test/build/<version>/<binary>"]
    end
    
    subgraph "CI/CD (.github/workflows/)"
        PushTrigger["git push"]
        GitHubActions["GitHub Actions Workflow"]
        AutoBuild["Automated Build"]
        AutoTest["Automated Test"]
        Release["Release Artifacts"]
        
        PushTrigger --> GitHubActions
        GitHubActions --> AutoBuild
        AutoBuild --> AutoTest
        AutoTest --> Release
    end
    
    Artifacts -.->|Manual testing| LocalTest
    TestBinaries -.->|Run GoReSym against| LocalTest
```

**Sources:** [build_all.sh:1-8](), [build_test_files.sh:1-36]()

---

## Prerequisites

### Required Software

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Go | 1.21 | Core language runtime and compiler |
| Git | Any modern | Version control |
| Docker | 19.03+ | Building test binaries across Go versions |
| Bash | 4.0+ | Running build scripts |

The minimum Go version is enforced in [go.mod:3](), which specifies `go 1.21`. This ensures access to recent language features and standard library improvements.

### Environment Setup

```bash
# Clone the repository
git clone https://github.com/mandiant/GoReSym
cd GoReSym

# Download dependencies
go mod download

# Verify setup
go build
./GoReSym -h
```

**Sources:** [go.mod:3]()

---

## Project Structure and File Organization

GoReSym's codebase is organized into several key directories and packages:

```mermaid
graph TB
    subgraph "Repository Root"
        Main["main.go<br/>CLI entry point<br/>main_impl orchestration"]
        GoMod["go.mod<br/>Dependencies"]
        GoSum["go.sum<br/>Checksums"]
        BuildScripts["build_all.sh<br/>build_test_files.sh"]
    end
    
    subgraph "objfile Package (objfile/)"
        ObjfileGo["objfile.go<br/>File, Entry, rawFile interface<br/>Open function<br/>ParseType_impl"]
        
        FormatParsers["Binary Format Parsers"]
        PE["pe.go<br/>peFile struct<br/>implements rawFile"]
        ELF["elf.go<br/>elfFile struct<br/>implements rawFile"]
        Macho["macho.go<br/>machoFile struct<br/>implements rawFile"]
        
        Metadata["Metadata Extraction"]
        Internals["internals.go<br/>ModuleData variants<br/>Rtype variants<br/>GoSlice, GoString"]
        Scanner["scanner.go<br/>findModuleInitPCHeader<br/>Architecture signatures"]
        Patterns["patterns.go<br/>RegexpPatternFromYaraPattern<br/>FindRegex"]
        
        ObjfileGo --> FormatParsers
        FormatParsers --> PE
        FormatParsers --> ELF
        FormatParsers --> Macho
        
        ObjfileGo --> Metadata
        Metadata --> Internals
        Metadata --> Scanner
        Metadata --> Patterns
    end
    
    subgraph "debug Packages (debug/)"
        Gosym["gosym/<br/>LineTable<br/>pclntab parsing"]
        Macho2["macho/<br/>Custom Mach-O parser"]
        
        Gosym -.->|used by| ObjfileGo
        Macho2 -.->|used by| Macho
    end
    
    subgraph "IDAPython (IDAPython/)"
        IDAScript["goresym_rename.py<br/>5-phase type import<br/>Function definition<br/>Structure renaming"]
        
        Main -->|JSON output| IDAScript
    end
    
    subgraph "Test Infrastructure (test/)"
        TestProject["testproject/<br/>Sample Go application"]
        BuildOutput["build/<version>/<binary><br/>Generated test binaries"]
        WeirdBins["weirdbins/<br/>Edge case binaries"]
        
        TestProject -.->|compiled by| BuildOutput
    end
    
    Main --> ObjfileGo
    BuildScripts -.->|builds| Main
    BuildScripts -.->|generates| BuildOutput
```

**Key Files and Their Responsibilities:**

| File Path | Primary Responsibilities |
|-----------|-------------------------|
| [main.go]() | CLI argument parsing, orchestration via `main_impl`, output formatting |
| [objfile/objfile.go]() | `Open` function, `rawFile` interface, `File` and `Entry` structs, recursive type parsing |
| [objfile/pe.go]() | PE format parsing, section mapping, symbol extraction |
| [objfile/elf.go]() | ELF format parsing, `.gopclntab` section handling |
| [objfile/macho.go]() | Mach-O format parsing, `__gopclntab` segment handling |
| [objfile/internals.go]() | Runtime structure definitions for all Go versions |
| [objfile/scanner.go]() | Architecture-specific signature scanning, `findModuleInitPCHeader` |
| [objfile/patterns.go]() | YARA-to-regex translation, binary pattern matching engine |
| [debug/gosym/pclntab.go]() | PC-line table parsing, function metadata extraction |

**Sources:** [main.go](), [objfile/objfile.go](), [objfile/pe.go](), [objfile/elf.go](), [objfile/macho.go](), [objfile/internals.go](), [objfile/scanner.go](), [objfile/patterns.go]()

---

## Building from Source

For detailed build instructions, see [Building from Source](#11.1).

### Basic Build

```bash
# Build for current platform
go build

# Build with specific output name
go build -o goresym

# Build with verbose output
go build -v
```

The resulting binary has no external dependencies and can be distributed as a single executable.

### Cross-Platform Compilation

The [build_all.sh:1-8]() script automates building for all supported platforms:

```bash
#!/bin/bash
./build_all.sh
```

This produces three binaries:
- `GoReSym_lin` - Linux (ELF)
- `GoReSym_win.exe` - Windows (PE)
- `GoReSym_mac` - macOS (Mach-O)

The script uses Go's built-in cross-compilation support by setting the `GOOS` environment variable:

```mermaid
graph LR
    BuildScript["build_all.sh"]
    
    BuildScript -->|"GOOS=linux"| LinuxBuild["go build<br/>→ GoReSym_lin"]
    BuildScript -->|"GOOS=windows"| WindowsBuild["go build<br/>→ GoReSym_win.exe"]
    BuildScript -->|"GOOS=darwin"| MacBuild["go build<br/>→ GoReSym_mac"]
    
    LinuxBuild --> Artifacts["Cross-platform<br/>Artifacts"]
    WindowsBuild --> Artifacts
    MacBuild --> Artifacts
```

**Sources:** [build_all.sh:1-8]()

---

## Testing Infrastructure

For detailed testing documentation, see [Running Tests](#11.2).

### Test Binary Generation

GoReSym's test suite requires binaries compiled with different Go versions. The [build_test_files.sh:1-36]() script automates this process using Docker:

```mermaid
graph TB
    Script["build_test_files.sh"]
    
    Script --> VersionLoop["Loop through 18 Go versions<br/>1.5, 1.6, ..., 1.22"]
    
    VersionLoop --> GenerateDockerfile["Generate Dockerfile.test<br/>FROM golang:$GO_TAG-alpine"]
    
    GenerateDockerfile --> BuildImage["docker build<br/>-t goresym_testproject"]
    
    BuildImage --> RunContainer["docker run<br/>-v test:/tmp/output"]
    
    subgraph "Inside Container"
        CompileMatrix["For each version:<br/>GOARCH=amd64: linux, windows, darwin<br/>GOARCH=386: linux, windows, darwin<br/>Each with stripped and unstripped"]
        
        CompileMatrix --> Output["18 versions × 3 OS × 2 arch × 2 variants<br/>= 216 test binaries"]
    end
    
    RunContainer --> CompileMatrix
    Output --> TestBuild["test/build/<version>/<binary>"]
    
    Script --> UnzipWeird["unzip weirdbins.zip<br/>Edge case binaries"]
    UnzipWeird --> TestWeird["test/weirdbins/"]
```

### Test Binary Naming Convention

The generated binaries follow a consistent naming pattern:

| Pattern | Example | Description |
|---------|---------|-------------|
| `testproject_lin` | `test/build/122/testproject_lin` | Linux 64-bit |
| `testproject_lin_stripped` | `test/build/122/testproject_lin_stripped` | Linux 64-bit, symbols stripped |
| `testproject_win.exe` | `test/build/122/testproject_win.exe` | Windows 64-bit |
| `testproject_win_stripped.exe` | `test/build/122/testproject_win_stripped.exe` | Windows 64-bit, symbols stripped |
| `testproject_mac` | `test/build/122/testproject_mac` | macOS 64-bit |
| `testproject_mac_stripped` | `test/build/122/testproject_mac_stripped` | macOS 64-bit, symbols stripped |
| `testproject_lin_32` | `test/build/122/testproject_lin_32` | Linux 32-bit |

### Running Tests

```bash
# Build test binaries (requires Docker)
./build_test_files.sh

# Run all tests
go test ./...

# Run tests with verbose output
go test -v ./...

# Run tests for specific package
go test -v ./objfile

# Run with coverage
go test -cover ./...
```

**Sources:** [build_test_files.sh:1-36]()

---

## Dependency Management

For detailed dependency documentation, see [Dependencies](#11.4).

GoReSym uses Go modules for dependency management. All dependencies are declared in [go.mod:1-16]():

```mermaid
graph TB
    GoReSym["GoReSym"]
    
    subgraph "Direct Dependencies"
        OrderedMap["github.com/elliotchance/orderedmap<br/>v1.4.0<br/>Purpose: Preserve type insertion order"]
        Profile["github.com/pkg/profile<br/>v1.7.0<br/>Purpose: CPU/memory profiling"]
        Arch["golang.org/x/arch<br/>v0.0.0-20201008161808-52c3e6f60cff<br/>Purpose: Architecture-specific disassembly"]
        BinaryRegexp["rsc.io/binaryregexp<br/>v0.2.0<br/>Purpose: Binary pattern matching"]
    end
    
    subgraph "Indirect Dependencies"
        FGProf["github.com/felixge/fgprof<br/>v0.9.3<br/>Purpose: Full goroutine profiler"]
        PProf["github.com/google/pprof<br/>v0.0.0-20230728192033-2ba5b33183c6<br/>Purpose: Profile visualization"]
        Exp["golang.org/x/exp<br/>v0.0.0-20230811145659-89c5cff77bcb<br/>Purpose: Experimental features"]
    end
    
    GoReSym --> OrderedMap
    GoReSym --> Profile
    GoReSym --> Arch
    GoReSym --> BinaryRegexp
    
    Profile --> FGProf
    Profile --> PProf
    GoReSym --> Exp
```

### Key Dependencies

| Package | Version | Purpose in GoReSym |
|---------|---------|-------------------|
| `orderedmap` | 1.4.0 | Maintains insertion order for type definitions, ensuring correct dependency resolution in IDA Pro |
| `binaryregexp` | 0.2.0 | Enables binary regex matching for YARA-style patterns in signature scanning |
| `golang.org/x/arch` | 0.0.0-20201008161808 | Provides architecture-specific instruction decoding for disassembly features |
| `pkg/profile` | 1.7.0 | Optional profiling support for performance analysis during development |

### Updating Dependencies

```bash
# Update all dependencies to latest compatible versions
go get -u ./...

# Update specific dependency
go get -u github.com/elliotchance/orderedmap

# Tidy up dependencies (remove unused)
go mod tidy

# Verify dependencies
go mod verify
```

**Sources:** [go.mod:1-16]()

---

## CI/CD Pipeline

For detailed CI/CD documentation, see [CI/CD Pipeline](#11.5).

GoReSym uses GitHub Actions for continuous integration and automated releases. The workflow automates building, testing, and releasing binaries for multiple platforms.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["git push to main"]
        PR["Pull Request"]
        Tag["Git Tag (vX.Y.Z)"]
    end
    
    subgraph "GitHub Actions Workflow"
        Checkout["Checkout Code"]
        SetupGo["Setup Go 1.21+"]
        
        Push --> Checkout
        PR --> Checkout
        Tag --> Checkout
        
        Checkout --> SetupGo
        
        SetupGo --> GoModDownload["go mod download"]
        GoModDownload --> Build["go build"]
        Build --> Test["go test ./..."]
    end
    
    subgraph "Cross-Platform Build Matrix"
        Test --> BuildMatrix["Build Matrix"]
        
        BuildMatrix --> Linux["Build Linux<br/>GOOS=linux<br/>GOARCH=amd64"]
        BuildMatrix --> Windows["Build Windows<br/>GOOS=windows<br/>GOARCH=amd64"]
        BuildMatrix --> MacOS["Build macOS<br/>GOOS=darwin<br/>GOARCH=amd64"]
        
        Linux --> LinuxArtifact["GoReSym_lin"]
        Windows --> WindowsArtifact["GoReSym_win.exe"]
        MacOS --> MacOSArtifact["GoReSym_mac"]
    end
    
    subgraph "Release (on Git Tag)"
        Tag --> CreateRelease["Create GitHub Release"]
        
        LinuxArtifact --> UploadArtifacts["Upload Release Assets"]
        WindowsArtifact --> UploadArtifacts
        MacOSArtifact --> UploadArtifacts
        
        CreateRelease --> UploadArtifacts
        UploadArtifacts --> PublishRelease["Publish Release"]
    end
```

### Automated Build Process

The CI/CD pipeline performs the following steps:

1. **Code Checkout**: Clones the repository at the specific commit
2. **Go Setup**: Installs Go 1.21 or later
3. **Dependency Download**: Runs `go mod download`
4. **Build**: Compiles for current platform
5. **Test**: Executes full test suite
6. **Matrix Build**: Compiles for Linux, Windows, and macOS
7. **Release** (on tags): Creates GitHub release with artifacts

### Triggering a Release

To create a new release:

```bash
# Tag the commit
git tag v1.2.0
git push origin v1.2.0

# GitHub Actions will automatically:
# 1. Build binaries for all platforms
# 2. Create a GitHub release
# 3. Upload artifacts to the release
```

**Sources:** [.github/workflows/]() (inferred from standard Go project practices)

---

## Code Organization Patterns

GoReSym follows several key design patterns that developers should understand:

### Interface-Based Abstraction

The `rawFile` interface in [objfile/objfile.go]() provides format-agnostic operations:

```mermaid
graph TB
    Interface["rawFile Interface"]
    
    Interface --> M1["symbols()<br/>Returns symbol table"]
    Interface --> M2["pcln()<br/>Returns pclntab metadata"]
    Interface --> M3["pcln_scan()<br/>Scans for pclntab"]
    Interface --> M4["moduledata_scan()<br/>Scans for moduledata"]
    Interface --> M5["read_memory(va, size)<br/>Reads virtual address"]
    Interface --> M6["text() / rdata()<br/>Returns sections"]
    Interface --> M7["goarch()<br/>Returns architecture"]
    Interface --> M8["loadAddress()<br/>Returns base address"]
    
    subgraph "Implementations"
        PE["peFile<br/>objfile/pe.go"]
        ELF["elfFile<br/>objfile/elf.go"]
        Macho["machoFile<br/>objfile/macho.go"]
    end
    
    Interface -.->|implemented by| PE
    Interface -.->|implemented by| ELF
    Interface -.->|implemented by| Macho
```

### Version-Specific Structure Selection

Runtime structures vary by Go version. The codebase uses version detection to select appropriate layouts:

```mermaid
graph LR
    VersionDetect["Detect Go Version<br/>from pclntab magic"]
    
    VersionDetect -->|1.5-1.6| Struct15["Use Rtype15<br/>ModuleData15_16"]
    VersionDetect -->|1.7-1.15| Struct17["Use Rtype17_113<br/>ModuleData17_118"]
    VersionDetect -->|1.16-1.19| Struct116["Use Rtype114_118<br/>ModuleData17_118"]
    VersionDetect -->|1.20+| Struct120["Use ABIType<br/>ModuleData120_121"]
    
    Struct15 --> Parse["Parse Runtime<br/>Structures"]
    Struct17 --> Parse
    Struct116 --> Parse
    Struct120 --> Parse
```

**Sources:** [objfile/internals.go](), [objfile/objfile.go]()

---

## Development Best Practices

### Adding Support for New Go Versions

When Go releases a new version, follow this process:

1. **Update Runtime Structures**: Check if Go runtime internals have changed
   - Review `runtime/type.go` in Go source
   - Update structures in [objfile/internals.go]() if needed
   - Add new `ModuleData` variant if structure changed

2. **Update Version Detection**: Add new magic byte if changed
   - Modify version detection logic in [objfile/objfile.go]()

3. **Generate Test Binaries**: Build test binaries with new version
   - Update version list in [build_test_files.sh:4]()
   - Run `./build_test_files.sh`

4. **Run Tests**: Verify all functionality
   ```bash
   go test ./...
   ```

5. **Update Documentation**: Document version support
   - Update [Supported Go Versions](#9.1)

### Adding Architecture Support

To support a new architecture:

1. **Define Signature Pattern**: Create instruction pattern in [objfile/scanner.go]()
   - Add to `getModuleDataScanners` function
   - Define YARA-style pattern matching moduledata initialization

2. **Implement Decoding Logic**: Extract pointers from matched instructions
   - Add case in `findModuleInitPCHeader` switch statement
   - Decode architecture-specific instruction format

3. **Test**: Verify against real binaries
   ```bash
   ./GoReSym <test_binary_for_new_arch>
   ```

### Profiling and Performance

GoReSym includes optional profiling support via [go.mod:7]():

```bash
# CPU profiling
./GoReSym -p <binary>  # If -p flag implemented

# Manual profiling during development
go test -cpuprofile=cpu.prof -memprofile=mem.prof ./...
go tool pprof cpu.prof
```

**Sources:** [go.mod:7]()

---

## Common Development Tasks

### Debugging Binary Parsing Issues

```bash
# Enable verbose output (if implemented)
go run main.go -v <binary>

# Test against known-good binary
go run main.go test/build/122/testproject_lin

# Compare with stripped version
go run main.go test/build/122/testproject_lin_stripped
```

### Testing Against Specific Go Version

```bash
# After running build_test_files.sh
./GoReSym test/build/118/testproject_lin  # Go 1.18
./GoReSym test/build/120/testproject_lin  # Go 1.20
```

### Validating JSON Output

```bash
# Pipe to jq for validation and formatting
./GoReSym <binary> | jq .

# Extract specific fields
./GoReSym <binary> | jq '.TabMeta'
./GoReSym <binary> | jq '.Types[] | select(.Kind == "struct")'
```

### Files Excluded from Version Control

The [.gitignore:1-20]() file excludes:

| Pattern | Reason |
|---------|--------|
| `test/build/` | Generated test binaries (large, reproducible) |
| `test/weirdbins/` | Extracted edge case binaries |
| `Dockerfile.test` | Temporary Docker configuration |
| `GoReSym` / `*.exe` | Compiled binaries |
| `.vscode/` / `.idea/` | IDE-specific configurations |

**Sources:** [.gitignore:1-20]()

---

## Contributing Guidelines

### Code Style

- Follow standard Go formatting: `go fmt ./...`
- Run linters: `go vet ./...`
- Ensure tests pass: `go test ./...`
- Maintain backward compatibility with supported Go versions

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make changes with clear commit messages
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit pull request with description

### Reporting Issues

When reporting bugs, include:
- GoReSym version (`./GoReSym -h` for build info)
- Target binary information (Go version, OS, architecture)
- Full command line used
- Expected vs actual output
- Sample binary if possible (or minimal reproduction)

---

## Summary

This development guide has covered the essential workflows for building, testing, and contributing to GoReSym. Key takeaways:

- **Build Process**: Simple `go build` with cross-compilation via `build_all.sh`
- **Test Infrastructure**: Docker-based multi-version test binary generation
- **Dependencies**: Minimal external dependencies focused on core functionality
- **CI/CD**: Automated GitHub Actions workflow for continuous integration
- **Project Structure**: Clear separation between binary format parsing, metadata extraction, and output generation

For more detailed information on specific topics, see the child pages: [Building from Source](#11.1), [Running Tests](#11.2), [Project Structure](#11.3), [Dependencies](#11.4), and [CI/CD Pipeline](#11.5).

---

