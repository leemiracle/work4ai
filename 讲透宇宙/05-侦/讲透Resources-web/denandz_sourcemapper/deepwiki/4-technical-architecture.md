<!-- source: DeepWiki mcp.deepwiki.com · repo denandz/sourcemapper · page 4 Technical Architecture · fetched 2026-11-16 -->

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.go](main.go)

</details>



## Purpose and Scope

This document provides a deep technical analysis of the `sourcemapper` codebase architecture. It explains how the system is structured, how components interact, and the design decisions implemented in the code. This page is intended for developers who want to understand the implementation details, contribute to the project, or build similar tools.

For user-facing documentation on how to use the tool, see [User Guide](#3). For information on building and modifying the code, see [Developer Guide](#5).

## System Overview

`sourcemapper` is implemented as a single-file Go application (`main.go`) with a straightforward procedural architecture. The system consists of approximately 365 lines of code organized into distinct functional layers without external dependencies beyond the Go standard library.

The architecture follows a linear pipeline model where each stage transforms data and passes it to the next stage. There is no complex state management, no concurrency, and no persistent storage—the tool operates as a single-execution command-line utility that reads source maps and writes source files.

**Sources:** [main.go:1-365]()

## Component Architecture

The following diagram shows the actual code entities (functions, structs, types) that comprise the system and their relationships:

```mermaid
graph TB
    subgraph "Entry Point"
        main["main()"]
    end
    
    subgraph "Configuration Types"
        config["config struct<br/>-outdir string<br/>-url string<br/>-jsurl string<br/>-proxy string<br/>-insecure bool<br/>-headers headerList"]
        headerList["headerList type<br/>[]string<br/>String() string<br/>Set(value string) error"]
    end
    
    subgraph "Data Model"
        sourceMap["sourceMap struct<br/>-Version int<br/>-Sources []string<br/>-SourcesContent []string"]
    end
    
    subgraph "Retrieval Functions"
        getSourceMap["getSourceMap()<br/>Polymorphic Retrieval"]
        getSourceMapFromJS["getSourceMapFromJS()<br/>Discovery + Retrieval"]
    end
    
    subgraph "File System Functions"
        writeFile["writeFile(p, content)<br/>Safe File Writing"]
        cleanWindows["cleanWindows(p)<br/>Path Sanitization"]
    end
    
    subgraph "External Dependencies"
        flagPkg["flag package<br/>CLI parsing"]
        httpPkg["net/http package<br/>HTTP client"]
        jsonPkg["encoding/json<br/>JSON parsing"]
        osPkg["os package<br/>File I/O"]
    end
    
    main --> config
    main --> headerList
    main --> flagPkg
    main --> getSourceMap
    main --> getSourceMapFromJS
    main --> writeFile
    
    getSourceMap --> httpPkg
    getSourceMap --> jsonPkg
    getSourceMap --> osPkg
    getSourceMap --> sourceMap
    
    getSourceMapFromJS --> httpPkg
    getSourceMapFromJS --> getSourceMap
    
    writeFile --> osPkg
    writeFile --> cleanWindows
    
    headerList -.->|"implements"| flagPkg
```

**Key Architectural Characteristics:**

| Characteristic | Implementation |
|---------------|----------------|
| **File Structure** | Single file (`main.go`) with 365 lines |
| **Packages** | Single `main` package, no internal packages |
| **Data Structures** | 3 primary types: `config`, `sourceMap`, `headerList` |
| **Core Functions** | 5 main functions: `main`, `getSourceMap`, `getSourceMapFromJS`, `writeFile`, `cleanWindows` |
| **Dependencies** | 0 external, 10 standard library packages |
| **Concurrency** | None - sequential execution |
| **State Management** | None - stateless execution |

**Sources:** [main.go:1-20](), [main.go:24-49]()

## Data Structures

The system uses three primary data structures that represent configuration, source map data, and HTTP headers:

### sourceMap Struct

```
type sourceMap struct {
    Version        int      `json:"version"`
    Sources        []string `json:"sources"`
    SourcesContent []string `json:"sourcesContent"`
}
```

The `sourceMap` struct models the JavaScript Source Map v3 format with JSON tags for unmarshaling. Only three fields are extracted from the source map file—the tool ignores other fields like `names`, `mappings`, and `file` as they are not needed for source reconstruction.

**Location:** [main.go:24-28]()

### config Struct

```
type config struct {
    outdir   string
    url      string
    jsurl    string
    proxy    string
    insecure bool
    headers  headerList
}
```

The `config` struct aggregates all command-line arguments into a single data transfer object. Fields use private visibility (lowercase names) as they are only used within the `main` package. The struct is populated by the `flag` package during initialization.

**Location:** [main.go:31-38]()

### headerList Type

```
type headerList []string

func (i *headerList) String() string
func (i *headerList) Set(value string) error
```

The `headerList` type is a custom type that implements the `flag.Value` interface, enabling accumulation of multiple `-header` flags. The `Set` method appends each header to the slice, and `String` returns an empty string (a requirement of the interface but unused in practice).

**Location:** [main.go:40-49]()

**Sources:** [main.go:24-49]()

## Core Function Architecture

The following diagram maps the execution flow through actual function calls with their signatures:

```mermaid
flowchart TD
    start["Program Start"]
    
    main["main()<br/>Lines 280-364"]
    flagParse["flag.Parse()<br/>Parses CLI args into config"]
    validation["Validation Logic<br/>Lines 294-311"]
    
    urlPath["conf.url != ''"]
    jsurlPath["conf.jsurl != ''"]
    
    getSourceMap["getSourceMap(source, headers, insecureTLS, proxyURL)<br/>Lines 53-149<br/>Returns (sourceMap, error)"]
    
    getSourceMapFromJS["getSourceMapFromJS(jsurl, headers, insecureTLS, proxyURL)<br/>Lines 153-255<br/>Returns (sourceMap, error)"]
    
    parseJSON["json.Unmarshal(body, &m)<br/>Line 142"]
    
    iteration["for i, sourcePath := range sm.Sources<br/>Lines 348-361"]
    
    cleanWindows["cleanWindows(sourcePath)<br/>Lines 275-278<br/>Windows-only"]
    
    writeFile["writeFile(scriptPath, scriptData)<br/>Lines 258-272<br/>Returns error"]
    
    mkdirAll["os.MkdirAll(dir, 0700)<br/>Line 264"]
    osWriteFile["os.WriteFile(p, content, 0600)<br/>Line 271"]
    
    done["Program Exit"]
    
    start --> main
    main --> flagParse
    flagParse --> validation
    
    validation --> urlPath
    validation --> jsurlPath
    
    urlPath --> getSourceMap
    jsurlPath --> getSourceMapFromJS
    
    getSourceMapFromJS --> getSourceMap
    
    getSourceMap --> parseJSON
    parseJSON --> iteration
    
    iteration --> cleanWindows
    cleanWindows --> writeFile
    
    writeFile --> mkdirAll
    mkdirAll --> osWriteFile
    
    osWriteFile --> iteration
    iteration --> done
```

**Sources:** [main.go:280-364](), [main.go:53-149](), [main.go:153-255](), [main.go:258-272]()

## Retrieval Engine

The retrieval layer implements polymorphic source map retrieval through two primary functions:

### getSourceMap Function

The `getSourceMap` function handles direct retrieval of source map content from three types of sources:

| Source Type | Detection Logic | Implementation |
|------------|-----------------|----------------|
| **HTTP/HTTPS** | `url.ParseRequestURI()` succeeds, scheme is `http` or `https` | Lines 67-119: HTTP client with custom transport |
| **Data URI** | `url.ParseRequestURI()` succeeds, scheme is `data` | Lines 120-132: Base64 decode from URI |
| **Local File** | `url.ParseRequestURI()` fails OR unknown scheme | Lines 61-66, 133-138: `os.ReadFile()` |

The function signature is:

```
func getSourceMap(source string, headers []string, insecureTLS bool, proxyURL url.URL) (m sourceMap, err error)
```

**HTTP Client Configuration:**

The HTTP path constructs a custom `http.Client` with a configured `http.Transport`:

- **TLS Configuration:** If `insecureTLS` is true, sets `tr.TLSClientConfig = &tls.Config{InsecureSkipVerify: true}` [main.go:76-78]()
- **Proxy Configuration:** If `proxyURL` is provided, sets `tr.Proxy = http.ProxyURL(&proxyURL)` [main.go:80-82]()
- **Header Injection:** Custom headers are parsed using `textproto.Reader` and converted to `http.Header` [main.go:88-101]()

**Data URI Handling:**

Data URIs follow the format `data:[<mediatype>][;base64],<data>`. The implementation splits on `,` and Base64-decodes the second chunk [main.go:121-131]().

**Sources:** [main.go:53-149]()

### getSourceMapFromJS Function

The `getSourceMapFromJS` function implements the TC39 Source Map discovery specification. It fetches a JavaScript file and searches for source map references using a priority-ordered discovery mechanism:

```mermaid
flowchart LR
    fetch["HTTP GET JavaScript File"]
    checkHeaders["Check HTTP Headers<br/>SourceMap<br/>X-SourceMap (deprecated)"]
    parseBody["Parse Body for<br/>//[@#] sourceMappingURL=(.*)"]
    resolve["URL Resolution<br/>Absolute vs Relative"]
    retrieve["getSourceMap()"]
    
    fetch --> checkHeaders
    checkHeaders -->|"Found"| resolve
    checkHeaders -->|"Not Found"| parseBody
    parseBody -->|"Found"| resolve
    parseBody -->|"Not Found"| error["Return Error"]
    resolve --> retrieve
```

**Discovery Priority (per TC39 spec):**

1. **HTTP Header Check:** First checks `SourceMap` header, then falls back to deprecated `X-SourceMap` header [main.go:211-213]()
2. **Comment Parsing:** If headers are absent, searches JavaScript body for `//[@#] sourceMappingURL=(.*)` comments [main.go:226-227]()
3. **Last Match Wins:** If multiple comments exist, only the last match is valid per specification [main.go:225-231]()

**URL Resolution:**

Source map URLs may be absolute or relative. The function uses `url.ParseRequestURI()` to detect absolute URLs; if that fails, it uses `u.Parse(sourceMap)` to resolve relative URLs against the JavaScript file's base URL [main.go:241-248]().

**Security Note:** The function includes an SSRF (Server-Side Request Forgery) vulnerability warning at [main.go:236-237]() because it will make HTTP requests to URLs specified in untrusted JavaScript files.

**Sources:** [main.go:153-255]()

## File System Operations

The file system layer implements safe file writing with path traversal prevention and OS-specific path sanitization:

### writeFile Function

The `writeFile` function performs secure file writing with the following safety measures:

```
func writeFile(p string, content string) error
```

**Safety Mechanisms:**

| Mechanism | Implementation | Location |
|-----------|----------------|----------|
| **Path Cleaning** | `filepath.Clean(p)` removes `.` and `..` components | Line 259 |
| **Directory Creation** | `os.MkdirAll()` with mode `0700` (owner-only) | Line 264 |
| **Restrictive Permissions** | Files written with mode `0600` (owner read/write only) | Line 271 |
| **Directory Existence Check** | `os.Stat()` before attempting creation | Line 261 |

**Sources:** [main.go:258-272]()

### cleanWindows Function

Windows filesystems prohibit certain characters in filenames. The `cleanWindows` function removes these characters:

```
func cleanWindows(p string) string
```

**Sanitized Characters:** `? % * | : " < >`

The function uses a regex pattern `[?%*|:"<>]` and replaces matches with empty strings [main.go:276-277](). This function is only invoked when `runtime.GOOS == "windows"` [main.go:351-353]().

**Path Traversal Prevention:**

The main function prepends a `/` to all source paths before cleaning: `sourcePath = "/" + sourcePath` [main.go:349](). This prevents `filepath.Clean()` from ignoring leading `..` components, which could otherwise cause path traversal vulnerabilities.

**Sources:** [main.go:275-278](), [main.go:349-353]()

## Processing Pipeline Stages

The following table details each stage of the processing pipeline with its corresponding code locations:

| Stage | Entry Point | Input | Output | Error Handling |
|-------|------------|-------|--------|----------------|
| **1. Configuration** | [main.go:285-292]() | `os.Args` | `config` struct | `flag.Usage()` on error |
| **2. Validation** | [main.go:294-311]() | `config` | Validated config | Exit if invalid |
| **3. Retrieval** | [main.go:316-324]() | URL or JS URL | Raw source map bytes | `log.Fatal()` on error |
| **4. Parsing** | [main.go:142]() | JSON bytes | `sourceMap` struct | `log.Printf()` warning, continues |
| **5. Validation** | [main.go:329-339]() | `sourceMap` | Validated source map | `log.Fatal()` if empty |
| **6. Output Directory Setup** | [main.go:341-346]() | `config.outdir` | Created directory | `log.Fatal()` on error |
| **7. File Writing** | [main.go:348-361]() | Source paths & content | Filesystem tree | `log.Printf()` warning, continues |

**Error Handling Strategy:**

- **Fatal Errors:** Configuration errors, network failures, and missing sources trigger `log.Fatal()` which exits the program [main.go:64, 106, 161, 330, 334]()
- **Non-Fatal Errors:** File write errors and non-200 HTTP status codes log warnings but allow execution to continue [main.go:112-115, 359]()
- **JSON Parsing Errors:** Source map parsing errors log a warning but do not halt execution [main.go:145-146]()

**Sources:** [main.go:280-364]()

## HTTP Client Configuration

The HTTP client is constructed identically in both `getSourceMap` and `getSourceMapFromJS` with the following configuration chain:

```mermaid
graph LR
    Transport["http.Transport{}"]
    TLSConfig["TLS Configuration<br/>InsecureSkipVerify"]
    ProxyConfig["Proxy Configuration<br/>http.ProxyURL"]
    Client["http.Client{Transport: tr}"]
    Request["http.Request"]
    HeaderParsing["Header Parsing<br/>textproto.Reader"]
    
    Transport --> TLSConfig
    Transport --> ProxyConfig
    TLSConfig --> Client
    ProxyConfig --> Client
    Client --> Request
    HeaderParsing --> Request
```

**Transport Configuration Steps:**

1. **Initialize:** Create `tr := &http.Transport{}` [main.go:70, 165]()
2. **TLS:** If `-insecure` flag is set, configure `tr.TLSClientConfig = &tls.Config{InsecureSkipVerify: true}` [main.go:76-78, 171-173]()
3. **Proxy:** If `-proxy` flag is set, configure `tr.Proxy = http.ProxyURL(&proxyURL)` [main.go:80-82, 175-177]()
4. **Client:** Create `client = http.Client{Transport: tr}` [main.go:84-86, 179-181]()

**Header Processing:**

Custom headers are injected using a multi-step process:

1. **Join:** Concatenate all headers with `\r\n` separators and add trailing `\r\n\r\n` [main.go:89, 184]()
2. **Parse:** Use `textproto.NewReader()` to parse MIME headers [main.go:92-94, 187-189]()
3. **Convert:** Cast `mimeHeader` to `http.Header` type [main.go:100, 195]()
4. **Assign:** Set `req.Header = http.Header(mimeHeader)` [main.go:100, 195]()

This approach allows users to specify headers in standard HTTP format (e.g., `Cookie: session=abc`) while ensuring proper parsing of multi-line or complex header values.

**Sources:** [main.go:70-101](), [main.go:165-196]()

## Design Patterns and Principles

### Polymorphic Retrieval

The `getSourceMap` function implements a form of polymorphism through runtime type detection rather than interface-based dispatch:

```
if err != nil {
    // Local file
} else if u.Scheme == "http" || u.Scheme == "https" {
    // HTTP retrieval
} else if u.Scheme == "data" {
    // Data URI
} else {
    // Fallback to local file
}
```

This pattern allows a single function to handle multiple input types without requiring callers to know the source type in advance.

**Sources:** [main.go:59-139]()

### Recursive Discovery

The `getSourceMapFromJS` function delegates to `getSourceMap` after discovering the source map URL [main.go:250](). This recursive relationship allows the discovery logic to remain separate from the retrieval logic while still supporting the full range of source map locations (HTTP, data URI, local file).

**Sources:** [main.go:250]()

### Progressive Enhancement

The tool continues execution even when encountering certain errors:

- Non-200 HTTP status codes with body content trigger a warning but continue [main.go:112-115]()
- Individual file write errors log a warning but don't stop processing remaining files [main.go:358-360]()
- JSON parse errors generate warnings but attempt to use the parsed data anyway [main.go:144-146]()

This design prioritizes extracting as much data as possible over strict error handling.

**Sources:** [main.go:112-115](), [main.go:144-146](), [main.go:358-360]()

### Security by Default

The file system operations implement security-first defaults:

- **Restrictive Permissions:** Directories created with `0700`, files with `0600` [main.go:264, 271]()
- **Path Sanitization:** All paths pass through `filepath.Clean()` [main.go:259]()
- **Path Traversal Prevention:** Prepend `/` to prevent `..` bypass [main.go:349]()
- **OS-Specific Cleaning:** Windows path sanitization on applicable platforms [main.go:351-353]()

**Sources:** [main.go:259](), [main.go:264](), [main.go:271](), [main.go:349](), [main.go:351-353]()

## Code Organization

The entire codebase is organized in a single file with the following structure:

| Line Range | Component | Purpose |
|-----------|-----------|---------|
| 1-20 | Package and imports | Package declaration and standard library imports |
| 24-28 | `sourceMap` struct | Source map data model |
| 31-38 | `config` struct | CLI configuration aggregator |
| 40-49 | `headerList` type | Custom flag type for header accumulation |
| 53-149 | `getSourceMap` function | Polymorphic source map retrieval |
| 153-255 | `getSourceMapFromJS` function | Source map discovery from JavaScript |
| 258-272 | `writeFile` function | Safe file writing |
| 275-278 | `cleanWindows` function | Windows path sanitization |
| 280-364 | `main` function | Entry point and orchestration |

This single-file organization keeps the codebase simple and easy to navigate, with clear separation of concerns through function boundaries rather than package boundaries.

**Sources:** [main.go:1-365]()

---

