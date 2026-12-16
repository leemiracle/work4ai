<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · extra page Scan Command · fetched 2026-11-16 -->

# Scan Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/check.rs](cli/src/commands/check.rs)
- [cli/src/commands/compile.rs](cli/src/commands/compile.rs)
- [cli/src/commands/fix.rs](cli/src/commands/fix.rs)
- [cli/src/commands/fmt.rs](cli/src/commands/fmt.rs)
- [cli/src/commands/mod.rs](cli/src/commands/mod.rs)
- [cli/src/commands/scan.rs](cli/src/commands/scan.rs)
- [cli/src/config.rs](cli/src/config.rs)
- [cli/src/help.rs](cli/src/help.rs)
- [cli/src/main.rs](cli/src/main.rs)
- [cli/src/tests/check.rs](cli/src/tests/check.rs)
- [cli/src/tests/debug.rs](cli/src/tests/debug.rs)
- [cli/src/tests/fmt.rs](cli/src/tests/fmt.rs)
- [cli/src/tests/mod.rs](cli/src/tests/mod.rs)
- [cli/src/tests/scan.rs](cli/src/tests/scan.rs)
- [cli/src/tests/testdata/duplicate_meta.yar](cli/src/tests/testdata/duplicate_meta.yar)
- [cli/src/walk.rs](cli/src/walk.rs)
- [lib/src/compiler/linters.rs](lib/src/compiler/linters.rs)
- [site/content/blog/yara-x-just-got-faster/graph.png](site/content/blog/yara-x-just-got-faster/graph.png)
- [site/content/blog/yara-x-just-got-faster/index.md](site/content/blog/yara-x-just-got-faster/index.md)
- [site/content/blog/yara-x-just-got-smarter/index.md](site/content/blog/yara-x-just-got-smarter/index.md)
- [site/content/docs/api/c.md](site/content/docs/api/c.md)
- [site/content/docs/api/python.md](site/content/docs/api/python.md)
- [site/content/docs/cli/_index.md](site/content/docs/cli/_index.md)
- [site/content/docs/cli/commands.md](site/content/docs/cli/commands.md)
- [site/content/docs/cli/config.md](site/content/docs/cli/config.md)
- [site/hugo_stats.json](site/hugo_stats.json)

</details>



The `scan` command is a core feature of the YARA-X command-line interface (CLI) that allows users to scan files or directories with YARA rules. This page documents the functionality, options, and behavior of the `scan` command in the YARA-X CLI tool (`yr`).

