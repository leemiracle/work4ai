<!-- source: DeepWiki mcp.deepwiki.com · repo denandz/sourcemapper · page 5 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [main.go](main.go)

</details>



This guide is for developers who want to build, modify, or contribute to the sourcemapper project. It covers setting up a development environment, understanding the codebase structure, building from source, and making modifications.

For instructions on using sourcemapper as an end-user, see [User Guide](#3). For detailed technical architecture documentation, see [Technical Architecture](#4).

---

## Overview

The sourcemapper project is a single-file Go application with minimal complexity. The entire implementation is contained in [main.go:1-365](), making it straightforward to understand and modify. The project uses only Go standard library packages and requires Go 1.16 or later.

**Development Characteristics:**

| Aspect | Details |
|--------|---------|
| **Language** | Go 1.16+ |
| **Code Size** | ~365 lines in single file |
| **Dependencies** | Standard library only |
| **Build Tool** | Go toolchain (`go build`, `go install`) |
| **Module System** | Go modules (go.mod) |
| **Platform Support** | Cross-platform (Windows, Linux, macOS) |

The simplicity of the codebase makes it accessible for developers new to Go while still implementing robust functionality for source map extraction and reconstruction.

**Sources:** [main.go:1-365](), [go.mod:1-3]()

---

## Development Environment Setup

### Prerequisites

A minimal development environment requires:

1. **Go 1.16 or later**: The project uses Go modules and requires features introduced in Go 1.16
2. **Git**: For cloning the repository and version control
3. **Text editor or IDE**: Any editor with Go support (VS Code, GoLand, Vim, etc.)

### Environment Setup Steps

```bash
# 1. Clone the repository
git clone https://github.com/denandz/sourcemapper.git
cd sourcemapper

# 2. Verify Go version
go version  # Should show 1.16 or later

# 3. Download dependencies (none beyond stdlib, but initializes module cache)
go mod download

# 4. Build the project
go build

# 5. Run tests (if any exist)
go test ./...

# 6. Run the binary
./sourcemapper -help
```

**Sources:** [go.mod:3]()

---

## Code Organization

### Single-File Architecture

The entire application is organized in [main.go]() with the following structure:

```mermaid
graph TB
    subgraph "main.go Structure"
        Imports["Package Imports<br/>(lines 3-20)"]
        Types["Type Definitions<br/>(lines 24-48)"]
        Funcs["Core Functions<br/>(lines 53-278)"]
        Main["main() Entry Point<br/>(lines 280-364)"]
    end
    
    subgraph "Type Definitions"
        SM["sourceMap struct<br/>(lines 24-28)"]
        Conf["config struct<br/>(lines 31-38)"]
        HL["headerList type<br/>(lines 40-48)"]
    end
    
    subgraph "Core Functions"
        GetSM["getSourceMap()<br/>(lines 53-149)"]
        GetSMJS["getSourceMapFromJS()<br/>(lines 153-255)"]
        Write["writeFile()<br/>(lines 258-272)"]
        Clean["cleanWindows()<br/>(lines 275-278)"]
    end
    
    Imports --> Types
    Types --> Funcs
    Funcs --> Main
    
    Types --> SM
    Types --> Conf
    Types --> HL
    
    Funcs --> GetSM
    Funcs --> GetSMJS
    Funcs --> Write
    Funcs --> Clean
    
    Main --> GetSM
    Main --> GetSMJS
    Main --> Write
    GetSMJS --> GetSM
    Write --> Clean
```

**Key Code Sections:**

| Lines | Section | Purpose |
|-------|---------|---------|
| 3-20 | Package imports | Standard library dependencies |
| 24-28 | `sourceMap` struct | Data model for source map JSON |
| 31-38 | `config` struct | CLI configuration container |
| 40-48 | `headerList` type | Custom flag.Value implementation |
| 53-149 | `getSourceMap()` | Polymorphic source map retrieval |
| 153-255 | `getSourceMapFromJS()` | JS-based source map discovery |
| 258-272 | `writeFile()` | Safe file writing with directory creation |
| 275-278 | `cleanWindows()` | Windows path sanitization |
| 280-364 | `main()` | Entry point and orchestration |

**Sources:** [main.go:1-365]()

---

## Function Call Graph

Understanding the relationship between functions is essential for modification:

```mermaid
graph TD
    main["main()<br/>(lines 280-364)"]
    flagParse["flag.Parse()<br/>(line 292)"]
    getSourceMap["getSourceMap()<br/>(lines 53-149)"]
    getSourceMapFromJS["getSourceMapFromJS()<br/>(lines 153-255)"]
    writeFile["writeFile()<br/>(lines 258-272)"]
    cleanWindows["cleanWindows()<br/>(lines 275-278)"]
    
    main --> flagParse
    main --> getSourceMap
    main --> getSourceMapFromJS
    main --> writeFile
    
    getSourceMapFromJS --> getSourceMap
    
    writeFile --> cleanWindows
    
    subgraph "Standard Library Calls"
        httpNewRequest["http.NewRequest()"]
        httpClientDo["http.Client.Do()"]
        jsonUnmarshal["json.Unmarshal()"]
        osReadFile["os.ReadFile()"]
        osWriteFile["os.WriteFile()"]
        osMkdirAll["os.MkdirAll()"]
    end
    
    getSourceMap --> httpNewRequest
    getSourceMap --> httpClientDo
    getSourceMap --> jsonUnmarshal
    getSourceMap --> osReadFile
    
    getSourceMapFromJS --> httpNewRequest
    getSourceMapFromJS --> httpClientDo
    
    writeFile --> osMkdirAll
    writeFile --> osWriteFile
```

**Key Function Relationships:**

- **`main()`** orchestrates the entire flow: parses flags, calls retrieval functions, writes output
- **`getSourceMapFromJS()`** calls `getSourceMap()` after discovering the source map URL
- **`writeFile()`** calls `cleanWindows()` conditionally based on runtime OS
- **Both retrieval functions** create HTTP clients with identical configuration patterns

**Sources:** [main.go:53-364]()

---

## Development Workflow

### Building and Testing

```mermaid
graph LR
    Edit["Edit Code<br/>main.go"]
    Build["go build"]
    Test["Manual Test<br/>./sourcemapper"]
    Debug["Debug<br/>with logs"]
    Commit["git commit"]
    
    Edit --> Build
    Build --> Test
    Test --> Debug
    Debug --> Edit
    Test --> Commit
    
    Build -.->|"Build failure"| Edit
    Test -.->|"Test failure"| Debug
```

**Development Commands:**

| Command | Purpose | Output |
|---------|---------|--------|
| `go build` | Compile binary | `sourcemapper` (or `sourcemapper.exe` on Windows) |
| `go build -o sm` | Compile with custom name | `sm` binary |
| `go run main.go <flags>` | Build and run without separate binary | Direct execution |
| `go install` | Install to `$GOPATH/bin` | System-wide binary |
| `go fmt` | Format code to Go standards | Formatted `main.go` |
| `go vet` | Static analysis | Error/warning messages |

**Sources:** [main.go:1-365](), [go.mod:1-3]()

### Debugging Techniques

The codebase uses Go's `log` package for debug output. All log statements use the `log.Printf` and `log.Fatal` functions:

**Log Statement Locations:**

| Lines | Function | Log Type |
|-------|----------|----------|
| 57 | `getSourceMap()` | Info: Retrieval start |
| 90 | `getSourceMap()` | Info: Headers being set |
| 113-114 | `getSourceMap()` | Warning: Non-200 status |
| 141 | `getSourceMap()` | Info: JSON parsing |
| 156 | `getSourceMapFromJS()` | Info: JS retrieval start |
| 216 | `getSourceMapFromJS()` | Info: Header discovery |
| 232 | `getSourceMapFromJS()` | Info: Comment discovery |
| 270 | `writeFile()` | Info: File write |
| 327 | `main()` | Info: Source map stats |

To add custom debugging:

```go
// Add before line 327 in main()
log.Printf("[DEBUG] Processing %d sources with %d content entries", 
    len(sm.Sources), len(sm.SourcesContent))
```

**Sources:** [main.go:57](), [main.go:90](), [main.go:113-114](), [main.go:141](), [main.go:156](), [main.go:216](), [main.go:232](), [main.go:270](), [main.go:327]()

---

## Key Extension Points

### Adding New Input Sources

To add support for a new source type (e.g., FTP, AWS S3), modify `getSourceMap()`:

**Current Structure:**
```
getSourceMap() handles:
- HTTP/HTTPS (lines 67-119)
- Data URIs (lines 120-132)
- Local files (lines 62-65, 133-138)
```

**Extension Pattern:**
Add a new `else if` clause in [main.go:67-138]() for the new scheme:

```go
// After line 132, add:
} else if u.Scheme == "ftp" {
    // Implement FTP retrieval
    body, err = retrieveFromFTP(u)
    if err != nil {
        log.Fatalln(err)
    }
```

**Sources:** [main.go:53-149]()

### Adding New CLI Flags

To add a new flag, modify the flag definitions in `main()`:

**Current Flags:**
- [main.go:285]() - `output` (string)
- [main.go:286]() - `url` (string)
- [main.go:287]() - `jsurl` (string)
- [main.go:288]() - `proxy` (string)
- [main.go:290]() - `insecure` (bool)
- [main.go:291]() - `header` (custom type)

**Extension Pattern:**
```go
// After line 291, add:
flag.IntVar(&conf.timeout, "timeout", 30, "HTTP timeout in seconds")

// Then use in http.Client configuration (around line 84):
client = http.Client{
    Transport: tr,
    Timeout:   time.Duration(conf.timeout) * time.Second,
}
```

**Sources:** [main.go:285-291]()

### Adding Output Formats

The current implementation writes plain source files. To add alternative formats (e.g., zip archive, tarball):

**Current Output Logic:**
[main.go:348-361]() iterates over sources and writes individual files using `writeFile()`.

**Extension Pattern:**
Create a new function similar to `writeFile()` but with different output format:

```go
// Add after cleanWindows() around line 278
func writeZip(outPath string, sources []string, contents []string) error {
    // Create zip archive with all sources
    // Return error if failed
}

// Modify main() around line 348:
if conf.outputFormat == "zip" {
    err := writeZip(conf.outdir, sm.Sources, sm.SourcesContent)
} else {
    // Existing file-by-file logic
}
```

**Sources:** [main.go:348-361](), [main.go:258-272]()

---

## Common Modification Scenarios

### Scenario 1: Adding Authentication Schemes

**Goal:** Add support for bearer token authentication instead of custom headers.

**Modifications Required:**

1. Add flag in [main.go:285-291]():
```go
flag.StringVar(&conf.token, "token", "", "Bearer token for authentication")
```

2. Set Authorization header in [main.go:88-101]():
```go
if conf.token != "" {
    req.Header.Set("Authorization", "Bearer " + conf.token)
}
```

**Sources:** [main.go:88-101](), [main.go:285-291]()

### Scenario 2: Adding Progress Indication

**Goal:** Show progress when processing multiple source files.

**Modifications Required:**

1. Add progress logging in [main.go:348-361]():
```go
for i, sourcePath := range sm.Sources {
    log.Printf("[.] Processing file %d/%d: %s", i+1, len(sm.Sources), sourcePath)
    // Existing logic...
}
```

**Sources:** [main.go:348-361]()

### Scenario 3: Supporting Source Map Version 4

**Goal:** Add support for future source map versions.

**Modifications Required:**

1. Update validation in [main.go:337-339]():
```go
if sm.Version != 3 && sm.Version != 4 {
    log.Println("[!] Sourcemap is not version 3 or 4. This is untested!")
}
```

2. Add version-specific parsing logic in [main.go:142-148]() if format differs.

**Sources:** [main.go:337-339](), [main.go:142-148]()

---

## Platform-Specific Considerations

### Windows Path Handling

The `cleanWindows()` function at [main.go:275-278]() sanitizes paths for Windows:

```
Removes characters: ? % * | : " < >
Used at: line 352 (conditionally when runtime.GOOS == "windows")
```

**Modification Guidance:**
If adding new path operations, ensure Windows compatibility by:
1. Using `filepath.Join()` instead of string concatenation
2. Calling `cleanWindows()` on user-supplied paths when on Windows
3. Testing on Windows if path handling code is modified

**Sources:** [main.go:275-278](), [main.go:351-353]()

### TLS Configuration

TLS handling is configured at [main.go:76-78]() and [main.go:171-173]():

```go
if insecureTLS {
    tr.TLSClientConfig = &tls.Config{InsecureSkipVerify: true}
}
```

**Security Note:** The `-insecure` flag is intended for development/testing only. If modifying TLS code, maintain clear warnings about security implications.

**Sources:** [main.go:76-78](), [main.go:171-173]()

---

## Testing Strategy

Currently, the project has no automated test suite. When adding tests:

### Recommended Test Structure

```
sourcemapper/
├── main.go
├── main_test.go          # New file for tests
└── testdata/
    ├── sample.map        # Test source maps
    └── sample.js         # Test JavaScript files
```

### Example Test Cases

**Unit Tests:**
- `TestCleanWindows()` - Verify path sanitization
- `TestHeaderList()` - Verify flag.Value implementation
- `TestSourceMapParsing()` - Verify JSON unmarshaling

**Integration Tests:**
- Test HTTP retrieval with local test server
- Test file system operations with temp directories
- Test complete pipeline with sample data

**Implementation Example:**
```go
// main_test.go
func TestCleanWindows(t *testing.T) {
    input := "path/with:invalid*chars?.txt"
    expected := "path/withinvalidchars.txt"
    result := cleanWindows(input)
    if result != expected {
        t.Errorf("Expected %s, got %s", expected, result)
    }
}
```

**Sources:** [main.go:275-278]()

---

## Build Configuration

### Go Module Configuration

The [go.mod:1-3]() file specifies:

```
module github.com/denandz/sourcemapper
go 1.16
```

**Implications:**
- Minimum Go version: 1.16
- No external dependencies (implied by lack of require statements)
- Module path for imports: `github.com/denandz/sourcemapper`

### Cross-Platform Builds

To build for different platforms:

| Target | Command |
|--------|---------|
| Linux AMD64 | `GOOS=linux GOARCH=amd64 go build` |
| Windows AMD64 | `GOOS=windows GOARCH=amd64 go build` |
| macOS ARM64 | `GOOS=darwin GOARCH=arm64 go build` |
| Linux ARM | `GOOS=linux GOARCH=arm go build` |

**Sources:** [go.mod:1-3]()

---

## Code Style Guidelines

The codebase follows standard Go conventions:

**Formatting:**
- Use `go fmt` before committing
- Tabs for indentation (Go standard)
- 80-120 character line limit (soft limit)

**Naming Conventions:**
- Functions: camelCase (e.g., `getSourceMap`, `cleanWindows`)
- Types: PascalCase (e.g., `sourceMap`, `headerList`)
- Private functions start with lowercase (all functions are currently private)
- Public exports would start with uppercase (none currently exported)

**Error Handling:**
- Fatal errors use `log.Fatal()` or `log.Fatalln()`
- Recoverable errors are returned and handled by caller
- HTTP non-200 responses logged as warnings but processing continues

**Sources:** [main.go:1-365]()

---

## Contributing Workflow

For developers wishing to contribute:

1. **Fork** the repository on GitHub
2. **Clone** your fork locally
3. **Create** a feature branch: `git checkout -b feature-name`
4. **Make** changes and test thoroughly
5. **Format** code: `go fmt`
6. **Commit** with descriptive messages
7. **Push** to your fork
8. **Submit** pull request to main repository

**Commit Message Guidelines:**
- Use present tense: "Add feature" not "Added feature"
- Reference issue numbers: "Fix #123: Handle edge case"
- Keep first line under 50 characters
- Add detailed description if needed

---

## Further Reading

- For detailed architecture information: [Technical Architecture](#4)
- For building instructions: [Building from Source](#5.1)
- For project structure details: [Project Structure](#5.2)
- For dependency information: [Dependencies](#5.3)

---

