<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-floss · page 1 Overview · fetched 2026-11-16 -->

# Overview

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

</details>



FLARE Obfuscated String Solver (FLOSS) is an advanced static analysis tool that automatically extracts and deobfuscates strings from malware binaries. Developed by Mandiant's FLARE team, FLOSS goes beyond traditional string extraction utilities like `strings.exe` by discovering obfuscated strings that malware authors intentionally hide to evade detection and analysis.

For information about installation and setup, see [Installation and Setup](#2). For details on the string extraction system, see [String Extraction System](#4).

## Purpose and Problem Space

Malware authors commonly employ string obfuscation techniques to hide critical indicators like command and control domains, file paths, registry keys, and other configuration data. This obfuscation creates significant challenges for analysts:

1. Obfuscated strings don't appear in output from `strings.exe`
2. Manual extraction of these strings requires tedious reverse engineering
3. Decoding routines vary widely across malware families

FLOSS automates the extraction process by combining multiple analysis techniques to identify and decode these hidden strings, dramatically reducing analysis time and improving detection capabilities.

Sources: [README.md:9-36](), [doc/theory.md:3-42]()

## Types of Strings Extracted

FLOSS extracts four main categories of strings:

| String Type | Description |
|-------------|-------------|
| Static strings | Traditional ASCII and UTF-16LE strings directly visible in the binary |
| Stack strings | Strings constructed character-by-character on the stack at runtime |
| Tight strings | Special form of stack strings decoded within tight loops |
| Decoded strings | Strings processed through custom decoding/decryption routines |

Additionally, FLOSS provides language-specific string extraction for binaries written in:
- Go
- Rust
- .NET (partial support)

Sources: [floss/main.py:117-127](), [README.md:25-44]()

## System Architecture

FLOSS employs a pipeline architecture where each component focuses on a specific string extraction technique or supporting functionality.

### High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph "FLOSS Core"
        CLI["CLI Interface\n(floss/main.py)"]
        Analysis["Analysis Orchestration"]
        StringExtraction["String Extraction Pipeline"]
        ResultDoc["Result Document"]
        Renderers["Output Renderers"]
    end

    User([User]) --> CLI
    CLI --> Analysis
    Analysis --> StringExtraction
    StringExtraction --> ResultDoc
    ResultDoc --> Renderers
    Renderers --> Output([Output])

    subgraph "String Extraction Techniques"
        Static["Static String Extraction\n(utils.get_static_strings)"]
        Stack["Stack String Extraction\n(stackstrings.extract_stackstrings)"]
        Tight["Tight String Extraction\n(tightstrings.extract_tightstrings)"]
        Decoded["Decoded String Extraction\n(string_decoder.decode_strings)"]
        Language["Language-Specific Extraction"]
    end

    StringExtraction --> Static
    StringExtraction --> Stack
    StringExtraction --> Tight
    StringExtraction --> Decoded
    StringExtraction --> Language

    subgraph "Language Identification"
        LangID["Language Identification\n(language.identify)"]
        Go["Go String Extraction\n(language.go.extract)"]
        Rust["Rust String Extraction\n(language.rust.extract)"]
        DotNet[".NET Support\n(limited)"]
    end

    Language --> LangID
    LangID -->|Go detected| Go
    LangID -->|Rust detected| Rust
    LangID -->|.NET detected| DotNet
```

Sources: [floss/main.py:32-44](), [floss/main.py:579-706]()

## Key Components and Data Flow

The following diagram shows how data flows through FLOSS, from binary input to string extraction:

```mermaid
flowchart LR
    Input([Binary Input]) --> MainModule["floss/main.py"]
    
    MainModule --> Analysis["Analysis Configuration\n(StringType flags)"]
    
    Analysis -->|If enabled| StaticStrings["Static String Extraction\n(utils.get_static_strings)"]
    Analysis -->|If enabled| LanguageID["Language Identification\n(identify_language_and_version)"]
    Analysis -->|If enabled| VivWorkspace["Binary Analysis\n(load_vw)"]
    
    VivWorkspace --> FunctionID["Function Identification\n(select_functions)"]
    FunctionID --> DecodingFeatures["Decoding Feature Extraction\n(find_decoding_function_features)"]
    
    DecodingFeatures --> StackExtract["Stack String Extraction\n(extract_stackstrings)"]
    DecodingFeatures --> TightExtract["Tight String Extraction\n(extract_tightstrings)"]
    DecodingFeatures --> DecodedExtract["Decoded String Extraction\n(decode_strings)"]
    
    LanguageID -->|Go| GoStrings["Go String Extraction\n(go.extract.extract_go_strings)"]
    LanguageID -->|Rust| RustStrings["Rust String Extraction\n(rust.extract.extract_rust_strings)"]
    
    StaticStrings --> Results["Result Document"]
    StackExtract --> Results
    TightExtract --> Results
    DecodedExtract --> Results
    GoStrings --> Results
    RustStrings --> Results
    
    Results --> Render["Rendering\n(Text or JSON)"]
    Render --> Output([Output])
```

Sources: [floss/main.py:510-836](), [floss/utils.py:265-301]()

## String Extraction Process

### 1. Static Strings
FLOSS extracts visible strings from the binary file similar to the traditional `strings.exe` utility but with enhanced filtering to reduce false positives.

### 2. Language-Specific Extraction
FLOSS identifies the programming language used to create the binary and applies specialized extraction techniques for languages like Go and Rust.

### 3. Stack and Tight Strings
FLOSS uses emulation to capture strings that are constructed on the stack at runtime. This includes both regular stack strings and "tight strings" which are decoded within tight loops.

### 4. Decoded Strings
FLOSS uses heuristics to identify potential decoding functions, then:
1. Extracts function features to score candidate decoding routines
2. Selects top-scoring functions for emulation
3. Monitors memory during emulation to detect decoded strings

Sources: [floss/main.py:676-823]()

## Decoding Function Identification

FLOSS uses a feature-based approach to identify likely decoding functions:

```mermaid
flowchart TD
    Binary["Binary Analysis"] --> Functions["Function Identification"]
    Functions --> Features["Feature Extraction"]
    
    Features --> NonZeroXOR["Non-zeroing XOR"]
    Features --> MemWrites["Memory Writes"]
    Features --> Loops["Loops"]
    Features --> TightLoops["Tight Loops"]
    Features --> FuncCalls["Function Calls"]
    
    NonZeroXOR --> Scoring["Function Scoring"]
    MemWrites --> Scoring
    Loops --> Scoring
    TightLoops --> Scoring
    FuncCalls --> Scoring
    
    Scoring --> TopFuncs["Top Function Selection"]
    TopFuncs --> Emulation["Function Emulation"]
    Emulation --> MemDiff["Memory Differencing"]
    MemDiff --> StringExtract["String Extraction"]
```

Sources: [floss/main.py:752-809]()

## Command Line Interface

FLOSS provides a flexible command-line interface that allows analysts to control which string types are extracted:

```
floss malware.exe                 # Extract all string types
floss --no static -- malware.exe  # Skip static strings
floss --only stack tight -- file  # Only extract stack and tight strings
floss -j malware.exe              # Output in JSON format
```

The command-line arguments are processed in `floss/main.py` through the `make_parser` function, which defines all available options.

Sources: [floss/main.py:116-325](), [doc/usage.md:1-25]()

## Output Formats

FLOSS supports two primary output formats:

1. **Text output**: Human-readable format showing the extracted strings organized by type
2. **JSON output**: Machine-readable format for integration with other analysis tools

The JSON output can be used with provided scripts to import FLOSS results into other reverse engineering tools like IDA Pro, Ghidra, Binary Ninja, and x64dbg.

Sources: [floss/main.py:826-836](), [scripts/README.md:1-34]()

## Integration with Reverse Engineering Tools

FLOSS can be integrated with multiple reverse engineering platforms through scripts that import its results:

```mermaid
flowchart LR
    FLOSS["FLOSS Analysis"] -->|JSON output| Results["Results JSON"]
    
    Results --> IDAScript["IDA Pro Script"]
    Results --> GhidraScript["Ghidra Script"]
    Results --> BNScript["Binary Ninja Script"]
    Results --> X64dbgDB["x64dbg Database"]
    
    IDAScript --> IDA["IDA Pro"]
    GhidraScript --> Ghidra["Ghidra"]
    BNScript --> BN["Binary Ninja"]
    X64dbgDB --> X64dbg["x64dbg"]
```

Sources: [scripts/README.md:3-33]()

## Summary

FLOSS provides a powerful, automated solution for extracting obfuscated strings from malware, reducing the time and effort required for initial malware analysis. By combining multiple string extraction techniques with language-specific analysis, FLOSS gives analysts a comprehensive view of strings that malware authors attempt to hide.

---

