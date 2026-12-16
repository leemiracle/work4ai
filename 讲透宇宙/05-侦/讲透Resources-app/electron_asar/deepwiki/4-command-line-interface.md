<!-- source: DeepWiki mcp.deepwiki.com · repo electron/asar · page 4 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.releaserc.json](.releaserc.json)
- [README.md](README.md)
- [bin/asar.js](bin/asar.js)
- [test/cli-spec.js](test/cli-spec.js)

</details>



This document details the command line interface (CLI) for the ASAR (Atom Shell ARchive) tool. The CLI provides a set of commands for creating, inspecting, and extracting ASAR archives without writing code. For using ASAR programmatically in your applications, see [Programmatic API](#5).

## Overview

The ASAR command line tool allows you to:
- Pack directories into ASAR archives
- List contents of existing archives
- Extract entire archives or individual files
- Control packing behavior with options like excluding files or unpacking specific content

The CLI is implemented as a thin wrapper around the core ASAR library functions, providing convenient access to ASAR functionality from the terminal.

Sources: [bin/asar.js:1-82](), [README.md:15-25]()

## Installation

The ASAR CLI requires Node.js 10 or later. Install it globally using npm:

```bash
npm install --engine-strict -g @electron/asar
```

After installation, the `asar` command will be available in your terminal.

Sources: [README.md:19-23]()

## CLI Architecture

The CLI acts as an interface layer between user commands and the core ASAR library functionality. Here's how it fits into the overall architecture:

```mermaid
flowchart TD
    subgraph "User"
        UserTerminal["Terminal"]
    end

    subgraph "CLI Layer"
        AsarCLI["bin/asar.js"]
        Commander["Commander.js<br/>Command Parser"]
    end

    subgraph "Core Library"
        AsarLib["lib/asar.js<br/>Core API"]
        PackFn["createPackageWithOptions()"]
        ListFn["listPackage()"]
        ExtractFileFn["extractFile()"]
        ExtractAllFn["extractAll()"]
    end

    UserTerminal -->|"Input commands"| AsarCLI
    AsarCLI -->|"Parse commands"| Commander
    Commander -->|"pack"| PackFn
    Commander -->|"list"| ListFn
    Commander -->|"extract-file"| ExtractFileFn
    Commander -->|"extract"| ExtractAllFn
```

The CLI uses Commander.js to parse commands and options, then calls the appropriate functions in the core ASAR library to perform the requested operations.

Sources: [bin/asar.js:14-82]()

## Available Commands

The ASAR CLI supports four main commands:

```mermaid
flowchart LR
    subgraph "ASAR CLI Commands"
        CLI["asar"]
        Pack["pack (p)<br/>Create archive"]
        List["list (l)<br/>List contents"]
        ExtractFile["extract-file (ef)<br/>Extract one file"]
        Extract["extract (e)<br/>Extract entire archive"]
    end

    CLI --> Pack
    CLI --> List
    CLI --> ExtractFile
    CLI --> Extract

    subgraph "Common Options"
        PackOptions["--ordering<br/>--unpack<br/>--unpack-dir<br/>--exclude-hidden"]
        ListOptions["--is-pack"]
    end

    Pack --- PackOptions
```

Below is a detailed explanation of each command and its options.

Sources: [bin/asar.js:21-71](), [README.md:30-50]()

### Pack Command

The `pack` command (alias: `p`) creates an ASAR archive from a directory.

**Syntax:**
```
asar pack|p <dir> <output> [options]
```

**Arguments:**
- `<dir>`: Source directory to pack
- `<output>`: Output file path for the created archive

**Options:**
- `--ordering <file>`: Specifies a text file that determines the order of files in the archive
- `--unpack <expression>`: Files matching the glob pattern will not be packed into the archive
- `--unpack-dir <expression>`: Directories matching the glob pattern will not be packed
- `--exclude-hidden`: Exclude hidden files (those starting with a dot)

**Example:**
```bash
asar pack ./app app.asar --unpack *.png --exclude-hidden
```

Sources: [bin/asar.js:21-42](), [README.md:34-35](), [test/cli-spec.js:37-143]()

### List Command

The `list` command (alias: `l`) displays the contents of an ASAR archive.

**Syntax:**
```
asar list|l <archive> [options]
```

**Arguments:**
- `<archive>`: Path to the ASAR archive

**Options:**
- `-i, --is-pack`: Shows whether each file is packed or unpacked

**Example:**
```bash
asar list app.asar
asar list app.asar --is-pack
```

Sources: [bin/asar.js:44-56](), [README.md:37-38](), [test/cli-spec.js:61-155]()

### Extract File Command

The `extract-file` command (alias: `ef`) extracts a single file from an ASAR archive.

**Syntax:**
```
asar extract-file|ef <archive> <filename>
```

**Arguments:**
- `<archive>`: Path to the ASAR archive
- `<filename>`: Path of the file to extract within the archive

**Example:**
```bash
asar extract-file app.asar path/to/file.txt
```

Sources: [bin/asar.js:58-64](), [README.md:40-41](), [test/cli-spec.js:108-113]()

### Extract Command

The `extract` command (alias: `e`) extracts an entire ASAR archive to a directory.

**Syntax:**
```
asar extract|e <archive> <dest>
```

**Arguments:**
- `<archive>`: Path to the ASAR archive
- `<dest>`: Destination directory

**Example:**
```bash
asar extract app.asar ./extracted-app
```

Sources: [bin/asar.js:66-71](), [README.md:43-44](), [test/cli-spec.js:100-107]()

## Advanced Usage

### File Ordering

The `--ordering` option allows you to specify the order in which files appear in the archive. This can be useful for optimization or specific use cases.

The ordering file should contain one file path per line in any of these formats:
1. `filepath`
2. `: filepath`
3. `<number> : filepath`

**Example:**
```bash
asar pack ./app app.asar --ordering=order.txt
```

Sources: [test/cli-spec.js:184-237]()

### Unpacking Files and Directories

ASAR allows you to choose specific files and directories to remain unpacked, which is useful for:
- Files that need to be accessed directly by the filesystem
- Large files that would slow down archive loading
- Files that need system native permissions (like executables)

#### Unpacking Files with Glob Patterns

The `--unpack` option accepts glob patterns to specify which files should remain unpacked:

```bash
asar pack ./app app.asar --unpack "*.png"
```

This creates a regular `.asar` archive plus a `.asar.unpacked` directory containing the unpacked files.

#### Unpacking Directories

The `--unpack-dir` option allows you to specify directories to be unpacked:

**Example with simple directory names:**
```bash
asar pack ./app app.asar --unpack-dir "node_modules"
```

**Example with glob patterns:**
```bash
asar pack ./app app.asar --unpack-dir "{x1,x2}"
```

**Example with nested paths using globstar:**
```bash
asar pack ./app app.asar --unpack-dir "**/{x1,x2}"
```

Sources: [README.md:54-82](), [test/cli-spec.js:114-175]()

## Internal Command Flow

When you execute an ASAR CLI command, the following process occurs:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "bin/asar.js"
    participant Commander as "Commander Parser"
    participant CoreAPI as "lib/asar.js API"
    participant Filesystem as "Filesystem Operations"
    
    User->>CLI: asar command [args] [options]
    CLI->>Commander: Parse command and options
    
    alt pack command
        Commander->>CoreAPI: createPackageWithOptions()
        CoreAPI->>Filesystem: Read source directory
        CoreAPI->>Filesystem: Create archive file
        Filesystem-->>User: Output: .asar file
    else list command
        Commander->>CoreAPI: listPackage()
        CoreAPI->>Filesystem: Read archive header
        Filesystem-->>CLI: Return file list
        CLI-->>User: Display file list
    else extract-file command
        Commander->>CoreAPI: extractFile()
        CoreAPI->>Filesystem: Read archive
        CoreAPI->>Filesystem: Extract specific file
        Filesystem-->>User: Output: extracted file
    else extract command
        Commander->>CoreAPI: extractAll()
        CoreAPI->>Filesystem: Read archive
        CoreAPI->>Filesystem: Extract all files
        Filesystem-->>User: Output: extracted directory
    end
```

Each command maps directly to a corresponding function in the core ASAR API, which then performs the necessary filesystem operations.

Sources: [bin/asar.js:21-71]()

## Common Use Cases and Examples

### Creating a Basic Archive

To create a simple ASAR archive from a directory:

```bash
asar pack ./my-app my-app.asar
```

### Creating an Archive with Unpacked Files

To create an archive but keep image files unpacked:

```bash
asar pack ./my-app my-app.asar --unpack "*.png" --unpack "*.jpg"
```

### Excluding Multiple Resources from Being Packed

Given the following directory structure:
```
app
├── x1
├── x2
├── y3
│   ├── x1
│   └── z1
│       └── x2
└── z4
    └── w1
```

**To exclude x1 and x2 at the top level:**
```bash
asar pack app app.asar --unpack-dir "{x1,x2}"
```

**To exclude all directories named x1 or x2 at any level:**
```bash
asar pack app app.asar --unpack-dir "**/{x1,x2}"
```

**To exclude specific paths:**
```bash
asar pack app app.asar --unpack-dir "{**/x1,**/x2,z4/w1}"
```

Sources: [README.md:54-82]()

### Listing Archive Contents

To see what's inside an archive:

```bash
asar list my-app.asar
```

To also show whether files are packed or unpacked:

```bash
asar list my-app.asar --is-pack
```

### Extracting Files

To extract a single file:

```bash
asar extract-file my-app.asar path/to/file.js
```

To extract the entire archive:

```bash
asar extract my-app.asar ./extracted-app
```

## Error Handling

The CLI provides basic error handling for common issues:

| Error Scenario | Behavior |
|----------------|----------|
| Missing arguments | Displays help message |
| File not found | Reports file not found error |
| Invalid archive | Reports error reading archive |
| Invalid command | Shows "not an asar command" message |
| Insufficient Node.js version | Displays version requirement error |

Sources: [bin/asar.js:8-12](), [bin/asar.js:73-82](), [test/cli-spec.js:108-113]()

## Relationship to the Programmatic API

The CLI is a thin wrapper around the core ASAR API. Each command corresponds directly to a function in the API:

| CLI Command | API Function |
|-------------|--------------|
| `pack` | `createPackageWithOptions()` |
| `list` | `listPackage()` |
| `extract-file` | `extractFile()` |
| `extract` | `extractAll()` |

For programmatic usage of these functions, see the [Programmatic API](#5) page.

Sources: [bin/asar.js:14-71]()

---

