# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [capa/helpers.py](capa/helpers.py)
- [capa/ida/plugin/README.md](capa/ida/plugin/README.md)
- [capa/main.py](capa/main.py)
- [capa/version.py](capa/version.py)
- [doc/installation.md](doc/installation.md)
- [doc/limitations.md](doc/limitations.md)
- [doc/release.md](doc/release.md)
- [doc/rules.md](doc/rules.md)
- [web/public/index.html](web/public/index.html)

</details>



This document provides an introduction to capa, a powerful tool designed to detect capabilities in executable files. capa analyzes PE, ELF, .NET modules, shellcode, and sandbox reports to identify what a program can do, such as whether it's a backdoor, can install services, or uses HTTP for communication.

For installation instructions, see [Installation](#1.1). For basic usage guidelines, see [Basic Usage](#1.2).

## What is capa?

capa ("capabilities analyzer") is an open-source framework developed by the FLARE team at Mandiant that uses a collection of rules to identify capabilities within programs. Unlike traditional signature-based tools, capa looks for behaviors and patterns at the code level rather than specific byte sequences. This approach makes it more resilient to minor code changes while still effectively identifying malicious behaviors.

capa works by analyzing a binary file, extracting features like API calls, strings, and constants, and then matching these features against a set of rules to determine capabilities. The results provide analysts with insights into program functionality without requiring manual reverse engineering of the entire binary.

```mermaid
flowchart LR
    Input["Input File\n(PE/ELF/.NET/Shellcode/Sandbox Report)"] --> Analysis["capa Analysis"]
    Analysis --> Output["Capability Report"]
    
    subgraph "Capability Examples"
        Cap1["Cryptography"]
        Cap2["Command & Control"]
        Cap3["Persistence"]
        Cap4["Anti-Analysis"]
    end
    
    Output --> Cap1
    Output --> Cap2
    Output --> Cap3
    Output --> Cap4
```

Sources: [README.md:27-29](), [README.md:97-106]()

## Core Architecture

capa's architecture consists of several key components that work together to process input files and generate capability reports.

```mermaid
flowchart TD
    subgraph "Input"
        SampleFile["Sample File\n(PE/ELF/.NET/Shellcode)"]
        SandboxReports["Sandbox Reports\n(CAPE/DRAKVUF/VMRay)"]
    end

    subgraph "Core Analysis Engine"
        FeatureExtraction["Feature Extraction"]
        RuleMatching["Rule Matching"]
        CapabilityDetection["Capability Detection"]
    end
    
    subgraph "Rules System"
        RuleSet["Rule Set (YAML)"]
        RuleParser["Rule Parser"]
        Namespaces["Namespaces"]
    end
    
    subgraph "Output"
        ResultDocument["Result Document"]
        Renderers["Renderers\n(Default/Verbose/JSON/Protobuf)"]
    end
    
    subgraph "Integrations"
        IDA["IDA Pro Plugin"]
        Ghidra["Ghidra Integration"]
        BinaryNinja["Binary Ninja Integration"]
        CLI["Command Line Interface"]
        WebUI["Web UI"]
    end
    
    SampleFile --> FeatureExtraction
    SandboxReports --> FeatureExtraction
    
    RuleSet --> RuleParser
    RuleParser --> RuleMatching
    
    FeatureExtraction --> RuleMatching
    RuleMatching --> CapabilityDetection
    CapabilityDetection --> ResultDocument
    
    ResultDocument --> Renderers
    Renderers --> CLI
    ResultDocument --> IDA
    ResultDocument --> Ghidra
    ResultDocument --> BinaryNinja
    ResultDocument --> WebUI
```

Sources: [capa/main.py:33-60](), [README.md:38-82]()

### Feature Extraction System

The feature extraction system is responsible for extracting various features from the input file based on the file type and analysis method.

```mermaid
classDiagram
    class FeatureExtractor {
        <<abstract>>
        +extract()
    }
    
    class StaticFeatureExtractor {
        <<abstract>>
        +extract_global_features()
        +extract_file_features()
        +get_functions()
        +extract_function_features()
        +get_basic_blocks()
        +extract_basic_block_features()
        +get_instructions()
        +extract_insn_features()
    }
    
    class DynamicFeatureExtractor {
        <<abstract>>
        +extract_global_features()
        +extract_file_features()
        +get_processes()
        +extract_process_features()
        +get_threads()
        +extract_thread_features()
        +get_calls()
        +extract_call_features()
    }
    
    FeatureExtractor <|-- StaticFeatureExtractor
    FeatureExtractor <|-- DynamicFeatureExtractor
    
    StaticFeatureExtractor <|-- VivisectFeatureExtractor
    StaticFeatureExtractor <|-- PefileFeatureExtractor
    StaticFeatureExtractor <|-- IdaFeatureExtractor
    StaticFeatureExtractor <|-- BinjaFeatureExtractor
    StaticFeatureExtractor <|-- DotNetFeatureExtractor
    StaticFeatureExtractor <|-- BinExport2FeatureExtractor
    
    DynamicFeatureExtractor <|-- CapeExtractor
    DynamicFeatureExtractor <|-- DrakvufExtractor
    DynamicFeatureExtractor <|-- VMRayExtractor
```

Sources: [capa/helpers.py:259-272](), [capa/main.py:709-753]()

The feature extraction system supports two primary approaches:

1. **Static Analysis**:
   - Examines the binary file without execution
   - Extracts functions, basic blocks, instructions, API calls, etc.
   - Supported backends include Vivisect, IDA Pro, Binary Ninja, and Ghidra

2. **Dynamic Analysis**:
   - Analyzes sandbox reports from tools like CAPE, DRAKVUF, and VMRay
   - Extracts process behaviors and API calls observed during execution
   - Allows detection of behaviors that might be hidden in packed or obfuscated code

Sources: [README.md:152-157](), [CHANGELOG.md:292-302]()

### Rules System

The rules system is the heart of capa's capability detection. Rules are defined in YAML format and describe logical combinations of features to identify specific capabilities.

```mermaid
graph TD
    subgraph "Rule Structure"
        A["Rule in YAML"] --> B["Rule Object"]
        B --> C["Metadata"]
        B --> D["Scopes"]
        B --> E["Statement Tree"]
        
        E --> F{"Statement Types"}
        F --> G["And"]
        F --> H["Or"]
        F --> I["Not"]
        F --> J["Some"]
        F --> K["Range"]
        F --> L["Feature"]
        
        L --> M{"Feature Types"}
        M --> N["API"]
        M --> O["String"]
        M --> P["Mnemonic"]
        M --> Q["Number"]
        M --> R["Characteristic"]
        M --> S["Others..."]
    end
    
    subgraph "Matching Process"
        T["Extract Features"] --> U["Match Features"]
        U --> V["Evaluate Rules"]
        V --> W["Report Capabilities"]
    end
```

Sources: [README.md:246-251](), [README.md:254-284]()

Each rule contains:
- **Metadata**: Name, namespace, author information, references
- **Scopes**: Where to search for features (file, function, basic block, instruction, process, thread, call)
- **Features**: Logical expressions defining what to match (API calls, strings, constants, etc.)

Rules are organized in a namespace hierarchy (e.g., `communication/http/client`) that helps categorize capabilities and can be mapped to frameworks like MITRE ATT&CK and MBC (Malware Behavior Catalog).

Sources: [README.md:246-284](), [doc/limitations.md:48-52]()

## Analysis Pipeline

When analyzing a file, capa follows a well-defined pipeline to extract features, match rules, and report capabilities.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Loader as "File Loader"
    participant Extractor as "Feature Extractor"
    participant RuleEngine as "Rule Matching Engine"
    participant Renderer as "Result Renderer"
    
    User->>CLI: Execute capa with input file
    CLI->>Loader: Determine file format
    Loader->>Extractor: Select appropriate extractor
    Extractor->>Extractor: Extract features
    Extractor->>RuleEngine: Pass extracted features
    RuleEngine->>RuleEngine: Match against rules
    RuleEngine->>Renderer: Generate result document
    Renderer->>User: Display results
```

Sources: [capa/main.py:538-650](), [capa/main.py:756-952]()

The analysis pipeline includes:

1. **File Format Detection**: Determines the type of input file (PE, ELF, .NET, shellcode, sandbox report)
2. **Backend Selection**: Selects the appropriate analysis backend based on the file format
3. **Feature Extraction**: Extracts features from the input file using the selected backend
4. **Rule Matching**: Matches extracted features against the rule set
5. **Result Generation**: Creates a structured result document containing matched capabilities
6. **Rendering**: Displays results in the requested format (default, verbose, JSON, etc.)

Sources: [capa/main.py:538-564](), [capa/main.py:567-602]()

## Output and Integrations

capa provides multiple ways to view and interact with the analysis results:

### Command Line Interface

The default output shows a summary of identified capabilities organized by namespace, as well as MITRE ATT&CK mappings:

```
+--------------------+------------------------------------------------------------------------+
| ATT&CK Tactic      | ATT&CK Technique                                                       |
|--------------------+------------------------------------------------------------------------|
| DEFENSE EVASION    | Obfuscated Files or Information [T1027]                                |
| DISCOVERY          | Query Registry [T1012]                                                 |
|                    | System Information Discovery [T1082]                                   |
| EXECUTION          | Command and Scripting Interpreter::Windows Command Shell [T1059.003]   |

+-------------------------------------------+-------------------------------------------------+
| CAPABILITY                                | NAMESPACE                                       |
|-------------------------------------------+-------------------------------------------------|
| read and send data from client to server  | c2/file-transfer                               |
| execute shell command and capture output  | c2/shell                                       |
| receive data (2 matches)                  | communication                                   |
```

Sources: [README.md:38-82](), [README.md:113-149]()

### IDE Integrations

capa integrates with popular reverse engineering tools:

```mermaid
graph LR
    subgraph "IDE Integrations"
        A["capa core"] --> B["IDA Pro Plugin"]
        A --> C["Ghidra Integration"]
        A --> D["Binary Ninja Integration"]
        A --> E["capa Explorer Web"]
        
        B --> F["IDA Pro UI"]
        C --> G["Ghidra UI"]
        D --> H["Binary Ninja UI"]
        E --> I["Web Browser UI"]
    end
```

Sources: [README.md:286-303](), [capa/ida/plugin/README.md:1-23](), [CHANGELOG.md:347-350]()

The IDE integrations provide a more interactive way to explore capabilities, showing detailed information about matched rules and allowing analysts to navigate directly to the relevant code.

### capa Explorer Web

capa Explorer Web is a browser-based user interface that allows analysts to interactively explore capa results. It provides:

- Filtering and sorting of identified capabilities
- Detailed view of matched rules and their features
- Support for both online analysis and offline file viewing

Sources: [README.md:90-96](), [CHANGELOG.md:347-350]()

## Supported File Formats and Platforms

capa supports a wide range of file types and platforms:

| File Format | Description |
|-------------|-------------|
| PE | Windows Portable Executable files (32 and 64-bit) |
| ELF | Executable and Linkable Format files (Linux, Android) |
| .NET | .NET PE files |
| Shellcode | Raw shellcode (32 and 64-bit) |
| CAPE | CAPE sandbox reports |
| DRAKVUF | DRAKVUF sandbox reports |
| VMRay | VMRay sandbox reports |
| BinExport2 | BinExport files generated by IDA Pro or Ghidra |
| Binary Ninja DB | Binary Ninja database files |

Sources: [capa/main.py:268-281](), [capa/helpers.py:61-70]()

## Versioning and Updates

capa follows semantic versioning. The current version is `9.1.0` as shown in [capa/version.py:15](). Major version updates typically introduce breaking changes or significant new features, while minor updates add capabilities without breaking compatibility.

Recent significant updates include:

- v9.1.0: Improved dynamic analysis and relaxed validation for CAPE sandbox reports
- v9.0.0: Added "span of calls" scope for dynamic analysis
- v8.0.0: Added support for IDA Pro 9.0 and improved Binary Ninja backend
- v7.4.0: Enhanced VMRay processing and API extraction for dynamic backends
- v7.3.0: Added support for VMRay sandbox and BinExport files from Ghidra

Sources: [CHANGELOG.md:42-47](), [CHANGELOG.md:64-71](), [CHANGELOG.md:118-124](), [CHANGELOG.md:132-139](), [CHANGELOG.md:238-246](), [CHANGELOG.md:292-302]()

## Summary

capa is a versatile tool for identifying capabilities in executable files through both static and dynamic analysis. Its rule-based approach allows for high-level behavior recognition that can guide further analysis. With support for multiple file formats, analysis backends, and integration options, capa provides flexibility for different analysis workflows and environments.

Whether used from the command line, through an IDE plugin, or via its web interface, capa helps analysts quickly understand what a program can do without requiring extensive manual reverse engineering.

Sources: [README.md:27-29](), [README.md:97-106]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/mypy/mypy.ini](.github/mypy/mypy.ini)
- [capa/features/extractors/ida/idalib.py](capa/features/extractors/ida/idalib.py)
- [capa/loader.py](capa/loader.py)
- [capa/version.py](capa/version.py)
- [doc/installation.md](doc/installation.md)
- [doc/release.md](doc/release.md)
- [doc/rules.md](doc/rules.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/detect_duplicate_features.py](scripts/detect_duplicate_features.py)
- [scripts/linter-data.json](scripts/linter-data.json)
- [scripts/setup-linter-dependencies.py](scripts/setup-linter-dependencies.py)
- [scripts/show-unused-features.py](scripts/show-unused-features.py)
- [web/public/index.html](web/public/index.html)

</details>



This page explains how to install capa, the FLARE team's open-source tool for identifying capabilities in executable files. You can install capa in several ways depending on your needs: as a standalone binary for immediate use, as a Python library for integration into other tools, or from source code for development purposes.

For information about how to use capa after installation, see [Basic Usage](#1.2).

## Installation Methods Overview

```mermaid
flowchart TD
    subgraph "Installation Methods"
        A["Installation Options"]
        B["Standalone Binary"]
        C["Python Library"]
        D["Source Code"]
        
        A --> B
        A --> C
        A --> D
        
        B --> B1["Windows exe"]
        B --> B2["Linux binary"]
        B --> B3["macOS binary"]
        
        C --> C1["pip install flare-capa"]
        C --> C2["Rules + Signatures"]
        
        D --> D1["Clone Repository"]
        D --> D2["Development Setup"]
        D --> D3["Build with PyInstaller"]
    end
```

Sources: [doc/installation.md:1-5]()

## Method 1: Standalone Installation

The simplest way to install capa is by downloading a standalone binary. These executables contain all necessary components including Python interpreter, source code, and associated resources in a single file.

### Windows and Linux

Download the latest release from the [GitHub releases page](https://github.com/mandiant/capa/releases). The standalone executable can be run directly without any additional installation steps.

```bash
# Simply run the executable
./capa [options] /path/to/file
```

### Linux Requirements

The Linux standalone binary requires GLIB 2.26 or higher, which is included by default in:
- Ubuntu 18 or newer
- Debian 10 or newer 
- openSUSE 15.1 or newer
- CentOS 8 or newer

### macOS Installation

macOS Catalina and newer versions have Gatekeeper security, which may block execution of the standalone binary. After the first execution attempt, go to System Preferences → Security & Privacy → General and approve the application.

Sources: [doc/installation.md:4-20]()

## Method 2: Python Library Installation

You can install capa as a Python library using pip, which is useful for integrating capa into your own Python projects or scripts.

```bash
pip install flare-capa
```

### Rules and Signatures

When installing capa as a Python library, the default rule set is not included. You'll need to obtain the rules separately:

```mermaid
flowchart TD
    subgraph "Python Library Setup"
        A["pip install flare-capa"]
        B["Download Rules"]
        C["Download Signatures (Optional)"]
        D["Configure Paths"]
        
        A --> B
        A --> C
        B --> D
        C --> D
        
        D --> E["capa -r /path/to/rules -s /path/to/sigs file.exe"]
    end
```

1. Download rules from [capa-rules releases](https://github.com/mandiant/capa-rules/releases)
2. Pass the rule directory using the `-r` parameter:
   ```bash
   capa -r /path/to/capa-rules suspicious.exe
   ```
3. (Optional) Set up library identification signatures from [signatures directory](https://github.com/mandiant/capa/tree/master/sigs)
4. Pass the signature directory using the `-s` parameter:
   ```bash
   capa -s /path/to/capa-sigs suspicious.exe
   ```

Sources: [doc/installation.md:22-44](), [pyproject.toml:75-108]()

## Method 3: Installation from Source

For development purposes or to modify capa, you'll want to install from source code.

### Cloning the Repository

capa uses submodules to separate code, rules, and test data:

```bash
# Clone with all submodules (includes malware samples)
git clone --recurse-submodules https://github.com/mandiant/capa.git /local/path/to/src

# Or, clone only the code and rules (more common)
git clone https://github.com/mandiant/capa.git /local/path/to/src
cd /local/path/to/src
git submodule update --init rules
```

### Installing in Development Mode

Install the source code in "editable" mode to see changes reflected immediately:

```bash
pip install -e /local/path/to/src
```

Sources: [doc/installation.md:49-74]()

## Development Environment Setup

For development, it's recommended to use Python's virtual environment (venv) feature to avoid conflicts between different projects.

### Creating a Virtual Environment

```bash
# Create the environment in the parent directory
python3 -m venv ../capa-env

# Activate on Linux/macOS
source ../capa-env/bin/activate

# Activate on Windows
..\capa-env\Scripts\activate.bat
```

### Installing Development Dependencies

capa uses specific pinned dependencies for development to ensure a consistent environment:

```bash
# Install pinned dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -e /local/path/to/src[dev]

# For script dependencies too
pip install -e /local/path/to/src[dev,scripts]
```

### Development Tools

capa uses several tools for code quality and formatting:

```mermaid
flowchart LR
    subgraph "Development Tools"
        A["pre-commit"]
        B["Code Formatters"]
        C["Linters"]
        D["Type Checking"]
        
        A --> B
        A --> C
        A --> D
        
        B --> B1["black"]
        B --> B2["isort"]
        B --> B3["capafmt"]
        
        C --> C1["ruff"]
        C --> C2["flake8"]
        
        D --> D1["mypy"]
    end
```

You can run all linters using pre-commit:

```bash
pre-commit run --hook-stage=manual --all-files
```

Or set up pre-commit hooks to run automatically:

```bash
pre-commit install --hook-type=pre-commit
pre-commit install --hook-type=pre-push
```

Sources: [doc/installation.md:76-141](), [pyproject.toml:119-152]()

## Building Standalone Binaries

You can compile capa into a standalone binary using PyInstaller:

### Prerequisites

```bash
# Install PyInstaller
pip install pyinstaller

# Or install with build dependencies
pip install -e /local/path/to/src[build]
```

### Generate Rule Cache

To improve performance, generate a cache for all rules:

```bash
python scripts/cache-ruleset.py rules/ cache/
```

### Build with PyInstaller

```bash
pyinstaller .github/pyinstaller/pyinstaller.spec
```

The compiled binary will be in the `dist/` directory.

Sources: [doc/installation.md:142-162]()

## Dependencies Structure

capa has different dependency requirements depending on how you're using it:

```mermaid
flowchart TD
    subgraph "capa Dependencies"
        A["Core Dependencies"]
        B["Optional Backend Dependencies"]
        C["Development Dependencies"]
        
        A --> A1["pyyaml"]
        A --> A2["colorama"]
        A --> A3["pefile"]
        A --> A4["vivisect"]
        A --> A5["dncil"]
        A --> A6["network"]
        A --> A7["protobuf"]
        
        B --> B1["IDA Pro"]
        B --> B2["Binary Ninja"]
        B --> B3["Ghidra"]
        B --> B4["CAPE/DRAKVUF/VMRay"]
        
        C --> C1["pre-commit"]
        C --> C2["pytest"]
        C --> C3["code formatters"]
        C --> C4["linters"]
        C --> C5["mypy"]
    end
```

Sources: [pyproject.toml:41-108](), [requirements.txt:1-46](), [.github/mypy/mypy.ini:1-85]()

## Platform Compatibility

capa is compatible with:

| Platform | Supported Versions | Notes |
|----------|-------------------|-------|
| Windows  | Windows 7 and newer | Standalone binary available |
| Linux    | Most modern distributions | Requires GLIB 2.26+ |
| macOS    | Catalina and newer | May require Gatekeeper approval |
| Python   | 3.10 and newer | Required for library installation |

Sources: [pyproject.toml:30](), [doc/installation.md:9-20]()

## Version Information

The current version of capa can be found in [capa/version.py:15](): `__version__ = "9.1.0"`.

When selecting rules, ensure the major version matches your capa version (e.g., v9.x.x rules for capa v9.x.x) to avoid compatibility issues.

Sources: [capa/version.py:15](), [doc/rules.md:26-29]()

## Troubleshooting

If you encounter issues when installing or running capa:

1. **Version mismatch**: Ensure rules and capa versions are compatible
2. **Missing dependencies**: Check if all required packages are installed
3. **Permission issues**: Ensure you have appropriate permissions to execute the binary
4. **macOS Gatekeeper**: Approve the application in Security & Privacy settings
5. **Linux libraries**: Verify GLIB version is 2.26 or newer

For Linux installations on older distributions, you may need to compile from source or use a container with a newer distribution.

## Integration with Analysis Tools

capa can integrate with several analysis tools. The installation method depends on how you plan to use these integrations:

| Tool | Installation Method | Notes |
|------|---------------------|-------|
| IDA Pro | Python library or source | Requires IDA Pro installation |
| Binary Ninja | Python library or source | Requires Binary Ninja installation |
| Ghidra | Python library or source | Requires Ghidra installation |
| CAPE/DRAKVUF/VMRay | Python library or source | For dynamic analysis of sandbox reports |

The standalone binary can automatically detect installations of relevant third-party applications and use their backends (notably, idalib and Binary Ninja).

Sources: [capa/loader.py:301-352](), [capa/features/extractors/ida/idalib.py:26-124]()

---

# Page: Basic Usage

# Basic Usage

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



This page explains how to use the capa tool from the command line to analyze files and understand the capabilities detected. It covers basic command syntax, common arguments, and how to interpret results. For advanced usage options, see [Advanced Usage](#6).

## Command Line Syntax

The basic syntax for running capa is:

```
capa [options] <sample>
```

Where `<sample>` is the path to the file you want to analyze, which can be:
- Windows PE files
- ELF files
- .NET modules
- Shellcode files
- Sandbox reports (CAPE, DRAKVUF, VMRay)

Sources: [README.md:27-31](), [capa/main.py:260-281]()

## Basic Analysis Examples

### Analyzing an Executable

To analyze a Windows executable file:

```bash
capa suspicious.exe
```

This command performs static analysis on the executable and displays its capabilities in the default output format.

Here's an example of what the output might look like:

```
+--------------------+------------------------------------------------------------------------+
| ATT&CK Tactic      | ATT&CK Technique                                                       |
|--------------------+------------------------------------------------------------------------|
| DEFENSE EVASION    | Obfuscated Files or Information [T1027]                                |
| DISCOVERY          | Query Registry [T1012]                                                 |
|                    | System Information Discovery [T1082]                                   |
| EXECUTION          | Command and Scripting Interpreter::Windows Command Shell [T1059.003]   |
|                    | Shared Modules [T1129]                                                 |
| EXFILTRATION       | Exfiltration Over C2 Channel [T1041]                                   |
| PERSISTENCE        | Create or Modify System Process::Windows Service [T1543.003]           |
+--------------------+------------------------------------------------------------------------+

+-------------------------------------------+-------------------------------------------------+
| CAPABILITY                                | NAMESPACE                                       |
|-------------------------------------------+-------------------------------------------------|
| read and send data from client to server  | c2/file-transfer                               |
| execute shell command and capture output  | c2/shell                                       |
| receive data (2 matches)                  | communication                                   |
| send data (6 matches)                     | communication                                   |
| connect to HTTP server (3 matches)        | communication/http/client                       |
| send HTTP request (3 matches)             | communication/http/client                       |
| create pipe                               | communication/named-pipe/create                 |
| get socket status (2 matches)             | communication/socket                            |
| receive data on socket (2 matches)        | communication/socket/receive                    |
| send data on socket (3 matches)           | communication/socket/send                       |
| connect TCP socket                        | communication/socket/tcp                        |
| encode data using Base64                  | data-manipulation/encoding/base64               |
| encode data using XOR (6 matches)         | data-manipulation/encoding/xor                  |
| run as a service                          | executable/pe                                   |
| get common file path (3 matches)          | host-interaction/file-system                    |
| read file                                 | host-interaction/file-system/read               |
| write file (2 matches)                    | host-interaction/file-system/write              |
| print debug messages (2 matches)          | host-interaction/log/debug/write-event          |
| resolve DNS                               | host-interaction/network/dns/resolve            |
| get hostname                              | host-interaction/os/hostname                    |
| create process                            | host-interaction/process/create                 |
| create registry key                       | host-interaction/registry/create                |
| create service                            | host-interaction/service/create                 |
| create thread                             | host-interaction/thread/create                  |
| persist via Windows service               | persistence/service                             |
+-------------------------------------------+-------------------------------------------------+
```

Sources: [README.md:37-82]()

### Analyzing Dynamic Sandbox Reports

capa supports analyzing sandbox reports to detect capabilities from dynamic execution traces:

```bash
capa sandbox_report.json
```

capa supports multiple sandbox report formats:
- CAPE (`.json`, `.json_`, `.json.gz`)
- DRAKVUF (`.log`, `.log.gz`)
- VMRay (analysis archive `.zip`)

Sources: [README.md:152-176](), [capa/helpers.py:209-229]()

## Command Line Options

### Common Options

```
-v, --verbose          Enable verbose result document
-vv, --vverbose        Enable very verbose result document
-d, --debug            Enable debugging output on STDERR
-q, --quiet            Disable all output but errors
--color [auto|always|never]  Control ANSI color usage in output
```

Sources: [capa/main.py:243-258]()

### Format Specification

```
-f, --format FORMAT    Select input format
                       Format can be: auto (default), pe, dotnet, elf, sc32, sc64,
                       cape, drakvuf, vmray, freeze, binexport2, binja_db
```

Sources: [capa/main.py:268-290]()

### Backend Selection

```
-b, --backend BACKEND  Select backend for analysis
                       Backend can be: auto (default), vivisect, ida, pefile, binja,
                       dotnet, binexport2, freeze, cape, drakvuf, vmray
```

Sources: [capa/main.py:292-314]()

### Rules and Signatures

```
-r, --rules RULES      Path to rule file or directory (uses embedded rules by default)
-s, --signatures SIGS  Path to signatures for identifying library functions
-t, --tag TAG          Filter rules by tag
```

Sources: [capa/main.py:348-367]()

### Process and Function Filtering

```
--restrict-to-functions FUNCTIONS  Comma-separated list of function addresses to analyze
--restrict-to-processes PROCESSES   Comma-separated list of process IDs to analyze
```

Sources: [capa/main.py:317-330]()

## Understanding the Analysis Workflow

```mermaid
flowchart TD
    subgraph "Basic Usage Flow"
        A["Input File"]
        B["Feature Extraction"]
        C["Rule Matching"]
        D["Results Rendering"]
        
        A --> B
        B --> C
        C --> D
    end
    
    subgraph "Input Types"
        A1["Static Analysis\n(PE/ELF/.NET/Shellcode)"]
        A2["Dynamic Analysis\n(CAPE/DRAKVUF/VMRay)"]
        
        A --> A1
        A --> A2
    end
    
    subgraph "Feature Extractors"
        B1["StaticFeatureExtractor"]
        B2["DynamicFeatureExtractor"]
        
        B --> B1
        B --> B2
        A1 --> B1
        A2 --> B2
    end
    
    subgraph "Output Formats"
        D1["Default Output"]
        D2["Verbose Output (-v)"]
        D3["Very Verbose Output (-vv)"]
        D4["JSON Output"]
        
        D --> D1
        D --> D2
        D --> D3
        D --> D4
    end
```

Sources: [capa/main.py:109-115](), [capa/capabilities/common.py]()

## Command Line Arguments Detailed View

```mermaid
classDiagram
    class "capa CLI" {
        InputFile
        Options
    }
    
    class "InputFile" {
        PE
        ELF
        .NET
        Shellcode
        SandboxReports
    }
    
    class "Options" {
        Format
        Backend
        Verbosity
        Rules
        Filters
        OutputControl
    }
    
    class "Format" {
        auto
        pe
        elf
        dotnet
        sc32/sc64
        cape/drakvuf/vmray
        freeze/binexport2
    }
    
    class "Backend" {
        auto
        vivisect
        ida
        pefile
        binja
        dotnet
        binexport2
        cape/drakvuf/vmray
    }
    
    class "Verbosity" {
        normal
        verbose(-v)
        veryVerbose(-vv)
        debug(-d)
        quiet(-q)
    }
    
    class "Filters" {
        tag(-t)
        restrictToFunctions
        restrictToProcesses
    }
    
    class "OutputControl" {
        color
    }
    
    "capa CLI" --> "InputFile"
    "capa CLI" --> "Options"
    "Options" --> "Format"
    "Options" --> "Backend"
    "Options" --> "Verbosity"
    "Options" --> "Filters" 
    "Options" --> "OutputControl"
```

Sources: [capa/main.py:217-367]()

## Detailed Output Options

### Default Output

The default output provides a summary of detected capabilities grouped by ATT&CK tactics and namespaces. This is useful for quickly understanding what the sample can do.

### Verbose Output (-v)

The verbose output provides more details about the matched capabilities, including:
- Rule metadata (author, references)
- Match locations

### Very Verbose Output (-vv)

The very verbose output provides the most detailed information:
- Full rule statement trees
- Exact locations where features were found
- Complete explanation of why a rule was matched

Example of very verbose output:

```
execute shell command and capture output
namespace   c2/shell
author      matthew.williams@mandiant.com
scope       function
att&ck      Execution::Command and Scripting Interpreter::Windows Command Shell [T1059.003]
references  https://docs.microsoft.com/en-us/windows/win32/api/processthreadsapi/ns-processthreadsapi-startupinfoa
function @ 0x4011C0
  and:
    match: create a process with modified I/O handles and window @ 0x4011C0
      and:
        number: 257 = STARTF_USESTDHANDLES | STARTF_USESHOWWINDOW @ 0x4012B8
        or:
          number: 68 = StartupInfo.cb (size) @ 0x401282
        or: = API functions that accept a pointer to a STARTUPINFO structure
          api: kernel32.CreateProcess @ 0x401343
    match: create pipe @ 0x4011C0
      or:
        api: kernel32.CreatePipe @ 0x40126F, 0x401280
    optional:
      match: create thread @ 0x40136A, 0x4013BA
        or:
          and:
            os: windows
            or:
              api: kernel32.CreateThread @ 0x4013D7
        or:
          and:
            os: windows
            or:
              api: kernel32.CreateThread @ 0x401395
    or:
      string: "cmd.exe" @ 0x4012FD
```

Sources: [README.md:105-148]()

### JSON Output

JSON output can be used for programmatic processing and integration with other tools. The JSON format includes all details about matched capabilities, feature locations, and metadata.

## Common Usage Patterns

### Quick Triage

For quick triage of a sample, use the default output:

```bash
capa suspicious.exe
```

### Detailed Analysis

For detailed analysis to understand why capa detected certain capabilities:

```bash
capa -vv suspicious.exe
```

### Batch Processing

For analyzing multiple samples, use the bulk-process script:

```bash
python scripts/bulk-process.py /path/to/samples/directory
```

The script will process all files in the directory and output a JSON document with results for each file.

Sources: [scripts/bulk-process.py:15-67]()

## Capabilities Explorer

To interactively explore capa results in your browser:

- Use the [capa Explorer Web](https://mandiant.github.io/capa/explorer/) to view JSON results online
- Download a standalone HTML file for offline usage

Sources: [README.md:90-96]()

## Feature Extraction and Display

To view the features that capa extracts from a file (helpful for rule development):

```bash
python scripts/show-features.py sample.exe
```

This will display all features capa extracts at the file, function, basic block, and instruction levels.

Sources: [scripts/show-features.py:16-72]()

## Viewing Capabilities by Function

To see capabilities grouped by the functions in which they were found:

```bash
python scripts/show-capabilities-by-function.py sample.exe
```

This helps identify complex functions that implement multiple capabilities.

Sources: [scripts/show-capabilities-by-function.py:17-56]()

## Troubleshooting

### Common Error Messages

1. **Packed Files Warning**:
   ```
   This sample appears to be packed.
   Packed samples have often been obfuscated to hide their logic.
   capa cannot handle obfuscation well using static analysis.
   ```
   
   Solution: Try to unpack the sample or use dynamic analysis (sandbox reports).

2. **Unsupported Format Error**:
   ```
   Input file does not appear to be a supported file.
   ```
   
   Solution: Ensure you're analyzing a supported file format or try specifying the format manually with `-f`.

3. **Unsupported Architecture Error**:
   ```
   Input file does not appear to target a supported architecture.
   ```
   
   Solution: capa currently only supports x86 (32- and 64-bit) architectures.

Sources: [capa/helpers.py:277-342](), [doc/limitations.md]()

## Limitations

capa has several known limitations that may affect analysis results:

1. **Packed files**: capa may not extract all capabilities from packed files due to obfuscation.
2. **Installers and runtime programs**: these may not be analyzed properly.
3. **Wrapper functions**: capa doesn't follow nested function calls when identifying capabilities.
4. **Loop analysis**: capa identifies loops but doesn't have a full loop scope feature.

For more information on limitations, see the [Limitations page](#doc/limitations.md).

Sources: [doc/limitations.md:1-52]()

---

# Page: Rule System

# Rule System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [capa/engine.py](capa/engine.py)
- [capa/features/common.py](capa/features/common.py)
- [capa/features/insn.py](capa/features/insn.py)
- [capa/ida/plugin/README.md](capa/ida/plugin/README.md)
- [capa/rules/__init__.py](capa/rules/__init__.py)
- [doc/limitations.md](doc/limitations.md)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_rules.py](tests/test_rules.py)

</details>



The Rule System is the core engine driving capa's capability detection. It defines how rules are structured, validated, and evaluated against features extracted from programs. This page explains the architecture and operation of the rule system, showing how rules are represented internally and how the matching engine works.

For information about the specific format of rules and how to write them, see [Rule Format](#2.1). For details on the matching engine's implementation, see [Rule Matching Engine](#2.2).

## Overview of the Rule System

The rule system consists of several key components that work together to match program capabilities:

```mermaid
flowchart TD
    subgraph "Rule System Components"
        R["Rules (YAML)"] --> RP["Rule Parser"]
        RP --> RS["Rule Set"]
        
        subgraph "Rule Structure"
            M["Metadata"] --- S["Scopes"]
            S --- F["Features"]
            F --- ST["Statements"]
        end
        
        subgraph "Matching Engine"
            ME["Matcher"] --> RES["Results"]
            ST --> LOps["Logical Operators"]
            LOps --- AND["And"]
            LOps --- OR["Or"]
            LOps --- NOT["Not"]
            LOps --- SOME["Some"]
            LOps --- RNG["Range"]
        end
        
        FS["Feature Set"] --> ME
    end
```

Sources: [capa/rules/__init__.py:85-121](capa/rules/__init__.py:85-121), [capa/engine.py:39-73](capa/engine.py:39-73)

The rule system takes YAML-formatted rules, parses them into structured rule objects, and evaluates them against features extracted from binaries to determine which capabilities are present.

## Rule Components and Structure

A rule in capa consists of metadata and a logical structure of features that need to be present to identify a capability.

```mermaid
classDiagram
    class Rule {
        +name: string
        +meta: Metadata
        +scopes: Scopes
        +statement: Statement
        +evaluate()
    }
    
    class Scopes {
        +static: Scope|None
        +dynamic: Scope|None
        +from_dict()
    }
    
    class Scope {
        <<enum>>
        FILE
        PROCESS
        THREAD
        SPAN_OF_CALLS
        CALL
        FUNCTION
        BASIC_BLOCK
        INSTRUCTION
        GLOBAL
    }
    
    class Statement {
        +name: string
        +description: string
        +evaluate()
    }
    
    class Feature {
        +name: string
        +value: Any
        +description: string
        +evaluate()
    }
    
    class LogicalOperator {
        +children: List
        +evaluate()
    }
    
    Statement <|-- LogicalOperator
    Statement <|-- Feature
    LogicalOperator <|-- And
    LogicalOperator <|-- Or
    LogicalOperator <|-- Not
    LogicalOperator <|-- Some
    LogicalOperator <|-- Range
    LogicalOperator <|-- Subscope
    
    Rule *-- Scopes
    Rule *-- Statement
    Scopes *-- Scope
```

Sources: [capa/rules/__init__.py:123-178](capa/rules/__init__.py:123-178), [capa/engine.py:40-133](capa/engine.py:40-133)

### Rule Metadata

Each rule contains metadata that describes its purpose, scope, and attribution:

```
rule:
  meta:
    name: create TCP socket
    namespace: communication/socket/tcp
    authors:
      - william.ballenthin@mandiant.com
      - joakim@intezer.com
    scopes:
      static: basic block
      dynamic: call
    mbc:
      - Communication::Socket Communication::Create TCP Socket [C0001.011]
    examples:
      - Practical Malware Analysis Lab 01-01.dll_:0x10001010
```

The metadata helps organize rules and provides context about what capabilities they detect.

Sources: [README.md:254-284](README.md:254-284), [capa/rules/__init__.py:61-82](capa/rules/__init__.py:61-82)

### Scopes

Capa supports two main types of scopes: static and dynamic. The scope determines at what level of granularity the rule applies.

```mermaid
flowchart TD
    subgraph "Static Scopes"
        direction TB
        file_static["File"] --> function["Function"]
        function --> basic_block["Basic Block"]
        basic_block --> instruction["Instruction"]
    end
    
    subgraph "Dynamic Scopes"
        direction TB
        file_dynamic["File"] --> process["Process"]
        process --> thread["Thread"]
        thread --> span_of_calls["Span of Calls"]
        span_of_calls --> call["Call"]
    end
```

Sources: [capa/rules/__init__.py:85-121](capa/rules/__init__.py:85-121), [capa/rules/__init__.py:600-634](capa/rules/__init__.py:600-634)

Each scope has specific features that can be used within it. For example, API calls can be matched at the instruction level in static analysis or at the call level in dynamic analysis.

### Features

Features are the basic elements that capa extracts from a program and matches against rules. Different types of features are supported:

| Feature Type | Description | Example in Rule | Scope |
|--------------|-------------|----------------|-------|
| API | API function call | `api: CreateFileA` | instruction, call |
| String | Text string | `string: "hello world"` | instruction, call, file, etc. |
| Number | Numeric constant | `number: 0x40` | instruction, call |
| Bytes | Byte sequence | `bytes: DE AD BE EF` | instruction |
| Characteristic | Program property | `characteristic: stack string` | instruction, basic block, etc. |
| Mnemonic | Assembly instruction | `mnemonic: xor` | instruction |
| Offset | Memory offset | `offset: 0x20` | instruction |
| OS/Format/Arch | Program attributes | `os: windows` | all |

Sources: [capa/rules/__init__.py:180-258](capa/rules/__init__.py:180-258), [capa/features/common.py:128-533](capa/features/common.py:128-533), [capa/features/insn.py:30-177](capa/features/insn.py:30-177)

## Rule Statements and Logical Structure

Rules use logical statements to combine features in meaningful ways. The rule system supports:

```mermaid
flowchart TD
    subgraph "Rule Statements"
        start["Statement"] --> and["and"]
        start --> or["or"]
        start --> not["not"]
        start --> some["n or more"]
        start --> range["count(feature): range"]
        start --> subscope["subscope"]
        
        and --> f1["feature1"]
        and --> f2["feature2"]
        or --> f3["feature3"]
        or --> f4["feature4"]
        not --> f5["feature5"]
        some --> f6["feature6"]
        some --> f7["feature7"]
        range --> f8["feature8"]
        subscope --> f9["nested statements"]
    end
```

Sources: [capa/engine.py:39-289](capa/engine.py:39-289), [capa/rules/__init__.py:637-839](capa/rules/__init__.py:637-839)

### Logical Operators

The rule system supports these core logical operators:

1. **And**: Matches when all child statements are true
2. **Or**: Matches when any child statement is true  
3. **Not**: Matches when the child statement is false
4. **Some**: Matches when at least N child statements are true
5. **Range**: Matches when a feature appears within a specified count range
6. **Subscope**: Creates a hierarchical match context

Here's a simplified example of how these are represented in a rule:

```
features:
  - or:
    - and:
      - api: CreateFileA
      - string: "log.txt"
    - and:
      - api: fopen
      - string: "w+"
```

Sources: [capa/engine.py:99-262](capa/engine.py:99-262), [tests/test_engine.py:31-157](tests/test_engine.py:31-157)

## Rule Matching Process

The rule matching process evaluates rule statements against a set of extracted features.

```mermaid
sequenceDiagram
    participant Extractor as "Feature Extractor"
    participant FeatureSet as "Feature Set"
    participant Matcher as "Rule Matcher"
    participant Rule as "Rule"
    participant Result as "Result Document"
    
    Extractor->>FeatureSet: Extract features from program
    Matcher->>FeatureSet: Get features
    Matcher->>Rule: Evaluate rule
    Rule->>Rule: Evaluate statement tree
    Rule->>FeatureSet: Check features
    FeatureSet-->>Rule: Return matching features
    Rule-->>Matcher: Return result (Success/Failure)
    Matcher->>Result: Add matches to result document
```

Sources: [capa/engine.py:302-346](capa/engine.py:302-346), [capa/features/common.py:70-125](capa/features/common.py:70-125)

### Evaluation Strategy

The rule matching engine uses a short-circuit evaluation strategy to efficiently process rules:

1. For `And` operators: Stop evaluating as soon as a child statement fails
2. For `Or` operators: Stop evaluating as soon as a child statement succeeds
3. For `Some` operators: Count successes and stop when the required count is reached

This strategy improves performance, especially for complex rules with many statements.

```mermaid
flowchart TD
    subgraph "Rule Evaluation"
        R["Rule"] --> S["Statement Tree"]
        S --> E["Evaluate"]
        E --> SC{"Short Circuit?"}
        SC -->|"Yes"| SCE["Evaluate with early return"]
        SC -->|"No"| FCE["Evaluate all children"]
        SCE --> RES["Result"]
        FCE --> RES
    end
```

Sources: [capa/engine.py:113-162](capa/engine.py:113-162), [tests/test_engine.py:134-157](tests/test_engine.py:134-157)

## Rule Set Management

Capa organizes rules into rule sets, which handle rule loading, caching, and dependency management.

```mermaid
classDiagram
    class RuleSet {
        +file_rules: List[Rule]
        +function_rules: List[Rule]
        +basic_block_rules: List[Rule]
        +instruction_rules: List[Rule]
        +process_rules: List[Rule]
        +thread_rules: List[Rule]
        +span_of_calls_rules: List[Rule]
        +call_rules: List[Rule]
        +load_rules_from_directory(path)
        +load_rule(path)
    }
    
    class Rule {
        +name: string
        +meta: dict
        +scopes: Scopes
        +statement: Statement
        +from_yaml(text)
        +evaluate(features)
    }
    
    RuleSet o-- Rule : contains
```

Rules are organized by scope for efficient application during analysis. The rule set also handles rule dependencies to ensure that rules are evaluated in the correct order.

Sources: [capa/rules/__init__.py:1000-1500](capa/rules/__init__.py:1000-1500) (approximate lines)

## Integration with Feature Extractors

The rule system is designed to work with various feature extractors that extract information from different program formats:

```mermaid
flowchart LR
    subgraph "Feature Extractors"
        PE["PE Extractor"]
        ELF["ELF Extractor"]
        DOT["DotNet Extractor"]
        IDA["IDA Extractor"]
        VIV["Vivisect Extractor"]
        BIN["BinNinja Extractor"]
        GHID["Ghidra Extractor"]
        DYN["Dynamic Extractors"]
    end
    
    subgraph "Features"
        API["API Calls"]
        STR["Strings"]
        NUM["Numbers"]
        BYTE["Bytes"]
        CHAR["Characteristics"]
        MNE["Mnemonics"]
    end
    
    subgraph "Rule System"
        RULE["Rule Parser"]
        MATCH["Matcher"]
        RESULT["Result Document"]
    end
    
    PE --> Features
    ELF --> Features
    DOT --> Features
    IDA --> Features
    VIV --> Features
    BIN --> Features
    GHID --> Features
    DYN --> Features
    
    Features --> MATCH
    RULE --> MATCH
    MATCH --> RESULT
```

This modular design allows capa to support multiple binary formats and analysis backends while using the same rule system.

Sources: [capa/rules/__init__.py:180-258](capa/rules/__init__.py:180-258)

## Limitations of the Rule System

The rule system has some inherent limitations:

1. **Wrapper Functions**: Capa doesn't automatically detect capabilities across multiple nested function calls
2. **Loop Scope**: There's no dedicated scope for detecting patterns within loops
3. **Packers and Obfuscation**: The rule system may miss capabilities in obfuscated code

These limitations are documented to help users understand when capa might not detect certain capabilities.

Sources: [doc/limitations.md:1-52](doc/limitations.md:1-52)

## Explorer Integration

The rule system integrates with the capa explorer plugin for IDA Pro, allowing analysts to interactively explore rule matches:

```mermaid
flowchart TD
    subgraph "capa Rule System"
        RS["Rule Set"]
        ME["Matching Engine"]
        RD["Result Document"]
    end
    
    subgraph "capa Explorer Plugin"
        UI["Explorer UI"]
        FE["Feature Extractor"]
        RV["Result Viewer"]
        RG["Rule Generator"]
    end
    
    RS --> ME
    FE --> ME
    ME --> RD
    RD --> RV
    UI --- RV
    UI --- RG
    RG --> RS
```

This integration allows analysts to see exactly why a rule matched and what features contributed to the match.

Sources: [capa/ida/plugin/README.md:1-129](capa/ida/plugin/README.md:1-129)

## Summary

The capa rule system provides a powerful and flexible way to define and match capabilities in executable files. It combines a rich feature set with logical operators to create rules that can detect complex behaviors. The system supports both static and dynamic analysis, with different scopes for each analysis type.

Understanding the rule system is essential for both using capa effectively and for writing new rules to detect additional capabilities.

---

# Page: Rule Format

# Rule Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [capa/engine.py](capa/engine.py)
- [capa/features/common.py](capa/features/common.py)
- [capa/features/insn.py](capa/features/insn.py)
- [capa/ida/plugin/README.md](capa/ida/plugin/README.md)
- [capa/rules/__init__.py](capa/rules/__init__.py)
- [doc/limitations.md](doc/limitations.md)
- [scripts/capafmt.py](scripts/capafmt.py)
- [scripts/lint.py](scripts/lint.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_rules.py](tests/test_rules.py)

</details>



This page documents the format and structure of capa rules. capa uses YAML-based rules to describe the capabilities that can be detected in executable files. Each rule defines a pattern of features that, when present in a binary, indicates a specific capability. For information about writing custom rules, see [Writing Custom Rules](#2.3), and for details on how rules are evaluated see [Rule Matching Engine](#2.2).

## Rule Structure Overview

A capa rule consists of two main sections: the metadata block and the features block. The metadata describes properties of the rule itself, while the features section defines the patterns to match.

```mermaid
flowchart TD
    subgraph "Rule Structure"
        Rule["YAML Rule"]
        Meta["Metadata Block"]
        Features["Features Block"]
        
        Rule --> Meta
        Rule --> Features
        
        subgraph "Metadata Elements"
            Name["name"]
            Namespace["namespace"]
            Authors["authors"]
            Scopes["scopes (static/dynamic)"]
            ATTCK["att&ck (optional)"]
            MBC["mbc (optional)"]
            Examples["examples"]
            References["references (optional)"]
            Description["description (optional)"]
        end
        
        subgraph "Features Elements"
            LogicOps["Logical Operators"]
            FeatureTypes["Feature Types"]
            
            LogicOps --> And["and"]
            LogicOps --> Or["or"]
            LogicOps --> Not["not"]
            LogicOps --> Optional["optional"]
            LogicOps --> Some["n or more"]
            
            FeatureTypes --> Api["api"]
            FeatureTypes --> String["string"]
            FeatureTypes --> Number["number"]
            FeatureTypes --> Bytes["bytes"]
            FeatureTypes --> Offset["offset"]
            FeatureTypes --> Mnemonic["mnemonic"]
            FeatureTypes --> Characteristic["characteristic"]
            FeatureTypes --> Others["other feature types..."]
        end
        
        Meta --- Name
        Meta --- Namespace
        Meta --- Authors
        Meta --- Scopes
        Meta --- ATTCK
        Meta --- MBC
        Meta --- Examples
        Meta --- References
        Meta --- Description
        
        Features --- LogicOps
        Features --- FeatureTypes
    end
```

Sources: [capa/rules/__init__.py:59-130](). [tests/test_rules.py:46-105]()

## Basic Rule Example

Here's a simple example of a capa rule:

```yaml
rule:
  meta:
    name: create TCP socket
    namespace: communication/socket/tcp
    authors:
      - william.ballenthin@mandiant.com
      - joakim@intezer.com
    scopes:
      static: basic block
      dynamic: call
    mbc:
      - Communication::Socket Communication::Create TCP Socket [C0001.011]
    examples:
      - Practical Malware Analysis Lab 01-01.dll_:0x10001010
  features:
    - or:
      - and:
        - number: 6 = IPPROTO_TCP
        - number: 1 = SOCK_STREAM
        - number: 2 = AF_INET
        - or:
          - api: ws2_32.socket
          - api: ws2_32.WSASocket
          - api: socket
      - property/read: System.Net.Sockets.TcpClient::Client
```

Sources: [README.md:255-280]()

## Metadata Block

The metadata block provides information about the rule, its purpose, and its scope of application. This information helps users understand the rule and is used by capa for rule management and evaluation.

### Required Metadata Fields

These fields must be present in all rules:

| Field | Description |
|-------|-------------|
| `name` | A descriptive name for the capability (should start with lowercase) |
| `authors` | List of rule authors (email addresses) |
| `scopes` | Specifies where the rule can be applied (static and dynamic scopes) |

### Optional Metadata Fields

These fields provide additional context but are not required:

| Field | Description |
|-------|-------------|
| `namespace` | Categorizes the rule (e.g., `communication/http/client`) |
| `description` | Detailed explanation of what the rule detects |
| `att&ck` | MITRE ATT&CK techniques related to the capability |
| `mbc` | Malware Behavior Catalog behaviors |
| `references` | URLs or citations to documentation |
| `examples` | Sample files where this capability can be found |
| `lib` | Flag indicating the rule is a library rule |

Sources: [capa/rules/__init__.py:59-82](), [scripts/lint.py:118-145]()

### Scopes

The `scopes` field specifies where and how the rule applies. It must contain both `static` and `dynamic` entries, even if one is set to `unsupported`.

```yaml
scopes:
  static: function    # Can be: file, function, basic block, instruction, or unsupported
  dynamic: process    # Can be: file, process, thread, span of calls, call, or unsupported
```

At least one scope (static or dynamic) must be valid (not "unsupported").

Sources: [capa/rules/__init__.py:84-177](), [scripts/lint.py:148-211]()

## Features Block

The features block defines patterns of code elements to match. It uses a tree-like structure of logical operators and feature types that capa will look for in the analyzed binary.

```mermaid
flowchart TD
    subgraph "Feature Structure"
        Features["Features Block"]
        
        Features --> LogicTree["Logical Expression Tree"]
        
        LogicTree --> Operators["Logical Operators"]
        LogicTree --> LeafFeatures["Leaf Features"]
        
        Operators --> And["and (all children must match)"]
        Operators --> Or["or (any child must match)"]
        Operators --> Not["not (child must not match)"]
        Operators --> Some["n or more (at least n children match)"]
        Operators --> Optional["optional (0 or more)"]
        
        LeafFeatures --> Api["api (API function call)"]
        LeafFeatures --> String["string (text string)"]
        LeafFeatures --> Number["number (integer constant)"]
        LeafFeatures --> Regex["regex (/pattern/)"]
        LeafFeatures --> Characteristic["characteristic (code property)"]
        LeafFeatures --> Match["match (other rule match)"]
        LeafFeatures --> OtherTypes["other feature types..."]
    end
```

Sources: [capa/rules/__init__.py:180-269](), [capa/engine.py:39-247]()

### Logical Operators

Logical operators combine features to express complex patterns:

| Operator | Syntax | Description |
|----------|--------|-------------|
| `and` | `- and:` | All child statements must match |
| `or` | `- or:` | At least one child statement must match |
| `not` | `- not:` | The child statement must not match |
| `n or more` | `- 2 or more:` | At least n child statements must match |
| `optional` | `- optional:` | Alias for "0 or more" - match is not required |

Sources: [capa/engine.py:98-186](), [capa/rules/__init__.py:636-658]()

### Feature Types

Feature types define what capa should look for in the binary:

| Feature | Description | Example |
|---------|-------------|---------|
| `api` | API function call | `- api: CreateFileA` |
| `string` | Text string | `- string: "HTTP/1.1"` |
| `number` | Integer constant | `- number: 0x40 = CREATE_ALWAYS` |
| `bytes` | Byte sequence | `- bytes: FF D8 FF E0` |
| `mnemonic` | Assembly instruction | `- mnemonic: xor` |
| `offset` | Memory offset | `- offset: 0x14` |
| `characteristic` | Code property | `- characteristic: loop` |
| `match` | Other rule match | `- match: create file` |
| `os` | Operating system | `- os: windows` |
| `arch` | Architecture | `- arch: amd64` |
| `format` | File format | `- format: pe` |

Sources: [capa/features/common.py:127-532](), [capa/features/insn.py:21-177](), [capa/rules/__init__.py:414-459]()

### Feature Description Syntax

Features can include descriptions to aid in understanding:

```yaml
- number: 0x40 = CREATE_ALWAYS   # Inline description format

# Or as a separate property:
- number: 0x40
  description: CREATE_ALWAYS
```

Sources: [capa/rules/__init__.py:462-540]()

## Rule Evaluation Process

When capa analyzes a binary, it evaluates rules against extracted features to identify capabilities.

```mermaid
flowchart TD
    subgraph "Rule Evaluation Process"
        Binary["Binary File"]
        Extraction["Feature Extraction"]
        Features["Extracted Features"]
        RuleSet["Rule Set"]
        Evaluation["Rule Matching"]
        Results["Matched Capabilities"]
        
        Binary --> Extraction
        Extraction --> Features
        Features --> Evaluation
        RuleSet --> Evaluation
        Evaluation --> Results
        
        subgraph "Matching Logic"
            FeatureTest["Test Features Against Rules"]
            Subscope["Evaluate Subscopes"]
            LogicalEval["Apply Logical Operators"]
            ResultCollection["Collect Match Results"]
            
            FeatureTest --> LogicalEval
            LogicalEval --> ResultCollection
            Subscope --> FeatureTest
        end
        
        Evaluation --- FeatureTest
    end
```

Sources: [capa/engine.py:302-345]()

### Scopes and Subscopes

Rules can be matched at different scopes, which define the context of analysis:

**Static Scopes** (binary structure):
- `file`: Whole file
- `function`: Individual function
- `basic block`: Single basic block
- `instruction`: Single instruction

**Dynamic Scopes** (execution):
- `file`: Whole execution
- `process`: Process context
- `thread`: Thread context
- `span of calls`: Window of API calls
- `call`: Individual API call

Rules can use subscopes to match patterns at different levels:

```yaml
features:
  - and:
    - api: CreateProcessA
    - function:  # Subscope
      - and:
        - api: GetTempPathA
        - api: WriteFile
```

Sources: [capa/rules/__init__.py:84-143](), [capa/rules/__init__.py:249-274](), [capa/rules/__init__.py:597-634]()

## Special Rule Features

### Counting Features

The `count` operator matches based on the number of occurrences of a feature:

```yaml
# Match exactly 2 occurrences of a string
- count(string(password)): 2

# Match 1 to 5 occurrences of an API call
- count(api(CreateFile)): (1, 5)
```

Sources: [capa/rules/__init__.py:377-413](), [tests/test_rules.py:197-253]()

### Feature Access Types

Some features support access types to specify read or write operations:

```yaml
- property/read: System.Net.Sockets.TcpClient::Client
- property/write: System.IO.FileStream::Name
```

Sources: [capa/features/common.py:39-45](), [capa/features/insn.py:35-54]()

### Regular Expressions

String features can use regular expressions for pattern matching:

```yaml
- string: /admin[\/_]login\.php/i
```

Sources: [capa/features/common.py:312-375]()

## Rule File Organization

Rules should be organized according to several conventions:

1. Each rule is stored in its own YAML file
2. The filename should match the rule's name (lowercase, hyphens instead of spaces)
3. Rules should be organized in directories matching their namespace
4. Library rules (used by other rules) should be in the `lib` directory

Sources: [scripts/lint.py:85-115](), [scripts/lint.py:680-707]()

## Best Practices

When writing capa rules, follow these best practices:

1. **Rule naming**: Use lowercase initial letter for rule names
2. **Namespace**: Use appropriate namespace to categorize the rule
3. **Description**: Provide clear descriptions for rules and features
4. **Examples**: Include examples of where the rule matches
5. **Logical structure**: Avoid unnecessary nesting of statements
6. **Feature description**: Add descriptions to numbers and other features for clarity
7. **Rule validation**: Use the linting tool to validate rules

Sources: [scripts/lint.py:85-307](), [scripts/lint.py:409-465]()

## Rule Validation and Formatting

capa provides tools to ensure rules are properly formatted and valid:

- `capa-lint`: Validates rule content and structure
- `capafmt`: Reformats rules to consistent style

Common validation checks include:
- Required metadata fields are present
- Feature types are valid for the specified scope
- Rule dependencies are compatible
- Feature syntax is correct
- Namespaces match directory structure

Sources: [scripts/lint.py:14-22](), [scripts/capafmt.py:15-23]()

## Rules System Integration

Rules are organized in a rule set that is loaded and used by capa during analysis.

```mermaid
flowchart LR
    subgraph "Rule System Architecture"
        RuleYAML["YAML Rule Files"]
        RuleParser["Rule Parser"]
        RuleObjects["Rule Objects"]
        RuleSet["RuleSet"]
        Capabilities["Capability Detector"]
        Results["Result Document"]
        
        RuleYAML --> RuleParser
        RuleParser --> RuleObjects
        RuleObjects --> RuleSet
        RuleSet --> Capabilities
        Capabilities --> Results
        
        subgraph "Rule Components"
            Parser["Rule.from_yaml()"]
            Validator["Rule Validation"]
            StatementTree["Statement Tree Construction"]
            
            Parser --> Validator
            Validator --> StatementTree
        end
        
        RuleParser -.- Parser
    end
```

Sources: [capa/rules/__init__.py:276-310](), [capa/engine.py:280-345]()

## Conclusion

The capa rule format provides a flexible and powerful way to describe capabilities in executable files. By combining metadata with feature patterns, rules can identify complex behaviors in binaries. When writing rules, focus on clear descriptions, appropriate namespaces, and logical organization of features to create effective and maintainable detection logic.

---

# Page: Rule Matching Engine

# Rule Matching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [capa/engine.py](capa/engine.py)
- [capa/features/common.py](capa/features/common.py)
- [capa/features/insn.py](capa/features/insn.py)
- [capa/ida/plugin/README.md](capa/ida/plugin/README.md)
- [capa/rules/__init__.py](capa/rules/__init__.py)
- [capa/rules/cache.py](capa/rules/cache.py)
- [doc/limitations.md](doc/limitations.md)
- [scripts/cache-ruleset.py](scripts/cache-ruleset.py)
- [scripts/capa2yara.py](scripts/capa2yara.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_fmt.py](tests/test_fmt.py)
- [tests/test_optimizer.py](tests/test_optimizer.py)
- [tests/test_rule_cache.py](tests/test_rule_cache.py)
- [tests/test_rules.py](tests/test_rules.py)
- [tests/test_rules_insn_scope.py](tests/test_rules_insn_scope.py)
- [tests/test_scripts.py](tests/test_scripts.py)

</details>



This document explains capa's rule matching engine - the system responsible for evaluating rules against extracted features to identify capabilities in programs. The matching engine is the heart of capa, determining whether a program exhibits specific behaviors based on the features extracted from it and the rules defined to detect certain capabilities.

For information about rule formats and how to write rules, see [Rule Format](#2.1). For information about feature extraction, see [Feature Extraction](#3).

## Overview of the Rule Matching Engine

The rule matching engine takes extracted features from a program and evaluates them against a set of rules to identify capabilities. The engine uses a tree-based evaluation model that recursively processes logical statements to determine matches.

```mermaid
flowchart TB
    subgraph "Rule Matching Engine"
        direction TB
        Features["Feature Set"] --> Evaluator["Statement Evaluator"]
        Rules["Rule Set"] --> Evaluator
        Evaluator --> Results["Match Results"]
    end
    
    subgraph "Feature Types"
        direction TB
        APIFeature["API calls"]
        StringFeature["Strings"]
        MnemonicFeature["Mnemonics"]
        CharacteristicFeature["Characteristics"]
        NumberFeature["Numbers"]
        BytesFeature["Bytes"]
        RegexFeature["Regular Expressions"]
    end
    
    subgraph "Statement Types"
        direction TB
        AndStatement["And"]
        OrStatement["Or"]
        NotStatement["Not"]
        SomeStatement["N or more"]
        RangeStatement["Range"]
    end
    
    Features -.- Feature1["Feature(at address)"]
    Feature1 -.- Feature2["Feature(at address)"]
    Features -.- FeatureTypes["Contains various feature types"]
    FeatureTypes -.- "Feature Types"
    Rules -.- Rule1["Rule(statements)"]
    Rule1 -.- Rule2["Rule(statements)"]
    Rule1 -.- StatementTree["Contains statement trees"]
    StatementTree -.- "Statement Types"
```

Sources: [capa/engine.py](https://github.com/mandiant/capa/blob/master/capa/engine.py), [capa/rules/__init__.py](https://github.com/mandiant/capa/blob/master/capa/rules/__init__.py)

## Core Components

The rule matching engine consists of several key components that work together:

### Feature Set

A FeatureSet is a dictionary mapping features to the locations where they were found. This is the primary data structure used during matching.

```python
FeatureSet = dict[Feature, set[Address]]
```

The FeatureSet allows the engine to quickly check if a feature exists and find where it's located.

### Statements

Statements are the building blocks of rules and represent logical operations. The core statement types are:

| Statement Type | Description | Purpose |
|---------------|-------------|---------|
| `And` | Logical AND | Matches if all children match |
| `Or` | Logical OR | Matches if any child matches |
| `Not` | Logical NOT | Matches if child does not match |
| `Some` | N or more | Matches if at least N children match |
| `Range` | Count range | Matches if child appears within specified count range |
| `Subscope` | Scope delimiter | Used for specifying different scopes within rules |

Each statement evaluates to a Result object containing:
- Success/failure status
- The statement itself
- Child results
- Locations of matches

Sources: [capa/engine.py:40-262](https://github.com/mandiant/capa/blob/master/capa/engine.py#L40-L262)

### Match Results

The result of the matching process is a MatchResults dictionary mapping rule names to a list of (address, result) tuples:

```python
MatchResults = Mapping[str, list[tuple[Address, Result]]]
```

This structure not only tells you if a rule matched, but also where it matched and details of how it matched.

Sources: [capa/engine.py:277-279](https://github.com/mandiant/capa/blob/master/capa/engine.py#L277-L279)

## Rule Structure and Representation

Rules in capa are defined in YAML format but are parsed into code objects for matching. The following diagram shows how a rule is represented in code:

```mermaid
classDiagram
    class Rule {
        +name: str
        +scopes: Scopes
        +statement: Statement
        +meta: dict
        +definition: str
        +evaluate(features, short_circuit=True): Result
    }
    
    class Scopes {
        +static: Optional[Scope]
        +dynamic: Optional[Scope]
        +contains(scope): bool
        +from_dict(dict): Scopes
    }
    
    class Scope {
        <<enumeration>>
        FILE
        PROCESS
        THREAD
        SPAN_OF_CALLS
        CALL
        FUNCTION
        BASIC_BLOCK
        INSTRUCTION
        GLOBAL
    }
    
    class Statement {
        +name: str
        +description: Optional[str]
        +evaluate(features, short_circuit=True): Result
        +get_children(): Iterator[Union[Statement, Feature]]
    }
    
    class And {
        +children: list[Union[Statement, Feature]]
    }
    
    class Or {
        +children: list[Union[Statement, Feature]]
    }
    
    class Not {
        +child: Union[Statement, Feature]
    }
    
    class Some {
        +count: int
        +children: list[Union[Statement, Feature]]
    }
    
    class Range {
        +child: Union[Statement, Feature]
        +min: int
        +max: int
    }
    
    class Feature {
        +name: str
        +value: Union[str, int, float, bytes]
        +description: Optional[str]
        +evaluate(features, short_circuit=True): Result
    }
    
    Rule *-- Scopes
    Rule *-- Statement
    Scopes *-- Scope
    Statement <|-- And
    Statement <|-- Or
    Statement <|-- Not
    Statement <|-- Some
    Statement <|-- Range
    And o-- Statement
    And o-- Feature
    Or o-- Statement
    Or o-- Feature
    Not o-- Statement
    Not o-- Feature
    Some o-- Statement
    Some o-- Feature
    Range o-- Feature
```

When a YAML rule is loaded, it's parsed into a Rule object containing:
1. Metadata (name, author, etc.)
2. Scopes (where to look for matches)
3. A statement tree representing the logical structure of the rule

Sources: [capa/rules/__init__.py:85-177](https://github.com/mandiant/capa/blob/master/capa/rules/__init__.py#L85-L177), [capa/engine.py:39-286](https://github.com/mandiant/capa/blob/master/capa/engine.py#L39-L286)

## Matching Process

The rule matching process follows these steps:

```mermaid
flowchart TD
    Start["Start Matching"] --> LoadRules["Load Rules"]
    LoadRules --> ExtractFeatures["Extract Features"]
    ExtractFeatures --> IterateRules["For Each Rule"]
    
    IterateRules --> EvaluateRule["Evaluate Rule
    (with short-circuiting)"]
    EvaluateRule -- "No Match" --> NextRule["Next Rule"]
    EvaluateRule -- "Match" --> EvaluateFullRule["Re-evaluate Rule
    (without short-circuiting)"]
    
    EvaluateFullRule --> RecordMatch["Record Match in Results"]
    RecordMatch --> UpdateFeatures["Update Features with
    MatchedRule Feature"]
    UpdateFeatures --> NextRule
    
    NextRule -- "More Rules" --> IterateRules
    NextRule -- "All Rules Processed" --> End["Return Results"]
```

The core matching function processes rules in a specific order (topologically sorted by dependency) and builds up a dictionary of matched rules.

Key aspects of the process:
1. First evaluation uses short-circuiting for performance
2. Successful matches are re-evaluated without short-circuiting to capture all results
3. Matched rules are added as features themselves, enabling rule dependencies

Sources: [capa/engine.py:302-347](https://github.com/mandiant/capa/blob/master/capa/engine.py#L302-L347)

## Statement Evaluation

Each type of statement has specific evaluation logic:

### And Statement

```mermaid
flowchart TB
    Start["Evaluate And"] --> ShortCircuit{"Short Circuit?"}
    ShortCircuit -- "Yes" --> EvalChildrenSequential["Evaluate Children Sequentially"]
    ShortCircuit -- "No" --> EvalAllChildren["Evaluate All Children"]
    
    EvalChildrenSequential --> CheckChild{"Child Match?"}
    CheckChild -- "No" --> ReturnFalse["Return False
    (Include Results So Far)"]
    CheckChild -- "Yes" --> MoreChildren{"More Children?"}
    MoreChildren -- "Yes" --> EvalChildrenSequential
    MoreChildren -- "No" --> ReturnTrue["Return True
    (Include All Results)"]
    
    EvalAllChildren --> CheckAllResults["Check If All Results True"]
    CheckAllResults --> ReturnResult["Return Result
    (Include All Results)"]
```

An `And` statement succeeds only when all its children match. With short-circuiting enabled, evaluation stops as soon as any child fails.

### Or Statement

```mermaid
flowchart TB
    Start["Evaluate Or"] --> ShortCircuit{"Short Circuit?"}
    ShortCircuit -- "Yes" --> EvalChildrenSequential["Evaluate Children Sequentially"]
    ShortCircuit -- "No" --> EvalAllChildren["Evaluate All Children"]
    
    EvalChildrenSequential --> CheckChild{"Child Match?"}
    CheckChild -- "Yes" --> ReturnTrue["Return True
    (Include Results So Far)"]
    CheckChild -- "No" --> MoreChildren{"More Children?"}
    MoreChildren -- "Yes" --> EvalChildrenSequential
    MoreChildren -- "No" --> ReturnFalse["Return False
    (Include All Results)"]
    
    EvalAllChildren --> CheckAnyResults["Check If Any Results True"]
    CheckAnyResults --> ReturnResult["Return Result
    (Include All Results)"]
```

An `Or` statement succeeds when any of its children match. With short-circuiting enabled, evaluation stops as soon as any child succeeds.

### Not Statement

The `Not` statement simply inverts the result of its child:

```python
def evaluate(self, features: FeatureSet, short_circuit=True):
    capa.perf.counters["evaluate.feature"] += 1
    capa.perf.counters["evaluate.feature.not"] += 1

    results = [self.child.evaluate(features, short_circuit=short_circuit)]
    success = not results[0]
    return Result(success, self, results)
```

### Some Statement

The `Some` statement succeeds when at least N of its children match:

```python
def evaluate(self, features: FeatureSet, short_circuit=True):
    capa.perf.counters["evaluate.feature"] += 1
    capa.perf.counters["evaluate.feature.some"] += 1

    if short_circuit:
        results = []
        satisfied_children_count = 0
        for child in self.children:
            result = child.evaluate(features, short_circuit=short_circuit)
            results.append(result)
            if result:
                satisfied_children_count += 1

            if satisfied_children_count >= self.count:
                # short circuit as soon as we hit the threshold
                return Result(True, self, results)

        return Result(False, self, results)
    else:
        results = [child.evaluate(features, short_circuit=short_circuit) for child in self.children]
        # note that here we cast the child result as a bool
        # because we've overridden `__bool__` above.
        #
        # we can't use `if child is True` because the instance is not True.
        success = sum([1 for child in results if bool(child) is True]) >= self.count
        return Result(success, self, results)
```

### Range Statement

The `Range` statement succeeds when the occurrences of a feature fall within a specified range:

```python
def evaluate(self, features: FeatureSet, short_circuit=True):
    capa.perf.counters["evaluate.feature"] += 1
    capa.perf.counters["evaluate.feature.range"] += 1

    count = len(features.get(self.child, []))
    if self.min == 0 and count == 0:
        return Result(True, self, [])

    return Result(self.min <= count <= self.max, self, [], locations=features.get(self.child))
```

Sources: [capa/engine.py:98-246](https://github.com/mandiant/capa/blob/master/capa/engine.py#L98-L246)

## Features Evaluation

Features are the basic units that statements operate on. When a feature is evaluated, it checks if the feature exists in the feature set:

```python
def evaluate(self, features: "capa.engine.FeatureSet", short_circuit=True) -> Result:
    capa.perf.counters["evaluate.feature"] += 1
    capa.perf.counters["evaluate.feature." + self.name] += 1
    success = self in features
    if success:
        return Result(True, self, [], locations=features[self])
    else:
        return Result(False, self, [], locations=None)
```

Some feature types have special evaluation logic:

1. **Substring** - Looks for the substring within any string feature
2. **Regex** - Applies a regular expression pattern to string features
3. **OS** - Handles special cases like the "any" OS

Sources: [capa/features/common.py:194-202](https://github.com/mandiant/capa/blob/master/capa/features/common.py#L194-L202)

## Rule Optimization

Before matching, capa optimizes rules to improve performance. The optimization process reorders statements to put the cheapest (most likely to fail) statements first, which helps with short-circuiting.

The cost hierarchy for different feature types is:

1. Global features (OS, architecture) - Cheapest
2. Instruction features (mnemonics, API calls) - Medium cost
3. String features - Higher cost
4. Complex statements (And, Or, Some) - Most expensive

By evaluating the cheapest statements first, the engine can quickly fail rules that won't match without evaluating expensive parts.

Sources: [tests/test_optimizer.py:27-73](https://github.com/mandiant/capa/blob/master/tests/test_optimizer.py#L27-L73)

## Rule Caching

To improve performance, especially for large rulesets, capa implements rule caching. The caching system:

1. Computes a unique identifier for the ruleset based on rule content
2. Stores the parsed and validated ruleset to disk
3. Loads the cached ruleset on subsequent runs

This avoids the overhead of parsing and validating rules repeatedly.

```mermaid
flowchart TD
    Start["Load Rules"] --> CacheExists{"Cache Exists?"}
    
    CacheExists -- "Yes" --> ComputeID["Compute Cache ID
    from Rule Content"]
    ComputeID --> LookupCache["Lookup Cached Ruleset"]
    LookupCache --> CacheValid{"Cache Valid?"}
    CacheValid -- "Yes" --> LoadCache["Load Cached Ruleset"]
    CacheValid -- "No" --> ParseRules
    
    CacheExists -- "No" --> ParseRules["Parse and Validate Rules"]
    ParseRules --> OptimizeRules["Optimize Rules"]
    OptimizeRules --> CacheRules["Cache Ruleset to Disk"]
    
    LoadCache --> Return["Return Ruleset"]
    CacheRules --> Return
```

Sources: [capa/rules/cache.py:36-169](https://github.com/mandiant/capa/blob/master/capa/rules/cache.py#L36-L169)

## Advanced Topics

### Subscoping

Rules can contain subscopes, which allow matching at different levels (e.g., a function rule can have an instruction subscope). When processing rules with subscopes, capa:

1. Extracts subscope statements into separate rules
2. Creates dependencies between the parent rule and subscope rules
3. Processes rules in dependency order

```mermaid
flowchart TD
    RuleWithSubscope["Rule with Subscope"] --> ExtractSubscopes["Extract Subscopes to
    Separate Rules"]
    
    ExtractSubscopes --> ParentRule["Parent Rule
    (with match: feature)"]
    ExtractSubscopes --> SubscopeRule["Subscope Rule
    (in different scope)"]
    
    ParentRule -. "Depends on" .-> SubscopeRule
```

Sources: [capa/rules/__init__.py:659-750](https://github.com/mandiant/capa/blob/master/capa/rules/__init__.py#L659-L750)

### Rule Dependencies

Rules can reference other rules using the `match` feature. This creates dependencies between rules:

```yaml
rule:
  meta:
    name: parent rule
    scopes:
      static: function
      dynamic: process
  features:
    - match: child rule  # This creates a dependency
```

The engine handles these dependencies by:
1. Topologically sorting rules by dependency
2. Processing rules in order
3. Adding matched rules as features for later rules to match against

Sources: [capa/engine.py:280-301](https://github.com/mandiant/capa/blob/master/capa/engine.py#L280-L301)

## Performance Considerations

The rule matching engine is designed for performance:

1. **Short-circuiting** - Stops evaluation as soon as possible
2. **Optimization** - Orders statements to fail fast
3. **Caching** - Avoids repeated parsing
4. **Feature indexing** - Fast lookups using the FeatureSet dictionary

Performance counters track evaluation statistics to help identify bottlenecks:

```python
capa.perf.counters["evaluate.feature"] += 1
capa.perf.counters["evaluate.feature.and"] += 1
```

Sources: [capa/engine.py:113-114](https://github.com/mandiant/capa/blob/master/capa/engine.py#L113-L114)

## Conclusion

The rule matching engine is a powerful and flexible system for evaluating complex logical rules against extracted features. It forms the core of capa's capability detection, using a recursive evaluation model to efficiently process rule statements. Through optimization, caching, and careful design, it can quickly identify capabilities in programs of various types and sizes.

---

# Page: Writing Custom Rules

# Writing Custom Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [capa/ida/plugin/README.md](capa/ida/plugin/README.md)
- [capa/ida/plugin/cache.py](capa/ida/plugin/cache.py)
- [capa/ida/plugin/form.py](capa/ida/plugin/form.py)
- [capa/ida/plugin/hooks.py](capa/ida/plugin/hooks.py)
- [capa/ida/plugin/item.py](capa/ida/plugin/item.py)
- [capa/ida/plugin/model.py](capa/ida/plugin/model.py)
- [capa/ida/plugin/proxy.py](capa/ida/plugin/proxy.py)
- [capa/ida/plugin/view.py](capa/ida/plugin/view.py)
- [doc/limitations.md](doc/limitations.md)
- [scripts/capafmt.py](scripts/capafmt.py)
- [scripts/lint.py](scripts/lint.py)

</details>



This guide explains how to write custom rules for capa, a tool that detects capabilities in executable files. Custom rules allow you to extend capa's functionality by identifying specific behaviors, techniques, or capabilities that matter to your analysis. This document covers the rule format, feature types, testing procedures, and best practices for rule authoring.

For information on using existing rules, see [Rule System](#2). For details on how rules are evaluated, see [Rule Matching Engine](#2.2).

## Understanding capa Rules

capa rules are YAML-formatted definitions that describe what makes a program capable of specific behaviors. Each rule identifies a distinctive capability, technique, or behavior in executable code by looking for patterns like API calls, strings, or instruction sequences.

```mermaid
flowchart TD
    subgraph "Rule Authoring Process"
        A["Identify Capability"] --> B["Extract Distinctive Features"]
        B --> C["Define Rule in YAML"]
        C --> D["Test Rule Against Samples"]
        D --> E["Refine Rule"]
        E -->|Iterate| B
    end
```

Sources: [README.md:247-252](). [capa/ida/plugin/README.md:24-27]()

## Rule Format

A capa rule follows a consistent structure with two main sections: metadata and features.

```yaml
rule:
  meta:
    name: example rule name
    namespace: example/namespace
    authors:
      - your.name@example.com
    scopes:
      static: function
      dynamic: call
    references:
      - https://example.com/reference
    examples:
      - 01234567890ABCDEF:0x140001000
  features:
    - and:
      - api: CreateFile
      - string: "example.txt"
```

The `meta` section provides context about the rule, while the `features` section defines the patterns that capa should look for to identify the capability.

```mermaid
classDiagram
    class Rule {
        meta
        features
    }
    
    class Meta {
        name
        namespace
        authors[]
        scopes
        references[]
        examples[]
        att&ck[]
        mbc[]
    }
    
    class Scopes {
        static: file|function|basic block|instruction|unsupported
        dynamic: file|process|thread|span of calls|call|unsupported
    }
    
    class Features {
        logical_statements
        feature_matches
    }
    
    Rule --> Meta
    Rule --> Features
    Meta --> Scopes
```

Sources: [README.md:254-283](). [scripts/lint.py:148-212]()

### Metadata Fields

The metadata section includes several important fields:

| Field | Description | Required? |
|-------|-------------|-----------|
| name | Descriptive rule name (starts with lowercase) | Yes |
| namespace | Categorization path (e.g., `anti-analysis/packer`) | Yes (except for lib rules) |
| authors | Email addresses of rule authors | Yes |
| scopes | Where the rule applies (static and dynamic) | Yes |
| references | URLs to relevant documentation | No |
| examples | Sample and offset where the rule matches | Yes |
| att&ck | MITRE ATT&CK framework references | No |
| mbc | Malware Behavior Catalog references | No |

#### Scopes

The `scopes` field defines the contexts in which your rule can match:

**Static scopes**:
- `file`: patterns across an entire file
- `function`: patterns within a function
- `basic block`: patterns within a basic block
- `instruction`: patterns at an instruction

**Dynamic scopes**:
- `file`: patterns across an entire dynamic analysis
- `process`: patterns within a process
- `thread`: patterns within a thread
- `span of calls`: patterns across a sliding window of API calls
- `call`: patterns at a single API call

Sources: [scripts/lint.py:148-212](). [README.md:254-283]()

### Features Section

The features section defines what capa should look for to identify a capability. You can combine features using logical statements to create complex matching criteria.

#### Feature Types

capa supports various feature types:

| Feature Type | Description | Example |
|--------------|-------------|---------|
| api | API function call | `api: CreateFile` |
| string | Text string | `string: "cmd.exe"` |
| substring | Partial string | `substring: "admin"` |
| regex | Regular expression | `string: /[Pp]assword/` |
| number | Numeric constant | `number: 0x40` |
| bytes | Raw byte sequence | `bytes: 48 8B 40` |
| mnemonic | Assembly instruction | `mnemonic: xor` |
| characteristic | Code property | `characteristic: loop` |
| export | Exported function | `export: DllRegisterServer` |
| import | Imported function | `import: user32.dll` |
| section | PE/ELF section | `section: .rsrc` |
| os | Operating system | `os: windows` |
| format | File format | `format: pe` |
| function/name | Function name | `function/name: decrypt` |
| arch | CPU architecture | `arch: i386` |

Sources: [scripts/lint.py:711-745](). [capa/ida/plugin/form.py:142-170](). [capa/ida/plugin/model.py:364-428]()

#### Logical Statements

You can combine features using logical operators:

| Operator | Description | Example |
|----------|-------------|---------|
| and | All features must match | `- and:` |
| or | Any feature must match | `- or:` |
| not | Feature must not be present | `- not:` |
| optional | Feature may or may not be present | `- optional:` |
| count | Match N occurrences of a feature | `- count(api(CreateFile)): 3` |
| some | Match at least N subfeatures | `- some: 2` |
| range | Match between min and max occurrences | `- range(api(CreateFile)): [2, 5]` |

```mermaid
flowchart TD
    subgraph "Feature Hierarchy"
        A["Rule Features"] --> B["Logical Operators"]
        B --> C1["and"]
        B --> C2["or"]
        B --> C3["not"]
        B --> C4["optional"]
        B --> C5["some/count/range"]
        
        C1 --> D["Feature Matches"]
        C2 --> D
        C3 --> D
        C4 --> D
        C5 --> D
        
        D --> E1["api"]
        D --> E2["string"]
        D --> E3["number"]
        D --> E4["characteristic"]
        D --> E5["other features"]
    end
```

Sources: [scripts/lint.py:450-584](). [capa/ida/plugin/view.py:79-119]()

## Rule Development Workflow

### 1. Identify a Capability

Start by identifying a specific capability you want to detect. This could be:
- A behavior you've seen in malware
- A technique from ATT&CK/MBC frameworks
- A programming pattern specific to a tool or malware family

### 2. Extract Distinctive Features

Analyze samples that exhibit the capability and identify distinctive features:

1. Use a disassembler like IDA Pro, Ghidra, or Binary Ninja
2. Identify API calls, strings, instruction patterns, etc.
3. Determine the most reliable combinations of features

### 3. Write the Rule

Create a YAML file with your rule definition:

1. Fill out the metadata completely
2. Structure the features section with logical operators
3. Include enough features to be specific but not too restrictive

### 4. Test the Rule

Test your rule against:
- Samples known to have the capability (should match)
- Samples known not to have the capability (should not match)

### 5. Refine and Iterate

Based on testing:
- Add or remove features
- Adjust logical statements
- Refine scope if needed

Sources: [capa/ida/plugin/README.md:24-31](). [scripts/capafmt.py:15-22]()

## Using capa Explorer for Rule Development

If you use IDA Pro, the capa explorer plugin simplifies rule creation.

```mermaid
flowchart LR
    subgraph "capa Explorer Rule Generation"
        A["Navigate to Function"] --> B["Click Analyze"]
        B --> C["Extract Features"]
        C --> D["Select Features for Rule"]
        D --> E["Edit Rule in Preview/Editor"]
        E --> F["Test and Save Rule"]
    end
```

1. **Navigate** to a function in IDA Pro
2. **Extract features** by clicking "Analyze" in the Rule Generator tab
3. **Select features** by double-clicking or using multi-select + right-click
4. **Build the rule structure** by rearranging features in the Editor pane
5. **Add metadata** and descriptions in the Preview pane
6. **Save the rule** to a file

Sources: [capa/ida/plugin/README.md:24-31](). [capa/ida/plugin/form.py:404-484]()

## Testing and Validating Rules

### Adding Examples

Every rule should include examples of where it matches:

```yaml
examples:
  - f1e13624e4a9b47302e83bb72252742d:0x401590
```

The format is `SAMPLE_HASH:OFFSET` where:
- `SAMPLE_HASH` is the MD5/SHA1/SHA256 of the sample
- `OFFSET` is the address where the match occurs (function/basic block/instruction)

### Running capa to Verify Rules

Use the capa CLI to verify that your rule works as expected:

```
$ capa -r path/to/your/rule.yml suspicious.exe
```

You can also use the `-v` or `-vv` flags to see detailed match information.

### Common Validation Issues

- **Rule doesn't match expected samples**: You may need more flexible matching criteria
- **Rule matches too many samples**: Your criteria may be too broad
- **Syntax errors**: Check format with `capafmt.py`
- **Lint warnings**: Run `lint.py` to catch common issues

Sources: [scripts/lint.py:249-279](). [README.md:105-149]()

## Best Practices

### Rule Naming and Organization

- **Names**: Use descriptive, action-oriented names that start with lowercase
- **Namespaces**: Follow the established organization scheme:
  - `technique/subgroup` (e.g., `anti-analysis/anti-vm`)
  - `data-manipulation/encryption/algorithm` (e.g., `data-manipulation/encryption/rc4`)

### Feature Selection

- **Favor specific features**: API calls, specific strings, instruction patterns
- **Use logical combinations**: Combine multiple features for more precise matching
- **Consider different executables**: Test against different compilers and architectures
- **String considerations**: 
  - Remember that strings must be at least 4 characters long
  - Use regex for case insensitivity (`/string/i`)

### Library Rules (`lib`)

- Library rules help with code reuse across multiple rules
- They should not have a namespace
- They should be in the `lib/` directory
- They can be referenced by other rules

### Rule Format Considerations

- Use `capafmt.py` to format your rules consistently
- Ensure your rule file uses LF (`\n`) line endings
- Check your rule with `lint.py` to catch common issues
- Name YAML files to match the rule name (lowercase with hyphens)

Sources: [scripts/lint.py:86-146](). [scripts/capafmt.py:15-22]()

## Advanced Rule Writing Techniques

### Subscopes

Subscopes allow you to match patterns within a specific context inside your scope:

```yaml
features:
  - and:
    - basic block:
      - or:
        - api: CreateFile
        - api: CreateFileEx
```

This matches a function containing a basic block that calls `CreateFile` or `CreateFileEx`.

### Nesting Statements

You can nest logical statements to create complex patterns:

```yaml
features:
  - and:
    - or:
      - api: CryptEncrypt
      - api: CryptDecrypt
    - characteristic: tight loop
    - characteristic: calls from loop
```

This matches functions that call a cryptography API within a tight loop.

### Description Field

Add contextual information to statements:

```yaml
features:
  - and:
    - api: CreateProcess
      description: create the child process
    - string: "cmd.exe"
      description: command shell
```

Sources: [capa/ida/plugin/view.py:79-119](). [capa/ida/plugin/model.py:364-428]()

## Common Pitfalls and Solutions

### Statement Organization

- **Avoid using `not` outside of an `and` statement**: Place `not` expressions under `and` statements
- **Avoid single-child statements**: Remove unnecessary parent statements
- **Place `optional` under `and` statements**: This clarifies the intent

### Feature Specificity

- **Too general**: Rule matches too many samples (add more required features)
- **Too specific**: Rule doesn't match expected samples (use more `or` statements or optional features)
- **Dependency issues**: Ensure rules that depend on other rules have compatible scopes

### IDE Plugin Considerations

- **IDA Pro**: Use the capa explorer plugin for rule development
- **Other IDEs**: Write rules manually using a text editor
- **Testing across environments**: Verify rules work across different analysis backends

Sources: [scripts/lint.py:436-584](). [capa/ida/plugin/README.md:87-112]()

## Conclusion

Writing custom capa rules is a powerful way to extend capa's capabilities for your specific analysis needs. By following the format guidelines, leveraging the right features, and adhering to best practices, you can create rules that reliably detect complex behaviors in software.

Remember to:
1. Start with clear, specific capabilities
2. Use a combination of features for reliable detection
3. Test your rules thoroughly
4. Share your rules with the community when possible

With these techniques, you can enhance your malware analysis workflow and contribute to the broader capa ecosystem.

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capa/features/address.py](capa/features/address.py)
- [capa/features/extractors/base_extractor.py](capa/features/extractors/base_extractor.py)
- [capa/features/extractors/null.py](capa/features/extractors/null.py)
- [capa/features/freeze/__init__.py](capa/features/freeze/__init__.py)
- [capa/helpers.py](capa/helpers.py)
- [capa/main.py](capa/main.py)

</details>



## Purpose and Scope

Feature extraction is a core component of capa's capability detection system. It's responsible for analyzing binary files or sandbox reports to identify characteristic elements (features) that can be matched against rules to determine the file's capabilities. 

This document describes the feature extraction architecture, including both static and dynamic feature extractors, and how they interact with the larger capa system. For information about how these features are matched against rules, see [Rule Matching Engine](#2.2).

```mermaid
flowchart TB
    subgraph "Feature Extraction System"
        Input["Input File/Report"] --> Extractor["Feature Extractor"]
        Extractor --> Features["Extracted Features"]
        Features --> RuleMatching["Rule Matching"]
    end
    
    subgraph "Feature Types"
        Features --> StaticFeatures["Static Features"]
        Features --> DynamicFeatures["Dynamic Features"]
        
        StaticFeatures --> SF1["Strings"]
        StaticFeatures --> SF2["API Calls"]
        StaticFeatures --> SF3["Instructions"]
        StaticFeatures --> SF4["Section Names"]
        
        DynamicFeatures --> DF1["API Sequences"]
        DynamicFeatures --> DF2["OS Interactions"]
        DynamicFeatures --> DF3["Network Activities"]
    end
```

Sources: [capa/main.py:34-48](). [capa/features/extractors/base_extractor.py:94-302]()

## Feature Extractor Architecture

The feature extraction system in capa is designed around a clear class hierarchy to support both static analysis (examining the structure of a binary without running it) and dynamic analysis (examining sandbox execution reports). This architecture enables capa to analyze a wide range of file formats and behavior records.

```mermaid
classDiagram
    class FeatureExtractor {
        <<interface>>
        +get_sample_hashes()
        +extract_global_features()
        +extract_file_features()
    }
    
    class StaticFeatureExtractor {
        <<abstract>>
        +get_base_address()
        +get_functions()
        +extract_function_features()
        +get_basic_blocks()
        +extract_basic_block_features()
        +get_instructions()
        +extract_insn_features()
    }
    
    class DynamicFeatureExtractor {
        <<abstract>>
        +get_processes()
        +extract_process_features()
        +get_process_name()
        +get_threads()
        +extract_thread_features()
        +get_calls()
        +extract_call_features()
        +get_call_name()
    }
    
    FeatureExtractor <|-- StaticFeatureExtractor
    FeatureExtractor <|-- DynamicFeatureExtractor
    
    StaticFeatureExtractor <|-- VivisectExtractor
    StaticFeatureExtractor <|-- IDAExtractor
    StaticFeatureExtractor <|-- PEfileExtractor
    StaticFeatureExtractor <|-- BinjaExtractor
    StaticFeatureExtractor <|-- DotNetExtractor
    
    DynamicFeatureExtractor <|-- CapeExtractor
    DynamicFeatureExtractor <|-- DrakvufExtractor
    DynamicFeatureExtractor <|-- VMRayExtractor
    
    class VivisectExtractor {
        "Extracts features using Vivisect"
    }
    
    class IDAExtractor {
        "Extracts features using IDA Pro"
    }
    
    class PEfileExtractor {
        "Extracts file-level features from PE files"
    }
    
    class BinjaExtractor {
        "Extracts features using Binary Ninja"
    }
    
    class DotNetExtractor {
        "Extracts features from .NET assemblies"
    }
    
    class CapeExtractor {
        "Extracts features from CAPE sandbox reports"
    }
    
    class DrakvufExtractor {
        "Extracts features from DRAKVUF sandbox reports"
    }
    
    class VMRayExtractor {
        "Extracts features from VMRay sandbox reports"
    }
```

Sources: [capa/features/extractors/base_extractor.py:94-302](), [capa/features/extractors/base_extractor.py:362-489]()

### Address System

Features in capa are referenced by addresses, which vary based on the analysis type. The address system provides a consistent way to locate and refer to features across different file formats and analysis methods.

```mermaid
classDiagram
    class Address {
        <<abstract>>
        +__eq__(other)
        +__lt__(other)
        +__hash__()
        +__repr__()
    }
    
    class AbsoluteVirtualAddress {
        "Memory address (VA)"
        +__repr__() -> "absolute(0xADDR)"
    }
    
    class RelativeVirtualAddress {
        "RVA from base address"
        +__repr__() -> "relative(0xADDR)"
    }
    
    class FileOffsetAddress {
        "Address relative to file start"
        +__repr__() -> "file(0xADDR)"
    }
    
    class ProcessAddress {
        "Process in dynamic trace"
        +pid: int
        +ppid: int
        +__repr__() -> "process(pid: X)"
    }
    
    class ThreadAddress {
        "Thread in dynamic trace"
        +process: ProcessAddress
        +tid: int
        +__repr__() -> "process(...), thread(tid: X)"
    }
    
    class DynamicCallAddress {
        "API call in dynamic trace"
        +thread: ThreadAddress
        +id: int
        +__repr__() -> "thread(...), call(id: X)"
    }
    
    Address <|-- AbsoluteVirtualAddress
    Address <|-- RelativeVirtualAddress
    Address <|-- FileOffsetAddress
    Address <|-- ProcessAddress
    Address <|-- ThreadAddress
    Address <|-- DynamicCallAddress
    Address <|-- DNTokenAddress
    Address <|-- DNTokenOffsetAddress
    Address <|-- _NoAddress
    
    class DNTokenAddress {
        ".NET metadata token"
        +__repr__() -> "token(0xADDR)"
    }
    
    class DNTokenOffsetAddress {
        "Offset into .NET token object"
        +token: int
        +offset: int
        +__repr__() -> "token(0xT)+(0xO)"
    }
    
    class _NoAddress {
        "Special case for addressless features"
        +__repr__() -> "no address"
    }
```

Sources: [capa/features/address.py:18-199]()

## Static Feature Extraction

Static feature extractors analyze binary files without executing them, extracting features from the file structure, code, strings, and other static elements. These extractors follow a hierarchical approach to analyze the file at multiple levels of granularity.

### Static Extraction Workflow

```mermaid
flowchart TD
    start["Input File"] --> format["File Format Detection"]
    format --> backend["Backend Selection"]
    backend --> extractor["Create Static Feature Extractor"]
    
    extractor --> global["Extract Global Features"]
    extractor --> file["Extract File Features"]
    
    subgraph "Code Analysis"
        extractor --> functions["Get Functions"]
        functions --> functionFeatures["Extract Function Features"]
        
        functionFeatures --> basicBlocks["Get Basic Blocks"]
        basicBlocks --> blockFeatures["Extract Basic Block Features"]
        
        blockFeatures --> instructions["Get Instructions"]
        instructions --> instructionFeatures["Extract Instruction Features"]
    end
    
    global --> features["Collected Features"]
    file --> features
    functionFeatures --> features
    blockFeatures --> features
    instructionFeatures --> features
```

Sources: [capa/main.py:650-882](), [capa/features/extractors/base_extractor.py:94-302]()

### Static Extraction Levels

Static feature extraction operates at several distinct levels:

| Level | Description | Example Features |
|-------|-------------|-----------------|
| Global | Features applicable to the entire analysis | OS, architecture type |
| File | File-level features | PE sections, imports, exports |
| Function | Features at function scope | Function calls, loops, stack usage |
| Basic Block | Features within a code block | Control flow patterns |
| Instruction | Individual instruction features | Specific operations, register usage |

Each level builds upon the previous, with the extractor traversing through functions, basic blocks, and instructions to comprehensively analyze the binary.

Sources: [capa/features/extractors/base_extractor.py:141-301]()

### Static Extractor Backends

Capa supports multiple backends for static feature extraction, enabling integration with different analysis tools:

| Backend | Purpose | Usage Context |
|---------|---------|---------------|
| Vivisect | Default standalone disassembler | Command-line usage |
| IDA Pro | Integration with IDA Pro | IDA Pro plugin |
| Binary Ninja | Integration with Binary Ninja | Binary Ninja plugin |
| Pefile | Basic file format analysis | Quick file header analysis |
| BinExport2 | Import from Ghidra/IDA | Cross-tool analysis |
| .NET | Analysis of .NET assemblies | .NET-specific features |

Sources: [capa/main.py:50-61](), [capa/main.py:566-601]()

## Dynamic Feature Extraction

Dynamic feature extractors analyze sandbox execution reports to identify runtime behaviors. Instead of examining static code structures, they look at process creation, thread activity, and API calls recorded during sample execution.

### Dynamic Extraction Workflow

```mermaid
flowchart TD
    start["Sandbox Report"] --> format["Report Format Detection"]
    format --> backend["Backend Selection"]
    backend --> extractor["Create Dynamic Feature Extractor"]
    
    extractor --> global["Extract Global Features"]
    extractor --> file["Extract File Features"]
    
    subgraph "Behavioral Analysis"
        extractor --> processes["Get Processes"]
        processes --> processFeatures["Extract Process Features"]
        
        processFeatures --> threads["Get Threads"]
        threads --> threadFeatures["Extract Thread Features"]
        
        threadFeatures --> calls["Get API Calls"]
        calls --> callFeatures["Extract Call Features"]
    end
    
    global --> features["Collected Features"]
    file --> features
    processFeatures --> features
    threadFeatures --> features
    callFeatures --> features
```

Sources: [capa/features/extractors/base_extractor.py:362-489](), [capa/main.py:582-597]()

### Dynamic Extraction Levels

Dynamic feature extraction operates at several distinct levels that mirror the structure of execution traces:

| Level | Description | Example Features |
|-------|-------------|-----------------|
| Global | Features applicable to the entire analysis | Sandbox type, analysis duration |
| File | Features about the sample file | File type, static properties |
| Process | Process-level behaviors | Process creation, injection |
| Thread | Thread-level activities | Thread creation, execution flow |
| Call | Individual API calls | API name, parameters, return values |

Sources: [capa/features/extractors/base_extractor.py:392-478]()

### Dynamic Extractor Backends

Capa supports several sandbox report formats for dynamic analysis:

| Backend | Report Format | Feature Focus |
|---------|--------------|---------------|
| CAPE | JSON reports from CAPE sandbox | Process, API, memory activities |
| DRAKVUF | Log files from DRAKVUF sandbox | Low-level system interactions |
| VMRay | ZIP archives from VMRay Analyzer | Comprehensive behavioral data |

Sources: [capa/main.py:581-597](), [capa/helpers.py:209-229]()

## Feature Types

Features extracted by capa represent characteristics of the code or behavior that can be matched against rules. These features span a wide range, from simple strings to complex code patterns.

### Common Feature Categories

```mermaid
flowchart TD
    Features["Extracted Features"] --> Strings["String Features"]
    Features --> API["API Features"]
    Features --> Code["Code Features"]
    Features --> Meta["Metadata Features"]
    Features --> Struct["Structural Features"]
    Features --> Behavior["Behavioral Features"]
    
    Strings --> S1["ASCII Strings"]
    Strings --> S2["Unicode Strings"]
    Strings --> S3["Stack Strings"]
    
    API --> A1["Import Functions"]
    API --> A2["Referenced APIs"]
    API --> A3["API Sequences"]
    
    Code --> C1["Instructions"]
    Code --> C2["Mnemonics"]
    Code --> C3["Number Values"]
    
    Meta --> M1["Section Names"]
    Meta --> M2["File Properties"]
    Meta --> M3["Compiler Info"]
    
    Struct --> St1["Function Calls"]
    Struct --> St2["Basic Block Patterns"]
    Struct --> St3["Control Flow"]
    
    Behavior --> B1["Process Creation"]
    Behavior --> B2["Registry Access"]
    Behavior --> B3["Network Operations"]
```

Sources: [capa/features/common.py](Not provided in the excerpts, but referenced), [capa/features/extractors/base_extractor.py:141-154](), [capa/features/extractors/base_extractor.py:392-406]()

## Feature Serialization (Freeze)

Capa provides a mechanism to serialize and deserialize extracted features, enabling analysis results to be saved and reused without re-processing the original file. This "freeze" functionality is particularly useful for sharing analysis results or creating test cases.

### Freeze Format

```mermaid
flowchart LR
    FE["Feature Extractor"] -- "serialize" --> Freeze["Freeze Document"]
    Freeze -- "deserialize" --> NullFE["Null Feature Extractor"]
    
    Freeze --> Magic["Magic Header (capa0000)"]
    Freeze --> Compressed["Compressed JSON Data"]
    
    Compressed --> Meta["Metadata:
    - version
    - base_address
    - sample_hashes
    - flavor (static/dynamic)"]
    
    Compressed --> Features["Features:
    - Global features
    - File features
    - Functions/Processes
    - Basic blocks/Threads
    - Instructions/Calls"]
```

The freeze format is a binary format with:
- A magic header (`capa0000`)
- zlib-compressed JSON data containing all extracted features
- Metadata about the sample and extraction process
- Complete hierarchy of features organized by scope

Sources: [capa/features/freeze/__init__.py:16-19](), [capa/features/freeze/__init__.py:635-679]()

### Feature Serialization Process

The feature freeze system follows these steps:

1. Extract features from a binary using any supported extractor
2. Serialize the features into a structured JSON format
3. Compress the JSON data and add a magic header
4. Store the result in a `.frz` file
5. Later, load this file to reconstruct the features without re-analyzing the binary

This process preserves all feature information, including addresses, feature types, and hierarchical relationships.

Sources: [capa/features/freeze/__init__.py:352-457](), [capa/features/freeze/__init__.py:563-608](), [capa/features/freeze/__init__.py:635-679]()

## Integration with Analysis Pipeline

The feature extraction system is a critical component in capa's analysis pipeline. It bridges the gap between raw binary data and the rule matching engine.

```mermaid
flowchart TB
    subgraph "capa Analysis Pipeline"
        InputFile["Input File/Report"] --> FormatDetection["Format Detection"]
        FormatDetection --> BackendSelection["Backend Selection"]
        BackendSelection --> FeatureExtraction["Feature Extraction"]
        FeatureExtraction --> RuleMatching["Rule Matching"]
        RuleMatching --> CapabilityDetection["Capability Detection"]
        CapabilityDetection --> ResultGeneration["Result Generation"]
    end
    
    subgraph "Feature Extraction Detail"
        FeatureExtraction --> FileFeatures["File Features"]
        FeatureExtraction --> CodeFeatures["Code Features (Static)"]
        FeatureExtraction --> BehaviorFeatures["Behavior Features (Dynamic)"]
        
        FileFeatures --> FM["Feature Matching"]
        CodeFeatures --> FM
        BehaviorFeatures --> FM
    end
```

Sources: [capa/main.py:710-753](), [capa/main.py:849-900]()

Feature extraction is the foundation upon which capa's capability detection is built. By providing a consistent interface across different file formats and analysis methods, it enables the rule matching engine to identify capabilities regardless of how the underlying data was obtained.

---

# Page: Static Analysis

# Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capa/features/address.py](capa/features/address.py)
- [capa/features/extractors/base_extractor.py](capa/features/extractors/base_extractor.py)
- [capa/features/extractors/common.py](capa/features/extractors/common.py)
- [capa/features/extractors/drakvuf/extractor.py](capa/features/extractors/drakvuf/extractor.py)
- [capa/features/extractors/elf.py](capa/features/extractors/elf.py)
- [capa/features/extractors/ida/extractor.py](capa/features/extractors/ida/extractor.py)
- [capa/features/extractors/ida/helpers.py](capa/features/extractors/ida/helpers.py)
- [capa/features/extractors/ida/insn.py](capa/features/extractors/ida/insn.py)
- [capa/features/extractors/null.py](capa/features/extractors/null.py)
- [capa/features/extractors/pefile.py](capa/features/extractors/pefile.py)
- [capa/features/extractors/strings.py](capa/features/extractors/strings.py)
- [capa/features/extractors/viv/basicblock.py](capa/features/extractors/viv/basicblock.py)
- [capa/features/extractors/viv/extractor.py](capa/features/extractors/viv/extractor.py)
- [capa/features/extractors/viv/function.py](capa/features/extractors/viv/function.py)
- [capa/features/extractors/viv/insn.py](capa/features/extractors/viv/insn.py)
- [capa/features/freeze/__init__.py](capa/features/freeze/__init__.py)
- [tests/test_os_detection.py](tests/test_os_detection.py)
- [tests/test_strings.py](tests/test_strings.py)

</details>



Static analysis in capa refers to the process of extracting features from binary files without executing them. These features are then matched against rules to identify capabilities within the analyzed files. For information about dynamic analysis using sandbox reports, see [Dynamic Analysis](#3.2).

## Overview

Capa's static analysis engine examines executable files by parsing their structure, disassembling code, and extracting meaningful features at various levels of abstraction: file, function, basic block, and instruction. This hierarchical approach enables capa to build a comprehensive understanding of a binary's capabilities without executing it.

```mermaid
flowchart TD
    subgraph "Static Analysis Pipeline"
        SampleFile["Sample File (PE/ELF/Shellcode)"] --> Backend["Select Backend"]
        Backend --> FileFeatures["Extract File Features"]
        Backend --> GlobalFeatures["Extract Global Features"]
        Backend --> Functions["Enumerate Functions"]
        
        Functions --> FunctionFeatures["Extract Function Features"]
        Functions --> BasicBlocks["Enumerate Basic Blocks"]
        
        BasicBlocks --> BasicBlockFeatures["Extract Basic Block Features"]
        BasicBlocks --> Instructions["Enumerate Instructions"]
        
        Instructions --> InstructionFeatures["Extract Instruction Features"]
        
        FileFeatures --> AllFeatures["All Extracted Features"]
        GlobalFeatures --> AllFeatures
        FunctionFeatures --> AllFeatures
        BasicBlockFeatures --> AllFeatures
        InstructionFeatures --> AllFeatures
    end
```

Sources: [capa/features/extractors/base_extractor.py:94-301](), [capa/features/extractors/viv/extractor.py:42-96]()

## Feature Extractor Interface

All static analysis capabilities are built on the `StaticFeatureExtractor` abstract class, which defines the interface that all backend implementations must follow. This class provides methods for navigating through the hierarchical structure of a binary and extracting features at each level.

```mermaid
classDiagram
    class StaticFeatureExtractor {
        <<abstract>>
        +get_base_address()
        +extract_global_features()
        +extract_file_features()
        +get_functions()
        +extract_function_features(f)
        +get_basic_blocks(f)
        +extract_basic_block_features(f, bb)
        +get_instructions(f, bb)
        +extract_insn_features(f, bb, insn)
        +is_library_function(addr)
        +get_function_name(addr)
    }
    
    StaticFeatureExtractor <|-- VivisectFeatureExtractor
    StaticFeatureExtractor <|-- IdaFeatureExtractor
    StaticFeatureExtractor <|-- PefileFeatureExtractor
    StaticFeatureExtractor <|-- BinExport2FeatureExtractor
    StaticFeatureExtractor <|-- DotNetFeatureExtractor
    StaticFeatureExtractor <|-- NullStaticFeatureExtractor
    
    class VivisectFeatureExtractor {
        +vw: vivisect.VivWorkspace
        +path: Path
        +buf: bytes
    }
    
    class IdaFeatureExtractor {
        +integrates with IDA Pro
    }
    
    class PefileFeatureExtractor {
        +pe: pefile.PE
        +limited to file-level features
    }
    
    class Handle {
        <<interface>>
        +address: Address
        +inner: Any
    }
    
    class FunctionHandle {
        +address: Address
        +inner: Any
        +ctx: dict
    }
    
    class BBHandle {
        +address: Address
        +inner: Any
    }
    
    class InsnHandle {
        +address: Address
        +inner: Any
    }
    
    StaticFeatureExtractor --> FunctionHandle: "returns"
    StaticFeatureExtractor --> BBHandle: "returns"
    StaticFeatureExtractor --> InsnHandle: "returns"
    
    Handle <|-- FunctionHandle
    Handle <|-- BBHandle
    Handle <|-- InsnHandle
```

Sources: [capa/features/extractors/base_extractor.py:94-301](), [capa/features/extractors/viv/extractor.py:42-96](), [capa/features/extractors/ida/extractor.py:37-90](), [capa/features/extractors/pefile.py:198-239]()

## Opaque Handles

Capa uses an opaque handle system to abstract away backend-specific implementation details. These handles provide a consistent interface for working with functions, basic blocks, and instructions across different disassembly backends.

| Handle Type | Purpose |
|-------------|---------|
| `FunctionHandle` | References a function recognized by the extractor |
| `BBHandle` | References a basic block within a function |
| `InsnHandle` | References an instruction within a basic block |

Each handle contains an `address` field (used for feature location tracking) and an `inner` field that holds backend-specific data. This abstraction allows the rest of capa to work with any supported disassembly framework without having to know its specific implementation details.

Sources: [capa/features/extractors/base_extractor.py:53-92]()

## Supported Backends

Capa supports multiple static analysis backends, each with different capabilities:

| Backend | Description | Scope |
|---------|-------------|-------|
| **Vivisect** | Python-based static analysis framework | All levels (file, function, basic block, instruction) |
| **IDA Pro** | Commercial disassembler and debugger | All levels |
| **Pefile** | Pure Python PE file parser | File level only |
| **BinExport2** | Format for exporting disassembly data | All levels |
| **DotNet** | .NET binary analysis | All levels for .NET binaries |

The backend selection is typically determined by the file format and availability. When using the capa CLI or library, the appropriate backend is automatically selected based on the input file and available tools.

Sources: [capa/features/extractors/viv/extractor.py:41-96](), [capa/features/extractors/ida/extractor.py:37-90](), [capa/features/extractors/pefile.py:198-239]()

## Feature Types

Static analysis extracts a wide variety of features at different levels of abstraction:

### Global Features
- OS information (Windows, Linux, etc.)
- Architecture (x86, x64, etc.)

### File Features
- File format (PE, ELF)
- Imports and exports
- Section names
- Strings (ASCII and UTF-16)
- Embedded PE files

### Function Features
- Function names (from symbolic information)
- Loop presence
- Incoming calls references
- Recursive call patterns

### Basic Block Features
- Tight loops (basic block loops to itself)
- Stack strings (string construction on stack)

### Instruction Features
- API calls
- Instruction mnemonics
- Number constants and offsets
- String references
- Characteristic patterns (non-zeroing XOR, PEB access, etc.)
- Cross-section flow

The extraction of these features provides the foundation for rule matching, allowing capa to identify specific capabilities in the analyzed binaries.

Sources: [capa/features/extractors/viv/insn.py:74-176](), [capa/features/extractors/viv/function.py:29-117](), [capa/features/extractors/viv/basicblock.py:30-175](), [capa/features/extractors/pefile.py:34-171]()

## Instruction-Level Feature Extraction

The most granular level of static analysis happens at the instruction level. The system identifies various features by analyzing individual assembly instructions and their operands.

```mermaid
flowchart TD
    subgraph "Instruction Feature Extraction"
        Insn["Assembly Instruction"]
        
        Insn --> API["API Call Detection"]
        Insn --> Bytes["Byte Sequence Extraction"]
        Insn --> NzXOR["Non-zeroing XOR Detection"]
        Insn --> Mnem["Mnemonic Extraction"]
        Insn --> CallPlus5["Call $+5 Detection"]
        Insn --> PEB["PEB Access Detection"]
        Insn --> CrossSection["Cross-section Flow"]
        Insn --> SegmentAccess["Segment Access (fs/gs)"]
        Insn --> CallsFrom["Function Calls From"]
        Insn --> IndirectCall["Indirect Call Detection"]
        Insn --> Operands["Operand Analysis"]
        
        Operands --> Numbers["Number Extraction"]
        Operands --> Offsets["Offset Extraction"]
        Operands --> Strings["String Extraction"]
    end
```

A series of specialized handlers analyze each instruction to extract different types of features:

| Handler | Purpose |
|---------|---------|
| `extract_insn_api_features` | Identifies calls to external API functions |
| `extract_insn_bytes_features` | Extracts referenced byte sequences |
| `extract_insn_string_features` | Finds string references in instructions |
| `extract_insn_nzxor_characteristic_features` | Detects non-zeroing XOR operations (excluding security cookies) |
| `extract_insn_mnemonic_features` | Captures assembly instruction types |
| `extract_insn_peb_access_characteristic_features` | Detects Process Environment Block access |
| `extract_insn_cross_section_cflow` | Identifies control flow across section boundaries |
| `extract_function_calls_from` | Records call relationships between functions |
| `extract_op_number_features` | Extracts numeric constants from operands |
| `extract_op_offset_features` | Identifies structure offsets in instructions |

Sources: [capa/features/extractors/viv/insn.py:74-760](), [capa/features/extractors/ida/insn.py:75-540]()

## API Call Detection

A critical aspect of static analysis is identifying API calls within the code. Capa employs sophisticated techniques to detect references to external library functions:

1. **Direct API calls**: References to import address table (IAT) entries
2. **Thunk-based calls**: Following call chains through thunk functions
3. **Imported function references**: Tracking references to imported functions
4. **Library function detection**: Identifying statically linked library functions

This multi-pronged approach allows capa to handle various compiler optimizations and code patterns, ensuring accurate detection of API usage.

```mermaid
flowchart LR
    subgraph "API Call Resolution"
        Call["Call Instruction"] --> Direct["Direct IAT Call"]
        Call --> Thunk["Call via Thunk"]
        Call --> Indirect["Indirect Call"]
        Call --> LibraryFunc["Library Function"]
        
        Thunk --> ChainedThunk["Chained Thunks"]
        ChainedThunk --> ImportedFunc["Imported Function"]
        
        Direct --> API["API Feature"]
        ImportedFunc --> API
        LibraryFunc --> API
    end
```

Sources: [capa/features/extractors/viv/insn.py:74-192](), [capa/features/extractors/ida/insn.py:75-119]()

## Basic Block Feature Extraction

At the basic block level, capa identifies patterns that span multiple instructions:

1. **Tight loops**: Basic blocks that loop back to themselves via conditional jumps
2. **Stack strings**: Sequences of instructions that build strings on the stack

```mermaid
flowchart TD
    subgraph "Basic Block Feature Extraction"
        BB["Basic Block"]
        
        BB --> TightLoop["Tight Loop Detection"]
        BB --> StackString["Stack String Detection"]
        
        TightLoop --> CheckLastInsn["Check Last Instruction"]
        CheckLastInsn --> CheckBranch["Check Branch Target"]
        CheckBranch --> LoopFeature["Loop Feature"]
        
        StackString --> FindMovs["Find MOV Instructions"]
        FindMovs --> CheckImm["Check Immediate Values"]
        CheckImm --> StringFeature["Stack String Feature"]
    end
```

The tight loop detection examines the last instruction of a basic block to identify conditional branches that target the beginning of the same block. Stack string detection analyzes patterns of immediate value assignments to stack locations that could represent string construction.

Sources: [capa/features/extractors/viv/basicblock.py:56-175](), [capa/features/extractors/ida/basicblock.py]()

## Function Feature Extraction

Function-level features provide a broader context for capability detection:

1. **Function names**: Extracted from symbol tables (particularly relevant for ELF files)
2. **Calls to**: References to the function from other parts of the code
3. **Loop detection**: Identification of loops within the function's control flow graph

```mermaid
flowchart TD
    subgraph "Function Feature Extraction"
        Func["Function"]
        
        Func --> SymTabNames["Symbol Table Names"]
        Func --> CallsTo["References to Function"]
        Func --> LoopDetection["Loop Detection"]
        
        SymTabNames --> FuncNameFeature["Function Name Feature"]
        CallsTo --> CallsToFeature["Calls To Feature"]
        LoopDetection --> BuildCFG["Build Control Flow Graph"]
        BuildCFG --> FindCycles["Find Cycles in Graph"]
        FindCycles --> LoopFeature["Loop Feature"]
    end
```

The loop detection algorithm constructs a graph of the function's control flow and identifies cycles within that graph, indicating the presence of loops.

Sources: [capa/features/extractors/viv/function.py:29-117](), [capa/features/extractors/ida/function.py]()

## File Feature Extraction

At the file level, capa extracts features that describe the entire binary:

1. **Format and architecture**: PE/ELF format and target CPU architecture
2. **OS detection**: Target operating system
3. **Imports and exports**: External function references and exported capabilities
4. **Sections**: Binary sections like .text, .data, .rsrc
5. **Strings**: ASCII and wide-character strings throughout the file
6. **Embedded PE files**: Detection of embedded executables

```mermaid
flowchart TD
    subgraph "File Feature Extraction"
        File["Binary File"]
        
        File --> Format["Format Detection (PE/ELF)"]
        File --> Arch["Architecture Detection"]
        File --> OS["OS Detection"]
        File --> Imports["Import Extraction"]
        File --> Exports["Export Extraction"]
        File --> Sections["Section Analysis"]
        File --> Strings["String Extraction"]
        File --> EmbeddedPE["Embedded PE Detection"]
        
        Format --> FormatFeature["Format Feature"]
        Arch --> ArchFeature["Architecture Feature"]
        OS --> OSFeature["OS Feature"]
        Imports --> ImportFeatures["Import Features"]
        Exports --> ExportFeatures["Export Features"]
        Sections --> SectionFeatures["Section Features"]
        Strings --> StringFeatures["String Features"]
        EmbeddedPE --> EmbeddedPEFeature["Embedded PE Feature"]
    end
```

OS detection employs multiple techniques depending on the file format:
- For PE files: Assumed to be Windows
- For ELF files: Analysis of ELF headers, notes sections, and symbol tables

Sources: [capa/features/extractors/pefile.py:34-171](), [capa/features/extractors/viv/file.py](), [capa/features/extractors/elf.py:764-1060](), [capa/features/extractors/common.py:55-149]()

## Address Handling

Capa uses a sophisticated address system to track feature locations across different file formats and analysis backends. The address types include:

| Address Type | Usage |
|--------------|-------|
| `AbsoluteVirtualAddress` | Memory addresses as loaded in the process |
| `RelativeVirtualAddress` | Addresses relative to image base |
| `FileOffsetAddress` | Offsets within the file |
| `DNTokenAddress` | .NET metadata token references |
| `NO_ADDRESS` | Used for global features without a specific location |

This flexible addressing system allows capa to precisely locate features regardless of the backend used or how the binary would be loaded in memory.

Sources: [capa/features/address.py:18-199]()

## Feature Serialization

The static feature extraction results can be serialized to a binary format called a "freeze file" for later use. This allows for:

1. Sharing extracted features without the original binary
2. Faster re-analysis by skipping the extraction phase
3. Integration with other tools via a standardized format

The freeze system converts all extracted features, addresses, and metadata into a standardized JSON format and then compresses it with zlib.

Sources: [capa/features/freeze/__init__.py:15-681]()

## Conclusion

Capa's static analysis system provides a powerful framework for extracting features from binaries across multiple levels of abstraction. By using a consistent interface through the `StaticFeatureExtractor` class and backend-agnostic handles, capa maintains flexibility while building a comprehensive understanding of binary capabilities.

The extracted features serve as the foundation for the rule matching engine, which uses them to identify specific capabilities within the analyzed file. For information about how these features are matched against rules, see [Rule Matching Engine](#2.2).

---

# Page: Dynamic Analysis

# Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capa/features/address.py](capa/features/address.py)
- [capa/features/extractors/base_extractor.py](capa/features/extractors/base_extractor.py)
- [capa/features/extractors/cape/models.py](capa/features/extractors/cape/models.py)
- [capa/features/extractors/null.py](capa/features/extractors/null.py)
- [capa/features/extractors/vmray/__init__.py](capa/features/extractors/vmray/__init__.py)
- [capa/features/extractors/vmray/call.py](capa/features/extractors/vmray/call.py)
- [capa/features/extractors/vmray/extractor.py](capa/features/extractors/vmray/extractor.py)
- [capa/features/extractors/vmray/file.py](capa/features/extractors/vmray/file.py)
- [capa/features/extractors/vmray/global_.py](capa/features/extractors/vmray/global_.py)
- [capa/features/extractors/vmray/models.py](capa/features/extractors/vmray/models.py)
- [capa/features/freeze/__init__.py](capa/features/freeze/__init__.py)
- [capa/features/freeze/features.py](capa/features/freeze/features.py)
- [scripts/import-to-ida.py](scripts/import-to-ida.py)
- [scripts/minimize_vmray_results.py](scripts/minimize_vmray_results.py)
- [tests/test_binexport_features.py](tests/test_binexport_features.py)
- [tests/test_cape_model.py](tests/test_cape_model.py)
- [tests/test_ida_features.py](tests/test_ida_features.py)
- [tests/test_vmray_features.py](tests/test_vmray_features.py)
- [tests/test_vmray_model.py](tests/test_vmray_model.py)

</details>



Dynamic analysis in capa enables the detection of malware capabilities by extracting and analyzing features from sandbox execution reports. Unlike static analysis ([Static Analysis](#3.1)), which examines code without execution, dynamic analysis focuses on runtime behaviors captured during sample execution in sandbox environments.

This approach complements static analysis by:
- Detecting behaviors that only manifest during execution
- Bypassing obfuscation techniques that hinder static analysis
- Directly observing system interactions through API calls and their parameters
- Capturing runtime-constructed strings and dynamically resolved dependencies

## Architecture Overview

The dynamic analysis system in capa follows a hierarchical structure that mirrors the execution flow of a program, organizing features around processes, threads, and API calls.

```mermaid
classDiagram
    class DynamicFeatureExtractor {
        <<abstract>>
        +extract_global_features()
        +extract_file_features()
        +get_processes()
        +extract_process_features()
        +get_threads()
        +extract_thread_features()
        +get_calls()
        +extract_call_features()
        +get_call_name()
    }
    
    class CapeExtractor {
        +from_report()
    }
    
    class DrakvufExtractor {
        +from_report()
    }
    
    class VMRayExtractor {
        +from_zipfile()
    }
    
    DynamicFeatureExtractor <|-- CapeExtractor
    DynamicFeatureExtractor <|-- DrakvufExtractor
    DynamicFeatureExtractor <|-- VMRayExtractor
```

Sources: [capa/features/extractors/base_extractor.py:362-488](capa/features/extractors/base_extractor.py:362-488), [capa/features/extractors/vmray/extractor.py:57-140](capa/features/extractors/vmray/extractor.py:57-140)

## Address Types and Handles

Dynamic analysis uses specialized address types to identify entities in the execution trace:

```mermaid
classDiagram
    class Address {
        <<abstract>>
        +__eq__()
        +__lt__()
        +__hash__()
        +__repr__()
    }
    
    class ProcessAddress {
        +pid: int
        +ppid: int
    }
    
    class ThreadAddress {
        +process: ProcessAddress
        +tid: int
    }
    
    class DynamicCallAddress {
        +thread: ThreadAddress
        +id: int
    }
    
    Address <|-- ProcessAddress
    Address <|-- ThreadAddress
    Address <|-- DynamicCallAddress
```

Each address type is paired with a corresponding handle that contains both the address and sandbox-specific data:

```mermaid
classDiagram
    class ProcessHandle {
        +address: ProcessAddress
        +inner: Any
    }
    
    class ThreadHandle {
        +address: ThreadAddress
        +inner: Any
    }
    
    class CallHandle {
        +address: DynamicCallAddress
        +inner: Any
    }
```

Sources: [capa/features/address.py:18-199](capa/features/address.py:18-199), [capa/features/extractors/base_extractor.py:320-360](capa/features/extractors/base_extractor.py:320-360)

## Feature Extraction Process

Dynamic feature extraction follows a hierarchical approach that descends from global features to specific API call features:

```mermaid
flowchart TD
    A["Sandbox Report"] --> B["DynamicFeatureExtractor"]
    B --> C["Global Features"]
    B --> D["File Features"]
    B --> E["Process Enumeration"]
    E --> F["Process Features"]
    E --> G["Thread Enumeration"]
    G --> H["Thread Features"]
    G --> I["Call Enumeration"]
    I --> J["Call Features"]
```

At each level:
1. The extractor identifies applicable entities (processes, threads, calls)
2. Features specific to each entity are extracted
3. Feature/address pairs are yielded for matching by capa rules

Sources: [capa/features/extractors/base_extractor.py:362-488](capa/features/extractors/base_extractor.py:362-488)

## Feature Types

Dynamic analysis extracts various types of features from sandbox reports:

| Feature Type | Examples | Source |
|--------------|----------|--------|
| API Names | `CreateFile`, `GetAddrInfoW` | API calls in the trace |
| String Arguments | File paths, URLs, registry keys | Parameters to API calls |
| Number Arguments | Memory sizes, flags, handles | Numeric API parameters |
| System Objects | Mutex names, registry keys | Created or accessed objects |
| Network Indicators | Domain names, IP addresses | Network communications |

Sources: [capa/features/extractors/vmray/call.py:28-65](capa/features/extractors/vmray/call.py:28-65), [capa/features/extractors/vmray/file.py:27-89](capa/features/extractors/vmray/file.py:27-89)

## Supported Sandbox Formats

Capa supports multiple sandbox formats, each with its own extractor implementation:

### CAPE

CAPE (Cuckoo Automated PE Analysis) is an open-source automated malware analysis system:
- Supports CAPE JSON report format (versions v2.2+)
- Extracts process trees with detailed thread information
- Captures API calls with arguments and return values

### DRAKVUF

DRAKVUF is a virtualization-based agentless binary analysis system:
- Uses virtual machine introspection for deep visibility
- Provides detailed syscall and API call traces
- Captures memory operations transparently

### VMRay

VMRay is a commercial malware analysis platform:
- Works with VMRay Analysis Archive ZIP files
- Extracts detailed API call traces with typed parameters
- Captures system interactions and created objects
- Provides static analysis information from the sandbox

```mermaid
flowchart LR
    subgraph "VMRay Analysis"
        A["Flog.xml\n(API Calls)"] --- B["Summary_v2.json\n(Static Analysis)"]
        B --- C["Original Sample"]
    end
    
    subgraph "Feature Extraction"
        D["VMRay Extractor"]
    end
    
    subgraph "Extracted Features"
        E["Global Features\n(OS, Arch, Format)"]
        F["File Features\n(Strings, Imports, Exports)"]
        G["Process Features"]
        H["Thread Features"]
        I["Call Features\n(API, Arguments)"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    G --> H
    H --> I
```

Sources: [capa/features/extractors/vmray/__init__.py:50-254](capa/features/extractors/vmray/__init__.py:50-254), [capa/features/extractors/cape/models.py:304-450](capa/features/extractors/cape/models.py:304-450)

## Using Dynamic Analysis

### Command Line Usage

To analyze a sandbox report with capa:

```
capa -f [format] [report_file]
```

Where `[format]` is one of:
- `cape`: For CAPE JSON reports
- `drakvuf`: For DRAKVUF logs
- `vmray`: For VMRay Analysis Archives

Example:
```
capa -f vmray analysis_archive.zip
```

### Filtering Options

You can focus analysis on specific processes using the process filter:

```
capa -f cape --pid 1234 analysis_report.json
```

This limiting is implemented through filter decorators that wrap the extractor:

```python
def ProcessFilter(extractor: DynamicFeatureExtractor, pids: set[int]) -> DynamicFeatureExtractor:
    # Creates a filtered version of the extractor that only yields 
    # processes with the specified PIDs
```

Sources: [capa/features/extractors/base_extractor.py:491-504](capa/features/extractors/base_extractor.py:491-504)

## Result Document and Freezing

Results from dynamic analysis can be serialized through the "freeze" functionality:

```mermaid
flowchart TD
    A["Sandbox Report"] --> B["DynamicFeatureExtractor"]
    B --> C["Feature Extraction"]
    C --> D["Result Document"]
    C --> E["Freeze Document"]
    E --> F["Storage/Transmission"]
    F --> G["Unfreeze"]
    G --> H["NullDynamicFeatureExtractor"]
    H --> D
```

The freeze format preserves the hierarchical structure of dynamic features:

```
Freeze
  ├── version
  ├── base_address
  ├── sample_hashes
  ├── flavor: "dynamic"
  ├── extractor
  └── features
      ├── global
      ├── file 
      └── processes
          ├── address
          ├── name
          ├── features
          └── threads
              ├── address
              ├── features
              └── calls
                  ├── address
                  ├── name
                  └── features
```

Sources: [capa/features/freeze/__init__.py:454-536](capa/features/freeze/__init__.py:454-536)

## Limitations and Considerations

Dynamic analysis in capa has some inherent limitations:

1. **Execution Coverage**: Sandbox runs may not trigger all code paths, leading to incomplete capability detection.

2. **Sandbox Evasion**: Malware may detect and behave differently in sandbox environments.

3. **Report Fidelity**: Different sandbox solutions provide varying levels of detail in their reports.

4. **Resource Requirements**: Processing large sandbox reports can be more resource-intensive than static analysis.

5. **Time Dependency**: Analyzing dynamic reports requires waiting for sandbox execution to complete.

## Example: API Call Feature Extraction

The following is a simplified example of how API call features are extracted from a VMRay report:

```python
def extract_call_features(ph: ProcessHandle, th: ThreadHandle, ch: CallHandle):
    call: FunctionCall = ch.inner
    
    # Extract API name
    yield API(call.name), ch.address
    
    # Extract parameters if available
    if call.params_in:
        for param in call.params_in.params:
            # Extract string parameters
            if param.deref and param.deref.type_ in PARAM_TYPE_STR:
                yield String(param.deref.value), ch.address
            
            # Extract numeric parameters
            elif param.type_ in PARAM_TYPE_INT and param.value:
                yield Number(hexint(param.value)), ch.address
```

Sources: [capa/features/extractors/vmray/call.py:28-65](capa/features/extractors/vmray/call.py:28-65)

This feature extraction approach allows capa to identify capabilities based on runtime behaviors, complementing its static analysis capabilities to provide a more comprehensive understanding of malware functionality.

---

# Page: Supported Backends

# Supported Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/mypy/mypy.ini](.github/mypy/mypy.ini)
- [capa/features/extractors/common.py](capa/features/extractors/common.py)
- [capa/features/extractors/ida/extractor.py](capa/features/extractors/ida/extractor.py)
- [capa/features/extractors/ida/helpers.py](capa/features/extractors/ida/helpers.py)
- [capa/features/extractors/ida/idalib.py](capa/features/extractors/ida/idalib.py)
- [capa/features/extractors/ida/insn.py](capa/features/extractors/ida/insn.py)
- [capa/features/extractors/pefile.py](capa/features/extractors/pefile.py)
- [capa/features/extractors/viv/extractor.py](capa/features/extractors/viv/extractor.py)
- [capa/features/extractors/viv/insn.py](capa/features/extractors/viv/insn.py)
- [capa/loader.py](capa/loader.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page documents the various analysis backends supported by capa and their specific capabilities. Backends in capa are feature extraction engines that process different file formats or use different analysis tools to extract features for matching against rules. Capa supports both static analysis backends for analyzing binary files directly and dynamic analysis backends for processing sandbox reports.

For information about the overall feature extraction process, see [Feature Extraction](#3).

## Backend Architecture Overview

```mermaid
flowchart TD
    subgraph "Input Types"
        Files["Binary Files"] --> BackendSelector
        Reports["Sandbox Reports"] --> BackendSelector
    end

    subgraph "Backend Selection System"
        BackendSelector["Backend Selector"]
    end

    subgraph "Static Analysis Backends"
        BackendSelector --> Vivisect["VivisectFeatureExtractor"]
        BackendSelector --> IDA["IdaFeatureExtractor"]
        BackendSelector --> Binja["BinjaFeatureExtractor"]
        BackendSelector --> Pefile["PefileFeatureExtractor"]
        BackendSelector --> DotNet["DnfileFeatureExtractor"]
        BackendSelector --> BinExport2["BinExport2FeatureExtractor"]
    end

    subgraph "Dynamic Analysis Backends"
        BackendSelector --> CAPE["CapeExtractor"]
        BackendSelector --> DRAKVUF["DrakvufExtractor"]
        BackendSelector --> VMRay["VMRayExtractor"]
    end

    subgraph "Utility Backend"
        BackendSelector --> Freeze["Freeze"]
    end

    Vivisect --> FeatureExtraction
    IDA --> FeatureExtraction
    Binja --> FeatureExtraction
    Pefile --> FeatureExtraction
    DotNet --> FeatureExtraction
    BinExport2 --> FeatureExtraction
    CAPE --> FeatureExtraction
    DRAKVUF --> FeatureExtraction
    VMRay --> FeatureExtraction
    Freeze --> FeatureExtraction

    FeatureExtraction["Feature Extraction System"] --> Features["Extracted Features"]
    Features --> RuleMatching["Rule Matching Engine"]
```

Sources: [capa/loader.py:15-678]()

## Feature Extractor Class Hierarchy

```mermaid
classDiagram
    class FeatureExtractor {
        <<abstract>>
        +extract_global_features()
        +extract_file_features()
        +get_sample_hashes()
    }
    
    class StaticFeatureExtractor {
        <<abstract>>
        +get_functions()
        +extract_function_features()
        +get_basic_blocks()
        +extract_basic_block_features()
        +get_instructions()
        +extract_insn_features()
    }
    
    class DynamicFeatureExtractor {
        <<abstract>>
        +get_processes()
        +extract_process_features()
        +get_threads()
        +extract_thread_features()
        +get_calls()
        +extract_call_features()
    }
    
    FeatureExtractor <|-- StaticFeatureExtractor
    FeatureExtractor <|-- DynamicFeatureExtractor
    
    StaticFeatureExtractor <|-- VivisectFeatureExtractor
    StaticFeatureExtractor <|-- PefileFeatureExtractor
    StaticFeatureExtractor <|-- IdaFeatureExtractor
    StaticFeatureExtractor <|-- BinjaFeatureExtractor
    StaticFeatureExtractor <|-- DnfileFeatureExtractor
    StaticFeatureExtractor <|-- BinExport2FeatureExtractor
    
    DynamicFeatureExtractor <|-- CapeExtractor
    DynamicFeatureExtractor <|-- DrakvufExtractor
    DynamicFeatureExtractor <|-- VMRayExtractor
```

Sources: [capa/features/extractors/base_extractor.py](), [capa/loader.py:15-678]()

## Static Analysis Backends

Static analysis backends examine binary files without executing them, extracting features from the file structure, code, and metadata.

### Vivisect Backend

The Vivisect backend uses the open-source Vivisect framework for binary analysis, supporting multiple file formats and architectures.

**Details:**
- **Backend ID:** `vivisect`
- **Extractor Class:** `VivisectFeatureExtractor`
- **Supported Formats:** PE, ELF, Shellcode (32-bit and 64-bit)
- **Supported Architectures:** x86, AMD64
- **Key Dependencies:** vivisect, viv-utils
- **Advantages:** No external tools required, pure Python implementation

The Vivisect backend performs comprehensive static analysis including function, basic block, and instruction-level feature extraction.

Sources: [capa/features/extractors/viv/extractor.py:1-97](), [capa/loader.py:140-311]()

### IDA Pro Backend

The IDA Pro backend leverages IDA Pro's powerful analysis capabilities through the idalib API.

**Details:**
- **Backend ID:** `ida`
- **Extractor Class:** `IdaFeatureExtractor`
- **Supported Formats:** Any format supported by IDA Pro
- **Supported Architectures:** Any architecture supported by IDA Pro
- **Key Dependencies:** IDA Pro with idalib
- **Advantages:** Leverages IDA Pro's advanced analysis capabilities

The IDA backend is accessed through the idalib module, which allows capa to interact with IDA Pro's analysis engine without running the full IDA interface.

Sources: [capa/features/extractors/ida/extractor.py:1-91](), [capa/features/extractors/ida/idalib.py:1-125](), [capa/loader.py:326-352]()

### Binary Ninja Backend

The Binary Ninja backend uses Binary Ninja's analysis engine for feature extraction.

**Details:**
- **Backend ID:** `binja`
- **Extractor Class:** `BinjaFeatureExtractor`
- **Supported Formats:** Any format supported by Binary Ninja
- **Supported Architectures:** Any architecture supported by Binary Ninja
- **Key Dependencies:** Binary Ninja API
- **Advantages:** Modern disassembly engine with good API

Sources: [capa/loader.py:250-278]()

### PE File Backend

The PE File backend is a lightweight extractor focused only on file-level features from PE files.

**Details:**
- **Backend ID:** `pefile`
- **Extractor Class:** `PefileFeatureExtractor`
- **Supported Formats:** PE only
- **Key Dependencies:** pefile library
- **Advantages:** Fast, lightweight, no disassembly
- **Limitations:** No function or code analysis; extracts only file-level features like imports, exports, and sections

The PeFile backend is useful for quick analysis of PE file metadata without performing code analysis.

Sources: [capa/features/extractors/pefile.py:1-239](), [capa/loader.py:280-283]()

### .NET Backend

The .NET backend analyzes .NET assemblies using the dnfile library.

**Details:**
- **Backend ID:** `dotnet`
- **Extractor Class:** `DnfileFeatureExtractor`
- **Supported Formats:** .NET assemblies (PE files containing .NET metadata)
- **Key Dependencies:** dncil, dnfile
- **Advantages:** Specialized for .NET analysis, extracts .NET-specific features

Sources: [capa/loader.py:242-248]()

### BinExport2 Backend

The BinExport2 backend uses Google's BinExport2 format to analyze binaries.

**Details:**
- **Backend ID:** `binexport2`
- **Extractor Class:** `BinExport2FeatureExtractor`
- **Supported Formats:** BinExport2 files (typically produced by IDA Pro or Ghidra)
- **Advantages:** Can leverage analysis from other tools
- **Limitations:** Requires pre-generated BinExport2 files

Sources: [capa/loader.py:317-324](), [capa/loader.py:358-377]()

## Dynamic Analysis Backends

Dynamic analysis backends process reports from sandbox environments that capture runtime behavior.

### CAPE Sandbox Backend

The CAPE backend extracts features from CAPE sandbox analysis reports.

**Details:**
- **Backend ID:** `cape`
- **Extractor Class:** `CapeExtractor`
- **Supported Format:** CAPE sandbox JSON reports
- **Features Extracted:** Process creation, file operations, registry operations, network activity
- **Advantages:** Captures runtime behavior not visible in static analysis

Sources: [capa/loader.py:225-229]()

### DRAKVUF Backend

The DRAKVUF backend processes reports from the DRAKVUF sandbox.

**Details:**
- **Backend ID:** `drakvuf`
- **Extractor Class:** `DrakvufExtractor`
- **Supported Format:** DRAKVUF JSONL reports
- **Features Extracted:** OS interactions, API calls, process behavior
- **Advantages:** Detailed system interaction information

Sources: [capa/loader.py:231-235]()

### VMRay Backend

The VMRay backend analyzes reports from the VMRay sandbox.

**Details:**
- **Backend ID:** `vmray`
- **Extractor Class:** `VMRayExtractor`
- **Supported Format:** VMRay analysis zipfiles
- **Advantages:** Commercial sandbox with detailed behavioral analysis

Sources: [capa/loader.py:237-240]()

## Utility Backend

### Freeze Backend

The Freeze backend is not an analysis engine but a serialization format for pre-extracted features.

**Details:**
- **Backend ID:** `freeze`
- **Purpose:** Load pre-extracted features without re-analyzing files
- **Advantages:** Fast loading, no analysis dependencies required
- **Use Case:** Share analysis results without sharing samples

Sources: [capa/loader.py:313-314]()

## Backend Selection

Capa selects an appropriate backend based on the input file format and user configuration. The `get_extractor` function in `loader.py` handles the selection process:

```mermaid
flowchart TD
    Start["Input File"] --> FormatCheck{"Check Format"}
    FormatCheck -->|"PE"| PECheck{"Check for .NET"}
    FormatCheck -->|"ELF"| ELFBackend["Select Vivisect"]
    FormatCheck -->|"Sandbox Report"| DynamicCheck{"Check Report Type"}
    PECheck -->|".NET"| DotNetBackend["Select DotNet"]
    PECheck -->|"Not .NET"| PEBackend["Select Vivisect"]
    DynamicCheck -->|"CAPE"| CAPEBackend["Select CAPE"]
    DynamicCheck -->|"DRAKVUF"| DRAKVUFBackend["Select DRAKVUF"]
    DynamicCheck -->|"VMRay"| VMRayBackend["Select VMRay"]
    
    DotNetBackend --> Extractor["Create Feature Extractor"]
    PEBackend --> Extractor
    ELFBackend --> Extractor
    CAPEBackend --> Extractor
    DRAKVUFBackend --> Extractor
    VMRayBackend --> Extractor
    
    Extractor --> Extract["Extract Features"]
```

Sources: [capa/loader.py:204-355]()

## Backend Capabilities Comparison

The following table summarizes the capabilities of each backend:

| Backend | File Formats | Analysis Level | Code Analysis | File Features | Dynamic Features | External Dependencies |
|---------|--------------|----------------|--------------|---------------|-----------------|----------------------|
| Vivisect | PE, ELF, Shellcode | Full static | Yes | Yes | No | Pure Python |
| IDA Pro | Multiple | Full static | Yes | Yes | No | IDA Pro |
| Binary Ninja | Multiple | Full static | Yes | Yes | No | Binary Ninja |
| PE File | PE only | File level only | No | Yes | No | Pure Python |
| .NET | .NET assemblies | Metadata + IL | Yes | Yes | No | Pure Python |
| BinExport2 | BinExport2 files | Full static | Yes | Limited | No | Pre-analyzed data |
| CAPE | CAPE reports | Dynamic | No | Limited | Yes | CAPE Sandbox |
| DRAKVUF | DRAKVUF reports | Dynamic | No | Limited | Yes | DRAKVUF Sandbox |
| VMRay | VMRay reports | Dynamic | No | Limited | Yes | VMRay Sandbox |
| Freeze | Pre-extracted | N/A | Pre-extracted | Pre-extracted | Pre-extracted | None |

Sources: [capa/loader.py:15-678](), [pyproject.toml:15-256]()

## Dependencies

Each backend requires specific dependencies, as defined in the project's `pyproject.toml`:

```
Core dependencies:
- pyyaml, colorama, ruamel.yaml - For configuration and output
- pefile - For PE file analysis
- pyelftools - For ELF file analysis
- dnfile, dncil - For .NET analysis
- vivisect, viv-utils - For disassembly
- protobuf - For serialization
- xmltodict - For parsing reports
```

The dependencies are defined with minimal version constraints for library use, but specific versions are pinned for development and standalone builds.

Sources: [pyproject.toml:74-108](), [requirements.txt:1-47]()

## Recommended Usage

- **For general malware analysis:** Vivisect backend (no external dependencies)
- **For detailed analysis of complex files:** IDA Pro or Binary Ninja backends
- **For quick PE metadata analysis:** PE File backend
- **For .NET malware:** .NET backend
- **For behavioral analysis:** CAPE, DRAKVUF, or VMRay backends
- **For sharing analysis results:** Freeze backend

Sources: [capa/loader.py:204-355]()

---

# Page: Analysis Pipeline

# Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [capa/helpers.py](capa/helpers.py)
- [capa/ida/plugin/README.md](capa/ida/plugin/README.md)
- [capa/main.py](capa/main.py)
- [doc/limitations.md](doc/limitations.md)

</details>



This document describes the end-to-end process that capa uses to analyze files, extract features, match rules, and generate results. For information about specific components like feature extraction see [Feature Extraction](#3) or for rule matching see [Rule System](#2).

## Overview

The capa analysis pipeline is a multi-stage process that transforms an input file (executable, shellcode, or sandbox report) into a structured report of detected capabilities. It supports both static analysis of binaries and dynamic analysis of sandbox reports.

### High-Level Pipeline Flow

```mermaid
flowchart TD
    subgraph "Input Phase"
        Input["Input File"] --> FormatDetection["Format Detection"]
        FormatDetection --> BackendSelection["Backend Selection"]
    end
    
    subgraph "Analysis Phase"
        BackendSelection --> FeatureExtraction["Feature Extraction"]
        FeatureExtraction --> RuleMatching["Rule Matching"]
        RuleMatching --> CapabilityDetection["Capability Detection"]
    end
    
    subgraph "Output Phase"
        CapabilityDetection --> ResultDocument["Result Document"]
        ResultDocument --> Rendering["Result Rendering"]
        Rendering --> OutputDisplay["Output Display"]
    end

    style Input stroke-width:2
    style OutputDisplay stroke-width:2
```

Sources: [capa/main.py:539-759](), [capa/main.py:964-1087]()

## Input Phase

The first phase involves determining what type of file has been provided and selecting the appropriate backend for analysis.

### Format Detection

capa automatically detects the format of the input file or allows the user to specify it explicitly using the `-f/--format` flag.

```mermaid
flowchart TD
    Input["Input File"] --> UserFormat{"User-specified\nformat?"}
    UserFormat -->|Yes| UseSpecified["Use specified format"]
    UserFormat -->|No| AutoDetect["Auto-detect format"]
    
    AutoDetect --> Taste["Examine file taste\n(first bytes)"]
    Taste --> Extension["Check file extension"]
    Extension --> FormatSelected["Format Selected"]
    
    subgraph "Supported Formats"
        PE["Windows PE"]
        ELF["ELF"]
        DOTNET[".NET"]
        SC32["32-bit Shellcode"]
        SC64["64-bit Shellcode"]
        CAPE["CAPE Sandbox"]
        DRAKVUF["DRAKVUF Sandbox"]
        VMRAY["VMRay Sandbox"]
        FREEZE["Frozen Features"]
        BINEXPORT["BinExport2"]
        BINJA["Binary Ninja DB"]
    end
    
    FormatSelected --> StaticDynamic{"Static or\nDynamic?"}
    StaticDynamic -->|Static| StaticF["Static Format"]
    StaticDynamic -->|Dynamic| DynamicF["Dynamic Format"]
    
    StaticF --> PE & ELF & DOTNET & SC32 & SC64 & FREEZE & BINEXPORT & BINJA
    DynamicF --> CAPE & DRAKVUF & VMRAY
```

Sources: [capa/main.py:539-565](), [capa/helpers.py:232-255]()

### Backend Selection

Based on the detected or specified format, capa selects an appropriate analysis backend:

| Format | Default Backend | Purpose |
|--------|----------------|---------|
| PE/ELF/Shellcode | Vivisect | Static analysis of traditional executables |
| .NET | .NET extractor | Specialized .NET analysis |
| CAPE | CAPE backend | Process CAPE sandbox reports |
| DRAKVUF | DRAKVUF backend | Process DRAKVUF sandbox reports |
| VMRay | VMRay backend | Process VMRay sandbox reports |
| BinExport2 | BinExport2 backend | Process Ghidra exports |
| Binary Ninja DB | Binary Ninja | Use Binary Ninja analysis |

Sources: [capa/main.py:567-601](), [capa/main.py:849-882]()

## Analysis Phase

### Feature Extraction

The feature extraction stage is responsible for mining the binary or sandbox report for interesting characteristics that can be matched against rules.

```mermaid
classDiagram
    class FeatureExtractor {
        <<abstract>>
        +extract()
    }
    
    class StaticFeatureExtractor {
        <<abstract>>
        +extract_global_features()
        +extract_file_features()
        +get_functions()
        +extract_function_features()
        +get_basic_blocks()
        +extract_basic_block_features()
        +get_instructions()
        +extract_insn_features()
    }
    
    class DynamicFeatureExtractor {
        <<abstract>>
        +extract_global_features()
        +extract_file_features()
        +get_processes()
        +extract_process_features()
        +get_threads()
        +extract_thread_features()
        +get_calls()
        +extract_call_features()
    }
    
    FeatureExtractor <|-- StaticFeatureExtractor
    FeatureExtractor <|-- DynamicFeatureExtractor
    
    StaticFeatureExtractor <|-- VivisectFeatureExtractor
    StaticFeatureExtractor <|-- PefileFeatureExtractor
    StaticFeatureExtractor <|-- IdaFeatureExtractor
    StaticFeatureExtractor <|-- BinjaFeatureExtractor
    StaticFeatureExtractor <|-- DotNetFeatureExtractor
    StaticFeatureExtractor <|-- BinExport2FeatureExtractor
    
    DynamicFeatureExtractor <|-- CapeExtractor
    DynamicFeatureExtractor <|-- DrakvufExtractor
    DynamicFeatureExtractor <|-- VMRayExtractor
```

Sources: [capa/main.py:709-757](), [capa/main.py:849-882]()

The feature extraction process depends on the analysis type:

#### Static Analysis Features
- File metadata (headers, sections, imports, exports)
- Function characteristics (loops, recursion)
- Basic block properties (conditional jumps)
- Instruction semantics (API calls, stack strings)
- Strings (plaintext, encoded)
- Numeric constants

#### Dynamic Analysis Features
- Process information (created processes, modules)
- Thread behaviors (created threads)
- API call sequences
- Network communications
- File system interactions

Sources: [capa/features/extractors/base_extractor.py]()

### Limitation Detection

Before proceeding with full analysis, capa checks for potential limitations that might affect analysis quality:

```mermaid
flowchart TD
    Extract["Extract File Features"] --> StaticLimitations{"Check Static\nLimitations"}
    
    StaticLimitations -->|Not limited| FullAnalysis["Proceed to Full Analysis"]
    StaticLimitations -->|Limited| CheckVerbose{"Verbose Mode?"}
    
    CheckVerbose -->|Yes| FullAnalysis
    CheckVerbose -->|No| ShowWarning["Show Warning & Exit"]
    
    FullAnalysis --> DynamicLimitations{"Check Dynamic\nLimitations"}
    DynamicLimitations -->|Not limited| Continue["Continue Pipeline"]
    DynamicLimitations -->|Limited| DynamicVerbose{"Verbose Mode?"}
    
    DynamicVerbose -->|Yes| Continue
    DynamicVerbose -->|No| DynamicWarning["Show Warning & Exit"]
```

Common limitations detected include:
- Packed executables
- Obfuscated code
- Missing analysis data in sandbox reports
- Unsupported runtime environments (e.g., .NET files in dynamic reports)

Sources: [capa/main.py:756-812](), [CHANGELOG.md:157-174]()

### Rule Matching

After extracting features, capa loads rules (either from default embedded rules or user-specified directories) and matches them against the extracted features.

```mermaid
flowchart TD
    Features["Extracted Features"] --> LoadRules["Load Rules"]
    LoadRules --> Cache{"Use\nCache?"}
    
    Cache -->|Yes| CacheLoad["Load from Cache"]
    Cache -->|No| ParseRules["Parse Rules"]
    
    CacheLoad --> FilterRules["Filter Rules by Tags\n(if specified)"]
    ParseRules --> FilterRules
    
    Features --> FindCapabilities["find_capabilities()"]
    FilterRules --> FindCapabilities
    
    FindCapabilities --> Evaluate["Evaluate Rules\nagainst Features"]
    Evaluate --> Matches["Rule Matches"]
```

The rule matching process uses a logical statement evaluation system to determine matches. For example, a rule statement like `and(api(CreateFile), string(/\.log$/))` would match if both the CreateFile API and a string matching ".log" are found.

Sources: [capa/main.py:653-707](), [capa/capabilities/common.py]()

### Capability Detection

The final stage of analysis is capability detection, where rule matches are converted into capabilities associated with namespaces and frameworks (like MITRE ATT&CK):

```mermaid
flowchart TD
    Matches["Rule Matches"] --> MapToCapabilities["Map to Capabilities"]
    MapToCapabilities --> OrganizeByNamespace["Organize by Namespace"]
    OrganizeByNamespace --> ATTCKMapping["Map to ATT&CK/MBC"]
    ATTCKMapping --> FinalCapabilities["Final Capabilities"]
```

Sources: [capa/capabilities/common.py]()

## Output Phase

### Result Document Generation

The Result Document is a structured representation of the analysis results, serving as an intermediate format between the analysis pipeline and various output renderers.

```mermaid
classDiagram
    class ResultDocument {
        +Metadata metadata
        +List~MatchResult~ rule_matches
    }
    
    class Metadata {
        +String sample
        +String format
        +String arch
        +String os
        +DateTime timestamp
        +String flavor
    }
    
    class MatchResult {
        +Rule rule
        +Dictionary~String, List~ matches
        +List children
    }
    
    class Rule {
        +String name
        +String namespace
        +List scopes
        +List authors
        +List att&ck
        +List mbc
    }
    
    ResultDocument "1" --> "*" MatchResult
    ResultDocument "1" --> "1" Metadata
    MatchResult "*" --> "1" Rule
```

Sources: [capa/render/result_document.py]()

### Rendering Results

The final step is rendering the Result Document into the desired output format:

```mermaid
flowchart TD
    ResultDoc["Result Document"] --> OutputType{"Output\nType?"}
    
    OutputType -->|Default| DefaultRenderer["Default Renderer"]
    OutputType -->|Verbose| VerboseRenderer["Verbose Renderer"]
    OutputType -->|VVerbose| VVerboseRenderer["Very Verbose Renderer"]
    OutputType -->|JSON| JSONRenderer["JSON Renderer"]
    
    DefaultRenderer --> Terminal["Terminal Output"]
    VerboseRenderer --> Terminal
    VVerboseRenderer --> Terminal
    JSONRenderer --> JSONFile["JSON File"]
```

Output types:
- **Default**: Clean, formatted output with capabilities and ATT&CK mappings
- **Verbose**: Adds detailed match information
- **Very Verbose**: Adds specific addresses and feature details
- **JSON**: Machine-readable format for integration with other tools

Sources: [capa/main.py:1002-1087](), [capa/render/default.py](), [capa/render/verbose.py](), [capa/render/vverbose.py](), [capa/render/json.py]()

## Integration into Tools

The analysis pipeline can be integrated into various environments:

```mermaid
flowchart TD
    Pipeline["capa Analysis Pipeline"] --> CLI["Command Line Interface"]
    Pipeline --> IDAPro["IDA Pro Plugin"]
    Pipeline --> Ghidra["Ghidra Integration"]
    Pipeline --> BinaryNinja["Binary Ninja Integration"]
    Pipeline --> Web["Web Explorer"]
    Pipeline --> API["Python API"]
```

Sources: [capa/ida/plugin/README.md](), [README.md:286-297]()

## Command-Line Pipeline Example

When invoked from the command line, the analysis pipeline follows this sequence:

1. Parse command-line arguments
2. Set up logging and environment
3. Load the input file and detect its format
4. Select appropriate backend
5. Extract features from the file
6. Load and cache rules
7. Match features against rules
8. Generate a Result Document
9. Render the results in the requested format

Sources: [capa/main.py:1090-1179]()

---

# Page: Result Document

# Result Document

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capa/render/__init__.py](capa/render/__init__.py)
- [capa/render/default.py](capa/render/default.py)
- [capa/render/json.py](capa/render/json.py)
- [capa/render/proto/__init__.py](capa/render/proto/__init__.py)
- [capa/render/proto/capa.proto](capa/render/proto/capa.proto)
- [capa/render/proto/capa_pb2.py](capa/render/proto/capa_pb2.py)
- [capa/render/proto/capa_pb2.pyi](capa/render/proto/capa_pb2.pyi)
- [capa/render/result_document.py](capa/render/result_document.py)
- [capa/render/utils.py](capa/render/utils.py)
- [capa/render/verbose.py](capa/render/verbose.py)
- [capa/render/vverbose.py](capa/render/vverbose.py)
- [tests/test_proto.py](tests/test_proto.py)

</details>



The Result Document is the standardized output format representing all detected capabilities and metadata from capa's analysis. It serves as the bridge between the analysis engine and various output formats or integrations. For information about how capabilities are detected, see [Rule Matching Engine](#2.2), and for details on how this document can be displayed, see [Output Formats](#4.2).

## Overview and Purpose

The Result Document is a structured, hierarchical representation of capabilities detected in an analyzed binary or sandbox report. It contains comprehensive metadata about the analysis and detailed information about each rule match, including the logical structure of matches and their evidence.

```mermaid
flowchart TD
    subgraph "Analysis Pipeline"
        SampleFile["Sample File"] --> FeatureExtraction["Feature Extraction"]
        RuleSet["Rule Set (YAML)"] --> RuleMatching["Rule Matching"]
        FeatureExtraction --> RuleMatching
        RuleMatching --> CapabilityDetection["Capability Detection"]
        CapabilityDetection --> ResultDocument["Result Document"]
    end

    subgraph "Consumers"
        ResultDocument --> DefaultRenderer["Default Renderer"]
        ResultDocument --> VerboseRenderer["Verbose Renderer"]
        ResultDocument --> JSONRenderer["JSON Renderer"]
        ResultDocument --> ProtobufRenderer["Protobuf Renderer"]
        ResultDocument --> IDAPlugin["IDA Pro Plugin"]
        ResultDocument --> GhidraPlugin["Ghidra Plugin"]
        ResultDocument --> BinaryNinjaPlugin["Binary Ninja Plugin"]
    end
```

Sources: [capa/render/result_document.py](), [capa/render/default.py](), [capa/render/verbose.py](), [capa/render/vverbose.py](), [capa/render/json.py](), [capa/render/proto/__init__.py]()

## Document Structure

The Result Document is implemented as a Pydantic model with two primary components:

```mermaid
classDiagram
    class ResultDocument {
        +meta: Metadata
        +rules: dict[str, RuleMatches]
        +from_capa()
        +to_capa()
        +from_file()
    }
    
    class Metadata {
        +timestamp: datetime
        +version: str
        +argv: tuple[str]
        +sample: Sample
        +flavor: Flavor
        +analysis: Analysis
    }
    
    class RuleMatches {
        +meta: RuleMetadata
        +source: str
        +matches: tuple[tuple[Address, Match]]
    }
    
    class Match {
        +success: bool
        +node: Node
        +children: tuple[Match]
        +locations: tuple[Address]
        +captures: dict[str, tuple[Address]]
    }
    
    class Node {
        <<interface>>
    }
    
    class StatementNode {
        +type: "statement"
        +statement: Statement
    }
    
    class FeatureNode {
        +type: "feature"
        +feature: Feature
    }
    
    ResultDocument "1" --> "1" Metadata
    ResultDocument "1" --> "*" RuleMatches
    RuleMatches "1" --> "*" Match
    Node <|-- StatementNode
    Node <|-- FeatureNode
    Match "1" --> "1" Node
    Match "1" --> "*" Match : children
```

Sources: [capa/render/result_document.py:703-764]()

### Metadata Section

The metadata section (`meta` field) contains comprehensive information about the analysis:

| Field | Description |
|-------|-------------|
| `timestamp` | When the analysis was performed |
| `version` | capa version used |
| `argv` | Command-line arguments used to run capa |
| `sample` | File information (md5, sha1, sha256, path) |
| `flavor` | Type of analysis (Static or Dynamic) |
| `analysis` | Detailed analysis information |

The analysis field differs based on the flavor of analysis:

#### Static Analysis

```python
class StaticAnalysis(Model):
    format: str
    arch: str
    os: str
    extractor: str
    rules: tuple[str, ...]
    base_address: frz.Address
    layout: StaticLayout
    feature_counts: StaticFeatureCounts
    library_functions: tuple[LibraryFunction, ...]
```

#### Dynamic Analysis

```python
class DynamicAnalysis(Model):
    format: str
    arch: str
    os: str
    extractor: str
    rules: tuple[str, ...]
    layout: DynamicLayout
    feature_counts: DynamicFeatureCounts
```

Sources: [capa/render/result_document.py:117-139]()

### Rules Section

The rules section (`rules` field) is a dictionary mapping rule names to match information:

```python
class RuleMatches(FrozenModel):
    meta: RuleMetadata
    source: str
    matches: tuple[tuple[frz.Address, Match], ...]
```

Each entry contains:
- `meta`: Metadata about the rule (name, namespace, authors, etc.)
- `source`: The raw rule text in YAML format
- `matches`: Tuple of locations where the rule matched and the match details

Sources: [capa/render/result_document.py:698-707]()

### Match Structure

The `Match` class represents a node in the logical tree of a rule match:

```python
class Match(FrozenModel):
    success: bool
    node: Node
    children: tuple["Match", ...]
    locations: tuple[frz.Address, ...]
    captures: dict[str, tuple[frz.Address, ...]]
```

Fields:
- `success`: Whether this node matched successfully
- `node`: The logic node or feature node (StatementNode or FeatureNode)
- `children`: Child matches (for compound statements)
- `locations`: Where the feature matched (empty for logic nodes)
- `captures`: Values captured from regex or substring matches

Sources: [capa/render/result_document.py:314-330]()

### Node Types

There are two types of nodes:

1. **Statement Nodes** - Represent logical operations (AND, OR, NOT, etc.)
   ```python
   class StatementNode(FrozenModel):
       type: Literal["statement"] = "statement"
       statement: Statement
   ```

2. **Feature Nodes** - Represent specific features to match
   ```python
   class FeatureNode(FrozenModel):
       type: Literal["feature"] = "feature"
       feature: frz.Feature
   ```

Sources: [capa/render/result_document.py:210-253]()

## Match Tree Structure

The match tree within the Result Document mirrors the logical structure of the rule it represents:

```mermaid
flowchart TD
    Root["Rule Match: create process"] --> And["and:"]
    And --> ApiCall1["api: CreateProcessW @ 0x401000"]
    And --> ApiCall2["api: CreateProcessA @ 0x402000"]
    And --> Or["or:"]
    Or --> String1["string: 'cmd.exe' @ 0x403000"]
    Or --> String2["string: 'powershell.exe' @ 0x404000"]
```

This hierarchical structure allows renderers to show not just that a capability was detected, but also the exact logic and evidence that led to that detection.

Sources: [capa/render/vverbose.py:295-332]()

## Creating a Result Document

The Result Document is typically created using the `from_capa` class method:

```python
@classmethod
def from_capa(cls, meta: Metadata, rules: RuleSet, capabilities: MatchResults) -> "ResultDocument":
    rule_matches: dict[str, RuleMatches] = {}
    for rule_name, matches in capabilities.items():
        rule = rules[rule_name]
        
        if rule.meta.get("capa/subscope-rule"):
            continue
            
        rule_matches[rule_name] = RuleMatches(
            meta=RuleMetadata.from_capa(rule),
            source=rule.definition,
            matches=tuple(
                (frz.Address.from_capa(addr), Match.from_capa(rules, capabilities, match))
                for addr, match in matches
            ),
        )
            
    return ResultDocument(meta=meta, rules=rule_matches)
```

This method transforms raw match results into a structured document by:
1. Creating RuleMetadata from each rule
2. Converting raw matches to Match objects
3. Building the hierarchical structure of matches

Sources: [capa/render/result_document.py:714-731]()

## Using the Result Document

The Result Document is versatile and can be used in various ways:

### Rendering in Different Formats

```mermaid
flowchart LR
    ResultDoc["ResultDocument"] --> DefaultRenderer["DefaultRenderer<br>(Summary view)"]
    ResultDoc --> VerboseRenderer["VerboseRenderer<br>(Detailed view)"]
    ResultDoc --> VVerboseRenderer["VVerboseRenderer<br>(Complete details)"]
    ResultDoc --> JSONRenderer["JSONRenderer<br>(Machine-readable)"]
    ResultDoc --> ProtobufRenderer["ProtobufRenderer<br>(Binary format)"]
```

Each renderer processes the document differently:

| Renderer | Purpose | Implementation |
|----------|---------|----------------|
| Default | Concise summary with capabilities grouped by namespaces | `render/default.py` |
| Verbose | Detailed output with match locations | `render/verbose.py` |
| Very Verbose | Complete details including match logic trees | `render/vverbose.py` |
| JSON | Machine-readable format | `render/json.py` |
| Protobuf | Binary serialization format | `render/proto/__init__.py` |

Sources: [capa/render/default.py:328-343](), [capa/render/verbose.py:384-397](), [capa/render/vverbose.py:527-540](), [capa/render/json.py:20-21](), [capa/render/proto/__init__.py:577-579]()

### IDE Plugin Integration

The Result Document is used by IDE plugins to display analysis results in an interactive manner:

```mermaid
flowchart LR
    ResultDoc["ResultDocument"] --> IDEIntegrations["IDE Integrations"]
    IDEIntegrations --> IDAPlugin["IDA Pro Plugin"]
    IDEIntegrations --> GhidraPlugin["Ghidra Plugin"]
    IDEIntegrations --> BinaryNinjaPlugin["Binary Ninja Plugin"]
    
    IDAPlugin --> CapaExplorer["CapaExplorerForm<br>(Interactive UI)"]
```

IDE plugins navigate the document's hierarchical structure to display results at different levels of detail and provide interactive exploration of matches.

Sources: [capa/render/result_document.py:731-764]()

### Serialization

The Result Document supports serialization to and from different formats:

#### JSON Serialization

```python
def render(meta, rules: RuleSet, capabilities: MatchResults) -> str:
    return rd.ResultDocument.from_capa(meta, rules, capabilities).model_dump_json(exclude_none=True)
```

Sources: [capa/render/json.py:20-21]()

#### Protocol Buffers Serialization

Protocol Buffers provide a language-neutral, platform-neutral, extensible mechanism for serializing structured data.

```python
def doc_to_pb2(doc: rd.ResultDocument) -> capa_pb2.ResultDocument:
    rule_matches: dict[str, capa_pb2.RuleMatches] = {}
    for rule_name, matches in doc.rules.items():
        m = capa_pb2.RuleMatches(
            meta=rule_metadata_to_pb2(matches.meta),
            source=matches.source,
            matches=[
                capa_pb2.Pair_Address_Match(address=addr_to_pb2(addr), match=match_to_pb2(match))
                for addr, match in matches.matches
            ],
        )
        rule_matches[rule_name] = m

    r = capa_pb2.ResultDocument(meta=metadata_to_pb2(doc.meta), rules=rule_matches)
    return r
```

Sources: [capa/render/proto/__init__.py:564-579]()

## Advanced Topics

### Round-Trip Conversion

The Result Document supports round-trip conversion between:
- capa internal data structures and Result Document
- Result Document and Protocol Buffers

This enables integration with other tools and persistence of analysis results:

```python
def to_capa(self) -> tuple[Metadata, "Capabilities"]:
    from capa.capabilities.common import Capabilities

    matches: dict[str, list[tuple[capa.features.address.Address, capa.features.common.Result]]] = (
        collections.defaultdict(list)
    )

    # Convert from ResultDocument back to capa internal types
    rules_by_name = {
        rule_name: capa.rules.Rule.from_yaml(rule_match.source) for rule_name, rule_match in self.rules.items()
    }

    for rule_name, rule_match in self.rules.items():
        for addr, match in rule_match.matches:
            result: capa.engine.Result = match.to_capa(rules_by_name)
            matches[rule_name].append((addr.to_capa(), result))

    # Create Capabilities object
    if isinstance(self.meta.analysis, StaticAnalysis):
        capabilities = Capabilities(
            matches, self.meta.analysis.feature_counts, self.meta.analysis.library_functions
        )
    elif isinstance(self.meta.analysis, DynamicAnalysis):
        capabilities = Capabilities(matches, self.meta.analysis.feature_counts)

    return self.meta, capabilities
```

Sources: [capa/render/result_document.py:732-758](), [tests/test_proto.py:376-400]()

### Static vs. Dynamic Analysis Support

The Result Document supports both static and dynamic analysis through the `flavor` field in the metadata:

```python
class Flavor(str, Enum):
    STATIC = "static"
    DYNAMIC = "dynamic"
```

The `analysis` field contains flavor-specific information:
- For static analysis: functions, basic blocks, instructions
- For dynamic analysis: processes, threads, API calls

Sources: [capa/render/result_document.py:142-145](), [capa/render/result_document.py:156-163]()

## Summary

The Result Document is a flexible, structured representation of capa analysis results that:

1. Provides a standardized output format for capa's analysis
2. Serves as an intermediate representation for various renderers
3. Supports both static and dynamic analysis results
4. Enables integration with IDE plugins and other tools
5. Facilitates serialization for storage and interoperability

Its hierarchical structure preserves the logical flow of rule matching and provides detailed evidence for detected capabilities, making it the central piece of capa's analysis pipeline output.

Sources: [capa/render/result_document.py](), [capa/render/default.py](), [capa/render/verbose.py](), [capa/render/vverbose.py](), [capa/render/json.py](), [capa/render/proto/__init__.py]()

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capa/helpers.py](capa/helpers.py)
- [capa/main.py](capa/main.py)
- [capa/render/__init__.py](capa/render/__init__.py)
- [capa/render/default.py](capa/render/default.py)
- [capa/render/json.py](capa/render/json.py)
- [capa/render/proto/__init__.py](capa/render/proto/__init__.py)
- [capa/render/proto/capa.proto](capa/render/proto/capa.proto)
- [capa/render/proto/capa_pb2.py](capa/render/proto/capa_pb2.py)
- [capa/render/proto/capa_pb2.pyi](capa/render/proto/capa_pb2.pyi)
- [capa/render/result_document.py](capa/render/result_document.py)
- [capa/render/utils.py](capa/render/utils.py)
- [capa/render/verbose.py](capa/render/verbose.py)
- [capa/render/vverbose.py](capa/render/vverbose.py)
- [tests/test_proto.py](tests/test_proto.py)

</details>



This page documents the different output formats available in capa and how they represent the analysis results. Capa supports multiple output formats to accommodate both human readers and automated tools, ranging from concise human-readable outputs to detailed machine-parsable formats.

## Available Output Formats

Capa offers five different output formats:

| Format | Description | Intended Use | CLI Option |
|--------|-------------|--------------|-----------|
| Default | Concise, human-readable summary | Quick analysis overview | (default) |
| Verbose | More detailed human-readable format | Detailed analysis with match locations | `-v`, `--verbose` |
| Very Verbose | Comprehensive human-readable format | Complete rule match details | `-vv`, `--vverbose` |
| JSON | Machine-readable JSON representation | Integration with other tools | `-j`, `--json` |
| Protobuf | Binary protocol buffer representation | Efficient machine processing | (programmatic access) |

Sources: [capa/main.py:1006-1016]()

## Output Format Selection Flow

The output format is selected through command-line arguments and processed in the main routine:

```mermaid
flowchart TD
    Start["Start analysis"] --> CompletedAnalysis["Analysis completed"]
    CompletedAnalysis --> JsonCheck{"--json flag?"}
    JsonCheck -- "Yes" --> JsonOutput["Render JSON output"]
    JsonCheck -- "No" --> VVerboseCheck{"--vverbose flag?"}
    VVerboseCheck -- "Yes" --> VVerboseOutput["Render very verbose output"]
    VVerboseCheck -- "No" --> VerboseCheck{"--verbose flag?"}
    VerboseCheck -- "Yes" --> VerboseOutput["Render verbose output"]
    VerboseCheck -- "No" --> DefaultOutput["Render default output"]
    
    JsonOutput --> OutputToConsole["Output to console"]
    VVerboseOutput --> OutputToConsole
    VerboseOutput --> OutputToConsole
    DefaultOutput --> OutputToConsole
```

Sources: [capa/main.py:1006-1016](), [capa/main.py:974-992]()

## Result Document Structure

All output formats are generated from the same underlying data structure - the `ResultDocument` class, which standardizes how capability matches are represented regardless of the final rendering:

```mermaid
classDiagram
    class ResultDocument {
        meta: Metadata
        rules: dict[str, RuleMatches]
        from_capa(): ResultDocument
        from_file(): ResultDocument
        model_dump_json(): str
    }
    
    class Metadata {
        timestamp: datetime
        version: str
        argv: list[str]
        sample: Sample
        flavor: Flavor
        analysis: Analysis
    }
    
    class Sample {
        md5: str
        sha1: str
        sha256: str
        path: str
    }
    
    class RuleMatches {
        meta: RuleMetadata
        source: str
        matches: list[(Address, Match)]
    }
    
    class Match {
        success: bool
        node: Node
        children: list[Match]
        locations: list[Address]
        captures: dict[str, list[Address]]
    }
    
    class Node {
        <<Union>>
        StatementNode
        FeatureNode
    }
    
    ResultDocument "1" --> "1" Metadata: contains
    Metadata "1" --> "1" Sample: contains
    ResultDocument "1" --> "*" RuleMatches: contains
    RuleMatches "1" --> "*" Match: references
    Match "1" --> "1" Node: contains
    Match "1" --> "*" Match: children
```

Sources: [capa/render/result_document.py:709-714](), [capa/render/result_document.py:147-164](), [capa/render/result_document.py:46-51](), [capa/render/result_document.py:702-707](), [capa/render/result_document.py:314-329]()

## Output Format Details

### Default Format

The default output is a concise summary showing the sample metadata and the detected capabilities organized by namespaces. It's designed for quick analysis review.

```
md5                  84882c9d43e23d63b82004fae74ebb61
sha1                 c6fb3b50d946bec6f391aefa4e54478cf8607211
sha256               5eced7367ed63354b4ed5c556e2363514293f614c2c2eb187273381b2ef5f0f9
analysis             static
os                   windows
format               pe
arch                 amd64
path                 /tmp/suspicious.dll_

ATT&CK Tactic          ATT&CK Technique                                                     
----------------------------------------------------------------------------------------
DEFENSE EVASION        Obfuscated Files or Information [T1027]                              
DISCOVERY              Query Registry [T1012]                                               
                       System Information Discovery [T1082]                                 

CAPABILITY                                            NAMESPACE                                       
-----------------------------------------------------------------------------------------------------------------------
check for OutputDebugString error                    anti-analysis/anti-debugging/debugger-detection
read and send data from client to server             c2/file-transfer                               
```

Sources: [capa/render/default.py:328-338](), [capa/render/default.py:68-87](), [capa/render/default.py:135-161]()

### Verbose Format

The verbose format extends the default output by providing additional details for each capability, including namespace, description, scope, and specific match locations.

```
md5                  84882c9d43e23d63b82004fae74ebb61
sha1                 c6fb3b50d946bec6f391aefa4e54478cf8607211
sha256               5eced7367ed63354b4ed5c556e2363514293f614c2c2eb187273381b2ef5f0f9
path                 /tmp/suspicious.dll_
timestamp            2020-07-03T10:17:05.796933
capa version         0.0.0
os                   windows
format               pe
arch                 amd64
analysis             static
extractor            VivisectFeatureExtractor
base address         0x10000000
rules                (embedded rules)
function count       42
total feature count  1918

check for OutputDebugString error (2 matches)
namespace    anti-analysis/anti-debugging/debugger-detection
description  detect debugger by checking OutputDebugString error
scope        function
matches      0x10004706
             0x10004800
```

Sources: [capa/render/verbose.py:384-397](), [capa/render/verbose.py:186-236](), [capa/render/verbose.py:297-382]()

### Very Verbose Format

The very verbose format provides the most comprehensive output, showing the complete match tree for each rule, including all matched features and their locations.

```
md5                  84882c9d43e23d63b82004fae74ebb61
sha1                 c6fb3b50d946bec6f391aefa4e54478cf8607211
sha256               5eced7367ed63354b4ed5c556e2363514293f614c2c2eb187273381b2ef5f0f9
path                 /tmp/suspicious.dll_
timestamp            2020-07-03T10:17:05.796933
capa version         0.0.0
os                   windows
format               pe
arch                 amd64
analysis             static
extractor            VivisectFeatureExtractor
base address         0x10000000
rules                (embedded rules)
function count       42
total feature count  1918

check for OutputDebugString error
namespace  anti-analysis/anti-debugging/debugger-detection
author     michael.hunhoff@mandiant.com
scope      function
mbc        Anti-Behavioral Analysis::Detect Debugger::OutputDebugString
function @ 0x10004706
  and:
    api: kernel32.SetLastError @ 0x100047C2
    api: kernel32.GetLastError @ 0x10004A87
    api: kernel32.OutputDebugString @ 0x10004767, 0x10004787, 0x10004816, 0x10004895
```

Sources: [capa/render/vverbose.py:527-536](), [capa/render/vverbose.py:365-525](), [capa/render/vverbose.py:193-276](), [capa/render/vverbose.py:277-333]()

### JSON Format

The JSON format provides a machine-readable representation of the analysis results, suitable for parsing by other tools or for archiving results.

```json
{
  "meta": {
    "timestamp": "2020-07-03T10:17:05.796933",
    "version": "0.0.0",
    "sample": {
      "md5": "84882c9d43e23d63b82004fae74ebb61",
      "sha1": "c6fb3b50d946bec6f391aefa4e54478cf8607211",
      "sha256": "5eced7367ed63354b4ed5c556e2363514293f614c2c2eb187273381b2ef5f0f9",
      "path": "/tmp/suspicious.dll_"
    },
    "flavor": "static",
    "analysis": {
      "format": "pe",
      "arch": "amd64",
      "os": "windows",
      "extractor": "VivisectFeatureExtractor",
      "rules": ["(embedded rules)"],
      "base_address": {"type": "absolute", "value": 268435456}
    }
  },
  "rules": {
    "check for OutputDebugString error": {
      "meta": {
        "name": "check for OutputDebugString error",
        "namespace": "anti-analysis/anti-debugging/debugger-detection",
        "authors": ["michael.hunhoff@mandiant.com"],
        "scopes": {"static": "function"}
      },
      "matches": [...]
    }
  }
}
```

Sources: [capa/render/json.py:20-21](), [capa/render/result_document.py:709-714]()

### Protobuf Format

The protobuf format is a binary representation of the same information, following the Protocol Buffers schema defined in the project. It's optimized for size and parsing efficiency.

```mermaid
flowchart TD
    ResultDocument["ResultDocument"]-->|"converted by"|ProtoConversion["doc_to_pb2() function"]
    ProtoConversion-->|"outputs"|ProtobufResultDocument["Protobuf Message"]
    ProtobufResultDocument-->|"serialized to"|BinaryProtobuf["Binary Protobuf Data"]
    
    subgraph "ResultDocument Fields"
        ResultMeta["meta: Metadata"]
        ResultRules["rules: dict[str, RuleMatches]"]
    end
    
    subgraph "Protobuf Message Fields"
        ProtoMeta["meta: Metadata"]
        ProtoRules["rules: map<string, RuleMatches>"]
    end
    
    ResultDocument-->ResultMeta
    ResultDocument-->ResultRules
    ProtobufResultDocument-->ProtoMeta
    ProtobufResultDocument-->ProtoRules
```

Sources: [capa/render/proto/__init__.py:15-32](), [capa/render/proto/capa.proto:335-338]()

## Output Format Comparison

The following diagram illustrates how the same capability information is presented differently across the four main output formats:

```mermaid
graph TD
    ResultDoc["ResultDocument"]
    
    DefaultOut["Default Output Format
    ---------------
    CAPABILITY: check for OutputDebugString error
    NAMESPACE: anti-analysis/anti-debugging/debugger-detection"]
    
    VerboseOut["Verbose Output Format
    ---------------
    check for OutputDebugString error
    namespace: anti-analysis/anti-debugging/debugger-detection
    description: detect debugger by checking OutputDebugString error
    scope: function
    matches: 0x10004706"]
    
    VVerboseOut["Very Verbose Output Format
    ---------------
    check for OutputDebugString error
    namespace: anti-analysis/anti-debugging/debugger-detection
    author: michael.hunhoff@mandiant.com
    scope: function
    function @ 0x10004706
      and:
        api: kernel32.SetLastError @ 0x100047C2
        api: kernel32.GetLastError @ 0x10004A87
        ..."]
    
    JsonOut["JSON Output Format
    ---------------
    {
      \"rules\": {
        \"check for OutputDebugString error\": {
          \"meta\": { ... },
          \"matches\": [ ... ]
        }
      }
    }"]
    
    ResultDoc --> DefaultRender["render_default()"]
    ResultDoc --> VerboseRender["render_verbose()"]
    ResultDoc --> VVerboseRender["render_vverbose()"]
    ResultDoc --> JsonRender["model_dump_json()"]
    
    DefaultRender --> DefaultOut
    VerboseRender --> VerboseOut
    VVerboseRender --> VVerboseOut
    JsonRender --> JsonOut
```

Sources: [capa/main.py:1006-1016](), [capa/render/default.py:328-338](), [capa/render/verbose.py:384-397](), [capa/render/vverbose.py:527-536](), [capa/render/json.py:20-21]()

## Render Pipeline Architecture

The rendering system in capa follows a pipeline architecture where the `ResultDocument` is transformed into different output formats:

```mermaid
graph TD
    Capabilities["Capabilities"]-->ResultDoc["ResultDocument.from_capa()"]
    ResultDoc-->FormatSelector{"Format Selection"}
    
    FormatSelector-->DefaultRenderer["DefaultRenderer"]
    FormatSelector-->VerboseRenderer["VerboseRenderer"]
    FormatSelector-->VVerboseRenderer["VVerboseRenderer"]
    FormatSelector-->JsonRenderer["JsonRenderer"]
    FormatSelector-->ProtoRenderer["ProtobufRenderer"]
    
    DefaultRenderer-->DefaultOutput["Default Output"]
    VerboseRenderer-->VerboseOutput["Verbose Output"]
    VVerboseRenderer-->VVerboseOutput["Very Verbose Output"]
    JsonRenderer-->JsonOutput["JSON Output"]
    ProtoRenderer-->ProtoOutput["Protobuf Output"]
    
    subgraph "capa.render.result_document"
        ResultDoc
    end
    
    subgraph "capa.render.default"
        DefaultRenderer
    end
    
    subgraph "capa.render.verbose"
        VerboseRenderer
    end
    
    subgraph "capa.render.vverbose"
        VVerboseRenderer
    end
    
    subgraph "capa.render.json"
        JsonRenderer
    end
    
    subgraph "capa.render.proto"
        ProtoRenderer
    end
```

Sources: [capa/main.py:1006-1016](), [capa/render/json.py:20-21](), [capa/render/default.py:328-338](), [capa/render/verbose.py:384-397](), [capa/render/vverbose.py:527-536]()

## Command Line Usage

To use different output formats via the command line:

| Format | Command |
|--------|---------|
| Default | `capa suspicious.exe` |
| Verbose | `capa -v suspicious.exe` |
| Very Verbose | `capa -vv suspicious.exe` |
| JSON | `capa -j suspicious.exe` |

Sources: [capa/main.py:974-992]()

## Programmatic Access

For programmatic access to different formats:

```python
# Default format
output = capa.render.default.render(meta, rules, capabilities)

# Verbose format
output = capa.render.verbose.render(meta, rules, capabilities)

# Very verbose format
output = capa.render.vverbose.render(meta, rules, capabilities)

# JSON format
output = capa.render.json.render(meta, rules, capabilities)

# Protobuf format
result_doc = rd.ResultDocument.from_capa(meta, rules, capabilities)
proto_doc = capa.render.proto.doc_to_pb2(result_doc)
```

Sources: [capa/render/default.py:341-343](), [capa/render/verbose.py:396-397](), [capa/render/vverbose.py:539-540](), [capa/render/json.py:20-21](), [capa/render/proto/__init__.py:15-32]()

---

# Page: IDE Integrations

# IDE Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capa/ida/plugin/cache.py](capa/ida/plugin/cache.py)
- [capa/ida/plugin/form.py](capa/ida/plugin/form.py)
- [capa/ida/plugin/hooks.py](capa/ida/plugin/hooks.py)
- [capa/ida/plugin/item.py](capa/ida/plugin/item.py)
- [capa/ida/plugin/model.py](capa/ida/plugin/model.py)
- [capa/ida/plugin/proxy.py](capa/ida/plugin/proxy.py)
- [capa/ida/plugin/view.py](capa/ida/plugin/view.py)

</details>



This document provides an overview of the available IDE integrations for capa. These integrations enable analysts to use capa's capability detection directly within popular reverse engineering environments, enhancing the analysis workflow by combining capa's rule-based detection with the powerful feature sets of modern disassemblers.

## Overview

Capa offers integration with several popular reverse engineering platforms:

- IDA Pro (most feature-rich integration)
- Binary Ninja
- Ghidra

These integrations allow analysts to:
- Run capa analyses directly within their preferred IDE
- Navigate between detected capabilities and the corresponding code in the disassembly view
- Visualize matches in context of the binary
- Generate new capa rules based on selected functions or features (IDA Pro)

```mermaid
flowchart TD
    subgraph "IDE Integrations"
        idap["IDA Pro Plugin"]
        bnp["Binary Ninja Plugin"]
        ghp["Ghidra Plugin"]
    end
    
    subgraph "Core capa"
        engine["capa Engine"]
        rules["Rule System"]
        features["Feature Extraction"]
    end
    
    engine --- idap
    engine --- bnp
    engine --- ghp
    
    rules --- idap
    rules --- bnp
    rules --- ghp
    
    features --- idap
    features --- bnp
    features --- ghp
```

Sources: [capa/ida/plugin/form.py:183-1597](), [capa/ida/plugin/model.py:50-723]()

## Architecture Overview

IDE integrations follow a common pattern while adapting to each IDE's plugin interface:

```mermaid
classDiagram
    class FeatureExtractor {
        <<interface>>
        extract_features()
    }
    
    class ResultDocument {
        meta
        rules
        matches
    }
    
    class PluginInterface {
        <<interface>>
        analyze()
        display_results()
        navigate_to_match()
    }
    
    class IDESpecificAPI {
        <<interface>>
        get_functions()
        get_basic_blocks()
        get_instructions()
    }
    
    PluginInterface --> FeatureExtractor: uses
    PluginInterface --> ResultDocument: displays
    FeatureExtractor --> IDESpecificAPI: adapts to
```

The key components in each integration are:

1. **Feature Extractor**: Adapts to the IDE's API to extract features from the binary
2. **UI Components**: Custom interfaces for displaying and navigating results
3. **Plugin Entry Point**: Hooks into the IDE's plugin system
4. **Result Renderer**: Displays capa results in the IDE's interface

Sources: [capa/ida/plugin/form.py:183-1597](), [capa/ida/plugin/extractor.py](), [capa/ida/plugin/model.py:50-723]()

## IDA Pro Plugin

The IDA Pro plugin is the most mature integration, providing extensive capabilities for analysis and rule generation.

### Plugin Components

```mermaid
classDiagram
    class CapaExplorerForm {
        +OnCreate()
        +analyze_program()
        +load_capa_rules()
        +load_view_tabs()
        +render_capa_doc_statement_node()
    }
    
    class CapaExplorerDataModel {
        +reset()
        +clear()
        +render_capa_doc()
        +render_capa_doc_by_function()
        +render_capa_doc_by_program()
    }
    
    class CapaExplorerFeatureExtractor {
        +extract_global_features()
        +extract_file_features()
        +extract_function_features()
        +extract_basic_block_features()
        +extract_insn_features()
    }
    
    class CapaExplorerQtreeView {
        +reset_ui()
        +display_results()
        +navigate_to_match()
    }
    
    class CapaExplorerRulegenEditor {
        +update_preview()
        +load_features_from_yaml()
        +get_features()
    }
    
    class CapaExplorerRulegenPreview {
        +load_preview_meta()
        +reset_view()
    }
    
    class CapaExplorerRulegenFeatures {
        +filter_items_by_ea()
        +update_items()
    }
    
    class CapaExplorerIdaHooks {
        +hook()
        +unhook()
        +screen_ea_changed()
    }
    
    CapaExplorerForm --> CapaExplorerDataModel
    CapaExplorerForm --> CapaExplorerFeatureExtractor
    CapaExplorerForm --> CapaExplorerQtreeView
    CapaExplorerForm --> CapaExplorerRulegenEditor
    CapaExplorerForm --> CapaExplorerRulegenPreview
    CapaExplorerForm --> CapaExplorerRulegenFeatures
    CapaExplorerForm --> CapaExplorerIdaHooks
```

Sources: [capa/ida/plugin/form.py:183-234](), [capa/ida/plugin/model.py:50-60](), [capa/ida/plugin/view.py:178-811]()

### User Interface

The IDA Pro plugin provides a dual-tabbed interface:

```mermaid
flowchart TD
    subgraph "capa Explorer"
        tab["Tab Widget"]
        tab --> analysis["Program Analysis Tab"]
        tab --> rulegen["Rule Generator Tab"]
        
        analysis --> tree["Results Tree View"]
        analysis --> search["Search Bar"]
        analysis --> limit["Limit Results by Function"]
        analysis --> show["Show Results by Function"]
        
        rulegen --> features["Features List"]
        rulegen --> editor["Rule Editor"]
        rulegen --> preview["Rule Preview"]
        rulegen --> limit2["Limit Features by EA"]
        
        buttons["Button Controls"]
        buttons --> analyze["Analyze"]
        buttons --> reset["Reset"]
        buttons --> settings["Settings"]
        buttons --> save["Save"]
        
        status["Status Label"]
    end
```

Sources: [capa/ida/plugin/form.py:306-403](), [capa/ida/plugin/form.py:404-485]()

#### Program Analysis Tab

The Program Analysis tab displays capa rule matches in a hierarchical tree view. Users can:

- View capability detections organized by rule or by function
- Search for specific rule matches
- Limit results to the current function
- Navigate to the relevant code in the disassembly view
- Double-click matches to jump to their location in IDA

#### Rule Generator Tab

The Rule Generator tab allows users to create new capa rules based on selected functions. Users can:

- Select features from the current function
- Edit the rule structure
- Preview the generated YAML rule
- Save the rule for future use

Sources: [capa/ida/plugin/form.py:404-485](), [capa/ida/plugin/view.py:178-215](), [capa/ida/plugin/view.py:314-683]()

### Data Model

The data model is based on a hierarchical tree structure:

```mermaid
classDiagram
    class CapaExplorerDataModel {
        +COLUMN_INDEX_RULE_INFORMATION
        +COLUMN_INDEX_VIRTUAL_ADDRESS
        +COLUMN_INDEX_DETAILS
        +render_capa_doc()
        +render_capa_doc_match()
    }
    
    class CapaExplorerDataItem {
        +data()
        +parent()
        +child()
        +childCount()
        +isChecked()
    }
    
    class CapaExplorerRuleItem {
        +source
    }
    
    class CapaExplorerFunctionItem {
        +location
    }
    
    class CapaExplorerFeatureItem {
        +display
    }
    
    CapaExplorerDataItem <|-- CapaExplorerRuleItem
    CapaExplorerDataItem <|-- CapaExplorerFunctionItem
    CapaExplorerDataItem <|-- CapaExplorerFeatureItem
    CapaExplorerDataModel --> CapaExplorerDataItem
```

The model supports filtering and searching through proxy models:

- `CapaExplorerRangeProxyModel`: Filters results by address range
- `CapaExplorerSearchProxyModel`: Filters results by search term

Sources: [capa/ida/plugin/model.py:50-723](), [capa/ida/plugin/item.py:43-389](), [capa/ida/plugin/proxy.py:21-233]()

### Analysis Workflow

The typical workflow for using the IDA Pro plugin is:

1. Load a binary in IDA Pro
2. Launch the capa explorer plugin
3. Configure rule directory in settings (first-time use)
4. Click "Analyze" to run capa against the binary
5. Navigate through detected capabilities in the tree view
6. Optionally create new rules using the Rule Generator tab

Sources: [capa/ida/plugin/form.py:672-882](), [capa/ida/plugin/form.py:894-920]()

### Feature Extraction

The IDA Pro plugin extracts features using IDA's API through the `CapaExplorerFeatureExtractor` class. It extracts:

- Global features (file properties, etc.)
- File features
- Function features
- Basic block features
- Instruction features

The extracted features are then matched against capa rules to identify capabilities.

Sources: [capa/ida/plugin/form.py:739-744](), [capa/ida/plugin/form.py:775-788]()

### Rule Generation

The Rule Generator feature enables analysts to create new capa rules based on features extracted from a selected function:

```mermaid
flowchart TD
    select["Select Function"] --> extract["Extract Features"]
    extract --> display["Display Features in UI"]
    display --> select_features["Select Relevant Features"]
    select_features --> edit["Edit Rule Metadata"]
    edit --> preview["Preview YAML Rule"]
    preview --> save["Save Rule to File"]
```

Sources: [capa/ida/plugin/view.py:178-808](), [capa/ida/plugin/view.py:810-1056](), [capa/ida/plugin/form.py:404-485]()

### Caching

The plugin implements caching mechanisms to improve performance:

- `CapaRuleGenFeatureCache`: Caches extracted features for rule generation
- IDB caching: Stores analysis results in the IDA database for quick retrieval

Sources: [capa/ida/plugin/cache.py:30-236](), [capa/ida/plugin/form.py:690-726]()

## Binary Ninja Integration

The Binary Ninja integration provides capa functionality within the Binary Ninja environment. While less extensive than the IDA Pro plugin, it allows analysts to:

- Run capa analysis on binaries loaded in Binary Ninja
- View capabilities detected by capa
- Navigate to the corresponding code in Binary Ninja's view

Sources: Integration referenced in diagrams but details not in the provided code files.

## Ghidra Integration

The Ghidra integration allows using capa within the Ghidra software reverse engineering framework. Features include:

- Running capa analysis on binaries loaded in Ghidra
- Viewing capability results
- Navigating between capabilities and Ghidra's disassembly view

Sources: Integration referenced in diagrams but details not in the provided code files.

## Summary

Capa's IDE integrations significantly enhance its usability by embedding capability detection directly into the reverse engineering workflow. The IDA Pro plugin offers the most comprehensive integration with features for analysis, navigation, and rule generation, while the Binary Ninja and Ghidra integrations provide core functionality adapted to their respective environments.

These integrations allow analysts to leverage capa's capability detection without leaving their preferred reverse engineering environment, streamlining the analysis process and improving efficiency.

---

# Page: IDA Pro Plugin

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capa/ida/plugin/cache.py](capa/ida/plugin/cache.py)
- [capa/ida/plugin/form.py](capa/ida/plugin/form.py)
- [capa/ida/plugin/hooks.py](capa/ida/plugin/hooks.py)
- [capa/ida/plugin/item.py](capa/ida/plugin/item.py)
- [capa/ida/plugin/model.py](capa/ida/plugin/model.py)
- [capa/ida/plugin/proxy.py](capa/ida/plugin/proxy.py)
- [capa/ida/plugin/view.py](capa/ida/plugin/view.py)

</details>



The capa IDA Pro Plugin enables reverse engineers to use capa's capability detection directly within IDA Pro. This integration allows analysts to identify capabilities in binaries and navigate between code and matched rules seamlessly. For command line usage, see [Basic Usage](#1.2), and for other IDE integrations, see [Binary Ninja Integration](#5.2) and [Ghidra Integration](#5.3).

## Overview

The capa IDA Pro Plugin provides a comprehensive graphical interface for analyzing binaries with capa rules. It features a two-panel system for exploring detected capabilities and generating new rules based on selected functions or instructions. The plugin maintains synchronization with the IDA disassembly view and provides highlighting of matched items.

```mermaid
graph TD
    subgraph "IDA Pro"
        IDB["IDA Database"]
        IDAUI["IDA User Interface"]
    end
    
    subgraph "capa IDA Plugin"
        CEF["CapaExplorerForm"]
        VT["View/Tree Components"]
        DM["Data Model"]
        FE["Feature Extractor"]
        HC["Hooks Controller"]
        RC["Rule Cache"]
    end
    
    subgraph "capa Core"
        Rules["Rule Engine"]
        Analyzer["Capability Analyzer"]
    end
    
    IDB --> FE
    FE --> Analyzer
    Rules --> Analyzer
    Analyzer --> DM
    DM --> VT
    VT --> CEF
    CEF --> IDAUI
    IDAUI --> HC
    HC --> CEF
    RC <--> DM
```

*Diagram: High-level architecture of the capa IDA Pro Plugin*

Sources: [capa/ida/plugin/form.py:182-242](). [capa/ida/plugin/model.py:50-78]().

## Installation

The capa IDA Plugin can be installed in two ways:

1. **As part of the capa package**:
   - When installing capa via pip: `pip install flare-capa`
   - The plugin will be available in `<python path>/Lib/site-packages/capa/ida/plugin/`

2. **Manual installation**:
   - Copy the `capa/ida` directory to IDA Pro's plugin directory
   - For IDA Pro 7.4+: `<IDA installation directory>/plugins/`

After installation, the plugin can be launched from IDA Pro's menu: `Edit > Plugins > capa explorer`.

## User Interface

The capa IDA Plugin interface consists of two main tabs:

1. **Program Analysis**: Displays the results of capa's analysis
2. **Rule Generator**: Provides tools for creating new rules

### Program Analysis Tab

```mermaid
graph TD
    subgraph "Program Analysis Tab"
        CB1["Limit results to current function (Checkbox)"]
        CB2["Show matches by function (Checkbox)"]
        SearchBar["Search bar"]
        TreeView["Capability Tree View"]
    end
    
    subgraph "Button Controls"
        Analyze["Analyze Button"]
        Reset["Reset Selections Button"]
        Settings["Settings Button"]
        Save["Save Button"]
    end
    
    subgraph "Status Bar"
        Status["Status information"]
    end
    
    CB1 --> TreeView
    CB2 --> TreeView
    SearchBar --> TreeView
    Analyze --> TreeView
    Reset --> TreeView
```

*Diagram: Program Analysis Tab Layout*

Sources: [capa/ida/plugin/form.py:384-402](), [capa/ida/plugin/view.py:126-146]()

### Rule Generator Tab

```mermaid
graph TD
    subgraph "Rule Generator Tab"
        FeaturePanel["Features Panel"]
        CB["Limit features to current address (Checkbox)"]
        Search["Feature Search"]
        
        subgraph "Right Panel"
            Preview["Rule Preview"]
            Editor["Rule Editor"]
        end
    end
    
    FeaturePanel --> Editor
    Editor --> Preview
```

*Diagram: Rule Generator Tab Layout*

Sources: [capa/ida/plugin/form.py:404-484](), [capa/ida/plugin/view.py:178-807]()

## Main Components

The capa IDA Plugin is built on several key components that work together to provide the functionality:

```mermaid
classDiagram
    class CapaExplorerForm {
        +form_title: str
        +model_data: CapaExplorerDataModel
        +feature_extractor: CapaExplorerFeatureExtractor
        +OnCreate()
        +analyze_program()
        +load_capa_results()
        +load_interface()
    }
    
    class CapaExplorerDataModel {
        +root_node: CapaExplorerDataItem
        +render_capa_doc()
        +render_capa_doc_by_program()
        +render_capa_doc_by_function()
    }
    
    class CapaExplorerQtreeView {
        +resize_columns_to_content()
        +reset_ui()
    }
    
    class CapaExplorerRulegenEditor {
        +preview: CapaExplorerRulegenPreview
        +update_preview()
        +load_features_from_yaml()
    }
    
    class CapaExplorerRulegenPreview {
        +load_preview_meta()
    }
    
    class CapaExplorerFeatureExtractor {
        +extract_function_features()
        +extract_basic_block_features()
        +extract_insn_features()
    }
    
    class CapaExplorerIdaHooks {
        +screen_ea_changed()
        +preprocess_action()
        +postprocess_action()
    }
    
    CapaExplorerForm --> CapaExplorerDataModel
    CapaExplorerForm --> CapaExplorerQtreeView
    CapaExplorerForm --> CapaExplorerRulegenEditor
    CapaExplorerForm --> CapaExplorerRulegenPreview
    CapaExplorerForm --> CapaExplorerFeatureExtractor
    CapaExplorerForm --> CapaExplorerIdaHooks
```

*Diagram: Core classes and their relationships*

Sources: [capa/ida/plugin/form.py:182-268](), [capa/ida/plugin/model.py:50-78](), [capa/ida/plugin/view.py:314-370]()

### Data Model

The plugin uses a hierarchical data model to represent analysis results:

```mermaid
graph TD
    subgraph "Data Model"
        Root["CapaExplorerDataItem (Root)"]
        Rule["CapaExplorerRuleItem"]
        Function["CapaExplorerFunctionItem"]
        Block["CapaExplorerBlockItem"]
        Insn["CapaExplorerInstructionItem"]
        Feature["CapaExplorerFeatureItem"]
    end
    
    Root --> Rule
    Rule --> Function
    Function --> Block
    Block --> Insn
    Insn --> Feature
```

*Diagram: Data model hierarchy*

Sources: [capa/ida/plugin/item.py:43-389](), [capa/ida/plugin/model.py:50-78]()

The data model maps to the capa result document structure:

| Data Item Type | Description | Representation |
|----------------|-------------|----------------|
| RuleItem | Top-level capability | Rule name and match count |
| FunctionItem | Function containing matches | Function name and address |
| BlockItem | Basic block containing matches | Block address |
| InstructionItem | Instruction containing matches | Instruction address |
| FeatureItem | Specific matched feature | Feature description |

Sources: [capa/ida/plugin/item.py:173-389]()

## Workflow

### Analysis Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Plugin UI"
    participant Extractor as "Feature Extractor"
    participant RuleEngine as "Rule Engine"
    participant Model as "Data Model"
    
    User->>UI: Click "Analyze"
    UI->>UI: Check for rule path
    UI->>RuleEngine: Load rules
    UI->>Extractor: Initialize extractor
    Extractor->>Extractor: Extract global features
    Extractor->>Extractor: Extract file features
    Extractor->>Extractor: Extract function features
    Extractor->>Extractor: Extract basic block features
    Extractor->>Extractor: Extract instruction features
    Extractor->>RuleEngine: Pass extracted features
    RuleEngine->>RuleEngine: Match features against rules
    RuleEngine->>UI: Return matches
    UI->>Model: Render results
    Model->>UI: Update view
    UI->>User: Display results
```

*Diagram: Analysis workflow*

Sources: [capa/ida/plugin/form.py:667-886]()

### Rule Generation Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Rule Generator UI"
    participant Extractor as "Feature Extractor"
    participant Cache as "Feature Cache"
    participant Editor as "Rule Editor"
    
    User->>UI: Navigate to function
    UI->>Extractor: Extract features at current location
    Extractor->>Cache: Store features
    Cache->>UI: Return features for display
    User->>UI: Select features of interest
    UI->>Editor: Add selected features
    Editor->>UI: Update rule preview
    User->>UI: Edit rule metadata
    User->>UI: Save rule
```

*Diagram: Rule generation workflow*

Sources: [capa/ida/plugin/form.py:954-1037](), [capa/ida/plugin/view.py:314-646]()

## Feature Extraction

The plugin extracts features from the IDA database using the `CapaExplorerFeatureExtractor` class, which works at multiple scopes:

```mermaid
graph TD
    FE["CapaExplorerFeatureExtractor"]
    
    subgraph "Feature Extraction Scopes"
        GF["Global Features"]
        FF["File Features"]
        FUF["Function Features"]
        BBF["Basic Block Features"]
        IF["Instruction Features"]
    end
    
    FE --> GF
    FE --> FF
    FE --> FUF
    FE --> BBF
    FE --> IF
    
    subgraph "Feature Types"
        API["API calls"]
        STR["Strings"]
        INS["Instructions"]
        OPS["Operands"]
        CHAR["Characteristics"]
    end
    
    GF --> API
    GF --> STR
    FF --> STR
    FUF --> API
    FUF --> CHAR
    BBF --> CHAR
    IF --> INS
    IF --> OPS
```

*Diagram: Feature extraction hierarchy*

Sources: [capa/ida/plugin/cache.py:30-236]()

### Feature Caching

The plugin uses a caching system to improve performance:

1. **Result Caching**: Analysis results are stored in the IDA database for future sessions
2. **Feature Caching**: Extracted features are cached during rule generation

Sources: [capa/ida/plugin/form.py:667-886](), [capa/ida/plugin/cache.py:30-236]()

## IDA Integration

The plugin integrates with IDA in several ways:

### IDA Hooks

IDA hooks are used to respond to user actions in IDA:

```mermaid
graph TD
    subgraph "IDA Events"
        Screen["Screen EA Changed"]
        MakeName["MakeName"]
        EditFunction["EditFunction"]
        Rebase["RebaseProgram"]
    end
    
    subgraph "Hook Handlers"
        SEA["screen_ea_changed_hook"]
        Rename["ida_hook_rename"]
        Rebase2["ida_hook_rebase"]
    end
    
    Screen --> SEA
    MakeName --> Rename
    EditFunction --> Rename
    Rebase --> Rebase2
    
    SEA --> Update["Update UI"]
    Rename --> Update
    Rebase2 --> Update
```

*Diagram: IDA hooks and event handling*

Sources: [capa/ida/plugin/form.py:486-581](), [capa/ida/plugin/hooks.py:19-67]()

### Synchronizing with IDA View

The plugin synchronizes with IDA's current view:

1. When "Limit results to current function" is checked, only matches in the current function are shown
2. When navigating in the plugin, IDA's view jumps to the corresponding address
3. When renaming functions in IDA, the plugin updates function names in its display

Sources: [capa/ida/plugin/form.py:526-564]()

## Filtering and Navigation

The plugin provides several ways to filter and navigate results:

### Address Range Filtering

The `CapaExplorerRangeProxyModel` filters results based on the current function:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Plugin UI"
    participant Proxy as "RangeProxyModel"
    participant Model as "Data Model"
    
    User->>UI: Check "Limit results to current function"
    UI->>UI: Get current function bounds
    UI->>Proxy: Set min_ea and max_ea
    Proxy->>Model: Filter items by address range
    Model->>UI: Return filtered results
    UI->>User: Display filtered results
```

*Diagram: Address range filtering process*

Sources: [capa/ida/plugin/proxy.py:21-141]()

### Search Filtering

The `CapaExplorerSearchProxyModel` provides text-based filtering:

1. Filters across all columns (rule information, address, details)
2. Preserves parent-child relationships in the filtered results
3. Performs case-insensitive matching

Sources: [capa/ida/plugin/proxy.py:144-232]()

## Rule Generation

The plugin includes a rule generator to create new capa rules:

```mermaid
graph TD
    subgraph "Rule Generator Components"
        FeatureList["CapaExplorerRulegenFeatures"]
        Editor["CapaExplorerRulegenEditor"]
        Preview["CapaExplorerRulegenPreview"]
    end
    
    FeatureList -- "Selected features" --> Editor
    Editor -- "YAML rule text" --> Preview
    
    subgraph "Feature Sources"
        FB["Function-level features"]
        BB["Basic block features"]
        IB["Instruction features"]
    end
    
    FB --> FeatureList
    BB --> FeatureList
    IB --> FeatureList
```

*Diagram: Rule generator components*

Sources: [capa/ida/plugin/view.py:178-807](), [capa/ida/plugin/form.py:404-484]()

### Rule Generation Process

1. Navigate to a function of interest in IDA
2. Features are extracted and displayed in the Features panel
3. Select features to include in the rule
4. Edit rule metadata (name, namespace, author)
5. The rule is formatted as YAML in the Preview panel
6. Save the rule to a file

Sources: [capa/ida/plugin/view.py:810-996](), [capa/ida/plugin/form.py:1041-1089]()

## Settings and Configuration

The plugin stores settings in the IDA database:

| Setting | Description |
|---------|-------------|
| rule_path | Path to capa rules directory |
| rulegen_author | Default author for generated rules |
| rulegen_scope | Default scope for generated rules |
| analyze | Analysis behavior on plugin start |

These settings can be configured through the Settings dialog accessible from the plugin interface.

Sources: [capa/ida/plugin/form.py:119-181]()

## Troubleshooting

Common issues and solutions:

1. **Missing rules**: The plugin will prompt you to select a rules directory if none is configured
2. **Analysis performance**: For large binaries, analysis may take time. Results are cached in the IDA database
3. **Binary file limitations**: When analyzing binary files with IDA, the plugin currently only supports x86/AMD64 shellcode

Sources: [capa/ida/plugin/form.py:582-665](), [capa/ida/plugin/form.py:799-822]()

## Summary

The capa IDA Pro Plugin provides a powerful interface for detecting capabilities in binaries directly within IDA Pro. Its key features include:

1. Seamless integration with IDA Pro's interface
2. Comprehensive capability detection using capa rules
3. Hierarchical display of matched rules and features
4. Rule generation based on selected functions or instructions
5. Result caching for improved performance

This integration enhances the reverse engineering workflow by combining capa's capability detection with IDA Pro's powerful disassembly capabilities.

---

# Page: Binary Ninja Integration

# Binary Ninja Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_binja_features.py](tests/test_binja_features.py)
- [tests/test_result_document.py](tests/test_result_document.py)

</details>



This document describes how to use capa with Binary Ninja, a popular reverse engineering platform. Capa's Binary Ninja integration allows analysts to identify capabilities in binaries directly within the Binary Ninja interface. For IDA Pro integration, see [IDA Pro Plugin](#5.1), and for Ghidra integration, see [Ghidra Integration](#5.3).

## Overview

Capa integrates with Binary Ninja through a backend that extracts features from binaries loaded in Binary Ninja. This integration allows analysts to leverage capa's capability detection while taking advantage of Binary Ninja's disassembly and analysis features.

```mermaid
flowchart TD
    subgraph "Binary Ninja Integration"
        B["Binary Ninja UI"]
        C["BinjaFeatureExtractor"]
        D["Binary Ninja API"]
    end
    
    subgraph "Capa Core"
        E["Feature Extraction"]
        F["Rule Matching"]
        G["Result Document"]
    end
    
    B <--> D
    D <--> C
    C --> E
    E --> F
    F --> G
    G --> B
```

Sources: [tests/test_binja_features.py:43-50]()

## Requirements

To use the Binary Ninja integration, you need:

1. A working installation of Binary Ninja (v4.2 or later)
2. A valid Binary Ninja license
3. The Binary Ninja Python API
4. Capa installed in your Python environment

The integration is tested with Binary Ninja v4.2, as shown in the test file which verifies the Binary Ninja version.

Sources: [tests/test_binja_features.py:70-73]()

## Installation

There are two approaches to using capa with Binary Ninja:

1. **CLI-based analysis** - Using capa's command line with Binary Ninja as the backend
2. **Direct integration** - Using capa within Binary Ninja's interface

### CLI-based Analysis

To use Binary Ninja as a backend for capa from the command line:

```
capa -b binja path/to/sample
```

This invokes Binary Ninja to analyze the file and then uses capa to identify capabilities from the Binary Ninja database.

Sources: [tests/test_binja_features.py:63-67]()

## Architecture

The Binary Ninja integration follows the same architecture as other extractors in capa, but uses Binary Ninja as the disassembly backend.

```mermaid
classDiagram
    class FeatureExtractor {
        <<abstract>>
        +extract()
    }
    
    class StaticFeatureExtractor {
        <<abstract>>
        +extract_global_features()
        +extract_file_features()
        +extract_function_features()
        +extract_basic_block_features()
        +extract_insn_features()
    }
    
    class BinjaFeatureExtractor {
        +extract_global_features()
        +extract_file_features()
        +extract_function_features()
        +extract_basic_block_features()
        +extract_insn_features()
    }
    
    FeatureExtractor <|-- StaticFeatureExtractor
    StaticFeatureExtractor <|-- BinjaFeatureExtractor
```

Sources: [tests/test_binja_features.py:28-40]()

### Feature Extraction

The `BinjaFeatureExtractor` class implements the feature extraction interface defined by capa's `StaticFeatureExtractor` class. It uses Binary Ninja's API to extract features at various scopes:

1. **Global features** - File format, architecture, etc.
2. **File features** - Imports, exports, sections
3. **Function features** - Function-level characteristics
4. **Basic block features** - Basic block properties
5. **Instruction features** - Mnemonics, operands, and other instruction-level details

These features are then passed to capa's rule matching engine to identify capabilities in the binary.

Sources: [tests/test_binja_features.py:43-50]()

## Supported Features

The Binary Ninja integration supports the following feature types:

| Feature Type | Description |
|--------------|-------------|
| API Calls | References to Windows/Linux/macOS APIs |
| Strings | Text and byte strings in the binary |
| Numbers | Numeric constants used in the code |
| Offsets | Memory offsets and references |
| Mnemonics | Assembly instructions |
| Operands | Instruction operands |
| Basic Block Characteristics | Properties of code blocks |
| Function Characteristics | Function-level properties |
| File Characteristics | Binary metadata and properties |

The test suite verifies that the Binary Ninja extractor properly identifies these features in sample binaries.

Sources: [tests/test_binja_features.py:43-60]()

## Result Display

After capa analyzes a binary using the Binary Ninja backend, it produces a result document containing all detected capabilities. This document can be:

1. Displayed in the console (CLI mode)
2. Integrated into the Binary Ninja UI (when used as a plugin)

The result document follows the same structure as other capa output formats, allowing for consistent capability reporting across different platforms.

```mermaid
flowchart TD
    A["BinjaFeatureExtractor"] --> B["Extracted Features"]
    B --> C["Rule Matching Engine"]
    C --> D["ResultDocument"]
    D --> E["Binary Ninja UI / Console Output"]
```

Sources: [tests/test_result_document.py:148-151](), [tests/test_result_document.py:244-255]()

## Using the Binary Ninja Backend via CLI

The Binary Ninja backend can be invoked directly from the command line, which is useful for script automation or when you prefer to use capa outside of the Binary Ninja UI.

Example:

```
capa -b binja path/to/sample
```

This command:

1. Starts Binary Ninja in headless mode
2. Loads the specified binary
3. Extracts features using the Binary Ninja API
4. Matches the extracted features against capa rules
5. Outputs the detected capabilities

Sources: [tests/test_binja_features.py:63-67]()

## Troubleshooting

### License Issues

If you encounter errors related to Binary Ninja licensing, ensure that:
- You have a valid Binary Ninja license
- The license is properly configured (via `$BN_LICENSE` environment variable or `license.dat`)

The error message may look like:
```
Binary Ninja license is not valid, provide via $BN_LICENSE or license.dat
```

Sources: [tests/test_binja_features.py:33-37]()

### Import Errors

If you see an error about the Binary Ninja Python API not being found, make sure that:
- The Binary Ninja Python API is installed
- Python can find the Binary Ninja modules in your path

The Binary Ninja Python API tests are skipped if the API is not available:

Sources: [tests/test_binja_features.py:28-40](), [tests/test_binja_features.py:43-44]()

## Limitations

The Binary Ninja integration currently:
- Requires Binary Ninja v4.2 or later
- May have different feature extraction capabilities compared to other backends like IDA Pro

Tests ensure compatibility between Binary Ninja's feature extraction and capa's expectations.

Sources: [tests/test_binja_features.py:70-73]()

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capa/ida/helpers.py](capa/ida/helpers.py)
- [scripts/bulk-process.py](scripts/bulk-process.py)
- [scripts/profile-time.py](scripts/profile-time.py)
- [scripts/show-capabilities-by-function.py](scripts/show-capabilities-by-function.py)
- [scripts/show-features.py](scripts/show-features.py)
- [tests/test_binja_features.py](tests/test_binja_features.py)
- [tests/test_result_document.py](tests/test_result_document.py)

</details>



This page documents the integration between capa and Ghidra, which allows analysts to use capa's capability detection within Ghidra. For information about other IDE integrations, see [IDA Pro Plugin](#5.1) or [Binary Ninja Integration](#5.2).

## Overview

The Ghidra integration enables users to leverage capa's capability detection while analyzing binaries in Ghidra. This integration is implemented through a feature extractor that interfaces with Ghidra's API to extract relevant features from binaries, which are then matched against capa rules to identify capabilities.

## Architecture

The Ghidra integration follows the same pattern as other static analysis backends in capa, implementing the StaticFeatureExtractor interface to provide features to the capa matching engine.

### Integration Flow

```mermaid
graph TD
    A["Binary File"] --> B["Ghidra"]
    B --> C["GhidraFeatureExtractor"]
    C --> D["Feature Extraction"]
    D --> E["File Features"]
    D --> F["Function Features"]
    D --> G["Basic Block Features"]
    D --> H["Instruction Features"]
    E --> I["capa Rule Matching"]
    F --> I
    G --> I
    H --> I
    I --> J["Capability Detection"]
    J --> K["Results Display"]
```

Sources: [scripts/show-features.py:299-311]()

### Extractor Implementation

```mermaid
classDiagram
    class StaticFeatureExtractor {
        <<abstract>>
        +extract_global_features()
        +extract_file_features()
        +get_functions()
        +extract_function_features()
        +get_basic_blocks()
        +extract_basic_block_features()
        +get_instructions()
        +extract_insn_features()
    }
    
    class GhidraFeatureExtractor {
        +extract_file_features()
        +get_functions()
        +extract_function_features()
        +get_basic_blocks()
        +extract_basic_block_features()
        +get_instructions()
        +extract_insn_features()
    }
    
    StaticFeatureExtractor <|-- GhidraFeatureExtractor
```

Sources: [scripts/show-features.py:85-92]()

## Implementation

The Ghidra integration is implemented through the GhidraFeatureExtractor class, which extracts features from binaries using Ghidra's API. The main entry point for using this integration within Ghidra is the `ghidra_main()` function in the `scripts/show-features.py` script:

```python
def ghidra_main():
    extractor = capa.features.extractors.ghidra.extractor.GhidraFeatureExtractor()

    for feature, addr in extractor.extract_file_features():
        print(f"file: {format_address(addr)}: {feature}")

    function_handles = tuple(extractor.get_functions())

    print_static_features(function_handles, extractor)

    return 0
```

This function:
1. Creates a GhidraFeatureExtractor instance
2. Extracts and displays file-level features
3. Gets all functions from the binary
4. Calls `print_static_features()` to display features for all functions, basic blocks, and instructions

Sources: [scripts/show-features.py:299-311]()

## Usage

The Ghidra integration can be used in two primary ways:

### 1. Within Ghidra

You can use the integration by running a script within Ghidra that utilizes the capa functionality. When run within Ghidra, capa detects the environment and automatically calls `ghidra_main()`:

```python
if __name__ == "__main__":
    if capa.helpers.is_runtime_ida():
        ida_main()
    elif capa.helpers.is_runtime_ghidra():
        ghidra_main()
    else:
        sys.exit(main())
```

Sources: [scripts/show-features.py:314-320]()

### 2. Via capa CLI

You can also use capa's command-line interface with Ghidra as the backend:

```
$ python -m capa --backend ghidra sample.exe
```

This will analyze the specified sample using Ghidra for feature extraction and display the detected capabilities.

## Feature Extraction

The GhidraFeatureExtractor extracts features at multiple levels of the binary hierarchy:

| Level | Method | Features Extracted |
|-------|--------|-------------------|
| File | extract_file_features() | Format, imports, exports, sections |
| Function | extract_function_features() | Call patterns, loops, recursive calls |
| Basic Block | extract_basic_block_features() | Control flow structures, tight loops |
| Instruction | extract_insn_features() | Mnemonics, operands, immediate values |

These features are then matched against capa's rules to identify capabilities.

Sources: [scripts/show-features.py:136-166]()

## Feature Display

When used with the `show-features.py` script, the integration displays extracted features in a hierarchical format:

```
file: 0x10005034: import(kernel32.GetStartupInfoA)
file: 0x10005034: import(GetStartupInfoA)
func: 0x100012c2: characteristic(calls to)
func: 0x10001000: characteristic(loop)
bb  : 0x10001000: basic block
insn: 0x10001000: mnemonic(push)
insn: 0x10001001: mnemonic(push)
```

This output provides analysts with visibility into the exact features capa is extracting and using for capability detection.

Sources: [scripts/show-features.py:166-231]()

## Capabilities By Function

For more analytical views, you can use the `show-capabilities-by-function.py` script, which organizes the detected capabilities by function:

```
function at 0x1000321A with 33 features:
  - get hostname
  - initialize Winsock library
function at 0x10003286 with 63 features:
  - create thread
  - terminate thread
```

This helps identify "complex functions" that implement multiple different types of logic.

Sources: [scripts/show-capabilities-by-function.py:16-56]()

## Batch Processing

For analyzing multiple files, the integration supports batch processing through the `bulk-process.py` script, which can process directories of samples and output results in JSON format:

```
$ python scripts/bulk-process.py /path/to/samples --backend ghidra
```

Sources: [scripts/bulk-process.py:16-43]()

## Comparison with Other Integrations

capa supports multiple backend integrations for feature extraction:

| Integration | Backend | UI Features | Primary Use Case |
|-------------|---------|------------|-----------------|
| Ghidra | Ghidra | Script-based display | When analyzing in Ghidra |
| IDA Pro | IDA Pro | Plugin with dedicated explorer UI | When analyzing in IDA Pro |
| Binary Ninja | Binary Ninja | Native integration | When analyzing in Binary Ninja |

While the Ghidra integration has a simpler interface compared to the IDA Pro plugin, it provides the same core capability detection functionality, making it valuable for analysts who prefer Ghidra as their primary reverse engineering environment.

Sources: [tests/test_binja_features.py:28-44]()

---

# Page: Advanced Usage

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

# Page: Rule Cache

# Rule Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [capa/ida/plugin/README.md](capa/ida/plugin/README.md)
- [capa/rules/cache.py](capa/rules/cache.py)
- [doc/limitations.md](doc/limitations.md)
- [scripts/cache-ruleset.py](scripts/cache-ruleset.py)
- [scripts/capa2yara.py](scripts/capa2yara.py)
- [tests/test_fmt.py](tests/test_fmt.py)
- [tests/test_optimizer.py](tests/test_optimizer.py)
- [tests/test_rule_cache.py](tests/test_rule_cache.py)
- [tests/test_rules_insn_scope.py](tests/test_rules_insn_scope.py)
- [tests/test_scripts.py](tests/test_scripts.py)

</details>



The Rule Cache system in capa improves performance by eliminating the need to validate and compile rules on each execution. This page explains how capa's rule caching works, how it's implemented, and how it's used throughout the system.

## Purpose

Parsing and validating capa rules can be computationally expensive, especially with large rule sets. The Rule Cache system allows capa to:

1. Cache validated rule sets to disk
2. Reuse the cached rules when the underlying rule content hasn't changed
3. Avoid unnecessary rule processing overhead on repeated runs

This results in significantly faster startup times for tools built on capa, including the CLI tool, the IDA plugin, and other integrations.

Sources: [capa/rules/cache.py:114-139]()</a>

## Cache Architecture

The rule caching system follows this overall workflow:

```mermaid
flowchart TD
    subgraph "Rule Processing"
        RuleFiles["Rule Files\n(YAML)"]
        RuleContent["Rule Content"]
        CacheID["Cache Identifier"]
        CachePath["Cache Path"]
        CacheExists{"Cache\nExists?"}
        CacheValid{"Cache\nValid?"}
        LoadCache["Load Rules\nfrom Cache"]
        ParseRules["Parse & Validate\nRules"]
        CacheRules["Cache Rules\nto Disk"]
        FinalRules["Rule Set"]
    end

    RuleFiles -->|"Extract content"| RuleContent
    RuleContent -->|"Compute hash"| CacheID
    CacheID -->|"Determine location"| CachePath
    CachePath --> CacheExists
    
    CacheExists -->|"Yes"| CacheValid
    CacheExists -->|"No"| ParseRules
    
    CacheValid -->|"Yes"| LoadCache
    CacheValid -->|"No"| ParseRules
    
    LoadCache --> FinalRules
    ParseRules --> FinalRules
    ParseRules --> CacheRules
    CacheRules -->|"Save for future use"| CachePath
```

Sources: [capa/rules/cache.py:114-168]()</a>, [scripts/cache-ruleset.py:40-80]()</a>

## Cache Identification

Each rule set is assigned a unique identifier based on:
1. The content of all rules in the set (using their SHA-256 hashes)  
2. The capa version

This ensures that if either the rules or capa changes, a new cache will be generated.

```mermaid
flowchart LR
    subgraph "Cache Identifier Generation"
        RuleContent["Rule Content"]
        RuleHashes["Individual Rule Hashes"]
        SortedHashes["Sorted Hashes"]
        CapaVersion["capa Version"]
        FinalHash["Final SHA-256 Hash\n(Cache Identifier)"]
    end
    
    RuleContent -->|"SHA-256 hash\nfor each rule"| RuleHashes
    RuleHashes -->|"Sort"| SortedHashes
    SortedHashes -->|"Combine"| FinalHash
    CapaVersion -->|"Include in hash"| FinalHash
```

The cache identifier is used to create the cache filename and also stored within the cache file to verify its contents match the expected rules.

Sources: [capa/rules/cache.py:36-51]()</a>, [capa/rules/cache.py:115-118]()</a>

## Cache Storage

Cache files are stored in a platform-specific default location:

| Platform | Default Cache Directory |
|----------|-------------------------|
| Windows  | `%LOCALAPPDATA%\flare\capa\cache` |
| macOS    | `~/Library/Caches/capa` |
| Linux    | `$XDG_CACHE_HOME/capa/` or `~/.cache/capa/` |

The filename is derived from the cache identifier with this format: `capa-{id[:8]}.cache` (where `id[:8]` is the first 8 characters of the identifier).

Sources: [capa/rules/cache.py:54-78]()</a>

## Cache File Format

The cache file has a specific binary structure:

```mermaid
flowchart LR
    subgraph "Cache File Structure"
        direction LR
        Magic["Magic Header\n'capa'"]
        Version["Version\n0x00000001"]
        ID["Cache Identifier\n(64 chars ASCII)"]
        Data["Compressed Pickle Data\n(zlib compressed)"]
    end
    
    Magic --> Version --> ID --> Data
```

This structure allows capa to:
1. Quickly identify valid cache files (using the magic header)
2. Handle future format changes (using the version field)
3. Verify the cache matches the expected rules (using the identifier)
4. Efficiently store and load rule data (using compression)

Sources: [capa/rules/cache.py:81-103]()</a>

## Programmatic Usage

The rule cache is used automatically when you call `capa.rules.get_rules()`. The system will:

1. Try to load rules from cache first
2. Fall back to parsing rules from YAML files if no valid cache exists
3. Cache the parsed rules for future use

For more direct control, the `capa.rules.cache` module provides these key functions:

| Function | Purpose |
|----------|---------|
| `get_default_cache_directory()` | Get the platform-specific default cache directory |
| `cache_ruleset(cache_dir, ruleset)` | Manually cache a ruleset to disk |
| `load_cached_ruleset(cache_dir, rule_contents)` | Try to load a ruleset from cache |
| `generate_rule_cache(rules_dir, cache_dir)` | Load rules from a directory and cache them |

Sources: [capa/rules/cache.py:114-190]()</a>

## Cache Generation for Deployments

For deployed tools, capa provides a script to pre-generate the rule cache:

```
python scripts/cache-ruleset.py rules/ /path/to/cache/directory
```

This is used in the build process for standalone executables to include a pre-compiled ruleset, avoiding the need for rule compilation at runtime.

```mermaid
flowchart LR
    subgraph "Build Process"
        RuleYAML["Rule YAML Files"]
        BuildScript["cache-ruleset.py"]
        CacheFile["Compiled Rule Cache"]
        PyInstaller["PyInstaller"]
        StandaloneExe["Standalone capa Executable"]
    end
    
    RuleYAML --> BuildScript
    BuildScript --> CacheFile
    CacheFile --> PyInstaller
    PyInstaller --> StandaloneExe
```

Sources: [scripts/cache-ruleset.py:15-81]()</a>, [tests/test_scripts.py:84-103]()</a>

## Development Environment Behavior

In a development environment, the system checks if the cache is newer than the rule-related code files. If the code has been modified more recently than the cache, the cache is regenerated to ensure it reflects any changes to rule processing logic.

This check is performed using `capa.helpers.is_cache_newer_than_rule_code()` which determines whether the developer is working in a capa development environment and compares file modification timestamps.

Sources: [tests/test_rule_cache.py:128-162]()</a>

## Integration with Rule Loading

The rule cache integrates with capa's rule loading system to provide transparent performance improvements:

```mermaid
flowchart TD
    subgraph "Rule Loading System"
        GetRules["capa.rules.get_rules()"]
        RuleDirs["Rule Directories"]
        CacheDir["Cache Directory"]
        GetContents["Extract Rule Contents"]
        ComputeID["Compute Cache ID"]
        TryCache["Try to Load from Cache"]
        CacheSuccess{"Cache\nSuccess?"}
        ParseYAML["Parse YAML Rules"]
        ValidateRules["Validate Rules"]
        CacheRules["Cache Rules"]
        ReturnRules["Return RuleSet"]
    end
    
    GetRules --> RuleDirs
    GetRules --> CacheDir
    RuleDirs --> GetContents
    GetContents --> ComputeID
    ComputeID --> TryCache
    CacheDir --> TryCache
    TryCache --> CacheSuccess
    
    CacheSuccess -->|"Yes"| ReturnRules
    CacheSuccess -->|"No"| ParseYAML
    
    ParseYAML --> ValidateRules
    ValidateRules --> CacheRules
    CacheRules --> ReturnRules
```

For most users, this process is entirely transparent - rules are automatically cached and reused as needed to optimize performance.

Sources: [capa/rules/cache.py:142-168]()</a>

## Limitations

The rule cache system has a few limitations to be aware of:

1. Cache files are version-specific - updating capa invalidates existing caches
2. Cache validation is relatively simple - corrupted cache files should be detected, but certain edge cases may exist
3. Cache files rely on Python's pickle format, which means:
   - They're not human-readable
   - They're not portable across Python versions
   - They require careful validation to avoid security issues when loading

For typical usage scenarios, these limitations don't cause problems, but they're important to understand for deployment and troubleshooting.

Sources: [capa/rules/cache.py:91-103]()</a>, [tests/test_rule_cache.py:101-125]()</a>

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capa/helpers.py](capa/helpers.py)
- [capa/ida/helpers.py](capa/ida/helpers.py)
- [capa/main.py](capa/main.py)
- [scripts/bulk-process.py](scripts/bulk-process.py)
- [scripts/profile-time.py](scripts/profile-time.py)
- [scripts/show-capabilities-by-function.py](scripts/show-capabilities-by-function.py)
- [scripts/show-features.py](scripts/show-features.py)

</details>



Batch processing in capa enables the efficient analysis of multiple files in a single operation. Instead of analyzing files one by one, this functionality allows you to process entire directories of samples, generating consolidated results that can be used for broader malware analysis tasks. This page describes the batch processing capabilities in capa, including command-line scripts, performance considerations, and integration with other analysis workflows.

For information about analyzing single files, see [Basic Usage](#1.2).

## Batch Processing Architecture

Capa provides a dedicated script for batch processing that orchestrates parallel analysis of multiple files:

```mermaid
flowchart TD
    A["Input Directory"] --> B["bulk-process.py"]
    B --> C["File Iterator"]
    C --> D["Parallel Executor"]
    D --> E1["capa Analysis 1"]
    D --> E2["capa Analysis 2"]
    D --> E3["capa Analysis N"]
    E1 --> F["Result Aggregator"]
    E2 --> F
    E3 --> F
    F --> G["JSON Output"]
    
    subgraph "Single capa Analysis"
    H["Sample"] --> I["Feature Extraction"]
    I --> J["Rule Matching"]
    J --> K["Capability Detection"]
    K --> L["Result Document"]
    end
```

The batch processing system consists of these main components:

1. **File Iterator**: Identifies all files in the specified directory (recursively)
2. **Parallel Executor**: Distributes analysis tasks across processes or threads
3. **Result Aggregator**: Combines individual analysis results into a single JSON document

Sources: [scripts/bulk-process.py:158-220]()

## Using the bulk-process.py Script

The primary method for batch processing in capa is through the `bulk-process.py` script located in the `scripts` directory.

### Basic Usage

To process all files in a directory:

```
python scripts/bulk-process.py /path/to/samples
```

This will recursively analyze all files in the specified directory using default settings.

### Command-Line Options

The script supports several command-line options:

| Option | Description |
|--------|-------------|
| `-n, --parallelism N` | Number of parallel processes (default is CPU count) |
| `--no-mp` | Use threading instead of multiprocessing |
| `-r, --rules PATH` | Path to custom rules (uses embedded rules by default) |
| `-f, --format FORMAT` | Override file format detection |
| `-b, --backend BACKEND` | Select analysis backend |
| `-d, --debug` | Enable debug output |
| `-q, --quiet` | Disable all output except errors |

### Example Usage

Process files with increased parallelism:
```
python scripts/bulk-process.py -n 16 /path/to/samples
```

Process files with custom rules:
```
python scripts/bulk-process.py -r /path/to/custom/rules /path/to/samples
```

Sources: [scripts/bulk-process.py:156-171](), [capa/main.py:217-256]()

## Parallelism Options

The batch processing system offers three different methods for parallel execution:

```mermaid
flowchart TD
    A["get_capa_results()"] --> B["Batch Processing Method"]
    B --> C1["pmap()"]
    B --> C2["tmap()"]
    B --> C3["map()"]
    
    C1 --> D1["multiprocessing.Pool"]
    C2 --> D2["multiprocessing.pool.ThreadPool"]
    C3 --> D3["Sequential Processing"]
    
    D1 --> E["Best for CPU-intensive analysis"]
    D2 --> E2["Lower memory usage, shared memory"]
    D3 --> E3["Debugging or limited resources"]
```

1. **Multiprocessing** (default): Uses multiple OS processes for parallel execution
   - Best for CPU-bound analysis
   - Each process has a separate memory space
   - Default number of processes equals CPU count

2. **Threading**: Uses Python threads for parallel execution
   - Useful when memory is limited
   - All threads share the same memory space
   - Can be enabled with the `--no-mp` flag

3. **Sequential**: Processes files one at a time
   - Minimal resource usage
   - Used when `--parallelism 1` and `--no-mp` are specified

Sources: [scripts/bulk-process.py:177-188]()

## Error Handling

Batch processing includes robust error handling to ensure that failures in individual files don't stop the entire batch. The `get_capa_results` function captures errors for each file:

```python
def get_capa_results(args):
    # ...
    try:
        # capa analysis
        # ...
    except capa.main.ShouldExitError as e:
        return {"path": input_file, "status": "error", "error": str(e), "status_code": e.status_code}
    except Exception as e:
        return {
            "path": input_file,
            "status": "error",
            "error": f"unexpected error: {e}",
        }
```

Common errors that may be encountered include:
- Invalid file formats
- Corrupted files
- Unsupported architectures
- Memory limitations

Each error is reported in the output with details for later investigation.

Sources: [scripts/bulk-process.py:83-147]()

## Output Format

The batch processing output is a JSON document with file paths as keys and their analysis results as values:

```json
{
  "/path/to/sample1.exe": {
    "meta": {
      "timestamp": "2023-07-20T15:30:00",
      "version": "6.0.0",
      "sample": {
        "md5": "d41d8cd98f00b204e9800998ecf8427e",
        "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        "path": "/path/to/sample1.exe"
      },
      "analysis": {
        "format": "PE",
        "arch": "x86",
        "os": "windows",
        "extractor": "viv"
      }
    },
    "rules": {
      "create process": {
        "matches": { ... }
      },
      "encrypt data with RC4": {
        "matches": { ... }
      }
    }
  },
  "/path/to/sample2.exe": { ... }
}
```

Each file's result contains the same structure as the standard capa JSON output, with detailed information about matched capabilities and their locations in the file.

Sources: [scripts/bulk-process.py:205-215](), [capa/main.py:1001-1010]()

## Performance Considerations

### Memory Usage

When using multiprocessing, each process loads its own copy of:
- Rules database
- Feature extractors
- Engine components

This can lead to significant memory usage with high parallelism. If your system has limited memory, consider:

1. Reducing parallelism with the `-n` option
2. Using threading with `--no-mp` (shares memory between threads)
3. Processing files in smaller batches

### Optimizing Parallelism

The optimal parallelism factor depends on:
- Available CPU cores
- Available memory
- Storage performance (SSD vs. HDD)
- File sizes being analyzed

A good starting point is using the default (CPU count), then adjusting based on system performance.

### Profiling Performance

For performance testing, capa provides the `profile-time.py` script which can measure:
- Execution time (min/avg/max)
- Rule evaluation counts
- Memory usage

Example usage:
```
python scripts/profile-time.py --number 5 --repeat 3 /path/to/sample.exe
```

Sources: [scripts/profile-time.py:15-158]()

## Advanced Use Cases

### Analyzing Results

After batch processing, you can analyze the results to find patterns or specific capabilities across your dataset. Here's an example Python script to extract files with specific capabilities:

```python
import json

with open("batch_results.json", "r") as f:
    results = json.load(f)

# Find all samples with a specific capability
target_capability = "encrypt data with RC4"
matching_samples = []

for path, data in results.items():
    if "status" in data and data["status"] == "ok":
        if target_capability in data["ok"]["rules"]:
            matching_samples.append(path)

print(f"Found {len(matching_samples)} samples with {target_capability}:")
for sample in matching_samples:
    print(f" - {sample}")
```

### Integration with Other Capa Scripts

Capa includes other scripts that can be useful in batch analysis workflows:

1. **show-capabilities-by-function.py**: Shows capabilities grouped by function, helping to identify "complex functions" with multiple capabilities

```
python scripts/show-capabilities-by-function.py /path/to/interesting_sample.exe
```

2. **show-features.py**: Displays all features that capa extracts from a sample, useful for rule development

```
python scripts/show-features.py /path/to/interesting_sample.exe
```

You might use `bulk-process.py` to find interesting samples, then use these specialized scripts for deeper analysis.

Sources: [scripts/show-capabilities-by-function.py:16-177](), [scripts/show-features.py:16-320]()

## Troubleshooting

### Common Issues

1. **Memory Errors**: If you encounter "out of memory" errors:
   - Reduce parallelism with `-n` option
   - Use threading with `--no-mp`
   - Process smaller batches of files

2. **Slow Performance**: If batch processing is slower than expected:
   - Check disk I/O (using an SSD can significantly improve performance)
   - Ensure rules are cached (first run caches rules for subsequent runs)
   - Adjust parallelism to match system capabilities

3. **Error Messages**: If files fail to process:
   - Check the error messages in the output
   - Ensure the files are in supported formats
   - Verify the files are not corrupted

### Logging

When troubleshooting, enabling debug logging can provide valuable information:

```
python scripts/bulk-process.py -d /path/to/samples
```

This will show detailed information about each file being processed, any errors encountered, and performance metrics.

Sources: [capa/main.py:416-466](), [capa/helpers.py:75-76]()

## Conclusion

Batch processing in capa provides a powerful way to analyze multiple files efficiently. By leveraging parallel execution, it significantly reduces the time needed to process large collections of files while maintaining the detailed capability analysis that capa provides.

Key takeaways:
- Use `bulk-process.py` for analyzing multiple files
- Adjust parallelism based on your system's capabilities
- Use the output JSON for further analysis and integration with other tools
- Consider performance and memory usage when processing large batches

Sources: [scripts/bulk-process.py:16-228]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/flake8.ini](.github/flake8.ini)
- [.github/mypy/mypy.ini](.github/mypy/mypy.ini)
- [.github/pyinstaller/pyinstaller.spec](.github/pyinstaller/pyinstaller.spec)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/tag.yml](.github/workflows/tag.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [capa/features/extractors/ida/idalib.py](capa/features/extractors/ida/idalib.py)
- [capa/loader.py](capa/loader.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/detect_duplicate_features.py](scripts/detect_duplicate_features.py)
- [scripts/linter-data.json](scripts/linter-data.json)
- [scripts/setup-linter-dependencies.py](scripts/setup-linter-dependencies.py)
- [scripts/show-unused-features.py](scripts/show-unused-features.py)

</details>



This page describes the development process, tools, and infrastructure for contributing to the capa project. It covers the development environment setup, testing framework, continuous integration/deployment pipeline, and release process.

For information about creating custom rules, see [Writing Custom Rules](#2.3).

## Development Environment Setup

To begin contributing to capa, you'll need to set up your development environment:

1. Clone the repository:
   ```
   git clone https://github.com/mandiant/capa.git
   cd capa
   ```

2. Install development dependencies:
   ```
   pip install -r requirements.txt
   pip install -e ".[dev,build,scripts]"
   ```

3. Install pre-commit hooks:
   ```
   pre-commit install --hook-type pre-commit
   pre-commit install --hook-type pre-push
   ```

The pre-commit hooks automatically run code quality checks before commits and pushes, ensuring consistent code style and catching common issues early.

Sources: [pyproject.toml:118-152](), [.pre-commit-config.yaml:1-18]()

## Code Quality Tools

Capa employs several code quality tools to maintain high standards for its codebase:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| ruff | Fast Python linter | `.github/ruff.toml` |
| black | Code formatter | Line length: 120 |
| isort | Import sorter | Works with black profile |
| flake8 | Comprehensive linter | `.github/flake8.ini` |
| mypy | Type checking | `.github/mypy/mypy.ini` |
| deptry | Dependency checking | Configured in pyproject.toml |

These tools can be run manually using pre-commit:

```
# Run all tools
pre-commit run --all-files

# Run a specific tool
pre-commit run --all-files ruff
```

The configuration for these tools is defined in the project's `.pre-commit-config.yaml` file.

Sources: [.pre-commit-config.yaml:23-144](), [.github/flake8.ini:1-44](), [.github/mypy/mypy.ini:1-86](), [pyproject.toml:118-242]()

## Development Workflow

The following diagram illustrates the typical development workflow for contributing to capa:

```mermaid
flowchart TD
    subgraph "Developer Workflow"
        A["Fork Repository"] --> B["Clone Fork"]
        B --> C["Create Feature Branch"]
        C --> D["Make Changes"]
        D --> E["Run Pre-commit Hooks"]
        E --> F{Hooks Pass?}
        F -- No --> D
        F -- Yes --> G["Run Tests"]
        G --> H{Tests Pass?}
        H -- No --> D
        H -- Yes --> I["Commit and Push"]
        I --> J["Create Pull Request"]
        J --> K["Review Process"]
        K --> L{Approved?}
        L -- No --> D
        L -- Yes --> M["Merge to master"]
    end
```

### Typical Development Tasks

1. **Code changes** - Modify Python modules in the `capa/` directory
2. **Add tests** - Create or update tests in the `tests/` directory
3. **Update documentation** - Modify documentation files in `doc/` or comments
4. **Update CHANGELOG.md** - Add entries for new features or bug fixes

Sources: [.github/workflows/changelog.yml:1-48]()

## Testing Framework

Capa has a comprehensive testing framework using pytest. Tests are located in the `tests/` directory and are structured to validate different aspects of the codebase.

### Test Categories

1. **Unit tests** - Test individual components
2. **Integration tests** - Test interactions between components
3. **Feature extraction tests** - Test the extraction of features from binaries
4. **Platform-specific tests** - Test functionality on different platforms
5. **Backend-specific tests** - Test specific backends (IDA, Binary Ninja, Ghidra)

### Running Tests

```
# Run all tests
pytest -v tests/

# Run a specific test file
pytest -v tests/test_file.py

# Run fast tests (excludes slow backend-specific tests)
pre-commit run pytest-fast --all-files --hook-stage manual
```

Sources: [.github/workflows/tests.yml:118-124](), [.pre-commit-config.yaml:129-144]()

## Continuous Integration and Deployment

Capa uses GitHub Actions for CI/CD, ensuring code quality and automating the build and release process.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        PR["Pull Request"] --> CS["Code Style Checks"]
        PR --> RL["Rule Linter"]
        
        CS --> Tests
        RL --> Tests
        
        Tests --> BuildCheck["Build Check"]
        
        subgraph "Tests"
            BasicTests["Basic Tests\nPython 3.10-3.12\nLinux/Windows/macOS"]
            BinjaTests["Binary Ninja Tests"]
            GhidraTests["Ghidra Tests"]
            
            BasicTests --> BinjaTests
            BasicTests --> GhidraTests
        end
        
        subgraph "Release Flow"
            TagRelease["Tag Release"] --> BuildBinaries
            TagRelease --> PublishPyPI
            BuildBinaries --> UploadBinaries["Upload Binaries to GitHub"]
        end
    end
```

### CI Workflow

The CI workflow runs on every pull request and push to the master branch, performing the following steps:

1. **Code Style** - Runs ruff, black, isort, flake8, and mypy
2. **Rule Linting** - Validates rule format and content
3. **Tests** - Runs tests across multiple platforms and Python versions
4. **Backend Tests** - Tests integration with Binary Ninja and Ghidra
5. **Build Check** - Ensures capa can be built as a standalone executable

Sources: [.github/workflows/tests.yml:27-220]()

## Build System

Capa uses PyInstaller to create standalone executables for Windows, Linux, and macOS.

```mermaid
flowchart TD
    subgraph "Build Process"
        Source["Source Code"] --> Deps["Install Dependencies"]
        Deps --> GenCache["Generate Rule Cache"]
        GenCache --> PyInstaller["Run PyInstaller"]
        PyInstaller --> Test["Test Executable"]
        Test --> Package["Package Executable"]
        Package --> Upload["Upload to GitHub Release"]
    end
```

The build process is defined in `.github/pyinstaller/pyinstaller.spec` and automated via GitHub Actions in `.github/workflows/build.yml`.

Key features of the build:

1. **Rule caching** - Pre-generates a rule cache for faster startup
2. **Dependency bundling** - Includes all required dependencies
3. **Signature bundling** - Includes FLIRT signatures
4. **Cross-platform** - Builds for Windows, Linux, and macOS

Sources: [.github/workflows/build.yml:1-139](), [.github/pyinstaller/pyinstaller.spec:1-108]()

## Development Scripts

Capa includes several development scripts to assist with common tasks:

### Rule Development Scripts

- **detect_duplicate_features.py** - Identifies overlapping features in rules
- **show-unused-features.py** - Shows features extracted from binaries but not used in rules

```mermaid
flowchart LR
    subgraph "Rule Development Tools"
        Binary["Sample Binary"] --> Extractor["Feature Extractor"]
        Rules["Rule Set"] --> RuleParser["Rule Parser"]
        
        Extractor --> FeatList["Extracted Features"]
        RuleParser --> RuleFeat["Rule Features"]
        
        FeatList --> Comparison["Feature Comparison"]
        RuleFeat --> Comparison
        
        Comparison --> Unused["Unused Features"]
        Comparison --> Duplicates["Duplicate Features"]
    end
```

### Linter Setup Scripts

- **setup-linter-dependencies.py** - Sets up the rule linter dependencies by downloading data from the MITRE ATT&CK and MBC frameworks

Sources: [scripts/setup-linter-dependencies.py:1-203](), [scripts/detect_duplicate_features.py:1-101](), [scripts/show-unused-features.py:1-207]()

## Release Process

The release process for capa involves several automated steps:

1. **Version Bump** - Update version in `capa/version/__init__.py`
2. **CHANGELOG Update** - Document changes in `CHANGELOG.md`
3. **Create GitHub Release** - Tag and create a release on GitHub
4. **Automated Actions**:
   - Build binaries for Windows, Linux, and macOS
   - Publish package to PyPI
   - Tag the capa-rules repository with the same version

```mermaid
flowchart TD
    subgraph "Release Process"
        A["Update Version"] --> B["Update CHANGELOG"]
        B --> C["Create GitHub Release"]
        C --> D["GitHub Actions Triggered"]
        
        D --> E["Build Binaries"]
        D --> F["Publish to PyPI"]
        D --> G["Tag capa-rules Repo"]
        
        E --> H["Upload Binaries to Release"]
        F --> I["Package Available on PyPI"]
    end
```

### Package Publishing

Capa uses trusted publishing for PyPI deployment, ensuring secure releases.

Sources: [.github/workflows/publish.yml:1-43](), [.github/workflows/tag.yml:1-33]()

## Project Structure and Architecture

The capa project is organized into several key components:

```mermaid
classDiagram
    class Main {
        +main()
        +handle_common_args()
        +get_extractor_from_cli()
        +get_rules_from_cli()
    }
    
    class Loader {
        +get_extractor()
        +get_workspace()
        +collect_metadata()
    }
    
    class Features {
        <<namespace>>
    }
    
    class Extractors {
        <<namespace>>
    }
    
    class Rules {
        +RuleSet
        +Rule
        +get_rules()
    }
    
    class Engine {
        +match()
        +MatchResults
    }
    
    class Render {
        +ResultDocument
        +render_default()
        +render_json()
    }
    
    Main --> Loader : uses
    Loader --> Extractors : creates
    Loader --> Rules : loads
    Main --> Engine : runs matching
    Main --> Render : displays results
    Extractors --> Features : extracts
    Engine --> Rules : applies
    Engine --> Features : against
```

The primary development entrypoints are:

1. **Feature extractors** - Add support for new file formats or analysis backends
2. **Rules** - Define patterns to detect capabilities
3. **Renderers** - Format and present results
4. **CLI enhancements** - Improve the command-line interface

Sources: [capa/loader.py:1-677](), [pyproject.toml:20-108]()

## Development Standards

When contributing to capa, follow these standards:

1. **Code Style** - Follow PEP 8 with modifications defined in the linter configurations
2. **Documentation** - Document functions and classes with docstrings
3. **Testing** - Add tests for new functionality
4. **Backwards Compatibility** - Maintain compatibility or document breaking changes
5. **CHANGELOG** - Update the changelog with significant changes

The CI pipeline enforces many of these standards automatically.

Sources: [.github/workflows/changelog.yml:1-48](), [.pre-commit-config.yaml:1-144]()

## IDE Integration Development

For developing IDE integrations (IDA Pro, Binary Ninja, Ghidra), special considerations apply:

```mermaid
flowchart TD
    subgraph "IDE Integration Development"
        CapaCore["capa Core Library"] --> Extract["Feature Extraction"]
        Extract --> Match["Rule Matching"]
        Match --> Results["Result Document"]
        
        subgraph "IDE-Specific Components"
            Results --> Render["GUI Rendering"]
            Extract --> IDEExtract["IDE-Specific Extraction"]
            Render --> Annotations["Code Annotations"]
            Annotations --> Navigation["Result Navigation"]
            Navigation --> Analysis["Interactive Analysis"]
        end
    end
```

When developing IDE integrations:

1. **Import Handling** - Handle IDE-specific imports carefully (see `.github/mypy/mypy.ini`)
2. **Testing** - Create tests that can run without the IDE (when possible)
3. **Plugin Distribution** - Consider distribution mechanisms for the IDE plugin

Sources: [.github/mypy/mypy.ini:32-86](), [capa/features/extractors/ida/idalib.py:1-125]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/flake8.ini](.github/flake8.ini)
- [.github/pyinstaller/pyinstaller.spec](.github/pyinstaller/pyinstaller.spec)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/tag.yml](.github/workflows/tag.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [tests/fixtures.py](tests/fixtures.py)
- [tests/test_binja_features.py](tests/test_binja_features.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_result_document.py](tests/test_result_document.py)
- [tests/test_viv_features.py](tests/test_viv_features.py)

</details>



This page documents the comprehensive testing framework used by the capa project to ensure reliability and functionality across different platforms, Python versions, and feature extractors. The testing system combines pytest fixtures, sample binaries, and CI/CD workflows to validate capa's functionality.

## Overview

The capa testing framework is designed to verify multiple aspects of the project:

1. Feature extraction capabilities across different backends (Vivisect, Binary Ninja, Ghidra, etc.)
2. Rule matching functionality
3. Command-line interface operation
4. Result document generation and serialization
5. Integration with different analysis platforms

The framework uses pytest as its foundation and extends it with custom fixtures and utilities to simplify writing tests for capa's unique requirements.

Sources: [tests/fixtures.py:1-10](), [.github/workflows/tests.yml:1-10]()

## Testing Architecture

The following diagram illustrates the high-level architecture of the capa testing framework:

```mermaid
flowchart TD
    subgraph "Test Components"
        fixtures["Test Fixtures\n(fixtures.py)"]
        testData["Test Data\n(binaries, reports)"]
        testFiles["Test Files\n(test_*.py)"]
    end
    
    subgraph "CI/CD Integration"
        githubActions["GitHub Actions\n(tests.yml, build.yml)"]
        workflows["Test Workflows\n(fast, full, backend-specific)"]
    end
    
    subgraph "Verification Targets"
        features["Feature Extraction"]
        matching["Rule Matching"]
        cli["Command Line Interface"]
        integration["IDE Integrations"]
    end
    
    fixtures --> testFiles
    testData --> testFiles
    testFiles --> githubActions
    githubActions --> workflows
    
    workflows --> features
    workflows --> matching
    workflows --> cli
    workflows --> integration
```

Sources: [tests/fixtures.py:15-59](), [.github/workflows/tests.yml:84-124]()

## Fixture System

The core of capa's testing framework is its fixture system, which provides reusable components for test creation.

### Sample and Extractor Fixtures

These fixtures manage test sample files and create feature extractors for different backends:

```mermaid
classDiagram
    class "pytest.fixture" {
        <<decorator>>
    }
    
    class "sample()" {
        <<fixture>>
        Returns path to sample file
    }
    
    class "scope()" {
        <<fixture>>
        Returns function to extract features
    }
    
    class "SampleExtractors" {
        get_viv_extractor()
        get_pefile_extractor()
        get_binja_extractor()
        get_dnfile_extractor()
        get_cape_extractor()
        get_drakvuf_extractor()
        get_vmray_extractor()
        get_ghidra_extractor()
        get_binexport_extractor()
    }
    
    class "FeatureExtraction" {
        extract_global_features()
        extract_file_features()
        extract_function_features()
        extract_basic_block_features()
        extract_instruction_features()
        extract_process_features()
        extract_thread_features()
        extract_call_features()
    }
    
    "pytest.fixture" --> "sample()"
    "pytest.fixture" --> "scope()"
    "SampleExtractors" --> "FeatureExtraction"
    "sample()" --> "SampleExtractors"
    "scope()" --> "FeatureExtraction"
```

Sources: [tests/fixtures.py:99-227](), [tests/fixtures.py:557-753]()

### Fixture Function Examples

The `fixtures.py` file provides several key functions:

1. **Sample Resolution**: Functions like `get_data_path_by_name` and `resolve_sample` to locate test binaries
2. **Feature Extractors**: Functions like `get_viv_extractor`, `get_binja_extractor` to create extractors for each backend
3. **Feature Extraction**: Functions like `extract_function_features`, `extract_file_features` to extract features at different levels
4. **Test Helpers**: Functions such as `do_test_feature_presence`, `parametrize` to simplify test writing

Sources: [tests/fixtures.py:230-320](), [tests/fixtures.py:332-488]()

## Test Data Organization

The testing framework uses a collection of sample binaries for testing feature extraction:

```mermaid
flowchart LR
    subgraph "Test Data"
        direction TB
        binaries["Sample Binaries"]
        dynamicReports["Dynamic Analysis Reports"]
        
        binaries --> pe["PE Files\n(mimikatz.exe, etc.)"]
        binaries --> elf["ELF Files\n(7351f8a40c54.elf_, etc.)"]
        binaries --> dotnet[".NET Files\n(mixed-mode-64.exe, etc.)"]
        binaries --> shellcode["Shellcode\n(499c2a85f6e8.raw32, etc.)"]
        
        dynamicReports --> cape["CAPE Reports\n(.json.gz)"]
        dynamicReports --> drakvuf["DRAKVUF Reports\n(.log.gz)"]
        dynamicReports --> vmray["VMRay Reports\n(.zip)"]
    end
```

Sources: [tests/fixtures.py:332-487](), [tests/test_main.py:311-365]()

## Types of Tests

The testing framework supports various types of tests that validate different aspects of capa:

### Feature Presence Tests

These tests verify that feature extractors correctly identify specific features in binaries:

```mermaid
flowchart LR
    binary["Binary Sample"] --> extractor["Feature Extractor"]
    extractor --> features["Extracted Features"]
    features --> test["Test: Feature Present?"]
    test --> result{{"Pass/Fail"}}
    
    subgraph "Test Example"
        direction TB
        code["Test: mimikatz + API(CryptDestroyKey) = True"]
    end
```

Sources: [tests/fixtures.py:772-892](), [tests/test_viv_features.py:18-24]()

### Feature Count Tests

These tests verify that feature extractors extract the correct number of occurrences of a feature:

```mermaid
flowchart LR
    binary["Binary Sample"] --> extractor["Feature Extractor"]
    extractor --> features["Extracted Features"]
    features --> test["Test: Feature Count = Expected?"]
    test --> result{{"Pass/Fail"}}
```

Sources: [tests/test_viv_features.py:27-33](), [tests/test_binja_features.py:54-60]()

### Integration Tests

These tests verify the end-to-end functionality of capa, from binary analysis to result output:

```mermaid
flowchart LR
    binary["Binary Sample"] --> capa["capa main()"]
    capa --> results["Analysis Results"]
    results --> test["Test: Expected Output?"]
    test --> result{{"Pass/Fail"}}
```

Sources: [tests/test_main.py:29-37](), [tests/test_main.py:224-256]()

## CI/CD Pipeline Integration

The capa project employs GitHub Actions to automate testing across different environments:

```mermaid
flowchart TD
    pr["Pull Request"] --> cicd["CI/CD Pipeline"]
    
    subgraph "CI/CD Pipeline"
        direction TB
        code_style["Code Style Checks\n(ruff, black, isort, flake8)"]
        rule_linter["Rule Linter"]
        tests["Tests"]
        backend_tests["Backend-Specific Tests\n(Binary Ninja, Ghidra)"]
        build["Build Standalone Executables"]
    end
    
    cicd --> code_style
    cicd --> rule_linter
    cicd --> tests
    tests --> backend_tests
    cicd --> build
    
    subgraph "Test Matrix"
        direction TB
        os["Operating Systems\n(Ubuntu, Windows, macOS)"]
        python["Python Versions\n(3.10, 3.11, 3.12)"]
    end
    
    tests --> os
    tests --> python
```

Sources: [.github/workflows/tests.yml:84-220](), [.github/workflows/build.yml:16-103]()

## Running Tests Locally

### Basic Test Execution

To run the tests locally:

```bash
# Run all tests
pytest tests/

# Run a specific test file
pytest tests/test_main.py

# Run with verbose output
pytest -v tests/
```

### Fast Test Mode

For development purposes, you can run a subset of tests that execute quickly:

```bash
pre-commit run pytest-fast --all-files --hook-stage manual
```

This skips time-consuming backend tests while still verifying core functionality.

Sources: [.pre-commit-config.yaml:129-144](), [.github/workflows/tests.yml:118-123]()

## Test Framework Components

The following diagram shows how the test framework components map to actual code entities:

```mermaid
classDiagram
    class "fixtures.py" {
        get_viv_extractor()
        get_binja_extractor()
        get_pefile_extractor()
        get_dnfile_extractor()
        get_cape_extractor()
        get_drakvuf_extractor()
        extract_file_features()
        extract_function_features()
        parametrize()
        xfail()
    }
    
    class "pytest" {
        fixture
        mark.parametrize
        xfail
    }
    
    class "test_viv_features.py" {
        test_viv_features()
        test_viv_feature_counts()
    }
    
    class "test_binja_features.py" {
        test_binja_features()
        test_binja_feature_counts()
    }
    
    class "test_main.py" {
        test_main()
        test_main_single_rule()
        test_json_meta()
        test_main_dotnet()
    }
    
    class "test_result_document.py" {
        test_optional_node_from_capa()
        test_some_node_from_capa()
        test_json_to_rdoc()
    }
    
    "fixtures.py" <-- "test_viv_features.py"
    "fixtures.py" <-- "test_binja_features.py"
    "fixtures.py" <-- "test_main.py"
    "fixtures.py" <-- "test_result_document.py"
    "pytest" <-- "fixtures.py"
```

Sources: [tests/fixtures.py:15-95](), [tests/test_viv_features.py:18-33](), [tests/test_binja_features.py:43-60](), [tests/test_main.py:29-37]()

## Test Data and Feature Mapping

The following diagram shows how test samples map to feature extraction and capa capabilities:

```mermaid
flowchart TD
    subgraph "Test Samples"
        mimikatz["mimikatz.exe_"]
        kernel32["kernel32.dll_"]
        pma["Practical Malware Analysis\nSamples"]
        shellcode["499c2a85f6e8.raw32"]
        elf["7351f8a40c54.elf_"]
        dotnet["1c444ebeba24.exe_"]
        cape["d4690038.json.gz"]
    end
    
    subgraph "Feature Extractors"
        viv["VivisectFeatureExtractor"]
        pefile["PefileFeatureExtractor"]
        binja["BinjaFeatureExtractor"]
        ghidra["GhidraFeatureExtractor"]
        dnfile["DnfileFeatureExtractor"]
        capeExtractor["CapeExtractor"]
    end
    
    subgraph "Features Tested"
        api["API Features"]
        strings["String Features"]
        mnemonics["Mnemonic Features"]
        characteristics["Characteristic Features"]
        numbers["Number Features"]
        offsets["Offset Features"]
        imports["Import Features"]
        exports["Export Features"]
    end
    
    mimikatz --> viv & pefile & binja & ghidra
    kernel32 --> viv & pefile & binja & ghidra
    pma --> viv & pefile & binja & ghidra
    shellcode --> viv
    elf --> viv
    dotnet --> dnfile
    cape --> capeExtractor
    
    viv --> api & strings & mnemonics & characteristics & numbers & offsets & imports & exports
    pefile --> strings & imports & exports
    binja --> api & strings & mnemonics & characteristics & numbers & offsets & imports & exports
    ghidra --> api & strings & mnemonics & characteristics & numbers & offsets & imports & exports
    dnfile --> strings & characteristics
    capeExtractor --> api & strings
```

Sources: [tests/fixtures.py:332-487](), [tests/fixtures.py:772-912](), [tests/test_viv_features.py:18-33]()

## Writing Tests

To write a new test for capa, you typically:

1. Use the `fixtures.parametrize` decorator to create test cases with sample files, scopes, and features
2. Use the appropriate fixture functions for your test needs
3. Implement test assertions that verify expected functionality

Example test pattern:

```python
@fixtures.parametrize(
    "sample,scope,feature,expected",
    [
        # (sample_name, scope, feature_to_test, expected_result)
        ("mimikatz", "file", capa.features.common.String("SCardControl"), True),
    ],
    indirect=["sample", "scope"],
)
def test_my_features(sample, scope, feature, expected):
    fixtures.do_test_feature_presence(my_extractor_function, sample, scope, feature, expected)
```

Sources: [tests/test_viv_features.py:18-24](), [tests/test_binja_features.py:43-50]()

## Testing Context Manager

The framework provides a special context manager called `xfail` that helps manage tests that are expected to fail under certain conditions:

```mermaid
flowchart TD
    start["Test Execution"] --> condition{"Test expected\nto fail?"}
    condition -- "Yes" --> try["Try test block"]
    condition -- "No" --> try2["Try test block"]
    
    try --> exception{"Exception\noccurred?"}
    try2 --> exception2{"Exception\noccurred?"}
    
    exception -- "Yes" --> expected["Mark as xfail\n(expected failure)"]
    exception -- "No" --> unexpected["Raise RuntimeError\n(unexpected success)"]
    
    exception2 -- "Yes" --> unexpected2["Raise exception\n(unexpected failure)"]
    exception2 -- "No" --> expected2["Test passes"]
    
    expected --> end["End Test"]
    unexpected --> end
    unexpected2 --> end
    expected2 --> end
```

Sources: [tests/fixtures.py:61-96]()

This allows test authors to write tests that document known limitations or platform-specific behaviors.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/flake8.ini](.github/flake8.ini)
- [.github/pyinstaller/pyinstaller.spec](.github/pyinstaller/pyinstaller.spec)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/tag.yml](.github/workflows/tag.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [scripts/detect_duplicate_features.py](scripts/detect_duplicate_features.py)
- [scripts/linter-data.json](scripts/linter-data.json)
- [scripts/setup-linter-dependencies.py](scripts/setup-linter-dependencies.py)
- [scripts/show-unused-features.py](scripts/show-unused-features.py)

</details>



This document provides an overview of capa's Continuous Integration and Continuous Deployment (CI/CD) pipeline. It explains the automated workflows used for testing, building, and publishing capa, as well as the code quality controls in place to maintain high standards.

## Overview

The capa project employs a comprehensive CI/CD pipeline to ensure code quality, test functionality across multiple environments, and automate the release process. The pipeline is implemented using GitHub Actions workflows and consists of several key components as shown below.

```mermaid
flowchart TD
    PR["Pull Request"] --> CI["CI Workflow"]
    Push["Push to master"] --> CI
    Release["GitHub Release"] --> Build["Build Workflow"]
    Release --> Publish["Publish Workflow"]
    Release --> Tag["Tag Workflow"]
    
    subgraph "CI Process"
        CI --> CodeChecks["Code Quality Checks"]
        CI --> RuleLint["Rule Linting"]
        CI --> Tests["Test Suite"]
        Tests --> BinjaTests["Binary Ninja Tests"]
        Tests --> GhidraTests["Ghidra Tests"]
    end
    
    subgraph "Release Process"
        Build --> Executables["Standalone Executables"]
        Publish --> PyPI["PyPI Package"]
        Tag --> RulesTag["capa-rules Tag"]
    end
```

Sources: [.github/workflows/tests.yml](), [.github/workflows/build.yml](), [.github/workflows/publish.yml](), [.github/workflows/tag.yml]()

## CI Workflow

The primary CI workflow runs for all changes to the master branch and for pull requests. It ensures code quality and tests functionality across multiple environments.

### Triggers

The CI workflow is triggered by:
- Push to master branch
- Pull requests targeting master branch

It ignores changes to web and documentation content, specifically:
- Files in `web/` or `doc/` directories
- Any Markdown (`.md`) files

Sources: [.github/workflows/tests.yml:7-19]()

### Jobs and Execution Flow

The CI workflow consists of several jobs that run in sequence:

```mermaid
flowchart TD
    PR["Pull Request"] --> ChangelogFmt["changelog_format"]
    
    ChangelogFmt --> CodeStyle["code_style"]
    
    CodeStyle --> RuleLinter["rule_linter"]
    
    RuleLinter --> Tests["tests"]
    
    Tests --> BinjaTests["binja-tests"]
    Tests --> GhidraTests["ghidra-tests"]
    
    subgraph "Testing Steps"
        TestSetup["Setup Environment"] --> InstallDeps["Install Dependencies"]
        InstallDeps --> FastTests["Run Fast Tests"]
        FastTests --> AllTests["Run All Tests"]
    end
```

Sources: [.github/workflows/tests.yml:28-220]()

### Code Style Checks

The `code_style` job ensures adherence to formatting and style guidelines using several tools:

| Tool | Purpose | Configuration |
|------|---------|--------------|
| ruff | Fast Python linter | `.github/ruff.toml` |
| isort | Import sorting | Profile: black, line length: 120 |
| black | Code formatting | Line length: 120 |
| flake8 | Style guide enforcement | `.github/flake8.ini` |
| mypy | Static type checking | `.github/mypy/mypy.ini` |
| deptry | Dependency checking | Validates imports against dependencies |

These same tools are also available as pre-commit hooks for local development:

```bash
pre-commit install --hook-type pre-commit
pre-commit install --hook-type pre-push
```

Sources: [.github/workflows/tests.yml:39-64](), [.pre-commit-config.yaml:1-145]()

### Rule Linting

The `rule_linter` job checks capa rules for quality and correctness using a custom linting script located at `scripts/lint.py`. The linter validates rule syntax, formatting, and compatibility with the MITRE ATT&CK and MBC frameworks.

Sources: [.github/workflows/tests.yml:66-82](), [scripts/setup-linter-dependencies.py:1-203]()

### Testing

The `tests` job runs the test suite across multiple platforms and Python versions:

```mermaid
flowchart LR
    subgraph "Matrix"
        direction TB
        OS["Operating Systems"] --> Ubuntu["ubuntu-20.04"]
        OS --> Windows["windows-2019"]
        OS --> MacOS["macos-13"]
        
        Python["Python Versions"] --> Py310["3.10"]
        Python --> Py311["3.11"]
        Python --> Py312["3.12"]
    end
    
    Matrix --> FastTests["pytest-fast (80% of tests, 20% of time)"]
    FastTests --> AllTests["pytest tests/ (all tests)"]
```

Sources: [.github/workflows/tests.yml:84-123]()

### Specialized Tests

After the main tests complete, two specialized test jobs run:

1. **Binary Ninja Tests**
   - Tests the Binary Ninja integration
   - Uses a licensed copy of Binary Ninja
   - Only runs if Binary Ninja license is available

2. **Ghidra Tests**
   - Tests the Ghidra integration
   - Installs Ghidra and Ghidrathon plugin
   - Uses Ghidra headless analyzer

Sources: [.github/workflows/tests.yml:125-220]()

## Build Workflow

The build workflow creates standalone executables for different platforms using PyInstaller.

### Triggers

The build workflow runs on:
- Pull requests to master (for validation)
- Release events

Sources: [.github/workflows/build.yml:3-11]()

### Build Process

```mermaid
flowchart TD
    Trigger["PR or Release"] --> BuildMatrix["Build Matrix"]
    
    subgraph "BuildMatrix"
        Linux["Linux (ubuntu-20.04, Python 3.10)"]
        LinuxPy312["Linux (ubuntu-20.04, Python 3.12)"]
        Windows["Windows (windows-2019, Python 3.10)"]
        MacOS["MacOS (macos-13, Python 3.10)"]
    end
    
    BuildMatrix --> PyInstaller["PyInstaller with pyinstaller.spec"]
    PyInstaller --> TestExe["Test Executable with Sample Files"]
    TestExe --> UploadArtifact["Upload Artifact"]
    
    UploadArtifact --> TestRun["test_run Job"]
    TestRun --> ZipUpload["zip_and_upload Job (Release only)"]
    
    ZipUpload --> GHRelease["GitHub Release"]
```

The build process creates standalone executables for:
- Linux (standard and Python 3.12 version)
- Windows
- macOS

Each executable is tested with different sample files:
- PE files
- Shellcode
- ELF files
- CAPE reports

Sources: [.github/workflows/build.yml:16-139](), [.github/pyinstaller/pyinstaller.spec:1-108]()

## Publish Workflow

The publish workflow builds and uploads the Python package to PyPI.

### Triggers

The publish workflow runs on:
- Release events (published)

Sources: [.github/workflows/publish.yml:1-43]()

### PyPI Publishing

The workflow uses PyPI trusted publishing for secure uploads:

1. Builds the Python package using `build`
2. Uploads the package to PyPI using `pypa/gh-action-pypi-publish`

Sources: [.github/workflows/publish.yml:13-42]()

## Tag Workflow

The tag workflow creates a matching tag in the capa-rules repository when a new capa release is published.

### Triggers

The tag workflow runs on:
- Release events (published)

Sources: [.github/workflows/tag.yml:1-33]()

### Tagging Process

1. Checks out the capa-rules repository
2. Creates a tag matching the capa release tag
3. Pushes the tag to the capa-rules repository

This ensures that the capa-rules repository stays in sync with capa releases.

Sources: [.github/workflows/tag.yml:10-32]()

## Additional Workflows

### Changelog Enforcement

The changelog workflow enforces proper documentation of changes by requiring updates to the CHANGELOG.md file for pull requests:

1. Checks if the PR modifies CHANGELOG.md
2. If not, checks if the PR description contains the text "[x] No CHANGELOG update needed"
3. Requests changes if neither condition is met

Sources: [.github/workflows/changelog.yml:1-47]()

### Security Scorecard

The scorecard workflow runs the OSSF Security Scorecard to evaluate the project's supply chain security posture:

1. Analyzes the repository for security best practices
2. Uploads results to GitHub's code scanning dashboard
3. Publishes results to the OpenSSF REST API for display in the project's README

Sources: [.github/workflows/scorecard.yml:1-72]()

## Development Process Integration

The CI/CD pipeline integrates with the broader development process as follows:

```mermaid
flowchart TD
    Dev["Developer"] -->|"1. Create Branch"| LocalDev["Local Development"]
    LocalDev -->|"2. Run pre-commit hooks"| LocalTests["Local Testing"]
    LocalTests -->|"3. Create PR"| PR["Pull Request"]
    
    PR -->|"4. Triggers"| CI["CI Workflow"]
    CI -->|"5. Approval"| Merge["Merge to master"]
    
    Merge -->|"6. Create Release"| Release["GitHub Release"]
    
    Release -->|"7a. Triggers"| Build["Build Workflow"]
    Release -->|"7b. Triggers"| Publish["Publish Workflow"]
    Release -->|"7c. Triggers"| Tag["Tag Workflow"]
    
    Build -->|"8a. Upload"| Binaries["Standalone Executables"]
    Publish -->|"8b. Upload"| PyPI["PyPI Package"]
    Tag -->|"8c. Create"| RulesTag["capa-rules Tag"]
```

Sources: [.github/workflows/tests.yml](), [.github/workflows/build.yml](), [.github/workflows/publish.yml](), [.github/workflows/tag.yml](), [.pre-commit-config.yaml]()

## Environment Variables

The CI/CD pipeline uses several environment variables to control behavior:

| Variable | Purpose | Used In |
|----------|---------|---------|
| `CAPA_SAVE_WORKSPACE` | Save workspaces to speed up testing | tests.yml |
| `BN_SERIAL` | Binary Ninja serial for testing | tests.yml |
| `BN_LICENSE` | Binary Ninja license for testing | tests.yml |
| `GITHUB_TOKEN` | GitHub authentication | Multiple workflows |
| `CAPA_TOKEN` | Token for capa-rules repository access | tag.yml |

Sources: [.github/workflows/tests.yml:23-25](), [.github/workflows/tests.yml:127-129](), [.github/workflows/tag.yml:18-18]()

## Dependency Management

The pipeline ensures consistent dependency installation across all jobs:

```bash
pip install -r requirements.txt
pip install -e .[dev,scripts]  # For development and testing
pip install -e .[build]        # For building packages and executables
```

The use of explicit Python version pinning and dependency management ensures consistent behavior across all environments.

Sources: [.github/workflows/tests.yml:49-52](), [.github/workflows/build.yml:54-59](), [.github/workflows/publish.yml:25-29]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/flake8.ini](.github/flake8.ini)
- [.github/pyinstaller/pyinstaller.spec](.github/pyinstaller/pyinstaller.spec)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/changelog.yml](.github/workflows/changelog.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/tag.yml](.github/workflows/tag.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [scripts/capafmt.py](scripts/capafmt.py)
- [scripts/detect_duplicate_features.py](scripts/detect_duplicate_features.py)
- [scripts/lint.py](scripts/lint.py)
- [scripts/linter-data.json](scripts/linter-data.json)
- [scripts/setup-linter-dependencies.py](scripts/setup-linter-dependencies.py)
- [scripts/show-unused-features.py](scripts/show-unused-features.py)

</details>



This guide outlines the process for contributing to the capa project, covering development setup, code style requirements, testing procedures, and how to submit changes. For information about the capa rule system and its components, see [Rule System](#2).

## Table of Contents

- [Development Environment Setup](#development-environment-setup)
- [Code Style and Formatting](#code-style-and-formatting)
- [Testing](#testing)
- [Continuous Integration](#continuous-integration)
- [Pull Request Workflow](#pull-request-workflow)
- [Changelog Requirements](#changelog-requirements)
- [Rule Contributions](#rule-contributions)
- [Common Contribution Tasks](#common-contribution-tasks)

## Development Environment Setup

### Prerequisites

- Python 3.10 or newer (3.12 recommended for best performance)
- Git
- For rule development: sample files to test against

### Installation for Development

```bash
# Clone the repository
git clone https://github.com/mandiant/capa.git
cd capa

# Install dependencies and development requirements
pip install -r requirements.txt
pip install -e .[dev,scripts]

# Install pre-commit hooks (recommended)
pre-commit install --hook-type pre-commit
pre-commit install --hook-type pre-push
```

Sources: [.pre-commit-config.yaml:1-145]()

## Contribution Workflow

The general workflow for contributing to capa follows these steps:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Make Changes"]
    C --> D["Run Pre-commit Hooks"]
    D --> E["Test Changes Locally"]
    E --> F["Update CHANGELOG.md"]
    F --> G["Submit Pull Request"]
    G --> H["Address CI Feedback"]
    H --> I["Code Review"]
    I --> J["Merge"]
```

Sources: [.github/workflows/tests.yml:1-221](), [.github/workflows/changelog.yml:1-48]()

## Code Style and Formatting

Capa enforces strict code style and formatting rules through automated tools and pre-commit hooks.

### Python Code Style

The project uses several tools to maintain code quality:

| Tool | Purpose | Command |
|------|---------|---------|
| ruff | Fast linting | `pre-commit run ruff` |
| isort | Import sorting | `pre-commit run isort` |
| black | Code formatting | `pre-commit run black` |
| flake8 | Additional linting | `pre-commit run flake8` |
| mypy | Type checking | `pre-commit run mypy` |
| deptry | Dependency checking | `pre-commit run deptry` |

Run all checks at once:

```bash
pre-commit run --all-files
```

Sources: [.pre-commit-config.yaml:23-126](), [.github/workflows/tests.yml:39-64]()

### Rule Format and Style

For capa rules, follow these style guidelines:

1. Use the rule formatter to ensure consistent styling:

```bash
python scripts/capafmt.py -i path/to/rule.yml
```

2. Rules should adhere to specific format requirements:
   - Rule names should start with lowercase letters
   - Filenames should match the rule name (lowercase with hyphens)
   - End files with a single empty line
   - Use double quotes for strings

Run the rule linter to check for style and structural issues:

```bash
python scripts/lint.py path/to/rule.yml
```

Sources: [scripts/capafmt.py:1-84](), [scripts/lint.py:85-145](), [scripts/lint.py:961-1016]()

## Testing

### Running Tests

```bash
# Run all tests
pytest -v tests/

# Run a quick subset of tests for faster development
pre-commit run pytest-fast --all-files --hook-stage manual
```

When adding new features, ensure they have corresponding tests.

### Test Coverage

- **Code changes**: Should include unit tests in the `tests/` directory
- **Rule changes**: Must include example hashes in the `examples` field that demonstrate the rule matches

Sources: [.pre-commit-config.yaml:128-144](), [.github/workflows/tests.yml:84-124]()

## Continuous Integration

The CI/CD pipeline validates all contributions through GitHub Actions:

```mermaid
flowchart TD
    PR["Pull Request"] --> Checks
    
    subgraph Checks["CI Checks"]
        A["Changelog Format\nVerify CHANGELOG.md updated"] 
        B["Code Style\nruff/isort/black/flake8/mypy"] 
        C["Rule Linter\nscripts/lint.py"] 
        D["Tests\nOn multiple Python versions & OSes"] 
        E["Binary Ninja Tests\nOptional integration tests"] 
        F["Ghidra Tests\nOptional integration tests"] 
    end
    
    Checks --> Build["Build Verification\nbuild.yml"]
    Build --> Result["All Checks Pass"]
```

Sources: [.github/workflows/tests.yml:28-221](), [.github/workflows/build.yml:16-104]()

## Pull Request Workflow

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting locally
5. Update the CHANGELOG.md
6. Submit a pull request to the main repository
7. Address any feedback from CI or reviewers

### Pull Request Checklist

- [ ] Code follows style guidelines
- [ ] Tests pass locally
- [ ] New features have tests
- [ ] CHANGELOG.md updated (or PR description contains `[x] No CHANGELOG update needed`)
- [ ] Documentation updated if necessary

Sources: [.github/workflows/changelog.yml:1-48]()

## Changelog Requirements

For all non-trivial changes, update the `CHANGELOG.md` file:

1. Add your change under the "master (unreleased)" section
2. Use consistent formatting (bullet points with `- `)
3. Briefly describe the change

For changes that don't require a changelog entry (e.g., documentation updates), add this to your PR description:
```
[x] No CHANGELOG update needed
```

Sources: [.github/workflows/changelog.yml:22-41]()

## Rule Contributions

### Rule Structure and Requirements

```mermaid
flowchart TD
    Rule["capa rule (YAML)"] --> Meta["meta:"]
    Rule --> Features["features:"]
    
    Meta --> Required["Required Fields:
    - name (lowercase)
    - namespace
    - scopes.static
    - scopes.dynamic
    - authors
    - examples"]
    
    Meta --> Optional["Optional Fields:
    - description
    - att&ck
    - mbc
    - references"]
    
    Features --> Logic["Logic Statements:
    - and
    - or
    - not
    - optional
    - some"]
    
    Features --> FeatureTypes["Feature Types:
    - string
    - api
    - number
    - regex
    - characteristic
    - etc."]
```

### Rule Validation Process

1. **Write the rule**: Create a YAML file following the required structure
2. **Add examples**: Include at least one example hash:offset where the capability is found
3. **Lint the rule**: Run `python scripts/lint.py path/to/rule.yml`
4. **Format the rule**: Run `python scripts/capafmt.py -i path/to/rule.yml`
5. **Test the rule**: Run `capa -d` against your example samples
6. **Check for duplication**: Use `python scripts/detect_duplicate_features.py rules/ path/to/rule.yml`

Common rule linting checks:

| Check | Description |
|-------|-------------|
| Name casing | Rule name should start with lowercase |
| Filename match | Filename should match rule name |
| Namespace | Rule should have appropriate namespace matching its location |
| Scopes | Rule needs both static and dynamic scopes |
| Authors | Rule needs authors listed |
| Examples | Rule needs at least one example hash |
| Format | Rule should follow consistent formatting |

Sources: [scripts/lint.py:60-811](), [scripts/detect_duplicate_features.py:1-102]()

## Common Contribution Tasks

### Adding a New Lint Check

1. Create a new class that inherits from `Lint` in `scripts/lint.py`
2. Implement the `check_rule` method
3. Add your lint to the appropriate list (NAME_LINTS, META_LINTS, etc.)

### Updating Rule Dependencies for Linting

Update the MITRE ATT&CK and MBC data used for rule linting:

```bash
python scripts/setup-linter-dependencies.py
```

This updates `scripts/linter-data.json` with the latest techniques.

### Finding Unused Features

Identify features in samples that don't have corresponding detection rules:

```bash
python scripts/show-unused-features.py path/to/sample
```

This helps identify opportunities for new rules.

Sources: [scripts/setup-linter-dependencies.py:1-204](), [scripts/show-unused-features.py:1-208]()

## Release Process

Releases are managed by the project maintainers through GitHub Actions:

1. Maintainers create a GitHub Release
2. GitHub Actions automatically:
   - Build standalone executables for Windows, Linux and macOS
   - Upload artifacts to the Release page
   - Publish the package to PyPI
   - Tag the capa-rules repository with the same version

Sources: [.github/workflows/build.yml:105-139](), [.github/workflows/publish.yml:1-43](), [.github/workflows/tag.yml:1-33]()