For information about other CLI commands, see [Command-Line Interface](#4.1).

## Overview

The `scan` command takes one or more rule files or directories containing rules and applies them to target files or directories. It supports various output formats, filtering options, and performance optimizations like CPU throttling and parallel walking.

Basic syntax:
```
yr scan [OPTIONS] <[NAMESPACE:]RULES_PATH>... <TARGET_PATH>
```

Sources: [cli/src/commands/scan.rs:41-56](), [cli/src/help.rs:126-143](), [site/content/docs/cli/commands.md:63-82]()

## Command Structure and Execution Flow

The following diagram illustrates the high-level execution flow of the `scan` command:

```mermaid
flowchart TD
    A["yr scan command"] --> B["Parse command-line arguments"]
    B --> C["Load rules via compile_rules()"]
    C --> D["Initialize Scanner"]
    D --> E["Walk target path via ParWalker"]
    E --> F["Process files in parallel"]
    F --> G["Output results via OutputHandler"]
    
    subgraph "Rule Loading"
        C1["Compiled rules (--compiled-rules)"] --> C
        C2["Source rules (default)"] --> C
    end
    
    subgraph "File Processing"
        F1["Apply ScanOptions"] --> F
        F2["Set timeout heartbeat"] --> F
        F3["Apply module-data (-x)"] --> F
        F4["Scanner::scan_file()"] --> F
    end
    
    subgraph "Result Handling"
        G1["TextOutputHandler"] --> G
        G2["NdJsonOutputHandler"] --> G
        G3["JsonOutputHandler"] --> G
    end
```

Sources: [cli/src/commands/scan.rs:175-539](), [cli/src/commands/scan.rs:646-1054]()

## Command Options

The `scan` command supports numerous options that control its behavior. These options can be categorized into several groups:

### Rule Loading and Compilation Options

| Option | Description |
|--------|-------------|
| `--compiled-rules`, `-C` | Indicates that `RULES_PATH` is a file with compiled rules [cli/src/commands/scan.rs:58-60]() |
| `--path-as-namespace` | Use file path as rule namespace [cli/src/commands/mod.rs:239-241]() |
| `--include-dir <PATH>`, `-I <PATH>` | Directory in which to search for included files [cli/src/commands/mod.rs:242-244]() |
| `--relaxed-re-syntax` | Use a more relaxed syntax check while parsing regular expressions [cli/src/commands/mod.rs:245-247]() |
| `--define <VAR=VALUE>`, `-d <VAR=VALUE>` | Define external variable (int, float, bool, or string) [cli/src/commands/mod.rs:221-226]() |

### Target Selection and Traversal Options

| Option | Description |
|--------|-------------|
| `--scan-list` | Indicates that `TARGET_PATH` is a file containing paths to be scanned [cli/src/commands/scan.rs:111-113]() |
| `--recursive[=<MAX_DEPTH>]`, `-r[=<MAX_DEPTH>]` | Scan directories recursively with optional depth limit (default 1000) [cli/src/commands/scan.rs:105-110]() |
| `--skip-larger <FILE_SIZE>`, `-z <FILE_SIZE>` | Skip files larger than the given size [cli/src/commands/scan.rs:114-116]() |

### Output Control Options

| Option | Description |
|--------|-------------|
| `--count`, `-c` | Print only the number of matches per file [cli/src/commands/scan.rs:61-62]() |
| `--negate`, `-n` | Print non-satisfied rules only [cli/src/commands/scan.rs:82-83]() |
| `--output-format <FORMAT>`, `-o <FORMAT>` | Output format: `text`, `ndjson`, or `json` [cli/src/commands/scan.rs:87-90]() |
| `--print-meta`, `-m` | Print rule metadata [cli/src/commands/scan.rs:91-92]() |
| `--print-namespace`, `-e` | Print rule namespace [cli/src/commands/scan.rs:93-94]() |
| `--print-strings[=<N>]`, `-s[=<N>]` | Print matching patterns with optional character limit (default 120) [cli/src/commands/scan.rs:95-100]() |
| `--print-tags`, `-g` | Print rule tags [cli/src/commands/scan.rs:101-102]() |
| `--tag <TAG>`, `-t <TAG>` | Print only rules tagged as TAG [cli/src/commands/scan.rs:117-119]() |

### Performance and Throttling Options

| Option | Description |
|--------|-------------|
| `--threads <NUM_THREADS>`, `-p <NUM_THREADS>` | Use the given number of threads for parallel scanning [cli/src/commands/scan.rs:120-123]() |
| `--timeout <SECONDS>`, `-a <SECONDS>` | Abort scanning after the given number of seconds [cli/src/commands/scan.rs:124-127]() |
| `--cpu-limit <PERCENTAGE>` | Limit CPU usage (1-99%) by introducing sleep delays [cli/src/commands/scan.rs:63-65]() |
| `--fast-scan`, `-f` | Enable fast-scan mode (stop pattern matching after first occurrence) [cli/src/commands/scan.rs:68-70]() |
| `--no-mmap` | Force reading files into memory instead of using memory-mapped files [cli/src/commands/scan.rs:84-86]() |

## Scan Command Architecture

The internal architecture leverages `ParWalker` for efficient file traversal and `OutputHandler` for decoupled result rendering.

```mermaid
flowchart TD
    subgraph "CLI Entry"
        A["exec_scan()"]
    end

    subgraph "Rule Management"
        B["compile_rules()"]
        T["yara_x::Rules"]
    end

    subgraph "Traversal Engine"
        C["walk::ParWalker"]
        W["walk::Walker"]
    end

    subgraph "Scanning Core"
        U["yara_x::Scanner"]
        V["yara_x::ScanResults"]
    end

    subgraph "Output Pipeline"
        D["OutputHandler trait"]
        Q["TextOutputHandler"]
        R["NdJsonOutputHandler"]
        S["JsonOutputHandler"]
    end

    A --> B
    B --> T
    A --> C
    C --> W
    C --> U
    U --> V
    A --> D
    D --> Q
    D --> R
    D --> S
    V --> D
```

Sources: [cli/src/commands/scan.rs:175-539](), [cli/src/walk.rs:37-140](), [cli/src/commands/scan.rs:646-1054]()

## Output Formats

The `scan` command supports three output formats, defined by the `OutputFormats` enum [cli/src/commands/scan.rs:30-38]():

### 1. Text Output (Default)
Human-readable output with one line per matching rule. Controlled by `TextOutputHandler`. It uses the `yansi` crate for colored terminal output when a TTY is detected.
- **Format**: `rule_identifier [metadata] [tags] file_path`
- **Strings**: If `--print-strings` is used, matching patterns are printed below the rule line as `offset:length:identifier:data` [cli/src/commands/scan.rs:784-966]().

### 2. NDJSON (Newline Delimited JSON)
Outputs one JSON object per line. This is ideal for piping into other tools.
- **Structure**: Each line is a self-contained JSON object representing the results for a single file [cli/src/commands/scan.rs:968-1011]().

### 3. JSON
Produces a single, large JSON array containing all results, emitted only after the entire scan is complete.
- **Implementation**: Uses a `Mutex<Vec<MatchJson>>` to collect results from multiple threads before final serialization [cli/src/commands/scan.rs:1013-1054]().

## Performance Features

### Parallel File Walking
The `scan` command uses `walk::ParWalker`, which utilizes a thread pool to traverse directories and scan files concurrently. The number of threads defaults to the CPU count but can be overridden with `--threads` [cli/src/commands/scan.rs:120-123](), [cli/src/walk.rs:251-260]().

### CPU Throttling
The `--cpu-limit` feature restricts CPU utilization. The scanner measures the time spent scanning a file and calculates a required sleep duration to maintain the target percentage [cli/src/commands/scan.rs:63-65]().

### Timeout Configuration
Scanning can be aborted using `--timeout`. The CLI sets a timeout on the `yara_x::Scanner` which triggers a heartbeat check during WASM execution and pattern matching [cli/src/commands/scan.rs:124-127]().

## Profiling Support

When built with the `rules-profiling` feature, the `scan` command can collect and display profiling information about rule execution.

```mermaid
classDiagram
    class ProfilingData {
        +String namespace
        +String rule
        +Duration condition_exec_time
        +Duration pattern_matching_time
        +Duration total_time
    }
    class ScanState {
        +AtomicUsize num_scanned_files
        +AtomicUsize num_matching_files
        +Mutex profiling_data
    }
    ScanState "1" *-- "many" ProfilingData : tracks
```

Sources: [cli/src/commands/scan.rs:131-151](), [cli/src/commands/scan.rs:195-216]()

## Error Handling

The `scan` command uses `anyhow` for error propagation. It specifically handles:
- **ScanError**: Returned by the core engine (e.g., timeouts, memory limits) [cli/src/commands/scan.rs:18-19]().
- **IO Errors**: Handled during file walking or reading [cli/src/walk.rs:140-171]().
- **Compilation Errors**: Handled during the initial rule loading phase [cli/src/commands/mod.rs:153-217]().

Sources: [cli/src/commands/scan.rs:477-499](), [cli/src/walk.rs:162-167]()

## Examples

**Scan a directory recursively for files matching rules in `my_rules.yar`:**
```bash
yr scan -r my_rules.yar ./target_dir
```

**Scan using multiple namespaces and output NDJSON:**
```bash
yr scan -o ndjson ns1:rules1.yar ns2:rules2.yar ./target_file
```

**Limit CPU usage to 50% and print matching strings:**
```bash
yr scan --cpu-limit 50 --print-strings rules.yar ./large_dir
```

Sources: [site/content/docs/cli/commands.md:113-187](), [cli/src/help.rs:144-163]()

---

