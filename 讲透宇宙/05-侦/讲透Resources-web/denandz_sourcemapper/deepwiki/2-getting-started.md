<!-- source: DeepWiki mcp.deepwiki.com · repo denandz/sourcemapper · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [go.mod](go.mod)

</details>



This guide walks through installing `sourcemapper` and executing your first source map extraction. It covers the three installation methods and provides quick start examples for both input modes. For comprehensive usage patterns and configuration options, see [User Guide](#3). For detailed build instructions including prerequisites and platform-specific considerations, see [Building from Source](#5.1).

## Installation

`sourcemapper` is distributed as a Go module and can be installed using three methods depending on your environment and preferences.

### Method 1: Direct Installation via Go

If you have Go 1.16 or later installed, this is the simplest installation method:

```bash
go install github.com/denandz/sourcemapper@latest
```

This command downloads the source code, compiles the binary for your platform, and installs it to `$GOPATH/bin` (typically `~/go/bin`). Ensure this directory is in your system's `PATH` for easy execution.

**Sources:** [README.md:9-13](), [go.mod:3]()

### Method 2: Clone and Build

For users who prefer to inspect the source code or who don't want to rely on Go's module cache:

```bash
git clone https://github.com/denandz/sourcemapper
cd sourcemapper
go get
go build
```

This produces a `sourcemapper` binary (or `sourcemapper.exe` on Windows) in the current directory. The `go get` command downloads dependencies, and `go build` compiles the binary using [main.go]().

**Sources:** [README.md:15-22]()

### Method 3: Package Manager (BlackArch Linux)

BlackArch Linux users can install via the distribution's package manager:

```bash
pacman -S sourcemapper
```

This installs a pre-compiled binary maintained by the BlackArch package maintainers.

**Sources:** [README.md:24-28]()

### Installation Flow

```mermaid
flowchart TD
    User["User"]
    
    subgraph Installation["Installation Methods"]
        GoInstall["go install github.com/denandz/sourcemapper@latest"]
        GitClone["git clone + go build"]
        Pacman["pacman -S sourcemapper"]
    end
    
    subgraph Artifacts["Installation Artifacts"]
        GoBin["$GOPATH/bin/sourcemapper"]
        LocalBin["./sourcemapper"]
        SystemBin["/usr/bin/sourcemapper"]
    end
    
    subgraph Verification["Verification"]
        CheckVersion["./sourcemapper -help"]
        Output["Usage output displayed"]
    end
    
    User -->|"Has Go 1.16+"| GoInstall
    User -->|"Wants source inspection"| GitClone
    User -->|"Uses BlackArch"| Pacman
    
    GoInstall --> GoBin
    GitClone --> LocalBin
    Pacman --> SystemBin
    
    GoBin --> CheckVersion
    LocalBin --> CheckVersion
    SystemBin --> CheckVersion
    
    CheckVersion --> Output
```

**Sources:** [README.md:7-29](), [go.mod:1-3]()

## Quick Start Tutorial

After installation, verify that `sourcemapper` is accessible by running it without arguments. You should see usage information:

```bash
./sourcemapper
```

The tool requires at least two flags: an output directory (`-output`) and either a source map URL/path (`-url`) or a JavaScript file URL (`-jsurl`). These two input modes are mutually exclusive.

### Example 1: Extracting from a Direct Source Map URL

This example demonstrates the simplest usage pattern: providing a direct URL to a `.map` file using the `-url` flag.

```bash
./sourcemapper -output ./extracted -url https://example.com/app.js.map
```

**Execution Flow:**

```mermaid
flowchart LR
    CLI["Command Line<br/>-output ./extracted<br/>-url https://example.com/app.js.map"]
    
    FlagParse["flag.Parse()<br/>main.go:160-184"]
    Config["config struct<br/>outdir: './extracted'<br/>url: 'https://example.com/app.js.map'"]
    
    GetSM["getSourceMap()<br/>main.go:35-119"]
    
    HTTPGet["HTTP GET Request<br/>http.Client.Get()"]
    Response["HTTP Response<br/>Body: JSON bytes"]
    
    Unmarshal["json.Unmarshal()<br/>main.go:113-118"]
    SourceMap["sourceMap struct<br/>Version: 3<br/>Sources: []string<br/>SourcesContent: []string"]
    
    WriteLoop["File Write Loop<br/>main.go:215-225"]
    OutputDir["./extracted/<br/>├── webpack:/app/index.js<br/>├── webpack:/app/utils.js<br/>└── ..."]
    
    CLI --> FlagParse
    FlagParse --> Config
    Config --> GetSM
    GetSM --> HTTPGet
    HTTPGet --> Response
    Response --> Unmarshal
    Unmarshal --> SourceMap
    SourceMap --> WriteLoop
    WriteLoop --> OutputDir
```

**What happens:**

1. The `flag.Parse()` function processes command-line arguments into a `config` struct [main.go:160-184]()
2. The `getSourceMap()` function retrieves the source map [main.go:35-119]()
3. For HTTP/HTTPS URLs, an HTTP GET request fetches the file [main.go:49-81]()
4. The response body is unmarshaled into a `sourceMap` struct [main.go:113-118]()
5. A loop iterates through `sourceMap.Sources` and `sourceMap.SourcesContent` arrays [main.go:215-225]()
6. Each source file is written to the output directory with its original path preserved [main.go:140-156]()

**Expected Output:**

```
[+] Retrieving Sourcemap from https://example.com/app.js.map
[+] Read 2304527 bytes, parsing JSON
[+] Retrieved Sourcemap with version 3, containing 182 entries
[+] Writing 907665 bytes to ./extracted/webpack:/app/index.js
[+] Writing 1014 bytes to ./extracted/webpack:/app/utils.js
...
[+] done
```

**Sources:** [README.md:51-86](), [main.go:160-225]()

### Example 2: Extracting from a JavaScript File URL

This example demonstrates using the `-jsurl` flag, which triggers source map discovery from a JavaScript file. This is useful when the source map URL is embedded in the JavaScript file as a comment or HTTP header.

```bash
./sourcemapper -output ./extracted -jsurl https://example.com/app.js
```

**Execution Flow with Discovery:**

```mermaid
flowchart TD
    CLI["Command Line<br/>-output ./extracted<br/>-jsurl https://example.com/app.js"]
    
    FlagParse["flag.Parse()<br/>main.go:160-184"]
    Config["config struct<br/>outdir: './extracted'<br/>jsurl: 'https://example.com/app.js'"]
    
    GetSMJS["getSourceMapFromJS()<br/>main.go:121-158"]
    
    FetchJS["HTTP GET<br/>Fetch JavaScript file"]
    ParseHeaders["Check HTTP Headers<br/>SourceMap:<br/>X-SourceMap:"]
    
    ParseBody["Parse JS Body<br/>regexp.MustCompile()<br/>//# sourceMappingURL="]
    
    ResolveURL["Resolve Source Map URL<br/>url.Parse()<br/>Absolute/Relative/Data URI"]
    
    CallGetSM["Call getSourceMap()<br/>with resolved URL"]
    
    SourceMap["sourceMap struct<br/>populated"]
    
    WriteFiles["writeFile() loop<br/>main.go:215-225"]
    Output["Output Directory<br/>with extracted sources"]
    
    CLI --> FlagParse
    FlagParse --> Config
    Config --> GetSMJS
    GetSMJS --> FetchJS
    FetchJS --> ParseHeaders
    ParseHeaders -->|"Header found"| ResolveURL
    ParseHeaders -->|"No header"| ParseBody
    ParseBody --> ResolveURL
    ResolveURL --> CallGetSM
    CallGetSM --> SourceMap
    SourceMap --> WriteFiles
    WriteFiles --> Output
```

**What happens:**

1. The `getSourceMapFromJS()` function fetches the JavaScript file [main.go:121-158]()
2. It first checks HTTP response headers for `SourceMap` or `X-SourceMap` [main.go:126-133]()
3. If no header is found, it searches the JavaScript body for `//# sourceMappingURL=` using a regular expression [main.go:135-141]()
4. The discovered URL is resolved as absolute, relative, or data URI [main.go:143-154]()
5. The resolved URL is passed to `getSourceMap()` for retrieval [main.go:156]()
6. The rest of the process follows the same flow as Example 1

**Expected Output:**

```
[+] Retrieving JavaScript from URL: https://example.com/app.js
[.] Found SourceMap in JavaScript body: data:application/json;charset=utf-8;base64,eyJ2ZXJz...
[+] Retrieving Sourcemap from data:application/json;charset=utf-8;base64,eyJ2ZXJz...
[+] Read 470891 bytes, parsing JSON
[+] Retrieved Sourcemap with version 3, containing 53 entries
[+] Writing 4262 bytes to ./extracted/webpack:/app/index.js
...
[+] done
```

**Sources:** [README.md:87-102](), [main.go:121-158]()

## Understanding Input Modes

The tool supports two mutually exclusive input modes, implemented in [main.go:160-184]():

| Flag | Function Called | Use Case | Discovery Required |
|------|----------------|----------|-------------------|
| `-url` | `getSourceMap()` | Direct access to `.map` file | No |
| `-jsurl` | `getSourceMapFromJS()` | Source map embedded in JS file | Yes |

You cannot use both flags simultaneously. The flag parsing logic enforces this mutual exclusivity.

For a detailed explanation of when to use each mode, see [Input Modes](#3.2). For examples of handling different source map formats (inline, relative, absolute), see [Usage Examples](#3.4).

**Sources:** [main.go:160-184](), [README.md:30-49]()

## Verifying Installation

After installation, verify that `sourcemapper` is working correctly:

1. **Check the binary is accessible:**
   ```bash
   which sourcemapper  # Unix-like systems
   where sourcemapper  # Windows
   ```

2. **Display help information:**
   ```bash
   sourcemapper -help
   ```
   This invokes the flag parser's `Usage()` function and displays all available flags.

3. **Test with a local file:**
   Create a simple source map file and test extraction:
   ```bash
   sourcemapper -output ./test -url /path/to/test.map
   ```

**Sources:** [README.md:32-49]()

## Common First-Run Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `command not found` | Binary not in PATH | Add `$GOPATH/bin` to PATH or use full path |
| Missing `-output` flag | Output directory not specified | Always provide `-output` flag |
| Cannot use both `-url` and `-jsurl` | Mutual exclusivity violation | Choose one input mode |
| TLS certificate error | Invalid HTTPS certificate | Use `-insecure` flag (for testing only) |

For network configuration issues (proxies, custom headers, TLS), see [Network Configuration](#3.3).

## Next Steps

Now that you have `sourcemapper` installed and working:

- **Learn all CLI flags:** See [Command-Line Interface](#3.1) for complete flag reference
- **Understand input modes in depth:** See [Input Modes](#3.2) for choosing between `-url` and `-jsurl`
- **Configure network settings:** See [Network Configuration](#3.3) for proxies, headers, and TLS
- **Explore real-world examples:** See [Usage Examples](#3.4) for common scenarios
- **Understand the architecture:** See [Technical Architecture](#4) to learn how the tool works internally

**Sources:** [README.md:1-105](), [main.go:1-259]()

---

