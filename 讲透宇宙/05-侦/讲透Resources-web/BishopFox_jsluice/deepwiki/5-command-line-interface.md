<!-- source: DeepWiki mcp.deepwiki.com · repo BishopFox/jsluice · page 5 Command-Line Interface · fetched 2026-11-16 -->

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/jsluice/README.mkd](cmd/jsluice/README.mkd)
- [cmd/jsluice/main.go](cmd/jsluice/main.go)
- [cmd/jsluice/testdata/jquery-small.js](cmd/jsluice/testdata/jquery-small.js)
- [cmd/jsluice/testdata/relative-location.js](cmd/jsluice/testdata/relative-location.js)

</details>



This page documents the command-line interface (CLI) for JSluice, which serves as the primary method for users to interact with the tool's JavaScript analysis capabilities. The CLI provides access to all the core functionality including URL extraction, secret detection, syntax tree visualization, query execution, and JavaScript formatting.

For information about the underlying analysis engine, see [Core Architecture](#2).

## Overview

The JSluice CLI is designed to process JavaScript files (either local or remote) and extract valuable information based on static analysis. The CLI follows a command pattern where users specify a mode of operation followed by options and input files.

```
jsluice <mode> [options] [file...]
```

Files can be provided as command-line arguments or via standard input (one filename per line):

```
find . -name '*.js' | jsluice <mode> [options]
```

Sources: [cmd/jsluice/main.go:122-292](), [cmd/jsluice/README.mkd:68-92]()

## CLI Architecture

The command-line interface is structured around different operational modes, with both global and mode-specific options. When executed, the CLI processes arguments, reads input files, and delegates processing to the appropriate mode handler.

### CLI Processing Flow

```mermaid
flowchart TD
    A["CLI Execution\nstart"] --> B["Parse Arguments\n(pflag package)"]
    B --> C["Set Expression Placeholder"]
    C --> D["Determine Mode\n(urls, secrets, tree, query, format)"]
    D --> E["Start Output Worker"]
    E --> F["Start File Processing Workers"]
    F --> G["Read Input Files\n(local, HTTP, WARC)"]
    G --> H["Call Mode Handler Function"]
    H --> I["Output Results"]
    I --> J["Clean Up & Exit"]

    subgraph "Mode Handlers"
        H1["extractURLs"]
        H2["extractSecrets"]
        H3["printTree"]
        H4["runQuery"]
        H5["format"]
    end

    H --> H1
    H --> H2
    H --> H3
    H --> H4
    H --> H5
```

Sources: [cmd/jsluice/main.go:122-292]()

### CLI Component Structure

```mermaid
classDiagram
    class "CLI Entry Point" {
        -initialize flags
        -parse arguments
        -dispatch to mode handler
    }
    
    class "Mode Handler" {
        -process input
        -analyze JavaScript
        -format output
    }
    
    class "Input Processor" {
        -read from file
        -read from URL
        -read from WARC
    }
    
    class "Output Producer" {
        -format results
        -write to stdout
    }
    
    class "Core Analysis Engine" {
        -parse JavaScript
        -analyze structure
        -extract information
    }
    
    "CLI Entry Point" --> "Mode Handler" : dispatches to
    "Mode Handler" --> "Input Processor" : uses
    "Mode Handler" --> "Core Analysis Engine" : delegates analysis to
    "Mode Handler" --> "Output Producer" : sends results to
```

Sources: [cmd/jsluice/main.go:200-213]()

## Operational Modes

JSluice's CLI offers five distinct operational modes, each providing different functionality:

| Mode | Description | Primary Output |
|------|-------------|----------------|
| urls | Extract URLs and paths from JavaScript | JSONL with URL information |
| secrets | Find secrets and sensitive information | JSONL with secret details |
| tree | Print syntax trees for JavaScript files | Text representation of AST |
| query | Run tree-sitter queries against files | Query results (JSONL) |
| format | Format JavaScript source code | Formatted JavaScript |

Sources: [cmd/jsluice/main.go:50-56](), [cmd/jsluice/README.mkd:82-91]()

### Mode Selection and Handling

```mermaid
flowchart LR
    A["Command Line Arguments"] --> B["Mode Selection"]
    B --> C{"Mode?"}
    
    C --> |"urls"| U["extractURLs()"]
    C --> |"secrets"| S["extractSecrets()"]
    C --> |"tree"| T["printTree()"]
    C --> |"query"| Q["runQuery()"]
    C --> |"format"| F["format()"]
    
    U --> O["Output Channel"]
    S --> O
    T --> O
    Q --> O
    F --> O
    
    O --> P["Print to stdout"]
```

Sources: [cmd/jsluice/main.go:200-213]()

## Configuration Options

The CLI supports both global options that apply to all modes and mode-specific options.

### Global Options

| Option | Short Flag | Long Flag | Description |
|--------|------------|-----------|-------------|
| Concurrency | -c | --concurrency | Number of files to process concurrently (default 1) |
| Cookie | -C | --cookie | Cookies to use when making HTTP requests |
| Header | -H | --header | Headers to use when making HTTP requests (can be specified multiple times) |
| Placeholder | -P | --placeholder | Set the expression placeholder (default 'EXPR') |
| Raw Input | -j | --raw-input | Read raw JavaScript source from stdin |
| WARC | -w | --warc | Treat input files as WARC (Web ARChive) files |
| Skip Certificate Validation | -i | --no-check-certificate | Ignore validation of server certificates |

Sources: [cmd/jsluice/main.go:127-136](), [cmd/jsluice/README.mkd:90-107]()

### Mode-Specific Options

#### URLs Mode

| Option | Short Flag | Long Flag | Description |
|--------|------------|-----------|-------------|
| Ignore Strings | -I | --ignore-strings | Ignore matches from string literals |
| Include Source | -S | --include-source | Include the source code where the URL was found |
| Resolve Paths | -R | --resolve-paths | Resolve relative paths using the specified absolute URL |
| Unique | -u | --unique | Only output each URL once per input file |

Sources: [cmd/jsluice/main.go:139-142](), [cmd/jsluice/README.mkd:109-113]()

#### Secrets Mode

| Option | Short Flag | Long Flag | Description |
|--------|------------|-----------|-------------|
| Patterns File | -p | --patterns | JSON file containing user-defined secret patterns to look for |

Sources: [cmd/jsluice/main.go:145](), [cmd/jsluice/README.mkd:115]()

#### Query Mode

| Option | Short Flag | Long Flag | Description |
|--------|------------|-----------|-------------|
| Query | -q | --query | Tree-sitter query to run; e.g., '(string) @matches' |
| Raw Output | -r | --raw-output | Do not convert values to native types |
| Include Filename | -f | --include-filename | Include the filename in the output |
| Format | -F | --format | Format source code in the output |

Sources: [cmd/jsluice/main.go:148-151](), [cmd/jsluice/README.mkd:117-119]()

## Input Processing

JSluice can process JavaScript files from multiple sources:

```mermaid
flowchart TD
    A["Input Source"] --> B{"Source Type?"}
    
    B --> |"Local File"| C["Read from Filesystem"]
    B --> |"HTTP/HTTPS URL"| D["HTTP GET Request"]
    B --> |"WARC Archive"| E["Extract JavaScript from WARC"]
    
    C --> F["JavaScript Source Code"]
    D --> F
    E --> F
    
    F --> G["Mode Handler"]
```

Sources: [cmd/jsluice/main.go:295-392]()

### Local Files

Local files are read directly from the filesystem.

### Remote HTTP Files

When a filename begins with `http://` or `https://`, JSluice makes an HTTP request to fetch the file. Custom headers and cookies can be provided using the `-H`/`--header` and `-C`/`--cookie` flags.

Sources: [cmd/jsluice/main.go:295-336](), [cmd/jsluice/README.mkd:434-464]()

### WARC Files

When the `-w`/`--warc` flag is specified, JSluice processes the input files as Web ARChive (WARC) files, extracting JavaScript content from HTTP responses stored in the archive.

Sources: [cmd/jsluice/main.go:343-392](), [cmd/jsluice/README.mkd:466-483]()

## Concurrency Model

JSluice uses a worker pool pattern to process multiple files concurrently:

```mermaid
flowchart TD
    A["Input Files"] --> B["Jobs Channel"]
    
    B --> W1["Worker 1"]
    B --> W2["Worker 2"]
    B --> W3["Worker 3"]
    B --> W4["Worker N"]
    
    W1 --> O["Output Channel"]
    W2 --> O
    W3 --> O
    W4 --> O
    
    O --> P["Print to stdout"]
```

The number of concurrent workers is controlled by the `-c`/`--concurrency` flag (default is 1).

Sources: [cmd/jsluice/main.go:218-246]()

## Error Handling

Errors during processing are sent to a dedicated error channel and printed to stderr. Processing continues for other files even if some files encounter errors.

```mermaid
flowchart LR
    A["Processing Worker"] --> B{"Error?"}
    
    B --> |"Yes"| C["Error Channel"]
    B --> |"No"| D["Output Channel"]
    
    C --> E["Print to stderr"]
    D --> F["Print to stdout"]
```

Sources: [cmd/jsluice/main.go:179-196]()

## Usage Examples

Below are examples of common JSluice CLI usage patterns:

1. **Extract URLs from a local file:**
   ```
   jsluice urls local_file.js
   ```

2. **Find secrets with custom patterns:**
   ```
   jsluice secrets -p patterns.json script.js
   ```

3. **Process multiple files concurrently:**
   ```
   find . -name '*.js' | jsluice urls -c 5
   ```

4. **Run a query on JavaScript files:**
   ```
   jsluice query -q '(object) @match' one.js two.js
   ```

5. **Format minified JavaScript:**
   ```
   jsluice format minified.js
   ```

6. **Process a remote file with custom headers:**
   ```
   jsluice urls -H 'Authorization: Bearer token' https://example.com/script.js
   ```

7. **Extract URLs from a WARC file:**
   ```
   jsluice urls -w archive.warc.gz
   ```

Sources: [cmd/jsluice/README.mkd:114-525]()

## Mode-Specific Details

For detailed information about each mode's operation and output format, please refer to the following pages:

- [URL Mode](#5.1)
- [Secrets Mode](#5.2)
- [Tree Mode](#5.3)
- [Query Mode](#5.4)
- [Format Mode](#5.5)

---

