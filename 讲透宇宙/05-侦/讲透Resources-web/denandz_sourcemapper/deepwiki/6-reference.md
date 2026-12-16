<!-- source: DeepWiki mcp.deepwiki.com · repo denandz/sourcemapper · page 6 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.go](main.go)

</details>



This page provides comprehensive reference material for the sourcemapper tool, including complete documentation of all command-line options, data structures, supported protocols, and technical specifications. This serves as a lookup resource for developers and users who need precise technical details about how sourcemapper operates.

For step-by-step usage instructions, see [User Guide](#3). For architectural details about how these components work internally, see [Technical Architecture](#4). For security implications of these features, see [Security Considerations](#6.3).

## Configuration Structure

The `config` struct serves as the central configuration object for sourcemapper. It is populated from command-line flags and passed through the application's execution flow.

```mermaid
graph TD
    subgraph "Command-Line Arguments"
        CLIArgs["os.Args"]
    end
    
    subgraph "Configuration Object: config struct"
        ConfigStruct["config"]
        OutDir["outdir: string"]
        URL["url: string"]
        JSURL["jsurl: string"]
        Proxy["proxy: string"]
        Insecure["insecure: bool"]
        Headers["headers: headerList"]
    end
    
    subgraph "Derived Objects"
        ProxyURL["proxyURL: url.URL"]
        HTTPClient["http.Client"]
        HTTPTransport["http.Transport"]
    end
    
    CLIArgs -->|"flag.Parse()"| ConfigStruct
    ConfigStruct --> OutDir
    ConfigStruct --> URL
    ConfigStruct --> JSURL
    ConfigStruct --> Proxy
    ConfigStruct --> Insecure
    ConfigStruct --> Headers
    
    Proxy -->|"url.Parse()"| ProxyURL
    Insecure -->|"TLSClientConfig"| HTTPTransport
    ProxyURL -->|"http.ProxyURL()"| HTTPTransport
    HTTPTransport --> HTTPClient
    Headers -->|"textproto.ReadMIMEHeader()"| HTTPClient
```

**Sources:** [main.go:31-38](), [main.go:285-292]()

## Command-Line Flags Reference

All command-line flags are parsed using the `flag` package and stored in the `config` struct.

| Flag | Type | Required | Mutually Exclusive With | Default | Description |
|------|------|----------|------------------------|---------|-------------|
| `-output` | string | Yes | - | "" | Output directory where source tree will be recreated |
| `-url` | string | Conditional* | `-jsurl` | "" | Direct URL or file path to source map file |
| `-jsurl` | string | Conditional* | `-url` | "" | URL to JavaScript file for source map discovery |
| `-proxy` | string | No | - | "" | HTTP/HTTPS proxy URL (e.g., `http://proxy.example.com:8080`) |
| `-insecure` | boolean | No | - | false | Skip TLS certificate verification |
| `-header` | string (multi) | No | - | [] | HTTP headers to send with requests (can be specified multiple times) |
| `-help` | boolean | No | - | false | Display usage information and exit |

\* Either `-url` or `-jsurl` must be specified (but not both).

**Validation Logic:**
- [main.go:294-296](): Validates that `-output` is provided and exactly one of `-url` or `-jsurl` is specified
- [main.go:299-303](): Validates mutual exclusivity of `-url` and `-jsurl`
- [main.go:305-311](): Validates and parses `-proxy` URL if provided

**Sources:** [main.go:285-292](), [main.go:294-303]()

## Data Structures

### sourceMap struct

The `sourceMap` struct represents a parsed JavaScript Source Map v3 document.

```mermaid
graph LR
    subgraph "JSON Source Map File"
        JSONFile["Source Map JSON"]
        JSONVersion["version: int"]
        JSONSources["sources: []string"]
        JSONSourcesContent["sourcesContent: []string"]
    end
    
    subgraph "Go Data Structure: sourceMap"
        SMStruct["sourceMap struct"]
        Version["Version: int"]
        Sources["Sources: []string"]
        SourcesContent["SourcesContent: []string"]
    end
    
    subgraph "Output File System"
        FilePath["File Path"]
        FileContent["File Content"]
    end
    
    JSONFile -->|"json.Unmarshal()"| SMStruct
    JSONVersion -->|"json tag: version"| Version
    JSONSources -->|"json tag: sources"| Sources
    JSONSourcesContent -->|"json tag: sourcesContent"| SourcesContent
    
    Sources -->|"Iterate: sm.Sources[i]"| FilePath
    SourcesContent -->|"Iterate: sm.SourcesContent[i]"| FileContent
    
    FilePath -->|"writeFile()"| FileSystem["File System"]
    FileContent -->|"writeFile()"| FileSystem
```

| Field | JSON Tag | Type | Purpose |
|-------|----------|------|---------|
| `Version` | `version` | int | Source map format version (expected: 3) |
| `Sources` | `sources` | []string | Array of original source file paths |
| `SourcesContent` | `sourcesContent` | []string | Array of original source file contents (parallel to `Sources`) |

**Version Validation:**
- [main.go:337-339](): Logs warning if version is not 3 but continues processing
- Expected version: 3 (JavaScript Source Map v3 specification)

**Content Validation:**
- [main.go:329-331](): Fatal error if `Sources` array is empty
- [main.go:333-335](): Fatal error if `SourcesContent` array is empty
- Assumption: `Sources` and `SourcesContent` arrays have parallel indices

**Sources:** [main.go:24-28](), [main.go:327-339]()

### headerList type

The `headerList` type implements the `flag.Value` interface to accumulate multiple `-header` flags.

| Method | Signature | Purpose |
|--------|-----------|---------|
| `String()` | `() string` | Returns empty string (required by `flag.Value` interface) |
| `Set()` | `(value string) error` | Appends header to list; called for each `-header` flag |

**Usage Pattern:**
```
./sourcemapper -header "Cookie: session=abc" -header "Authorization: Bearer token"
```

Results in `headerList`: `["Cookie: session=abc", "Authorization: Bearer token"]`

**Processing:**
- [main.go:88-101](): Headers are joined with `\r\n`, parsed as MIME headers, and set on HTTP request
- Headers are parsed using `textproto.ReadMIMEHeader()` for RFC-compliant parsing

**Sources:** [main.go:40-49](), [main.go:88-101]()

## Supported URL Schemes

The `getSourceMap` function supports three distinct URL schemes for source map retrieval.

| Scheme | Pattern | Handler | Example |
|--------|---------|---------|---------|
| `http` | `http://...` | HTTP GET request via `http.Client` | `http://example.com/app.js.map` |
| `https` | `https://...` | HTTP GET request via `http.Client` | `https://example.com/app.js.map` |
| `data` | `data:application/json;base64,...` | Base64 decoding of embedded data | `data:application/json;base64,eyJ2ZXJ...` |
| File path | No scheme or invalid URI | Local file system read via `os.ReadFile` | `/path/to/file.map` or `./relative.map` |

**Scheme Detection Logic:**
- [main.go:59-66](): `url.ParseRequestURI()` determines if source is URL or file path
- [main.go:67-119](): Scheme-specific handling based on `u.Scheme` value
- [main.go:120-131](): Data URI handling with base64 decoding

**Data URI Format:**
- Expected format: `data:application/json;base64,<base64_encoded_json>`
- [main.go:121-124](): Splits on `,` to separate metadata from payload
- [main.go:126-129](): Base64 decodes the payload

**Sources:** [main.go:53-149]()

## HTTP Protocol Behavior

### Request Configuration

The HTTP client is configured with several customizable behaviors.

```mermaid
graph TD
    subgraph "Configuration Inputs"
        ProxyFlag["-proxy flag"]
        InsecureFlag["-insecure flag"]
        HeadersFlag["-header flags"]
    end
    
    subgraph "HTTP Client Construction"
        Transport["http.Transport"]
        TLSConfig["tls.Config"]
        ProxyFunc["http.ProxyURL()"]
        Client["http.Client"]
        Request["http.Request"]
    end
    
    subgraph "HTTP Request Execution"
        DoRequest["client.Do(req)"]
        Response["http.Response"]
    end
    
    InsecureFlag -->|"InsecureSkipVerify: true"| TLSConfig
    TLSConfig --> Transport
    ProxyFlag -->|"url.URL"| ProxyFunc
    ProxyFunc --> Transport
    Transport --> Client
    
    HeadersFlag -->|"textproto.ReadMIMEHeader()"| Request
    Request --> DoRequest
    Client --> DoRequest
    DoRequest --> Response
```

**Transport Configuration:**
- [main.go:70](): `http.Transport` created for each request
- [main.go:76-78](): TLS verification disabled if `-insecure` flag set
- [main.go:80-82](): Proxy configured if `-proxy` flag provided

**Header Configuration:**
- [main.go:88-101](): Custom headers joined with `\r\n\r\n` and parsed as MIME headers
- Headers are logged before request: [main.go:90]()
- Parsed headers replace `req.Header` entirely

**Sources:** [main.go:70-86](), [main.go:88-101]()

### Response Handling

| Status Code | Behavior | Code Location |
|-------------|----------|---------------|
| 200 | Normal processing continues | [main.go:112-119]() |
| Non-200 with body | Warning logged, processing continues | [main.go:112-115]() |
| Non-200 without body | Fatal error (implied by absence) | N/A |

**Response Processing:**
- [main.go:109-110](): Response body read with `io.ReadAll()`
- [main.go:110](): `defer res.Body.Close()` ensures cleanup
- [main.go:112-115](): Non-200 status codes with non-empty body generate warnings but don't halt execution

**Sources:** [main.go:103-119]()

### Source Map Discovery Headers

When using `-jsurl` mode, sourcemapper checks HTTP response headers for source map references.

| Header Name | Status | Priority | Specification |
|-------------|--------|----------|---------------|
| `SourceMap` | Current | 1st checked | TC39 Source Map Specification |
| `X-SourceMap` | Deprecated | 2nd checked (fallback) | Legacy browsers |

**Discovery Logic:**
- [main.go:211-213](): Checks `SourceMap` header first, then falls back to `X-SourceMap`
- [main.go:215-216](): Logs discovered URL if found in headers
- [main.go:218-233](): Falls back to parsing JavaScript body if no header found

**Sources:** [main.go:210-216]()

## JavaScript Source Map Discovery

The `getSourceMapFromJS` function implements the TC39 Source Map specification for discovering source map URLs from JavaScript files.

```mermaid
flowchart TD
    JSRequest["HTTP GET JavaScript File"]
    CheckHeader["Check SourceMap / X-SourceMap Header"]
    ParseBody["Parse JavaScript Body"]
    RegexMatch["Regex: //[@#] sourceMappingURL=(.*)"]
    LastMatch["Take Last Match"]
    ResolveURL["Resolve URL (Absolute or Relative)"]
    CallGetSourceMap["Call getSourceMap()"]
    
    JSRequest --> CheckHeader
    CheckHeader -->|"Header Found"| ResolveURL
    CheckHeader -->|"No Header"| ParseBody
    ParseBody --> RegexMatch
    RegexMatch -->|"Match(es) Found"| LastMatch
    RegexMatch -->|"No Match"| Error["Error: No sourcemap URL found"]
    LastMatch --> ResolveURL
    ResolveURL --> CallGetSourceMap
```

**Discovery Rules (Priority Order):**
1. HTTP `SourceMap` header ([main.go:211]())
2. HTTP `X-SourceMap` header ([main.go:212]())
3. `sourceMappingURL` comment in JavaScript body ([main.go:226-232]())

**Regex Pattern:**
- Pattern: `\/\/[@#] sourceMappingURL=(.*)`
- [main.go:226](): Compiled with `regexp.MustCompile`
- [main.go:227](): Finds all matches in body
- [main.go:231](): Only the **last** match is used (per spec: [main.go:225]())

**URL Resolution:**
- [main.go:241-248](): Attempts to parse as absolute URL first
- [main.go:242-247](): Falls back to relative URL resolution if parsing fails
- Relative URLs resolved against the JavaScript file's base URL

**Sources:** [main.go:153-255](), [main.go:225-248]()

## File System Operations

### Path Sanitization

All output paths undergo sanitization to prevent path traversal attacks and ensure OS compatibility.

| Operation | Function | Code Location | Purpose |
|-----------|----------|---------------|---------|
| Add leading slash | String concatenation | [main.go:349]() | Ensures `filepath.Clean` processes leading `..` |
| Windows character cleaning | `cleanWindows()` | [main.go:351-353]() | Removes illegal Windows path characters |
| Path cleaning | `filepath.Clean()` | [main.go:259](), [main.go:356]() | Normalizes path, removes `.` and `..` |
| Path joining | `filepath.Join()` | [main.go:356]() | Safely combines output directory with source path |

**Windows-Specific Cleaning:**
```go
// Pattern removes: ? % * | : " < >
m1 := regexp.MustCompile(`[?%*|:"<>]`)
return m1.ReplaceAllString(p, "")
```
[main.go:276-277]()

**Path Processing Flow:**
1. Prepend `/` to source path: [main.go:349]()
2. Apply OS-specific cleaning (Windows only): [main.go:351-353]()
3. Join with output directory: [main.go:356]()
4. Clean final path: [main.go:259]()

**Sources:** [main.go:257-272](), [main.go:274-278](), [main.go:348-356]()

### Directory and File Creation

| Operation | Function | Permissions | Error Handling |
|-----------|----------|-------------|----------------|
| Create output directory | `os.Mkdir()` | 0700 (rwx------) | Fatal on error |
| Create parent directories | `os.MkdirAll()` | 0700 (rwx------) | Return error (non-fatal) |
| Write file | `os.WriteFile()` | 0600 (rw-------) | Return error (logged) |

**Directory Creation:**
- [main.go:341-346](): Output directory created if it doesn't exist
- [main.go:264](): Parent directories for each file created on-demand
- Both operations use restrictive permissions (owner-only access)

**File Writing:**
- [main.go:271](): Files written with `0600` permissions (owner read/write only)
- [main.go:270](): Logs bytes written and file path
- [main.go:357-360](): Errors logged but don't halt processing of remaining files

**Sources:** [main.go:257-272](), [main.go:341-346](), [main.go:357-360]()

## Error Conditions and Exit Codes

The application uses `log.Fatal()` and `log.Fatalln()` for error conditions that should terminate execution. All fatal errors exit with code 1.

| Condition | Error Message Pattern | Code Location |
|-----------|----------------------|---------------|
| Missing required flags | (Usage displayed) | [main.go:294-296]() |
| Both `-url` and `-jsurl` provided | "[!] Both -jsurl and -url supplied" | [main.go:300-303]() |
| Invalid proxy URL | (url.Parse error) | [main.go:306-309]() |
| File read error | (os.ReadFile error) | [main.go:64](), [main.go:136]() |
| HTTP request creation error | (http.NewRequest error) | [main.go:72-74]() |
| HTTP request error | (client.Do error) | [main.go:105-107](), [main.go:200-202]() |
| Non-200 status (jsurl mode) | "[!] non-200 status code: %d" | [main.go:204-206]() |
| Header parsing error | (ReadMIMEHeader error) | [main.go:96-98]() |
| Base64 decode error (data URI) | "[!] Error base64 decoding" | [main.go:127-129]() |
| Invalid data URI format | "[!] Could not parse data URI..." | [main.go:123]() |
| Response body read error | (io.ReadAll error) | [main.go:117-119]() |
| JSON parsing error | Warning (non-fatal) | [main.go:144-146]() |
| No sources in source map | "No sources found." | [main.go:329-331]() |
| No source content in source map | "No source content found." | [main.go:333-335]() |
| Output directory creation error | (os.Mkdir error) | [main.go:342-345]() |
| No source map found (jsurl) | "[!] No sourcemap URL found" | [main.go:253]() |
| URL resolution error (jsurl) | (url.Parse error) | [main.go:245-247]() |
| getSourceMap error | (returned error) | [main.go:317-319](), [main.go:321-323]() |

**Non-Fatal Conditions:**
- Non-200 HTTP status with non-empty body (url mode): [main.go:112-115]()
- JSON parsing errors: [main.go:144-146]()
- File write errors: [main.go:357-360]()
- Non-version-3 source maps: [main.go:337-339]()

**Sources:** [main.go:294-323](), [main.go:329-339](), [main.go:357-360]()

## Logging Output

All logging uses the standard `log` package with timestamps enabled by default.

| Prefix | Level | Purpose | Example Locations |
|--------|-------|---------|------------------|
| `[+]` | Info | Normal operational messages | [main.go:57](), [main.go:141](), [main.go:270]() |
| `[.]` | Debug/Trace | Discovery and intermediate steps | [main.go:216](), [main.go:232]() |
| `[!]` | Warning/Error | Non-fatal issues | [main.go:113](), [main.go:300]() |

**Key Log Messages:**

| Message | Trigger | Code |
|---------|---------|------|
| "Retrieving Sourcemap from %.1024s" | Source map retrieval starts | [main.go:57]() |
| "Read %d bytes, parsing JSON" | JSON parsing begins | [main.go:141]() |
| "Retrieved Sourcemap with version %d, containing %d entries" | Source map parsed successfully | [main.go:327]() |
| "Writing %d bytes to %s" | Each file write | [main.go:270]() |
| "Done" | Execution complete | [main.go:363]() |
| "Retrieving JavaScript from URL: %s" | JavaScript file retrieval (jsurl mode) | [main.go:156]() |
| "Found SourceMap URI in response headers" | Header discovery success | [main.go:216]() |
| "Found SourceMap in JavaScript body" | Comment discovery success | [main.go:232]() |
| "Setting the following headers" | Custom headers being applied | [main.go:90]() |

**Sources:** [main.go:57](), [main.go:90](), [main.go:113-115](), [main.go:141](), [main.go:156](), [main.go:216](), [main.go:232](), [main.go:270](), [main.go:327](), [main.go:363]()

---

