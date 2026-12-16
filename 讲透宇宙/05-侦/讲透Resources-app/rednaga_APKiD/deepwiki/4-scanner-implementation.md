<!-- source: DeepWiki mcp.deepwiki.com · repo rednaga/APKiD · page 4 Scanner Implementation · fetched 2026-11-16 -->

# Scanner Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkid/apkid.py](apkid/apkid.py)
- [apkid/main.py](apkid/main.py)
- [apkid/output.py](apkid/output.py)

</details>



## Purpose and Scope

This document details the implementation of the APKiD Scanner, which is responsible for analyzing Android application files (APK, DEX, ELF, etc.) and applying YARA rules to identify packers, protectors, obfuscators, and other characteristics. The Scanner is the core component that processes files, determines their types, and executes the matching logic against the rule set. For information about the YARA rules themselves, see [YARA Rules System](#3).

## Scanner Architecture

The APKiD Scanner is implemented as a modular system with several key components that work together to analyze files.

```mermaid
classDiagram
    class "Scanner" {
        rules: yara.Rules
        options: Options
        scan(path)
        scan_file(file_path)
        scan_file_obj(file, file_path)
        _scan_zip(zf, depth)
        _scan_zip_entry(zf, info, results, depth)
        _should_scan(file, name)
        _type_file(file)
        _is_zipfile(file, name)
    }

    class "Options" {
        timeout: int
        verbose: bool
        typing: str
        entry_max_scan_size: int
        scan_depth: int
        recursive: bool
        rules_manager: RulesManager
        output: OutputFormatter
    }

    class "RulesManager" {
        load()
        hash: str
    }

    class "OutputFormatter" {
        json_output: bool
        output_dir: str
        write(results)
        build_json_output(results)
    }

    "Scanner" --> "Options" : uses
    "Options" --> "RulesManager" : contains
    "Options" --> "OutputFormatter" : contains
    "Scanner" ..> "yara.Rules" : uses
```

Sources: [apkid/apkid.py:104-232](), [apkid/apkid.py:50-101]()

### Key Components

1. **Scanner Class** - The main class that conducts the scanning operations. It applies YARA rules to files and processes the results.

2. **Options Class** - Contains configuration settings for the Scanner, including scanning timeout, verbosity, file typing method, scan depth for nested archives, and output formatting options.

3. **RulesManager** - Manages the loading and access to YARA rules used for detection.

4. **OutputFormatter** - Formats and outputs scan results in different formats (console or JSON).

## Scanning Workflow

The Scanner follows a methodical process to analyze files, with special handling for archive formats like APK files.

```mermaid
flowchart TD
    A["scan(path)"] --> B{"Is it a file?"}
    B -->|"Yes"| C["scan_file(file_path)"]
    B -->|"No"| D["scan_directory(dir_path)"]
    D --> E["For each file in directory"]
    E --> A
    
    C --> F["Open file"]
    F --> G["scan_file_obj(file, file_path)"]
    G --> H{"_should_scan?"}
    H -->|"No"| Z["Return empty results"]
    H -->|"Yes"| I["Apply YARA rules"]
    I --> J{"Is ZIP file?"}
    J -->|"No"| K["Return results"]
    J -->|"Yes"| L["_scan_zip(zf)"]
    
    L --> M["For each entry in ZIP"]
    M --> N{"Is directory?"}
    N -->|"Yes"| M
    N -->|"No"| O["_scan_zip_entry()"]
    O --> P["Read entry data"]
    P --> Q{"_should_scan?"}
    Q -->|"No"| M
    Q -->|"Yes"| R["Apply YARA rules"]
    R --> S{"Is ZIP AND depth < max?"}
    S -->|"Yes"| T["Recurse: _scan_zip()"]
    S -->|"No"| M
    
    T --> M
    M --> U["Return ZIP results"]
    U --> K
```

Sources: [apkid/apkid.py:110-117](), [apkid/apkid.py:122-150](), [apkid/apkid.py:152-185]()

### File Processing Steps

1. **Path Analysis**: The Scanner first determines if the input path is a file or directory.

2. **File Scanning**: For individual files, the Scanner:
   - Opens the file in binary mode
   - Checks if the file should be scanned based on type detection
   - Applies YARA rules to the file content
   - If the file is a ZIP (including APK, JAR), extracts and scans its contents

3. **Directory Scanning**: For directories, the Scanner iterates through all files, optionally recursing into subdirectories based on the `recursive` option.

4. **ZIP Processing**: For ZIP files (including APKs):
   - Each entry is extracted and examined
   - If the entry matches the criteria for scanning, YARA rules are applied
   - If the entry is itself a ZIP and the depth limit hasn't been reached, the Scanner recursively processes it

### File Type Detection

The Scanner uses two main methods to determine if a file should be scanned:

```mermaid
flowchart TD
    A["_should_scan(file, name)"] --> B{"typing option?"}
    B -->|"magic"| C["_type_file(file)"]
    B -->|"filename"| D["Check file extension"]
    B -->|"none"| E["Scan everything"]
    
    C --> F{"Match in SCANNABLE_FILE_MAGICS?"}
    F -->|"Yes"| G["Return true"]
    F -->|"No"| H["Return false"]
    
    D --> I{"Extension matches?"}
    I -->|"Yes"| G
    I -->|"No"| H
    
    E --> G
```

Sources: [apkid/apkid.py:206-220](), [apkid/apkid.py:187-194](), [apkid/apkid.py:39-46]()

1. **Magic-based detection**: Examines the file's magic bytes to determine its type:
   - ZIP files: Start with bytes `PK\x03\x04`, `PK\x05\x06`, or `PK\x07\x08`
   - DEX files: Start with `dex\n` or `dey\n`
   - ELF files: Start with `\x7fELF`
   - Resource files: Start with `\x02\x00\x0c\x00`
   - DLL files: Start with `MZ\x90\x00`

2. **Filename-based detection**: Checks file extensions or names:
   - For ZIP detection: `.apk`, `.zip`, or `.jar` extensions
   - For general scanning: Matches against patterns like `classes*`, `AndroidManifest.xml`, `lib/`, `.so`, `.dex`, `.apk`, `.arsc`, or `.dll`

## Scanner Configuration Options

The Scanner's behavior can be customized through the `Options` class, which offers several parameters to control the scanning process.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `timeout` | int | 10 | Maximum seconds for YARA matching before timeout |
| `verbose` | bool | False | Whether to log warnings and debug information |
| `typing` | str | "magic" | Method to determine which files to scan ("magic", "filename", or None) |
| `entry_max_scan_size` | int | 0 | Maximum size of ZIP entries to scan (0 = no limit) |
| `scan_depth` | int | 2 | How many times to recurse into nested archives |
| `recursive` | bool | False | Whether to scan subdirectories when processing a directory |
| `include_types` | bool | False | Whether to include file type information in results |

Sources: [apkid/apkid.py:52-101]()

### File Typing Methods

The Scanner supports three methods to determine which files should be scanned:

1. **Magic-based typing** (`typing="magic"`): 
   - Examines the file's magic bytes to determine its type
   - Only scans files with recognized magic bytes
   - Default and recommended for balance of speed and accuracy

2. **Filename-based typing** (`typing="filename"`):
   - Uses file extensions and names to determine which files to scan
   - Faster but may miss files with incorrect extensions

3. **No typing** (`typing=None`):
   - Scans every file encountered
   - Most thorough but slowest approach

Sources: [apkid/apkid.py:69-78](), [apkid/apkid.py:206-220]()

## Integration with Rule System and Output

The Scanner bridges between file processing and rule application, connecting with other major components of APKiD.

```mermaid
sequenceDiagram
    participant "main.py" as Main
    participant "Scanner" as Scanner
    participant "Options" as Options
    participant "RulesManager" as RulesManager
    participant "OutputFormatter" as OutputFormatter
    participant "YARA Engine" as YARA

    Main->>Options: create(timeout, typing, scan_depth, etc.)
    Options->>RulesManager: create()
    Options->>OutputFormatter: create(json_output, output_dir)
    Main->>RulesManager: load()
    RulesManager-->>Main: return rules
    Main->>Scanner: create(rules, options)
    Main->>Scanner: scan(path)
    
    Scanner->>Scanner: scan_file() or scan_directory()
    Scanner->>YARA: match(data, timeout)
    YARA-->>Scanner: return matches
    Scanner->>Scanner: _scan_zip() for archives
    Scanner->>OutputFormatter: write(results)
    OutputFormatter->>OutputFormatter: format results (JSON or console)
```

Sources: [apkid/main.py:82-94](), [apkid/apkid.py:110-150](), [apkid/output.py:93-142]()

### Result Processing

After scanning, matches are collected and passed to the `OutputFormatter` for presentation:

1. Each file or archive entry with matches is added to the results dictionary
2. For ZIP files, results include nested paths with `!` separators to indicate containment
3. The `OutputFormatter` processes these results based on configuration:
   - Console output: Formatted with optional colorization of tags
   - JSON output: Structured data suitable for further processing
   - File output: Results written to files in a specified directory

Sources: [apkid/apkid.py:126-150](), [apkid/output.py:93-177]()

## Error Handling

The Scanner incorporates error handling to prevent failures when processing problematic files:

1. Exceptions during file scanning are caught, logged, and allow the Scanner to continue with other files
2. For ZIP entries, exceptions during processing of an individual entry don't prevent other entries from being scanned
3. A scan depth limit prevents infinite recursion when processing maliciously crafted nested archives

Sources: [apkid/apkid.py:123-130](), [apkid/apkid.py:157-162]()

## Performance Considerations

Several design choices in the Scanner implementation address performance:

1. **File typing**: By default, only files with recognized magic bytes are scanned, avoiding unnecessary processing
2. **ZIP entry size limit**: Large entries can be skipped via the `entry_max_scan_size` option
3. **Scan depth limit**: Prevents processing deeply nested archives that could cause performance issues
4. **Timeout parameter**: Ensures YARA matching doesn't run indefinitely on complex files

Sources: [apkid/apkid.py:79-85](), [apkid/apkid.py:89-90]()

---

