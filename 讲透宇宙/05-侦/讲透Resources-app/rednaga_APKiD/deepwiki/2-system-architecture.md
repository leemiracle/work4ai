<!-- source: DeepWiki mcp.deepwiki.com · repo rednaga/APKiD · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkid/apkid.py](apkid/apkid.py)
- [apkid/main.py](apkid/main.py)
- [apkid/output.py](apkid/output.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the high-level system architecture of APKiD, detailing the core components, their responsibilities, and interactions within the system. It focuses on the technical implementation of the scanner engine, file processing mechanism, rule management, and output formatting system. For information about the specific YARA rules used for detection, please refer to the [YARA Rules System](#3) page.

## Core Components Overview

APKiD is built around several key components that work together to identify characteristics of Android applications:

```mermaid
graph TD
    subgraph "APKiD System"
        CLI["CLI<br>(main.py)"] -->|initializes| Scanner["Scanner<br>(apkid.py)"]
        CLI -->|creates| Options["Options<br>(apkid.py)"]
        Options -->|contains| RulesManager["RulesManager<br>(rules.py)"]
        Options -->|contains| OutputFormatter["OutputFormatter<br>(output.py)"]
        Scanner -->|uses| YaraRules["YARA Rules"]
        RulesManager -->|loads| YaraRules
        Scanner -->|analyzes| InputFiles["Files (APK/DEX/ELF/etc)"]
        Scanner -->|passes results to| OutputFormatter
        OutputFormatter -->|formats| Results["Scan Results<br>(Console/JSON)"]
    end
    
    classDef core stroke-width:2px;
    class Scanner,RulesManager,YaraRules core;
```

Sources: [apkid/main.py:82-94](), [apkid/apkid.py:50-101](), [apkid/apkid.py:104-118]()

## Component Descriptions

### Command Line Interface (CLI)

The CLI serves as the entry point for APKiD, processing user arguments and initializing the scanning process.

```mermaid
flowchart TD
    Main["main()"] -->|calls| GetParser["get_parser()"]
    Main -->|calls| BuildOptions["build_options(args)"]
    Main -->|creates| Scanner["Scanner(rules, options)"]
    Main -->|calls| ScanMethod["scanner.scan(input)"]
    
    BuildOptions -->|returns| Options["Options object"]
    Options -->|initializes| RulesManager["RulesManager"]
    Options -->|initializes| OutputFormatter["OutputFormatter"]
```

Sources: [apkid/main.py:33-95]()

The CLI processes command-line arguments through `argparse`, configuring options such as:
- Scanning behavior (recursion, timeout, scanning depth)
- Output format (JSON or console)
- File typing method (magic bytes or filename)

### Options Class

The `Options` class serves as a configuration container that holds settings for the scanning process and initializes other core components.

```python
# Key options that influence system behavior
timeout = 10              # YARA scan timeout in seconds
scan_depth = 2            # How deep to go when scanning nested ZIPs
typing = 'magic'          # How to determine file types (magic/filename/none)
entry_max_scan_size = 0   # Max size of ZIP entries to scan (0 = no limit)
recursive = False         # Whether to scan subdirectories recursively
```

Sources: [apkid/apkid.py:50-101]()

### Scanner Engine

The `Scanner` class forms the core of APKiD, responsible for analyzing files and directories by applying YARA rules.

```mermaid
flowchart TD
    Scan["scan(path)"] -->|checks type| PathType{"Path type?"}
    PathType -->|file| ScanFile["scan_file(file_path)"]
    PathType -->|directory| ScanDir["scan_directory(dir_path)"]
    
    ScanDir -->|processes each| YieldPaths["_yield_file_paths(dir_path)"]
    YieldPaths -->|for each file| Scan
    
    ScanFile -->|opens file| ScanFileObj["scan_file_obj(file, file_path)"]
    ScanFileObj -->|checks if| ShouldScan["_should_scan(file, name)"]
    
    ShouldScan -->|yes| ApplyRules["Apply YARA rules"]
    ShouldScan -->|no| Skip["Skip file"]
    
    ApplyRules -->|check if| IsZip["_is_zipfile(file, name)"]
    IsZip -->|yes| ScanZip["_scan_zip(zf, depth)"]
    ScanZip -->|for each entry| ScanZipEntry["_scan_zip_entry(zf, info, results, depth)"]
    
    ScanZipEntry -->|if nested zip and depth < max| ScanZip
```

Sources: [apkid/apkid.py:104-232]()

### File Type Detection

APKiD determines which files to scan based on either file magic numbers or file extensions:

```mermaid
graph TD
    FileInput["Input File"] -->|passed to| ShouldScan["_should_scan(file, name)"]
    ShouldScan -->|checks| TypingMode{"options.typing?"}
    
    TypingMode -->|"magic"| TypeFile["_type_file(file)"]
    TypeFile -->|reads magic bytes| CheckMagic{"matches SCANNABLE_FILE_MAGICS?"}
    
    TypingMode -->|"filename"| CheckExtension{"filename matches pattern?<br>(dex, so, apk, etc)"}
    
    TypingMode -->|"none"| AlwaysScan["Always scan"]
    
    CheckMagic -->|yes| DoScan["Scan file"]
    CheckMagic -->|no| SkipFile["Skip file"]
    
    CheckExtension -->|yes| DoScan
    CheckExtension -->|no| SkipFile
    
    AlwaysScan --> DoScan
```

Sources: [apkid/apkid.py:187-220]()

APKiD recognizes these file types through their magic bytes:
- ZIP files (APK/JAR): `PK\x03\x04`, `PK\x05\x06`, `PK\x07\x08`
- DEX files: `dex\n`, `dey\n`
- ELF files: `\x7fELF`
- Resource files: `\x02\x00\x0c\x00`
- DLL files: `MZ\x90\x00`

### Output Formatting

The `OutputFormatter` class processes scan results and presents them in either console or JSON format:

```mermaid
flowchart TD
    Results["Scan Results"] -->|sent to| Write["write(results)"]
    
    Write -->|checks| OutputDir{"output_dir set?"}
    OutputDir -->|yes| BuildJson["build_json_output(results)"]
    BuildJson -->|writes to| File["File in output_dir"]
    
    OutputDir -->|no| JsonFormat{"json enabled?"}
    JsonFormat -->|yes| PrintJson["_print_json(results)"]
    JsonFormat -->|no| PrintConsole["_print_console(results)"]
    
    PrintJson -->|calls| BuildJson
    PrintJson -->|outputs| JsonStdout["JSON to stdout"]
    
    PrintConsole -->|formats with| BuildMatchResults["_build_match_results(matches)"]
    PrintConsole -->|outputs| TextStdout["Formatted text to stdout"]
```

Sources: [apkid/output.py:84-177]()

## Scan Process Flow

The complete scanning process involves multiple components working together:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "main.py"
    participant Scanner as "Scanner"
    participant Rules as "RulesManager"
    participant Output as "OutputFormatter"
    
    User->>Main: Execute with arguments
    Main->>Rules: load()
    Rules-->>Main: compiled YARA rules
    Main->>Scanner: Create Scanner(rules, options)
    Main->>Scanner: scan(input_path)
    
    alt Input is file
        Scanner->>Scanner: scan_file(path)
        Scanner->>Scanner: scan_file_obj(file, path)
        Scanner->>Scanner: _should_scan(file, name)
        Scanner->>Scanner: Apply YARA rules
        Scanner->>Scanner: Check if ZIP (_is_zipfile)
        
        alt Is ZIP file
            Scanner->>Scanner: _scan_zip(zipfile)
            loop For each entry
                Scanner->>Scanner: _scan_zip_entry()
                Scanner->>Scanner: Apply YARA rules
                
                alt Is nested ZIP and depth < max_depth
                    Scanner->>Scanner: _scan_zip(nested_zip, depth+1)
                end
            end
        end
    else Input is directory
        Scanner->>Scanner: scan_directory(path)
        Scanner->>Scanner: _yield_file_paths(path)
        loop For each file
            Scanner->>Scanner: scan(file_path)
        end
    end
    
    Scanner->>Output: write(results)
    
    alt output_dir set
        Output->>Output: build_json_output(results)
        Output->>User: Write JSON to files
    else json enabled
        Output->>Output: _print_json(results)
        Output->>User: Print JSON to console
    else
        Output->>Output: _print_console(results)
        Output->>User: Print formatted text to console
    end
```

Sources: [apkid/main.py:82-94](), [apkid/apkid.py:110-150](), [apkid/output.py:93-120]()

## Design Principles

APKiD follows several key design principles:

1. **Modularity**: Each component has well-defined responsibilities that facilitate maintenance and extension.
2. **Configurability**: Extensive options allow users to control scanning behavior for different use cases.
3. **Security**: Scan depth limits prevent resource exhaustion when processing potentially malicious archives.
4. **Extensibility**: The architecture makes it easy to add support for new file types and detection rules.

## Key Classes and Their Responsibilities

| Class | File | Primary Responsibility |
|-------|------|------------------------|
| `Scanner` | apkid.py | Core scanning engine; processes files and applies YARA rules |
| `Options` | apkid.py | Configuration container; holds scan settings and initializes components |
| `RulesManager` | Referenced in apkid.py | Manages loading and access to YARA rules |
| `OutputFormatter` | output.py | Formats and presents scan results in different formats |

Sources: [apkid/apkid.py:50-101](), [apkid/apkid.py:104-232](), [apkid/output.py:84-177]()

## Integration Points

APKiD can be integrated into larger systems through:

1. **Command-line invocation**: Using the CLI tool directly
2. **Python package import**: Importing the APKiD classes and using them programmatically
3. **Docker container**: Running APKiD in an isolated environment

The primary integration points are:
- The `Scanner` class for file analysis
- The `Options` class for configuration
- The JSON output format for machine-readable results

Sources: [setup.py:71-109](), [apkid/main.py:82-94]()

## Performance Considerations

Several architecture decisions impact APKiD's performance:

1. **File Typing Method**: The `typing` option controls the trade-off between speed and thoroughness:
   - `magic`: Only examines file headers for known magic bytes
   - `filename`: Uses filename extensions to identify file types
   - `none`: Scans all files (slowest but most thorough)

2. **Entry Size Limit**: The `entry_max_scan_size` option prevents scanning large ZIP entries.

3. **Scan Depth Control**: The `scan_depth` option prevents excessive recursion into nested archives.

4. **YARA Timeout**: The `timeout` option prevents rules from running too long on complex files.

Sources: [apkid/apkid.py:52-101]()

---

