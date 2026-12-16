<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-floss · page 8 Command Line Interface · fetched 2026-11-16 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [doc/installation.md](doc/installation.md)
- [doc/test.md](doc/test.md)
- [doc/theory.md](doc/theory.md)
- [doc/usage.md](doc/usage.md)
- [floss/main.py](floss/main.py)
- [floss/utils.py](floss/utils.py)
- [scripts/README.md](scripts/README.md)
- [tests/fixtures.py](tests/fixtures.py)
- [tests/test_cli_args.py](tests/test_cli_args.py)
- [tests/test_main.py](tests/test_main.py)

</details>



This document provides detailed information about the FLARE-FLOSS command line interface (CLI), which allows users to extract obfuscated strings from binary files. This page covers all available command-line arguments, usage patterns, and common workflows for effective use of FLOSS. For information about the underlying string extraction mechanisms, see [String Extraction System](#4).

## Overview

FLOSS CLI provides access to the tool's core functionality through a comprehensive set of command-line arguments. The CLI is designed to be simple for basic use cases while offering extensive customization options for advanced scenarios.

The basic usage pattern is:

```
floss [options] sample.exe
```

Sources: [floss/main.py:510-836]()

## CLI Structure

The command line interface is organized into several logical argument groups for better organization and usability.

```mermaid
flowchart TD
    subgraph "FLOSS Command Line Interface"
        direction TB
        Entry["floss command"] --> Parser["Argument Parser"]
        
        Parser --> Core["Core Arguments"]
        Parser --> Analysis["Analysis Arguments"]
        Parser --> Advanced["Advanced Arguments"]
        Parser --> Output["Rendering Arguments"]
        Parser --> Logging["Logging Arguments"]
        
        Core --> |"sample.exe"| Sample["Sample File"]
        Core --> |"-n/--minimum-length"| MinLength["Minimum String Length"]
        
        Analysis --> |"--no"| DisableTypes["Disable String Types"]
        Analysis --> |"--only"| EnableTypes["Enable Only Specific Types"]
        
        Advanced --> |"-f/--format"| Format["File Format"]
        Advanced --> |"--language"| Language["Language Selection"]
        Advanced --> |"--functions"| Functions["Specific Functions"]
        Advanced --> |"--signatures"| Signatures["Signature Files"]
        
        Output --> |"-j/--json"| JSON["JSON Output"]
        Output --> |"-v/--verbose"| Verbose["Verbose Output"]
        
        Logging --> |"-d/--debug"| Debug["Debug Level"]
        Logging --> |"-q/--quiet"| Quiet["Quiet Mode"]
        Logging --> |"--color"| Color["Color Output"]
    end
```

Sources: [floss/main.py:101-325]()

## Core Arguments

The core arguments define the basic operation of FLOSS:

| Argument | Description | Default Value |
|----------|-------------|---------------|
| `sample` | Path to the binary file to analyze | Required |
| `-n, --minimum-length` | Minimum string length to extract | 4 |
| `-h` | Show basic help information | - |
| `-H` | Show advanced help information | - |

Sources: [floss/main.py:166-179]()

## Analysis Arguments

Analysis arguments control which string types FLOSS will extract:

| Argument | Description | Example |
|----------|-------------|---------|
| `--no` | Disable extraction of specified string types | `--no static decoded` |
| `--only` | Only extract specified string types | `--only stack tight` |

Available string types:
- `static`: Standard ASCII and UTF-16LE strings
- `stack`: Strings constructed on the stack at runtime
- `tight`: Special form of stack strings
- `decoded`: Strings decoded by functions

Sources: [floss/main.py:182-199](), [floss/main.py:86-90]()

## Advanced Arguments

Advanced arguments provide additional control over FLOSS's behavior:

| Argument | Description | Default |
|----------|-------------|---------|
| `-f, --format` | Specify file format | `auto` |
| `--language` | Use language-specific extraction | Auto-detect |
| `-l, --load` | Load from existing FLOSS results | - |
| `--functions` | Only analyze specified functions | All functions |
| `--disable-progress` | Disable progress bars | Progress enabled |
| `--signatures` | Path to signature files | Embedded signatures |
| `-L, --large-file` | Allow processing large files | Limited to ~100MB |

Sources: [floss/main.py:201-294]()

### File Format Options

The `--format` argument accepts the following values:

| Format | Description |
|--------|-------------|
| `auto` | Detect file type automatically (default) |
| `pe` | Windows PE executable |
| `sc32` | 32-bit shellcode |
| `sc64` | 64-bit shellcode |

Sources: [floss/main.py:202-214]()

### Language Support

The `--language` argument can be used to specify language-specific extraction:

| Language Value | Description |
|----------------|-------------|
| `go` | Binaries written in Go |
| `rust` | Binaries written in Rust |
| `none` | Disable language-specific extraction |

Sources: [floss/main.py:217-225]()

## Rendering Arguments

Rendering arguments control how FLOSS formats its output:

| Argument | Description | Default |
|----------|-------------|---------|
| `-j, --json` | Emit JSON instead of text | Text output |
| `-v, --verbose` | Enable verbose results | Normal verbosity |

Sources: [floss/main.py:296-304]()

## Logging Arguments

Logging arguments control how FLOSS logs its internal operations:

| Argument | Description | Default |
|----------|-------------|---------|
| `-d, --debug` | Enable debugging output on STDERR | No debug output |
| `-q, --quiet` | Disable all status output except errors | Status output enabled |
| `--color` | Control ANSI color codes in results | `auto` |

Sources: [floss/main.py:306-323]()

## Argument Processing

The following diagram illustrates how FLOSS processes command-line arguments:

```mermaid
flowchart TD
    Start["Command Execution"] --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> CheckConfig["Validate Configuration"]
    CheckConfig --> |"Valid"| SetupLogging["Setup Logging"]
    CheckConfig --> |"Invalid"| Error["Show Error Message"]
    Error --> Exit["Exit with Error"]
    
    SetupLogging --> LoadJSON{"-l/--load specified?"}
    
    LoadJSON --> |"Yes"| LoadResults["Load Existing Results"]
    LoadJSON --> |"No"| CreateNewDoc["Create New Result Document"]
    
    LoadResults --> |"Success"| RenderResults["Render Results"]
    LoadResults --> |"Failure"| LoadError["Show Error Message"]
    LoadError --> Exit
    
    CreateNewDoc --> ExtractStatic["Extract Static Strings"]
    ExtractStatic --> IdentifyLang["Identify Language"]
    IdentifyLang --> CheckSize["Check File Size"]
    
    CheckSize --> |"Too Large"| CheckLargeFlag["Check --large-file Flag"]
    CheckLargeFlag --> |"Not Set"| SizeError["Show Error Message"]
    SizeError --> Exit
    CheckLargeFlag --> |"Set"| LoadVivisect["Load Vivisect Workspace"]
    
    CheckSize --> |"Acceptable"| LoadVivisect
    
    LoadVivisect --> SelectFunctions["Select Functions to Analyze"]
    SelectFunctions --> AnalyzeStrings["Analyze Different String Types"]
    
    AnalyzeStrings --> |"static enabled"| ProcessStatic["Process Static Strings"]
    AnalyzeStrings --> |"stack enabled"| ProcessStack["Process Stack Strings"]
    AnalyzeStrings --> |"tight enabled"| ProcessTight["Process Tight Strings"]
    AnalyzeStrings --> |"decoded enabled"| ProcessDecoded["Process Decoded Strings"]
    
    ProcessStatic --> MergeResults["Merge Results"]
    ProcessStack --> MergeResults
    ProcessTight --> MergeResults
    ProcessDecoded --> MergeResults
    
    MergeResults --> RenderResults
    RenderResults --> |"JSON specified"| FormatJSON["Format as JSON"]
    RenderResults --> |"Text Output"| FormatText["Format as Text"]
    
    FormatJSON --> Print["Print Results"]
    FormatText --> Print
    Print --> EndSuccess["Exit with Success"]
```

Sources: [floss/main.py:510-836]()

## String Type Extraction Logic

The following diagram shows how FLOSS determines which string types to extract based on command-line arguments:

```mermaid
flowchart TD
    Start["String Type Determination"] --> CheckArgs["Check CLI Arguments"]
    
    CheckArgs --> |"--only specified"| UseOnly["Use Only Specified Types"]
    CheckArgs --> |"--no specified"| UseExcept["Use All Types Except Specified"]
    CheckArgs --> |"Default"| UseAll["Use All String Types"]
    
    UseOnly --> CreateAnalysis["Create Analysis Configuration"]
    UseExcept --> CreateAnalysis
    UseAll --> CreateAnalysis
    
    CreateAnalysis --> Static{"Extract Static?"}
    Static --> |"Yes"| ExtractStatic["Extract Static Strings"]
    Static --> |"No"| SkipStatic["Skip Static Strings"]
    
    ExtractStatic --> Stack{"Extract Stack?"}
    SkipStatic --> Stack
    
    Stack --> |"Yes"| ExtractStack["Extract Stack Strings"]
    Stack --> |"No"| SkipStack["Skip Stack Strings"]
    
    ExtractStack --> Tight{"Extract Tight?"}
    SkipStack --> Tight
    
    Tight --> |"Yes"| ExtractTight["Extract Tight Strings"]
    Tight --> |"No"| SkipTight["Skip Tight Strings"]
    
    ExtractTight --> Decoded{"Extract Decoded?"}
    SkipTight --> Decoded
    
    Decoded --> |"Yes"| ExtractDecoded["Extract Decoded Strings"]
    Decoded --> |"No"| SkipDecoded["Skip Decoded Strings"]
    
    ExtractDecoded --> CollectResults["Collect All Results"]
    SkipDecoded --> CollectResults
    
    CollectResults --> End["Return Results"]
```

Sources: [floss/main.py:558-563](), [floss/utils.py:470-476]()

## Usage Examples

### Basic Usage

Extract all string types from a binary:

```
floss malware.exe
```

### Selective String Type Extraction

Disable static string extraction:

```
floss --no static -- malware.exe
```

Note: The double dash (`--`) is used to separate the `--no` arguments from the input file path.

Only extract stack and tight strings:

```
floss --only stack tight -- malware.exe
```

Sources: [floss/main.py:133-142](), [doc/usage.md:25-62]()

### Output Control

Output results in JSON format:

```
floss -j malware.exe > results.json
```

Enable verbose output with function offsets:

```
floss -v malware.exe
```

Sources: [doc/usage.md:74-78]()

### Analyzing Shellcode

Analyze 32-bit shellcode:

```
floss -f sc32 shellcode.bin
```

Analyze 64-bit shellcode:

```
floss -f sc64 shellcode.bin
```

Sources: [doc/usage.md:153-160]()

### Language-Specific Analysis

Force extraction for a specific language:

```
floss --language go program.exe
```

Disable language-specific extraction:

```
floss --language none malware.exe
```

Sources: [floss/main.py:153-155]()

### Advanced Analysis

Analyze only specific functions (by address):

```
floss --functions 0x401000 0x401100 malware.exe
```

Sources: [floss/main.py:150-152]()

## Windows Context Menu Integration

FLOSS provides options to install or remove itself from the Windows Explorer right-click context menu:

```
floss --install-right-click-menu
floss --uninstall-right-click-menu
```

After installation, you can right-click on any file in Windows Explorer and select "Open with FLOSS" to analyze it.

Sources: [floss/main.py:275-294](), [floss/utils.py:50-103]()

## Result Processing

When FLOSS completes a string extraction analysis, it outputs the results in one of two formats depending on the command-line options:

1. **Text output** (default) - Human-readable text grouped by string type
2. **JSON output** (with `-j/--json`) - Machine-readable structured JSON format

The JSON format is particularly useful for integration with other tools and scripts.

```mermaid
flowchart TD
    Extraction["String Extraction"] --> CollectResults["Collect Results"]
    
    CollectResults --> ResultDoc["Create Result Document"]
    
    ResultDoc --> FormatChoice{"JSON Output?"}
    
    FormatChoice --> |"Yes"| JSONRender["Render as JSON"]
    FormatChoice --> |"No"| TextRender["Render as Text"]
    
    TextRender --> VerbosityCheck{"Verbose Mode?"}
    VerbosityCheck --> |"Yes"| DetailedText["Include Function Offsets & Details"]
    VerbosityCheck --> |"No"| BasicText["Basic String Output"]
    
    DetailedText --> ColorCheck{"Color Setting?"}
    BasicText --> ColorCheck
    
    ColorCheck --> |"auto/always"| ColoredOutput["ANSI Colored Output"]
    ColorCheck --> |"never"| PlainOutput["Plain Text Output"]
    
    JSONRender --> StructuredOutput["Structured JSON Document"]
    
    ColoredOutput --> FinalOutput["Final Output"]
    PlainOutput --> FinalOutput
    StructuredOutput --> FinalOutput
```

Sources: [floss/main.py:827-834]()

## Integration with Other Tools

The JSON output format (`-j/--json`) allows for easy integration with other reverse engineering tools:

```
floss -j malware.exe > results.json
```

This output can be used with specialized scripts to import FLOSS results into:
- IDA Pro
- Binary Ninja
- Ghidra
- x64dbg
- Radare2

Sources: [scripts/README.md:1-34]()

## Troubleshooting

### Common Errors

| Error | Possible Cause | Solution |
|-------|----------------|----------|
| "Functions not found" | Specified functions don't exist | Check function addresses |
| "File is too large" | Input file exceeds size limit | Use `-L/--large-file` flag |
| "Unsupported file format" | File type not recognized | Specify format with `-f` |
| "Failed to load workspace" | Problem with binary analysis | Check if file is valid |

### Performance Considerations

- Extracting decoded strings is the most time-consuming operation
- For large files, consider using `--only` to limit analysis types
- Using `--functions` to specify known decoding functions can improve performance 
- Language-specific extraction (Go, Rust) may take significant time for complex binaries

Sources: [floss/main.py:710-722](), [floss/main.py:625-646]()

---

