# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)
- [apkid/__init__.py](apkid/__init__.py)

</details>



APKiD is a specialized tool designed to identify how Android applications (APKs) are made. It detects compilers, packers, obfuscators, and other modifications applied to Android applications by using signature-based scanning through YARA rules. This documentation describes the system architecture, components, and usage of the APKiD repository (https://github.com/rednaga/APKiD). For detailed information about the YARA rules system that powers APKiD, see [YARA Rules System](#3).

## What is APKiD?

APKiD is essentially "_PEiD for Android_" - a reference to the popular Windows executable identifier tool. It helps analysts, security researchers, and developers understand how an Android application was built, manipulated, or protected.

```mermaid
graph TD
    subgraph "APKiD Tool Functionality"
        A["APKiD Scanner"] --> B["Identifies Compilers"]
        A --> C["Detects Packers"]
        A --> D["Recognizes Obfuscators"]
        A --> E["Finds Anti-Analysis Features"]
        A --> F["Identifies Protection Solutions"]
    end
```

Sources: [README.md:9-9](), [README.md:15-19]()

## Core Components

APKiD consists of several key components that work together to analyze Android applications and identify their characteristics:

```mermaid
graph LR
    subgraph "APKiD System Architecture"
        User["User/Tool Consumer"] --> CLI["Command Line Interface"]
        CLI --> Scanner["Scanner Engine"]
        Scanner --> RuleSystem["YARA Rules System"]
        Scanner --> FileProcessor["File Processor"]
        FileProcessor --> TypeDetector["File Type Detector"]
        Scanner --> ResultCollector["Result Collector"]
        ResultCollector --> OutputFormatter["Output Formatter"]
    end
```

1. **YARA Rules System**: The heart of APKiD containing signatures for identifying various application characteristics
2. **Scanner Engine**: Processes files and applies YARA rules to detect matches
3. **File Processor**: Handles file extraction and preparation for scanning
4. **Output Formatter**: Presents results in user-friendly formats (console or JSON)
5. **Command Line Interface**: Provides user interaction with the system

Sources: [README.md:9-9](), [apkid/__init__.py:27-32]()

## Supported File Types

APKiD can analyze multiple file types found in Android applications:

| File Type | Description | What APKiD Detects |
|-----------|-------------|-------------------|
| APK | Android Package | Packers, protectors, obfuscators |
| DEX | Dalvik Executable | Compilers, packers, protectors, obfuscators, anti-VM techniques |
| ELF | Native Libraries | Packers, protectors, obfuscators, anti-VM techniques |
| Resources | Android resources | Signs of manipulation |

Sources: [README.md:54-79]()

## Scanning Process

The APKiD scanning process follows a clear workflow from input to results:

```mermaid
flowchart TB
    Start["Start Scan"] --> InputProcessing["Process Input Files"]
    InputProcessing --> IsDirectory{"Is Directory?"}
    IsDirectory -->|"Yes"| ProcessDirectory["Process Each File"]
    IsDirectory -->|"No"| ProcessFile["Process Single File"]
    ProcessDirectory --> FileTypeDetection
    ProcessFile --> FileTypeDetection["Detect File Type"]
    FileTypeDetection --> IsArchive{"Is ZIP/APK?"}
    IsArchive -->|"Yes"| ExtractContents["Extract Contents"]
    IsArchive -->|"No"| DirectScan["Direct Scan"]
    ExtractContents --> ScanEntries["Scan ZIP Entries"]
    ScanEntries --> IsNested{"Nested ZIP?"}
    IsNested -->|"Yes"| DepthLimit{"Within Depth Limit?"}
    DepthLimit -->|"Yes"| ScanEntries
    DepthLimit -->|"No"| ApplyRules
    IsNested -->|"No"| ApplyRules
    DirectScan --> ApplyRules["Apply YARA Rules"]
    ApplyRules --> CollectResults["Collect Results"]
    CollectResults --> FormatOutput["Format Output"]
    FormatOutput --> End["End Scan"]
```

The scanner processes input files, determines their type, extracts contents if necessary, applies the appropriate YARA rules, and formats the results.

Sources: [README.md:43-50](), [README.md:54-79]()

## Installation and Usage

APKiD can be installed and used in multiple ways:

1. **Python Package**: Install directly via pip
   ```
   pip install apkid
   ```

2. **Docker Container**: Run in an isolated environment
   ```
   docker build . -t rednaga:apkid
   docker/apkid.sh example.apk
   ```

3. **Development Mode**: For contributors and custom rule developers
   ```
   git clone https://github.com/rednaga/APKiD
   cd APKiD
   python prep-release.py
   pip install -e .[dev,test]
   ```

For detailed instructions on command-line usage options, see [Command Line Usage](#5.1).

Sources: [README.md:21-50](), [README.md:89-104]()

## License

APKiD is available under a dual license model:

1. **Commercial License**: For closed-source projects
2. **GPL License**: For open-source software

Users must choose one of these licenses depending on their needs and follow its policies. For full licensing details, see [Licensing](#6.4).

Sources: [README.md:83-88](), [apkid/__init__.py:10-25]()

## Use Cases

APKiD has several important applications in the Android security ecosystem:

1. **Malware Analysis**: Identifying suspicious compilation or protection patterns
2. **Piracy Detection**: Recognizing signs of app repackaging or tampering
3. **Vulnerability Research**: Understanding how an app is protected to guide analysis
4. **Competitive Analysis**: Learning about protection mechanisms used by other applications

Sources: [README.md:13-19](), [README.md:81-96]()

## Development and Contribution

APKiD welcomes contributions, particularly in the form of new detection rules. The project encourages submissions for new packers, protectors, obfuscators, and anti-analysis techniques. For detailed information on setting up a development environment and contributing to APKiD, see [Development & Contribution](#6).

Sources: [README.md:72-96](), [README.md:89-104]()

---

# Page: System Architecture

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

# Page: YARA Rules System

# YARA Rules System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkid/rules.py](apkid/rules.py)
- [apkid/rules/apk/common.yara](apkid/rules/apk/common.yara)
- [apkid/rules/dex/common.yara](apkid/rules/dex/common.yara)
- [prep-release.py](prep-release.py)

</details>



## Purpose and Scope

This document details the YARA Rules System that forms the core detection engine of APKiD. The system uses YARA, a pattern matching tool, to identify characteristics in Android applications including packers, protectors, obfuscators, compilers, and other features. This page explains how the rules are organized, structured, and managed within the codebase.

For information about specific rule types, see the dedicated pages for [APK Rules](#3.1), [DEX Rules](#3.2), [ELF Rules](#3.3), and [Other Rules](#3.4). For details on how the scanner applies these rules, see [Scanner Implementation](#4).

## Rule Organization

### Directory Structure

The YARA rules in APKiD are organized hierarchically by file type in the `apkid/rules/` directory:

```
apkid/rules/
├── apk/         # Rules for APK files
├── dex/         # Rules for DEX files
├── elf/         # Rules for ELF libraries
├── dll/         # Rules for DLL files
└── resources/   # Rules for resource files
```

### Rule Organization Diagram

The following diagram illustrates how rules are organized by file type and detection category:

```mermaid
graph TD
    RulesSystem["YARA Rules System\n(apkid/rules/)"] --> FileTypes["File Type Rules"]
    FileTypes --> APK["APK Rules\n(apkid/rules/apk/)"]
    FileTypes --> DEX["DEX Rules\n(apkid/rules/dex/)"]
    FileTypes --> ELF["ELF Rules\n(apkid/rules/elf/)"]
    FileTypes --> DLL["DLL Rules\n(apkid/rules/dll/)"]
    FileTypes --> RES["Resource Rules\n(apkid/rules/resources/)"]
    
    APK --> APK_Packers["Packers\n(packer tag)"]
    APK --> APK_Protectors["Protectors\n(protector tag)"]
    APK --> APK_Obfuscators["Obfuscators\n(obfuscator tag)"]
    
    DEX --> DEX_Packers["Packers\n(packer tag)"]
    DEX --> DEX_Protectors["Protectors\n(protector tag)"]
    DEX --> DEX_Obfuscators["Obfuscators\n(obfuscator tag)"]
    DEX --> DEX_Compilers["Compilers\n(compiler tag)"]
    DEX --> DEX_AntiVM["Anti-VM\n(anti_vm tag)"]
    DEX --> DEX_Abnormal["Abnormal\n(abnormal tag)"]
    
    ELF --> ELF_Packers["Packers\n(packer tag)"]
    ELF --> ELF_Protectors["Protectors\n(protector tag)"]
    ELF --> ELF_Obfuscators["Obfuscators\n(obfuscator tag)"]
    ELF --> ELF_AntiVM["Anti-VM\n(anti_vm tag)"]
```

Sources: [apkid/rules/apk/common.yara:28-68](), [apkid/rules/dex/common.yara:30-60]()

## Rule Structure

### Basic YARA Rule Format

Each YARA rule follows this general structure:

```
rule rule_name : tag1 tag2
{
  meta:
    description = "Description of what the rule detects"
    // Optional additional metadata

  strings:
    $string1 = "Text pattern"
    $string2 = { Hex pattern }

  condition:
    Logic that determines when the rule matches
}
```

### File Type Identification Rules

Each file type directory contains a `common.yara` file that defines basic identification rules. For example:

**APK Identification**:
```
rule is_apk : file_type
{
  meta:
    description = "APK"

  strings:
    $zip_head = "PK"
    $manifest = "AndroidManifest.xml"

  condition:
    $zip_head at 0 and $manifest and #manifest >= 2
}
```

**DEX Identification**:
```
rule is_dex : file_type
{
  meta:
    description = "DEX"

  strings:
    $dex = { 64 65 78 0A 30 33 ?? 00 }
    $odex = { 64 65 79 0A 30 33 ?? 00 }

  condition:
    $dex at 0 or
    $odex at 0
}
```

Sources: [apkid/rules/apk/common.yara:28-39](), [apkid/rules/dex/common.yara:30-42]()

## Rule Tags

APKiD uses tags to categorize rules, which helps organize scanning results. The following table lists common tags:

| Tag           | Description                                          |
|---------------|------------------------------------------------------|
| `file_type`   | Identifies the type of file                          |
| `packer`      | Identifies application packing technology            |
| `protector`   | Identifies application protection technology         |
| `obfuscator`  | Identifies code obfuscation techniques               |
| `compiler`    | Identifies compilation tools (primarily for DEX)     |
| `anti_vm`     | Identifies anti-virtual machine techniques           |
| `abnormal`    | Identifies abnormal file characteristics             |
| `internal`    | Used for internal rules, not reported in results     |
| `yara_issue`  | Identifies issues with YARA processing               |

During rule compilation, the system counts and displays tags, providing insights into the distribution of rule types.

Sources: [prep-release.py:54-67]()

## Rules Manager

The `RulesManager` class in `apkid/rules.py` is responsible for loading, compiling, and saving YARA rules.

### RulesManager Operations

```mermaid
graph TD
    RulesManager["RulesManager Class\n(apkid/rules.py)"] --> Load["load()\n(line 45-47)"]
    RulesManager --> Compile["compile()\n(line 59-62)"]
    RulesManager --> Save["save()\n(line 64-67)"]
    RulesManager --> Hash["hash property\n(line 69-77)"]
    
    Compile --> CollectFiles["_collect_yara_files()\n(line 49-57)"]
    CollectFiles --> CompileRules["yara.compile(filepaths=yara_files)"]
    
    Load --> LoadRules["yara.load(self.rules_path)"]
    
    Save --> SaveRules["rules.save(self.rules_path)"]
    Save --> CountRules["Count rules by identifier"]
    
    Hash --> CalculateHash["Calculate SHA-256 of rule files"]
```

Sources: [apkid/rules.py:35-77]()

### Key Methods and Properties

| Method/Property | Description                                                                 |
|-----------------|-----------------------------------------------------------------------------|
| `__init__()`    | Initializes the manager, setting the rules directory and path              |
| `load()`        | Loads compiled rules from the `rules.yarc` file                            |
| `compile()`     | Collects and compiles all YARA rule files into a single rule set           |
| `save()`        | Saves compiled rules to the `rules.yarc` file and returns the rule count    |
| `hash`          | Calculates a SHA-256 hash of all rule files to track changes               |

## Rule Compilation Process

The rule compilation process is handled by the `prep-release.py` script, which prepares rules for distribution.

```mermaid
flowchart TD
    Start["prep-release.py\nmain function (line 46-76)"] --> CreateManager["Create RulesManager\n(line 48)"]
    CreateManager --> CompileRules["Compile Rules\n(line 49)"]
    CompileRules --> SaveRules["Save Rules\n(line 50)"]
    SaveRules --> CalculateHash["Calculate Rules Hash\n(line 52)"]
    CalculateHash --> CollectStats["Collect Tag Statistics\n(line 54-59)"]
    CollectStats --> DisplayStats["Display Tag Counts\n(line 61-67)"]
```

Sources: [prep-release.py:46-76]()

The compilation process follows these steps:

1. Create a `RulesManager` instance
2. Compile all YARA rules using `compile()`
3. Save the compiled rules using `save()`
4. Calculate and display a hash of the rules
5. Collect statistics on rule tags
6. Display tag counts

Sample output from the compilation process:

```
[*] Compiling Yara files
[*] Saved 321 rules to apkid/rules/rules.yarc
[*] Rules hash: a1b2c3d4e5f6...
[*] Rule tag counts:
 |-> abnormal: 15
 |-> anti_vm: 8
 |-> compiler: 42
 |-> file_type: 5
 |-> internal: 19
 |-> obfuscator: 87
 |-> packer: 103
 |-> protector: 38
 |-> yara_issue: 4
[*] Finished preparing APKiD for release.
```

## Rule Application During Scanning

During the scanning process, APKiD applies YARA rules based on the file type.

```mermaid
flowchart TD
    Start["Scanner.scan()"] --> FileType{"Identify File Type"}
    FileType -->|"is_apk (common.yara)"| ExtractContents["Extract APK Contents"]
    FileType -->|"is_dex (common.yara)"| ApplyDEXRules["Apply DEX Rules"]
    FileType -->|"is_elf (common.yara)"| ApplyELFRules["Apply ELF Rules"]
    FileType -->|"is_dll (common.yara)"| ApplyDLLRules["Apply DLL Rules"]
    FileType -->|"Other"| ApplyOtherRules["Apply Other Rules"]
    
    ExtractContents --> ScanContents["Scan Each Extracted File"]
    ScanContents --> FileType
    
    ApplyDEXRules --> CollectMatches["Collect Rule Matches\n(rule.meta.description)"]
    ApplyELFRules --> CollectMatches
    ApplyDLLRules --> CollectMatches
    ApplyOtherRules --> CollectMatches
    
    CollectMatches --> FormatResults["Format Results\n(OutputFormatter)"]
```

Sources: [apkid/rules/apk/common.yara:28-68](), [apkid/rules/dex/common.yara:30-60]()

The scanning process follows these general steps:

1. Identify the file type using `file_type` rules
2. For APK files, extract contents and scan each file recursively
3. Apply appropriate rules based on the file type
4. Collect rule matches, using the rule's description for reporting
5. Format and output the results

## Rule Types Reference

APKiD includes various types of rules for different file formats, each documented in detail in its respective wiki page:

| Rule Type    | Description                                                                                | Wiki Page         |
|--------------|--------------------------------------------------------------------------------------------|-------------------|
| APK Rules    | Rules for APK files, detecting packers, protectors, and obfuscators                        | [APK Rules](#3.1) |
| DEX Rules    | Rules for DEX files, detecting packers, protectors, obfuscators, compilers, and abnormalities | [DEX Rules](#3.2) |
| ELF Rules    | Rules for ELF libraries, detecting packers, protectors, obfuscators, and anti-VM techniques | [ELF Rules](#3.3) |
| Other Rules  | Rules for DLL and resource files                                                           | [Other Rules](#3.4) |

Sources: [apkid/rules/apk](), [apkid/rules/dex](), [apkid/rules/elf](), [apkid/rules/dll](), [apkid/rules/resources]()

---

# Page: APK Rules

# APK Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkid/rules/apk/packers.yara](apkid/rules/apk/packers.yara)

</details>



## Purpose and Scope

This document details the YARA rules used by APKiD to detect packers, protectors, and obfuscators at the Android Package (APK) level. These rules specifically target characteristics found in the APK structure, rather than in DEX bytecode or ELF binaries. For information on rules that target DEX files, see [DEX Rules](#3.2), and for rules targeting native libraries, see [ELF Rules](#3.3).

The APK rules system forms a critical component of APKiD's detection capabilities, focusing on identifying protection mechanisms applied to entire Android applications.

## Rule Structure and Organization

APK rules are organized in a hierarchical structure within the codebase, primarily focusing on packers that operate at the APK level.

```mermaid
flowchart TD
    APK_Rules["APK Rules"]
    APK_Rules --> Packers["Packers\n(apkid/rules/apk/packers.yara)"]
    APK_Rules --> Protectors["Protectors"]
    APK_Rules --> Obfuscators["Obfuscators"]
    
    Packers --> Commercial["Commercial Packers\n(DexProtector, AppGuard, etc.)"]
    Packers --> OpenSource["Open Source Packers"]
    Packers --> RegionalSpecific["Region-Specific\n(Jiagu, Ijiami, etc.)"]
    
    subgraph "Detection Methods"
        Assets["Asset Files\n(encrypted DEX, configs)"]
        NativeLibs["Native Libraries\n(decryption engines)"]
        FilePatterns["File Patterns\n(specific naming conventions)"]
    end
    
    Packers --> Detection["Detection Techniques"]
    Detection --> Assets
    Detection --> NativeLibs
    Detection --> FilePatterns
```

Sources: [apkid/rules/apk/packers.yara:27-1142]()

## YARA Rule Components

Each APK rule follows a standard YARA structure with specific adaptations for Android package analysis:

```mermaid
flowchart LR
    Rule["YARA Rule Definition"]
    Rule --> RuleName["Rule Name\nwith Category"]
    Rule --> Meta["Metadata\n(description, URLs, samples)"]
    Rule --> Strings["String Patterns\n(asset paths, lib names)"]
    Rule --> Conditions["Conditions\n(matching logic)"]
    
    RuleName --> Example1["Example: 'appguard : packer'"]
    
    Meta --> Description["Description\n(packer name)"]
    Meta --> URL["URL\n(vendor website)"]
    Meta --> Sample["Sample Hash\n(reference sample)"]
    Meta --> Author["Author"]
    
    Strings --> AssetPaths["Asset Path Patterns\ne.g. 'assets/appguard/'"]
    Strings --> LibNames["Library Names\ne.g. 'libdexjni.so'"]
    Strings --> EncryptedFiles["Encrypted File Patterns\ne.g. 'classes.sox'"]
    
    Conditions --> IsAPK["is_apk check"]
    Conditions --> StringMatches["String matching logic"]
    Conditions --> Exclusions["Exclusion conditions\n(not other_rule)"]
```

Sources: [apkid/rules/apk/packers.yara:30-75]()

## Common Detection Patterns

The APK rules primarily look for these indicators:

1. **Custom asset files**: Encrypted DEX, configuration files, or custom resources
2. **Native libraries**: Libraries used for decryption or protection
3. **File naming patterns**: Specific naming conventions used by packers
4. **File hierarchy**: Specific directory structures created by packaging tools

### Example Rule Structure

A typical APK rule follows this pattern:

```
rule example_packer : packer
{
  meta:
    description = "Example Packer"
    url         = "https://example.com/"
    sample      = "hash_of_sample_apk_file"
    
  strings:
    $lib = "lib/armeabi/libexample.so"
    $asset = "assets/encrypted_dex.bin"
    
  condition:
    is_apk and all of them
}
```

Sources: [apkid/rules/apk/packers.yara:30-42](), [apkid/rules/apk/packers.yara:120-132]()

## Major Packer Categories

APKiD detects various commercial and open-source packers. The table below shows the main categories with example detection patterns:

| Packer Name | Type | Detection Indicators | Reference |
|-------------|------|----------------------|-----------|
| AppGuard | Commercial | assets/appguard/, assets/classes.sox | [Lines 30-116]() |
| DxShield | Commercial | libdxbase.so, assets/DXINFO.XML | [Lines 120-132]() |
| SecNeo | Commercial | libDexHelper.so, assets/classes0.jar | [Lines 134-185]() | 
| DexProtector | Commercial | assets/dp.arm.so.dat, assets/classes.dex.dat | [Lines 187-310]() |
| APKProtect | Commercial | apkprotect.com/key.dat, libAPKProtect.so | [Lines 346-420]() |
| Bangcle | Commercial | libsecexe.so, bangcleclasses.jar | [Lines 422-453]() |
| Jiagu | Commercial (Qihoo 360) | libjiagu.so, libjiagu_art.so | [Lines 482-513]() |
| Tencent | Commercial | libshell.so, /mix.dex | [Lines 585-656]() |
| Ijiami | Commercial | assets/ijiami.dat, ijiami.ajm | [Lines 676-688]() |
| Baidu | Commercial | libbaiduprotect.so, baiduprotect1.jar | [Lines 742-753]() |

Sources: [apkid/rules/apk/packers.yara:30-1142]()

## Regional Distribution of Packers

Different packers are popular in specific regions:

```mermaid
flowchart TD
    APK_Packers["APK Packers"]
    
    APK_Packers --> China["China-Based"]
    APK_Packers --> Korea["Korea-Based"]
    APK_Packers --> Global["Global"]
    
    China --> Jiagu["Jiagu\n(Qihoo 360)"]
    China --> Bangcle["Bangcle"]
    China --> Ijiami["Ijiami"]
    China --> Baidu["Baidu"]
    China --> Tencent["Tencent/Legu"]
    China --> Qdbh["qdbh"]
    
    Korea --> DxShield["DxShield"]
    Korea --> AppGuard["AppGuard"]
    
    Global --> DexProtector["DexProtector"]
    Global --> AppSealing["AppSealing"]
    Global --> Kony["Kony"]
    Global --> Approov["Approov"]
```

Sources: [apkid/rules/apk/packers.yara:482-496](), [apkid/rules/apk/packers.yara:585-675](), [apkid/rules/apk/packers.yara:676-688](), [apkid/rules/apk/packers.yara:742-753]()

## Rule Implementation Details

Many rules follow a pattern of detection based on the presence of specific libraries and asset files. Some examples include:

### Common Detection Techniques

1. **Direct string matching**: Looking for specific filenames or paths
   ```
   $stub = "assets/appguard/"
   $encrypted_dex = "assets/classes.sox"
   ```

2. **Regular expression matching**: Detecting patterns in filenames
   ```
   $encrptlib = /lib\/(arm.*|x86.*)\/libshell\-superv(.*)\.\d{4}\.so/
   ```

3. **Multiple variants**: Using private rules and multi-rule detection
   ```
   private rule secneo_base {...}
   rule secneo_a : packer { condition: secneo_base and not secneo_b and not secneo_c }
   ```

4. **Counting matches**: Ensuring a minimum number of patterns match
   ```
   condition: is_apk and #a1 > 3
   ```

Sources: [apkid/rules/apk/packers.yara:36-42](), [apkid/rules/apk/packers.yara:627](), [apkid/rules/apk/packers.yara:134-185](), [apkid/rules/apk/packers.yara:900]()

## Relationship to Scanner

APK rules are loaded by the APKiD scanner and applied to the APK file before extracting and analyzing its contents:

```mermaid
flowchart TD
    Start["Start Scan"] --> InputCheck["Check Input Type"]
    InputCheck --> APKFile["APK File Detected"]
    APKFile --> ApplyAPKRules["Apply APK Rules\n(from apkid/rules/apk/)"]
    ApplyAPKRules --> MatchFound{"APK Rule\nMatch Found?"}
    
    MatchFound -->|"Yes"| RecordAPKResult["Record APK-level Result"]
    MatchFound -->|"No"| ContinueAnalysis["Continue Analysis"]
    RecordAPKResult --> ContinueAnalysis
    
    ContinueAnalysis --> ExtractContents["Extract APK Contents"]
    ExtractContents --> ProcessDEX["Process DEX Files\n(Apply DEX Rules)"]
    ExtractContents --> ProcessELF["Process ELF Libraries\n(Apply ELF Rules)"]
    
    ProcessDEX --> CombineResults["Combine Results"]
    ProcessELF --> CombineResults
    CombineResults --> OutputFindings["Output Findings"]
```

Sources: The diagram is derived from the overall system architecture and scanner workflow diagrams provided.

## Typical Signs of Packed APKs

The following indicators commonly suggest an APK has been processed by a packer:

1. **Encrypted DEX files** - Often stored in the assets directory with non-standard extensions
2. **Custom decryption libraries** - Native libraries with names like `libshell.so`, `libdexhelper.so`
3. **Minimal code in main DEX** - Main DEX contains only the unpacking stub
4. **Custom asset files** - Configuration files or encrypted resources
5. **Modified manifest** - Added permissions or modified application entry points

Sources: [apkid/rules/apk/packers.yara:37-39](), [apkid/rules/apk/packers.yara:137-139](), [apkid/rules/apk/packers.yara:197-206]()

---

# Page: DEX Rules

# DEX Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkid/rules/dex/abnormal.yara](apkid/rules/dex/abnormal.yara)
- [apkid/rules/dex/compilers.yara](apkid/rules/dex/compilers.yara)
- [apkid/rules/dex/obfuscators.yara](apkid/rules/dex/obfuscators.yara)
- [apkid/rules/dex/packers.yara](apkid/rules/dex/packers.yara)

</details>



## Purpose and Scope

DEX Rules are a core component of APKiD's detection system, specifically designed to identify characteristics, modifications, and manipulations of DEX (Dalvik Executable) files in Android applications. These rules target various aspects of DEX files including obfuscation techniques, packers, compiler signatures, and abnormal structures that may indicate tampering or malicious behavior.

This document covers the DEX rule categories, their organization, detection methods, and implementation details. For information about other rule types, see [APK Rules](#3.1), [ELF Rules](#3.3), or [Other Rules](#3.4).

## Rule Categories and Organization

APKiD's DEX rules are organized into four main categories, each focusing on specific aspects of DEX files:

```mermaid
flowchart TD
    DEXRules["DEX Rules"] --> Obfuscators["Obfuscators"]
    DEXRules --> Packers["Packers"]
    DEXRules --> Compilers["Compilers"]
    DEXRules --> Abnormal["Abnormal Patterns"]
    
    Obfuscators --> ObfTools["Commercial Tools"]
    ObfTools --> |"Protect identifiers,\nlogic, strings"| DexGuard["DexGuard"]
    ObfTools --> |"Control flow\nobfuscation"| Arxan["Arxan"]
    ObfTools --> |"Method/field\nhiding"| Allatori["Allatori"]
    ObfTools --> |"String\nencryption"| AAMO["AAMO"]
    
    Packers --> |"Runtime\nunpacking"| APKGuard["APKGuard"]
    Packers --> |"Custom\nclassloaders"| Medusah["Medusah"]
    Packers --> |"Encrypted\ndex loading"| CryptoShell["CryptoShell"]
    
    Compilers --> |"Android\ncompilers"| CompTools["Compiler Tools"]
    CompTools --> Jack["Jack"]
    CompTools --> DX["DX"]
    CompTools --> R8["R8"]
    CompTools --> Dexlib["Dexlib"]
    
    Abnormal --> |"Header\nmanipulation"| HeaderIssues["Header Issues"]
    Abnormal --> |"Anti-analysis\ntechniques"| AntiDisasm["Anti-Disassembly"]
    Abnormal --> |"Hidden\ncontent"| DataInjection["Data Injection"]
```

Sources: [apkid/rules/dex/obfuscators.yara](), [apkid/rules/dex/packers.yara](), [apkid/rules/dex/compilers.yara](), [apkid/rules/dex/abnormal.yara]()

## Rule Implementation Architecture

The DEX rules are implemented using YARA, a pattern matching tool designed for malware identification. Each rule category has specific characteristics:

```mermaid
classDiagram
    class "DEX Rule" {
        +meta: description, sample
        +strings: byte_patterns, text_patterns
        +condition: logical_expression
    }
    
    class "Obfuscator Rule" {
        +identifies code obfuscation
        +detects string encryption
        +finds identifier mangling
    }
    
    class "Packer Rule" {
        +detects runtime unpacking
        +identifies custom classloaders
        +finds encrypted DEX loading
    }
    
    class "Compiler Rule" {
        +identifies compiler signatures
        +detects compilation artifacts
        +analyzes DEX structure ordering
    }
    
    class "Abnormal Rule" {
        +detects header manipulation
        +identifies anti-disassembly tricks
        +finds data injection techniques
    }
    
    "DEX Rule" <|-- "Obfuscator Rule"
    "DEX Rule" <|-- "Packer Rule"
    "DEX Rule" <|-- "Compiler Rule" 
    "DEX Rule" <|-- "Abnormal Rule"
```

Sources: [apkid/rules/dex/obfuscators.yara](), [apkid/rules/dex/packers.yara](), [apkid/rules/dex/compilers.yara](), [apkid/rules/dex/abnormal.yara]()

## Obfuscator Rules

Obfuscator rules detect code obfuscation techniques applied to DEX files. These techniques aim to make reverse engineering more difficult by transforming code, renaming identifiers, or encrypting strings.

### Common Obfuscation Techniques Detected

| Technique | Description | Implementation Example |
|-----------|-------------|------------------------|
| Identifier Obfuscation | Renaming classes, methods, and fields to meaningless or Unicode characters | Short Unicode method/field names detection [obfuscators.yara:31-48]() |
| String Encryption | Encrypting string literals in the code | AAMO string encryption detection [obfuscators.yara:386-398]() |
| Control Flow Obfuscation | Adding junk code, shuffling instructions | Arxan obfuscation detection [obfuscators.yara:297-315]() |
| Code Injection | Adding additional code for protection | DexGuard detection [obfuscators.yara:59-88]() |

### Major Obfuscators Detected

1. **DexGuard**: Commercial Android application protection tool
   - Detects multiple variants (a, b, c, d)
   - Identifies string encryption and class obfuscation
   - Example rule: [obfuscators.yara:51-89]()

2. **Arxan**: Commercial application protection solution
   - Identifies obfuscated package/class names pattern
   - Detects custom deobfuscation methods
   - Example rule: [obfuscators.yara:228-256]()

3. **AAMO**: Android App Morphing Obfuscator
   - Recognizes characteristic string encryption patterns
   - Example rule: [obfuscators.yara:353-406]()

4. **Allatori**: Java/Android application obfuscator
   - Identifies demo version markers
   - Example rule: [obfuscators.yara:336-350]()

### Obfuscator Detection Techniques

Obfuscator detection uses multiple approaches:

1. **Package name patterns**: Identifying specific package names associated with obfuscation tools
2. **Bytecode pattern matching**: Finding characteristic instruction sequences
3. **String identification**: Locating tool-specific strings
4. **Identifier analysis**: Detecting unusually formatted method or field names

```mermaid
flowchart LR
    subgraph "DEX File"
        StringPool["String Pool"]
        Bytecode["Bytecode"]
        ClassNames["Class Names"]
        MethodNames["Method Names"]
    end
    
    subgraph "Obfuscator Detection"
        PatternMatch["Pattern Matching"]
        StructureAnalysis["Structure Analysis"]
        StringAnalysis["String Analysis"]
        BytecodeSignature["Bytecode Signatures"]
    end
    
    StringPool --> StringAnalysis
    Bytecode --> BytecodeSignature
    ClassNames --> PatternMatch
    MethodNames --> StructureAnalysis
    
    PatternMatch --> Result["Detection Result"]
    StructureAnalysis --> Result
    StringAnalysis --> Result
    BytecodeSignature --> Result
```

Sources: [apkid/rules/dex/obfuscators.yara]()

## Packer Rules

Packer rules identify application packing techniques that modify how DEX files are loaded or executed. Packers typically encrypt or compress the original DEX file and include a mechanism to load it at runtime.

### Common Packing Techniques Detected

| Technique | Description | Implementation Example |
|-----------|-------------|------------------------|
| DEX Encryption | Encrypting original DEX files | CryptoShell detection [packers.yara:151-226]() |
| Custom ClassLoader | Using custom ClassLoader to load DEX dynamically | APKGuard detection [packers.yara:75-149]() |
| DEX Wrapping | Embedding DEX inside another DEX | PangXie detection [packers.yara:30-47]() |
| MultiDEX Manipulation | Manipulating Android's MultiDEX support | Custom MultiDex detection [packers.yara:515-564]() |

### Major Packers Detected

1. **APKGuard**: Commercial protection system
   - Identifies base context manipulation
   - Detects dynamic loading patterns
   - Example rule: [packers.yara:75-149]()

2. **Medusah/AppSolid**: Application protection service
   - Recognizes specific loader classes
   - Example rule: [packers.yara:49-73]()

3. **CryptoShell**: Application encryption tool
   - Similar pattern to APKGuard but with unique signatures
   - Example rule: [packers.yara:151-226]()

4. **Tencent Protect**: Mobile protection service
   - Identifies through native library references and class patterns
   - Example rule: [packers.yara:338-364]()

### Packer Detection Techniques

Packer detection primarily focuses on:

1. **Base context manipulation**: Identifying code that modifies application context
2. **Dynamic loading patterns**: Finding custom class loading mechanisms
3. **Native library references**: Detecting references to packer-specific native libraries
4. **Custom application classes**: Identifying wrapper application classes

```mermaid
sequenceDiagram
    participant "Android System" as System
    participant "Packed Application" as App
    participant "Packer Stub" as Stub
    participant "Original DEX" as Dex
    
    System->>App: Launch application
    App->>Stub: Initialize packer code
    Stub->>Stub: Extract/decrypt original DEX
    Stub->>Dex: Load via custom ClassLoader
    Dex->>App: Execute original code
    
    Note over Stub,Dex: APKiD detects patterns in this process
```

Sources: [apkid/rules/dex/packers.yara]()

## Compiler Rules

Compiler rules identify which compiler was used to generate the DEX file. Different compilers produce different structural patterns in DEX files, which can be used for identification.

### Compiler Detection Techniques

Compiler detection primarily relies on two approaches:

1. **Map Type Order Analysis**: Different compilers order internal DEX structures differently
   - Example: DX compiler has specific map order [compilers.yara:95-127]()
   - Example: R8 compiler has different map order [compilers.yara:144-174]()

2. **Emitter String Detection**: Some compilers include identifying strings
   - Example: Jack compiler version detection [compilers.yara:205-255]()

3. **Anonymous Method Pattern Recognition**: Compilers generate different patterns for anonymous methods
   - Example: Jack anonymous method patterns [compilers.yara:257-269]()
   - Example: Javac anonymous method patterns [compilers.yara:285-298]()

### Major Compilers Detected

| Compiler | Description | Detection Method | Example Rule |
|----------|-------------|------------------|--------------|
| Jack | Android Jack compiler (various versions) | Emitter string, anonymous methods | [compilers.yara:205-255]() |
| DX | Android DX compiler | Map type order analysis | [compilers.yara:347-359]() |
| R8 | Android R8 compiler | Marker strings, map type order | [compilers.yara:375-398]() |
| Dexlib | Used by tools like Apktool | String pool analysis, map order | [compilers.yara:314-345]() |

```mermaid
flowchart TD
    DEX["DEX File"] --> MapList["Map List Structure"]
    DEX --> StringPool["String Pool"]
    DEX --> Methods["Method Patterns"]
    
    MapList --> OrderAnalysis["Order Analysis"]
    OrderAnalysis --> DX["DX Compiler"]
    OrderAnalysis --> R8["R8 Compiler"]
    
    StringPool --> EmitterString["Emitter String Check"]
    EmitterString --> Jack["Jack Compiler"]
    
    Methods --> MethodPatterns["Method Pattern Analysis"]
    MethodPatterns --> JackAnon["Jack Anonymous Methods"]
    MethodPatterns --> JavacAnon["Javac Anonymous Methods"]
    
    DX --> CompilerID["Compiler Identification"]
    R8 --> CompilerID
    Jack --> CompilerID
    JackAnon --> CompilerID
    JavacAnon --> CompilerID
```

Sources: [apkid/rules/dex/compilers.yara]()

## Abnormal Rules

Abnormal rules detect unusual or suspicious modifications to DEX files that might indicate tampering or anti-analysis techniques.

### Types of Abnormal Patterns

| Pattern Type | Description | Security Implication | Example Rule |
|--------------|-------------|----------------------|--------------|
| Header Modification | Non-standard DEX header size | Possible data hiding | [abnormal.yara:36-48]() |
| Link Manipulation | Non-zero link size/offset | Anti-disassembly technique | [abnormal.yara:50-68]() |
| Endian Tag Modification | Non-standard endianness | Possible evasion technique | [abnormal.yara:70-78]() |
| Data Injection | Extra data after map section | Potential dropper behavior | [abnormal.yara:80-87]() |
| Illegal Class Names | Using system-reserved names | Anti-disassembly technique | [abnormal.yara:89-104]() |

### Abnormal Pattern Detection

The detection of abnormal patterns focuses primarily on structural analysis of the DEX file:

1. **Header Analysis**: Checking for non-standard header values
2. **Link Field Inspection**: Examining link size and offset values
3. **File Structure Verification**: Ensuring file follows proper DEX format
4. **Class Name Validation**: Checking for illegal class names that might disrupt analysis tools

```mermaid
flowchart TD
    DEX["DEX File"] --> HeaderCheck["Header Checks"]
    DEX --> StructureCheck["Structure Checks"]
    DEX --> NameCheck["Name Checks"]
    
    HeaderCheck --> HeaderSize["Non-standard Header Size"]
    HeaderCheck --> EndianTag["Incorrect Endian Tag"]
    HeaderCheck --> LinkFields["Non-zero Link Fields"]
    
    StructureCheck --> MapSize["Map Size Issues"]
    StructureCheck --> DataAfterMap["Data After Map"]
    
    NameCheck --> IllegalNames["Illegal Class Names"]
    
    HeaderSize --> AbnormalDetection["Abnormal Pattern Detection"]
    EndianTag --> AbnormalDetection
    LinkFields --> AbnormalDetection
    MapSize --> AbnormalDetection
    DataAfterMap --> AbnormalDetection
    IllegalNames --> AbnormalDetection
```

Sources: [apkid/rules/dex/abnormal.yara]()

## DEX Rule Integration in APKiD

The DEX rules are integrated into APKiD's scanning system through the following workflow:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "APKiD CLI"
    participant Scanner as "Scanner"
    participant DexRules as "DEX Rules"
    participant DexFile as "DEX File"
    participant Results as "Results"
    
    User->>CLI: Invoke scan
    CLI->>Scanner: Request scan
    Scanner->>DexFile: Extract DEX from APK
    Scanner->>DexRules: Load rules
    DexRules-->>Scanner: Compiled rules
    
    loop For each DEX file
        Scanner->>DexFile: Apply YARA rules
        DexFile-->>Scanner: Match results
    end
    
    Scanner->>Results: Format results
    Results-->>CLI: Formatted output
    CLI-->>User: Display findings
```

Sources: [apkid/rules/dex/obfuscators.yara](), [apkid/rules/dex/packers.yara](), [apkid/rules/dex/compilers.yara](), [apkid/rules/dex/abnormal.yara]()

## Rule Writing Techniques

DEX rules in APKiD use several common YARA techniques for effective detection:

### Common Techniques

1. **Bytecode Pattern Matching**: Identifying specific bytecode sequences
   - Example: DexGuard opcodes pattern [obfuscators.yara:59-78]()

2. **String Identifier Recognition**: Finding tool-specific strings
   - Example: Medusah wrapper string [packers.yara:56]()

3. **Structural Analysis**: Examining DEX file structure
   - Example: Checking map type order [compilers.yara:47-54]()

4. **Private Helper Rules**: Creating internal rules for common checks
   - Example: Unsorted string pool detection [compilers.yara:31-45]()

### Rule Structure Example

A typical DEX rule follows this structure:

```
rule example_rule : category
{
  meta:
    description = "Description of what this rule detects"
    sample      = "Example file hash for reference"
    author      = "Rule author"

  strings:
    $pattern1 = { 00 0A 6C 69 62 73 68 65 6C 6C 61 2E 73 6F 00 }
    $pattern2 = "com.example.obfuscator"

  condition:
    is_dex and
    any of them
}
```

### Combining Multiple Detection Methods

For more reliable detection, rules often combine multiple techniques:

```mermaid
flowchart LR
    Rule["Rule Definition"] --> Meta["Meta Information"]
    Rule --> Strings["String Patterns"]
    Rule --> Conditions["Logical Conditions"]
    
    Strings --> BytePatterns["Byte Patterns"]
    Strings --> TextStrings["Text Strings"]
    
    Conditions --> BasicCheck["is_dex check"]
    Conditions --> StructuralCheck["Structural Analysis"]
    Conditions --> PatternMatching["Pattern Matching"]
    Conditions --> Exceptions["Exclusion of False Positives"]
    
    BasicCheck --> FinalCondition["Final Detection Logic"]
    StructuralCheck --> FinalCondition
    PatternMatching --> FinalCondition
    Exceptions --> FinalCondition
```

Sources: [apkid/rules/dex/obfuscators.yara](), [apkid/rules/dex/packers.yara](), [apkid/rules/dex/compilers.yara](), [apkid/rules/dex/abnormal.yara]()

## Conclusion

DEX Rules form a critical component of APKiD's detection system, enabling the identification of various modifications to Android application DEX files. The four main rule categories—obfuscators, packers, compilers, and abnormal patterns—provide comprehensive coverage for detecting both legitimate application protection techniques and potential malicious modifications.

The rule system is built on YARA's pattern matching capabilities, enhanced with DEX-specific structural analysis to provide accurate detection of various tools and techniques. The rules are constantly updated to keep pace with evolving Android application protection and obfuscation methods.

---

# Page: ELF Rules

# ELF Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkid/rules/apk/obfuscators.yara](apkid/rules/apk/obfuscators.yara)
- [apkid/rules/apk/protectors.yara](apkid/rules/apk/protectors.yara)
- [apkid/rules/dex/protectors.yara](apkid/rules/dex/protectors.yara)
- [apkid/rules/elf/common.yara](apkid/rules/elf/common.yara)
- [apkid/rules/elf/obfuscators.yara](apkid/rules/elf/obfuscators.yara)
- [apkid/rules/elf/packers.yara](apkid/rules/elf/packers.yara)
- [apkid/rules/elf/protectors.yara](apkid/rules/elf/protectors.yara)

</details>



This page documents the YARA rules used by APKiD for detecting packers, protectors, obfuscators, and anti-VM techniques in ELF (Executable and Linkable Format) files found in Android applications. ELF files are primarily encountered as native libraries (.so files) bundled within APKs.

## Overview

APKiD's ELF detection rules are organized into three main categories:

```mermaid
graph TD
    ELF["ELF Rules"] --> Packers["Packers"]
    ELF --> Protectors["Protectors"]
    ELF --> Obfuscators["Obfuscators"]
    ELF --> AntiVM["Anti-VM Techniques"]
    
    Packers --> UPX["UPX Variants"]
    Packers --> CustomPack["Custom Packers"]
    
    Protectors --> WhiteCryption["WhiteCryption"]
    Protectors --> Appdome["Appdome"]
    Protectors --> Others["Other Protectors"]
    
    Obfuscators --> OLLVM["Obfuscator-LLVM"]
    Obfuscators --> OtherObf["Other Obfuscators"]
    
    classDef default stroke-width:1px;
```

Sources: [apkid/rules/elf/obfuscators.yara](), [apkid/rules/elf/packers.yara](), [apkid/rules/elf/protectors.yara]()

## Rule Structure

Each YARA rule in the ELF module follows a consistent structure with several key components:

```mermaid
graph TD
    Rule["YARA Rule"] --> Meta["Metadata Section"]
    Rule --> Strings["Strings Section"]
    Rule --> Condition["Condition Section"]
    
    Meta --> Description["Description"]
    Meta --> URL["URL"]
    Meta --> Sample["Sample Hash"]
    Meta --> Author["Author"]
    
    Strings --> HexPatterns["Hex Patterns"]
    Strings --> TextPatterns["Text Patterns"]
    Strings --> RegexPatterns["Regex Patterns"]
    
    Condition --> ElfCheck["ELF File Check"]
    Condition --> StringMatches["String Matches"]
    Condition --> StructureChecks["ELF Structure Checks"]
    Condition --> NegativeChecks["Negative Checks"]
    
    classDef default stroke-width:1px;
```

Sources: [apkid/rules/elf/common.yara](), [apkid/rules/elf/obfuscators.yara:32-64](), [apkid/rules/elf/packers.yara:32-62]()

### Common ELF Rule Components

Every ELF rule typically contains:

1. **Rule Header** - Defines the rule name and category (e.g., `rule upx_elf32_arm_stub : packer`)
2. **Metadata** - Information about the rule including description, URL references, sample hashes, and author
3. **String Definitions** - Patterns to match, which may include:
   - Hex strings (e.g., `$UPX_STUB = { 1E 20 A0 E3 14 10 8F E2... }`)
   - Text strings (e.g., `$copyright = "UPX 3.94 Copyright"`)
   - Regular expressions (e.g., `/\.datadiv_decode[\d]{18,20}/`)
4. **Condition** - Logical expression that determines when the rule matches, often including:
   - ELF file type verification (`is_elf`)
   - String matching conditions
   - ELF structure checks using the YARA ELF module
   - Negative conditions to exclude other rule matches

## Obfuscator Rules

The ELF obfuscator rules detect various code obfuscation techniques applied to native libraries.

### Obfuscator-LLVM (OLLVM) Detection

APKiD includes specialized rules for detecting multiple versions of the Obfuscator-LLVM toolchain, a popular framework for obfuscating native code.

| OLLVM Version | Description | Key Detection Features |
|---------------|-------------|------------------------|
| ollvm_v3_4    | Obfuscator-LLVM version 3.4 | Identifies "Obfuscator-clang version 3.4" string |
| ollvm_v3_5    | Obfuscator-LLVM version 3.5 | Identifies "Obfuscator- clang version 3.5.0" string |
| ollvm_v3_6_1  | Obfuscator-LLVM version 3.6.1 | Identifies "Obfuscator-LLVM clang version 3.6.1" string |
| ollvm_v4_0    | Obfuscator-LLVM version 4.0 | Identifies "Obfuscator-LLVM clang version 4.0.1" string |
| ollvm_v5_0_strenc | Obfuscator-LLVM v5.0 with string encryption | Identifies string encryption patterns and v5.0 strings |
| ollvm_v6_0 / ollvm_v6_0_strenc | Obfuscator-LLVM v6.0 with/without string encryption | Identifies v6.0 strings and optional encryption patterns |
| ollvm_v8 / ollvm_v8_strenc | Obfuscator-LLVM v8.x with/without string encryption | Identifies v8.0 strings from heroims fork |
| ollvm_v9 / ollvm_v9_strenc | Obfuscator-LLVM v9.x with/without string encryption | Identifies "based on Obfuscator-LLVM 9" string |
| ollvm_tll / ollvm_tll_a | Obfuscator-LLVM TLL variant | Identifies TLL GitHub repository references |
| ollvm_armariris | Armariris Obfuscator-LLVM | Identifies string encryption patterns with specific clang versions |
| ollvm_strenc | Generic OLLVM string encryption | Identifies string encryption without specific version markers |
| ollvm | Generic OLLVM detection | Fallback detection for unspecified versions |
| ollvm_lsposed | LSPosed variant of OLLVM | Identifies specific string decryption exports pattern |

Sources: [apkid/rules/elf/obfuscators.yara:32-434]()

### Other Obfuscators

Besides OLLVM variants, APKiD's ELF rules can detect several other obfuscation tools:

| Obfuscator | Description | Detection Method |
|------------|-------------|------------------|
| alipay | Alipay Obfuscator | Identifies "Alipay Obfuscator", "Alipay clang version" strings |
| byteguard_0_9_3 | ByteGuard 0.9.3 | Matches "ByteGuard 0.9.3" version string |
| byteguard_0_9_2 | ByteGuard 0.9.2 | Matches "Byteguard-0.9.2" version string |
| byteguard_unknown | ByteGuard (unknown version) | Generic ByteGuard string detection |
| firehash | Firehash | Detects ".firehash" segment and specific opcodes patterns |
| advobfuscator | ADVobfuscator | Identifies specific C++ mangled function names |
| arxan_arm32 | Arxan (ARM32) | Detects specific prolog breakage patterns in ARM32 binaries |
| arxan_arm64 | Arxan (ARM64) | Detects specific prolog breakage patterns in ARM64 binaries |
| dexguard_native | DexGuard | Identifies "Java_com_guardsquare_dexguard_runtime_detection_HookDetector" string |
| dexguard_native_a | DexGuard 9.x | Identifies "libdgrt.so" and related strings |
| dexguard_native_arm64 | DexGuard 9.x for ARM64 | Identifies specific ARM64 assembly patterns and JNI exports |
| snapprotect | SnapProtect | Detects "snap.protect version" strings |
| safeengine | Safeengine LLVM | Identifies "Safengine clang version" string |
| hikari | Hikari | Matches Hikari.git repository references |
| dexprotector | DexProtector | Identifies "DPLF" ELF header marker |
| dexprotector_a | DexProtector variant | Detects DPLF segments in load segments |
| dexprotector_alice | DexProtector (Alice) | Identifies Alice SDK references |
| androidrepublic | AndroidRepublic | Detects strings related to androidrepublic.org |
| androidrepublic_vip | AndroidRepublic VIP | Identifies "libandroidrepublic.so" string |
| ay | AY Obfuscator | Detects "ay::obfuscated_data" export patterns |
| octopus_codevo | Octopus SDK (Codevo) | Identifies "octopus_obf::obfuscated_data" export patterns |
| epona | Quarks AppShield (Epona) | Identifies specific whitebox crypto implementation patterns |

Sources: [apkid/rules/elf/obfuscators.yara:347-947]()

## Packer Rules

APKiD's ELF packer rules detect various packing techniques used to compress or hide native code.

### UPX Variants

The most common ELF packer detected is UPX (Ultimate Packer for eXecutables) with various versions and modifications:

| UPX Rule | Description | Detection Method |
|----------|-------------|------------------|
| upx_elf32_arm_stub | Generic UPX ARM stub | Detects UPX ARM decompression stub |
| upx_unmodified | Unmodified UPX | Identifies "UPX!" string at specific positions |
| upx_sharedlib_unmodifed | UPX for shared libraries | Detects UPX in ELF shared objects (.so files) |
| upx_elf_3_9x - upx_elf_3_0x | Specific UPX versions | Detects version-specific copyright strings |
| upx_elf_bangcle_secneo | Bangcle/SecNeo modified UPX | Identifies "SEC!" replacing "UPX!" |
| upx_elf_bangcle_secneo_newer | Newer Bangcle/SecNeo UPX | Detects special byte sequence replacing "UPX!" |
| upx_elf_ijiami | Ijiami modified UPX | Identifies "AJM!" replacing "UPX!" |
| upx_elf_joker | Joker modified UPX | Identifies "ZHSH" or "TIW°" replacing "UPX!" |
| upx_unknown_version_modified | Modified UPX (unknown version) | Detects modified UPX without specific signature |
| upx_compressed_apk | UPX packed ELF in APK | Identifies embedded UPX-packed ELFs in APKs |
| upx_unknown_version_unmodified | Unmodified UPX (unknown version) | Detects clean UPX without version markers |

Sources: [apkid/rules/elf/packers.yara:32-335]()

### Other Packers

Besides UPX variants, APKiD can detect other ELF packing tools:

| Packer | Description | Detection Method |
|--------|-------------|------------------|
| promon / promon_a | Promon Shield | Identifies special section names (.ncu, .ncc, .ncd) |
| appsealing_core_2_10_10 | AppSealing CORE 2.10.10 | Detects "APPSEALING-CORE-VERSION_2.10.10" string |
| appsuit_packer_a | AppSuit | Identifies "libAppSuit.so" and "libUnpacker.so" |
| tencent_elf | Mobile Tencent Protect | Detects specific sequence of library references |
| tencent_legu_VMP_elf | Tencent's Legu (VMP) | Identifies "libxgVipSecurity.so" string |
| tongfu_shield_elf | Tongfu shield | Detects "libegis.so" and related strings |
| crackproof / crackproof_a | CrackProof | Identifies specific syscall wrappers and assembly patterns |
| jiagu_native | Jiagu | Detects strings like "JIAGU_APP_NAME", "JIAGU_SO_BASE_NAME" |
| blackmod | BlackMod | Identifies "libbmt.so" and specific syscall patterns |
| _5play_ru | 5play.ru | Detects "libRMS.so" and specific syscall patterns |
| liapp_elf | LIAPP | Identifies "libliapp.so" string |
| eversafe_elf | Eversafe | Detects "libeversafe.so" string |
| aegis_elf | Aegis | Identifies "libaegis_e.so" and related strings |
| appguard_elf / appguard_elf_b | AppGuard | Detects strings related to AppGuard security |
| dxshield_elf | DxShield | Identifies "libdxbase.so" string |
| zimperium_zshield / zimperium_zshield_a | Zimperium zShield | Detects specific ARM64 syscall and code patterns |
| appguard_elf / appguard_elf_b | AppGuard | Detects strings related to AppGuard security |

Sources: [apkid/rules/elf/packers.yara:337-992]()

## Protector Rules

APKiD's ELF protector rules detect various protection techniques applied to native libraries.

| Protector | Description | Detection Method |
|-----------|-------------|------------------|
| whitecryption_elf / whitecryption_elf_a | WhiteCryption | Identifies "scpClassInit", "SCP_EmptyFunction", or specific initialization stubs |
| ahnlab_v3_engine | Ahnlab V3 Engine | Detects "engmgr_startRootCheck" string |
| appdome_elf / appdome_elf_a | Appdome | Identifies special section names and export symbols |
| metafortress | InsideSecure MetaFortress | Detects "MetaFortress" or "METAFORIC" strings |
| virbox_elf | Virbox | Identifies "Virbox Protector" string |
| vkey_elf | Vkey (V-OS App Protection) | Detects "libvosWrapperEx.so" and related protection strings |
| verimatrix_arm64 / verimatrix_arm64_a / verimatrix_arm64_b / verimatrix_arm64_c | InsideSecure Verimatrix | Identifies specific ARM64 assembly patterns and protection techniques |
| protectt | Protectt | Detects "libprotectt-native-lib.so" and related libraries |
| googleIntegrityProtection | Google Play Integrity | Identifies "libpairipcore.so" and related JNI exports |
| ahope_appshield | Ahope AppShield | Detects "libahope.so" pattern |
| appcamo | AppCamo | Identifies "appcamo" and "libalib.so" strings |
| appsealing | Appsealing | Detects "libcovault-appsec.so" and related strings |
| zimperium_zdefend | Zimperium (zDefend) | Identifies "libZDefend.so" and multiple "zimperium" strings |
| zimperium_z9 | Zimperium (z9) | Detects "libz9.so" and multiple "zimperium" strings |
| zimperium_zcloud | Zimperium (zcloud) | Identifies "libzcloud.so" and "zimperium" strings |
| msa_sdk | MSA SDK | Detects "libmsaoaidauth.so" or "libmsaoaidsec.so" |
| nhn_appguard | NHN AppGuard | Identifies AppGuard class patterns and related libraries |
| dxshield_elf | DxShield | Detects "libdxbase.so" string |
| easyprotector | EasyProtector | Identifies "libantitrace.so" and related anti-debugging strings |

Sources: [apkid/rules/elf/protectors.yara:30-645]()

## Anti-VM and Anti-Debug Techniques

Many of the protector and obfuscator rules also detect anti-VM (Virtual Machine) and anti-debugging techniques, which are designed to prevent analysis in emulated environments:

```mermaid
flowchart TD
    RootNode["Anti-Analysis Techniques"] --> AntiVM["Anti-VM Detection"]
    RootNode --> AntiDebug["Anti-Debugging"]
    RootNode --> IntegrityCheck["Code Integrity Checks"]
    
    AntiVM --> EmulatorProps["Emulator Properties\nDetection"]
    AntiVM --> QEMU["QEMU Detection"]
    AntiVM --> HypervisorCheck["Hypervisor Checks"]
    
    AntiDebug --> PtraceBlocks["Ptrace Anti-Attach"]
    AntiDebug --> SignalHandlers["Debug Signal Handlers"]
    AntiDebug --> TimingChecks["Timing Anomaly Detection"]
    
    IntegrityCheck --> Checksums["Code Checksumming"]
    IntegrityCheck --> MemoryGuards["Memory Modification\nProtection"]
    IntegrityCheck --> Encryption["Code Encryption"]
    
    classDef default stroke-width:1px;
```

Some specific anti-VM and anti-debug techniques identified by ELF rules include:

- Frida detection in DexGuard (string patterns searching for Frida in process maps)
- GDB detection mechanisms in various protectors
- Emulator detection threads in protection solutions like Vkey
- Root detection functionality in tools like Ahnlab V3 Engine
- Process scanning for debugger detection
- System call hooking detection

Sources: [apkid/rules/elf/protectors.yara:169-196](), [apkid/rules/elf/obfuscators.yara:571-618]()

## Rule Implementation Details

### Condition Logic

Rules often employ complex conditional logic to ensure accuracy and avoid false positives:

1. **Basic Verification**: Most rules begin with `is_elf` to verify the file type
2. **Positive Conditions**: Pattern matching for key indicators
3. **Negative Conditions**: Exclusions to avoid overlaps with other rules
4. **ELF Structure Analysis**: Using the YARA ELF module to examine headers, sections, and segments
5. **Version Differentiation**: Logic to distinguish between different versions of the same tool

Example of complex condition logic:

```
condition:
    elf.machine == elf.EM_AARCH64
    and $asm_sys_dsb_isb
    and $libname
    and #svc_0 >= 15
    and for any i in (0..elf.number_of_segments): (elf.segments[i].type == elf.PT_LOAD)
    and for any i in (0..elf.number_of_sections): (elf.sections[i].name matches /\.mfrt/)
```

Sources: [apkid/rules/elf/obfuscators.yara:279-286](), [apkid/rules/elf/protectors.yara:225-232]()

### Pattern Types

ELF rules use several types of patterns for detection:

1. **String Constants**: Identifying specific string markers (e.g., version identifiers, company names)
2. **Assembly Patterns**: Detecting specific machine code sequences that indicate obfuscation or protection
3. **File Structure Patterns**: Identifying modifications to the ELF format structure
4. **Symbol Patterns**: Detecting specific exported symbols or naming conventions
5. **Regular Expressions**: Using regex to match variable patterns like version numbers or generated code

Sources: [apkid/rules/elf/obfuscators.yara:40-45](), [apkid/rules/elf/packers.yara:37-39]()

## Integration with APKiD

The ELF rules work alongside APKiD's other rule modules to provide comprehensive detection:

```mermaid
graph TD
    Scanner["APKiD Scanner"] --> APK["APK Rules"]
    Scanner --> DEX["DEX Rules"]
    Scanner --> ELF["ELF Rules"]
    Scanner --> DLL["DLL Rules"]
    Scanner --> RES["Resource Rules"]
    
    ELF --> ELF_Analyze["ELF Analysis"]
    ELF_Analyze --> ElfParsing["Parse ELF Structure"]
    ELF_Analyze --> ApplyRules["Apply ELF Rules"]
    ELF_Analyze --> CollectResults["Collect Results"]
    
    ApplyRules --> Obfuscators["Obfuscator Rules"]
    ApplyRules --> Packers["Packer Rules"]
    ApplyRules --> Protectors["Protector Rules"]
    
    CollectResults --> FormattedOutput["Formatted Results"]
    
    classDef default stroke-width:1px;
```

Sources: Overall system architecture reference

## Rule Authorship and Maintenance

The ELF rules in APKiD have been contributed by several security researchers, with the majority authored by:

1. Eduardo Novella - Contributed rules for many obfuscators, packers, and protectors
2. Tim 'diff' Strazzere - Early rule development and core structure
3. Other contributors including FrenchYeti, dustty0, horsicq, Abhi, and whoa-mi

Rules are maintained in the APKiD GitHub repository at https://github.com/rednaga/APKiD and are regularly updated as new protection and obfuscation techniques are discovered.

Sources: [apkid/rules/elf/obfuscators.yara](), [apkid/rules/elf/packers.yara](), [apkid/rules/elf/protectors.yara]()

---

# Page: Other Rules

# Other Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apkid/rules/dll/common.yara](apkid/rules/dll/common.yara)
- [apkid/rules/dll/obfuscators.yara](apkid/rules/dll/obfuscators.yara)
- [apkid/rules/res/common.yara](apkid/rules/res/common.yara)
- [apkid/rules/res/obfuscators.yara](apkid/rules/res/obfuscators.yara)

</details>



## Purpose and Scope

This document covers the YARA rules designed to detect characteristics of DLL (Dynamic-Link Library) files and Android resource (RES) files in the APKiD system. These rules complement the primary APK, DEX, and ELF rule sets covered in sections [APK Rules](#3.1), [DEX Rules](#3.2), and [ELF Rules](#3.3) respectively.

While DLLs and resource files are less commonly analyzed than the main Android application components, they can contain important indicators of obfuscation techniques and protection mechanisms that may be employed in the application.

## Rule Organization

The "Other Rules" are organized into two main categories: DLL rules and Resource (RES) rules. Each category follows a similar structure with common rules for file type identification and specialized rules for detecting specific protections or obfuscations.

```mermaid
flowchart TD
    subgraph "Other Rules"
        DLL["DLL Rules"] --> DLL_Common["Common DLL Rules\n(File Type Detection)"]
        DLL --> DLL_Obfuscators["DLL Obfuscator Rules"]
        
        RES["Resource Rules"] --> RES_Common["Common RES Rules\n(File Type Detection)"]
        RES --> RES_Obfuscators["RES Obfuscator Rules"]
    end
    
    DLL_Common -->|"is_dll"| DLL_Detection["PE Characteristic\nDetection"]
    DLL_Obfuscators -->|"beebyte"| Beebyte["Beebyte\nObfuscator Detection"]
    
    RES_Common -->|"is_res"| RES_Detection["Magic Bytes\nDetection"]
    RES_Obfuscators -->|"mtprotector_res"| MTP["MT Protector\nDetection"]
```

Sources: [apkid/rules/dll/common.yara](), [apkid/rules/dll/obfuscators.yara](), [apkid/rules/res/common.yara](), [apkid/rules/res/obfuscators.yara]()

## DLL Rules

The DLL rules in APKiD focus on identifying DLL files and detecting specific obfuscation techniques applied to them.

### Common DLL Rules

The foundation of DLL analysis begins with identifying whether a file is a DLL. This is done using the `is_dll` rule in the common.yara file.

```mermaid
flowchart LR
    File["Input File"] --> PE_Module["PE Module\nAnalysis"]
    PE_Module --> Characteristics["Check PE\nCharacteristics"]
    Characteristics --> DLL_Flag["Check DLL\nFlag"]
    DLL_Flag --> Result["File Type: DLL"]
```

Sources: [apkid/rules/dll/common.yara:30-37]()

The `is_dll` rule uses the PE (Portable Executable) module to analyze Windows executable file format. It verifies two conditions:
- The file has valid PE characteristics
- The DLL flag is set in the PE header

### DLL Obfuscator Detection

Currently, APKiD can detect one obfuscator for DLL files:

| Obfuscator | Detection Method | Description |
|------------|------------------|-------------|
| Beebyte | String signature | Identifies the presence of Beebyte Obfuscator by looking for its name in the DLL metadata |

The detection relies on finding the string `Beebyte.Obfuscator` in the file, after confirming it's a DLL using the `is_dll` rule from common.yara.

Sources: [apkid/rules/dll/obfuscators.yara:30-43]()

## Resource (RES) Rules

Resource files in Android applications contain binary data representing application resources. APKiD includes rules to identify these files and detect obfuscation techniques applied to them.

### Common Resource Rules

The `is_res` rule identifies Android resource files by checking for specific byte patterns at the beginning of the file.

```mermaid
flowchart TD
    File["Resource File"] --> MagicBytes["Check Magic Bytes\n(0x020C0000)"]
    MagicBytes --> TypePattern["Check One of\nResource Type Patterns"]
    TypePattern --> Type1["Type Pattern 1\n(0x011C0000)"]
    TypePattern --> Type2["Type Pattern 2\n(0x03000000)"]
    TypePattern --> Type3["Type Pattern 3\n(0x00020000)"]
    Type1 --> Valid["Valid Resource File"]
    Type2 --> Valid
    Type3 --> Valid
```

Sources: [apkid/rules/res/common.yara:28-42]()

The detection involves:
1. Checking for the magic bytes `02 00 0C 00` at the beginning of the file
2. Verifying at least one of the three type patterns is present:
   - `01 00 1C 00`
   - `03 00 00 00`
   - `00 02 00 00`

These patterns represent common structures found in Android resource files, particularly the resources.arsc format.

### Resource Obfuscator Detection

APKiD currently detects one obfuscator for resource files:

| Obfuscator | Detection Method | Description |
|------------|------------------|-------------|
| MT Protector | Signature-based | Identifies MT Protector by finding its name with specific byte patterns in resource files |

The `mtprotector_res` rule looks for the signature pattern that includes the string "MT_Protector" with specific surrounding bytes after confirming it's a resource file using the `is_res` rule.

Sources: [apkid/rules/res/obfuscators.yara:30-46]()

## Integration with APKiD Scanner

The "Other Rules" system integrates with the main APKiD scanner in the same way as the primary rule sets. When analyzing an APK, the scanner extracts and examines all file types, including DLLs and resource files.

```mermaid
flowchart LR
    APK["APK File"] --> Scanner["APKiD Scanner"]
    
    subgraph "Extracted Contents"
        DEX["DEX Files"]
        ELF["ELF Libraries"] 
        DLL["DLL Files"]
        RES["Resource Files"]
    end
    
    Scanner --> DEX
    Scanner --> ELF
    Scanner --> DLL
    Scanner --> RES
    
    subgraph "Rule Application"
        DEXRules["DEX Rules"]
        ELFRules["ELF Rules"]
        DLLRules["DLL Rules"]
        RESRules["RES Rules"]
    end
    
    DEX --> DEXRules
    ELF --> ELFRules
    DLL --> DLLRules
    RES --> RESRules
    
    DEXRules --> Results["Consolidated\nResults"]
    ELFRules --> Results
    DLLRules --> Results
    RESRules --> Results
```

Sources: [apkid/rules/dll/common.yara](), [apkid/rules/dll/obfuscators.yara](), [apkid/rules/res/common.yara](), [apkid/rules/res/obfuscators.yara]()

## Implementation Details

### DLL Rules Structure

The DLL rules are implemented in two YARA files:
- `common.yara`: Defines the file type detection rule (`is_dll`)
- `obfuscators.yara`: Contains rules for detecting obfuscators (currently only Beebyte)

The rules use the YARA PE module to access Windows PE header information for accurate DLL detection.

### Resource Rules Structure

The Resource rules are implemented in two YARA files:
- `common.yara`: Defines the file type detection rule (`is_res`)
- `obfuscators.yara`: Contains rules for detecting obfuscators (currently only MT Protector)

The resource detection relies on binary pattern matching to identify Android resource file formats.

## Current Limitations and Future Expansion

The "Other Rules" system currently has limited detection capabilities compared to the more comprehensive APK, DEX, and ELF rule sets. This is primarily due to:

1. The less common occurrence of DLL files in Android applications
2. Fewer known obfuscation techniques specifically targeting resource files

Future expansion of these rules could include:
- Additional DLL obfuscator detection
- More comprehensive resource file protection detection
- Detection of anomalies in resource files that might indicate tampering

As new protection and obfuscation techniques targeting these file types emerge, the rule sets can be expanded accordingly.

---

# Page: Scanner Implementation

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

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)

</details>



This guide provides comprehensive instructions for installing and using APKiD, a tool designed to identify compilers, packers, obfuscators, and other characteristics in Android applications. For information about the underlying architecture and how APKiD works internally, see [System Architecture](#2). For details about the YARA rules that power APKiD's detection capabilities, see [YARA Rules System](#3).

## Installation Methods

APKiD can be installed and used in several ways. Choose the method that best fits your needs.

```mermaid
flowchart TD
    id1["Installation Options"] --> id2["Standard Installation"]
    id1 --> id3["Docker Installation"]
    id1 --> id4["Development Installation"]
    
    id2 --> id5["pip install apkid"]
    id3 --> id6["git clone https://github.com/rednaga/APKiD"]
    id3 --> id7["docker build . -t rednaga:apkid"]
    id3 --> id8["docker/apkid.sh <file>"]
    id4 --> id9["git clone https://github.com/rednaga/APKiD"]
    id4 --> id10["python prep-release.py"]
    id4 --> id11["pip install -e .[dev,test]"]
```

Sources: [README.md:22-26](), [README.md:27-41](), [README.md:90-104]()

### Standard Installation

The simplest way to install APKiD is through pip:

```bash
pip install apkid
```

This will install the latest stable version from PyPI along with all required dependencies.

Sources: [README.md:22-26]()

### Docker Installation

If you prefer to use Docker, follow these steps:

```bash
git clone https://github.com/rednaga/APKiD
cd APKiD/
docker build . -t rednaga:apkid
docker/apkid.sh ~/path/to/your/application.apk
```

The Docker method avoids potential conflicts with your local Python environment and ensures a consistent execution environment.

Sources: [README.md:27-41]()

### Development Installation

If you want to develop APKiD, add your own rules, or modify the existing ones:

```bash
git clone https://github.com/rednaga/APKiD
cd APKiD
python prep-release.py
pip install -e .[dev,test]
```

For Windows users, additional steps are required:

```bash
pip install yara-python==3.11.0
pip install wheel
pip wheel --wheel-dir=yara-python-dex git+https://github.com/MobSF/yara-python-dex.git
pip install --no-index --find-links=yara-python-dex yara-python-dex
```

Sources: [README.md:90-115]()

## Basic Usage

The basic command syntax for APKiD is:

```bash
apkid [options] FILE [FILE ...]
```

Where `FILE` can be an APK, DEX, or a directory containing multiple files to scan.

```mermaid
flowchart LR
    id1["User Input"] --> id2["apkid Command"]
    id2 --> id3["Scanner"]
    id3 --> id4["YARA Rules Processing"]
    id4 --> id5["Results Output"]
    
    id2 -- "File(s)" --> id6["APK/DEX/Directory"]
    id2 -- "Options" --> id7["Scan Parameters"]
    id2 -- "Output" --> id8["Format Selection"]
    
    id6 --> id3
    id7 --> id3
    id4 --> id8
    id8 --> id5
```

Sources: [README.md:42-70]()

### Examples

Basic scan of an APK file:

```bash
apkid example.apk
```

Scan a specific DEX file:

```bash
apkid classes.dex
```

Scan all files in a directory:

```bash
apkid -r /path/to/directory/
```

Output results in JSON format:

```bash
apkid -j example.apk
```

Sources: [README.md:42-70]()

## Command Line Options

APKiD provides several command line options to customize its behavior:

### General Options

| Option | Description |
|--------|-------------|
| `-h, --help` | Show help message and exit |
| `-v, --verbose` | Log debug messages |

### Scanning Options

| Option | Description |
|--------|-------------|
| `-t TIMEOUT, --timeout TIMEOUT` | YARA scan timeout in seconds |
| `-r, --recursive` | Recurse into subdirectories |
| `--scan-depth SCAN_DEPTH` | Depth to scan when processing nested ZIP files |
| `--entry-max-scan-size ENTRY_MAX_SCAN_SIZE` | Maximum size of ZIP entries to scan (in bytes); 0 = no limit |
| `--typing {magic,filename,none}` | Method to determine which files to scan |

### Output Options

| Option | Description |
|--------|-------------|
| `-j, --json` | Output scan results in JSON format |
| `-o DIR, --output-dir DIR` | Write individual results to specified directory (implies --json) |

Sources: [README.md:42-70]()

## Advanced Usage

APKiD can handle complex scenarios like deep scanning of APK files, processing multiple files, and outputting detailed results in various formats.

```mermaid
flowchart TD
    id1["Advanced Usage Patterns"] --> id2["Deep Scanning"]
    id1 --> id3["Batch Processing"]
    id1 --> id4["Custom Output"]
    
    id2 --> id5["apkid --scan-depth 3 app.apk"]
    id3 --> id6["apkid -r directory/"]
    id4 --> id7["apkid -j -o results/ files/"]
    
    id5 -- "Processes" --> id8["APK → ZIP Entries → Nested ZIPs"]
    id6 -- "Processes" --> id9["Multiple Files in Directory"]
    id7 -- "Creates" --> id10["JSON Files in results/"]
```

Sources: [README.md:42-70]()

### Scanning Nested Archives

APKiD can scan nested archives (ZIPs within ZIPs) up to a specified depth:

```bash
apkid --scan-depth 3 app.apk
```

This is useful for detecting obfuscation techniques that use nested packaging.

### Controlling File Size Limits

To limit scanning to files below a certain size (to avoid timeouts with very large files):

```bash
apkid --entry-max-scan-size 10485760 large-app.apk  # Limit to 10MB files
```

### JSON Output Format

For programmatic use or integration with other tools, JSON output is available:

```bash
apkid -j app.apk
```

The JSON output includes detailed information about the detected characteristics, organized by file type and detection category.

### Saving Results to Files

To save individual scan results to separate files:

```bash
apkid -o results_directory/ app.apk
```

This will create JSON files in the specified directory, with one file per scanned entry.

Sources: [README.md:42-70]()

## Troubleshooting

### Common Issues

1. **Missing Dependencies**: If you encounter import errors, ensure all dependencies are installed: 
   ```bash
   pip install -U apkid
   ```

2. **Permission Issues**: If installation fails due to permission errors:
   ```bash
   pip install apkid --user
   ```

3. **YARA Rule Compilation**: For development installations, if rules changes don't reflect in scans, run:
   ```bash
   python prep-release.py
   ```

4. **Docker Issues**: If Docker scans fail, ensure the container has proper access to the files:
   ```bash
   # Use absolute paths when mounting volumes
   docker/apkid.sh $(pwd)/your-app.apk
   ```

Sources: [README.md:100-106]()

## Integration Examples

APKiD can be integrated into automated analysis pipelines or used as part of larger security assessment workflows:

1. **Batch scanning** of multiple APKs:
   ```bash
   find /path/to/apks -name "*.apk" -exec apkid -j {} \; > scan_results.json
   ```

2. **CI/CD integration** for automated app security analysis:
   ```bash
   apkid -j -o $CI_OUTPUT_DIR $APK_PATH
   ```

3. **Combining with other tools** for comprehensive analysis:
   ```bash
   apkid -j app.apk > apkid_results.json && other_tool app.apk
   ```

This concludes the APKiD Usage Guide. For more information on contributing to the project or developing new rules, see [Development & Contribution](#6).

---

# Page: Command Line Usage

# Command Line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)

</details>



This document details how to use APKiD from the command line, covering available command options, arguments, and usage patterns. For information about using APKiD with Docker, please see [Docker Usage](#5.2).

## Basic Command Syntax

The basic command syntax for APKiD follows this pattern:

```
apkid [options] [FILE [FILE ...]]
```

APKiD can analyze individual APK or DEX files, as well as directories containing multiple files. You can provide one or more files or directories as arguments.

Sources: [README.md:45-49](), [README.md:54-55]()

## Command Line Arguments

APKiD accepts the following positional arguments:

| Argument | Description |
|----------|-------------|
| `FILE [FILE ...]` | One or more APK or DEX files, or directories containing such files |

Sources: [README.md:53-54]()

## Command Flow

The following diagram illustrates the basic command flow when using APKiD from the command line:

```mermaid
flowchart LR
    User["User"] -->|"Invokes"| Command["apkid [options] [files]"]
    Command -->|"Processes"| Options["Parse Options"]
    Options -->|"Configure"| Scanner["Scanner"]
    Scanner -->|"Process"| Files["Input Files"]
    Files -->|"Apply"| Rules["YARA Rules"]
    Rules -->|"Generate"| Results["Results"]
    Results -->|"Format via"| Output["Output Formatter"]
    Output -->|"Display"| Console["Console/JSON Output"]

    subgraph "Command Processing"
        Options
        Scanner
        Files
        Rules
        Results
        Output
    end

    style User stroke-width:2px
    style Command stroke-width:2px
    style Console stroke-width:2px
```

Sources: [README.md:45-70]()

## Command Line Options

APKiD provides several command line options organized into three categories: general options, scanning options, and output options.

### General Options

| Option | Description |
|--------|-------------|
| `-h, --help` | Show the help message and exit |
| `-v, --verbose` | Enable verbose output with debug messages |

Sources: [README.md:57-58]()

### Scanning Options

| Option | Description |
|--------|-------------|
| `-t TIMEOUT, --timeout TIMEOUT` | Set the Yara scan timeout in seconds |
| `-r, --recursive` | Recursively scan subdirectories |
| `--scan-depth SCAN_DEPTH` | Specify how deep to scan nested zip files |
| `--entry-max-scan-size ENTRY_MAX_SCAN_SIZE` | Set maximum zip entry size to scan in bytes (0 = no limit) |
| `--typing {magic,filename,none}` | Specify the method used to determine which files to scan |

Sources: [README.md:60-65]()

### Output Options

| Option | Description |
|--------|-------------|
| `-j, --json` | Output scan results in JSON format |
| `-o DIR, --output-dir DIR` | Write individual results to specified directory (implies --json) |

Sources: [README.md:67-69]()

## Option Organization

The following diagram shows how the command line options are organized:

```mermaid
graph TD
    Root["APKiD Command Line Options"] --> General["General Options"]
    Root --> Scanning["Scanning Options"]
    Root --> Output["Output Options"]
    
    General --> Help["-h, --help"]
    General --> Verbose["-v, --verbose"]
    
    Scanning --> Timeout["-t, --timeout"]
    Scanning --> Recursive["-r, --recursive"]
    Scanning --> ScanDepth["--scan-depth"]
    Scanning --> EntryMaxSize["--entry-max-scan-size"]
    Scanning --> Typing["--typing"]
    
    Output --> Json["-j, --json"]
    Output --> OutputDir["-o, --output-dir"]
    
    style Root stroke-width:2px
    style General stroke-width:1px
    style Scanning stroke-width:1px
    style Output stroke-width:1px
```

Sources: [README.md:57-69]()

## Command Examples

Here are some common usage examples for APKiD:

### Scanning a Single APK File

```
apkid example.apk
```

This command will scan the APK file and output the results to the console in a human-readable format.

### Scanning Multiple Files

```
apkid example1.apk example2.apk classes.dex
```

This command scans multiple files in a single run.

### Scanning a Directory Recursively

```
apkid -r /path/to/apk/collection/
```

This command scans all eligible files in the specified directory and its subdirectories.

### JSON Output

```
apkid -j example.apk
```

This command outputs the scan results in JSON format to the console.

### Output to Directory

```
apkid -o /path/to/results/ example.apk
```

This command outputs the scan results in JSON format to individual files in the specified directory.

### Setting Scan Depth

```
apkid --scan-depth 2 example.apk
```

This command sets the scan depth to 2 levels when processing nested zip files.

Sources: [README.md:45-70]()

## Interaction with APKiD Components

The following diagram illustrates how the command line interface interacts with key APKiD components:

```mermaid
flowchart TD
    CLI["Command Line Interface"] -->|"Initializes with options"| Scanner["APKiD Scanner"]
    CLI -->|"Sets"| ScanOptions["Scan Options"]
    CLI -->|"Configures"| OutputFormat["Output Format"]
    
    ScanOptions -->|"Configures"| Scanner
    Scanner -->|"Loads"| YaraRules["YARA Rules"]
    Scanner -->|"Analyzes"| InputFiles["Input Files"]
    Scanner -->|"Produces"| Results["Results"]
    
    OutputFormat -->|"Formats"| Results
    Results -->|"Displayed via"| OutputMethod["Console/JSON Output"]
    
    subgraph "CLI Components"
        ScanOptions
        OutputFormat
        OutputMethod
    end
    
    subgraph "Core Components"
        Scanner
        YaraRules
        InputFiles
        Results
    end

    style CLI stroke-width:2px
    style Scanner stroke-width:2px
    style Results stroke-width:2px
    style OutputMethod stroke-width:2px
```

Sources: [README.md:45-70]()

## Timeout and Performance Considerations

When scanning large files or numerous files at once, the Yara scan might take longer to complete. You can set a timeout value using the `-t` or `--timeout` option to limit the time spent on scanning. This is particularly useful when batch processing many files.

```
apkid -t 30 large_complex_app.apk
```

This command sets a 30-second timeout for the Yara scan.

Sources: [README.md:61]()

## File Type Detection

APKiD uses different methods to determine which files to scan, controlled by the `--typing` option:

| Method | Description |
|--------|-------------|
| `magic` | Uses file magic numbers to identify file types (default) |
| `filename` | Uses file extensions to identify file types |
| `none` | Attempts to scan all files regardless of type |

Example usage:

```
apkid --typing filename example.apk
```

This command uses file extensions to identify which files to scan.

Sources: [README.md:65]()

## Handling Large Archives

When dealing with large APK files that contain many entries, you can control the maximum size of entries that will be scanned using the `--entry-max-scan-size` option:

```
apkid --entry-max-scan-size 5000000 large_app.apk
```

This command sets a maximum scan size of 5MB per zip entry. Entries larger than this will be skipped. Using `0` means no limit will be applied.

Sources: [README.md:64]()

---

# Page: Docker Usage

# Docker Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [apkid.iml](apkid.iml)
- [docker/apkid.sh](docker/apkid.sh)
- [tests/__init__.py](tests/__init__.py)

</details>



## Purpose and Scope

This page documents how to use APKiD within a Docker container. Docker provides an isolated, consistent environment for running APKiD without concerning yourself with system dependencies or Python version compatibility issues. For information about command-line arguments and scanning options, see [Command Line Usage](#5.1).

## Prerequisites

Before using APKiD with Docker, you need:

1. [Docker](https://www.docker.com/community-edition) installed on your system
2. Git (to clone the APKiD repository)
3. Basic familiarity with Docker concepts (images, containers, volumes)

## Docker Container Structure

The APKiD Docker container is designed to be secure and easy to use. It runs APKiD in an isolated environment with a non-root user.

```mermaid
flowchart TB
    subgraph "APKiD Docker Container"
        direction TB
        entry["ENTRYPOINT: apkid"]
        venv["Python Virtual Environment"]
        apkid["APKiD Installation"]
        inputDir["/input Directory"]
        user["Non-root User (appuser)"]
        
        entry --> apkid
        apkid --> venv
        user --> inputDir
    end
    
    hostFiles["Host Files"] -.->|"Volume Mount"| inputDir
    results["Scan Results"] <-.->|"Standard Output"| entry
```

Sources: [Dockerfile:1-26](), [README.md:28-41]()

## Building the Docker Image

To build the APKiD Docker image, you need to clone the repository and run the Docker build command:

```bash
git clone https://github.com/rednaga/APKiD
cd APKiD/
docker build . -t rednaga:apkid
```

This will create a Docker image tagged as `rednaga:apkid` that contains APKiD and all its dependencies.

Sources: [README.md:34-36](), [Dockerfile:1-26]()

## Using the Docker Container

### Basic Usage

After building the image, you can run APKiD directly with Docker:

```bash
docker run --rm -v /path/to/samples:/input:ro rednaga:apkid /input/example.apk
```

This command:
1. Runs the APKiD container
2. Mounts your local directory `/path/to/samples` to `/input` in the container (read-only)
3. Executes APKiD on `/input/example.apk` inside the container

### Using the Helper Script

APKiD includes a helper script `docker/apkid.sh` that simplifies the Docker command syntax:

```bash
./docker/apkid.sh /path/to/samples/example.apk
```

This script:
1. Automatically determines the correct directory to mount
2. Maps file arguments to their corresponding paths in the container
3. Passes through any non-file arguments to APKiD

```mermaid
flowchart TD
    start["Start apkid.sh"] --> args["Process Arguments"]
    args --> fileCheck{"Any Files?"}
    
    fileCheck -->|"No"| directRun["Run Docker with Arguments"]
    fileCheck -->|"Yes"| mapPaths["Map File Paths to Container"]
    
    mapPaths --> getDir["Get Directory of First File"]
    getDir --> mountDir["Mount Directory to /input"]
    mountDir --> runWithFiles["Run Docker with Mapped Files"]
    
    directRun --> end["End"]
    runWithFiles --> end
```

Sources: [docker/apkid.sh:1-34](), [README.md:37-41]()

## Advanced Usage

### Multiple Files

To scan multiple files, simply pass them as arguments to the helper script:

```bash
./docker/apkid.sh /path/to/first.apk /path/to/second.apk
```

The script handles mapping each file to its correct location in the container.

### Adding APKiD Options

You can pass APKiD options along with file arguments:

```bash
./docker/apkid.sh --json --recursive /path/to/apk_directory
```

The script separates options from file paths and handles them appropriately.

### Input-Only Mode

If you need to process input from standard input:

```bash
cat file_list.txt | ./docker/apkid.sh
```

The script detects the absence of file arguments and runs the container in interactive mode.

## Working with Docker Volumes

### Understanding Volume Mapping

When using Docker with APKiD, files are made available through volume mapping:

| Host Path | Container Path | Description |
|-----------|---------------|-------------|
| /path/on/host | /input | Directory containing files to analyze |

### File Path Considerations

The container can only access files within the mounted directory. The helper script automatically handles mounting the correct directory.

## Troubleshooting

### Common Issues

| Issue | Possible Solution |
|-------|------------------|
| "Permission denied" | Ensure your user has access to the Docker daemon |
| Files not found | Check that you're providing the correct path relative to the mounted directory |
| Container crashes | Check the Docker logs with `docker logs <container_id>` |

## Environment Setup Details

The Docker container includes:

1. Base image: Python 3.11 slim
2. APKiD dependencies including yara-python-dex
3. Compiled APKiD rules
4. Non-root user (for security)
5. /input directory for mounting external files

This environment ensures consistent APKiD execution regardless of the host system configuration.

Sources: [Dockerfile:1-26]()

## Docker Container Workflow

The following diagram illustrates the complete workflow when using APKiD with Docker:

```mermaid
sequenceDiagram
    participant User
    participant Script as "apkid.sh"
    participant Docker as "Docker Engine"
    participant Container as "APKiD Container"
    
    User->>Script: Run with arguments
    Script->>Script: Parse arguments
    Script->>Script: Separate files from options
    
    alt Has file arguments
        Script->>Script: Determine input directory
        Script->>Docker: Run with volume mount
        Docker->>Container: Create container with mounted volume
        Container->>Container: Run APKiD on files
        Container-->>User: Return results
    else No file arguments
        Script->>Docker: Run in interactive mode
        Docker->>Container: Create container
        User->>Container: Pipe input
        Container->>Container: Process input
        Container-->>User: Return results
    end
```

Sources: [docker/apkid.sh:1-34](), [Dockerfile:18-26]()

## Comparison with Direct Installation

| Aspect | Docker | Direct pip install |
|--------|--------|-------------------|
| Installation | Requires Docker | Requires Python environment |
| Isolation | Complete | Depends on system setup |
| Dependencies | Handled automatically | Must be managed |
| Filesystem access | Limited to mounted volumes | Full system access |
| Portability | High | Depends on Python compatibility |

Sources: [README.md:21-41]()

## Continuous Integration Support

The APKiD Docker image is part of the project's CI/CD pipeline, ensuring that it is tested with each code change. This makes the Docker method a reliable way to run APKiD.

Sources: [.travis.yml:15-16]()

---

# Page: Development & Contribution

# Development & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page provides comprehensive guidance for developers who want to contribute to the APKiD project. It covers the development environment setup, coding standards, contribution workflows, and release processes. For information about using APKiD as a tool, see [Usage Guide](#5).

## Development Environment Setup

Setting up APKiD for development requires a few specific steps to ensure the rules are properly compiled and the package is installed in development mode.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Compile Rules"]
    C --> D["Install in Development Mode"]
    
    A --> |"git clone https://github.com/rednaga/APKiD"| A1["Local Repository"]
    B --> |"pip install yara-python==3.11.0 (Windows)"| B1["Core Dependencies"]
    B --> |"pip install wheel (Windows)"| B2["Build Tools"]
    C --> |"python prep-release.py"| C1["Compiled Rules"]
    D --> |"pip install -e .[dev,test]"| D1["Editable Installation"]
    
    subgraph "Special Windows Setup"
        W1["Install Yara 3.11.0"]
        W2["Install yara-python-dex"]
    end
    
    B --> W1
    W1 --> W2
    W2 --> C
```

Sources: [README.md:90-105]()

### Basic Setup

To set up a development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/rednaga/APKiD
   cd APKiD
   ```

2. Compile the YARA rules:
   ```bash
   python prep-release.py
   ```

3. Install the package in development mode with development and testing dependencies:
   ```bash
   pip install -e .[dev,test]
   ```

4. If you encounter permission errors, use the `--user` flag:
   ```bash
   pip install -e .[dev,test] --user
   ```

Sources: [README.md:90-104]()

### Windows-Specific Setup

Windows users need additional steps to ensure YARA works properly:

1. Install specific YARA version:
   ```bash
   pip install yara-python==3.11.0
   ```

2. Install wheel and yara-python-dex:
   ```bash
   pip install wheel
   pip wheel --wheel-dir=yara-python-dex git+https://github.com/MobSF/yara-python-dex.git
   pip install --no-index --find-links=yara-python-dex yara-python-dex
   ```

Sources: [README.md:108-115]()

## Development Dependencies

APKiD uses different sets of dependencies for development and testing purposes.

| Dependency Type | Packages | Purpose |
|----------------|----------|---------|
| Core | yara-python-dex>=1.0.1 | Base functionality |
| Development | mypy, pypandoc, twine | Development tools, documentation, and publishing |
| Testing | delayed-assert, factory_boy, mock, pytest-* packages, tox | Testing framework and utilities |

Sources: [setup.py:49-69]()

## Project Structure

The APKiD project has a specific structure that contributors should understand:

```mermaid
flowchart TD
    Root["APKiD Repository Root"] --> Code["apkid/ (Source Code)"]
    Root --> Tests["tests/ (Test Suite)"]
    Root --> Docker["docker/ (Docker Files)"]
    Root --> Build["Build Scripts"]
    
    Code --> CoreModule["Core Scanner Module"]
    Code --> Rules["rules/ (YARA Rules)"]
    Code --> CLI["Command Line Interface"]
    
    Rules --> |"Not checked in"| CompiledRules["rules.yarc (Compiled Rules)"]
    Rules --> CategoryRules["Category Rules (.yar files)"]
    
    Build --> PrepRelease["prep-release.py (Compiles Rules)"]
    
    subgraph "Key Development Files"
        PrepRelease
        SetupPy["setup.py (Package Configuration)"]
    end
```

Sources: [.gitignore:1-2](), [README.md:105-106](), [setup.py:93-96]()

## Making Changes

### Modifying YARA Rules

YARA rules are the core of APKiD's detection capabilities. When modifying or adding rules:

1. Create or modify the appropriate `.yar` file in the rules directory
2. Recompile the rules with `prep-release.py`
3. Test your changes

Important: The compiled rules file (`rules.yarc`) is not checked into the repository, but is generated during the build process.

```mermaid
flowchart LR
    A["Edit .yar files"] --> B["Run prep-release.py"]
    B --> C["Test changes"]
    C --> D{"Satisfied?"}
    D -->|"No"| A
    D -->|"Yes"| E["Commit changes"]
```

Sources: [README.md:105-106](), [.gitignore:1-2]()

### Submitting New Detections

When you discover an APK or DEX that APKiD doesn't recognize:

1. Open a GitHub issue with:
   - What you think it is (obfuscator, packer, etc.)
   - The file hash (MD5, SHA1, or SHA256)

2. If submitting a pull request with a new rule, include a file hash of the APK/DEX for verification.

Sources: [README.md:72-81]()

## Testing

APKiD uses pytest for testing. To run the tests:

```bash
pytest
```

The project is set up with several test dependencies:

- pytest and pytest extensions
- factory_boy for test fixtures
- tox for multi-environment testing
- coverage reporting

The CI pipeline (Travis CI) runs tests automatically for pull requests and commits to the master branch.

Sources: [setup.py:59-69](), [README.md:121]()

## Release Process

For package maintainers and contributors involved in the release process:

### Versioning

Update the version in `apkid/__init__.py` when releasing a new version.

### Building and Publishing

```mermaid
flowchart TD
    A["Update Version"] --> B["Update Rules"]
    B --> C["Update README"]
    C --> D["Build Package"]
    D --> E["Upload to PyPI"]
    
    A --> |"Edit apkid/__init__.py"| A1["Version Updated"]
    B --> |"python prep-release.py"| B1["Rules Compiled"]
    C --> |"./prep-release.py readme"| C1["README Updated"]
    D --> |"python setup.py sdist bdist_wheel"| D1["Package Built"]
    E --> |"twine upload dist/*"| E1["Package Published"]
```

Steps to release a new version:

1. Update the version in `apkid/__init__.py`
2. Update the compiled rules and README:
   ```bash
   ./prep-release.py readme
   ```
3. Build the package:
   ```bash
   rm -f dist/*
   python setup.py sdist bdist_wheel
   ```
4. Upload to PyPI:
   ```bash
   twine upload --repository-url https://upload.pypi.org/legacy/ dist/*
   ```

Sources: [README.md:117-132]()

## Docker Development

APKiD can be developed and tested within a Docker container:

1. Build the Docker image:
   ```bash
   docker build . -t rednaga:apkid
   ```

2. Run APKiD through the Docker wrapper script:
   ```bash
   docker/apkid.sh [target_file_or_directory]
   ```

The project includes a `.dockerignore` file that excludes test data, research files, and development artifacts from the Docker image.

Sources: [README.md:27-41](), [.dockerignore:1-11]()

## Licensing

APKiD is available under a dual license:

1. Commercial license suitable for closed source projects
2. GPL license for open source software

Contributors should be aware of these license options and follow the appropriate policies based on their needs. Detailed policies and agreements are available in:
- LICENSE.COMMERCIAL
- LICENSE.GPL

Sources: [README.md:83-87](), [setup.py:1-26]()

## Ignored Files and Directories

For development, certain files and directories are excluded from version control:

- Compiled rules (`apkid/rules/rules.yarc`)
- Test data directories (`test-data`, `research`)
- Python environment files (`.Python`, `venv/`, etc.)
- IDE configuration (`.idea/`, `.vscode/`)
- Python cache files (`__pycache__/`, `.pyc`, etc.)
- Build and distribution directories (`build/`, `dist/`, etc.)

Sources: [.gitignore:1-36]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for setting up a development environment for APKiD. It covers the necessary steps from initial system requirements to preparing the codebase for development and testing. For information about building and releasing APKiD, see [Building & Releasing](#6.2).

## Prerequisites

Before setting up the development environment for APKiD, ensure your system meets the following requirements:

- Python 3.6 or higher
- Git
- pip (Python package manager)
- Basic understanding of YARA rules (for rule development)

The development environment supports all major operating systems (Windows, macOS, Linux).

Sources: [setup.py:87-88]()

## Repository Setup

The first step is to clone the APKiD repository from GitHub:

```bash
git clone https://github.com/rednaga/APKiD.git
cd APKiD
```

### Repository Structure

```mermaid
graph TD
    Root["APKiD Repository Root"] --> Code["apkid/"]
    Root --> Rules["apkid/rules/"]
    Root --> Tests["tests/"]
    Root --> Setup["setup.py"]
    Root --> ConfigFiles["setup.cfg, MANIFEST.in, etc."]
    Root --> Docker["docker/"]
    
    Rules --> RuleFiles["YARA Rule Files (.yara)"]
    Rules --> CompiledRules["rules.yarc (Generated)"]
    
    Code --> CoreModules["Scanner, Rules Manager, etc."]
    
    Tests --> UnitTests["Unit Tests"]
    Tests --> TestData["Test Data (gitignored)"]
```

Note: The compiled rules file (`rules.yarc`) is not included in the repository and must be generated during development setup.

Sources: [.gitignore:1-2](), [MANIFEST.in:5]()

## Virtual Environment Setup

It's recommended to use a virtual environment for APKiD development to isolate dependencies:

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

The virtual environment directory is excluded from version control to keep the repository clean.

Sources: [.gitignore:8-14]()

## Installing Dependencies

APKiD has different sets of dependencies depending on the development task:

### Development Environment Installation

```bash
# Install APKiD in development mode with development and testing dependencies
pip install -e .[dev,test]
```

This installs APKiD in "editable" mode, allowing you to modify the code without reinstalling.

### Dependency Overview

```mermaid
graph TD
    Dependencies["APKiD Dependencies"] --> Core["Core Dependencies"]
    Dependencies --> Dev["Development Dependencies"]
    Dependencies --> Test["Testing Dependencies"]
    
    Core --> YARA["yara-python-dex >=1.0.1"]
    
    Dev --> Mypy["mypy"]
    Dev --> Pypandoc["pypandoc"]
    Dev --> Twine["twine"]
    
    Test --> PyTest["pytest & pytest-*"]
    Test --> Tox["tox"]
    Test --> Mock["mock"]
    Test --> Assert["delayed-assert"]
```

Sources: [setup.py:49-69](), [setup.py:98-102]()

## Compiling YARA Rules

APKiD uses YARA rules to identify characteristics in Android apps. For development, you need to compile these rules:

```bash
# Generate compiled rules file (rules.yarc)
python prep-release.py
```

This script processes the YARA rule files (`.yara`) and generates a compiled rules file (`rules.yarc`) that is used by the scanner.

The compiled rules file is excluded from version control but included in the distribution package.

Sources: [.gitignore:1-2](), [MANIFEST.in:5]()

## Development Workflow

### Project Structure

The development environment follows this typical workflow structure:

```mermaid
flowchart TD
    Start["Clone Repository"] --> InstallDeps["Install Dependencies"]
    InstallDeps --> CompileRules["Compile YARA Rules"]
    CompileRules --> Develop["Develop Code/Rules"]
    Develop --> RunTests["Run Tests"]
    RunTests --> Success{"Tests Pass?"}
    Success -->|Yes| Commit["Commit Changes"]
    Success -->|No| Develop
    Commit --> PR["Create Pull Request"]
    
    subgraph "Development Tasks"
        Develop
        RunTests
    end
```

### Running Tests

To ensure your changes don't break existing functionality:

```bash
# Run tests using pytest
pytest

# Run with coverage report
pytest --cov=apkid

# Run with tox (tests across multiple Python versions)
tox
```

Sources: [setup.py:59-69]()

## Working with APKiD Rules

APKiD's power comes from its YARA rules. When developing or modifying rules:

1. Edit or create `.yara` files in the `apkid/rules/` directory
2. Recompile rules using `prep-release.py`
3. Test your changes with sample applications

Note that the repository excludes actual test data from version control. You'll need to provide your own Android apps or DEX files for testing.

Sources: [.gitignore:4-5]()

## Docker Development Environment

For consistent development across platforms, you can use the Docker environment:

```bash
# Build the Docker image
docker build -t rednaga:apkid .

# Run APKiD in the container
docker/apkid.sh [options] [files]
```

The Docker configuration excludes test data and development artifacts to keep the image size small.

Sources: [.dockerignore:1-10]()

## Common Development Tasks

| Task | Command |
|------|---------|
| Install in development mode | `pip install -e .[dev,test]` |
| Compile rules | `python prep-release.py` |
| Run tests | `pytest` |
| Run type checking | `mypy apkid` |
| Build distribution package | `python setup.py sdist bdist_wheel` |
| Run APKiD | `python -m apkid.main [options] [files]` or `apkid [options] [files]` |

Sources: [setup.py:70-109]()

## Troubleshooting

### Missing YARA Rules
If you get errors about missing rules, ensure you've compiled the YARA rules using `prep-release.py`.

### Import Errors
If you encounter import errors, verify your virtual environment is activated and all dependencies are installed correctly.

### Testing Data
For testing, you'll need to provide your own Android applications or DEX files as test data. These are not included in the repository.

The `test-data` and `research` directories are gitignored but can be used locally to store test files.

Sources: [.gitignore:4-5]()

## Licensing Considerations

When contributing to APKiD, be aware that the project has dual licensing:

1. GNU General Public License v3.0 (GPLv3)
2. Commercial License

Ensure your contributions comply with these licensing requirements.

Sources: [setup.py:10-25](), [setup.py:83-86]()

---

# Page: Building & Releasing

# Building & Releasing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [Dockerfile](Dockerfile)
- [apkid.iml](apkid.iml)
- [apkid/rules.py](apkid/rules.py)
- [prep-release.py](prep-release.py)
- [setup.py](setup.py)
- [tests/__init__.py](tests/__init__.py)

</details>



This page documents the process for building and releasing new versions of APKiD. It covers the steps to prepare and compile the codebase, package it for distribution, and publish it through various channels. For information about setting up a development environment, see [Development Environment Setup](#6.1), and for testing procedures, see [Testing](#6.3).

## Overview of the Build and Release Process

The APKiD build and release process involves several key steps: compiling YARA rules, packaging the Python application, and distributing it through PyPI or Docker. This process ensures that all components, especially the detection rules, are properly compiled and included in the release.

```mermaid
flowchart TD
    Start["Start Release Process"] --> CompileRules["Compile YARA Rules"]
    CompileRules --> PrepareDocs["Prepare Documentation"]
    PrepareDocs --> BuildPackage["Build Python Package"]
    BuildPackage --> Test["Run Tests"]
    Test --> Distribution["Distribution"]
    
    Distribution --> PyPI["Publish to PyPI"]
    Distribution --> Docker["Build Docker Image"]
    
    subgraph "Rule Compilation"
        CompileRules --> CollectRules["Collect .yara Files"]
        CollectRules --> CompileYARA["Compile Rules with YARA"]
        CompileYARA --> SaveRules["Save Compiled Rules (.yarc)"]
    end
    
    subgraph "Documentation"
        PrepareDocs --> ConvertReadme["Convert README.md to RST"]
    end
```

Sources: [prep-release.py:1-77](), [setup.py:1-109](), [Dockerfile:1-27]()

## Build Prerequisites

Before building APKiD, you need to ensure the following prerequisites are installed:

| Requirement | Purpose |
|-------------|---------|
| Python 3.6+ | Base runtime environment |
| pip | Python package manager |
| yara-python-dex ≥ 1.0.1 | Core dependency for YARA rule processing |
| Development tools | For building from source (optional) |

For development and testing, additional dependencies are required:

```
# Development dependencies
mypy, pypandoc, twine

# Testing dependencies
delayed-assert, factory_boy, mock, pytest, pytest-cov, 
pytest-factoryboy, pytest-flask, pytest-runner, tox
```

Sources: [setup.py:49-69]()

## Compiling YARA Rules

APKiD's detection capabilities are powered by YARA rules that need to be compiled before packaging. The `prep-release.py` script handles this process.

```mermaid
flowchart TD
    Start["Start Rule Compilation"] --> InitRM["Initialize RulesManager"]
    InitRM --> CollectYara["Collect YARA Files"]
    CollectYara --> CompileRules["Compile Rules"]
    CompileRules --> SaveRules["Save Compiled Rules to .yarc"]
    SaveRules --> CalcHash["Calculate Rules Hash"]
    CalcHash --> End["End Rule Compilation"]
    
    subgraph "RulesManager Class"
        InitRM
        CollectYara
        CompileRules
        SaveRules
        CalcHash
    end
```

The rule compilation process:

1. Searches for all `.yara` files in the rules directory
2. Compiles them using the YARA engine
3. Saves the compiled rules to a `.yarc` file for runtime use
4. Generates a hash of all rules for versioning and integrity checking

To compile the rules manually:

```bash
python prep-release.py
```

Sources: [prep-release.py:47-53](), [apkid/rules.py:35-77]()

## Building the Python Package

APKiD uses the standard Python setuptools for packaging. The `setup.py` file defines all package metadata, dependencies, and entry points.

### Package Structure

```mermaid
flowchart TD
    APKiD["APKiD Package"] --> Core["Core Modules"]
    APKiD --> Rules["Compiled Rules"]
    APKiD --> EntryPoints["Entry Points"]
    
    Core --> Scanner["Scanner Logic"]
    Core --> RuleManager["Rule Management"]
    Core --> OutputFormatters["Output Formatters"]
    
    EntryPoints --> CLI["Command Line Interface"]
    
    subgraph "Package Files"
        Core
        Rules
        EntryPoints
    end
```

The `setup.py` configuration includes:

1. Package metadata (name, version, author, etc.)
2. Dependencies (runtime, development, and testing)
3. Package data (including compiled rules)
4. Entry points for command-line usage

To build the package locally:

```bash
python setup.py build
```

Sources: [setup.py:70-109]()

## Release Process

### Version Management

APKiD's version is defined in the `apkid/__init__.py` file and referenced by `setup.py` during the build process. Version numbers follow semantic versioning (MAJOR.MINOR.PATCH).

### Preparing Documentation

Before releasing, the README needs to be converted from Markdown to reStructuredText format for PyPI compatibility:

```bash
python prep-release.py readme
```

This uses pypandoc to convert the documentation format.

Sources: [prep-release.py:37-43](), [prep-release.py:73-74]()

### Creating a Release Package

To create a release package:

1. Compile the YARA rules
2. Convert documentation
3. Build the distribution packages

```bash
# Compile rules and prepare documentation
python prep-release.py

# Create source distribution and wheel
python setup.py sdist bdist_wheel
```

### Publishing to PyPI

Once the package is prepared, it can be published to PyPI using twine:

```bash
# Upload to PyPI
twine upload dist/*
```

Sources: [setup.py:49-69](), [prep-release.py:69-74]()

## Docker Distribution

APKiD can also be distributed as a Docker container, which provides an isolated environment with all dependencies pre-installed.

```mermaid
flowchart TD
    Start["Start Docker Build"] --> BaseImage["Use Python 3.11 Base Image"]
    BaseImage --> Setup["Set Up Environment"]
    Setup --> InstallDeps["Install Dependencies"]
    InstallDeps --> CompileRules["Run prep-release.py"]
    CompileRules --> InstallAPKiD["Install APKiD Package"]
    InstallAPKiD --> ConfigureUser["Configure User Permissions"]
    ConfigureUser --> ConfigureEntrypoint["Set ENTRYPOINT to apkid"]
    ConfigureEntrypoint --> End["Docker Image Ready"]
```

To build the Docker image:

```bash
docker build -t rednaga:apkid .
```

Sources: [Dockerfile:1-27](), [.travis.yml:16-16]()

## Continuous Integration

APKiD uses Travis CI for automated testing and building. The CI pipeline:

1. Sets up a Python environment
2. Installs dependencies
3. Compiles YARA rules
4. Runs tests
5. Builds a Docker image

```mermaid
flowchart TD
    Start["Start CI Process"] --> SetupEnv["Set Up Python Environment"]
    SetupEnv --> InstallDeps["Install Dependencies"]
    InstallDeps --> PrepRelease["Run prep-release.py"]
    PrepRelease --> RunTests["Run pytest Tests"]
    RunTests --> BuildDocker["Build Docker Image"]
    BuildDocker --> End["CI Process Complete"]
```

Sources: [.travis.yml:1-17]()

## Release Checklist

Before finalizing a release, ensure:

1. All tests pass
2. YARA rules are compiled and up-to-date
3. Version number is updated
4. Documentation is current and converted to RST
5. Dependencies are correctly specified in setup.py
6. Docker image builds successfully

Following this process ensures consistent and reliable releases of APKiD, with both Python package and Docker distribution methods available to users.

Sources: [setup.py:1-109](), [prep-release.py:1-77](), [Dockerfile:1-27](), [.travis.yml:1-17]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/factories.py](tests/factories.py)
- [tests/test_rules.py](tests/test_rules.py)
- [tests/test_scanner.py](tests/test_scanner.py)

</details>



This page documents the testing framework used in APKiD and provides guidance on running and writing tests. It covers the test environment setup, available test fixtures, and existing test suites. For information about building and releasing APKiD, see [Building & Releasing](#6.2).

## Test Environment Setup

APKiD uses pytest as its primary testing framework, along with several pytest plugins. The test dependencies are defined in `setup.py` and can be installed using pip:

```bash
pip install -e .[test]
```

This command installs the following test dependencies:

| Dependency | Purpose |
|------------|---------|
| pytest | Main testing framework |
| pytest-cov | Code coverage reporting |
| pytest-factoryboy | Factory fixtures for testing |
| pytest-flask | Flask integration testing |
| pytest-runner | Test runner for pytest |
| tox | Multi-environment testing |
| delayed-assert | Deferred assertions |
| mock | Mocking functionality |
| factory_boy | Test object creation |

Sources: [setup.py:59-69]()

## Test Fixtures and Utilities

APKiD provides several pytest fixtures defined in `conftest.py` to facilitate testing:

```mermaid
graph TD
    fixtures["Test Fixtures"] --> rm["rules_manager"]
    fixtures --> opt["options"]
    fixtures --> rules["rules"]
    fixtures --> scanner["scanner"]
    
    rm -->|"returns"| RulesManager["RulesManager instance"]
    opt -->|"returns"| Options["Options instance"]
    rules -->|"returns"| YaraRules["yara.Rules with dummy rule"]
    scanner -->|"depends on"| rules
    scanner -->|"depends on"| opt
    scanner -->|"returns"| Scanner["Scanner instance"]
```

Sources: [tests/conftest.py:35-52]()

Additional helper functions in `factories.py` assist with creating test objects:

```mermaid
graph TD
    helpers["Factory Helper Functions"] --> load_data["load_data()"]
    helpers --> make_zip["make_zip()"]
    helpers --> make_temp_zip["make_temp_zip()"]
    helpers --> make_temp_file["make_temp_file()"]
    
    load_data -->|"loads"| test_data["Test data from files"]
    make_zip -->|"creates"| memory_zip["In-memory ZIP file"]
    make_temp_zip -->|"creates"| temp_zip["Temporary ZIP file"]
    make_temp_file -->|"creates"| temp_file["Temporary file"]
    
    make_temp_zip -->|"uses"| make_zip
```

Sources: [tests/factories.py:35-70]()

## Test Suites

APKiD includes two main test suites:

### Scanner Tests

The scanner tests in `test_scanner.py` verify the functionality of the APKiD scanner, focusing on:

1. Scanning a simple ZIP file
2. Handling unscannable files
3. Scanning a ZIP containing a DEX file
4. Handling of nested ZIP files with depth control

```mermaid
flowchart TD
    scanner_tests["Scanner Tests"] --> test_dummy_zip["test_scan_with_dummy_zip()"]
    scanner_tests --> test_unscannable["test_scan_with_unscannable_file()"]
    scanner_tests --> test_zip_dex["test_scan_with_zip_with_dex()"]
    scanner_tests --> test_nested["test_scan_with_nested_zips()"]
    
    test_dummy_zip -->|"creates"| temp_zip["Temporary ZIP"]
    test_dummy_zip -->|"scans"| scanner["Scanner.scan_file()"]
    test_dummy_zip -->|"verifies"| results["Results contain file"]
    
    test_nested -->|"tests"| scan_depth["Scan depth functionality"]
    test_nested -->|"verifies"| nested_results["Results from nested ZIPs"]
```

Sources: [tests/test_scanner.py:31-85]()

### Rules Tests

The rules tests in `test_rules.py` verify:

1. Proper compilation of YARA rules
2. Rule quality through linting checks (warnings for missing tags, descriptions, and reference samples)

```mermaid
flowchart TD
    rules_tests["Rules Tests"] --> test_compile["test_rules_compile()"]
    rules_tests --> test_lint["test_lint_rules()"]
    
    test_compile -->|"verifies"| compilation["Rules compile without errors"]
    
    test_lint -->|"checks for"| missing_tags["Missing tags"]
    test_lint -->|"checks for"| missing_desc["Missing descriptions"]
    test_lint -->|"checks for"| missing_samples["Missing reference samples"]
```

Sources: [tests/test_rules.py:30-45]()

## Running Tests

To run the APKiD test suite, use one of the following commands:

```bash
# Run tests with pytest
pytest

# Run tests with code coverage
pytest --cov=apkid

# Run tests with tox (multiple Python environments)
tox
```

The test suite uses temporary files and fixtures to avoid reliance on external resources, making tests reproducible and reliable.

## Writing New Tests

When writing new tests for APKiD, follow these guidelines:

1. Place test files in the `tests/` directory with a filename prefixed by `test_`
2. Use existing fixtures from `conftest.py` when possible
3. For creating test data, use the utility functions in `factories.py`
4. Write tests that are independent and can run in isolation
5. Maintain test coverage by adding tests for new features or bug fixes

A typical test for a new feature might look like:

```python
def test_new_feature(scanner):
    # Use factories to create test data
    with make_temp_file(b'test data') as temp_file:
        # Test the feature
        results = scanner.some_new_function(temp_file.name)
        
    # Assert expected outcomes
    assert expected_value in results
```

Sources: [tests/test_scanner.py:31-85](), [tests/factories.py:35-70]()

## Test Data Management

Test data can be loaded using the `load_data` function from `factories.py`, which retrieves files from the `tests/data` directory. This function supports loading both text and JSON data.

For complex test scenarios requiring special file structures (like APKs, DEX files, etc.), the factory functions allow creating these structures programmatically. This approach makes tests more readable and maintainable than using pre-made binary test files.

Sources: [tests/factories.py:35-43]()

---

# Page: Licensing

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.COMMERCIAL](LICENSE.COMMERCIAL)
- [LICENSE.GPL](LICENSE.GPL)
- [README.md](README.md)
- [apkid/__init__.py](apkid/__init__.py)

</details>



This document details the licensing options available for APKiD, explaining how the dual licensing model works and how to determine which license is appropriate for your use case. The licensing information is essential for both users and contributors to understand the terms under which APKiD can be used, modified, and distributed.

## Overview of APKiD's Dual License Model

APKiD employs a dual licensing model, offering users the flexibility to choose between a commercial license and the GNU General Public License (GPL) v3.0. The choice of license depends on the intended use and the nature of the project in which APKiD is being incorporated.

```mermaid
flowchart TD
    APKiD["APKiD Software"] --> DualLicense["Dual License Model"]
    DualLicense --> Commercial["Commercial License"]
    DualLicense --> GPL["GNU GPL v3.0"]
    
    Commercial --> ClosedSource["For Closed Source Projects"]
    GPL --> OpenSource["For Open Source Projects"]
    
    ClosedSource --> CommercialTerms["- Perpetual and royalty-free\n- Binary distribution allowed\n- Modification allowed\n- No source redistribution"]
    OpenSource --> GPLTerms["- Free to use, modify, distribute\n- Source code must be available\n- Derivative works must be GPL\n- No additional restrictions"]
```

Sources: [README.md:83-87](), [LICENSE.COMMERCIAL:1-7](), [apkid/__init__.py:10-25]()

## Commercial License

The commercial license is designed for users who want to integrate APKiD into proprietary or closed-source applications without the obligation to release their source code under GPL.

### Key Terms of the Commercial License

| Term | Description |
|------|-------------|
| Duration | Perpetual |
| Fee Structure | Royalty-free (after initial purchase) |
| Distribution Rights | Can distribute APKiD binary and modifications |
| Source Code | No source code redistribution allowed |
| Support | Contact RedNaga for support options |

### Commercial License Applicability

The commercial license is most appropriate for:
- Commercial products that cannot comply with GPL requirements
- Closed-source applications where source code cannot be shared
- Organizations that need legal certainty for commercial use

To obtain a commercial license, contact: rednaga@protonmail.com

Sources: [LICENSE.COMMERCIAL:1-7](), [apkid/__init__.py:10-16]()

## GNU General Public License v3.0

The GPL license option allows the use of APKiD in open-source projects, provided that the terms of the GPL are respected.

### Key Terms of the GPL License

| Term | Description |
|------|-------------|
| Freedom to Use | Can use the software for any purpose |
| Freedom to Study | Can examine and modify the source code |
| Freedom to Share | Can distribute copies to others |
| Freedom to Modify | Can distribute modified versions |
| Copyleft | Derivative works must also be licensed under GPL |
| Source Availability | Source code must be made available |

### GPL License Applicability

The GPL license is most appropriate for:
- Open-source projects
- Academic and research purposes
- Projects that can comply with GPL's requirements for source code availability

Sources: [LICENSE.GPL:1-620](), [apkid/__init__.py:18-25]()

## License Selection Process

When integrating APKiD into your project, you must determine which license is appropriate based on your specific use case and project requirements.

```mermaid
flowchart TD
    Start["Start: Need to use APKiD"] --> Question1["Is your project open source?"]
    
    Question1 -->|"Yes"| Question2["Can you comply with GPL requirements?"]
    Question1 -->|"No"| CommercialPath["Consider Commercial License"]
    
    Question2 -->|"Yes"| GPLPath["Use GPL License"]
    Question2 -->|"No"| CommercialPath
    
    GPLPath --> GPLCompliance["Ensure compliance:\n- Include LICENSE.GPL\n- Make source available\n- Maintain copyright notices"]
    
    CommercialPath --> Contact["Contact RedNaga:\nrednaga@protonmail.com"]
    Contact --> CommercialAgreement["Obtain Commercial License Agreement"]
    CommercialAgreement --> CommercialCompliance["Ensure compliance with\ncommercial license terms"]
```

Sources: [README.md:83-87](), [LICENSE.COMMERCIAL:1-7](), [LICENSE.GPL:1-620]()

## Licensing in the Codebase

The APKiD codebase itself contains licensing information in various files. The most prominent are the license files themselves and the license declaration in the Python code.

```mermaid
graph TD
    Project["APKiD Project"] --> Files["Source Files"]
    Project --> LicenseFiles["License Files"]
    
    LicenseFiles --> CommercialLicense["LICENSE.COMMERCIAL"]
    LicenseFiles --> GPLLicense["LICENSE.GPL"]
    
    Files --> InitFile["apkid/__init__.py"]
    
    InitFile --> LicenseDeclaration["__license__ = 'GPL & Commercial'"]
    InitFile --> CopyrightNotice["Copyright (C) 2023 RedNaga"]
    InitFile --> LicenseHeader["License explanation header"]
```

Sources: [README.md:83-87](), [apkid/__init__.py:1-32]()

## License Compliance Guidelines

### For GPL License Users

1. **Source Code Availability**: If you distribute APKiD as part of your project, you must make the source code available to recipients.
2. **License Inclusion**: Include a copy of the LICENSE.GPL file with your distribution.
3. **Copyright Notices**: Maintain all copyright notices in the source code.
4. **Modifications**: Clearly indicate any modifications made to the original code.
5. **Derivative Works**: Ensure that derivative works are also licensed under GPL v3.0.

### For Commercial License Users

1. **License Agreement**: Adhere to all terms specified in your commercial license agreement.
2. **No Source Redistribution**: Do not redistribute the source code of APKiD.
3. **Copyright Notices**: Maintain all copyright notices in the binary distributions.
4. **Modification Rights**: You may modify APKiD for internal use and distribute the modified binary.

Sources: [LICENSE.GPL:154-178](), [LICENSE.COMMERCIAL:1-7]()

## Obtaining a License

### GPL License
The GPL license is automatically granted to anyone who obtains a copy of APKiD, provided they comply with the terms of the license. The complete text of the GPL v3.0 license is available in the [LICENSE.GPL]() file in the repository.

### Commercial License
To obtain a commercial license for APKiD, contact RedNaga directly at rednaga@protonmail.com. Commercial licenses are negotiated individually based on specific use cases and requirements.

Sources: [README.md:83-87](), [LICENSE.COMMERCIAL:1-7]()

## Relationship to System Architecture

The licensing model applies to the entire APKiD system, including all components shown in the system architecture diagram:

```mermaid
graph TD
    APKiD["APKiD System"] --> Components["Core Components"]
    Components --> Scanner["Scanner Engine"]
    Components --> RulesSystem["YARA Rules System"]
    Components --> CLI["Command Line Interface"]
    Components --> OutputFormatter["Output Formatter"]
    
    RulesSystem --> RuleTypes["Rule Types"]
    RuleTypes --> APKRules["APK Rules"]
    RuleTypes --> DEXRules["DEX Rules"]
    RuleTypes --> ELFRules["ELF Rules"]
    RuleTypes --> OtherRules["Other Rules"]
    
    License["Dual License Model"] --- APKiD
    License --> GPL["GPL v3.0"]
    License --> Commercial["Commercial"]
```

Sources: [README.md:83-87](), [apkid/__init__.py:1-32]()

## Historical Context

The dual licensing model has been part of APKiD since its public release. This approach allows RedNaga to maintain the project as both an open-source tool for the security community and a commercial product for enterprise users.

The copyright notice in the source code currently indicates ownership by RedNaga with a copyright year of 2023, with the copyright extending to 2025 according to the `__copyright__` variable in [apkid/__init__.py:32]().

Sources: [apkid/__init__.py:1-32]()