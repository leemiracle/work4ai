# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [doc/installation.md](doc/installation.md)
- [doc/test.md](doc/test.md)
- [doc/theory.md](doc/theory.md)
- [doc/usage.md](doc/usage.md)
- [floss/version.py](floss/version.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/README.md](scripts/README.md)
- [tests/test_buf_filled_with.py](tests/test_buf_filled_with.py)
- [tests/test_memdiff.py](tests/test_memdiff.py)

</details>



This document provides detailed instructions for installing and setting up FLARE-FLOSS (FLARE Obfuscated String Solver), a tool designed to automatically extract obfuscated strings from malware binaries. For information about using FLOSS after installation, see [Command Line Interface](#8).

## Installation Methods Overview

FLARE-FLOSS can be installed in three different ways, depending on your needs:

```mermaid
flowchart TD
    User["User"] --> Decision{"Choose Installation Method"}
    
    Decision --> Method1["Method 1: Standalone Executable"]
    Decision --> Method2["Method 2: Python Package"]
    Decision --> Method3["Method 3: Source Code"]
    
    Method1 --> Download["Download prebuilt binary from GitHub releases"]
    Method2 --> PipInstall["Install via pip: 'pip install flare-floss'"]
    Method3 --> GitClone["Clone repository and install in development mode"]
    
    Download --> Ready1["Ready to use\nNo dependencies needed"]
    PipInstall --> Ready2["Ready to use\nAs Python module or CLI tool"]
    GitClone --> DevSetup["Install development dependencies\nand set up pre-commit hooks"]
    DevSetup --> Ready3["Ready for development\nand contribution"]
    
    style Method1 stroke-width:2px
    style Method2 stroke-width:2px
    style Method3 stroke-width:2px
```

Sources: [doc/installation.md:4-10](), [README.md:46-51]()

## System Requirements

Before installing FLARE-FLOSS, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Python Version | Python 3.10 or newer |
| Operating System | Windows, macOS, or Linux (standalone executables available for all platforms) |
| Disk Space | Minimal (~20MB for standalone binary, ~100MB with dependencies for dev setup) |

Sources: [pyproject.toml:34](), [doc/installation.md:35-36]()

## Method 1: Using FLOSS Standalone

The simplest way to use FLOSS is to download a prebuilt standalone executable.

### Download and Installation

1. Visit the [GitHub releases page](https://github.com/mandiant/flare-floss/releases)
2. Download the appropriate executable for your platform:
   - `floss.exe` for Windows
   - `floss` for Linux
   - `floss_macos` for macOS
3. (Optional) Place the executable in a directory that's in your system's PATH

### Platform-Specific Considerations

#### macOS

On macOS Catalina or newer, Gatekeeper will block execution of the standalone binary by default. To resolve this:

1. Try to execute the binary in terminal once (it will be blocked)
2. Go to System Preferences → Security & Privacy → General
3. Click "Allow anyway" for the FLOSS application

Sources: [doc/installation.md:12-26]()

## Method 2: Using FLOSS as a Python Library

If you want to use FLOSS as a Python library in your own scripts or integrate it into other tools, you can install it via pip.

```mermaid
flowchart LR
    Start["Python ≥ 3.10"] --> PipInstall["pip install flare-floss"]
    PipInstall --> Use["Use in Python scripts\nor via command line"]
    Use --> Script["import floss\n...\nstrings = floss.extract_strings(binary)"]
    Use --> CLI["floss malware.exe"]
    
    style Start stroke-width:2px
    style PipInstall stroke-width:2px
```

### Installation Steps

1. Ensure you have Python 3.10 or newer installed
2. Install FLOSS using pip:
   ```
   pip install flare-floss
   ```
3. Verify the installation by running:
   ```
   floss --version
   ```

### Using FLOSS in Python Scripts

Once installed, you can import and use FLOSS in your Python scripts:

```python
import floss
# Use FLOSS functionality in your scripts
```

Sources: [doc/installation.md:28-57](), [pyproject.toml:34]()

## Method 3: Installing from Source Code

If you want to contribute to FLOSS or modify its source code, you should install it from source.

```mermaid
flowchart TD
    Clone["git clone https://github.com/mandiant/flare-floss.git"] --> InstallDeps["Install dependencies:\npip install -r requirements.txt"]
    InstallDeps --> InstallEditable["Install in editable mode:\npip install -e /path/to/floss"]
    InstallEditable --> DevMode["Development mode:\npip install -e /path/to/floss[dev]"]
    DevMode --> PreCommit["Set up pre-commit hooks:\npre-commit install"]
    PreCommit --> Ready["Ready for development"]
    
    style Clone stroke-width:2px
    style InstallDeps stroke-width:2px
```

### Cloning the Repository

```
git clone https://github.com/mandiant/flare-floss.git /local/path/to/src
```

For including test files:
```
git clone --recurse-submodules https://github.com/mandiant/flare-floss.git /local/path/to/src
```

### Installing Dependencies

Install the pinned dependencies from `requirements.txt`:

```
pip install -r requirements.txt
```

### Installing in Editable Mode

Install FLOSS in editable mode, which allows you to modify the code and see changes immediately:

```
pip install -e /local/path/to/src
```

### Development Dependencies

To install all testing and development dependencies:

```
pip install -e /local/path/to/src[dev]
```

Sources: [doc/installation.md:59-102](), [pyproject.toml:121-135]()

## Development Tools and Best Practices

FLOSS uses several tools to ensure code quality:

| Tool | Purpose |
|------|---------|
| pre-commit | Automatically runs linters before committing |
| black | Code formatter |
| isort | Import sorter |
| mypy | Type checker |
| pytest | Testing framework |

### Setting Up Pre-commit Hooks

```
pre-commit install --hook-type pre-commit
pre-commit install --hook-type pre-push
```

### Running Tests

To verify your installation and ensure everything works correctly, run the tests:

```
pytest
```

Sources: [doc/installation.md:115-148](), [pyproject.toml:121-135](), [doc/test.md:5-9]()

## Building Standalone Executables

If you want to build a standalone executable from your modified source code:

1. Install pyinstaller:
   ```
   pip install pyinstaller
   ```
   
2. Build the standalone executable:
   ```
   pyinstaller .github/pyinstaller/floss.spec
   ```
   
3. The resulting executable will be located in the `./dist/` directory

Sources: [doc/installation.md:150-168](), [pyproject.toml:136-140]()

## FLOSS Dependencies

FLOSS depends on several Python packages to function properly:

```mermaid
flowchart TD
    FLOSS["flare-floss"] --> Core["Core Dependencies"]
    FLOSS --> Optional["Optional Dependencies"]
    
    Core --> Tabulate["tabulate ≥ 0.9"]
    Core --> Pydantic["pydantic ≥ 2"]
    Core --> Tqdm["tqdm ≥ 4"]
    Core --> Halo["halo ≥ 0.0.31"]
    Core --> Rich["rich ≥ 13"]
    Core --> Pefile["pefile ≥ 2022.5.30"]
    Core --> Binary2strings["binary2strings ≥ 0.1"]
    
    Core --> VivUtils["viv-utils[flirt] ≥ 0.7.9"]
    Core --> Vivisect["vivisect ≥ 1.1.1"]
    Core --> Dncil["dncil ≥ 1.0.2"]
    
    Core --> Networkx["networkx ≥ 3"]
    
    Optional --> Dev["Development Tools"]
    Dev --> Pytest["pytest == 8.3.3"]
    Dev --> Black["black == 24.10.0"]
    Dev --> Isort["isort == 5.13.2"]
    Dev --> Mypy["mypy == 1.14.0"]
    
    Optional --> Build["Build Tools"]
    Build --> Pyinstaller["pyinstaller == 6.11.1"]
    
    style FLOSS stroke-width:2px
    style Core stroke-width:2px
```

Sources: [pyproject.toml:46-105](), [requirements.txt:1-61]()

## Verifying Installation

After installation, verify that FLOSS works correctly by running:

```
floss --version
```

This should display the current version, confirming that the installation was successful. The current version of FLOSS is `3.1.1`.

For a more thorough test, try running FLOSS on a sample file:

```
floss -h
```

This should display the help information, showing that FLOSS is properly installed and functional.

Sources: [floss/version.py:16]()

## Troubleshooting Common Issues

### Python Version Issues

If you encounter an error about Python version compatibility, ensure you're using Python 3.10 or newer:

```
python --version
```

### MacOS Execution Issues

If you can't run the standalone binary on macOS due to Gatekeeper, try running:

```
xattr -d com.apple.quarantine /path/to/floss_macos
```

### Installation Permission Issues

If you encounter permission errors during installation, try using:

```
pip install --user flare-floss
```

Or on Unix-like systems:

```
sudo pip install flare-floss
```

Sources: [doc/installation.md:24-26]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/api_hooks.py](floss/api_hooks.py)
- [floss/const.py](floss/const.py)
- [floss/decoding_manager.py](floss/decoding_manager.py)
- [floss/features/extract.py](floss/features/extract.py)
- [floss/function_argument_getter.py](floss/function_argument_getter.py)
- [floss/identify.py](floss/identify.py)
- [floss/main.py](floss/main.py)
- [floss/render/default.py](floss/render/default.py)
- [floss/render/json.py](floss/render/json.py)
- [floss/results.py](floss/results.py)
- [floss/string_decoder.py](floss/string_decoder.py)
- [floss/tightstrings.py](floss/tightstrings.py)
- [floss/utils.py](floss/utils.py)

</details>



This document describes the overall architecture of FLARE-FLOSS (FireEye Labs Obfuscated String Solver), including its major components, data flow, and how these components interact to extract obfuscated strings from binary files. For specific implementation details about individual string extraction techniques, see [String Extraction System](#4).

## Overview

FLARE-FLOSS is designed with a modular architecture that enables the extraction of four main types of strings:
1. Static strings: directly readable ASCII and UTF-16LE strings in the binary
2. Stack strings: strings constructed on the stack at runtime
3. Tight strings: special form of stack strings, decoded in tight loops
4. Decoded strings: strings created by runtime decoding functions

The system also has specialized support for language-specific string extraction from binaries written in Go, Rust, and preliminary support for .NET.

```mermaid
graph TB
    subgraph "FLOSS Core Architecture"
        CLI["CLI Interface<br/>main.py"]
        BinaryProcessor["Binary Processor"]
        AnalysisEngine["Analysis Engine"]
        StringExtractors["String Extractors"]
        ResultsManager["Results Manager"]
        OutputRenderers["Output Renderers"]
        
        CLI --> BinaryProcessor
        BinaryProcessor --> AnalysisEngine
        AnalysisEngine --> StringExtractors
        StringExtractors --> ResultsManager
        ResultsManager --> OutputRenderers
        
        subgraph "Analysis Engine"
            VivisectWorkspace["Vivisect Workspace"]
            LangDetector["Language Detector"]
            FunctionAnalyzer["Function Analyzer"]
            DecodingIdentifier["Decoding Function Identifier"]
            
            VivisectWorkspace --> LangDetector
            VivisectWorkspace --> FunctionAnalyzer
            FunctionAnalyzer --> DecodingIdentifier
        end
        
        subgraph "String Extractors"
            StaticExtractor["Static String Extractor"]
            StackExtractor["Stack String Extractor"]
            TightExtractor["Tight String Extractor"]
            DecodingExtractor["Decoding String Extractor"]
            LangExtractor["Language-Specific Extractor"]
            
            LangDetector -.-> LangExtractor
            DecodingIdentifier -.-> DecodingExtractor
        end
    end
```

Sources: [floss/main.py](), [floss/utils.py](), [floss/string_decoder.py](), [floss/stackstrings.py](), [floss/tightstrings.py]()

## Core Components

### Main Orchestrator (main.py)

The `main.py` module orchestrates the entire FLOSS workflow. It processes command-line arguments, initializes components, manages the analysis, and coordinates the output rendering.

Key responsibilities include:
- Parsing command-line arguments
- Loading the binary file
- Configuring the analysis based on user options
- Initializing the Vivisect workspace
- Detecting the programming language of the binary
- Orchestrating string extraction
- Collecting and formatting results

Sources: [floss/main.py:510-836]()

### Analysis Engine

The Analysis Engine is responsible for examining the binary and identifying potential string decoding functions. It consists of several key components:

1. **Vivisect Workspace**: Provides disassembly and program analysis capabilities
2. **Language Detector**: Identifies the programming language of the binary
3. **Function Analyzer**: Analyzes functions to extract features
4. **Decoding Function Identifier**: Identifies potential string decoding routines

```mermaid
graph TD
    subgraph "Analysis Engine Details"
        BinaryFile["Binary File"]
        VivisectWorkspace["Vivisect Workspace<br/>(load_vw)"]
        LangDetector["Language Detector<br/>(identify_language_and_version)"]
        FunctionAnalyzer["Function Analyzer<br/>(find_decoding_function_features)"]
        DecodingIdentifier["Decoding Identifier<br/>(get_top_functions)"]
        
        BinaryFile --> VivisectWorkspace
        VivisectWorkspace --> LangDetector
        VivisectWorkspace --> FunctionAnalyzer
        FunctionAnalyzer --> DecodingIdentifier
        
        subgraph "Function Analysis"
            ExtractFeatures["Extract Features<br/>(extract_function_features)"]
            CalculateScores["Calculate Scores<br/>(get_function_score_weighted)"]
            
            ExtractFeatures --> CalculateScores
        end
        
        FunctionAnalyzer --> ExtractFeatures
    end
```

Sources: [floss/main.py:416-456](), [floss/identify.py:128-200](), [floss/language/identify.py]()

### String Extraction Subsystem

FLOSS employs multiple extraction techniques to find different types of strings:

1. **Static String Extractor**: Extracts strings directly from the binary file
2. **Stack String Extractor**: Identifies strings constructed on the stack during function execution
3. **Tight String Extractor**: Specializes in finding strings created in tight loops
4. **Decoding String Extractor**: Emulates potential decoding functions to extract decoded strings
5. **Language-Specific Extractors**: Specialized extractors for Go, Rust, and other languages

```mermaid
graph LR
    subgraph "String Extraction System"
        Binary["Binary File"]
        
        subgraph "Extraction Techniques"
            Static["Static String Extraction<br/>(get_static_strings)"]
            Stack["Stack String Extraction<br/>(extract_stackstrings)"]
            Tight["Tight String Extraction<br/>(extract_tightstrings)"]
            Decoded["Decoded String Extraction<br/>(decode_strings)"]
            LangSpecific["Language-Specific Extraction"]
        end
        
        Binary --> Static
        Binary --> Stack
        Binary --> Tight
        Binary --> Decoded
        Binary --> LangSpecific
        
        subgraph "Decoded String Extraction Details"
            DecodingIdentify["Identify Decoders<br/>(get_top_functions)"]
            DecodingEmulate["Emulate Functions<br/>(emulate_function)"]
            DecodingExtract["Extract Strings<br/>(extract_delta_bytes)"]
            
            DecodingIdentify --> DecodingEmulate
            DecodingEmulate --> DecodingExtract
        end
        
        Decoded --> DecodingIdentify
    end
```

Sources: [floss/string_decoder.py:138-189](), [floss/main.py:675-822]()

### Emulation System

The emulation system is a central component for dynamic string extraction techniques. It uses CPU emulation to trace execution and monitor memory changes.

Key components:
- **Emulator**: Based on Vivisect's emulator with customizations
- **Emulator Driver**: Controls emulation execution flow
- **API Hooks**: Simulates API behavior during emulation
- **Decoding Manager**: Manages emulation of potential decoding functions
- **Memory Monitors**: Tracks memory changes during emulation

```mermaid
graph TB
    subgraph "Emulation System"
        EmulatorInit["Emulator Initialization<br/>(make_emulator)"]
        EmulationDriver["Emulation Driver<br/>(DebuggerEmulatorDriver)"]
        ApiHooks["API Hooks<br/>(defaultHooks)"]
        DeltaCollector["Delta Collector<br/>(DeltaCollectorHook)"]
        MemoryDiff["Memory Differencing<br/>(memdiff)"]
        
        EmulatorInit --> EmulationDriver
        EmulationDriver --> ApiHooks
        EmulationDriver --> DeltaCollector
        DeltaCollector --> MemoryDiff
        
        subgraph "API Hooks"
            MemAlloc["Memory Allocation<br/>(MemoryAllocationHook)"]
            MemFree["Memory Free<br/>(MemoryFreeHook)"]
            StringOps["String Operations<br/>(StrlenHook, MemcpyHook)"]
            ExitHandling["Exit/Exception<br/>(ExitExceptionHook)"]
        end
        
        ApiHooks --> MemAlloc
        ApiHooks --> MemFree
        ApiHooks --> StringOps
        ApiHooks --> ExitHandling
    end
```

Sources: [floss/utils.py:115-126](), [floss/decoding_manager.py:147-221](), [floss/api_hooks.py:48-435]()

### Results Processing

After extraction, FLOSS processes and organizes the results:

1. **Result Document**: Central data structure containing all extraction results
2. **Metadata**: Information about the analysis (runtime, binary details)
3. **Strings Collection**: Organized by string type
4. **Rendering System**: Formats results for output (text or JSON)

```mermaid
graph TD
    subgraph "Results and Rendering"
        StringResults["String Results"]
        ResultDocument["Result Document<br/>(ResultDocument)"]
        Renderer["Results Renderer"]
        Output["Output (Text/JSON)"]
        
        StringResults --> ResultDocument
        ResultDocument --> Renderer
        Renderer --> Output
        
        subgraph "Result Document Structure"
            Metadata["Metadata"]
            Analysis["Analysis Configuration"]
            Strings["Strings Collections"]
            
            Metadata --- Analysis
            Analysis --- Strings
        end
        
        subgraph "Renderers"
            TextRenderer["Text Renderer<br/>(render/default.py)"]
            JSONRenderer["JSON Renderer<br/>(render/json.py)"]
        end
        
        Renderer --> TextRenderer
        Renderer --> JSONRenderer
    end
```

Sources: [floss/results.py:57-320](), [floss/render/default.py:330-380](), [floss/render/json.py:22-44]()

## Detailed Data Flow

The following diagram illustrates the complete data flow through the FLARE-FLOSS system, from binary input to final output:

```mermaid
flowchart TD
    subgraph "FLOSS Execution Flow"
        Input["Binary Input"]
        ParseArgs["Parse Arguments<br/>(make_parser)"]
        LoadBinary["Load Binary<br/>(load_vw)"]
        DetectLang["Detect Language<br/>(identify_language_and_version)"]
        
        Input --> ParseArgs
        ParseArgs --> LoadBinary
        LoadBinary --> DetectLang
        
        subgraph "String Extraction"
            Static["Extract Static Strings<br/>(get_static_strings)"]
            LangSpecific["Extract Language-Specific<br/>(language/go/extract.py, language/rust/extract.py)"]
            IdentifyDecoders["Identify Decoding Functions<br/>(find_decoding_function_features)"]
            StackStrings["Extract Stack Strings<br/>(extract_stackstrings)"]
            TightStrings["Extract Tight Strings<br/>(extract_tightstrings)"]
            DecodedStrings["Extract Decoded Strings<br/>(decode_strings)"]
        end
        
        DetectLang --> Static
        DetectLang --> LangSpecific
        DetectLang --> IdentifyDecoders
        
        IdentifyDecoders --> StackStrings
        IdentifyDecoders --> TightStrings
        IdentifyDecoders --> DecodedStrings
        
        subgraph "Results Processing"
            CollectResults["Collect Results<br/>(ResultDocument)"]
            RenderResults["Render Results<br/>(render)"]
            OutputResults["Output Results"]
        end
        
        Static --> CollectResults
        LangSpecific --> CollectResults
        StackStrings --> CollectResults
        TightStrings --> CollectResults
        DecodedStrings --> CollectResults
        
        CollectResults --> RenderResults
        RenderResults --> OutputResults
    end
```

Sources: [floss/main.py:510-836](), [floss/string_decoder.py:138-189](), [floss/results.py:222-227]()

## Key Classes and Data Structures

### Important Data Structures

1. **ResultDocument** - The main data container for all analysis results
   - Contains metadata, analysis configuration, and extracted strings
   - Used to organize and track all found strings

2. **String Types** - FLOSS uses specialized classes for different string types:
   - `StaticString`: Strings extracted directly from the binary
   - `StackString`: Strings constructed on the stack
   - `TightString`: Special form of stack strings
   - `DecodedString`: Strings created by decoding functions

3. **Analysis Configuration** - Controls which string types to extract
   - Allows enabling/disabling specific extraction techniques

```mermaid
classDiagram
    class ResultDocument {
        +Metadata metadata
        +Analysis analysis
        +Strings strings
    }
    
    class Metadata {
        +String file_path
        +String version
        +int imagebase
        +int min_length
        +Runtime runtime
        +String language
        +String language_version
    }
    
    class Analysis {
        +bool enable_static_strings
        +bool enable_stack_strings
        +bool enable_tight_strings
        +bool enable_decoded_strings
        +Functions functions
    }
    
    class Strings {
        +List~StackString~ stack_strings
        +List~TightString~ tight_strings
        +List~DecodedString~ decoded_strings
        +List~StaticString~ static_strings
        +List~StaticString~ language_strings
    }
    
    class StringBase {
        +String string
        +StringEncoding encoding
    }
    
    class StaticString {
        +String string
        +int offset
        +StringEncoding encoding
    }
    
    class StackString {
        +int function
        +String string
        +StringEncoding encoding
        +int program_counter
        +int stack_pointer
        +int original_stack_pointer
        +int offset
        +int frame_offset
    }
    
    class DecodedString {
        +int address
        +AddressType address_type
        +String string
        +StringEncoding encoding
        +int decoded_at
        +int decoding_routine
    }
    
    ResultDocument *-- Metadata
    ResultDocument *-- Analysis
    ResultDocument *-- Strings
    
    Strings *-- StaticString
    Strings *-- StackString
    Strings *-- DecodedString
    
    StringBase <|-- StaticString
    StringBase <|-- StackString
    StringBase <|-- DecodedString
```

Sources: [floss/results.py:57-227]()

### Emulation Components

1. **Emulator** - Provides CPU and memory emulation for dynamic analysis
   - Customized Vivisect emulator to handle specific needs

2. **Delta Collection** - Tracks memory changes during emulation
   - `Snapshot`: Captures memory state at a point in time
   - `Delta`: Compares before/after states to detect changes

3. **API Hooks** - Simulates API behavior during emulation
   - Mimics memory allocation, string operations, etc.

Sources: [floss/decoding_manager.py:72-222](), [floss/api_hooks.py:48-435]()

## Integration with External Components

FLOSS relies on several external libraries, with Vivisect being the most critical dependency:

1. **Vivisect** - Provides disassembly, program analysis, and emulation
   - Used to create a workspace for the binary
   - Provides emulation capabilities for dynamic analysis

2. **Viv_utils** - Helper utilities for working with Vivisect
   - Simplifies interaction with Vivisect API

3. **Rich** - Used for formatting console output
   - Enhances readability of text output

Sources: [floss/main.py:28-36](), [floss/render/default.py:22-25]()

## Conclusion

FLARE-FLOSS's architecture is designed to be modular and extensible, allowing for the implementation of various string extraction techniques. The core workflow involves loading a binary, identifying potential string decoding functions through feature analysis, emulating those functions to extract obfuscated strings, and finally presenting the results in a readable format.

The system's strength lies in its ability to combine static and dynamic analysis techniques to extract different types of obfuscated strings that would be missed by traditional string extraction tools.

---

# Page: String Extraction System

# String Extraction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/api_hooks.py](floss/api_hooks.py)
- [floss/const.py](floss/const.py)
- [floss/decoding_manager.py](floss/decoding_manager.py)
- [floss/function_argument_getter.py](floss/function_argument_getter.py)
- [floss/main.py](floss/main.py)
- [floss/string_decoder.py](floss/string_decoder.py)
- [floss/utils.py](floss/utils.py)

</details>



## Purpose and Scope

The String Extraction System in FLARE-FLOSS is responsible for identifying and extracting various types of strings from binary files. Unlike simple string utilities, FLOSS can recover strings that are:

- Encoded or obfuscated
- Constructed on the stack at runtime
- Built in tight loops
- Dynamically decoded by functions

This document describes the architecture, components, and functionality of the String Extraction System. For information about language-specific string extraction, see [Language-Specific Extraction](#5).

## Overview of String Types

FLOSS extracts four main types of strings:

| String Type | Description | Extraction Method |
|-------------|-------------|-------------------|
| Static Strings | Plain ASCII and UTF-16LE strings found directly in the binary | Direct byte pattern matching |
| Stack Strings | Strings constructed on the stack at runtime | Memory monitoring during emulation |
| Tight Strings | Special form of stack strings, decoded in tight loops | Targeted loop emulation |
| Decoded Strings | Strings that are decoded by functions in the binary | Function identification, context extraction, and emulation |

Additionally, FLOSS supports language-specific string extraction for Go and Rust binaries, which have unique string storage mechanisms.

Sources: [floss/main.py:86-90]()

## Architecture

The String Extraction System is the core component of FLOSS, orchestrating the identification and extraction of various string types.

**String Extraction System Architecture**
```mermaid
flowchart TD
    subgraph "String Extraction System"
        direction LR
        Binary["Binary Input"] --> Loader["Binary Loader"]
        Loader --> StringAnalyzer["String Analyzer"]
        
        StringAnalyzer --> StaticExtractor["Static String Extractor"]
        StringAnalyzer --> StackExtractor["Stack String Extractor"]
        StringAnalyzer --> TightExtractor["Tight String Extractor"]
        StringAnalyzer --> DecodedExtractor["Decoded String Extractor"]
        
        StaticExtractor --> ResultCollector["Result Collector"]
        StackExtractor --> ResultCollector
        TightExtractor --> ResultCollector
        DecodedExtractor --> ResultCollector
        
        DecodedExtractor --> FunctionIdentifier["Decoding Function Identifier"]
        FunctionIdentifier --> EmulationDriver["Emulation Driver"]
        EmulationDriver --> APHooks["API Hooks"]
        EmulationDriver --> MemoryMonitor["Memory Monitor"]
        MemoryMonitor --> DeltaExtractor["Memory Delta Extractor"]
        DeltaExtractor --> StringParser["String Parser"]
        StringParser --> ResultCollector
        
        ResultCollector --> ResultDocument["Result Document"]
        
        subgraph "Emulation Framework"
            EmulationDriver
            APHooks
            MemoryMonitor
            DeltaExtractor
        end
    end
```

Sources: [floss/main.py:563-823](), [floss/string_decoder.py:138-189](), [floss/decoding_manager.py:147-221]()

## String Extraction Process

The following diagram illustrates how the String Extraction System processes a binary file to extract strings.

**String Extraction Process Flow**
```mermaid
sequenceDiagram
    participant User
    participant Main as "main.py"
    participant Static as "Static Extractor"
    participant Stack as "Stack Extractor"
    participant Tight as "Tight Extractor"
    participant Decoder as "String Decoder"
    participant Result as "Result Document"
    
    User->>Main: Analyze binary
    Main->>Static: Extract static strings
    Static-->>Main: Return static strings
    
    alt Language Specific Extraction
        Main->>Main: Identify language (Go/Rust)
        Main->>Main: Extract language-specific strings
    end
    
    alt Stack Strings Enabled
        Main->>Stack: Extract stack strings
        Stack-->>Main: Return stack strings
    end
    
    alt Tight Strings Enabled
        Main->>Tight: Extract tight strings
        Tight-->>Main: Return tight strings
    end
    
    alt Decoded Strings Enabled
        Main->>Decoder: Identify decoding functions
        Decoder->>Decoder: Extract function contexts
        Decoder->>Decoder: Emulate functions
        Decoder->>Decoder: Extract memory deltas
        Decoder->>Decoder: Parse strings from memory changes
        Decoder-->>Main: Return decoded strings
    end
    
    Main->>Result: Collect all strings
    Result-->>User: Return results
```

Sources: [floss/main.py:510-836]()

## Static String Extraction

Static string extraction is the most straightforward process in FLOSS. It scans the binary file directly for ASCII and UTF-16LE strings.

**Static String Extraction Process**
```mermaid
flowchart LR
    Binary["Binary File"] --> Mapper["Memory Mapper"]
    Mapper --> Extractor["ASCII/Unicode Extractor"]
    Extractor --> Filter["String Filter"]
    Filter --> StringList["Static String List"]
```

The process includes:

1. **Memory Mapping**: The binary file is memory-mapped for efficient access
2. **Pattern Matching**: Both ASCII and UTF-16LE patterns are searched
3. **Filtering**: Potential false positives and known artifacts are removed
4. **Length Validation**: Only strings meeting the minimum length requirement are kept

Static string extraction is performed even when other extraction methods are disabled, as these strings are used for language identification.

Sources: [floss/utils.py:601-619](), [floss/utils.py:274-300]()

## Stack String Extraction

Stack strings are created when a program builds strings on the stack at runtime, often to evade static analysis. FLOSS identifies and extracts these strings through emulation.

**Stack String Extraction Process**
```mermaid
flowchart TD
    Binary["Binary File"] --> VivLoader["Vivisect Workspace Loader"]
    VivLoader --> Functions["Function Selector"]
    Functions --> Emulator["Function Emulator"]
    Emulator --> StackMonitor["Stack Memory Monitor"]
    StackMonitor --> StringExtractor["String Pattern Matcher"]
    StringExtractor --> StackStrings["Stack String List"]
    
    subgraph "Emulation Support"
        APIHooks["API Hooks"] -.-> Emulator
        MemoryMap["Memory Management"] -.-> Emulator
    end
```

The process works by:

1. **Function Selection**: Identifies candidate functions for analysis
2. **Emulation Setup**: Creates an emulator with stack memory initialized
3. **Function Emulation**: Executes the function code in the emulator
4. **Stack Monitoring**: Monitors the stack memory for changes during execution
5. **String Extraction**: Extracts string patterns from the stack memory

Stack string extraction is particularly effective for malware that constructs strings character by character to avoid detection.

Sources: [floss/main.py:763-778]()

## Tight String Extraction

Tight strings are a specialized form of stack strings that are constructed in tight loops (small, frequently executed code sections). These are often used for encoding/decoding operations.

**Tight String Extraction Process**
```mermaid
flowchart TD
    Binary["Binary Input"] --> VivWorkspace["Vivisect Workspace"]
    VivWorkspace --> TightFunctions["Tight Loop Function Identifier"]
    TightFunctions --> Emulator["Function Emulator"]
    Emulator --> LoopDetector["Tight Loop Detector"]
    LoopDetector --> MemoryMonitor["Memory Monitor"]
    MemoryMonitor --> StringExtractor["String Pattern Matcher"]
    StringExtractor --> TightStrings["Tight String List"]
```

Key aspects of tight string extraction:

1. **Tight Loop Identification**: Functions containing small, repetitive loops are identified
2. **Targeted Emulation**: These functions are emulated with special attention to the loops
3. **Memory Monitoring**: Changes to memory during loop execution are tracked
4. **Pattern Detection**: String patterns constructed by the loops are extracted

Tight string extraction requires less computational resources than full decoded string extraction while still capturing many obfuscation techniques.

Sources: [floss/main.py:780-791]()

## Decoded String Extraction

Decoded string extraction is the most sophisticated capability of FLOSS. It identifies potential string decoding functions, extracts the contexts in which they are called, emulates their execution, and captures the decoded strings from memory.

**Decoded String Extraction System**
```mermaid
flowchart TD
    Binary["Binary Input"] --> Features["Feature Extraction"]
    Features --> FunctionIdentifier["Decoding Function Identifier"]
    FunctionIdentifier --> ContextExtractor["Decoding Context Extractor"]
    ContextExtractor --> EmulationDriver["Emulation Driver"]
    EmulationDriver --> MemoryMonitor["Memory Monitor"]
    MemoryMonitor --> DeltaExtractor["Memory Delta Extractor"]
    DeltaExtractor --> StringParser["String Parser"]
    StringParser --> DecodedStrings["Decoded String List"]
    
    subgraph "Function Selection Features"
        NzXOR["Non-zeroing XOR"]
        Moves["Memory Moves"]
        LoopStructs["Loop Structures"]
        TightLoops["Tight Loops"]
        FuncCalls["Function Calls"]
        XrefCount["XRef Count"]
    end
    
    Features --> FunctionSelection["Function Selection"]
    FunctionSelection --> TopFunctions["Top Scoring Functions"]
    
    NzXOR -.-> FunctionSelection
    Moves -.-> FunctionSelection
    LoopStructs -.-> FunctionSelection
    TightLoops -.-> FunctionSelection
    FuncCalls -.-> FunctionSelection
    XrefCount -.-> FunctionSelection
    
    TopFunctions --> EmulationDriver
```

The process includes these key steps:

1. **Feature Extraction**: Analyzes functions for characteristics of string decoders
2. **Function Scoring**: Ranks functions based on their likelihood of being decoders
3. **Context Extraction**: Identifies arguments and state for each call to candidate functions
4. **Function Emulation**: Executes candidate functions with extracted contexts
5. **Memory Differencing**: Compares memory before and after function execution
6. **String Extraction**: Identifies string patterns in changed memory regions

This approach allows FLOSS to recover strings from sophisticated obfuscation techniques found in malware.

Sources: [floss/string_decoder.py:138-189](), [floss/decoding_manager.py:147-221](), [floss/function_argument_getter.py:63-138]()

## Emulation Framework

The emulation framework is the engine that powers stack, tight, and decoded string extraction. It provides a controlled environment to execute binary code and observe its effects on memory.

**Emulation Framework Architecture**
```mermaid
flowchart TD
    FunctionCode["Function Code"] --> Emulator["Vivisect Emulator"]
    Emulator --> VirtMem["Virtual Memory Manager"]
    Emulator --> VCPU["Virtual CPU"]
    
    subgraph "API Hook System"
        direction LR
        ApiHooks["API Hook Manager"]
        MemAllocHook["Memory Allocation Hooks"]
        StringHook["String Function Hooks"]
        FreeHook["Memory Free Hooks"]
        IOHook["I/O Function Hooks"]
    end
    
    ApiHooks --> Emulator
    
    Monitor["Execution Monitor"] --> Emulator
    Monitor --> DeltaCollector["Memory Delta Collector"]
    
    DeltaCollector --> MemDiff["Memory Differencing"]
    MemDiff --> StringExtract["String Extraction"]
    
    VCPU --> StateSnapshot["CPU State Snapshots"]
    VirtMem --> MemSnapshot["Memory Snapshots"]
    
    StateSnapshot --> PreState["Pre-Execution State"]
    MemSnapshot --> PreMem["Pre-Execution Memory"]
    
    StateSnapshot --> PostState["Post-Execution State"]
    MemSnapshot --> PostMem["Post-Execution Memory"]
    
    PreState --> Delta["State Delta"]
    PreMem --> Delta
    PostState --> Delta
    PostMem --> Delta
    
    Delta --> StringExtract
```

Key components of the emulation framework:

1. **Vivisect Emulator**: Provides CPU and memory emulation
2. **Virtual Memory Manager**: Handles memory mapping and access
3. **API Hook System**: Simulates common library functions
4. **Execution Monitor**: Tracks execution and collects snapshots
5. **Memory Delta Collector**: Identifies changes in memory
6. **String Extraction**: Finds string patterns in changed memory

The emulation framework allows FLOSS to observe how malware manipulates strings at runtime without actually executing the malware.

Sources: [floss/utils.py:115-127](), [floss/api_hooks.py:48-414](), [floss/decoding_manager.py:121-221]()

## Integration with FLOSS

The String Extraction System is integrated with the FLOSS main module, which orchestrates the overall string extraction process.

**Integration Flow**
```mermaid
flowchart TD
    CLI["CLI Interface"] --> Main["main.py"]
    Main --> LoadViv["Load Binary in Vivisect"]
    LoadViv --> LangID["Language Identification"]
    
    LangID --> EnabledChecks{"Check Enabled\nExtraction Types"}
    
    EnabledChecks -->|Static| StaticExtract["Extract Static Strings"]
    EnabledChecks -->|Stack| StackExtract["Extract Stack Strings"]
    EnabledChecks -->|Tight| TightExtract["Extract Tight Strings"]
    EnabledChecks -->|Decoded| DecodedExtract["Extract Decoded Strings"]
    
    StaticExtract --> Results["Result Collection"]
    StackExtract --> Results
    TightExtract --> Results
    DecodedExtract --> Results
    
    LangID -->|Go/Rust| LangExtract["Extract Language-Specific Strings"]
    LangExtract --> Results
    
    Results --> Document["Result Document"]
    Document --> Renderer["Result Renderer"]
    Renderer -->|JSON| JSONOut["JSON Output"]
    Renderer -->|Text| TextOut["Text Output"]
```

The integration process:

1. **User Input Processing**: CLI arguments determine which extraction types to enable
2. **Binary Loading**: The target file is loaded and analyzed using Vivisect
3. **Language Detection**: The binary's programming language is identified
4. **Extraction Pipeline**: Enabled extraction methods are executed in sequence
5. **Result Collection**: All extracted strings are collected in a Result Document
6. **Output Rendering**: Results are formatted according to user specifications

Each extraction type can be enabled or disabled through command-line arguments, allowing users to customize the analysis based on their needs.

Sources: [floss/main.py:510-836]()

## Performance Considerations

String extraction, especially for decoded strings, can be computationally intensive. FLOSS implements several optimizations to maintain reasonable performance:

| Optimization | Description |
|--------------|-------------|
| Function Selection | Only analyzes functions likely to be string decoders |
| Emulation Limits | Restricts the number of instructions executed per function |
| Early Termination | Stops emulation early if a function is unlikely to produce more strings |
| Memory Limits | Prevents excessive memory allocation during emulation |
| API Hooking | Simulates common API functions instead of emulating their code |

For large binaries or files with many potential decoding functions, the extraction process can take significant time. Users can selectively enable only the string types they need to improve performance.

Sources: [floss/string_decoder.py:120-135](), [floss/const.py:25-37](), [floss/decoding_manager.py:96-107]()

## Conclusion

The String Extraction System is the core technology behind FLOSS's ability to extract obfuscated strings from malware. By combining static analysis, emulation, and heuristic-based function identification, it can recover strings that would be invisible to conventional string utilities.

This capability is critical for malware analysis, as strings often contain crucial information about a malware's purpose, command and control infrastructure, and behaviors. By making these strings accessible, FLOSS helps analysts understand and combat malicious software more effectively.

---

# Page: Static Strings

# Static Strings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/main.py](floss/main.py)
- [floss/strings.py](floss/strings.py)
- [floss/utils.py](floss/utils.py)
- [scripts/idaplugin.py](scripts/idaplugin.py)
- [tests/conftest.py](tests/conftest.py)

</details>



Static string extraction is the most fundamental string discovery capability in FLARE-FLOSS. It identifies ASCII and UTF-16LE strings directly embedded in binary files without requiring emulation or complex analysis. This extraction serves as the foundation for FLOSS's string analysis pipeline and provides immediate value even before more advanced deobfuscation techniques are applied.

For information about other string extraction types, see [Stack Strings](#4.2), [Tight Strings](#4.3), and [Decoded Strings](#4.4).

## Overview

Static string extraction scans the raw binary file to identify sequences of printable ASCII characters and valid UTF-16LE sequences. This process:

1. Requires no emulation or code analysis
2. Works on any binary file, regardless of format
3. Is extremely fast compared to other string extraction methods
4. Serves as input for language identification
5. Provides a baseline for comparison with other string extraction results

```mermaid
flowchart TD
    subgraph "Static String Extraction"
        Input["Binary File"] --> MemoryMap["Memory Map File"]
        MemoryMap --> Extract["Extract ASCII & Unicode Strings"]
        Extract --> Filter["Filter False Positives"]
        Filter --> Result["Static Strings Result"]
    end
    
    Result --> Usage1["Language Identification"]
    Result --> Usage2["Display to User"]
    Result --> Usage3["Baseline for Other Extraction"]
```

Sources: [floss/main.py:595-596](), [floss/utils.py:601-620](), [floss/strings.py:40-99]()

## Implementation

Static string extraction in FLOSS uses memory mapping for efficiency when processing files. The implementation follows these steps:

1. Map the binary file into memory using `mmap` for efficient access
2. Scan for ASCII strings using regular expressions to match sequences of printable characters
3. Scan for UTF-16LE (Unicode) strings using a similar pattern matching approach
4. Filter out false positives and commonly occurring patterns
5. Return a list of discovered strings with their offsets and encoding types

### String Extraction Process

```mermaid
flowchart LR
    Binary["Binary File"] --> MemMap["Memory Map File"]
    MemMap --> ExtractAscii["Extract ASCII Strings"]
    MemMap --> ExtractUnicode["Extract UTF-16LE Strings"]
    
    ExtractAscii --> Combine["Combine Results"]
    ExtractUnicode --> Combine
    
    Combine --> Filter["Filter False Positives"]
    Filter --> StringList["List of Static Strings"]
    
    subgraph "Each String Contains"
        StringContent["String Content"]
        Offset["Offset in File"]
        Encoding["Encoding Type"]
    end
    
    StringList -.-> StringContent
```

Sources: [floss/utils.py:601-620](), [floss/strings.py:40-99]()

### String Matching

FLOSS uses regular expressions to identify strings in binary data:

1. **ASCII String Pattern**: Matches sequences of printable ASCII characters
    - Includes characters in the range: `[space]` through `~` plus `\t`
    - Excludes newlines by default to simplify output

2. **UTF-16LE String Pattern**: Matches sequences of ASCII characters followed by null bytes
    - Pattern looks for `[ASCII char] + \x00` repeated sequences

A minimum length (default: 4 characters) is applied to filter out short strings that are more likely to be false positives or less useful.

Sources: [floss/strings.py:22-26](), [floss/strings.py:64-68](), [floss/strings.py:90-99]()

## False Positive Reduction

FLOSS implements several techniques to reduce false positives in static string extraction:

1. **Known String Filtering**: Lists of known false positive strings are excluded
2. **Regex-based Filtering**: Multiple regex patterns identify and remove common FP patterns
3. **String Stripping**: The `strip_string` function removes parts of strings that match false positive patterns
4. **Repetition Filtering**: Strings that consist entirely of a single repeated character are removed
5. **More Aggressive Filtering for Short Strings**: Strings shorter than 6 characters undergo stricter filtering

### Filtered String Categories

| Category | Description | Examples |
|----------|-------------|----------|
| Runtime Error Messages | Common CRT messages | "Runtime Error!", "R6002" |
| FLOSS Artifacts | Strings created during analysis | Artifacts with the module name |
| Repeating Patterns | Sequences of same character | "AAAA...", "\\x00\\x00\\x00..." |
| Format Specifiers | Common format strings | "%s%s%d" |
| Common Patterns | Patterns seen in compiler artifacts | Various VA/pointer patterns |

Sources: [floss/utils.py:242-270](), [floss/utils.py:304-330](), [floss/utils.py:332-353]()

## Integration in FLOSS Workflow

Static string extraction is the first phase in FLOSS's string analysis pipeline:

```mermaid
flowchart TD
    Input["Binary Input"] --> StaticStrings["1. Extract Static Strings"]
    StaticStrings --> LangID["2. Identify Language"]
    LangID -->|Language Specific| LangStrings["3a. Extract Language-Specific Strings"]
    LangID -->|Generic| OtherStrings["3b. Continue with Other Extraction"]
    
    OtherStrings --> StackStrings["4. Extract Stack Strings"]
    OtherStrings --> TightStrings["5. Extract Tight Strings"]
    OtherStrings --> DecodedStrings["6. Extract Decoded Strings"]
    
    StaticStrings -.-> Results["Results Document"]
    LangStrings -.-> Results
    StackStrings -.-> Results
    TightStrings -.-> Results
    DecodedStrings -.-> Results
    
    Results --> Output["Output Rendering"]
```

Static string extraction serves multiple purposes in the FLOSS workflow:

1. **Immediate Results**: Provides immediately useful strings to the analyst
2. **Language Detection**: The static strings are used to identify the binary's programming language
3. **Baseline Comparison**: Helps identify which strings were obfuscated (found by other methods but not in static strings)
4. **Analysis Efficiency**: Allows skipping more intensive analyses when sufficient strings are found statically

Sources: [floss/main.py:589-706]()

## Core Implementation Details

### Key Functions

The static string extraction is primarily implemented through these key functions:

1. `get_static_strings()` - Entry point for static string extraction in `utils.py`
2. `extract_ascii_unicode_strings()` - Combines extraction of both string types in `strings.py`
3. `extract_ascii_strings()` - Extracts ASCII strings using regex in `strings.py`
4. `extract_unicode_strings()` - Extracts UTF-16LE strings using regex in `strings.py`
5. `strip_string()` - Filters and cleans strings to reduce false positives in `utils.py`

### Regular Expression Patterns

FLOSS uses specialized regex patterns to match strings:

```
ASCII_BYTE = rb" !\"#\$%&\'\(\)\*\+,-\./0123456789:;<=>\?@ABCDEFGHIJKLMNOPQRSTUVWXYZ\[\]\^_`abcdefghijklmnopqrstuvwxyz\{\|\}\\\~\t"
ASCII_RE_4 = re.compile(rb"([%s]{%d,})" % (ASCII_BYTE, 4))
UNICODE_RE_4 = re.compile(rb"((?:[%s]\x00){%d,})" % (ASCII_BYTE, 4))
```

These patterns match:
- ASCII strings: Sequences of printable ASCII characters
- Unicode strings: Sequences of ASCII characters each followed by a null byte (UTF-16LE encoding)

Sources: [floss/strings.py:22-26](), [floss/strings.py:40-99]()

## Usage in FLOSS CLI

The static string extraction is enabled by default in FLOSS but can be disabled or exclusively enabled via command-line options:

```
# Disable static string extraction
floss --no static -- sample.exe

# Only extract static strings
floss --only static -- sample.exe

# Set minimum string length (applies to all string types)
floss --minimum-length 10 sample.exe
```

These options allow analysts to customize the extraction process based on their needs.

Sources: [floss/main.py:182-187](), [floss/main.py:559-562]()

## Data Structure

Static strings are stored in a structured format with the following properties:

| Property | Description |
|----------|-------------|
| `string` | The content of the extracted string |
| `offset` | The offset (position) in the binary file |
| `encoding` | The encoding type (ASCII or UTF-16LE) |

This structured format allows for organized presentation and filtering of results in the FLOSS output.

Here's how static strings are processed in the FLOSS main workflow:

```mermaid
sequenceDiagram
    participant User
    participant FLOSS
    participant StaticExtractor as "Static String Extractor"
    participant Results as "Results Document"
    
    User->>FLOSS: "Run with sample.exe"
    FLOSS->>StaticExtractor: "get_static_strings(sample_path, min_length)"
    StaticExtractor->>StaticExtractor: "memory map file"
    StaticExtractor->>StaticExtractor: "extract_ascii_unicode_strings()"
    StaticExtractor->>StaticExtractor: "strip_string() for each result"
    StaticExtractor->>StaticExtractor: "filter false positives"
    StaticExtractor->>FLOSS: "Return StaticString objects"
    FLOSS->>Results: "Store in results.strings.static_strings"
    FLOSS->>User: "Display formatted results"
```

Sources: [floss/main.py:595-598](), [floss/utils.py:601-620](), [floss/results.py]()

## Integration with Other Tools

The static string extraction capability can be utilized in other contexts:

1. **IDA Pro Plugin**: The FLOSS IDA plugin uses static strings as a baseline
2. **Python API**: The functionality can be imported and used in custom scripts
3. **Command Line**: The string extraction can be used directly from command line

The core string extraction functions are designed to be reusable components that can be integrated into other reverse engineering workflows.

Sources: [scripts/idaplugin.py:1-235]()

---

# Page: Stack Strings

# Stack Strings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/main.py](floss/main.py)
- [floss/stackstrings.py](floss/stackstrings.py)
- [floss/utils.py](floss/utils.py)

</details>



Stack strings are a form of obfuscated strings that malware and other software construct dynamically on the stack at runtime, rather than storing them as static data in the binary. FLOSS's stack string extraction system detects and extracts these strings by monitoring stack operations during emulated execution of the program. This page explains how the stack string extraction component works within FLARE-FLOSS.

For information on static strings, see [Static Strings](#4.1), and for tight strings (a special form of stack strings), see [Tight Strings](#4.3).

## What are Stack Strings?

Malware authors commonly obfuscate strings to evade detection. One technique is to construct strings character-by-character on the stack during execution, rather than storing them as plaintext in the binary. This makes the strings invisible to static analysis tools.

Example of typical stack string construction in x86 assembly:

```asm
push 0x00      ; null terminator
push 0x65      ; 'e'
push 0x64      ; 'd'
push 0x6f      ; 'o'
push 0x63      ; 'c'
push 0x6c      ; 'l'
push 0x61      ; 'a'
push 0x6d      ; 'm'
; Stack now contains the string "malcode"
```

Sources: [floss/stackstrings.py:1-34]()

## Stack String Extraction Process

The stack string extraction component in FLOSS operates by emulating the execution of functions and monitoring the stack memory to capture potential strings constructed during execution.

```mermaid
flowchart TD
    Binary["Binary File"] --> FunctionID["Function Identification"]
    FunctionID --> Emulation["Emulation Environment"]
    
    subgraph "Stack String Extraction"
        direction TB
        Emulation --> Monitor["StackstringContextMonitor"]
        Monitor -->|"Capture at\nfunction calls"| CallCapture["Call Context Capture"]
        Monitor -->|"Capture at basic\nblock ends with\nmultiple MOVs"| BBCapture["Basic Block Context Capture"]
        
        CallCapture --> StackMemory["Stack Memory Snapshots"]
        BBCapture --> StackMemory
        StackMemory --> StringExtract["String Extraction"]
        StringExtract --> Filtering["String Filtering & Deduplication"]
        Filtering --> Results["Stack Strings"]
    end
    
    Results --> ResultDoc["Result Document"]
```

Sources: [floss/stackstrings.py:163-207](), [floss/main.py:764-777]()

## Key Components

### CallContext

The `CallContext` class represents a snapshot of the stack at a specific point during program execution:

```mermaid
classDiagram
    class CallContext {
        +pc: int
        +sp: int
        +init_sp: int
        +stack_memory: bytes
        +pre_ctx_strings: Set[str]
    }
```

Where:
- `pc`: Current program counter (instruction address)
- `sp`: Current stack pointer
- `init_sp`: Stack pointer at function entry
- `stack_memory`: Stack frame contents
- `pre_ctx_strings`: Previously seen strings (for deduplication)

Sources: [floss/stackstrings.py:37-55]()

### StackstringContextMonitor

The `StackstringContextMonitor` is the core component that observes the emulation and captures stack memory at strategic points:

```mermaid
flowchart TD
    subgraph "StackstringContextMonitor"
        direction TB
        ApiCall["API Call Detection\n(apicall method)"]
        MovCheck["MOV Instruction Check\n(posthook method)"]
        BBEndCheck["Basic Block End Check"]
        
        MovCheck --> MovCounter["MOV Counter"]
        MovCounter -->|"≥ MIN_NUMBER_OF_MOVS"| BBEndCheck
        
        ApiCall -->|"Trigger"| ContextCapture["Update Contexts"]
        BBEndCheck -->|"Trigger\nif enough MOVs"| ContextCapture
        
        ContextCapture --> GetContext["Get Call Context"]
        GetContext --> StoreCtx["Store Context"]
    end
```

The monitor uses two main heuristics to decide when to capture stack memory:
1. At API calls (function calls)
2. At the end of basic blocks containing sufficient stack-modifying instructions

Sources: [floss/stackstrings.py:57-133]()

## Implementation Details

### Extraction Process

The main extraction function `extract_stackstrings` performs the following steps:

1. Identifies basic block ends throughout the binary
2. For each selected function:
   - Collects strings already referenced in the function (for deduplication)
   - Sets up an emulation environment with the stack monitor
   - Emulates the function to capture stack contexts
   - Extracts strings from each captured context
   - Filters and deduplicates the results

This process is parallelized with progress reporting for efficiency with large binaries.

Sources: [floss/stackstrings.py:163-207]()

### MOV Instruction Heuristic

The system tracks stack-writing instructions (primarily `mov` instructions that write to stack locations) in each basic block. When a threshold of stack modifications is reached (defined by `MIN_NUMBER_OF_MOVS`, currently 5), the system captures the stack at the end of the basic block.

```python
def is_stack_mov(self, op):
    if not op.mnem.startswith("mov"):
        return False

    opnds = op.getOperands()
    if not opnds:
        # no operands, e.g. movsb, movsd
        # fail safe and count these regardless of where data is moved to.
        return True
    return isinstance(opnds[0], envi.archs.i386.disasm.i386SibOper) or isinstance(
        opnds[0], envi.archs.i386.disasm.i386RegMemOper
    )
```

Sources: [floss/stackstrings.py:122-133]()

### String Extraction and Filtering

Once stack memory is captured, the system extracts potential strings from it using the `extract_strings` utility function. This function:

1. Extracts ASCII and Unicode strings from the buffer
2. Applies filters to remove known false positives
3. Strips strings of common false-positive prefixes and suffixes
4. Applies length filtering
5. Deduplicates strings already seen

This process produces a clean set of likely meaningful stack strings.

Sources: [floss/utils.py:274-300](), [floss/utils.py:332-353]()

## Integration with FLOSS

Stack string extraction is integrated into the overall FLOSS workflow:

```mermaid
flowchart LR
    subgraph "FLOSS String Extraction"
        direction TB
        Input["Binary Input"] --> Analysis["Analysis Process"]
        Analysis --> StaticStrings["Static Strings"]
        Analysis --> StackStrings["Stack Strings"]
        Analysis --> TightStrings["Tight Strings"]
        Analysis --> DecodedStrings["Decoded Strings"]
        
        StaticStrings --> Results["Result Document"]
        StackStrings --> Results
        TightStrings --> Results
        DecodedStrings --> Results
    end
    
    Results --> Output["JSON/Text Output"]
```

The stack string extraction is controlled by the `enable_stack_strings` configuration parameter, which users can toggle via command-line options:

```
--no stack          # Disable stack string extraction
--only stack        # Only perform stack string extraction
```

Sources: [floss/main.py:559-776]()

## Technical Constraints

Several constraints are placed on the stack string extraction process:

1. **Maximum Stack Size**: Limited to 0x10000 bytes to prevent excessive memory usage
2. **Minimum MOV Count**: At least 5 stack-modifying instructions are required to trigger capture at basic block ends
3. **String Deduplication**: Strings already seen in the function are not reported again
4. **String Length Filtering**: Only strings longer than the minimum length (default: 4) are reported

Sources: [floss/stackstrings.py:32-34](), [floss/stackstrings.py:113-120]()

## Example Stack String Results

When stack strings are found, they are represented as `StackString` objects with the following attributes:

| Attribute | Description |
| --- | --- |
| `function` | Function VA where the string was found |
| `program_counter` | VA where the string was captured |
| `stack_pointer` | Stack pointer value at capture |
| `original_stack_pointer` | Stack pointer at function entry |
| `string` | The extracted string |
| `encoding` | ASCII or Unicode |
| `offset` | Offset within stack memory |
| `frame_offset` | Offset from the base of the stack frame |

Sources: [floss/stackstrings.py:193-206]()

## Performance Considerations

Stack string extraction is computationally intensive because it requires emulating function execution. To optimize performance:

1. FLOSS can selectively skip stack string extraction for known language-specific binaries (.NET)
2. The system maintains a set of already-seen strings to avoid processing duplicates
3. When tight-loop extraction is enabled, FLOSS excludes those functions from regular stack string analysis to avoid redundant work

Sources: [floss/main.py:643-666](), [floss/main.py:764-767]()

---

# Page: Tight Strings

# Tight Strings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/features/extract.py](floss/features/extract.py)
- [floss/identify.py](floss/identify.py)
- [floss/main.py](floss/main.py)
- [floss/render/default.py](floss/render/default.py)
- [floss/render/json.py](floss/render/json.py)
- [floss/results.py](floss/results.py)
- [floss/tightstrings.py](floss/tightstrings.py)
- [floss/utils.py](floss/utils.py)

</details>



## Overview

Tight strings are a specialized form of obfuscated strings in executable files that FLARE-FLOSS can extract. Unlike regular stack strings that are constructed as a side effect of normal function execution, tight strings are deliberately constructed through tight loops that perform byte-by-byte operations on the stack. This page describes how FLOSS identifies, extracts, and presents tight strings during analysis.

For information about regular stack strings, see [Stack Strings](#4.2). For information about strings decoded through function emulation, see [Decoded Strings](#4.4).

## What Are Tight Strings?

Tight strings are created when malware uses tight loops to construct strings on the stack, typically as an obfuscation technique. A tight loop is a small, compact loop that repeatedly writes to or modifies memory locations (often on the stack) without calling external functions. These loops are specifically designed to transform encoded data into readable strings, one byte at a time.

```mermaid
flowchart TD
    subgraph "Tight String Creation Process"
        direction TB
        A["Encoded bytes placed on stack"] --> B["Tight loop executes"]
        B --> C["Loop modifies bytes one by one"]
        C --> D["Readable string formed on stack"]
    end
```

Sources: [floss/tightstrings.py:92-95]()

### Characteristics of Tight Loops

A tight loop in the context of FLOSS has the following characteristics:

1. **Self-contained**: The loop does not call other functions
2. **Memory-writing**: The loop writes to memory (typically stack memory)
3. **Compact**: The loop consists of few basic blocks
4. **Loop structure**: Either a block that loops back to itself or a conditional branch to a block that loops back

```mermaid
flowchart LR
    subgraph "Very Tight Loop Pattern"
        direction TB
        A1["Block A"] --> A1
        A1 --> B1["Block B (exit)"]
    end
    
    subgraph "Kinda Tight Loop Pattern"
        direction TB
        A2["Block A"] --> B2["Block B (exit)"]
        A2 --> C2["Block C"]
        C2 --> A2
    end
```

Sources: [floss/features/extract.py:134-226](), [floss/identify.py:106-116]()

## Tight String Detection Process

FLOSS identifies and extracts tight strings through a multi-stage process:

1. **Function Identification**: Identify functions containing tight loops
2. **Loop Detection**: Find tight loop patterns within these functions
3. **Pre-loop Emulation**: Emulate execution to the start of the tight loop
4. **Loop Emulation**: Emulate the tight loop
5. **String Extraction**: Extract strings from stack memory and filter out false positives

### Function Identification

FLOSS uses feature extraction to identify functions that contain tight loops. This is managed through the `find_decoding_function_features` function, which analyzes each function and scores it based on various features.

```mermaid
flowchart TD
    A["Analyze binary functions"] --> B["Extract function features"]
    B --> C["Identify tight loops"]
    C --> D["Score functions"]
    D --> E["Select functions with tight loops"]
    E --> F["Extract tight strings"]
```

Sources: [floss/identify.py:128-200](), [floss/main.py:781-791]()

### Tight Loop Identification

FLOSS identifies two types of tight loops:

1. **Very Tight Loop**: A basic block that branches back to itself
2. **Kinda Tight Loop**: A basic block that branches to another block that loops back to the original

Both types must write to memory and must not call other functions to qualify as tight loops for string extraction.

```mermaid
flowchart TD
    A["Analyze function basic blocks"] --> B["Find blocks with conditional branches"]
    B --> C{"Does block loop\nto itself?"}
    C -->|"Yes"| D["Very Tight Loop"]
    C -->|"No"| E{"Does successor\nblock loop back?"}
    E -->|"Yes"| F["Kinda Tight Loop"]
    E -->|"No"| G["Not a tight loop"]
    D --> H{"Writes memory?\nNo function calls?"}
    F --> H
    H -->|"Yes"| I["Qualified tight loop"]
    H -->|"No"| G
```

Sources: [floss/features/extract.py:134-226](), [floss/features/extract.py:228-244]()

## Implementation Details

### TightstringContextMonitor

The `TightstringContextMonitor` class extends the `StackstringContextMonitor` to handle tight string extraction. It monitors stack memory during emulation and captures string contexts.

```mermaid
classDiagram
    StackstringContextMonitor <|-- TightstringContextMonitor
    
    class StackstringContextMonitor {
        +CallContext call_contexts
        +get_call_context()
    }
    
    class TightstringContextMonitor {
        +min_length
        +get_pre_ctx_strings()
        +get_context()
    }
    
    class CallContext {
        +stack_memory
        +sp
        +pc
        +init_sp
        +pre_ctx_strings
    }
    
    TightstringContextMonitor --> CallContext: creates
```

Sources: [floss/tightstrings.py:35-56](), [floss/stackstrings.py]()

### Emulation and String Extraction

The tight string extraction process uses two emulator drivers:

1. `SinglePathEmulatorDriver`: To reach the tight loop entry point
2. `DebuggerEmulatorDriver`: To emulate the tight loop with controlled execution

```mermaid
sequenceDiagram
    participant Floss as "FLOSS Main"
    participant TightExtract as "extract_tightstrings()"
    participant ContextExtract as "extract_tightstring_contexts()"
    participant SPDriver as "SinglePathEmulatorDriver"
    participant DebugDriver as "DebuggerEmulatorDriver"
    participant Monitor as "TightstringContextMonitor"
    
    Floss->>TightExtract: Extract tight strings
    TightExtract->>ContextExtract: Process each function with tight loops
    ContextExtract->>SPDriver: Run to tight loop start
    SPDriver->>Monitor: Get pre-context strings
    ContextExtract->>DebugDriver: Emulate tight loop
    DebugDriver->>Monitor: Capture stack state
    Monitor->>ContextExtract: Return call contexts
    ContextExtract->>TightExtract: Return contexts with strings
    TightExtract->>Floss: Return TightString objects
```

Sources: [floss/tightstrings.py:59-87](), [floss/tightstrings.py:117-136]()

### String Filtering

To reduce false positives, FLOSS captures the state of the stack before emulating the tight loop and compares it with the state after emulation. Only new strings that appear after the loop execution are considered tight strings.

```mermaid
flowchart TD
    A["Get stack state before loop"] --> B["Capture pre-context strings"]
    B --> C["Emulate tight loop"]
    C --> D["Get stack state after loop"]
    D --> E["Extract strings from stack"]
    E --> F["Filter out pre-context strings"]
    F --> G["Create TightString objects"]
```

Sources: [floss/tightstrings.py:44-50](), [floss/tightstrings.py:76-77](), [floss/tightstrings.py:123]()

## TightString Structure

A `TightString` extends the `StackString` data class and contains important metadata about where and how the string was found:

| Field | Description |
|-------|-------------|
| `function` | The address of the function containing the tight loop |
| `string` | The extracted string content |
| `encoding` | The string encoding (ASCII, UTF-16LE, etc.) |
| `program_counter` | The program counter when the string was extracted |
| `stack_pointer` | The stack pointer when the string was extracted |
| `original_stack_pointer` | The initial stack pointer value |
| `offset` | Offset into the stack where the string was found |
| `frame_offset` | Offset from the function frame |

Sources: [floss/results.py:58-101](), [floss/results.py:103-104]()

## Integration with FLOSS

Tight string extraction is one of four main string extraction methods in FLOSS:

1. Static strings: Direct extraction from the binary file
2. Stack strings: Strings constructed on the stack during normal execution
3. Tight strings: Strings constructed through tight loops
4. Decoded strings: Strings decoded through function emulation

```mermaid
flowchart TD
    A["FLOSS Main"] --> B["Static Strings"]
    A --> C["Stack Strings"]
    A --> D["Tight Strings"]
    A --> E["Decoded Strings"]
    
    B --> F["Result Document"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Output Rendering"]
```

Sources: [floss/main.py:124-127](), [floss/main.py:780-790]()

### Configuration and Execution Flow

Tight string extraction is enabled by default but can be disabled using command-line options:

```
floss --no tight -- sample.exe    # Disable tight string extraction
floss --only stack tight -- sample.exe    # Only extract stack and tight strings
```

The execution flow for tight string extraction is:

1. Identify functions with tight loops
2. Extract tight strings from these functions
3. Filter out strings below the minimum length threshold
4. Add results to the final report

Sources: [floss/main.py:183-187](), [floss/main.py:780-790]()

## Output and Interpretation

Tight strings appear in the FLOSS output under their own section:

```
─────────────────────────
 FLOSS TIGHT STRINGS (7)
─────────────────────────

Function    Function Offset    Frame Offset    String
0x401230    0x401245          0x10            config.json
0x401230    0x401245          0x18            api_key.txt
0x401560    0x401583          0x8             http://evil.com/c2
```

In verbose mode, additional information is displayed, such as function addresses and frame offsets. This can help analysts locate where the strings are constructed in the code.

Sources: [floss/render/default.py:368-370](), [floss/render/default.py:217-244]()

## Technical Limitations

Tight string extraction has several limitations:

1. **Emulation boundaries**: Emulation is limited to a maximum number of instructions (defined by `TS_MAX_INSN_COUNT`)
2. **False positives**: Some legitimate strings might be detected as tight strings
3. **Execution errors**: Emulation might fail due to anti-emulation techniques
4. **Binary coverage**: Only identified tight loops are examined, potentially missing some strings

Sources: [floss/tightstrings.py:26](), [floss/main.py:633-638]()

---

# Page: Decoded Strings

# Decoded Strings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/api_hooks.py](floss/api_hooks.py)
- [floss/const.py](floss/const.py)
- [floss/decoding_manager.py](floss/decoding_manager.py)
- [floss/function_argument_getter.py](floss/function_argument_getter.py)
- [floss/main.py](floss/main.py)
- [floss/string_decoder.py](floss/string_decoder.py)
- [floss/utils.py](floss/utils.py)

</details>



## Purpose and Scope

This document describes the decoded string extraction system within FLARE-FLOSS. Decoded strings are strings that are constructed or decrypted at runtime by specific decoding routines in the analyzed binary. Detecting and extracting these strings is a critical capability for analyzing obfuscated malware, as malware authors frequently encrypt or encode strings to evade static analysis and signature detection.

Unlike [Static Strings](#4.1) which are directly present in the binary, or [Stack Strings](#4.2) which are constructed on the stack during execution, decoded strings require identification and emulation of decoding routines to extract their values.

## Overview of the Decoded String Extraction Process

Extracting decoded strings requires FLOSS to:

1. Identify potential decoding functions within the binary
2. Extract all the contexts in which these functions are called
3. Emulate the functions with the appropriate contexts
4. Identify memory changes that contain new strings
5. Extract and report these strings

```mermaid
flowchart TD
    subgraph "Decoded String Extraction Process"
        direction LR
        
        Binary["Binary File"] --> FunctionID["Identify Decoding Functions"]
        FunctionID --> ContextExtract["Extract Decoding Contexts"]
        ContextExtract --> Emulate["Emulate Decoding Functions"]
        Emulate --> MemDiff["Memory Differencing"]
        MemDiff --> StringExtract["Extract Strings from Changed Memory"]
        StringExtract --> Results["Decoded Strings Results"]
    end

    class FunctionID,Emulate,MemDiff important;
```

Sources: [floss/main.py:815-822](), [floss/string_decoder.py:138-189]()

## Identification of Decoding Functions

FLOSS identifies potential decoding functions by analyzing their characteristics. Functions that exhibit patterns common to decoding algorithms are prioritized for emulation.

### Function Selection Criteria

Decoding functions typically:

1. Contain non-zeroing XOR operations
2. Perform memory writes
3. Contain loops for processing data
4. Contain tight loops (small, repetitive code sequences)
5. Have fewer function calls (decoding is often self-contained)

The main code selects the top candidate functions based on a scoring system and also includes functions with tight loops as they're common in decoders.

```mermaid
flowchart TD
    subgraph "Decoding Function Identification"
        direction TB
        
        FindFeatures["find_decoding_function_features()"] --> TopFuncs["get_top_functions()"]
        FindFeatures --> TightFuncs["get_tight_function_fvas()"]
        
        TopFuncs --> CombineFuncs["append_unique()"]
        TightFuncs --> CombineFuncs
        
        CombineFuncs --> FinalCandidates["Final Function Candidates"]
    end
```

Sources: [floss/main.py:754-800]()

## Decoding Context Extraction

For each identified decoding function, FLOSS extracts all contexts in which the function is called. A context includes:

- The emulator's state at the call site
- The return address
- The address of the call instruction

This allows FLOSS to emulate the function with the same arguments and environment as in the actual program.

```mermaid
flowchart TD
    subgraph "Context Extraction"
        direction TB
        
        Function["Candidate Function"] --> FindCallers["get_caller_vas()"]
        FindCallers --> IsCaller["is_call()"]
        IsCaller --> ExtractContext["extract_decoding_contexts()"]
        ExtractContext --> Monitor["CallMonitor"]
        Monitor --> Contexts["Function Contexts"]
    end
```

Sources: [floss/function_argument_getter.py:63-82](), [floss/function_argument_getter.py:35-42]()

## Function Emulation

FLOSS emulates each candidate function with each extracted context. This involves:

1. Setting up the emulator with the context's state
2. Hooking common API functions to provide realistic behavior
3. Running the emulation until return or instruction limit
4. Capturing memory snapshots before and after execution

The emulation takes snapshots at key points:
- Before function execution
- After significant API calls
- After function completion

```mermaid
flowchart LR
    subgraph "Function Emulation"
        direction TB
        
        Context["Function Context"] --> EmulatorSetup["Set Emulator State"]
        EmulatorSetup --> ApiHooks["Install API Hooks"]
        ApiHooks --> RunEmulation["emulate_function()"]
        
        RunEmulation --> MemorySnapshot["Take Memory Snapshots"]
        MemorySnapshot --> Delta["Generate Memory Deltas"]
    end
```

Sources: [floss/string_decoder.py:192-224](), [floss/decoding_manager.py:147-221]()

### API Hooking

During emulation, FLOSS hooks common Windows API functions to provide realistic behavior without executing actual system calls. This is crucial for accurate emulation of decoding routines that may call functions like:

- Memory allocation (malloc, VirtualAlloc)
- String manipulation (strlen, strcpy)
- Process information (GetCurrentProcess)

```mermaid
flowchart TD
    subgraph "API Hooks System"
        direction TB
        
        EmulatedCode["Emulated Code"] -- "Call API" --> HookManager["defaultHooks()"]
        
        HookManager --> MemAllocHook["MemoryAllocationHook"]
        HookManager --> StrlenHook["StrlenHook"]
        HookManager --> MemcpyHook["MemcpyHook"]
        HookManager --> OtherHooks["Other API Hooks"]
        
        MemAllocHook --> EmulatedHeap["Emulated Heap Memory"]
        StrlenHook --> Result["Controlled Return Values"]
        MemcpyHook --> MemManip["Memory Manipulation"]
    end
```

Sources: [floss/api_hooks.py:396-414](), [floss/decoding_manager.py:188-189]()

## Memory Differencing

The key innovation in FLOSS's decoded string extraction is memory differencing. By comparing memory snapshots from before and after function execution, FLOSS can identify newly created or modified memory regions that may contain decoded strings.

```mermaid
flowchart TB
    subgraph "Memory Differencing System"
        direction TB
        
        PreSnap["Pre-Function Snapshot"] --> Compare["memdiff()"]
        PostSnap["Post-Function Snapshot"] --> Compare
        
        Compare --> DiffRegions["Changed Memory Regions"]
        DiffRegions --> ClassifyChanges["Classify Memory Changes"]
        
        ClassifyChanges --> HeapChanges["Heap Changes"]
        ClassifyChanges --> StackChanges["Stack Changes"]
        ClassifyChanges --> GlobalChanges["Global Changes"]
        
        HeapChanges --> ExtractDeltaBytes["extract_delta_bytes()"]
        StackChanges --> ExtractDeltaBytes
        GlobalChanges --> ExtractDeltaBytes
    end
```

Sources: [floss/string_decoder.py:72-117](), [floss/string_decoder.py:237-297]()

### Delta Byte Extraction

The `extract_delta_bytes` function processes memory differences to:

1. Identify changes between memory snapshots
2. Classify changes by location type (stack, heap, global)
3. Extract bytes from modified regions
4. Associate these with the function that created them

This information is used to extract strings from the modified memory regions.

| Memory Location Type | Description |
|---------------------|-------------|
| STACK | Changes in the stack memory region |
| HEAP | Newly allocated memory regions |
| GLOBAL | Changes in pre-existing memory regions |

Sources: [floss/string_decoder.py:237-297](), [floss/results.py]()

## String Extraction from Deltas

Once memory changes are identified, FLOSS extracts ASCII and Unicode strings from the modified regions. The system filters out false positives and short strings based on configurable thresholds.

```mermaid
flowchart LR
    subgraph "String Extraction from Memory Changes"
        direction TB
        
        DeltaBytes["Delta Bytes"] --> ExtractStrings["extract_strings()"]
        ExtractStrings --> FilterFP["Filter False Positives"]
        FilterFP --> ApplyMinLength["Apply Minimum Length"]
        ApplyMinLength --> DecodedStrings["Decoded Strings"]
        
        DecodedStrings --> LogResult["log_result()"]
        DecodedStrings --> ResultCollection["Add to Results"]
    end
```

Sources: [floss/string_decoder.py:175-188](), [floss/utils.py:274-300]()

## Optimization Techniques

FLOSS employs several optimizations to make decoded string extraction more efficient:

### Shortcutting

To avoid wasting time on functions that don't decode strings, FLOSS implements a shortcutting mechanism. If after analyzing multiple contexts, few strings are found, FLOSS may skip remaining contexts:

```mermaid
flowchart TD
    subgraph "Emulation Shortcutting Logic"
        direction TB
        
        Start["New Context"] --> CheckPrevious["Check Previous Results"]
        CheckPrevious -- "Many Contexts, Few Strings" --> Shortcut["Shortcut: Skip Remaining Contexts"]
        CheckPrevious -- "Few Contexts or Many Strings" --> Continue["Continue Emulation"]
    end
```

Sources: [floss/string_decoder.py:120-135](), [floss/string_decoder.py:172-174]()

### Instruction Limiting

To prevent infinite loops or excessive emulation time, FLOSS limits:
- Maximum number of instructions per function (20,000 by default)
- Maximum number of times an address can be revisited (300 by default)

Sources: [floss/const.py:26-30]()

## Integration in the FLOSS Pipeline

The decoded string extraction is one component in the FLOSS string extraction pipeline:

```mermaid
flowchart LR
    subgraph "FLOSS String Extraction Pipeline"
        direction TB
        
        Binary["Binary File"] --> LangID["Language Identification"]
        
        LangID --> StringExtraction["String Extraction"]
        
        StringExtraction --> StaticStr["Static String Extraction"]
        StringExtraction --> StackStr["Stack String Extraction"]
        StringExtraction --> TightStr["Tight String Extraction"]
        StringExtraction --> DecodedStr["Decoded String Extraction"]
        
        StaticStr --> Results["Results Document"]
        StackStr --> Results
        TightStr --> Results
        DecodedStr --> Results
        
        Results --> Render["Render Output"]
    end
    
    class DecodedStr important;
```

Sources: [floss/main.py:815-822](), [floss/main.py:658-834]()

## Command Line Usage

The decoded string extraction can be controlled via command-line arguments:

| Argument | Description |
|----------|-------------|
| `--no decoded` | Disable decoded string extraction |
| `--only decoded` | Only extract decoded strings |
| `--functions 0x401000 0x401100` | Only analyze specific functions |
| `--minimum-length 4` | Set minimum string length (default is 4) |

Sources: [floss/main.py:186-194](), [floss/main.py:228-237]()

## Technical Limitations

The decoded string extraction system has some limitations:

1. **Emulation accuracy**: The emulator cannot perfectly replicate the original execution environment, which may lead to missed strings
2. **Time and resources**: Emulating many functions with multiple contexts is resource-intensive
3. **API coverage**: Not all APIs are hooked; some specialized decoding routines might use unsupported APIs
4. **Anti-emulation techniques**: Some malware employs techniques to detect or break emulation

Sources: [floss/api_hooks.py:396-414](), [floss/decoding_manager.py:193-210]()

## Deep Dive: Emulation and Memory Differencing

This diagram shows how the emulation and memory differencing systems work together to extract decoded strings:

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant DM as "Decoding Manager"
    participant Emu as "Emulator"
    participant Hooks as "API Hooks"
    participant SD as "String Decoder"
    
    Main->>DM: emulate_function(fva, contexts)
    DM->>Emu: Setup emulator with context
    DM->>Hooks: Install API hooks
    
    loop For each execution path
        Emu->>Hooks: API call
        Hooks-->>Emu: Handle API and return
        DM->>DM: Take snapshot
    end
    
    DM-->>Main: Return Delta snapshots
    Main->>SD: extract_delta_bytes(deltas)
    SD->>SD: memdiff() memory snapshots
    SD->>SD: Identify changed regions
    SD-->>Main: Return delta bytes
    Main->>SD: extract_strings(delta_bytes)
    SD-->>Main: Return decoded strings
```

Sources: [floss/decoding_manager.py:147-221](), [floss/string_decoder.py:138-189](), [floss/string_decoder.py:237-297]()

---

# Page: Language-Specific Extraction

# Language-Specific Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/mypy/mypy.ini](.github/mypy/mypy.ini)
- [floss/language/go/coverage.py](floss/language/go/coverage.py)
- [floss/language/go/extract.py](floss/language/go/extract.py)
- [floss/language/identify.py](floss/language/identify.py)
- [floss/language/rust/coverage.py](floss/language/rust/coverage.py)
- [floss/language/rust/extract.py](floss/language/rust/extract.py)
- [floss/language/utils.py](floss/language/utils.py)
- [floss/render/sanitize.py](floss/render/sanitize.py)
- [tests/test_language_extract_go.py](tests/test_language_extract_go.py)
- [tests/test_language_extract_rust.py](tests/test_language_extract_rust.py)
- [tests/test_language_go_coverage.py](tests/test_language_go_coverage.py)

</details>



## Overview

Language-Specific Extraction is a key component of FLARE-FLOSS that specializes in extracting strings from binaries compiled with specific programming languages. While general string extraction techniques work for many binaries, programming languages like Go, Rust, and .NET have unique ways of storing and handling strings in memory. This module identifies the source language of a binary and applies specialized extraction techniques tailored to that language's string storage mechanisms.

For information about general string extraction, see [String Extraction System](#4), and for details about specific language implementations, see [Go Language Support](#5.1) and [Rust Language Support](#5.2).

Sources: [floss/language/identify.py:33-65](), [floss/language/go/extract.py:16-39](), [floss/language/rust/extract.py:15-36]()

## Architecture

Language-specific extraction follows a two-phase process: first identifying the programming language of the binary, then applying the appropriate string extraction technique based on that language.

```mermaid
flowchart TD
    Binary["Binary File"] --> LangIdentifier["Language Identifier"]
    
    LangIdentifier -- "Go" --> GoExtractor["Go String Extractor"]
    LangIdentifier -- "Rust" --> RustExtractor["Rust String Extractor"]
    LangIdentifier -- ".NET" --> DotNetHandler["DotNET Handler"]
    LangIdentifier -- "Unknown" --> GeneralExtractor["General String Extraction"]
    
    GoExtractor --> StringBlob["String Blob Analysis"]
    GoExtractor --> StackExtract["Stack String Analysis"]
    
    RustExtractor --> RdataAnalysis["RDATA Section Analysis"]
    
    subgraph "String Results"
        GoResults["Go Strings"]
        RustResults["Rust Strings"]
        DotNetResults["DotNET Strings"]
    end
    
    StringBlob --> GoResults
    StackExtract --> GoResults
    RdataAnalysis --> RustResults
    DotNetHandler --> DotNetResults
```

Sources: [floss/language/identify.py:42-65](), [floss/language/go/extract.py:392-404](), [floss/language/rust/extract.py:122-134]()

## Language Identification

The language identification component determines which programming language was used to compile the binary. This enables FLOSS to apply the appropriate string extraction techniques.

### Identification Process

```mermaid
flowchart TD
    Sample["Sample Binary"] --> CheckRust["Check for Rust Indicators"]
    
    CheckRust -- "rustc/hash or rustc/version found" --> IsRust["Identified as Rust"]
    CheckRust -- "No Rust indicators" --> CheckPE["Check if valid PE file"]
    
    CheckPE -- "Not a valid PE" --> Unknown["Unknown Language"]
    CheckPE -- "Valid PE" --> CheckGo["Check for Go Indicators"]
    
    CheckGo -- "Go magic or functions found" --> IsGo["Identified as Go"]
    CheckGo -- "No Go indicators" --> CheckDotNet["Check for .NET indicators"]
    
    CheckDotNet -- "COM_DESCRIPTOR entry found" --> IsDotNet["Identified as .NET"]
    CheckDotNet -- "No .NET indicators" --> Unknown
    
    IsRust --> ReturnLanguage["Return Language and Version"]
    IsGo --> ReturnLanguage
    IsDotNet --> ReturnLanguage
    Unknown --> ReturnLanguage
```

The language identification process uses several heuristics:

- **Rust**: Searches for strings matching "rustc/[commit-hash]/library" or "rustc/[version]"
- **Go**: Looks for magic values in the pclntab structure or common Go function names
- **.NET**: Checks for the presence of the COM_DESCRIPTOR entry in the PE header

Sources: [floss/language/identify.py:42-65](), [floss/language/identify.py:68-96](), [floss/language/identify.py:101-176](), [floss/language/identify.py:214-226]()

## Go Language Extraction

Go binaries store strings in a unique way that makes them challenging to extract using general purpose string extraction methods.

### String Blob Identification

Go stores strings in a "string blob" area, which contains all string data in a contiguous memory region. The strings are referenced by pointers through a struct resembling:

```
type String struct {
    Data unsafe.Pointer
    Len  int
}
```

FLOSS identifies these string blobs by:

1. Finding struct String candidates throughout the binary
2. Identifying the longest run of monotonically increasing string lengths (a pattern in Go string blobs)
3. Finding the start and end of this range in memory
4. Extracting all valid UTF-8 strings from this region

```mermaid
flowchart TD
    PE["PE File"] --> CollectCandidates["Collect String Struct Candidates"]
    CollectCandidates --> FindStringBlob["Find String Blob Range"]
    FindStringBlob --> ExtractStrings["Extract Strings from Blob"]
    
    ExtractStrings --> ProcessRefs["Process String References"]
    ProcessRefs --> ValidateUTF8["Validate UTF-8 Strings"]
    ValidateUTF8 --> Results["Return Go Strings"]
    
    subgraph "String Structure Analysis"
        StructFind["find_struct_string_candidates()"]
        BlobRange["find_string_blob_range()"]
        XrefFind["find_lea_xrefs()"]
    end
    
    CollectCandidates --- StructFind
    FindStringBlob --- BlobRange
    ProcessRefs --- XrefFind
```

Sources: [floss/language/go/extract.py:143-207](), [floss/language/go/extract.py:266-389](), [floss/language/utils.py:386-468]()

### Go Stack String Extraction

In addition to the string blob, FLOSS extracts Go stack strings, which are strings constructed on the stack during execution. These are identified by searching for specific assembly patterns in the code section:

- For AMD64 (64-bit) architecture:
  - Pattern: `mov rdx, 64726F7773736150h` (moving string data directly into registers)
  
- For i386 (32-bit) architecture:
  - Pattern: `cmp dword ptr [ebp+0], 73736150h` (comparing stack data with string constants)

Sources: [floss/language/go/extract.py:69-137](), [floss/language/go/extract.py:40-66]()

## Rust Language Extraction

Rust binaries have their own string storage mechanisms that require specialized extraction techniques.

### RDATA Section Analysis

Rust primarily stores strings in the `.rdata` section of the binary. The extraction process:

1. Finds the `.rdata` section in the PE file
2. Extracts all potential UTF-8 strings from this section
3. Identifies cross-references to these strings through LEA, MOV, and PUSH instructions
4. Splits strings at reference points to handle cases where multiple logical strings appear contiguous in memory

```mermaid
flowchart TD
    PE["PE File"] --> FindRDATA["Find .rdata Section"]
    FindRDATA -- "Section found" --> ExtractUTF8["Extract UTF-8 Strings"]
    FindRDATA -- "Section not found" --> NoRustStrings["Return Empty List"]
    
    ExtractUTF8 --> FindXREFs["Find Instruction References"]
    
    subgraph "Reference Finding"
        LEA["find_lea_xrefs()"]
        PUSH["find_push_xrefs()"]
        MOV["find_mov_xrefs()"]
    end
    
    FindXREFs --> LEA
    FindXREFs --> PUSH
    FindXREFs --> MOV
    
    LEA --> SplitStrings["Split Strings at Reference Points"]
    PUSH --> SplitStrings
    MOV --> SplitStrings
    
    SplitStrings --> ValidateUTF8["Validate UTF-8 Strings"]
    ValidateUTF8 --> Results["Return Rust Strings"]
```

Sources: [floss/language/rust/extract.py:122-207](), [floss/language/utils.py:63-68](), [floss/language/utils.py:145-168]()

### Handling Special Cases

Rust strings may be incorrectly parsed as wide strings in some cases. FLOSS includes special handling to fix incorrectly identified wide strings.

Sources: [floss/language/rust/extract.py:39-71]()

## .NET Support

FLOSS identifies .NET binaries by checking the PE header for the presence of the COM_DESCRIPTOR entry. Currently, FLOSS mainly provides detection of .NET binaries but does not have specialized string extraction for this language yet.

Sources: [floss/language/identify.py:214-226]()

## Integration with FLOSS Workflow

Language-specific extraction integrates with the overall FLOSS system by:

1. Running early in the analysis pipeline to determine if specialized extraction is needed
2. Feeding its results into the main FLOSS result collection system
3. Supplementing general string extraction techniques with language-specific extraction

```mermaid
flowchart LR
    Binary["Binary Input"] --> Analysis["Analysis Process"]
    
    subgraph "Analysis Process"
        direction TB
        
        LoadBinary["Load Binary"] --> IdentifyLanguage["identify_language_and_version()"]
        IdentifyLanguage --> LanguageSpecific{"Language Specific?"}
        
        LanguageSpecific -- "Go" --> GoExtract["extract_go_strings()"]
        LanguageSpecific -- "Rust" --> RustExtract["extract_rust_strings()"]
        LanguageSpecific -- "No/Unknown" --> GeneralExtract["General String Extraction"]
        
        GoExtract --> ResultCollection["Result Collection"]
        RustExtract --> ResultCollection
        GeneralExtract --> ResultCollection
        
        ResultCollection --> OutputFormat["Format Output"]
    end
    
    Analysis --> Results["Analysis Results"]
```

Sources: [floss/language/identify.py:42-65](), [floss/language/go/extract.py:392-404](), [floss/language/rust/extract.py:122-134]()

## Performance Considerations

Language-specific extraction can significantly improve string recovery in binaries compiled with supported languages. Tests show extraction rates of over 98% for Go strings compared to general-purpose methods.

The system includes optimizations to handle large binaries efficiently:
- For Go, it prioritizes finding the string blob rather than trying to extract all potential strings
- For Rust, it focuses on the `.rdata` section which typically contains most strings
- Memory views and efficient data structures are used to handle large binaries

Sources: [floss/language/go/coverage.py:73-77](), [tests/test_language_go_coverage.py:37-43](), [floss/language/utils.py:386-468]()

## Language Support Status

| Language | Detection | String Extraction | Stack Strings | Notes |
|----------|-----------|-------------------|--------------|-------|
| Go       | ✓ | ✓ | ✓ | Supports versions 1.12, 1.16, 1.18, 1.20 |
| Rust     | ✓ | ✓ | - | Version detection via commit hash database |
| .NET     | ✓ | - | - | Currently only detection is supported |

Sources: [floss/language/identify.py:177-197](), [floss/language/identify.py:68-96]()

---

# Page: Go Language Support

# Go Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/language/go/coverage.py](floss/language/go/coverage.py)
- [floss/language/go/extract.py](floss/language/go/extract.py)
- [floss/language/identify.py](floss/language/identify.py)
- [floss/language/rust/coverage.py](floss/language/rust/coverage.py)
- [floss/language/rust/extract.py](floss/language/rust/extract.py)
- [floss/render/sanitize.py](floss/render/sanitize.py)
- [tests/test_language_extract_go.py](tests/test_language_extract_go.py)
- [tests/test_language_id.py](tests/test_language_id.py)
- [tests/test_scripts.py](tests/test_scripts.py)

</details>



## Purpose and Scope

This document describes how FLARE-FLOSS identifies and extracts strings from Go language binaries. Go binaries have unique characteristics in how they store strings, requiring specialized extraction techniques beyond generic string extraction methods. The Go language support module enables FLOSS to identify Go binaries, determine their compiler version, and extract strings from both the Go string blob and stack strings.

For information about language identification in general, see [Language Identification](#5.3).

Sources: [floss/language/go/extract.py:15-37](), [floss/language/identify.py:15-39]()

## Go Binary Characteristics

Go binaries have several distinctive features that make them identifiable and require specialized string extraction techniques:

1. **pclntab Structure**: Go binaries contain a structure called "pclntab" with specific magic bytes that vary by Go version
2. **String Storage**: Strings are stored in a contiguous "string blob" area, typically sorted by length
3. **Non-null Terminated**: Unlike C strings, Go strings are not null-terminated but instead use length-prefixed structures
4. **UTF-8 Encoding**: Go strings are conventionally (but not necessarily) UTF-8 encoded

```mermaid
graph TD
    subgraph "Go Binary Structure"
        direction LR
        PE["PE Header"]
        Code[".text Section<br>(Executable Code)"]
        RData[".rdata Section"]
        Data[".data Section"]
        
        subgraph "Go-Specific Structures"
            Pclntab["pclntab<br>(Function Table)"]
            StringBlob["String Blob"]
            StructStringInstances["Struct String Instances"]
        end
        
        PE --> Code
        PE --> RData
        PE --> Data
        
        RData --> Pclntab
        RData --> StringBlob
        RData --> StructStringInstances
        
        StructStringInstances -..-> |"points to"| StringBlob
    end
```

Sources: [floss/language/identify.py:101-211](), [floss/language/go/extract.py:210-262]()

## Go Binary Identification

FLOSS identifies Go binaries by examining:

1. **Magic Bytes**: Searching for Go-specific magic values in the pclntab structure
2. **Common Function Names**: Looking for Go runtime functions like `runtime.main`, `main.main`, etc.

The Go compiler version is determined by the specific magic bytes found:

| Magic Bytes | Go Version |
|-------------|------------|
| `\xfb\xff\xff\xff\x00\x00` | 1.12 |
| `\xfa\xff\xff\xff\x00\x00` | 1.16 |
| `\xf0\xff\xff\xff\x00\x00` | 1.18 |
| `\xf1\xff\xff\xff\x00\x00` | 1.20 |

FLOSS can identify Go binaries even if the magic bytes have been patched or obfuscated by falling back to searching for common Go function names.

```mermaid
flowchart TD
    start["Begin Go Detection"] --> searchMagic["Search for Go Magic Bytes"]
    searchMagic --> foundMagic{"Magic Bytes<br>Found?"}
    
    foundMagic -->|"Yes"| verifyPclntab["Verify pclntab Structure"]
    verifyPclntab --> valid{"Valid<br>Structure?"}
    valid -->|"Yes"| identifyVersion["Identify Go Version"]
    valid -->|"No"| searchFunctions["Search for Common Go Functions"]
    
    foundMagic -->|"No"| searchFunctions
    
    searchFunctions --> foundFunc{"Functions<br>Found?"}
    foundFunc -->|"Yes"| unknownVersion["Go Binary<br>(Unknown Version)"]
    foundFunc -->|"No"| notGo["Not a Go Binary"]
    
    identifyVersion --> goIdentified["Go Binary Identified<br>with Version"]
```

Sources: [floss/language/identify.py:101-197](), [tests/test_language_id.py:9-36]()

## Go String Structure

Go strings are stored as structures consisting of a pointer to the string data and a length:

```
type stringStruct struct {
    str unsafe.Pointer  // pointer to string data
    len int             // length of string
}
```

In memory, this structure is typically 8 bytes (32-bit) or 16 bytes (64-bit) depending on the architecture.

FLOSS locates these string structures throughout the binary, then uses them to identify and extract the actual string data.

```mermaid
graph LR
    subgraph "Go String Memory Layout"
        direction TB
        
        subgraph "String Struct (32-bit)"
            Ptr32["Pointer (4 bytes)"] --> Data
            Len32["Length (4 bytes)"]
        end
        
        subgraph "String Struct (64-bit)"
            Ptr64["Pointer (8 bytes)"] --> Data
            Len64["Length (8 bytes)"]
        end
        
        Data["String Data<br>(UTF-8 bytes)"]
    end
```

Sources: [floss/language/go/extract.py:140-207](), [floss/language/utils.py:24-145]()

## String Blob Extraction

The primary method for extracting strings from Go binaries involves locating and parsing the string blob:

1. **Find Struct String Candidates**: Identify potential Go string structures in the binary
2. **Identify String Blob Range**: Determine the start and end addresses of the string blob
3. **Extract String Pointers**: Collect addresses pointing into the string blob
4. **Extract Strings**: Read UTF-8 strings from the string blob at the identified offsets

The string blob is typically identified by finding the longest monotonically increasing run of string lengths, as Go compilers generally store strings in length-sorted order.

```mermaid
flowchart TD
    start["Begin String Extraction"] --> findCandidates["Find Struct String Candidates"]
    findCandidates --> blobRange["Find String Blob Range"]
    blobRange --> collectPointers["Collect String Blob Pointers"]
    
    collectPointers --> structPointers["Get Pointers from<br>Struct Strings"]
    collectPointers --> findXrefs["Find LEA<br>Cross-References"]
    
    structPointers --> allPointers["All String Blob Pointers"]
    findXrefs --> allPointers
    
    allPointers --> extractStrings["Extract Strings from Offsets"]
    extractStrings --> validateUTF8["Validate UTF-8 Encoding"]
    validateUTF8 --> strings["Extracted Go Strings"]
```

Sources: [floss/language/go/extract.py:266-389](), [floss/language/go/extract.py:143-175]()

## Stack String Extraction

In addition to the string blob, FLOSS extracts stack strings from Go binaries' executable code sections:

1. **Search Code Sections**: Examine executable sections for specific instruction patterns
2. **Apply Architecture-Specific Patterns**: Different patterns for i386 and amd64 architectures
3. **Extract Binary Data**: Extract potential string data from these patterns
4. **Validate UTF-8**: Ensure the extracted data is valid UTF-8

Stack string extraction uses regular expressions to find patterns like these examples:

### AMD64 Pattern Example
```
.text:000000000048FFA9 48 83 FB 0F       cmp     rbx, 0Fh
.text:000000000048FFAD 75 69             jnz     short loc_490018
.text:000000000048FFAF 48 BA 50 61 73... mov     rdx, 64726F7773736150h ; "Password"
```

### I386 Pattern Example
```
.text:0048CED5 81 7D 00 50 61 73 73   cmp     dword ptr [ebp+0], 73736150h ; "Pass"
.text:0048CEDE 66 81 7D 04 77 6F      cmp     word ptr [ebp+4], 6F77h    ; "wo"
.text:0048CEE6 80 7D 06 72            cmp     byte ptr [ebp+6], 72h      ; "r"
```

These patterns are common in Go binaries for string comparisons and other operations.

```mermaid
flowchart TD
    start["Start Stack String Extraction"] --> checkArch{"Check<br>Architecture"}
    
    checkArch -->|"amd64"| amd64Pattern["Apply amd64<br>Regex Pattern"]
    checkArch -->|"i386"| i386Pattern["Apply i386<br>Regex Pattern"]
    
    amd64Pattern --> extract["Extract Binary Data"]
    i386Pattern --> extract
    
    extract --> validate["Validate UTF-8"]
    validate --> strings["Stack Strings"]
```

Sources: [floss/language/go/extract.py:39-137]()

## Implementation Details

### Finding the String Blob

FLOSS uses the fact that Go compilers store strings in length-sorted order (shortest to longest) to efficiently locate the string blob:

1. Find the longest monotonically increasing run of string lengths from candidate struct string instances
2. Use a "mid-point" string to anchor the search for the blob boundaries
3. Search backward and forward for null byte patterns (`\x00\x00\x00\x00`) that typically delimit the string blob

This approach is much more efficient than reading all candidate string instances, which could number in the hundreds of thousands.

```mermaid
flowchart LR
    subgraph "String Blob Detection"
        direction TB
        
        candidates["Struct String Candidates"]
        lengthSort["Sort by Length"]
        findRun["Find Longest Run<br>of Increasing Lengths"]
        midPoint["Select Mid-Point Sample"]
        findBoundaries["Find Blob Boundaries<br>using 00 00 00 00 patterns"]
        
        candidates --> lengthSort
        lengthSort --> findRun
        findRun --> midPoint
        midPoint --> findBoundaries
    end
```

Sources: [floss/language/go/extract.py:210-262](), [floss/language/go/extract.py:143-175]()

### Architecture-Specific Considerations

Go binaries can be compiled for different architectures, with FLOSS specifically supporting:

| Architecture | Description | Stack String Pattern |
|--------------|-------------|---------------------|
| AMD64 (64-bit) | Uses 8-byte pointers and 8-byte lengths | Searches for `mov rdx/rax` instructions with immediate values |
| I386 (32-bit) | Uses 4-byte pointers and 4-byte lengths | Searches for `cmp` instructions with immediate values |

The extraction logic adapts to these differences by using architecture-specific regex patterns and extraction strategies.

Sources: [floss/language/go/extract.py:69-91](), [floss/language/go/extract.py:93-111]()

### Handling Edge Cases

FLOSS includes several mechanisms to handle edge cases in Go string extraction:

1. **Missed Strings Detection**: Detects when strings may have been missed based on length sequence discontinuities
2. **Last String Recovery**: Special handling for the last string in the blob, which may be followed by non-string data
3. **Obfuscation Resistance**: Falls back to function name detection when pclntab structures have been patched
4. **Version Compatibility**: Supports multiple Go compiler versions (1.12, 1.16, 1.18, 1.20) with different string storage schemes

Sources: [floss/language/go/extract.py:341-389](), [floss/language/identify.py:152-176]()

## Testing and Verification

FLOSS includes comprehensive tests to verify Go string extraction functionality:

1. Tests for various string types:
   - Data section strings
   - LEA-MOV instruction pairs referencing strings
   - Strings with newline characters
   - Strings from different architectural implementations

2. Version identification testing:
   - Detection of Go versions from magic bytes
   - Handling of obfuscated binaries with stomped magic bytes

Sources: [tests/test_language_extract_go.py:1-155](), [tests/test_language_id.py:9-36]()

## Performance Considerations

The Go string extraction algorithm is optimized for performance:

1. Uses efficient algorithms to identify the string blob without scanning all potential string instances
2. Employs fast pattern matching for stack string detection
3. Prioritizes string blob extraction, which yields the majority of strings with the least processing overhead

A coverage module is available for evaluating the effectiveness of Go string extraction on specific samples, providing statistics on the percentage of strings successfully extracted.

Sources: [floss/language/go/coverage.py:1-81]()

---

# Page: Rust Language Support

# Rust Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [floss/language/go/coverage.py](floss/language/go/coverage.py)
- [floss/language/go/extract.py](floss/language/go/extract.py)
- [floss/language/identify.py](floss/language/identify.py)
- [floss/language/rust/coverage.py](floss/language/rust/coverage.py)
- [floss/language/rust/extract.py](floss/language/rust/extract.py)
- [floss/language/rust/rust_version_database.py](floss/language/rust/rust_version_database.py)
- [floss/render/sanitize.py](floss/render/sanitize.py)
- [scripts/extract_rust_hashes.py](scripts/extract_rust_hashes.py)
- [tests/test_language_extract_go.py](tests/test_language_extract_go.py)
- [tests/test_language_rust_coverage.py](tests/test_language_rust_coverage.py)
- [tests/test_language_rust_known_binary.py](tests/test_language_rust_known_binary.py)

</details>



## Introduction

This page documents FLARE-FLOSS's support for identifying and extracting strings from Rust-compiled binaries. Rust binaries have specific string storage patterns that differ from other languages, requiring specialized extraction techniques for optimal results. This document covers the detection of Rust-compiled executables, identification of Rust compiler versions, and the specialized string extraction mechanisms employed by FLOSS.

For information about Go string extraction, see [Go Language Support](#5.1). For general language identification mechanisms, see [Language Identification](#5.3).

## Rust Binary Identification

FLOSS can automatically identify if a binary was compiled with the Rust compiler by searching for compiler signature patterns in the static strings. This identification process is performed early in the analysis pipeline.

```mermaid
flowchart TD
    Sample["Binary Sample"] --> StaticExtract["Extract Static Strings"]
    StaticExtract --> RustCheck{"Check for Rust\nSignatures"}
    RustCheck -->|"Match: rustc/version"| RustVersion["Extract Version Number"]
    RustCheck -->|"Match: rustc/commit-hash"| HashLookup["Look Up Hash in Database"]
    HashLookup --> VersionDB[("Rust Version\nDatabase")]
    RustCheck -->|"No Match"| NotRust["Not Rust Binary"]
    RustVersion --> RustDetected["Rust Binary Detected"]
    HashLookup --> RustDetected
    RustDetected --> SpecializedExtraction["Apply Rust-Specific\nExtraction"]
```

Sources: [floss/language/identify.py:68-98](), [floss/language/rust/rust_version_database.py:33-153]()

### Signature Patterns

FLOSS identifies Rust binaries by searching for the following patterns in static strings:

1. Version pattern: `rustc/<version>/library` (e.g., `rustc/1.54.0/library`)
2. Commit hash pattern: `rustc/<hash>[40 characters]/library` (e.g., `rustc/59eed8a2aac0230a8b53e89d4e99d55912ba6b35/library`)

When a commit hash is found, FLOSS looks it up in a comprehensive database of Rust version commit hashes to determine the exact version.

Sources: [floss/language/identify.py:77-80]()

### Version Database

The system maintains a database of 120+ Rust compiler versions mapped to their corresponding commit hashes. This database covers versions from 0.1 to the latest releases (currently up to 1.74.1) and is regularly updated.

| Commit Hash | Rust Version |
|-------------|--------------|
| a28077b28a02b92985b3a3faecf92813155f1ea1 | 1.74.1 |
| 79e9716c980570bfd1f666e3b16ac583f0168962 | 1.74.0 |
| cc66ad468955717ab92600c770da8c1601a4ff33 | 1.73.0 |
| ... | ... |
| 16e4369fe3b5f00aa3cdc584a4e41c51c0d3ca8a | 0.1 |

The database can be regenerated or updated using the `extract_rust_hashes.py` script, which scrapes version information from the Rust repository.

Sources: [floss/language/rust/rust_version_database.py:33-153](), [scripts/extract_rust_hashes.py:26-106]()

## Rust String Extraction Mechanism

Rust binaries store strings differently from other languages. The string extraction process for Rust binaries focuses on the `.rdata` section and employs specialized techniques to handle Rust's string storage patterns.

```mermaid
flowchart TD
    RustBinary["Rust Binary"] --> LoadPE["Load PE File"]
    LoadPE --> FindRData["Locate .rdata Section"]
    FindRData --> ExtractStrings["Extract Initial Strings"]
    ExtractStrings --> FixWideStrings["Fix Wide String Misinterpretations"]
    FixWideStrings --> FilterUTF8["Filter & Transform UTF-8 Strings"]
    
    FindRData --> FindXRefs["Find Cross-References\nto String Data"]
    FindXRefs --> StructString["Struct String Candidates"]
    FindXRefs --> LEAXrefs["LEA Instruction Xrefs"]
    FindXRefs --> ArchSpecific["Architecture-Specific Xrefs"]
    
    ArchSpecific -->|"x86 (i386)"| MOVXrefs["MOV Instruction Xrefs"]
    ArchSpecific -->|"x86 (i386)"| PUSHXrefs["PUSH Instruction Xrefs"]
    
    StructString --> SplitStrings["String Splitting at Reference Points"]
    LEAXrefs --> SplitStrings
    MOVXrefs --> SplitStrings
    PUSHXrefs --> SplitStrings
    
    FilterUTF8 --> ResultCollection["Result Collection"]
    SplitStrings --> ResultCollection
```

Sources: [floss/language/rust/extract.py:122-134](), [floss/language/rust/extract.py:151-207]()

### .rdata Section Analysis

The primary focus of Rust string extraction is the `.rdata` section of PE files, which typically contains most of the string data in Rust binaries. The extraction process:

1. Locates the `.rdata` section in the PE file
2. Extracts all potential string data from this section
3. Applies specialized filtering and transformation for Rust string patterns

Sources: [floss/language/rust/extract.py:151-165]()

### String Blob Handling

Rust strings in the `.rdata` section are extracted using the `binary2strings` module, which can identify UTF-8 and wide string patterns. However, special handling is required for Rust strings:

1. Wide string correction: The system fixes potential misinterpretation of UTF-8 strings as wide strings
2. UTF-8 filtering: Only UTF-8 strings are considered for further processing
3. Offset adjustment: String offsets are adjusted relative to the start of the `.rdata` section

Sources: [floss/language/rust/extract.py:39-71](), [floss/language/rust/extract.py:74-92]()

### String Reference Discovery

To accurately identify and extract strings, FLOSS analyzes how strings are referenced in the code. This includes:

1. Finding structure string candidates (similar to Go extraction)
2. Identifying cross-references using LEA instructions (common to both x86 and x64)
3. Architecture-specific reference patterns:
   - For 32-bit (i386): Additional MOV and PUSH instruction references
   - For 64-bit (AMD64): Primarily LEA instruction references

Sources: [floss/language/rust/extract.py:177-197]()

### String Splitting

A unique aspect of Rust string extraction is the string splitting mechanism. When a reference points to a location within a larger string, FLOSS splits the string at that point to extract potentially separate strings. This helps handle cases where:

1. Multiple logical strings are stored contiguously
2. String references point to substrings within larger data blocks

The splitting function:
1. Checks if a reference address falls within an existing string
2. Splits the string at the reference point
3. Creates new string objects for each part (if they meet the minimum length requirement)
4. Removes the original string from the collection

Sources: [floss/language/rust/extract.py:95-120]()

## Version Support and Testing

FLOSS's Rust support is tested against a wide range of Rust compiler versions, from 1.56.0 through 1.70.0, for both 32-bit and 64-bit architectures. The testing methodology ensures that strings like "the quick brown fox jumps over the lazy dog" and others are correctly extracted across different Rust versions.

The system has been validated with over 88% extraction coverage across various Rust binaries, including real-world samples not specifically crafted for testing.

Sources: [tests/test_language_rust_known_binary.py:64-137](), [tests/test_language_rust_coverage.py:12-57]()

## Integration with FLOSS Pipeline

Rust string extraction is fully integrated into the FLOSS analysis pipeline. When a binary is identified as Rust-compiled, the specialized extraction techniques are automatically applied.

```mermaid
flowchart LR
    Binary["Binary Input"] --> LangID["Language Identification"]
    LangID -->|"Rust"| RustExtract["Rust String Extraction"]
    LangID -->|"Go"| GoExtract["Go String Extraction"]
    LangID -->|"Other/Unknown"| GenericExtract["Generic String Extraction"]
    
    RustExtract --> RdataSection["Extract from .rdata"]
    RdataSection --> StringBlob["String Blob Analysis"]
    StringBlob --> SplitStrings["Split Strings at References"]
    
    RustExtract --> Results["Result Collection"]
    GoExtract --> Results
    GenericExtract --> Results
    SplitStrings --> Results
    
    Results --> ResultDoc["Result Document"]
```

Sources: [floss/language/identify.py:42-65](), [floss/language/rust/extract.py:122-134]()

### Performance Considerations

For Rust binaries, the string extraction process does not need a minimum blob length threshold (unlike Go binaries), as Rust string blobs tend to be smaller and more distributed. This is reflected in the coverage analysis with a blob length of 0.

Sources: [floss/language/rust/coverage.py:76-79]()

## Limitations

While FLOSS provides robust support for Rust binaries, there are some limitations:

1. String extraction is primarily focused on the `.rdata` section and may miss strings stored elsewhere
2. Advanced instruction patterns like `movdqa` in 64-bit binaries are not fully supported
3. Some string patterns specific to newer Rust versions may not be correctly handled

These limitations are documented in the code comments and are areas for potential future improvement.

Sources: [floss/language/rust/extract.py:190-193](), [floss/language/rust/extract.py:173-176]()

---

# Page: Language Identification

# Language Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/language/go/coverage.py](floss/language/go/coverage.py)
- [floss/language/go/extract.py](floss/language/go/extract.py)
- [floss/language/identify.py](floss/language/identify.py)
- [floss/language/rust/coverage.py](floss/language/rust/coverage.py)
- [floss/language/rust/extract.py](floss/language/rust/extract.py)
- [floss/render/sanitize.py](floss/render/sanitize.py)
- [tests/test_language_extract_go.py](tests/test_language_extract_go.py)
- [tests/test_language_id.py](tests/test_language_id.py)
- [tests/test_scripts.py](tests/test_scripts.py)

</details>



## Overview

This page documents FLARE-FLOSS's language identification system, which detects the programming language used in compiled binaries. Language identification is a critical component that enables FLOSS to apply specialized string extraction techniques tailored to specific programming languages.

The system currently supports identification of Go, Rust, and .NET binaries, with version detection capabilities for Go and Rust. Accurate language identification improves string extraction results by enabling language-specific algorithms described in [Go Language Support](#5.1) and [Rust Language Support](#5.2).

Sources: [floss/language/identify.py:31-39]()

## Language Identification Process

### Process Flow

```mermaid
flowchart TD
    Start["Binary File"] --> DetectRust["Check for Rust Indicators"]
    DetectRust -->|"Yes"| RustBinary["Identified as Rust"]
    DetectRust -->|"No"| ValidatePE["Validate as PE File"]
    
    ValidatePE -->|"Invalid PE"| UnknownBinary["Identified as Unknown"]
    ValidatePE -->|"Valid PE"| DetectGo["Check for Go Indicators"]
    
    DetectGo -->|"Yes"| GoBinary["Identified as Go"]
    DetectGo -->|"No"| DetectDotNet["Check for .NET Indicators"]
    
    DetectDotNet -->|"Yes"| DotNetBinary["Identified as .NET"]
    DetectDotNet -->|"No"| UnknownBinary
    
    RustBinary --> ReturnResult["Return Language & Version"]
    GoBinary --> ReturnResult
    DotNetBinary --> ReturnResult
    UnknownBinary --> ReturnResult
```

The language identification process follows a specific sequence, checking for language indicators in a priority order:

1. Check if the binary is a Rust executable by searching for Rust compiler-specific strings
2. Validate the file as a valid PE (Windows executable)
3. Check if the binary is a Go executable by searching for Go-specific structures 
4. Check if the binary is a .NET executable by examining PE header entries
5. If no language is identified, mark the binary as "unknown"

Sources: [floss/language/identify.py:42-65](), [tests/test_language_id.py:9-36]()

### Language Enum

The Language identification system uses an enumeration to represent the detected language:

```
Language.GO - Go binaries
Language.RUST - Rust binaries
Language.DOTNET - .NET binaries 
Language.UNKNOWN - Language couldn't be identified
Language.DISABLED - Language identification disabled
```

Sources: [floss/language/identify.py:34-39]()

## Language Detection Techniques

### Go Binary Detection

Go binaries are identified using two primary techniques:

1. **Magic Bytes Detection**: Examines the binary for Go pclntab (PC Line Table) structure magic headers
2. **Function Name Detection**: Searches for Go-specific function names as fallback

```mermaid
flowchart TD
    Start["Start Go Detection"] --> MagicBytes["Search for pclntab Magic Bytes:
    0xf0ffffff0000 (Go 1.18)
    0xfbffffff0000 (Go 1.12)
    0xfaffffff0000 (Go 1.16)
    0xf1ffffff0000 (Go 1.20)"]
    
    MagicBytes -->|"Found"| VerifyHeader["Verify pclntab Header
    (pc_quanum, pointer_size)"]
    MagicBytes -->|"Not Found"| FallbackSearch["Search for Go Function Names:
    runtime.main, main.main, 
    runtime.gcWork, etc."]
    
    VerifyHeader -->|"Valid"| GoDetected["Go Binary Detected 
    (with Version)"]
    VerifyHeader -->|"Invalid"| NotGo["Not a Go Binary"]
    
    FallbackSearch -->|"Found"| GoDetectedNoVer["Go Binary Detected
    (Unknown Version)"]
    FallbackSearch -->|"Not Found"| NotGo
```

FLOSS can detect the Go compiler version based on the magic bytes found:

| Magic Bytes | Go Version |
|-------------|------------|
| `0xfbffffff0000` | Go 1.12 |
| `0xfaffffff0000` | Go 1.16 |
| `0xf0ffffff0000` | Go 1.18 |
| `0xf1ffffff0000` | Go 1.20 |

Sources: [floss/language/identify.py:101-197](), [tests/test_language_id.py:12-16]()

### Rust Binary Detection

Rust binaries are identified by searching for specific string patterns that indicate the Rust compiler:

1. **Version String**: Searches for `rustc/[version]/library` patterns (e.g., `rustc/1.54.0/library`)
2. **Commit Hash**: Searches for `rustc/[commit-hash]/library` patterns and maps to known versions

```mermaid
flowchart TD
    Start["Start Rust Detection"] --> SearchStrings["Search Static Strings"]
    SearchStrings --> VersionPattern["Look for Pattern:
    rustc/[version]/library"]
    SearchStrings --> HashPattern["Look for Pattern:
    rustc/[commit-hash]/library"]
    
    VersionPattern -->|"Found"| ExtractVersion["Extract Version Number"]
    HashPattern -->|"Found"| LookupHash["Look Up Hash in Database"]
    
    VersionPattern -->|"Not Found"| NotRust["Not a Rust Binary"]
    HashPattern -->|"Not Found"| NotRust
    
    ExtractVersion --> RustDetected["Rust Binary Detected
    (with Version)"]
    
    LookupHash -->|"Known Hash"| RustDetectedHash["Rust Binary Detected
    (with Version from Hash)"]
    LookupHash -->|"Unknown Hash"| RustDetectedUnknown["Rust Binary Detected
    (Unknown Version)"]
```

Sources: [floss/language/identify.py:68-98](), [tests/test_language_id.py:19]()

### .NET Binary Detection

.NET binaries are identified by checking the PE file header for the presence of COM Descriptor directory entries:

```mermaid
flowchart TD
    Start["Start .NET Detection"] --> CheckPE["Check PE Optional Header"]
    CheckPE --> CheckCOM["Check COM Descriptor Directory
    (IMAGE_DIRECTORY_ENTRY_COM_DESCRIPTOR)"]
    
    CheckCOM -->|"Present & Non-Zero"| DotNetDetected[".NET Binary Detected"]
    CheckCOM -->|"Missing or Zero"| NotDotNet["Not a .NET Binary"]
```

Sources: [floss/language/identify.py:214-226](), [tests/test_language_id.py:21]()

## Integration with FLOSS Architecture

The language identification system is a core component of FLOSS's string extraction pipeline. It enables FLOSS to select the appropriate string extraction techniques based on the detected programming language.

```mermaid
flowchart TD
    subgraph "FLOSS Pipeline"
        direction LR
        InputBinary["Binary Input"]
        StaticStrings["Extract Static Strings"]
        LangID["Language Identification"]
        StringExtraction["String Extraction"]
        
        InputBinary --> StaticStrings
        StaticStrings --> LangID
        LangID --> StringExtraction
        StringExtraction --> Results["Results"]
    end
    
    subgraph "Language Identification"
        direction TB
        DetectRust["Rust Detection"]
        DetectGo["Go Detection"]
        DetectDotNet[".NET Detection"]
        
        DetectRust --> |"Yes"| SpecRustExtract["Rust-Specific Extraction"]
        DetectRust --> |"No"| DetectGo
        DetectGo --> |"Yes"| SpecGoExtract["Go-Specific Extraction"]
        DetectGo --> |"No"| DetectDotNet
        DetectDotNet --> |"Yes"| SpecDotNetExtract[".NET-Specific Extraction"]
        DetectDotNet --> |"No"| GenericExtract["Generic Extraction"]
    end
    
    LangID --> "Language Identification"
    "Language Identification" --> StringExtraction
```

When a binary's language is identified:
1. Language-specific string extraction techniques are applied
2. For Go binaries, FLOSS extracts strings from Go string blobs and stack strings
3. For Rust binaries, FLOSS extracts strings from Rust string patterns in the .rdata section
4. For unidentified binaries, FLOSS applies generic string extraction techniques

Sources: [floss/language/identify.py:42-65](), [floss/language/go/extract.py:392-404](), [floss/language/rust/extract.py:122-134]()

## API Reference

### Main Functions

The primary function for language identification is `identify_language_and_version`:

```python
def identify_language_and_version(sample: Path, static_strings: Iterable[StaticString]) -> Tuple[Language, str]:
```

This function takes a binary sample path and a collection of static strings extracted from the binary, and returns a tuple containing:
1. The identified language (as a `Language` enum value)
2. The detected version string (or "version unknown" if not detected)

Sources: [floss/language/identify.py:42-65]()

### Supporting Functions

- `get_if_rust_and_version`: Determines if a binary is compiled with Rust and its version
- `get_if_go_and_version`: Determines if a binary is compiled with Go and its version
- `is_dotnet_bin`: Determines if a binary is a .NET assembly

Sources: [floss/language/identify.py:68-98](), [floss/language/identify.py:101-197](), [floss/language/identify.py:214-226]()

## Testing

The language identification system is tested with various sample binaries, including Go, Rust, .NET, and other file types:

```python
@pytest.mark.parametrize(
    "binary_file, expected_result, expected_version",
    [
        ("data/language/go/go-hello/bin/go-hello.exe", Language.GO, "1.20"),
        # Go sample with stomped PCNLTAB magic bytes
        ("data/language/go/go-unknown-binaries/bin/8f62cfdb7b29fdc39131d8b43a32ae705854db96e340b78991bc9b43b32b4eb8.exe_", 
         Language.GO, VERSION_UNKNOWN_OR_NA),
        ("data/language/rust/rust-hello/bin/rust-hello.exe", Language.RUST, "1.69.0"),
        ("data/test-decode-to-stack.exe", Language.UNKNOWN, VERSION_UNKNOWN_OR_NA),
        ("data/language/dotnet/dotnet-hello/bin/dotnet-hello.exe", Language.DOTNET, VERSION_UNKNOWN_OR_NA),
        ("data/src/shellcode-stackstrings/bin/shellcode-stackstrings.bin", Language.UNKNOWN, VERSION_UNKNOWN_OR_NA),
    ],
)
```

Sources: [tests/test_language_id.py:9-36]()

## Use in Language-Specific Extraction

Language identification results are used to determine which extraction techniques to apply:

1. For Go binaries, FLOSS uses specialized techniques to extract Go string blobs and stack strings
2. For Rust binaries, FLOSS applies Rust-specific extraction techniques for the .rdata section
3. For .NET binaries, FLOSS can apply .NET-specific analysis

The extraction methods for each language are described in detail in [Go Language Support](#5.1) and [Rust Language Support](#5.2).

Sources: [floss/language/go/extract.py:392-404](), [floss/language/rust/extract.py:122-134]()

---

# Page: Results Processing and Rendering

# Results Processing and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/features/extract.py](floss/features/extract.py)
- [floss/identify.py](floss/identify.py)
- [floss/main.py](floss/main.py)
- [floss/render/default.py](floss/render/default.py)
- [floss/render/json.py](floss/render/json.py)
- [floss/results.py](floss/results.py)
- [floss/tightstrings.py](floss/tightstrings.py)
- [floss/utils.py](floss/utils.py)

</details>



This document describes how FLARE-FLOSS processes extracted strings and renders results for output. The results processing system collects various types of extracted strings, organizes them into a structured document, and renders them in different formats for human or machine consumption. For information about the extraction methods themselves, see [String Extraction System](#4).

## Overview of Results Processing

FLOSS organizes all extracted strings into a unified `ResultDocument` structure that maintains both the extracted data and metadata about the analysis process. This document is then passed to renderers that format the output according to user preferences.

```mermaid
flowchart LR
    subgraph "String Extraction"
        Static["Static Strings"]
        Language["Language-Specific Strings"]
        Stack["Stack Strings"]
        Tight["Tight Strings"]
        Decoded["Decoded Strings"]
    end
    
    subgraph "Results Collection"
        ResultDoc["ResultDocument"]
        Meta["Metadata"]
        Analysis["Analysis Settings"]
        Strings["Extracted Strings"]
        
        ResultDoc --- Meta
        ResultDoc --- Analysis
        ResultDoc --- Strings
    end
    
    subgraph "Rendering"
        DefaultRender["Default Text Renderer"]
        JSONRender["JSON Renderer"]
    end
    
    Static --> ResultDoc
    Language --> ResultDoc
    Stack --> ResultDoc
    Tight --> ResultDoc
    Decoded --> ResultDoc
    
    ResultDoc --> DefaultRender
    ResultDoc --> JSONRender
    
    DefaultRender --> TextOut["Text Output"]
    JSONRender --> JSONOut["JSON Output"]
```

Sources: [floss/main.py:580-585](), [floss/main.py:825-836](), [floss/results.py:220-232]()

## Results Data Model

The results system is built around a hierarchical data model that organizes all extracted information.

```mermaid
classDiagram
    class ResultDocument {
        metadata: Metadata
        analysis: Analysis
        strings: Strings
    }
    
    class Metadata {
        file_path: str
        version: str
        imagebase: int
        min_length: int
        runtime: Runtime
        language: str
        language_version: str
        language_selected: str
    }
    
    class Analysis {
        enable_static_strings: bool
        enable_stack_strings: bool
        enable_tight_strings: bool
        enable_decoded_strings: bool
        functions: Functions
    }
    
    class Strings {
        static_strings: List[StaticString]
        stack_strings: List[StackString]
        tight_strings: List[TightString]
        decoded_strings: List[DecodedString]
        language_strings: List[StaticString]
        language_strings_missed: List[StaticString]
    }
    
    class Functions {
        discovered: int
        library: int
        analyzed_stack_strings: int
        analyzed_tight_strings: int
        analyzed_decoded_strings: int
        decoding_function_scores: Dict
    }
    
    class Runtime {
        start_date: datetime
        total: float
        vivisect: float
        find_features: float
        static_strings: float
        language_strings: float
        stack_strings: float
        decoded_strings: float
        tight_strings: float
    }
    
    class StringBase {
        string: str
        encoding: StringEncoding
    }
    
    class StaticString {
        string: str
        offset: int
        encoding: StringEncoding
    }
    
    class StackString {
        function: int
        string: str
        encoding: StringEncoding
        program_counter: int
        stack_pointer: int
        original_stack_pointer: int
        offset: int
        frame_offset: int
    }
    
    class TightString {
        <<extends StackString>>
    }
    
    class DecodedString {
        address: int
        address_type: AddressType
        string: str
        encoding: StringEncoding
        decoded_at: int
        decoding_routine: int
    }
    
    ResultDocument *-- Metadata
    ResultDocument *-- Analysis
    ResultDocument *-- Strings
    
    Analysis *-- Functions
    Metadata *-- Runtime
    
    StringBase <|-- StaticString
    StringBase <|-- StackString
    StringBase <|-- DecodedString
    StackString <|-- TightString
    
    Strings *-- StaticString
    Strings *-- StackString
    Strings *-- TightString
    Strings *-- DecodedString
```

Sources: [floss/results.py:51-220]()

### String Types

FLOSS collects and processes several types of strings, each with specific attributes:

| String Type | Class | Description | Unique Attributes |
|-------------|-------|-------------|-------------------|
| Static Strings | `StaticString` | Strings found directly in the binary | `offset` - Location in the file |
| Stack Strings | `StackString` | Strings constructed on the stack | `function`, `program_counter`, `stack_pointer`, `frame_offset` |
| Tight Strings | `TightString` | Special form of stack strings from tight loops | Same as `StackString` (subclass) |
| Decoded Strings | `DecodedString` | Strings created by decoding routines | `address`, `address_type`, `decoded_at`, `decoding_routine` |
| Language Strings | `StaticString` | Language-specific strings (Go, Rust) | Same as `StaticString` |

Sources: [floss/results.py:57-133]()

## Results Collection Process

During analysis, FLOSS gradually builds the `ResultDocument` by adding extracted strings as they are discovered:

```mermaid
sequenceDiagram
    participant Main as "FLOSS Main"
    participant Static as "Static String Extractor"
    participant Stack as "Stack String Extractor"
    participant Tight as "Tight String Extractor"
    participant Decoded as "Decoded String Extractor"
    participant Language as "Language-Specific Extractor"
    participant Results as "ResultDocument"
    
    Main->>Results: Create ResultDocument
    Main->>Results: Set metadata (file path, min_length)
    
    Main->>Static: Extract static strings
    Static-->>Results: Add static_strings
    
    alt Language Detected
        Main->>Language: Extract language-specific strings
        Language-->>Results: Add language_strings
    end
    
    alt Stack String Analysis Enabled
        Main->>Stack: Extract stack strings
        Stack-->>Results: Add stack_strings
    end
    
    alt Tight String Analysis Enabled
        Main->>Tight: Extract tight strings
        Tight-->>Results: Add tight_strings
    end
    
    alt Decoded String Analysis Enabled
        Main->>Decoded: Extract decoded strings
        Decoded-->>Results: Add decoded_strings
    end
    
    Main->>Results: Set runtime statistics
```

Sources: [floss/main.py:584-826]()

## Rendering System

Once all strings have been collected, FLOSS renders the results according to the user's preferences. There are two primary renderers:

1. **Default Text Renderer** - Human-readable output with sections for each string type
2. **JSON Renderer** - Machine-readable structured output

### Rendering Process Flow

```mermaid
flowchart TD
    ResultDoc["ResultDocument"]
    
    subgraph "Render Selection"
        direction LR
        JsonFlag{"--json flag?"}
        ResultDoc --> JsonFlag
        JsonFlag -->|Yes| JsonRender["JSON Renderer"]
        JsonFlag -->|No| TextRender["Default Text Renderer"]
    end
    
    subgraph "Text Rendering Process"
        direction TB
        Meta["Render Metadata"]
        StaticSection["Render Static Strings"]
        LangSection["Render Language Strings"]
        StackSection["Render Stack Strings"]
        TightSection["Render Tight Strings"]
        DecodedSection["Render Decoded Strings"]
        
        TextRender --> Meta
        Meta --> StaticSection
        StaticSection --> LangSection
        LangSection --> StackSection
        StackSection --> TightSection
        TightSection --> DecodedSection
    end
    
    TextRender --> TextOutput["Text Output"]
    JsonRender --> JsonOutput["JSON Output"]
```

Sources: [floss/main.py:827-834](), [floss/render/default.py:330-379]()

### Default Text Renderer

The default renderer organizes output into clear sections and handles different verbosity levels:

1. **Basic Mode**: Shows just the strings themselves
2. **Verbose Mode**: Shows strings with additional context (offsets, function addresses)
3. **Very Verbose Mode**: Shows detailed information about string context and location

#### Text Output Structure

```
FLARE FLOSS RESULTS (version X.Y.Z)

+-----------------+------------------+
| file path       | /path/to/binary  |
| identified lang | go (1.18)        |
| extracted strings                  |
|  static strings | 123 (789 chars)  |
|   language str  | 45 (345 chars)   |
|  stack strings  | 67               |
|  tight strings  | 12               |
|  decoded strings| 89               |
+-----------------+------------------+

---------------------------------
 FLOSS STATIC STRINGS (123)
---------------------------------

+--------------------------------+
| FLOSS STATIC STRINGS: ASCII (100) |
+--------------------------------+

string1
string2
...

+------------------------------------+
| FLOSS STATIC STRINGS: UTF-16LE (23) |
+------------------------------------+

stringA
stringB
...

... [other string sections] ...
```

Sources: [floss/render/default.py:60-167](), [floss/render/default.py:279-314]()

### JSON Renderer

The JSON renderer serializes the entire `ResultDocument` to a structured JSON format for machine consumption and integration with other tools.

```json
{
  "analysis": {
    "enable_decoded_strings": true,
    "enable_stack_strings": true,
    "enable_static_strings": true,
    "enable_tight_strings": true,
    "functions": {
      "analyzed_decoded_strings": 20,
      "analyzed_stack_strings": 156,
      "analyzed_tight_strings": 8,
      "decoded_function_scores": {
        "4198400": {
          "score": 0.825,
          "xrefs_to": 12
        },
        "4199552": {
          "score": 0.743,
          "xrefs_to": 8
        }
      },
      "discovered": 184,
      "library": 23
    }
  },
  "metadata": {
    "file_path": "/path/to/sample.exe",
    "imagebase": 4194304,
    "language": "go",
    "language_selected": "",
    "language_version": "1.18",
    "min_length": 4,
    "runtime": {
      "decoded_strings": 1.2345,
      "find_features": 0.5432,
      "language_strings": 0.2345,
      "stack_strings": 0.8765,
      "start_date": "2023-05-01T14:32:15Z",
      "static_strings": 0.1234,
      "tight_strings": 0.4321,
      "total": 3.5442,
      "vivisect": 1.1234
    },
    "version": "3.0.0"
  },
  "strings": {
    "decoded_strings": [...],
    "language_strings": [...],
    "language_strings_missed": [...],
    "stack_strings": [...],
    "static_strings": [...],
    "tight_strings": [...]
  }
}
```

Sources: [floss/render/json.py:23-44]()

## Verbosity Control

The rendering system supports different verbosity levels to control the amount of detail shown:

| Verbosity Level | Flag | Description | Output Detail |
|-----------------|------|-------------|---------------|
| Default | (none) | Basic output | Just the strings |
| Verbose | `-v` | Detailed output | Strings with offsets and context |
| Very Verbose | `-vv` | Most detailed | Additional function information, scores, etc. |

The verbosity setting particularly affects how much contextual information is displayed for each string type:

- For static strings: Adds file offsets
- For stack strings: Adds function address, frame offset, and program counter
- For decoded strings: Adds decoding function details and memory locations

Sources: [floss/render/default.py:169-276]()

## Result Document API

The `ResultDocument` class provides several methods for working with results:

1. **Creating and populating**: Main initialization with metadata and analysis settings
2. **Loading from file**: Parse JSON files of previous analysis results
3. **Filtering**: Filter results by string length or specific functions

```python
# Example of main flow:
results = ResultDocument(metadata=Metadata(file_path=str(sample), min_length=args.min_length), 
                         analysis=analysis)
# Populate results with extracted strings
results.strings.static_strings = static_strings
results.strings.stack_strings = stack_strings
# etc.

# Render results
if args.json:
    output = floss.render.json.render(results)
else:
    output = floss.render.default.render(results, args.verbose, args.quiet, args.color)
```

Sources: [floss/main.py:580-835](), [floss/results.py:229-319]()

## Integration with Analysis Pipeline

The results processing and rendering system integrates with the overall FLOSS analysis pipeline:

```mermaid
flowchart TB
    subgraph "Analysis Phase"
        Sample["Binary Sample"]
        StringExtract["String Extractors"]
        ResultCollect["ResultDocument Creation"]
        
        Sample --> StringExtract
        StringExtract --> ResultCollect
    end
    
    subgraph "Rendering Phase"
        RenderSelect{"JSON or Text?"}
        TextRenderer["floss.render.default.render()"]
        JSONRenderer["floss.render.json.render()"]
        
        ResultCollect --> RenderSelect
        RenderSelect -->|Text| TextRenderer
        RenderSelect -->|JSON| JSONRenderer
    end
    
    TextRenderer --> TextOutput["Text Output"]
    JSONRenderer --> JSONOutput["JSON Output"]
    
    JSONOutput --> ExternalTools["External RE Tools"]
```

Sources: [floss/main.py:510-836]()

## Extending the Results System

To extend the results system with new string types or rendering formats:

1. Define new string classes in `results.py` (extending existing base classes as needed)
2. Add fields to the `Strings` dataclass to store the new string types
3. Update the appropriate renderer(s) to display the new string types
4. Modify the analysis pipeline to populate the new string types

Sources: [floss/results.py:57-133](), [floss/render/default.py:330-379]()

## Conclusion

The Results Processing and Rendering system in FLARE-FLOSS provides a flexible framework for collecting, organizing, and presenting extracted strings. By separating the data model from the rendering layer, it allows for multiple output formats while maintaining a consistent internal representation of the analysis results.

---

# Page: Integration with Reverse Engineering Tools

# Integration with Reverse Engineering Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [floss/strings.py](floss/strings.py)
- [scripts/idaplugin.py](scripts/idaplugin.py)
- [scripts/render-binja-import-script.py](scripts/render-binja-import-script.py)
- [scripts/render-ghidra-import-script.py](scripts/render-ghidra-import-script.py)
- [scripts/render-ida-import-script.py](scripts/render-ida-import-script.py)
- [scripts/render-r2-import-script.py](scripts/render-r2-import-script.py)
- [scripts/render-x64dbg-database.py](scripts/render-x64dbg-database.py)
- [tests/conftest.py](tests/conftest.py)

</details>



## Purpose and Scope

This document describes how FLARE-FLOSS integrates with popular reverse engineering tools, enabling analysts to import and visualize extracted strings directly within their preferred analysis environment. FLOSS provides integration capabilities with IDA Pro, Ghidra, x64dbg, Binary Ninja, and Radare2, allowing malware analysts to conveniently apply FLOSS's string extraction capabilities while maintaining their familiar workflow.

For information about the string extraction functionality itself, see [String Extraction System](#4).

## Integration Overview

FLOSS provides two primary integration methods with reverse engineering tools:

1. **Direct plugin integration** - Currently available for IDA Pro, allowing FLOSS to be run directly from within the tool
2. **Import script generation** - Available for all supported tools, which allows importing FLOSS results into the tool after analysis

### Integration Workflow Diagram

```mermaid
flowchart LR
    subgraph "Analysis Phase"
        Binary["Binary File"] --> FLOSS["FLOSS CLI"]
        FLOSS --> ResultJSON["Result Document (JSON)"]
    end
    
    subgraph "Import Phase"
        ResultJSON --> Renderers["Script Generators"]
        
        Renderers --> IDAScript["IDA Script"]
        Renderers --> GhidraScript["Ghidra Script"]
        Renderers --> X64dbgDB["x64dbg Database"]
        Renderers --> BinjaScript["Binary Ninja Script"]
        Renderers --> R2Script["Radare2 Script"]
    end
    
    subgraph "RE Tool Integration"
        IDAScript --> IDA["IDA Pro"]
        GhidraScript --> Ghidra["Ghidra"]
        X64dbgDB --> X64dbg["x64dbg"]
        BinjaScript --> Binja["Binary Ninja"]
        R2Script --> R2["Radare2"]
    end
    
    subgraph "Direct Integration"
        Binary --> IDAPlugin["IDA Plugin"] --> IDA
    end
```

Sources: [scripts/idaplugin.py](), [scripts/render-ida-import-script.py](), [scripts/render-ghidra-import-script.py](), [scripts/render-x64dbg-database.py](), [scripts/render-binja-import-script.py](), [scripts/render-r2-import-script.py]()

## JSON Result Document

The core of FLOSS's integration system is the JSON result document, which serves as an interchange format between FLOSS and reverse engineering tools. This document contains all extracted strings (static, stack, tight, and decoded) along with their metadata.

To generate this document:

```
floss suspicious.exe -j > floss-results.json
```

The result document contains:
- Metadata about the analyzed file
- Static strings
- Stack strings
- Tight strings
- Decoded strings
- Function metadata

## Tool-Specific Integrations

### IDA Pro Integration

FLOSS offers two methods for integration with IDA Pro:

#### 1. Direct Plugin Integration

The IDA plugin provides a direct way to run FLOSS analysis within the IDA environment.

```mermaid
flowchart TD
    IDA["IDA Pro Database"] --> Plugin["FLOSS IDA Plugin"]
    Plugin --> VivWorkspace["Load/Create Vivisect Workspace"]
    VivWorkspace --> Analysis["Run FLOSS Analysis"]
    Analysis --> Strings["Extract Strings"]
    
    subgraph "Results Processing"
        Strings --> DecodedStrings["Decoded Strings"]
        Strings --> StackStrings["Stack Strings"]
        Strings --> TightStrings["Tight Strings"]
    end
    
    DecodedStrings --> Comments["Add IDA Comments"]
    StackStrings --> StackComments["Add Stack Variable Comments"]
    TightStrings --> TightComments["Add Tight String Comments"]
```

Sources: [scripts/idaplugin.py:166-231]()

#### 2. Import Script Generation

For cases where direct integration isn't preferred, you can generate an IDA Python script from FLOSS results:

1. Run FLOSS with the JSON output option
2. Generate an IDA Python script from the results
3. Execute the script in IDA Pro

```
floss suspicious.exe -j > floss-results.json
python render-ida-import-script.py floss-results.json > apply_floss.py
```

The generated script creates appropriate comments in IDA at the locations where strings were found.

Sources: [scripts/render-ida-import-script.py:47-131]()

### Ghidra Integration

FLOSS integrates with Ghidra through a script generator that creates a Ghidra Python script from FLOSS results.

```mermaid
flowchart TD
    FLOSS["FLOSS Analysis"] --> Results["JSON Results"]
    Results --> Generator["Ghidra Script Generator"]
    Generator --> Script["Ghidra Python Script"]
    
    Script --> EOLComments["Add EOL Comments"]
    Script --> Bookmarks["Create Bookmarks"]
    
    subgraph "Bookmark Types"
        Bookmarks --> DecodedBookmarks["decoded_string"]
        Bookmarks --> StackBookmarks["stackstring"]
    end
```

Usage:
```
floss suspicious.exe -j > floss-results.json
python render-ghidra-import-script.py floss-results.json > apply_floss.py
```

The generated script can be run within Ghidra to create end-of-line (EOL) comments and bookmarks for the strings found by FLOSS.

Sources: [scripts/render-ghidra-import-script.py:40-117]()

### x64dbg Integration

FLOSS integrates with x64dbg by generating a database JSON file that can be loaded directly into x64dbg.

```mermaid
flowchart LR
    FLOSS["FLOSS Analysis"] --> Results["JSON Results"]
    Results --> Generator["x64dbg Database Generator"]
    Generator --> Database["x64dbg Database JSON"]
    Database --> x64dbg["x64dbg"]
    x64dbg --> Comments["Annotated Comments"]
```

Usage:
```
floss suspicious.exe -j > floss-results.json
python render-x64dbg-database.py floss-results.json > database.json
```

The script processes FLOSS output into a format compatible with x64dbg's database structure, focusing on global and decoded string addresses.

Sources: [scripts/render-x64dbg-database.py:57-83]()

### Binary Ninja Integration

FLOSS integrates with Binary Ninja through a script generator that creates a Python script that can be run within Binary Ninja.

```mermaid
flowchart LR
    FLOSS["FLOSS Analysis"] --> Results["JSON Results"]
    Results --> Generator["Binja Script Generator"]
    Generator --> Script["Binary Ninja Script"]
    Script --> Binja["Binary Ninja"]
    
    subgraph "Annotation Types"
        Binja --> DecodedComments["Decoded String Comments"]
        Binja --> StackComments["Stack String Comments"]
        Binja --> TightComments["Tight String Comments"]
    end
```

Usage:
```
floss suspicious.exe -j > floss-results.json
python render-binja-import-script.py floss-results.json > apply_floss.py
```

The generated script adds comments to function references and addresses where strings were found by FLOSS.

Sources: [scripts/render-binja-import-script.py:39-128]()

### Radare2 Integration

FLOSS integrates with Radare2 through a script generator that creates an r2 script that can be run within Radare2.

```mermaid
flowchart LR
    FLOSS["FLOSS Analysis"] --> Results["JSON Results"]
    Results --> Generator["r2 Script Generator"]
    Generator --> Script["Radare2 Commands"]
    Script --> r2["Radare2"]
    
    subgraph "Command Types"
        r2 --> Comments["CCu - Add Comments"]
        r2 --> AnalyzeFunctions["af - Analyze Functions"]
        r2 --> NameFunctions["afn - Name Functions"]
        r2 --> StackVarComments["Ca - Stack Variable Comments"]
    end
```

Usage:
```
floss suspicious.exe -j > floss-results.json
python render-r2-import-script.py floss-results.json > apply_floss.r2
```

The script generates Radare2 commands that:
1. Add comments at locations where strings were found
2. Analyze and rename functions identified as decoding routines
3. Add stack variable comments for stack strings

Sources: [scripts/render-r2-import-script.py:40-72]()

## Comparison of Integration Features

| Feature | IDA Pro | Ghidra | x64dbg | Binary Ninja | Radare2 |
|---------|---------|--------|--------|-------------|---------|
| Direct Plugin | ✓ | - | - | - | - |
| Import Script | ✓ | ✓ | ✓ | ✓ | ✓ |
| Decoded String Annotations | ✓ | ✓ | ✓ | ✓ | ✓ |
| Stack String Annotations | ✓ | ✓ | - | ✓ | ✓ |
| Tight String Annotations | ✓ | ✓ | - | ✓ | ✓ |
| Function Annotations | ✓ | - | - | - | ✓ |
| Bookmarks | - | ✓ | - | - | - |

Sources: All script files included in this analysis

## Common Workflows

### IDA Pro Workflow

1. **Direct Plugin Method:**
   - Open the target binary in IDA Pro
   - Run the FLOSS IDA plugin (idaplugin.py)
   - Review the annotated strings in the IDA interface

2. **Import Script Method:**
   ```
   floss suspicious.exe -j > floss-results.json
   python render-ida-import-script.py floss-results.json > apply_floss.py
   # Run apply_floss.py within IDA Pro
   ```

### Ghidra Workflow

```
floss suspicious.exe -j > floss-results.json
python render-ghidra-import-script.py floss-results.json > apply_floss.py
# Run apply_floss.py as a Ghidra script through the Script Manager
```

### x64dbg Workflow

```
floss suspicious.exe -j > floss-results.json
python render-x64dbg-database.py floss-results.json > database.json
# Load database.json in x64dbg
```

### Binary Ninja Workflow

```
floss suspicious.exe -j > floss-results.json
python render-binja-import-script.py floss-results.json > apply_floss.py
# Run apply_floss.py within Binary Ninja
```

### Radare2 Workflow

```
floss suspicious.exe -j > floss-results.json
python render-r2-import-script.py floss-results.json > apply_floss.r2
# In Radare2: . apply_floss.r2
```

## Implementation Details

### String Annotation Process

The core function across all integrations is the process of adding comments to the appropriate locations in the reverse engineering tool's database. Each tool has a different method for adding these comments:

```mermaid
flowchart TD
    ResultDoc["Result Document"] --> Strings["Extract Strings"]
    
    Strings --> DecodedStrings["Decoded Strings"]
    Strings --> StackStrings["Stack Strings"]
    Strings --> TightStrings["Tight Strings"]
    
    DecodedStrings --> ProcessLocations["Process String Locations"]
    StackStrings --> ProcessStackVars["Process Stack Variables"]
    TightStrings --> ProcessTightLoop["Process Tight Loop Strings"]
    
    ProcessLocations --> GlobalAddress["Global Address?"]
    GlobalAddress -->|Yes| GlobalComment["Comment at Global Address"]
    GlobalAddress -->|No| DecodedAtComment["Comment at Decoded At Address"]
    
    ProcessStackVars --> StackVarComment["Comment at Stack Variable Offset"]
    ProcessTightLoop --> TightLoopComment["Comment at Function Address"]
```

Sources: [scripts/render-ida-import-script.py:47-82](), [scripts/render-ghidra-import-script.py:40-72](), [scripts/render-x64dbg-database.py:57-83](), [scripts/render-binja-import-script.py:39-70](), [scripts/render-r2-import-script.py:40-72]()

### IDA Plugin Details

The IDA plugin implementation follows these steps:

1. Load or create a Vivisect workspace from the IDB
2. Identify decoding functions in the binary
3. Extract stack strings from functions without tight loops
4. Extract tight strings from functions with tight loops
5. Extract decoded strings from top decoding functions
6. Apply the results as comments in the IDA database

The plugin uses `append_comment()` and `append_lvar_comment()` functions to add comments to the IDA database without duplicating existing comments.

Sources: [scripts/idaplugin.py:49-79](), [scripts/idaplugin.py:81-117](), [scripts/idaplugin.py:120-131](), [scripts/idaplugin.py:133-155]()

## Conclusion

FLARE-FLOSS provides comprehensive integration with major reverse engineering tools, enabling analysts to visualize and work with extracted strings directly within their preferred environment. The modular design using a central JSON result document allows for consistent integration across tools while accommodating each tool's specific requirements and capabilities.

For information about running FLOSS from the command line, see [Command Line Interface](#8).

---

# Page: Command Line Interface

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

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [floss/strings.py](floss/strings.py)
- [scripts/idaplugin.py](scripts/idaplugin.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_language_id.py](tests/test_language_id.py)
- [tests/test_language_rust_coverage.py](tests/test_language_rust_coverage.py)
- [tests/test_language_rust_known_binary.py](tests/test_language_rust_known_binary.py)
- [tests/test_scripts.py](tests/test_scripts.py)

</details>



## Purpose and Scope

This document describes the testing framework used by FLARE-FLOSS to ensure the reliability and functionality of its string extraction capabilities. The framework includes test fixtures, test data, testing methodology, and automated testing mechanisms. It focuses specifically on the testing aspects of the codebase; for information about the string extraction system itself, see [String Extraction System](#4).

## Testing Architecture Overview

FLARE-FLOSS employs a comprehensive testing framework built on pytest with custom extensions to handle the specific needs of testing a binary analysis tool. The testing system is designed to verify that FLOSS correctly identifies and extracts various types of strings (static, stack, tight, and decoded) from binary samples.

```mermaid
flowchart TD
    subgraph "Test Organization"
        TestData["Test Data Repository"]
        YAMLSpecs["YAML Test Specifications"]
        PythonTests["Python Unit Tests"]
    end

    subgraph "Test Execution"
        PyTest["pytest Framework"]
        CustomCollectors["Custom Test Collectors"]
        TestFixtures["Test Fixtures and Helpers"]
    end

    subgraph "Test Verification"
        StringExtraction["String Extraction Verification"]
        DecodingFunctionDetection["Decoding Function Detection"]
        LanguageIdentification["Language Identification Testing"]
    end

    TestData --> YAMLSpecs
    YAMLSpecs --> CustomCollectors
    PythonTests --> PyTest
    CustomCollectors --> PyTest
    TestFixtures --> PyTest
    PyTest --> StringExtraction
    PyTest --> DecodingFunctionDetection
    PyTest --> LanguageIdentification
```

Sources: [tests/conftest.py:66-93](), [.gitmodules:1-3]()

## Test Data

The testing framework relies on a separate git submodule for test data, which includes binary samples designed to test various features of FLOSS:

- Samples with known embedded strings
- Binaries with various string obfuscation techniques
- Samples in different languages (Go, Rust, .NET)
- Binaries of different architectures (x86, x64)

This test data is maintained in a separate repository (`flare-floss-testfiles`) and is linked as a submodule in the FLOSS repository.

Sources: [.gitmodules:1-3]()

## Test Implementation

### YAML-Based Test Specification

A key feature of the FLOSS testing framework is its use of YAML files to specify test cases. Each YAML file (`test.yml`) describes the expected strings and decoding routines for a set of test binaries across different platforms and architectures.

```mermaid
classDiagram
    class YamlFile {
        <<pytest.File>>
        +collect()
    }
    class FLOSSTest {
        <<pytest.Item>>
        +name: str
        +spec: dict
        +platform: str
        +arch: str
        +filename: str
        +runtest()
        +_test_strings()
        +_test_detection()
    }
    class TestSpec {
        +Test Name: str
        +Output Files: dict
        +Decoded strings: list
        +Decoding routines: dict
        +FLOSS running time: str
        +Xfail: dict
    }

    YamlFile --> FLOSSTest : creates
    FLOSSTest --> TestSpec : uses
```

The `test.yml` files have a structured format:

- **Test Name**: Descriptive name of the test
- **Output Files**: Paths to test binaries by platform and architecture
- **Decoded strings**: List of strings expected to be extracted
- **Decoding routines**: Addresses of functions expected to be identified as decoding routines
- **FLOSS running time**: Time constraint for test execution
- **Xfail**: Expected failures for specific platforms/architectures

Sources: [tests/conftest.py:66-93](), [tests/conftest.py:110-166]()

### Test Execution Flow

The pytest framework, extended with custom collectors and fixtures, processes the test specifications and executes the tests:

```mermaid
sequenceDiagram
    participant PyTest as "pytest"
    participant YamlFile as "YamlFile Collector"
    participant FLOSSTest as "FLOSSTest Item"
    participant FLOSS as "FLOSS Components"
    
    PyTest->>YamlFile: collect()
    YamlFile->>YamlFile: load YAML spec
    loop For each platform/arch
        YamlFile->>FLOSSTest: create test item
    end
    YamlFile-->>PyTest: return test items
    
    loop For each test item
        PyTest->>FLOSSTest: runtest()
        alt Test Decoding Function Detection
            FLOSSTest->>FLOSS: identify_decoding_functions()
            FLOSS-->>FLOSSTest: return top functions
            FLOSSTest->>FLOSSTest: verify expected functions
        end
        alt Test String Extraction
            FLOSSTest->>FLOSS: extract_strings()
            FLOSS-->>FLOSSTest: return extracted strings
            FLOSSTest->>FLOSSTest: verify expected strings
        end
    end
```

Sources: [tests/conftest.py:37-63](), [tests/conftest.py:119-165]()

## Testing Methodology

### String Extraction Testing

The primary focus of the testing framework is to verify that FLOSS correctly extracts strings from binaries. Tests verify:

1. Static strings extraction
2. Stack strings extraction
3. Tight strings extraction
4. Decoded strings extraction

The test framework uses the `extract_strings` utility function to apply FLOSS's string extraction capabilities to test binaries and verify that expected strings are found:

```mermaid
flowchart TD
    subgraph "extract_strings Function"
        direction LR
        identify["identify_decoding_functions()"]
        decode["string_decoder.decode_strings()"]
        stackstrings["stackstrings.extract_stackstrings()"]
        tightstrings["tightstrings.extract_tightstrings()"]
        
        identify --> top_functions
        identify --> decoding_function_features
        top_functions --> decode
        decode --> yield_decoded
        
        decoding_function_features --> no_tightloop_functions
        decoding_function_features --> tightloop_functions
        
        no_tightloop_functions --> stackstrings
        stackstrings --> yield_stack
        
        tightloop_functions --> tightstrings
        tightstrings --> yield_tight
    end
```

Sources: [tests/conftest.py:37-56]()

### Decoding Function Detection Testing

The framework also tests FLOSS's ability to identify functions that perform string decoding. It does this by:

1. Using `identify_decoding_functions` to find potential decoding functions
2. Comparing the resulting function addresses with expected addresses in the test specification

This ensures that FLOSS correctly identifies code regions responsible for runtime string decoding.

Sources: [tests/conftest.py:59-63](), [tests/conftest.py:145-150]()

### Language-Specific Testing

FLOSS includes specialized testing for language-specific extraction capabilities:

1. **Language Identification Tests**: Verify that FLOSS can identify the programming language and version of a binary
2. **Rust String Extraction Tests**: Verify extraction of strings from Rust binaries with known content
3. **Language Coverage Tests**: Measure the percentage of strings successfully extracted from language-specific binaries

These tests ensure that FLOSS properly handles the nuances of different programming languages.

Sources: [tests/test_language_id.py:9-36](), [tests/test_language_rust_known_binary.py:77-136](), [tests/test_language_rust_coverage.py:12-57]()

## Test Fixtures and Utilities

The testing framework includes several fixtures and utility functions to facilitate testing:

| Fixture/Utility | Purpose |
|-----------------|---------|
| `extract_strings` | Combines all string extraction methods for testing |
| `identify_decoding_functions` | Identifies functions that may decode strings |
| `extract_files` | Extracts test binary files from zip archives |
| `get_script_path` | Utility to get paths to script files for testing |
| `run_program` | Utility to execute programs for script testing |

Sources: [tests/conftest.py:37-63](), [tests/test_language_rust_known_binary.py:9-51](), [tests/test_scripts.py:32-43]()

## Error Handling and Reporting

The testing framework includes custom exceptions to provide clear information about test failures:

```mermaid
classDiagram
    class FLOSSTestError {
        +expected
        +got
        +__init__(expected, got)
    }
    class FLOSSStringsNotExtracted {
        <<FLOSSTestError>>
    }
    class FLOSSDecodingFunctionNotFound {
        <<Exception>>
    }
    
    FLOSSTestError <|-- FLOSSStringsNotExtracted
    Exception <|-- FLOSSDecodingFunctionNotFound
```

When a test fails, detailed information about the failure is provided, including:
- Expected strings vs. extracted strings
- Missing expected strings
- Unexpected extracted strings

This helps developers quickly understand what went wrong and how to fix it.

Sources: [tests/conftest.py:96-107](), [tests/conftest.py:170-182]()

## Running the Tests

The tests are designed to be run using the pytest framework. The custom test collectors automatically find and run the appropriate tests based on the YAML specifications and Python test files.

Some tests are configured with time constraints to avoid excessive test execution time:

```python
# Maximum runtime for tests in seconds
MAX_RUNTIME = 30.0
```

Tests that would take longer than this threshold are skipped during normal test execution.

The framework also supports marking tests as "expected to fail" (xfail) when there are known issues that have not yet been resolved.

Sources: [tests/conftest.py:77-89](), [tests/conftest.py:153-158]()

## Integration with Tools

The testing framework also includes tests for FLOSS's integration with other reverse engineering tools. These tests verify that the scripts provided with FLOSS correctly generate import scripts for tools like:

- Binary Ninja
- Ghidra
- IDA Pro
- Radare2
- x64dbg

This ensures that FLOSS can be effectively used within different reverse engineering workflows.

Sources: [tests/test_scripts.py:55-68]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pyinstaller/floss.spec](.github/pyinstaller/floss.spec)
- [.github/pyinstaller/hooks/hook-vivisect.py](.github/pyinstaller/hooks/hook-vivisect.py)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [floss/version.py](floss/version.py)
- [tests/test_buf_filled_with.py](tests/test_buf_filled_with.py)
- [tests/test_memdiff.py](tests/test_memdiff.py)

</details>



This document describes how FLARE-FLOSS is built, packaged, and deployed across different platforms. It covers the build system, continuous integration/continuous deployment (CI/CD) pipeline, and release process. For information about installing FLOSS, see [Installation and Setup](#2).

## Overview

FLARE-FLOSS uses GitHub Actions for its CI/CD pipeline, with separate workflows for testing, building standalone executables, and publishing to PyPI. The project produces two main types of artifacts:

1. **Standalone Executables** - Self-contained binary files for Windows, Linux, and macOS
2. **Python Package** - Published to PyPI for installation via pip

```mermaid
flowchart TD
    subgraph "Build and Deployment System"
        code["Source Code"]
        gh_actions["GitHub Actions"]
        pyinstaller["PyInstaller"]
        build_pkg["Python Build"]
        
        code --> gh_actions
        gh_actions --> pyinstaller
        gh_actions --> build_pkg
        
        pyinstaller --> standalone["Standalone Executables"]
        build_pkg --> pypi_pkg["Python Package"]
        
        standalone --> gh_release["GitHub Releases"]
        pypi_pkg --> pypi["PyPI"]
    end
```

Sources: [.github/workflows/build.yml](), [.github/workflows/publish.yml]()

## CI/CD Workflows

The project uses three main GitHub Actions workflows:

### Build Workflow

The build workflow creates standalone executables for multiple platforms:

```mermaid
flowchart TD
    trigger["Trigger: 
    - Pull request to master
    - Release published"]
    
    trigger --> matrix["Build Matrix"]
    
    subgraph matrix["Platform Matrix"]
        linux["Ubuntu 20.04"]
        windows["Windows 2019"]
        macos["macOS 13"]
    end
    
    matrix --> checkout["Checkout Code"]
    checkout --> setup_py["Setup Python 3.10"]
    setup_py --> install["Install Dependencies"]
    install --> pyinstaller["Run PyInstaller"]
    pyinstaller --> artifact["Upload Artifacts"]
    
    artifact --> test_run["Test Run on Multiple OSes"]
    
    subgraph "Release Process"
        condition{"Is Release?"}
        artifact --> condition
        condition -->|"Yes"| zip["Zip Binaries"]
        zip --> upload["Upload to GitHub Release"]
    end
```

Sources: [.github/workflows/build.yml:9-118]()

### Test Workflow

The test workflow validates code style and runs tests on multiple platforms and Python versions:

```mermaid
flowchart TD
    trigger["Trigger:
    - Push to master
    - Pull request to master"]
    
    trigger --> parallel["Parallel Jobs"]
    
    subgraph parallel["Jobs"]
        style["Code Style Checks"]
        tests["Test Matrix"]
    end
    
    style --> isort["isort"]
    style --> black["black"]
    style --> mypy["mypy"]
    
    tests --> matrix["Platform/Python Matrix"]
    
    subgraph matrix["Test Matrix"]
        linux310["Ubuntu + Python 3.10"]
        linux311["Ubuntu + Python 3.11"]
        linux312["Ubuntu + Python 3.12"]
        win310["Windows + Python 3.10"]
        win311["Windows + Python 3.11"]
        mac310["macOS + Python 3.10"]
        mac311["macOS + Python 3.11"]
    end
    
    matrix --> checkout["Checkout Code"]
    checkout --> setup["Setup Python"]
    setup --> deps["Install Dependencies"]
    deps --> pytest["Run pytest"]
```

Sources: [.github/workflows/tests.yml:1-66]()

### Publish Workflow

The publish workflow builds and publishes the Python package to PyPI:

```mermaid
flowchart TD
    trigger["Trigger:
    - Release published"]
    
    trigger --> checkout["Checkout Code"]
    checkout --> setup["Setup Python 3.10"]
    setup --> deps["Install Dependencies"]
    deps --> build["Build Python Package"]
    build --> artifact["Upload Artifact"]
    artifact --> publish["Publish to PyPI"]
```

Sources: [.github/workflows/publish.yml:1-43]()

## Building Standalone Executables

FLARE-FLOSS uses PyInstaller to create standalone executables for Windows, Linux, and macOS. The process is configured through a PyInstaller specification file.

### PyInstaller Configuration

The PyInstaller spec file includes:
- Version extraction from Git
- File paths and data files to include
- Dependencies to exclude for smaller binaries
- Application metadata

```mermaid
flowchart TD
    spec["PyInstaller Spec"]
    
    subgraph "Key Components"
        version["Version Extraction
        from Git"]
        analysis["Analysis of Dependencies"]
        excluded["Excluded Libraries"]
        icon["Application Icon"]
    end
    
    spec --> version
    spec --> analysis
    spec --> excluded
    spec --> icon
    
    excluded --> unused["Unused GUI Libraries
    - tkinter
    - PyQt5
    - vqt"]
    excluded --> heavy["Heavy Dependencies
    - numpy
    - scipy
    - matplotlib"]
    
    analysis --> pyz["Create PYZ Archive"]
    pyz --> exe["Create EXE"]
```

Sources: [.github/pyinstaller/floss.spec:1-118]()

The PyInstaller spec excludes several libraries to keep the executable size manageable:
- GUI libraries (tkinter, PyQt5)
- Heavy scientific libraries (numpy, scipy, matplotlib)
- Other unused dependencies

### Version Management

The version of FLOSS is managed in `floss/version.py`, but this file is overwritten during the build process with a version derived from Git:

```
__version__ = '3.1.1'  # Base version
```

When building with PyInstaller, the version is dynamically determined from Git tags using:

```
git describe --always --tags --long
```

This produces version strings like `v1.0.0-0-g3af38dc` where:
- `v1.0.0` is the tag
- `0` is the number of commits since the tag
- `g3af38dc` is a Git hash fragment

Sources: [floss/version.py:1-16](), [.github/pyinstaller/floss.spec:17-34]()

## Deployment Process

### GitHub Releases

When a new release is created on GitHub:

1. The build workflow is triggered
2. Standalone executables are built for all platforms
3. Executables are zipped with names like `floss-v1.0.0-windows.zip`
4. Zipped executables are uploaded to the GitHub Release page

### PyPI Publishing

Publishing to PyPI happens through a separate workflow:

1. The publish workflow is triggered by a new release
2. The Python package is built
3. The package is published to PyPI using PyPI's trusted publishing

FLARE-FLOSS uses PyPI's trusted publishing mechanism for enhanced security, which verifies the identity of the GitHub workflow before allowing package uploads.

Sources: [.github/workflows/build.yml:87-118](), [.github/workflows/publish.yml:1-43]()

## Building From Source

To build FLARE-FLOSS from source:

1. Clone the repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   pip install -e .[build]
   ```
3. Build standalone executable:
   ```
   pyinstaller .github/pyinstaller/floss.spec
   ```

The resulting executable will be in the `dist/` directory.

Sources: [.github/workflows/build.yml:37-41]()

## Build Artifacts

### Standalone Executables

Standalone executables are built for:
- Windows: `floss.exe`
- Linux: `floss`
- macOS: `floss`

Each executable is completely self-contained and requires no additional dependencies to run.

### Python Package

The Python package includes:
- Core FLOSS functionality
- Dependencies specified in `setup.py`
- Signature files required for operation

Sources: [.github/workflows/build.yml:9-46](), [.github/workflows/publish.yml:1-43]()

## Testing Framework Integration

The build and deployment system includes testing to ensure the built artifacts work correctly:

1. Code style checks using isort, black, and mypy
2. Unit tests using pytest
3. Functional tests of the built executables

The executable testing involves:
- Running the executable with `-h` to check the help message
- Running the executable on a test file to verify basic functionality

Sources: [.github/workflows/tests.yml:1-66](), [.github/workflows/build.yml:47-86]()

## Platform Matrix

FLARE-FLOSS is built and tested on the following platforms:

| Platform | Build OS | Test OS | Python Versions |
|----------|----------|---------|-----------------|
| Linux    | Ubuntu 20.04 | Ubuntu 20.04, 22.04 | 3.10, 3.11, 3.12 |
| Windows  | Windows 2019 | Windows 2019, 2022 | 3.10, 3.11 |
| macOS    | macOS 13 | macOS 13 | 3.10, 3.11 |

This matrix ensures widespread compatibility across operating systems and Python versions.

Sources: [.github/workflows/build.yml:14-25](), [.github/workflows/build.yml:51-68](), [.github/workflows/tests.yml:38-48]()