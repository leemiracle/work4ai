<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/capa · page 6 Advanced Usage · fetched 2026-11-16 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [capa/helpers.py](capa/helpers.py)
- [capa/ida/helpers.py](capa/ida/helpers.py)
- [capa/ida/plugin/README.md](capa/ida/plugin/README.md)
- [capa/main.py](capa/main.py)
- [doc/limitations.md](doc/limitations.md)
- [scripts/bulk-process.py](scripts/bulk-process.py)
- [scripts/profile-time.py](scripts/profile-time.py)
- [scripts/show-capabilities-by-function.py](scripts/show-capabilities-by-function.py)
- [scripts/show-features.py](scripts/show-features.py)

</details>



This document covers advanced usage scenarios and techniques for the capa tool beyond the basic command-line functionality. Advanced usage includes rule caching, batch processing, function and process filtering, and performance optimization techniques. For information about basic usage, see [Basic Usage](#1.2), and for details about writing custom rules, refer to [Writing Custom Rules](#2.3).

## Rule Caching

Capa implements a rule caching system to improve performance when analyzing multiple samples with the same rule set. This system significantly reduces startup time by avoiding repeated parsing and compilation of rules.

### How Rule Caching Works

```mermaid
flowchart TD
    subgraph "Rule Caching System"
        A["Rule Files (YAML)"] --> B{"Cache Exists?"}
        B -->|"Yes"| C{"Cache Up-to-Date?"}
        B -->|"No"| D["Parse Rules"]
        C -->|"Yes"| E["Load from Cache"]
        C -->|"No"| D
        D --> F["Compile Rules"]
        F --> G["Store in Cache"]
        G --> H["RuleSet Object"]
        E --> H
    end
    
    H --> I["Rule Matching"]
```

Sources: [capa/main.py:661-674](), [capa/helpers.py:376-418]()

### Cache Location and Management

By default, capa stores its rule cache in the following locations:

- Standalone executable: In the `cache` directory within the executable's directory
- Library/source installation: In the user's data directory (platform-specific)

The cache is automatically managed, with capa validating the cache freshness by comparing timestamps of the cache files against the rule code files.

```mermaid
flowchart TD
    subgraph "Cache Validation Process"
        A["Start capa"] --> B{"Running in Dev Mode?"}
        B -->|"Yes"| C{"Cache Newer than Rules Code?"}
        B -->|"No"| F["Use Cache"]
        C -->|"Yes"| F
        C -->|"No"| D["Disable Cache"]
        D --> E["Log Warning"]
    end
```

Sources: [capa/main.py:661-674](), [capa/helpers.py:376-418]()

### Controlling Cache Behavior

In normal operation, capa automatically manages its cache. However, in development environments, capa may disable caching to avoid unexpected errors when the rule system code changes. You can see messages about cache usage in debug mode:

```
$ capa -d sample.exe
[debug] capa.loader: not using cache. delete the cache file manually to use rule caching again
```

Sources: [capa/main.py:661-674](), [capa/helpers.py:376-418]()

## Batch Processing

For analysts working with multiple samples, capa provides mechanisms for efficient batch processing.

### Using the Bulk Processing Script

The `bulk-process.py` script allows you to run capa against multiple files and collect the results in a single JSON document:

```
$ python scripts/bulk-process.py /path/to/samples
```

This script recursively processes all samples in the specified directory and outputs a JSON document containing the results.

### Parallelism Options

The bulk processing script supports multiple parallelism modes to optimize performance:

```mermaid
flowchart TD
    subgraph "Bulk Processing Options"
        A["bulk-process.py"] --> B{"--no-mp Flag Set?"}
        B -->|"Yes"| C{"--parallelism = 1?"}
        B -->|"No"| D["Use Process Pool"]
        C -->|"Yes"| E["Use Single Thread"]
        C -->|"No"| F["Use Thread Pool"]
    end
    
    D --> G["Process Samples"]
    E --> G
    F --> G
    G --> H["Collect Results"]
    H --> I["Output JSON"]
```

You can control the parallelism behavior with these options:

- `-n, --parallelism`: Set the number of parallel workers (default: CPU count)
- `--no-mp`: Use threading instead of multiprocessing

```
$ python scripts/bulk-process.py -n 4 --no-mp /path/to/samples
```

Sources: [scripts/bulk-process.py:63-70](), [scripts/bulk-process.py:175-196]()

## Function and Process Filtering

Capa supports analyzing specific functions or processes within a file, which is particularly useful when working with large binaries or complex sandbox reports.

### Filtering Static Analysis by Functions

For static analysis, you can specify exact functions to analyze using their virtual addresses:

```
$ capa --restrict-to-functions 0x401000,0x402000 sample.exe
```

This directs capa to analyze only the specified functions, ignoring the rest of the binary.

### Filtering Dynamic Analysis by Processes

For dynamic analysis of sandbox reports, you can filter by process IDs:

```
$ capa --restrict-to-processes 1234,5678 sandbox_report.json
```

This limits analysis to specific processes in the sandbox report, which is useful when analyzing reports with many monitored processes.

Sources: [capa/main.py:317-330]()

## Performance Profiling and Optimization

Capa includes tools for profiling and optimizing performance, which is particularly useful when processing large files or many files in batch.

### Profiling capa Performance

The `profile-time.py` script allows you to measure capa's performance on a specific sample:

```
$ python scripts/profile-time.py sample.exe --number 3 --repeat 5
```

This runs capa against the sample 15 times (3 iterations × 5 repetitions) and outputs timing statistics.

```mermaid
flowchart TD
    subgraph "Performance Profiling"
        A["profile-time.py"] --> B["Load Rules"]
        B --> C["Get Extractor"]
        C --> D["Run Multiple Iterations"]
        D --> E["Collect Timing Data"]
        E --> F["Report Statistics"]
        F --> G["Generate Performance Table"]
    end
```

The script outputs detailed statistics about:
- Feature evaluation counts
- Execution times (minimum, average, maximum)
- Performance counters for different operation types

Sources: [scripts/profile-time.py:15-44](), [scripts/profile-time.py:107-155]()

### Performance Optimization Tips

1. **Use rule caching**: Ensure capa can use its rule cache for repeated analyses
2. **Batch processing**: Use the bulk-process script with appropriate parallelism settings
3. **Function filtering**: Target specific functions of interest instead of analyzing entire binaries
4. **Output format**: Use JSON output when integrating with other tools to avoid rendering overhead
5. **Backend selection**: Choose the most efficient backend for your specific use case

Sources: [capa/main.py:661-674](), [scripts/bulk-process.py:175-196]()

## Feature Exploration

Capa provides tools to explore the extracted features, which is valuable for understanding how capa analyzes binaries and for developing rules.

### Exploring Extracted Features

The `show-features.py` script displays all features that capa extracts from a sample:

```
$ python scripts/show-features.py sample.exe
```

For more focused exploration, you can use the `-F` option to limit output to a specific function:

```
$ python scripts/show-features.py -F 0x401000 sample.exe
```

This displays features organized by:
- Global features
- File features
- Function features
- Basic block features
- Instruction features

Similarly, for dynamic analysis, you can filter by process:

```
$ python scripts/show-features.py -P explorer.exe sandbox_report.json
```

Sources: [scripts/show-features.py:16-72](), [scripts/show-features.py:136-165](), [scripts/show-features.py:186-268]()

### Exploring Capabilities by Function

The `show-capabilities-by-function.py` script shows detected capabilities organized by function:

```
$ python scripts/show-capabilities-by-function.py sample.exe
```

Output example:
```
function at 0x401000 with 33 features:
  - get hostname
  - initialize Winsock library
function at 0x401200 with 63 features:
  - create thread
  - terminate thread
```

This is particularly useful for identifying "complex functions" - functions that implement multiple capabilities.

Sources: [scripts/show-capabilities-by-function.py:16-56](), [scripts/show-capabilities-by-function.py:80-131]()

## Advanced Command-Line Options

Capa offers numerous command-line options for customizing analysis behavior.

### Format and Backend Selection

Capa supports multiple file formats and analysis backends:

```
$ capa -f FORMAT -b BACKEND sample
```

Where:
- `-f, --format`: Input format (pe, elf, dotnet, sc32, sc64, cape, etc.)
- `-b, --backend`: Analysis backend (viv, ida, binja, pefile, dotnet, etc.)

### Other Advanced Options

Additional advanced options include:

| Option | Purpose |
|--------|---------|
| `--color always\|auto\|never` | Control ANSI color in output |
| `-r, --rules PATH` | Specify custom rule paths |
| `-s, --signatures PATH` | Use custom FLIRT signatures |
| `-t, --tag TAG` | Filter rules by tag |
| `--os OS` | Override OS detection |

```
$ capa --color always -r /path/to/custom/rules -t ransomware sample.exe
```

Sources: [capa/main.py:216-369]()

## IDE Integration

Capa integrates with several popular reverse engineering IDEs for interactive capability analysis.

### IDA Pro Plugin

The capa explorer plugin for IDA Pro provides an interactive interface for exploring capabilities:

```mermaid
flowchart TD
    subgraph "IDA Pro Integration"
        A["capa Explorer Plugin"] --> B["Extract Features from IDB"]
        B --> C["Match Rules"]
        C --> D["Interactive UI"]
        D --> E["Rule Information"]
        D --> F["Details View"]
        D --> G["Highlight in Disassembly"]
        D --> H["Rule Generator"]
    end
```

The plugin allows you to:
1. Analyze your IDB without access to the original binary
2. Navigate directly to capability locations in the disassembly
3. Generate new rules from selected functions

Sources: [capa/ida/plugin/README.md:1-33](), [capa/ida/plugin/README.md:60-95]()

### Ghidra Integration

Capa also integrates with Ghidra through a script that:
1. Analyzes the current database
2. Displays capabilities in Ghidra's UI
3. Allows navigation to matched functions

Sources: [capa/main.py:48-60]()

## Conclusion

Advanced usage of capa allows for more efficient and targeted analysis of executables and sandbox reports. By leveraging rule caching, batch processing, function/process filtering, and performance optimization techniques, analysts can handle larger datasets and more complex samples effectively.

Remember that capa has certain limitations, particularly when dealing with packed binaries, installers, or nested function calls. For more information on these limitations, see [Limitations](#doc/limitations.md).

---

