<!-- source: DeepWiki mcp.deepwiki.com · repo ReFirmLabs/binwalk · page 4 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [src/binwalk.rs](src/binwalk.rs)
- [src/cliparser.rs](src/cliparser.rs)
- [src/common.rs](src/common.rs)
- [src/display.rs](src/display.rs)
- [src/entropy.rs](src/entropy.rs)
- [src/extractors/common.rs](src/extractors/common.rs)
- [src/json.rs](src/json.rs)
- [src/lib.rs](src/lib.rs)
- [src/main.rs](src/main.rs)
- [src/structures/common.rs](src/structures/common.rs)

</details>



This document provides a comprehensive guide to Binwalk v3's command line interface (CLI). Binwalk's CLI serves as the primary method for users to interact with the Binwalk firmware analysis tool, providing access to signature scanning, file extraction, entropy analysis, and other core capabilities.

For information about using Binwalk programmatically as a Rust library, see [API Reference](#5.1).

## Overview

Binwalk's CLI is designed to be straightforward while providing powerful analysis capabilities. The interface allows users to:

1. Scan files for embedded data
2. Extract identified files
3. Perform entropy analysis
4. Filter results by signature type
5. Control parallelism and output verbosity

The basic usage pattern is:

```
binwalk [options] <file>
```

Sources: [README.md:25-34](), [src/main.rs:22-34]()

## Command Structure

The following diagram illustrates how commands flow through the Binwalk system:

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        CMD["User Command"]
        PARSER["cliparser::parse()"]
        ARGS["CliArgs Struct"]
    end

    subgraph "Command Processing"
        MAIN["main() function"]
        LIST["Display Signature List"]
        ENTROPY["Perform Entropy Analysis"]
        ANALYSIS["Perform File Analysis"]
    end

    subgraph "Core Functionality"
        BW["Binwalk::configure()"]
        SCAN["Binwalk::scan()"]
        EXTRACT["Binwalk::extract()"]
        POOL["ThreadPool"]
    end

    CMD --> PARSER
    PARSER --> ARGS
    ARGS --> MAIN

    MAIN -->|"--list"| LIST
    MAIN -->|"--entropy"| ENTROPY
    MAIN -->|"standard analysis"| ANALYSIS

    ANALYSIS --> BW
    ANALYSIS --> POOL
    BW --> SCAN
    BW -->|"if --extract"| EXTRACT

    style CMD fill:#fff,stroke:#000
    style MAIN fill:#fff,stroke:#000
    style BW fill:#fff,stroke:#000
```

Sources: [src/main.rs:22-65](), [src/main.rs:96-108](), [src/cliparser.rs:70-81]()

## CLI Options Reference

Binwalk v3 provides a wide range of command-line options to control analysis behavior. The following table summarizes the available options:

| Option | Short | Description |
|--------|-------|-------------|
| `--list` | `-L` | List supported signatures and extractors |
| `--stdin` | `-s` | Read data from standard input |
| `--quiet` | `-q` | Suppress normal stdout output |
| `--verbose` | `-v` | During recursive extraction display all results |
| `--extract` | `-e` | Automatically extract known file types |
| `--carve` | `-c` | Carve both known and unknown file contents to disk |
| `--matryoshka` | `-M` | Recursively scan extracted files |
| `--search-all` | `-a` | Search for all signatures at all offsets |
| `--entropy` | `-E` | Generate an entropy graph with Plotly |
| `--png` | `-p` | Save entropy graph as a PNG file |
| `--log` | `-l` | Log JSON results to a file ('-' for stdout) |
| `--threads` | `-t` | Manually specify the number of threads to use |
| `--exclude` | `-x` | Do not scan for specified signatures (comma-separated) |
| `--include` | `-y` | Only scan for specified signatures (comma-separated) |
| `--directory` | `-d` | Extract files/folders to a custom directory |

Sources: [src/cliparser.rs:3-68]()

## Option Categories

The following diagram organizes the CLI options by their functional categories:

```mermaid
flowchart LR
    subgraph "Input Options"
        direction TB
        F["File Path"]
        STDIN["--stdin (-s)"]
    end

    subgraph "Analysis Options"
        direction TB
        SEARCH["--search-all (-a)"]
        INCLUDE["--include (-y)"]
        EXCLUDE["--exclude (-x)"]
    end

    subgraph "Extraction Options"
        direction TB
        EXTRACT["--extract (-e)"]
        CARVE["--carve (-c)"]
        MATRYOSHKA["--matryoshka (-M)"]
        DIR["--directory (-d)"]
    end

    subgraph "Output Options"
        direction TB
        QUIET["--quiet (-q)"]
        VERBOSE["--verbose (-v)"]
        LOG["--log (-l)"]
        LIST["--list (-L)"]
    end

    subgraph "Special Analysis"
        direction TB
        ENTROPY["--entropy (-E)"]
        PNG["--png (-p)"]
    end

    subgraph "Performance"
        direction TB
        THREADS["--threads (-t)"]
    end

    style F fill:#fff,stroke:#000
    style STDIN fill:#fff,stroke:#000
    style SEARCH fill:#fff,stroke:#000
    style INCLUDE fill:#fff,stroke:#000
    style EXCLUDE fill:#fff,stroke:#000
    style EXTRACT fill:#fff,stroke:#000
    style CARVE fill:#fff,stroke:#000
    style MATRYOSHKA fill:#fff,stroke:#000
    style DIR fill:#fff,stroke:#000
    style QUIET fill:#fff,stroke:#000
    style VERBOSE fill:#fff,stroke:#000
    style LOG fill:#fff,stroke:#000
    style LIST fill:#fff,stroke:#000
    style ENTROPY fill:#fff,stroke:#000
    style PNG fill:#fff,stroke:#000
    style THREADS fill:#fff,stroke:#000
```

Sources: [src/cliparser.rs:3-68](), [src/main.rs:37-65]()

## Basic Usage Examples

### Standard File Analysis

To perform a basic analysis of a firmware file:

```
binwalk firmware.bin
```

This will scan the file for known signatures and display the results:

```
DECIMAL       HEXADECIMAL     DESCRIPTION
--------------------------------------------------------------------------------
0             0x0             uImage header, header size: 64 bytes, header CRC: 0x5C4A3B2D, created: 2023-01-15
64            0x40            Linux kernel ARM boot executable zImage (little-endian)
3634176       0x376800        Squashfs filesystem, little endian, version 4.0, compression: zlib
```

Sources: [README.md:29-32]()

### Extracting Embedded Files

To extract identified files from a firmware image:

```
binwalk -e firmware.bin
```

This command will:
1. Scan the file for known signatures
2. Create an extraction directory (default: `firmware.bin.extracted`)
3. Extract each identified file to the extraction directory

Sources: [src/main.rs:90-93]()

### Recursive Extraction

To recursively extract nested files (e.g., files within archives within the firmware):

```
binwalk -eM firmware.bin
```

This performs a "matryoshka" extraction, recursively analyzing and extracting files as they are discovered.

Sources: [src/main.rs:216-227]()

### Entropy Analysis

To generate an entropy graph for detecting compressed or encrypted regions:

```
binwalk -E firmware.bin
```

For saving the entropy graph as a PNG file:

```
binwalk -E --png=entropy.png firmware.bin
```

Sources: [src/main.rs:72-88](), [src/entropy.rs:59-105]()

## Core Options in Detail

### Analysis Control Options

#### Signature Filtering

The `--include` and `--exclude` options allow filtering which signatures Binwalk will scan for:

```
binwalk --include=squashfs,elf firmware.bin
binwalk --exclude=jpeg,png firmware.bin
```

These options accept comma-separated lists of signature names.

Sources: [src/cliparser.rs:54-60](), [src/binwalk.rs:879-898]()

#### Search Behavior

By default, Binwalk optimizes scanning by:
- Only searching for certain "short" signatures at offset 0
- Skipping known file data after identifying a file

The `--search-all` option forces Binwalk to search for all signatures at all offsets:

```
binwalk --search-all firmware.bin
```

Sources: [src/cliparser.rs:35-36](), [src/binwalk.rs:123-243]()

### Extraction Options

#### Standard Extraction

The `--extract` option enables automatic extraction of identified files:

```
binwalk --extract firmware.bin
```

By default, files are extracted to a directory named `[filename].extracted`.

Sources: [src/cliparser.rs:22-24](), [src/main.rs:90-93]()

#### File Carving

The `--carve` option extracts both known and unknown data blocks:

```
binwalk --carve firmware.bin
```

This creates raw binary files for all identified file chunks, including unknown regions.

Sources: [src/cliparser.rs:26-28](), [src/main.rs:299-306](), [src/main.rs:317-399]()

#### Specifying Extraction Directory

The `--directory` option specifies a custom extraction directory:

```
binwalk --extract --directory=output_dir firmware.bin
```

Sources: [src/cliparser.rs:62-64](), [src/main.rs:90-93]()

### Performance Options

#### Threading Control

Binwalk v3 uses parallel processing to analyze files. By default, it automatically detects the available CPU cores, but you can manually control the thread count:

```
binwalk --threads=4 firmware.bin
```

Sources: [src/cliparser.rs:50-52](), [src/main.rs:111-134]()

## Threading Model

The following diagram illustrates how Binwalk uses threads for parallel processing:

```mermaid
sequenceDiagram
    participant M as "Main Thread"
    participant P as "Thread Pool"
    participant W1 as "Worker Thread 1"
    participant W2 as "Worker Thread 2"
    
    M->>P: Create pool with N threads
    Note over M: Parse CLI args
    Note over M: Initialize Binwalk
    M->>P: Submit initial file for analysis
    
    P->>W1: Analyze file
    
    alt If --matryoshka enabled
        W1->>M: Report extracted files
        M->>P: Submit extracted files for analysis
        P->>W2: Analyze extracted file
    end
    
    W1->>M: Return analysis results
    W2->>M: Return analysis results
    
    Note over M: Display and log results
```

Sources: [src/main.rs:111-134](), [src/main.rs:159-229](), [src/main.rs:276-315]()

## Output Options

### Controlling Output Verbosity

By default, Binwalk displays all results for the first file, but for recursively extracted files, it only displays results containing extractable signatures or specifically marked signatures.

The `--verbose` option forces displaying all results:

```
binwalk --verbose --extract --matryoshka firmware.bin
```

The `--quiet` option suppresses normal output (useful when using `--log`):

```
binwalk --quiet --log=results.json firmware.bin
```

Sources: [src/cliparser.rs:14-20](), [src/main.rs:211-212](), [src/main.rs:254-274]()

### JSON Logging

The `--log` option enables JSON output of analysis results:

```
binwalk --log=results.json firmware.bin
```

To output JSON to stdout instead of a file:

```
binwalk --log=- firmware.bin
```

Sources: [src/cliparser.rs:46-48](), [src/main.rs:69](), [src/main.rs:202](), [src/json.rs:1-94]()

## Integration with Other Tools

### Using Standard Input

The `--stdin` option allows Binwalk to read from standard input:

```
cat firmware.bin | binwalk --stdin
```

Sources: [src/cliparser.rs:10-12](), [src/main.rs:65-67](), [src/common.rs:20-26](), [src/common.rs:29-42]()

### Combining with Other Commands

Examples of integrating Binwalk with other command-line tools:

Extract specific parts of a file using dd and analyze them:
```
dd if=firmware.bin bs=1 skip=1000 count=10000 | binwalk --stdin
```

Process Binwalk JSON output with jq:
```
binwalk --log=- firmware.bin | jq '.[] | select(.file_map[].name == "squashfs")'
```

## Available Signature List

To view all supported file signatures:

```
binwalk --list
```

This will display a table of all signatures that Binwalk can detect, along with information about which ones can be extracted.

Sources: [src/cliparser.rs:6-8](), [src/main.rs:58-62]()

## Exit Codes

- `0`: Successful execution
- `1`: CLI parsing error
- `-1` (255): Panic or unexpected error during execution

Sources: [src/cliparser.rs:76-77](), [src/main.rs:141-145]()

---

