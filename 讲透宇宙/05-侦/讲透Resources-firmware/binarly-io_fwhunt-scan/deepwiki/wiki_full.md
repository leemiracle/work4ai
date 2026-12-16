# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fwhunt_scan/__init__.py](fwhunt_scan/__init__.py)

</details>



`fwhunt-scan` is a specialized toolkit designed for UEFI firmware analysis and security vulnerability scanning using [FwHunt rules](https://github.com/binarly-io/fwhunt) [README.md:9-11](). The library provides programmatic interfaces and command-line utilities to parse complex firmware images, extract executable modules, disassemble UEFI binaries via `rizin`, and evaluate them against declarative security rules.

The core public exports of the package are structured around three primary abstractions exposed in `fwhunt_scan/__init__.py`: `UefiExtractor`, `UefiAnalyzer`, and `UefiScanner` [fwhunt_scan/__init__.py:12-21]().

---

## High-Level Architecture

The execution pipeline of `fwhunt-scan` follows a modular workflow: firmware images or individual PE/TE modules are ingested, parsed into discrete binary sections, analyzed for architectural features and services, and finally scanned against rule sets.

```mermaid
graph TD
    FirmwareInput[""Firmware Image or Module""] --> Extractor[""UefiExtractor fwhunt_scan/uefi_extractor.py""]
    Extractor --> Binaries[""UefiBinary fwhunt_scan/uefi_extractor.py""]
    Binaries --> Analyzer[""UefiAnalyzer fwhunt_scan/uefi_analyzer.py""]
    Analyzer --> Engine[""rizin / rzpipe Engine""]
    Analyzer --> Disassembly[""Disassembly & Metadata""]
    Disassembly --> Scanner[""UefiScanner fwhunt_scan/uefi_scanner.py""]
    RuleInput[""YAML Rule""] --> Rule[""UefiRule fwhunt_scan/uefi_scanner.py""]
    Rule --> Scanner
    Scanner --> MatchResult[""Match Results & Detections""]
```
Sources: [README.md:36-47](), [fwhunt_scan/__init__.py:7-20]()

The architecture relies heavily on the underlying `rizin` framework (version `0.6.2`) for binary analysis, symbol resolution, and ESIL-based emulation [README.md:15](). 

---

## Child Pages & Core Subsystems

This documentation is organized into parent and child pages covering specific layers of the codebase:

- **[Getting Started & Installation](#1.1)** — Covers package installation via `pip` or `setup.py`, the external `rizin v0.6.2` dependency, requirements, Docker container usage, and basic CLI execution examples [README.md:1-88]().
- **[Python API Usage](#1.2)** — Details programmatic consumption of `UefiAnalyzer` (supporting `image_path` and raw byte `blob` inputs), `UefiRule` parsing, and `UefiScanner` execution using context managers [README.md:89-135]().

Sources: [README.md:1-135](), [fwhunt_scan/__init__.py:1-21]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [mypy.ini](mypy.ini)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope
This page covers the prerequisites, installation procedures, containerized deployment, and initial command-line interface (CLI) examples for `fwhunt-scan`. It outlines how to set up the required external binary analysis engine (`rizin`), install Python package dependencies via `pip` or `setup.py` [README.md:17-30] [setup.py:1-17], configure Docker environments [README.md:49-88], and execute basic module analysis or rule scanning tasks [README.md:32-47].

---

## Prerequisites and External Dependencies
`fwhunt-scan` relies heavily on binary disassembler tooling and specific Python libraries to process UEFI firmware modules and containers.

### Rizin Disassembler
The primary analysis backend requires **rizin (v0.6.2)** [README.md:13-16]. Rizin must be installed on the host system or compiled within the container environment so that `rzpipe` can communicate with it during binary analysis.

### Python Requirements
Python dependencies are managed via `requirements.txt` [requirements.txt:1-6] and integrated into `setup.py` [setup.py:3-4]:
* `click>=7`: CLI framework for `fwhunt_scan_analyzer.py` [requirements.txt:1]
* `rzpipe==0.4.0`: Python pipe wrapper for interacting with the rizin analysis engine [requirements.txt:2]
* `pyyaml~=6.0.1`: Parsing engine for FwHunt YAML rules [requirements.txt:3]
* `shared_memory38`: Shared memory support for Python versions >= 3.6 and < 3.8 [requirements.txt:4]
* `uefi_firmware>=1.10`: Firmware volume parsing and module extraction [requirements.txt:5]

```mermaid
graph TD
    sub5[""External Tool""]
    sub5 -->|Requires| node1[""rizin v0.6.2""]
    node1 -->|Interfaced via| node2[""rzpipe==0.4.0 [requirements.txt:2]""]
    
    sub6[""Python Packaging""]
    sub6 -->|Configured in| node3[""setup.py [setup.py:1-46]""]
    node3 -->|Reads| node4[""requirements.txt [requirements.txt:1-6]""]
    node4 -->|Includes| node2
    node4 -->|Includes| node5[""click>=7 [requirements.txt:1]""]
    node4 -->|Includes| node6[""pyyaml~=6.0.1 [requirements.txt:3]""]
    node4 -->|Includes| node7[""uefi_firmware>=1.10 [requirements.txt:5]""]
```
*Sources: [README.md:13-16](), [requirements.txt:1-5](), [setup.py:1-46]()*

---

## Installation Methods

### 1. Installation via PyPI
To install the latest stable release of `fwhunt-scan` from PyPI using `pip` (supported on Python 3.6 and above) [README.md:19-23]:
```bash
python -m pip install fwhunt-scan
```

### 2. Manual Installation from Source
To install the package manually from the source repository [README.md:25-30]:
```bash
git clone https://github.com/binarly-io/fwhunt-scan.git
cd fwhunt-scan
python setup.py install
```
The setup routine registers package data such as type stubs (`py.typed`, `.pyi` files) [setup.py:30-44] and exposes the entrypoint scripts `fwhunt_scan_analyzer.py` and `fwhunt_scan_docker.py` [setup.py:45].

```mermaid
graph TD
    node1[""git clone repository""] --> node2[""python setup.py install [README.md:28-30]""]
    node2 --> node3[""setuptools.setup [setup.py:9-46]""]
    node3 --> node4[""Install requirements.txt [setup.py:3-4]""]
    node3 --> node5[""Register scripts [setup.py:45]""]
    node3 --> node6[""Install package data & stubs [setup.py:30-44]""]
```
*Sources: [README.md:25-30](), [setup.py:1-46]()*

---

## Docker Usage
If you prefer not to manage host-level Python packages and rizin installations, you can utilize the Docker container.

### Building the Image Locally
```bash
docker build -t fwhunt_scan .
```
Alternatively, pull the prebuilt image from the GitHub Container Registry (`ghcr`) [README.md:53-59].

### Running via Docker CLI
Mount modules or rules into the container via volume flags (`-v`) [README.md:61-75]:
```bash
# Analyze an EFI module
docker run --rm -it -v {module_path}:/tmp/image:ro fwhunt_scan analyze-module /tmp/image

# Scan firmware image with specified FwHunt rule
docker run --rm -it -v {module_path}:/tmp/image:ro -v {rule_path}:/tmp/rule.yml:ro fwhunt_scan scan-firmware /tmp/image -r /tmp/rule.yml
```

### Using the Docker Orchestration Script
Host-side orchestration is automated via `fwhunt_scan_docker.py` (registered in `setup.py:45`) [README.md:77-88]:
```bash
python3 fwhunt_scan_docker.py analyze-module {module_path}
python3 fwhunt_scan_docker.py scan-firmware -r {rule_path} {firmware_path}
```

*Sources: [README.md:49-88](), [setup.py:45]*

---

## Quick CLI and Programmatic Examples

### Command-Line Examples
Analyze or scan individual modules and full firmware binaries using `fwhunt_scan_analyzer.py` [README.md:34-47]:
```bash
# Analyze a single module
python3 fwhunt_scan_analyzer.py analyze-module {image_path} -o out.json

# Scan a single module with a rule
python3 fwhunt_scan_analyzer.py scan-module --rule {rule_path} {image_path}

# Scan an entire firmware image with multiple rules
python3 fwhunt_scan_analyzer.py scan-firmware -r rules/BRLY-2021-001.yml -r rules/BRLY-2021-004.yml test/fw.bin
```

### Programmatic Usage
You can integrate analysis and rule scanning directly into Python code using `UefiAnalyzer` and `UefiScanner` [README.md:89-135]:
```python
from fwhunt_scan import UefiAnalyzer, UefiRule, UefiScanner

# Context manager usage for file paths
with UefiAnalyzer(image_path=module_path) as uefi_analyzer:
    print(uefi_analyzer.get_summary())

# Scanning rules programmatically
uefi_rules = [UefiRule(rule1_yaml), UefiRule(rule2_yaml)]
scanner = UefiScanner(uefi_analyzer, uefi_rules)
scan_results = scanner.result
```

*Sources: [README.md:32-135]()*

---

# Page: Python API Usage

# Python API Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fwhunt_scan/__init__.py](fwhunt_scan/__init__.py)

</details>



## Purpose and Scope

This page documents the programmatic Python API provided by the `fwhunt-scan` library. It covers public module exports, initialization and lifecycle management of `UefiAnalyzer` using both file paths and memory blobs, the context manager pattern, and how to instantiate `UefiRule` objects to run scans via `UefiScanner`.

Sources: `README.md:89-136` [README.md:89-135](), `fwhunt_scan/__init__.py:1-22` [fwhunt_scan/__init__.py:1-21]()

---

## Public Exports (`fwhunt_scan/__init__.py`)

The root package `fwhunt_scan` exposes core classes for firmware analysis, binary extraction, rule parsing, and scanning through `fwhunt_scan/__init__.py`. 

### Exported Classes and Exceptions

* `UefiAnalyzer` & `UefiAnalyzerError`: Defined in `uefi_analyzer.py`, used for analyzing UEFI binaries and modules [fwhunt_scan/__init__.py:7]().
* `UefiBinary` & `UefiExtractor`: Defined in `uefi_extractor.py`, used for parsing firmware images and volumes [fwhunt_scan/__init__.py:8]().
* `UefiRule`, `UefiScanner` & `UefiScannerError`: Defined in `uefi_scanner.py`, used for managing FwHunt rules and executing scans [fwhunt_scan/__init__.py:9]().
* `TerseExecutableParser`: Defined in `uefi_te.py`, used for parsing TE binaries [fwhunt_scan/__init__.py:10]().

```mermaid
graph TD
    subg["fwhunt_scan/__init__.py"]
    Init["fwhunt_scan"] --> UA["UefiAnalyzer / UefiAnalyzerError"]
    Init --> UE["UefiBinary / UefiExtractor"]
    Init --> US["UefiRule / UefiScanner / UefiScannerError"]
    Init --> TE["TerseExecutableParser"]
    
    UA -.-> UA_File["uefi_analyzer.py"]
    UE -.-> UE_File["uefi_extractor.py"]
    US -.-> US_File["uefi_scanner.py"]
    TE -.-> TE_File["uefi_te.py"]

    style Init fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Public package exports mapped to their underlying implementation files.*

Sources: `fwhunt_scan/__init__.py:7-21` [fwhunt_scan/__init__.py:7-21]()

---

## Firmware Analysis with `UefiAnalyzer`

The `UefiAnalyzer` class wraps the underlying analysis engine (powered by rizin/rzpipe). It accepts either a file path (`image_path`) or raw binary data (`blob`) for platforms supporting shared memory blobs [README.md:96-120]().

### Initialization Patterns

1. **Explicit Lifecycle Management**: Instantiating `UefiAnalyzer` directly and calling `.close()` when finished [README.md:99-101]().
2. **Context Manager Pattern (Recommended)**: Using Python's `with` statement to automatically manage resource cleanup [README.md:108-110]().
3. **Blob-based Analysis**: Passing raw bytes via the `blob` parameter on supported platforms (such as Linux) [README.md:118-120]().

```python
from fwhunt_scan import UefiAnalyzer

# Context manager with image path
with UefiAnalyzer(image_path=module_path) as uefi_analyzer:
    summary = uefi_analyzer.get_summary()
    print(summary)

# Context manager with raw blob (Linux)
with UefiAnalyzer(blob=data) as uefi_analyzer:
    summary = uefi_analyzer.get_summary()
```

Sources: `README.md:96-120` [README.md:96-120]()

---

## Rule Scanning Subsystem (`UefiRule` & `UefiScanner`)

To scan analyzed UEFI modules against FwHunt rules, rules must first be instantiated as `UefiRule` objects using YAML rule definitions. These are then combined with a prepared `UefiAnalyzer` instance inside a `UefiScanner` [README.md:125-135]().

### Scanning Workflow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant UA as "UefiAnalyzer"
    participant UR as "UefiRule"
    participant US as "UefiScanner"

    User->>UA: UefiAnalyzer(image_path=module_path)
    User->>UR: UefiRule(rule_yaml_content)
    User->>US: UefiScanner(uefi_analyzer, [uefi_rules])
    US--->User: scanner.result
    User->>UA: close() / __exit__()
```
*Figure 2: Sequence of object creation and scanner execution using the Python API.*

### Example Code

```python
from fwhunt_scan import UefiAnalyzer, UefiRule, UefiScanner

uefi_analyzer = UefiAnalyzer(module_path)

# rule1 and rule2 contain YAML rule definitions
uefi_rules = [UefiRule(rule1), UefiRule(rule2)]

scanner = UefiScanner(uefi_analyzer, uefi_rules)
scan_results = scanner.result
```

Sources: `README.md:125-136` [README.md:125-135]()

---

# Page: Core Analysis Engine

# Core Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_analyzer.py](fwhunt_scan/uefi_analyzer.py)
- [fwhunt_scan/uefi_extractor.py](fwhunt_scan/uefi_extractor.py)

</details>



The Core Analysis Engine is responsible for processing UEFI firmware binaries, parsing their internal structure, disassembling code via `rizin`, and extracting high-level semantic information such as Boot Services, Runtime Services, Protocols, NVRAM variables, and SMM handlers. The pipeline bridges raw firmware images or binary blobs into structured program representations used by the rule-scanning subsystem [fwhunt_scan/uefi_analyzer.py:58-107](), [fwhunt_scan/uefi_extractor.py:57-87]().

## Pipeline Architecture Overview

```mermaid
graph TD
    sub-image["Firmware Image / Blob"] --> extractor["UefiExtractor\nfwhunt_scan/uefi_extractor.py"]
    extractor -->|UefiBinary objects| analyzer["UefiAnalyzer\nfwhunt_scan/uefi_analyzer.py"]
    analyzer -->|Disassembly & Parsing| rizin["Rzin / rzpipe Engine"]
    analyzer -->|TE Headers| teParser["TerseExecutableParser\nfwhunt_scan/uefi_te.py"]
    analyzer -->|Service Tables| tables["Service Offset Tables\nfwhunt_scan/uefi_tables.py"]
    analyzer -->|SMM Analysis| smm["SMM / SMI Analysis\nfwhunt_scan/uefi_smm.py"]
```
Sources: [fwhunt_scan/uefi_analyzer.py:58-102](), [fwhunt_scan/uefi_extractor.py:57-87]()

## Data Flow and Code Entity Mapping

```mermaid
graph LR
    input["Firmware Binary"] -->|uefi_firmware.search_firmware_volumes| extractor[UefiExtractor]
    extractor -->|UefiBinary.content| analyzer[UefiAnalyzer]
    analyzer -->|rzpipe.open| rz[Rzin Engine]
    analyzer -->|TerseExecutableParser| te[uefi_te.py]
    analyzer -->|uefi_smm.py| smmi[SmiHandler Detection]
```
Sources: [fwhunt_scan/uefi_analyzer.py:61-106](), [fwhunt_scan/uefi_extractor.py:135-150]()

## 2.1. UefiAnalyzer

The `UefiAnalyzer` class (`fwhunt_scan/uefi_analyzer.py`) serves as the primary interface for binary analysis, utilizing `rzpipe` to interact with the `rizin` reverse engineering framework. It accepts either a filesystem path (`image_path`) or an in-memory byte `blob` (leveraging Python's `multiprocessing.shared_memory` on Linux). Through properties such as `info`, `strings`, `sections`, `functions`, and `insns`, it exposes binary characteristics and disassembly metadata [fwhunt_scan/uefi_analyzer.py:58-107]().

For a comprehensive deep dive into `rzpipe` integration, shared memory blobs, and analyzer properties, see [UefiAnalyzer](#2.1).

### 2.1.1. Services, Protocols and NVRAM Extraction
`UefiAnalyzer` reconstructs UEFI architectural constructs by analyzing ESIL (Evaluable Strings Intermediate Language) expressions and instruction streams. It recovers Boot Services (`g_bs`), Runtime Services (`g_rt`), PEI services, PPIs, protocols, protocol GUIDs, and NVRAM variables by inspecting service table offsets and cross-references [fwhunt_scan/uefi_analyzer.py:109-133]().

For details on service recovery mechanisms, see [UefiAnalyzer](#2.1).

### 2.1.2. SMM / SMI Handler Analysis
System Management Mode (SMM) and Software SMI (System Management Interrupt) handlers are analyzed via helper modules like `uefi_smm.py`. The engine detects System Management Save State (SMST) pointers, root software SMI handlers, and nested child SW SMI handlers to uncover potential SMM privilege escalation vectors [fwhunt_scan/uefi_analyzer.py:19-37]().

For details on SMM analysis routines, see [UefiAnalyzer](#2.1).

Sources: [fwhunt_scan/uefi_analyzer.py:19-133]()

## 2.2. UefiExtractor and Firmware Image Parsing

The `UefiExtractor` class (`fwhunt_scan/uefi_extractor.py`) parses UEFI firmware volumes using the `uefi_firmware` library. It searches for firmware volume headers (`_FVH`), parses volume components recursively, handles compressed sections, and extracts individual UEFI modules into `UefiBinary` objects based on target file GUIDs and type classifications (`.sec`, `.pei.core`, `.dxe`, `.smm`, etc.) [fwhunt_scan/uefi_extractor.py:8-168]().

For detailed coverage of firmware volume parsing, `UefiBinary` attributes, volume GUID mapping, and module extraction workflows, see [UefiExtractor and Firmware Image Parsing](#2.2).

Sources: [fwhunt_scan/uefi_extractor.py:8-168]()

## 2.3. Binary Formats, Tables and Utilities

UEFI modules frequently employ Terse Executable (`.te`) headers instead of standard PE/COFF. The engine implements a specialized TE parser (`TerseExecutableParser` in `uefi_te.py`) to handle section alignments and header translations. Additionally, `uefi_tables.py` and `uefi_types.py` supply service offset tables (e.g., `EFI_BOOT_SERVICES_64_BIT`, `OFFSET_TO_SERVICE`) and structured type definitions (`UefiProtocol`, `NvramVariable`, `SmiHandler`), while `uefi_utils.py` provides shared utility helpers [fwhunt_scan/uefi_analyzer.py:21-38](), [fwhunt_scan/uefi_te.py]().

For full specifications on TE parsing, service offset mappings, and utility functions, see [Binary Formats, Tables and Utilities](#2.3).

Sources: [fwhunt_scan/uefi_analyzer.py:21-38](), [fwhunt_scan/uefi_te.py]()

---
Sources: [fwhunt_scan/uefi_analyzer.py:1-133](), [fwhunt_scan/uefi_extractor.py:1-168]()

---

# Page: UefiAnalyzer

# UefiAnalyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_analyzer.py](fwhunt_scan/uefi_analyzer.py)

</details>



## Purpose and Scope

The `UefiAnalyzer` class, defined in `fwhunt_scan/uefi_analyzer.py`, serves as the core binary analysis engine for UEFI firmware modules within `fwhunt-scan`. It wraps the `rizin` reverse engineering framework via `rzpipe` to parse executable headers, analyze control flow, extract functions, instructions, and sections, and support higher-level protocol and service extraction [fwhunt_scan/uefi_analyzer.py:58-107]().

This is a parent page providing a high-level architectural overview of `UefiAnalyzer`. For detailed breakdowns of specific sub-systems, refer to the child pages:
- For service, protocol, and NVRAM extraction, see [Services, Protocols and NVRAM Extraction](#2.1.1).
- For SMM and SMI handler detection, see [SMM / SMI Handler Analysis](#2.1.2).

---

## Rzpipe and Rizin Integration

`UefiAnalyzer` accepts either a file path (`image_path`) or a raw byte sequence (`blob`) upon initialization [fwhunt_scan/uefi_analyzer.py:61-66](). It manages interaction with `rizin` through the `rzpipe` interface [fwhunt_scan/uefi_analyzer.py:69-106]().

When operating on a raw `blob` in Linux environments, `UefiAnalyzer` utilizes Python's `multiprocessing.shared_memory` to instantiate a shared memory segment (`shm://`), allowing `rizin` to open the memory region efficiently without writing temporary files to disk [fwhunt_scan/uefi_analyzer.py:40-46, 87-95](). If the binary header starts with `MZ` or `VZ`, an automatic analysis pass (`aaaa`) is triggered in `rizin` [fwhunt_scan/uefi_analyzer.py:79-81, 96-97](). It also attempts to parse Terse Executable (`TE`) headers via `TerseExecutableParser` [fwhunt_scan/uefi_analyzer.py:28, 82-85, 98-101]().

```mermaid
graph TD
    A["UefiAnalyzer"] --> B{Initialization Source}
    B -->|image_path| C["rzpipe.open(filename=image_path)"]
    B -->|blob| D["shared_memory.SharedMemory()"]
    D --> E["rzpipe.open(filename=shm://...)"]
    C --> F["TerseExecutableParser(image_path)"]
    E --> G["TerseExecutableParser(blob)"]
    C --> H["rizin.cmd('aaaa')"]
    E --> H
```
*Sources: [fwhunt_scan/uefi_analyzer.py:58-102]()*

---

## Core Properties and Methods

`UefiAnalyzer` exposes several properties and helper methods to query the analyzed binary state:

- `info`: Retrieves common image properties and header information using rizin's `ij` command [fwhunt_scan/uefi_analyzer.py:190-195]().
- `strings`: Extracts embedded ASCII and wide strings using rizin's `izzj` command [fwhunt_scan/uefi_analyzer.py:198-203]().
- `sections`, `functions`, `insns`: Cached properties that query sections, function boundaries, and disassembled instructions from the underlying analysis engine.
- `get_summary()`: Compiles a comprehensive metadata summary of the binary, including identified protocols, services, and structural characteristics.

Context manager support (`__enter__`) is implemented to safely manage resources and cleanup [fwhunt_scan/uefi_analyzer.py:134-136](). Address translation utilities such as `_correct_addr()` and `_wrong_addr()` adjust virtual addresses based on `TerseExecutableParser` section base offsets [fwhunt_scan/uefi_analyzer.py:143-158]().

```mermaid
graph TD
    U["UefiAnalyzer"] --> P["info Property"]
    U --> S["strings Property"]
    U --> SEC["sections Property"]
    U --> F["functions Property"]
    U --> I["insns Property"]
    U --> GS["get_summary() Method"]
    
    P --> RZ1["rzpipe.cmdj('ij')"]
    S --> RZ2["rzpipe.cmdj('izzj')"]
    SEC --> RZ3["rizin section queries"]
    F --> RZ4["rizin function queries"]
    I --> RZ5["rizin instruction queries"]
```
*Sources: [fwhunt_scan/uefi_analyzer.py:134-205]()*

---

## Child Module References

Firmware analysis extends beyond basic binary property extraction into specialized UEFI subsystems:

- **Services, Protocols and NVRAM**: Boot services (`g_bs`), Runtime services (`g_rt`), PEI services, PPIs, protocols, and NVRAM variables are parsed and cached. For details, see [Services, Protocols and NVRAM Extraction](#2.1.1).
- **SMM and SMI Handlers**: System Management Mode (SMM) analysis detects `SMST` pointers, software SMI handlers, and nested child SW SMI handlers using `fwhunt_scan/uefi_smm.py`. For details, see [SMM / SMI Handler Analysis](#2.1.2).

*Sources: [fwhunt_scan/uefi_analyzer.py:19-37]()*

---

# Page: Services, Protocols and NVRAM Extraction

# Services, Protocols and NVRAM Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_analyzer.py](fwhunt_scan/uefi_analyzer.py)
- [fwhunt_scan/uefi_protocols.py](fwhunt_scan/uefi_protocols.py)
- [fwhunt_scan/uefi_tables.py](fwhunt_scan/uefi_tables.py)
- [fwhunt_scan/uefi_types.py](fwhunt_scan/uefi_types.py)

</details>



## Purpose and Scope
This page details the implementation of service, protocol, PPI, and NVRAM variable extraction within the firmware analysis subsystem of `fwhunt-scan`. The extraction pipeline relies on disassembler interactions via `rzpipe` in `[fwhunt_scan/uefi_analyzer.py]()`, predefined UEFI specification tables in `[fwhunt_scan/uefi_tables.py]()`, known GUID definitions in `[fwhunt_scan/uefi_protocols.py]`, and structured data types defined in `[fwhunt_scan/uefi_types.py]()`. 

---

## Extraction Pipeline Architecture

The following diagram bridges the high-level firmware components (Natural Language Space) to the concrete classes, tables, and analysis routines (Code Entity Space) responsible for recovering UEFI system state.

```mermaid
graph TD
    subgraph Natural_Language_Space
        BS["Boot/Runtime Services"]
        PEI["PEI Services & PPIs"]
        PROT["Protocols & GUIDs"]
        NVRAM["NVRAM Variables"]
    end

    subgraph Code_Entity_Space
        TA["UefiAnalyzer (uefi_analyzer.py)"]
        UTables["EFI_BOOT_SERVICES_64_BIT / EFI_PEI_SERVICES_32_BIT (uefi_tables.py)"]
        UProt["PROTOCOLS_GUIDS (uefi_protocols.py)"]
        UTypes["UefiService / UefiProtocol / NvramVariable (uefi_types.py)"]
    end

    BS --> TA
    PEI --> TA
    PROT --> TA
    NVRAM --> TA

    TA --> UTables
    TA --> UProt
    TA --> UTypes

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** `[fwhunt_scan/uefi_analyzer.py:1-205]()`, `[fwhunt_scan/uefi_tables.py:1-151]()`, `[fwhunt_scan/uefi_protocols.py:1-20]()`, `[fwhunt_scan/uefi_types.py:1-174]()`

---

## Boot and Runtime Services Recovery (`g_bs`, `g_rt`)

UEFI drivers interact with the firmware environment through Global Boot Services (`g_bs`) and Runtime Services (`g_rt`) pointer tables. `UefiAnalyzer` identifies references to these services by analyzing disassembled instructions and matching offsets against standardized UEFI table layouts.

- **Tables:** `[fwhunt_scan/uefi_tables.py:5-67]()` defines `EFI_BOOT_SERVICES_64_BIT` and `EFI_RUNTIME_SERVICES_64_BIT` which map service table byte offsets to their respective function names (e.g., `AllocatePool`, `GetVariable`).
- **Service Mapping:** `[fwhunt_scan/uefi_tables.py:110-128]()` defines `BS_PROTOCOLS_INFO_64_BIT` and `OFFSET_TO_SERVICE`, associating specific register usage and offsets with high-level service invocations.
- **Cache Properties:** `UefiAnalyzer` manages private caches such as `self._g_bs`, `self._g_rt`, `self._bs_list_g_bs`, and `self._rt_list` inside `[fwhunt_scan/uefi_analyzer.py:109-123]()` to avoid redundant disassembler queries.

**Sources:** `[fwhunt_scan/uefi_analyzer.py:109-123]`, `[fwhunt_scan/uefi_tables.py:5-67]`, `[fwhunt_scan/uefi_tables.py:110-128]()`

---

## PEI Services and PPI Extraction

During the Pre-EFI Initialization (PEI) phase, modules use PEI Services tables and PPIs (PEIM-to-PEIM Interfaces) instead of Boot Services.

- **PEI Service Tables:** `[fwhunt_scan/uefi_tables.py:130-151]()` provides `EFI_PEI_SERVICES_32_BIT`, mapping 32-bit offsets to PEI services such as `InstallPpi`, `LocatePpi`, `GetHobList`, and `CreateHob`, along with expected argument counts (`arg_num`).
- **Argument Resolution via ESIL:** `UefiAnalyzer._pei_service_args_num()` in `[fwhunt_scan/uefi_analyzer.py:159-187]()` inspects rizin ESIL (Evaluable Strings Intermediate Language) representations of basic blocks to deduce the number of arguments pushed to the stack or placed in registers during PEI service calls.

**Sources:** `[fwhunt_scan/uefi_analyzer.py:159-187]()`, `[fwhunt_scan/uefi_tables.py:130-151]()`

---

## Protocols and Protocol GUID Recovery

Protocols are identified by matching binary sequences of UEFI Globally Unique Identifiers (GUIDs) against a comprehensive internal dictionary of known interface GUIDs.

```mermaid
graph TD
    A["Firmware Binary / Blob"] --> B["UefiAnalyzer initialization (uefi_analyzer.py)"]
    B --> C["Scan memory/sections for GUID byte patterns"]
    C --> D["Match against PROTOCOLS_GUIDS (uefi_protocols.py)"]
    D --> E["Construct UefiProtocol / UefiProtocolGuid (uefi_types.py)"]
    E --> F["Return protocol list & metadata"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

- **GUID Database:** `[fwhunt_scan/uefi_protocols.py:13-150]()` defines `PROTOCOLS_GUIDS` using `UefiGuid` wrappers with names like `ACOUSTIC_SETUP_PROTOCOL_GUID`, `AMI_BOARD_INFO_PROTOCOL_GUID`, etc.
- **Type Definitions:** `[fwhunt_scan/uefi_types.py:47-106]()` defines base class `UefiGuid`, `UefiProtocol`, and `UefiProtocolGuid`, handling byte-swapped GUID representations (`uuid.UUID.bytes_le`) required for binary searching.

**Sources:** `[fwhunt_scan/uefi_analyzer.py:113-115]()`, `[fwhunt_scan/uefi_protocols.py:13-150]()`, `[fwhunt_scan/uefi_types.py:47-106]()`

---

## NVRAM Variables Extraction

Non-Volatile RAM (NVRAM) variables are recovered by tracking runtime service calls associated with variable storage operations (such as `GetVariable` or `SetVariable`).

- **Data Model:** `[fwhunt_scan/uefi_types.py:108-129]()` defines the `NvramVariable` class, holding the variable `name`, associated `guid`, and the invoking `service` (`UefiService` instance containing service name and address).
- **Cache Storage:** `UefiAnalyzer` caches recovered NVRAM variables in `self._nvram_vars` (`[fwhunt_scan/uefi_analyzer.py:116]()`), which can be queried programmatically during deep static analysis.

**Sources:** `[fwhunt_scan/uefi_analyzer.py:116]()`, `[fwhunt_scan/uefi_types.py:108-129]()`

---

# Page: SMM / SMI Handler Analysis

# SMM / SMI Handler Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_analyzer.py](fwhunt_scan/uefi_analyzer.py)
- [fwhunt_scan/uefi_smm.py](fwhunt_scan/uefi_smm.py)

</details>



## Purpose and Scope

This page documents the technical implementation of System Management Mode (SMM) and System Management Interrupt (SMI) handler analysis within the `fwhunt-scan` framework, centered around `fwhunt_scan/uefi_smm.py` [fwhunt_scan/uefi_smm.py:1-491](). The subsystem is responsible for statically identifying System Management System Table (SMST) pointers, recovering SMM protocol registrations, parsing software SMI (SW SMI) handlers, and extracting child software SMI handlers along with their associated dispatch contexts.

Sources: `[fwhunt_scan/uefi_smm.py:1-491]()`

---

## 1. SMM Protocol Mapping and `SMI_KINDS`

The analysis engine classifies SMM handlers based on UEFI SMM protocol GUIDs. The module defines a comprehensive registry mapping `SmiKind` enum members to lists of known `UefiGuid` instances [fwhunt_scan/uefi_smm.py:18-193](). These include standard protocols such as:

*   `EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID` and `EFI_SMM_SW_DISPATCH_PROTOCOL_GUID` (`SmiKind.SW_SMI`) [fwhunt_scan/uefi_smm.py:19-28]()
*   `EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID` (`SmiKind.USB_SMI`) [fwhunt_scan/uefi_smm.py:29-38]()
*   `EFI_SMM_SX_DISPATCH2_PROTOCOL_GUID` (`SmiKind.SX_SMI`) [fwhunt_scan/uefi_smm.py:39-48]()
*   `EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID` (`SmiKind.IO_TRAP_SMI`) [fwhunt_scan/uefi_smm.py:49-58]()
*   Various power management, periodic timer, and platform-specific PCH SMI dispatch protocols [fwhunt_scan/uefi_smm.py:59-193]()

```mermaid
graph TD
    subgraph "Code Entity Space"
        SK["SMI_KINDS Dictionary"]
        SK --> SW["SmiKind.SW_SMI"]
        SK --> USB["SmiKind.USB_SMI"]
        SK --> IO["SmiKind.IO_TRAP_SMI"]
        SW --> G1["EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID"]
        USB --> G2["EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID"]
        IO --> G3["EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID"]
    end
    
    subgraph "Natural Language Space"
        N1["Software SMI Handlers"]
        N2["USB SMI Handlers"]
        N3["I/O Trap Handlers"]
    end

    N1 -.-> SW
    N2 -.-> USB
    N3 -.-> IO

    classDef default stroke:#000,fill:none;
```
*Title: SMM Protocol Mapping Architecture*

Sources: `[fwhunt_scan/uefi_smm.py:18-193]()`

---

## 2. SMST Pointer and Interface Resolution

To analyze SMM modules, the analyzer tracks references to the System Management System Table (SMST). Helper functions like `get_interface_from_bb` inspect basic blocks using `rizin` ESIL (Evaluable Strings Intermediate Language) representations to trace register assignments and stack offsets [fwhunt_scan/uefi_smm.py:196-219]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["UefiAnalyzer"] --> B["uefi_smm.py"]
        B --> C["get_interface_from_bb"]
        C --> D["get_current_insn_index"]
        C --> E["esil string analysis"]
        E --> F["Register r8 / stack offset resolution"]
    end

    classDef default stroke:#000,fill:none;
```
*Title: SMST and Interface Resolution Flow*

Sources: `[fwhunt_scan/uefi_smm.py:196-219]`, `[fwhunt_scan/uefi_analyzer.py:124-124]()`

---

## 3. SMI Handler Recovery

The identification of primary SMI handlers is driven by locating cross-references to SMM protocol GUIDs within the binary [fwhunt_scan/uefi_smm.py:220-350](). When a module invokes `SmmRegister` or equivalent dispatch protocol services, `get_smi_handlers` resolves the target callback functions and handler types [fwhunt_scan/uefi_smm.py:220-350]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        GSH["get_smi_handlers"] --> GX["get_xrefs_to_guids"]
        GX --> SMT["SMI_KINDS Lookup"]
        SMT --> RES["SmiHandler Objects"]
        RES --> HADDR["Handler Function Address"]
        RES --> HKIND["SmiKind Classification"]
    end

    classDef default stroke:#000,fill:none;
```
*Title: Control Flow of SMI Handler Recovery*

Sources: `[fwhunt_scan/uefi_smm.py:220-350]`, `[fwhunt_scan/uefi_utils.py:11-16]()`

---

## 4. Child Software SMI Handler Analysis

Child Software SMI handlers are managed via `get_child_swsmi_handlers` [fwhunt_scan/uefi_smm.py:351-491](). This function examines registration contexts passed to SW SMI dispatch protocols to extract specific configuration structures, such as `SwSmiInputValue`.

```markdown
| Data Structure / Entity | Code Representation | Role in SMM Analysis |
|-------------------------|---------------------|----------------------|
| `SmiHandler` | `fwhunt_scan.uefi_types.SmiHandler` | Represents a registered SMI callback function, its entry address, and its `SmiKind`. |
| `ChildSwSmiHandler` | `fwhunt_scan.uefi_types.ChildSwSmiHandler` | Represents nested SW SMI handlers, capturing input values and dispatch contexts. |
| `SmiKind` | `fwhunt_scan.uefi_types.SmiKind` | Enumeration of supported SMI types (SW, USB, SX, IO Trap, etc.). |
```

Sources: `[fwhunt_scan/uefi_smm.py:351-492]`, `[fwhunt_scan/uefi_types.py:30-37]()`

---

# Page: UefiExtractor and Firmware Image Parsing

# UefiExtractor and Firmware Image Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_extractor.py](fwhunt_scan/uefi_extractor.py)

</details>



## Purpose and Scope

This page covers the implementation of firmware image parsing and module extraction provided by `fwhunt_scan/uefi_extractor.py`. The module is responsible for scanning raw UEFI firmware blobs for Firmware Volume Headers (`_FVH`), parsing firmware volumes using the external `uefi_firmware` library, handling compressed or nested sections, mapping file and section types, and instantiating structured `UefiBinary` objects for downstream analysis.

Sources: `fwhunt_scan/uefi_extractor.py:1-169`()

---

## Core Data Structures

### `UefiBinary`

The `UefiBinary` class represents an individual extracted UEFI module or binary component. It normalizes metadata such as GUIDs, file extensions, and raw binary contents.

* **`KINDS`**: A predefined list of valid file extensions recognized by the scanner (`.sec`, `.pei.core`, `.dxe.core`, `.peim`, `.dxe`, `.peim.dxe`, `.app`, `.smm`, `.smm.dxe`, `.smm.core`) [fwhunt_scan/uefi_extractor.py:9-20]().
* **Properties**:
  * `content`: Returns the underlying raw byte content, defaulting to empty bytes if `None` [fwhunt_scan/uefi_extractor.py:35-38]().
  * `name`: Returns the module name, falling back to the lowercased GUID string if no name is present [fwhunt_scan/uefi_extractor.py:40-44]().
  * `ext`: Returns the file extension, defaulting to `.bin` [fwhunt_scan/uefi_extractor.py:46-50]().
  * `is_ok`: Validates that a GUID exists, `content` is non-empty, and `ext` is present within `UefiBinary.KINDS` [fwhunt_scan/uefi_extractor.py:52-54]().

Sources: `fwhunt_scan/uefi_extractor.py:8-55`()

### Type Mappings

`UefiExtractor` defines static lookup dictionaries mapping numeric UEFI section and file type identifiers to descriptive strings and file extensions:
* `FILE_TYPES`: Maps types like `0x03` (security core / `sec`), `0x04` (pei core / `pei.core`), `0x07` (driver / `dxe`), `0x0A` (system management / `smm`), etc. [fwhunt_scan/uefi_extractor.py:58-71]().
* `SECTION_TYPES`: Identifies PE32 images (`0x10`) and Terse Executables (`0x12`) [fwhunt_scan/uefi_extractor.py:72-75]().
* `UI`: Identifies User Interface name sections (`0x15`) [fwhunt_scan/uefi_extractor.py:76]().

Sources: `fwhunt_scan/uefi_extractor.py:57-76`()

---

## Firmware Extraction Pipeline

The extraction process begins by locating firmware volume magic bytes and utilizing `uefi_firmware` parsers to traverse the hierarchical volume structure.

### Initialization and Volume Locating

When `UefiExtractor` is initialized with raw `firmware_data` bytes and a list of `file_guids`, it searches for the firmware volume header (`_FVH`). If found, it slices the byte array starting 40 bytes prior to the header offset [fwhunt_scan/uefi_extractor.py:78-87]().

```
Firmware Blob (_FVH) ---> UefiExtractor.__init__ ---> uefi_firmware.search_firmware_volumes ---> AutoParser ---> _extract()
```

Sources: `fwhunt_scan/uefi_extractor.py:78-150`()

### Traversal and Compression Handling

The extraction engine recursively traverses firmware filesystem objects:
* `_extract()`: Iterates over potential firmware volume offsets returned by `uefi_firmware.search_firmware_volumes()`, parses them via `uefi_firmware.AutoParser`, and initiates `_append_binaries()` [fwhunt_scan/uefi_extractor.py:135-150]().
* `_append_binaries()`: Walks through component objects, extracts GUIDs, identifies file types, detects UI names, and delegates compressed components to `_compressed_handle()` [fwhunt_scan/uefi_extractor.py:113-134]().
* `_compressed_handle()` and `_compressed_search()`: Detect compressed attributes (`attrs == 0x01`) and recursively descend into compressed streams to recover embedded names and section contents [fwhunt_scan/uefi_extractor.py:88-112]().

Sources: `fwhunt_scan/uefi_extractor.py:88-134`()

### Public API: `extract_all`

The `extract_all()` method executes the extraction workflow while redirecting stderr to `/dev/null` to suppress external parser noise. It filters extracted items against `_file_guids` unless `ignore_guid=True` is specified, appending valid results as `UefiBinary` instances to `self.binaries` [fwhunt_scan/uefi_extractor.py:152-168]().

Sources: `fwhunt_scan/uefi_extractor.py:152-169`()

---

## Architecture Diagrams

### Diagram 1: Extraction Data Flow to UefiBinary

```mermaid
graph TD
    A["FirmwareBlobBytes"] --> B["UefiExtractor.__init__"]
    B --> C["UefiExtractor._extract"]
    C --> D["uefi_firmware.search_firmware_volumes"]
    D --> E["uefi_firmware.AutoParser"]
    E --> F["UefiExtractor._append_binaries"]
    F --> G["UefiExtractor._compressed_handle"]
    G --> H["UefiExtractor._compressed_search"]
    F --> I["UefiExtractor.extract_all"]
    I --> J["UefiBinary"]
```
Sources: `fwhunt_scan/uefi_extractor.py:78-169`()

### Diagram 2: Component Parsing and Filtering Logic

```mermaid
graph TD
    Start["extract_all(ignore_guid)"] --> RunExtract["_extract()"]
    RunExtract --> CheckGUID{"guid in _file_guids or ignore_guid?"}
    CheckGUID -- Yes --> CheckContent{"content is not None?"}
    CheckContent -- Yes --> CreateBinary["UefiBinary(...)"]
    CreateBinary --> AppendList["self.binaries.append(...)"]
    CheckGUID -- No --> Skip["Skip Binary"]
    CheckContent -- No --> Skip
```
Sources: `fwhunt_scan/uefi_extractor.py:152-169`()

---

# Page: Binary Formats, Tables and Utilities

# Binary Formats, Tables and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_tables.py](fwhunt_scan/uefi_tables.py)
- [fwhunt_scan/uefi_te.py](fwhunt_scan/uefi_te.py)
- [fwhunt_scan/uefi_types.py](fwhunt_scan/uefi_types.py)
- [fwhunt_scan/uefi_utils.py](fwhunt_scan/uefi_utils.py)

</details>



This section details the supporting infrastructure of the firmware analysis pipeline, covering specialized binary parsing (`uefi_te.py`), standard UEFI service and protocol offset tables (`uefi_tables.py`), core object typing and abstraction models (`uefi_types.py`), and helper routines for cross-reference extraction and disassembly traversal (`uefi_utils.py`).

---

## 1. Terse Executable (TE) Parser (`uefi_te.py`)

UEFI modules frequently employ the Terse Executable (TE) format, a stripped-down variant of the PE/COFF image format designed to reduce overhead in firmware volumes. The `uefi_te.py` module implements a lightweight parser for TE headers.

### Key Classes and Exceptions
* `TerseExecutableError`: Custom exception raised when signature verification fails, file paths are invalid, or binary blobs are truncated [fwhunt_scan/uefi_te.py:8-16]().
* `TerseExecutableParser`: Initializes from a file path or in-memory `bytes` blob. It validates the mandatory `VZ` signature and unpacks the binary header structure [fwhunt_scan/uefi_te.py:18-60]().

```python
# Unpacking format used in TerseExecutableParser._parse()
format = "<2sHBBHIIQ"
```[fwhunt_scan/uefi_te.py:47-47]()

### Properties
Exposes parsed header fields via properties including `signature`, `machine`, `number_of_sections`, `subsystem`, `stripped_size`, `address_of_entry_point`, `base_of_code`, and `image_base` [fwhunt_scan/uefi_te.py:63-108]().

```mermaid
graph TD
    A["TerseExecutableParser"] --> B["_parse()"]
    B --> C["CheckVZSignature"]
    C --> D["UnpackFormat_<2sHBBHIIQ"]
    D --> E["ExposeProperties"]
    E --> F["machine"]
    E --> G["number_of_sections"]
    E --> H["address_of_entry_point"]
    E --> I["image_base"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[fwhunt_scan/uefi_te.py:8-121]()`

---

## 2. UEFI Service and Protocol Tables (`uefi_tables.py`)

To resolve function offsets within boot services, runtime services, SMM tables, and PEI services during disassembly analysis, `uefi_tables.py` defines static mapping dictionaries matching standard UEFI specification offsets.

### Core Dictionaries
* `EFI_BOOT_SERVICES_64_BIT`: Maps 64-bit offsets (e.g., `0x00000018` for `RaiseTPL`, `0x00000140` for `LocateProtocol`) to service names [fwhunt_scan/uefi_tables.py:5-50]().
* `EFI_RUNTIME_SERVICES_64_BIT`: Maps Runtime Services offsets (e.g., `0x00000048` for `GetVariable`, `0x00000058` for `SetVariable`) [fwhunt_scan/uefi_tables.py:52-67]().
* `EFI_SMM_SYSTEM_TABLE2_64_BIT`: Maps SMM System Table 2 offsets (e.g., `0x000000D8` for `SmiManage`, `0x000000E0` for `SmiHandlerRegister`) [fwhunt_scan/uefi_tables.py:69-92]().
* `EFI_PEI_SERVICES_32_BIT`: Maps 32-bit PEI services containing name and argument counts [fwhunt_scan/uefi_tables.py:130-151]().

### Protocol Mapping Infrastructure
`BS_PROTOCOLS_INFO_64_BIT` associates protocol-related boot services with their specific table offsets and register passing conventions [fwhunt_scan/uefi_tables.py:110-124](). `OFFSET_TO_SERVICE` provides a reverse lookup dictionary derived from `BS_PROTOCOLS_INFO_64_BIT` [fwhunt_scan/uefi_tables.py:126-128]().

```mermaid
graph TD
    A["uefi_tables.py"] --> B["EFI_BOOT_SERVICES_64_BIT"]
    A --> C["EFI_RUNTIME_SERVICES_64_BIT"]
    A --> D["EFI_SMM_SYSTEM_TABLE2_64_BIT"]
    A --> E["EFI_PEI_SERVICES_32_BIT"]
    A --> F["BS_PROTOCOLS_INFO_64_BIT"]
    F --> G["OFFSET_TO_SERVICE"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[fwhunt_scan/uefi_tables.py:5-151]()`

---

## 3. UEFI Data Types and Models (`uefi_types.py`)

The `uefi_types.py` module defines the core domain models used to represent UEFI entities like GUIDs, protocols, NVRAM variables, and SMI handlers.

### Key Classes
* `UefiService`: Represents an individual UEFI service with a `name` and memory `address` [fwhunt_scan/uefi_types.py:30-44]().
* `UefiGuid`: Base representation of a UEFI GUID string, automatically converting standard string GUIDs to little-endian byte arrays via `uuid.UUID(...).bytes_le` [fwhunt_scan/uefi_types.py:47-68]().
* `UefiProtocol`: Extends `UefiGuid` to include instance `address`, `guid_address`, and associated `service` references [fwhunt_scan/uefi_types.py:70-90]().
* `UefiProtocolGuid`: Represents protocol GUID definitions encountered in binary analysis [fwhunt_scan/uefi_types.py:93-105]().
* `NvramVariable`: Models NVRAM variables recovered from firmware, tracking `name`, `guid`, and the `service` responsible for them [fwhunt_scan/uefi_types.py:108-128]().
* `SmiHandler` & `ChildSwSmiHandler`: Represent system management interrupt handlers categorized by `SmiKind` enumeration values [fwhunt_scan/uefi_types.py:131-174]().

```mermaid
graph TD
    A["UefiGuid"] --> B["UefiProtocol"]
    A --> C["UefiProtocolGuid"]
    D["SmiHandler"] --> E["ChildSwSmiHandler"]
    F["UefiService"] --> G["NvramVariable"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `[fwhunt_scan/uefi_types.py:8-174]()`

---

## 4. Utilities and Rzin Helpers (`uefi_utils.py`)

The `uefi_utils.py` module provides helper functions for integer parsing, cross-reference (xref) retrieval via `rzpipe`, and instruction stream indexing.

### Functions
* `get_int(item: str) -> Optional[int]`: Attempts to parse a string representation as either a decimal or hexadecimal integer [fwhunt_scan/uefi_utils.py:11-19]().
* `get_xrefs_to_guids(rz: rzpipe.open, guids: List[UefiGuid]) -> List[int]`: Searches for occurrences of specified GUID bytes in the binary using rizin search commands (`/xj`), seeks to each found offset, and queries cross-references (`axtj`) to return calling code addresses [fwhunt_scan/uefi_utils.py:22-49]().
* `get_xrefs_to_data(rz: rzpipe.open, addr: int) -> List[int]`: Seeks to a specific data address and queries code cross-references referencing that address [fwhunt_scan/uefi_utils.py:52-69]().
* `get_current_insn_index(insns: Optional[List[Dict[str, Any]]], code_addr: int) -> Optional[int]`: Finds and returns the list index of a specific instruction matching `code_addr` within an instruction array [fwhunt_scan/uefi_utils.py:72-89]().

```mermaid
sequenceDiagram
    participant UefiAnalyzer as UefiAnalyzer
    participant uefi_utils as uefi_utils.py
    participant rzpipe as rzpipe.open

    UefiAnalyzer->>uefi_utils: get_xrefs_to_guids(rz, guids)
    loop For each UefiGuid
        uefi_utils->>rzpipe: cmdj("/xj <guid_bytes>")
        rzpipe-->>uefi_utils: json_addrs (offsets)
        loop For each offset
            uefi_utils->>rzpipe: cmd("s <offset>")
            uefi_utils->>rzpipe: cmdj("axtj")
            rzpipe-->>uefi_utils: xrefs array
        end
    end
    uefi_utils-->>UefiAnalyzer: code_addrs List[int]
```
Sources: `[fwhunt_scan/uefi_utils.py:11-89]()`

---

# Page: Rule Scanning Subsystem

# Rule Scanning Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_scanner.py](fwhunt_scan/uefi_scanner.py)

</details>



## Purpose and Scope

The Rule Scanning Subsystem is responsible for evaluating UEFI firmware against declarative security rules known as FwHunt rules. It bridges raw or analyzed firmware binaries (`UefiAnalyzer`) with structured threat signatures, enabling pattern matching across strings, wide strings, hex signatures, NVRAM variables, protocols, and disassembled code patterns. 

This is a parent page providing a high-level architectural overview of the rule model and scanning engine. For granular technical details, see the child pages:
- [FwHunt Rule Format (UefiRule, Variants)](#3.1)
- [UefiScanner Matching Engine](#3.2)

---

## High-Level Architecture

The scanning workflow starts with parsing YAML-based FwHunt rules into Python objects (`UefiRuleVariant`, `CodePattern`), which are then evaluated by `UefiScanner` against a pre-analyzed firmware instance (`UefiAnalyzer`).

```mermaid
title "Rule Scanning Subsystem Architecture"
subgraph "Natural Language Space"
  direction TB
  YAMLRule[""YAML Rule Definition""]
  RuleMeta[""Metadata & Targets""]
end

subgraph "Code Entity Space"
  direction TB
  UefiScanner[""UefiScanner (uefi_scanner.py)""]
  UefiRuleVariant[""UefiRuleVariant (uefi_scanner.py)""]
  CodePattern[""CodePattern (uefi_scanner.py)""]
  UefiAnalyzer[""UefiAnalyzer (uefi_analyzer.py)""]
end

YAMLRule --> UefiRuleVariant
RuleMeta --> UefiRuleVariant
UefiRuleVariant --> CodePattern
UefiScanner --> UefiRuleVariant
UefiScanner --> UefiAnalyzer
```

Sources: [fwhunt_scan/uefi_scanner.py:26-193]()

---

## 3.1. FwHunt Rule Format (UefiRule, Variants)

FwHunt rules are authored in YAML and define metadata, target firmware characteristics, volume GUIDs, and specific indicators of compromise (IoCs). The rule parser converts these definitions into `UefiRuleVariant` and `CodePattern` instances [fwhunt_scan/uefi_scanner.py:26-87] for programmatic evaluation.

For a detailed breakdown of rule metadata fields, targeting conditions, volume GUID filters, rule variants, and `CodePattern` structure, see [FwHunt Rule Format (UefiRule, Variants)](#3.1).

Sources: [fwhunt_scan/uefi_scanner.py:26-87]()

---

## 3.2. UefiScanner Matching Engine

The `UefiScanner` engine processes validation logic, evaluates match operators (`and`, `or`, `not-any`, `not-all`), and executes specific scanners for plain strings, wide (UTF-16) strings, hex byte sequences, and disassembler-based code patterns with function boundary constraints.

For a detailed analysis of the matching algorithms, validation routines, string/hex scanners, and the resulting match data structures, see [UefiScanner Matching Engine](#3.2).

Sources: [fwhunt_scan/uefi_scanner.py:1-25]()

---

# Page: FwHunt Rule Format (UefiRule, Variants)

# FwHunt Rule Format (UefiRule, Variants)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_scanner.py](fwhunt_scan/uefi_scanner.py)

</details>



## Purpose and Scope
This section covers the technical specification and internal data structures of FwHunt rules within the `fwhunt-scan` codebase. It details how YAML-based scanning rules are structured, parsed, and mapped into internal Python representations—specifically focusing on metadata fields, target identifiers, volume GUID associations, rule variants, and the `CodePattern` class.

Sources: `fwhunt_scan/uefi_scanner.py:26-193`()

---

## YAML Rule Structure and High-Level Schema

FwHunt rules are authored in YAML and define malicious or suspicious patterns within UEFI firmware images. A rule generally consists of descriptive metadata, target specifications (such as specific volume GUIDs or component types), and one or more rule variants. Each variant contains a collection of match criteria across multiple artifacts: assembly code patterns, ASCII strings, UTF-16 wide strings, raw hex bytes, NVRAM variables, and UEFI protocols.

```mermaid
graph TD
    sub5["YAML Rule File"] --> sub6["Metadata Fields (name, author, description)"]
    sub5 --> sub7["Targets & volume_guids"]
    sub5 --> sub8["Variants List"]
    sub8 --> sub9["UefiRuleVariant"]
    sub9 --> sub10["CodePattern (code)"]
    sub9 --> sub11["Strings (strings, wide_strings, hex_strings)"]
    sub9 --> sub12["NVRAM & Protocols (nvram, protocols)"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for FwHunt rule architecture.*

Sources: `fwhunt_scan/uefi_scanner.py:45-193`()

---

## CodePattern Definitions (`CodePattern`)

The `CodePattern` class encapsulates individual assembly or binary byte search patterns along with their expected placement context within a firmware module.

### Class Definition and Attributes

- **`CodePattern(pattern: str, place: Optional[str])`**: Initialized with a search pattern string and an optional location descriptor (`place`). If `place` is `None`, the `unspecified` attribute is set to `True`, indicating that the pattern should be scanned across the entire binary rather than within a restricted function or routine [fwhunt_scan/uefi_scanner.py:26-34]().
- **`__dict__` property**: Exposes a dictionary containing the serialized pattern and its unspecified status [fwhunt_scan/uefi_scanner.py:35-42]().

```mermaid
graph LR
    sub1["YAML Code Entry"] --> sub2["CodePattern.__init__"]
    sub2 --> sub3["CodePattern.pattern: str"]
    sub2 --> sub4["CodePattern.place: Optional[str]"]
    sub2 --> sub5["CodePattern.unspecified: bool"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Data flow for `CodePattern` initialization.*

Sources: `fwhunt_scan/uefi_scanner.py:26-42`()

---

## Rule Variants (`UefiRuleVariant`)

The `UefiRuleVariant` class parses and structures individual rule variants from the raw rule dictionary content. It supports flexible schema formats where match conditions can be specified either as a flat list (defaulting to logical `and`) or explicitly mapped via logical operators (such as `and`, `or`, `not`).

### Supported Artifact Extractors

- **`code`**: Parsed via `_get_code()`, mapping operator keys to lists of `CodePattern` objects [fwhunt_scan/uefi_scanner.py:59-87]().
- **`strings`**: ASCII string search criteria parsed via `_get_strings()` [fwhunt_scan/uefi_scanner.py:89-108]().
- **`wide_strings`**: UTF-16 wide string search criteria parsed via `_get_wide_strings()` [fwhunt_scan/uefi_scanner.py:110-129]().
- **`hex_strings`**: Raw hex byte sequence matching parsed via `_get_hex_strings()` [fwhunt_scan/uefi_scanner.py:131-150]().
- **`nvram`**: NVRAM variable constraints parsed via `_get_nvram_vars()`, instantiating `NvramVariable` and `UefiService` structures [fwhunt_scan/uefi_scanner.py:152-184]().
- **`protocols`**: UEFI protocol dependency and usage signatures parsed via `_get_protocols()` [fwhunt_scan/uefi_scanner.py:186-193]().

Sources: `fwhunt_scan/uefi_scanner.py:45-193`()

---

# Page: UefiScanner Matching Engine

# UefiScanner Matching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_scanner.py](fwhunt_scan/uefi_scanner.py)

</details>



The purpose of this section is to detail the matching engine implemented within `UefiScanner` and `UefiRuleVariant`. The matching engine is responsible for validating compiled FwHunt rule variants against analyzed UEFI binaries. It handles logical match operators (`and`, `or`, `not-any`, `not-all`), processes standard strings, wide UTF-16LE strings, hex byte patterns, and evaluates low-level assembly code patterns with optional recursive function bounds.

---

## 1. Rule Variant Structure and Match Operators

FwHunt rules define matching criteria across multiple dimensions: code patterns, ASCII strings, wide strings, hex strings, NVRAM variables, protocols, PPIs, and GUIDs. The `UefiRuleVariant` class parses these fields and normalizes them into structured operator dictionaries where each operator (`and`, `or`, `not-any`, `not-all`) maps to a list of target expressions.

If a rule section is provided as a flat list rather than an explicit dictionary, the engine defaults its logical condition to `and`.

```python
class UefiRuleVariant:
    def __init__(self, rule_content: Dict[str, Any]):
        self._uefi_rule: Dict[str, Any] = rule_content
        ...
```
*Defined in `fwhunt_scan/uefi_scanner.py:45-58`().*

The normalization functions for code, strings, wide strings, hex strings, NVRAM variables, and protocols inspect the YAML rule structure:
- `_get_code()`: parses `code` entries into `CodePattern` instances [fwhunt_scan/uefi_scanner.py:59-79]().
- `_get_strings()`: parses ASCII string matching conditions [fwhunt_scan/uefi_scanner.py:89-100]().
- `_get_wide_strings()`: parses UTF-16LE wide string definitions [fwhunt_scan/uefi_scanner.py:110-121]().
- `_get_hex_strings()`: parses raw hex byte patterns [fwhunt_scan/uefi_scanner.py:131-142]().
- `_get_nvram_vars()`: extracts target NVRAM variables with GUID and service metadata [fwhunt_scan/uefi_scanner.py:152-176]().
- `_get_protocols()`: extracts protocol dependency definitions [fwhunt_scan/uefi_scanner.py:186-193]().

### Diagram: Rule Variant Parsing Architecture

```mermaid
graph TD
    YAML[""YAML Rule Content""] --> URV[""UefiRuleVariant""]
    URV --> GC[""_get_code()""]
    URV --> GS[""_get_strings()""]
    URV --> GWS[""_get_wide_strings()""]
    URV --> GHS[""_get_hex_strings()""]
    URV --> GNV[""_get_nvram_vars()""]
    URV --> GPR[""_get_protocols()""]
    GC --> CP[""CodePattern""]
    GNV --> NV[""NvramVariable""]
    GPR --> PR[""UefiProtocol""]
```
*Sources: `fwhunt_scan/uefi_scanner.py:45-193`()*

---

## 2. String, Wide, and Hex Scanners

The matching engine processes textual and binary signatures through dedicated property accessors that expose dictionary structures grouped by logical operators.

- **ASCII Strings (`strings`)**: Evaluates raw byte sequences or standard strings within the binary sections. Supports `and`, `or`, `not-any`, and `not-all` logic groupings [fwhunt_scan/uefi_scanner.py:89-108]().
- **Wide Strings (`wide_strings`)**: Evaluates UTF-16LE encoded strings commonly found in UEFI firmware and protocol names [fwhunt_scan/uefi_scanner.py:110-129]().
- **Hex Strings (`hex_strings`)**: Evaluates arbitrary byte patterns expressed in hexadecimal format across the binary image [fwhunt_scan/uefi_scanner.py:131-150]().

Sources: `fwhunt_scan/uefi_scanner.py:89-150`()

---

## 3. Code Pattern Scanning and Recursive Function Bounds

Code pattern matching allows rules to target specific assembly instruction sequences or search spaces within the analyzed UEFI image.

### The `CodePattern` Class
Each code pattern is encapsulated by the `CodePattern` class, which tracks the pattern string and its optional placement restriction (`place`).

```python
class CodePattern:
    def __init__(self, pattern: str, place: Optional[str]) -> None:
        self.pattern: str = str(pattern)
        self.place: Optional[str] = place
        # if True, scan the whole binary
        self.unspecified: bool = place is None
```
*Defined in `fwhunt_scan/uefi_scanner.py:26-34`().*

- If `place` is `None`, `unspecified` is set to `True`, indicating that the engine should scan the entire binary image [fwhunt_scan/uefi_scanner.py:29-33]().
- If a `place` constraint is specified, the matching engine restricts the search to specific function contexts or recursive function bounds identified during disassembly analysis by `UefiAnalyzer`.

### Diagram: Code Pattern Matching Flow

```mermaid
graph TD
    US[""UefiScanner""] --> URV[""UefiRuleVariant""]
    URV --> CP[""CodePattern""]
    CP -->|unspecified=True| WB[""Scan Whole Binary""]
    CP -->|unspecified=False| FB[""Scan Function Bounds (place)""]
    WB --> RZ[""rizin / rzpipe Engine""]
    FB --> RZ
```
*Sources: `fwhunt_scan/uefi_scanner.py:26-87`(), `fwhunt_scan/uefi_scanner.py:1-25`()*

Sources: `fwhunt_scan/uefi_scanner.py:26-87`()

---

## 4. Results Model and Evaluation Logic

The matching engine aggregates results from individual artifact checkers (code, strings, wide strings, hex strings, NVRAM variables, protocols, and PPIs) against the rules defined in `UefiRuleVariant`. 

1. **Logical Evaluation**: Each artifact category is evaluated according to its operator keys (`and`, `or`, `not-any`, `not-all`).
2. **Aggregation**: A rule variant matches successfully only when all logical conditions across all specified artifact types evaluate to true.
3. **Reporting**: The results model returns matched metadata, variant identifiers, and specific offsets or function names where patterns were triggered.

Sources: `fwhunt_scan/uefi_scanner.py:45-193`()

---

# Page: Command-Line Interfaces

# Command-Line Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan_analyzer.py](fwhunt_scan_analyzer.py)
- [fwhunt_scan_docker.py](fwhunt_scan_docker.py)

</details>



## Purpose and Scope

The `fwhunt-scan` package provides two distinct command-line interface (CLI) entrypoints designed to interact with the core library: a native Python CLI (`fwhunt_scan_analyzer.py`) and a host-side Docker orchestration wrapper (`fwhunt_scan_docker.py`). Both interfaces use the `click` framework to expose commands for analyzing individual UEFI/EFI modules, scanning binaries with FwHunt rules, and extracting/scanning full firmware images. 

This page serves as a high-level overview of how these CLI entrypoints map user inputs to library components such as `UefiAnalyzer`, `UefiExtractor`, `UefiRule`, and `UefiScanner`.

For detailed technical breakdowns of each interface, refer to the child pages:
- For native commands (`analyze`, `scan`, `scan-firmware`), rule grouping logic, and extraction workflows, see [fwhunt_scan_analyzer.py](#4.1).
- For host-side Docker container orchestration, volume mapping, and image building, see [fwhunt_scan_docker.py](#4.2).

Sources: [`fwhunt_scan_analyzer.py:1-281`](), [`fwhunt_scan_docker.py:1-191`]()

---

## Direct CLI (`fwhunt_scan_analyzer.py`)

The native CLI tool defined in `fwhunt_scan_analyzer.py` provides direct execution of analysis and scanning pipelines within the local Python environment. It exposes a root `click.group()` named `cli` [fwhunt_scan_analyzer.py:27-29]() that binds three primary actions: `analyze`, `scan`, and `scan_firmware`.

```mermaid
graph TD
  A["User Input CLI"] --> B["cli() [fwhunt_scan_analyzer.py:27]"]
  B --> C["analyze() [fwhunt_scan_analyzer.py:32]"]
  B --> D["scan() [fwhunt_scan_analyzer.py:60]"]
  B --> E["scan_firmware() [fwhunt_scan_analyzer.py:121]"]
  C --> F["UefiAnalyzer [fwhunt_scan_analyzer.py:48]"]
  D --> G["UefiScanner [fwhunt_scan_analyzer.py:92]"]
  E --> H["UefiExtractor [fwhunt_scan_analyzer.py:198]"]
  E --> I["UefiScanner [fwhunt_scan_analyzer.py:160]"]
```
*Figure 1: Mapping of native CLI commands to core library analysis components.*

For details on how individual commands handle argument validation, temporary files, rule targeting, and volume GUID grouping, see [fwhunt_scan_analyzer.py](#4.1).

Sources: [`fwhunt_scan_analyzer.py:27-202`]()

---

## Docker-Orchestrated CLI (`fwhunt_scan_docker.py`)

The Docker wrapper CLI defined in `fwhunt_scan_docker.py` orchestrates execution inside an isolated container environment. It mirrors the native CLI command structure but automatically constructs and executes `docker run` commands [fwhunt_scan_docker.py:46-58] with mounted volumes.

```mermaid
graph TD
  A["Host CLI Invocation"] --> B["cli() [fwhunt_scan_docker.py:21]"]
  B --> C["build() [fwhunt_scan_docker.py:27]"]
  B --> D["analyze() [fwhunt_scan_docker.py:35]"]
  B --> E["scan() [fwhunt_scan_docker.py:67]"]
  B --> F["scan_firmware() [fwhunt_scan_docker.py:120]"]
  D --> G["DockerVolumeMount [fwhunt_scan_docker.py:52]"]
  E --> H["DockerRuleMount [fwhunt_scan_docker.py:91]"]
  F --> I["DockerFirmwareMount [fwhunt_scan_docker.py:153]"]
```
*Figure 2: Host-side volume mounting pipeline for containerized execution.*

For details on container image build configurations, argument translation, and temporary path mappings inside the container, see [fwhunt_scan_docker.py](#4.2).

Sources: [`fwhunt_scan_docker.py:21-188`]()

---

# Page: fwhunt_scan_analyzer.py

# fwhunt_scan_analyzer.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan_analyzer.py](fwhunt_scan_analyzer.py)

</details>



## Purpose and Scope

`fwhunt_scan_analyzer.py` serves as the primary command-line interface (CLI) entry point for the `fwhunt-scan` framework. Built on top of the `click` library [fwhunt_scan_analyzer.py:16](), it exposes administrative and scanning commands designed to inspect single EFI binaries, execute targeted FwHunt rules against individual modules, and perform comprehensive firmware image scans (`scan-firmware`) with volume GUID extraction and rule grouping [fwhunt_scan_analyzer.py:27-211]().

---

## Click Command Group and Architecture

The CLI is structured around a central Click group container `cli()` [fwhunt_scan_analyzer.py:27-29](), which registers three core subcommands: `analyze`, `scan`, and `scan_firmware`. 

```mermaid
graph TD
    A["CLI Entrypoint"] --> B["cli()"]
    B --> C["analyze()"]
    B --> D["scan()"]
    B --> E["scan_firmware()"]
    C --> F["UefiAnalyzer"]
    D --> G["UefiRule"]
    D --> H["UefiScanner"]
    E --> I["UefiExtractor"]
    E --> J["UefiScanner"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Mapping CLI subcommands to core engine classes in `fwhunt_scan_analyzer.py`.*

Sources: [fwhunt_scan_analyzer.py:27-124]()

---

## Single File Analysis (`analyze`)

The `analyze` command evaluates a single EFI/PE file path [fwhunt_scan_analyzer.py:32-35](). It validates the target file existence [fwhunt_scan_analyzer.py:38-42](), instantiates `UefiAnalyzer` inside a Python context manager [fwhunt_scan_analyzer.py:48](), retrieves structural summaries via `get_summary()` [fwhunt_scan_analyzer.py:49](), and outputs the result in JSON format either to standard output or a designated output file [fwhunt_scan_analyzer.py:51-55]().

```python
with UefiAnalyzer(image_path=path) as uefi_analyzer:
    summary = uefi_analyzer.get_summary()
```

Sources: [fwhunt_scan_analyzer.py:32-57]()

---

## Single Module Scanning (`scan`)

The `scan` command accepts a target file path and one or more rule files (`-r`, `--rule`) [fwhunt_scan_analyzer.py:60-63](). It validates paths [fwhunt_scan_analyzer.py:68-77](), parses the raw content into `UefiRule` objects [fwhunt_scan_analyzer.py:84-90](), initializes `UefiScanner` [fwhunt_scan_analyzer.py:92](), and iterates through matching results to report threats or verified safe modules [fwhunt_scan_analyzer.py:100-104]().

Sources: [fwhunt_scan_analyzer.py:60-108]()

---

## Firmware Image Scanning (`scan_firmware`)

The `scan_firmware` command orchestrates full firmware image analysis [fwhunt_scan_analyzer.py:111-121](). It handles rule collection from explicit file arguments or recursively traversing a rules directory (`--rules_dir` via `rglob("*.yml")`) [fwhunt_scan_analyzer.py:126-133]().

```mermaid
graph TD
    Start([Start scan_firmware]) --> ParseRules["Collect & Parse Rules (.yml)"]
    ParseRules --> SplitTarget{Rule Target?}
    SplitTarget -->|firmware| ScanFw["UefiAnalyzer & UefiScanner (Firmware)"]
    SplitTarget -->|module / universal| GroupRules["Group Rules by volume_guids"]
    
    GroupRules --> CheckForce{Force Flag Set?}
    CheckForce -->|No GUIDs & No Force| ErrorExit[Log Warning / Skip Rule]
    CheckForce -->|Force = True| ExtractAll["UefiExtractor(ignore_guid=True)"]
    CheckForce -->|Force = False| ExtractTarget["UefiExtractor(target_guids)"]
    
    ExtractAll --> ScanModules["Iterate Extracted Binaries & Scan"]
    ExtractTarget --> ScanModules

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Data flow and execution path of `scan_firmware`.*

### Rule Grouping by Volume GUID and Force Workflow

1. **Firmware-Level Rules**: Rules specifying `target: firmware` are evaluated directly against the entire firmware image binary using `UefiAnalyzer` [fwhunt_scan_analyzer.py:154-165]().
2. **Module-Level Rules & GUID Partitioning**: Remaining rules are inspected for `volume_guids` [fwhunt_scan_analyzer.py:167-188](). 
   - If a rule lacks `volume_guids` and `--force` is not specified, a warning is logged and the rule is skipped [fwhunt_scan_analyzer.py:176-180]().
   - If `--force` is enabled, rules lacking volume GUIDs are treated as universal rules (`rules_universal`), forcing extraction across all available firmware volumes [fwhunt_scan_analyzer.py:181-182]().
3. **Extraction**: `UefiExtractor` is initialized with the firmware binary data and the gathered list of target GUIDs (or empty list if `--force` is active) to extract targeted modules [fwhunt_scan_analyzer.py:195-201]().

Sources: [fwhunt_scan_analyzer.py:111-211]()

---

# Page: fwhunt_scan_docker.py

# fwhunt_scan_docker.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [fwhunt_scan_docker.py](fwhunt_scan_docker.py)

</details>



## Purpose and Scope

The `fwhunt_scan_docker.py` script serves as the host-side Docker orchestration layer for the `fwhunt-scan` tool suite [fwhunt_scan_docker.py:1-23]. Its primary responsibility is to abstract the execution of firmware analysis and rule-scanning operations inside an isolated container environment. By wrapping container operations using the `click` command-line framework, it handles host-to-container volume mounting for target firmware images, individual UEFI modules, and FwHunt rules, constructing and executing the final `docker run` commands [fwhunt_scan_docker.py:33-177].

Sources: [fwhunt_scan_docker.py:1-190](), [Dockerfile:1-36]()

---

## Click CLI Group and Command Mapping

The module defines a Click group (`cli`) which acts as the root dispatcher for all host-side container management commands [fwhunt_scan_docker.py:21-23]. It maps user-facing CLI verbs directly to underlying container command invocations and provides convenient aliases for module and bootloader workflows [fwhunt_scan_docker.py:180-188].

```mermaid
graph TD
    subgraph "Host CLI Entrypoint"
        A["cli()"] --> B["build()"]
        A --> C["analyze()"]
        A --> D["scan()"]
        A --> E["scan_firmware()"]
    end

    subgraph "Aliases & Mappings"
        C --> C1["analyze-module"]
        C --> C2["analyze-bootloader"]
        D --> D1["scan-module"]
        D --> D2["scan-bootloader"]
    end

    subgraph "Container Execution"
        B --> F["docker build -t fwhunt_scan ."]
        C --> G["docker run --rm -it -v ... fwhunt_scan analyze"]
        D --> H["docker run --rm -it -v ... fwhunt_scan scan"]
        E --> I["docker run --rm -it -v ... fwhunt_scan scan-firmware"]
    end

    classDef default font-family:monospace;
```
*Figure 1: Host CLI command routing and container orchestration in `fwhunt_scan_docker.py`.*

Sources: [fwhunt_scan_docker.py:21-190]()

---

## Volume Mounting and Data Flow Architecture

When interacting with files on the host system (such as individual EFI binaries or rule YAML files), `fwhunt_scan_docker.py` resolves absolute paths using `os.path.realpath()` and mounts them as read-only volumes (`:ro`) into standardized paths inside the container (e.g., `/tmp/module`, `/tmp/image`, `/tmp/rules`) [fwhunt_scan_docker.py:44-58, fwhunt_scan_docker.py:91-98, fwhunt_scan_docker.py:153-168].

```mermaid
sequenceDiagram
    participant User as Host User
    participant CLI as fwhunt_scan_docker.py (cli)
    participant Docker as Docker Engine
    participant Container as Container (fwhunt_scan_analyzer.py)

    User->>CLI: fwhunt-docker scan image.rom -r rule.yaml
    CLI->>CLI: Validate paths (os.path.isfile)
    CLI->>CLI: Resolve absolute paths (os.path.realpath)
    CLI->>Docker: docker run --rm -it -v host_img:/tmp/image:ro -v host_rule:/tmp/rule.yaml:ro fwhunt_scan scan-firmware /tmp/image -r /tmp/rule.yaml
    Docker->>Container: Execute entrypoint with mapped paths
    Container-->>User: Output scan results
```
*Figure 2: Data flow and volume mounting sequence for containerized scanning.*

Sources: [fwhunt_scan_docker.py:33-177], [Dockerfile:34-36]()

---

## Key Functions and Command Implementation

### `build()`
Builds the local container image tagged as `fwhunt_scan` using the current directory's `Dockerfile` [fwhunt_scan_docker.py:26-31].
* **Implementation**: Invokes `os.system("docker build -t fwhunt_scan .")` [fwhunt_scan_docker.py:30].

### `analyze(path: str)`
Validates a target EFI binary path on the host and runs the containerized module analyzer [fwhunt_scan_docker.py:33-64].
* **Aliases**: Registered under `analyze`, `analyze-module`, and `analyze-bootloader` [fwhunt_scan_docker.py:181-183].
* **Volume Mount**: Mounts target file to `/tmp/module:ro` [fwhunt_scan_docker.py:53].

### `scan(path: str, rule: List[str])`
Validates a target module and one or more rule files on the host, mounting each rule individually into the container under `/tmp/` before invoking the scanning engine [fwhunt_scan_docker.py:67-107].
* **Aliases**: Registered under `scan`, `scan-module`, and `scan-bootloader` [fwhunt_scan_docker.py:184-186].
* **Volume Mounts**: Mounts the EFI module at `/tmp/module:ro` and each rule at `/tmp/<filename>:ro` [fwhunt_scan_docker.py:91-98].

### `scan_firmware(image_path: str, rule: List[str], rules_dir: str, force: bool)`
Orchestrates whole-firmware image scanning by mounting a firmware image, and optionally a rules directory (`-d`) or explicit rule files (`-r`) [fwhunt_scan_docker.py:120-177].
* **Volume Mounts**: Mounts firmware image at `/tmp/image:ro`, individual rules at `/tmp/<filename>:ro`, and an entire rules directory at `/tmp/rules:ro` [fwhunt_scan_docker.py:153-168].

Sources: [fwhunt_scan_docker.py:26-188]()

---

# Page: Build, Packaging and CI

# Build, Packaging and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)

</details>



This section provides an overview of the build tooling, distribution packaging, containerization, and continuous integration (CI) pipelines used across the codebase. For detailed deep-dives into individual components, consult the child pages:
- [Packaging and Type Checking](#5.1)
- [Docker Image and Release Workflows](#5.2)
- [Testing](#5.3)

---

## 5.1 Packaging and Type Checking

The package is structured as a standard setuptools distribution defined in `setup.py` [setup.py:9-46] with runtime dependencies tracked in `requirements.txt` [setup.py:3-4]. Distribution bundles include static typing support via `py.typed` markers and `.pyi` stub files explicitly declared under `package_data` [setup.py:30-44], ensuring robust static analysis consumers using tools like mypy under strict settings.

For full details on the `setup.py` configuration, `MANIFEST.in` inclusion rules [MANIFEST.in:1-2], type stubs, and static checking configurations, see [Packaging and Type Checking](#5.1).

```mermaid
graph TD
    A["setup.py"] -->|"reads requirements"| B["requirements.txt"]
    A -->|"includes package data"| C["py.typed"]
    A -->|"bundles stubs"| D["uefi_analyzer.pyi"]
    A -->|"declares scripts"| E["fwhunt_scan_analyzer.py"]
```
*Figure 1: Packaging configuration and bundle inclusions.*

Sources: [setup.py:1-46](), [MANIFEST.in:1]()

---

## 5.2 Docker Image and Release Workflows

Containerization and deployment pipelines are managed via GitHub Actions workflows and a multi-stage Docker build process. The `docker-release.yml` workflow automates building and publishing container images to the GitHub Container Registry (`ghcr.io`) upon pushing to release branches [.github/workflows/docker-release.yml:1-43]. Inside the container, components such as `rizin` are built from source within a secure, non-root user environment.

For detailed instructions on the container build stages, security constraints, and release automation triggers, see [Docker Image and Release Workflows](#5.2).

```mermaid
graph TD
    A["push:release"] -->|"triggers"| B["docker-release.yml"]
    B --> C["docker/login-action"]
    B --> D["docker/metadata-action"]
    B --> E["docker/build-push-action"]
    E --> F["ghcr.io/binarly-io/fwhunt-scan"]
```
*Figure 2: Docker image release pipeline execution flow.*

Sources: [.github/workflows/docker-release.yml:1-42]()

---

## 5.3 Testing

Automated testing is executed via GitHub Actions within the `ci.yml` pipeline [.github/workflows/ci.yml:1-36]. The test suite matrix spans multiple Python versions (`3.9` through `3.13`), enforcing syntax checking via `flake8` and executing unit tests via `pytest` [.github/workflows/ci.yml:16-35]. 

For instructions on executing tests locally, writing internal test modules, and analyzing code coverage, see [Testing](#5.3).

```mermaid
graph TD
    A["push:master"] -->|"triggers matrix build"| B["ci.yml"]
    B --> C["actions/setup-python"]
    C --> D["flake8"]
    C --> E["pytest"]
```
*Figure 3: CI validation pipeline sequence.*

Sources: [.github/workflows/ci.yml:1-35]()

---

# Page: Packaging and Type Checking

# Packaging and Type Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [fwhunt_scan/py.typed](fwhunt_scan/py.typed)
- [mypy.ini](mypy.ini)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



## Purpose and Scope
This section covers the packaging infrastructure, distribution metadata, dependency management, static type checking configuration, and build automation for the `fwhunt-scan` codebase. It details how Python packaging files (`setup.py`, `pyproject.toml`, `MANIFEST.in`, `requirements.txt`) prepare the library for distribution, how PEP 561 compliance (`py.typed` and `.pyi` stubs) is enforced, how static analysis is governed by strict `mypy` rules, and how local tasks are automated via the `Makefile`.

---

## Package Configuration and Build Metadata

The distribution and installation of `fwhunt_scan` are defined by standard setuptools files and dependency specifications. 

- **`setup.py`**: Configures the package name as `fwhunt_scan`, version `2.3.8`, author details, and license (`GPL-3.0`) [setup.py:9-16](). It dynamically loads runtime dependencies from `requirements.txt` [setup.py:3-4]() and includes README documentation [setup.py:6-7](). It bundles CLI scripts (`fwhunt_scan_analyzer.py` and `fwhunt_scan_docker.py`) [setup.py:45]() and includes static type stubs and the `py.typed` marker via `package_data` [setup.py:30-44]().
- **`pyproject.toml`**: Specifies the build-system requirements using `setuptools.build_meta` [pyproject.toml:1-3]().
- **`MANIFEST.in`**: Ensures auxiliary files like `requirements.txt` are included in source distributions [MANIFEST.in:1]().
- **`requirements.txt`**: Declares core runtime dependencies including `click>=7`, `rzpipe==0.4.0`, `pyyaml~=6.0.1`, `shared_memory38` (for Python < 3.8), and `uefi_firmware>=1.10` [requirements.txt:1-5]().

```mermaid
graph TD
    A["setup.py"] -->|Reads| B["requirements.txt"]
    A -->|Includes Package Data| C["fwhunt_scan/py.typed"]
    A -->|Includes Stubs| D["*.pyi files"]
    E["pyproject.toml"] -->|Defines Build Backend| F["setuptools.build_meta"]
    G["MANIFEST.in"] -->|Bundles| B
```

Sources: `setup.py:1-46`, `MANIFEST.in:1-2`, `pyproject.toml:1-4`, `requirements.txt:1-5`

---

## Static Type Checking and Mypy Configuration

The codebase enforces strict static typing standards. PEP 561 compliance is declared via the marker file `fwhunt_scan/py.typed` [fwhunt_scan/py.typed:1](), and type definitions are exposed through a complete set of `.pyi` stub files alongside inline annotations.

### Mypy Strict Settings
The `mypy.ini` configuration file enforces strict checking parameters across the package [mypy.ini:1-5]():
- `warn_unused_configs = True` [mypy.ini:2]()
- `disallow_incomplete_defs = True` [mypy.ini:3]()
- `no_implicit_optional = True` [mypy.ini:4]()
- `disallow_untyped_calls = True` [mypy.ini:5]()

To handle external dependencies lacking type annotations, `mypy.ini` explicitly ignores missing imports for libraries such as `r2pipe`, `rzpipe`, `setuptools`, `shared_memory`, and `uefi_firmware` [mypy.ini:6-15]().

### Stub Files (`.pyi`)
`setup.py` explicitly bundles `.pyi` stubs for internal modules to provide clear type signatures for consumers of the library:
- `uefi_analyzer.pyi` [setup.py:33]()
- `uefi_extractor.pyi` [setup.py:34]()
- `uefi_protocols.pyi` [setup.py:35]()
- `uefi_scanner.pyi` [setup.py:36]()
- `uefi_smm.pyi` [setup.py:37]()
- `uefi_tables.pyi` [setup.py:38]()
- `uefi_te.pyi` [setup.py:39]()
- `uefi_types.pyi` [setup.py:40]()
- `uefi_utils.pyi` [setup.py:41]()
- `__init__.pyi` [setup.py:42]()

```mermaid
graph TD
    A["mypy.ini"] -->|Enforces Rules| B["fwhunt_scan"]
    B -->|Marked by| C["fwhunt_scan/py.typed"]
    B -->|Validated via| D["uefi_analyzer.pyi"]
    B -->|Validated via| E["uefi_scanner.pyi"]
    B -->|Ignored Missing Imports| F["rzpipe & uefi_firmware"]
```

Sources: `setup.py:30-44`, `mypy.ini:1-16`, `fwhunt_scan/py.typed:1-2`

---

## Code Quality and Linter Configuration

Code style and linting constraints are defined in `setup.cfg` for `flake8` [setup.cfg:1-7](). 

- **Ignores**: Disables specific lint checks to match project conventions (`E501` line length, `E402` module level import position, `W503` line break before binary operator, `E203` whitespace before punctuation) [setup.cfg:2]().
- **Exclusions**: Excludes version control and build directories (`.git`, `env`, `dist`, `build`) from linting passes [setup.cfg:3-7]().

Sources: `setup.cfg:1-8`

---

## Build Automation and Development Workflow

The `Makefile` standardizes local development tasks, environment provisioning, static analysis, and wheel generation [Makefile:1-30]().

Key targets provided by the `Makefile`:
- `setup`: Installs Python dependencies from `requirements.txt` into a local virtual environment (`./env`) [Makefile:12-13]().
- `clean`: Removes build artifacts, coverage reports, and distribution directories (`./build`, `./htmlcov`, `./dist`) [Makefile:15-18]().
- `blacken`: Runs the `black` code formatter across all `.py` files in `fwhunt_scan` [Makefile:20-21]().
- `check`: Executes tests via `pytest`, runs static type checking via `mypy` on `fwhunt_scan`, and runs `flake8` linting [Makefile:23-26]().
- `pkg`: Generates type stubs using `stubgen` and builds source and binary wheels (`sdist bdist_wheel`) via `setup.py` [Makefile:28-30]().

```mermaid
graph TD
    A["Makefile"] -->|Target setup| B["requirements.txt"]
    A -->|Target check| C["pytest & mypy & flake8"]
    A -->|Target pkg| D["stubgen & setup.py sdist bdist_wheel"]
    A -->|Target clean| E["rm build/dist/htmlcov"]
    A -->|Target blacken| F["black formatter"]
```

Sources: `Makefile:1-31`

---

# Page: Docker Image and Release Workflows

# Docker Image and Release Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [Dockerfile](Dockerfile)

</details>



## Purpose and Scope
This page details the packaging, containerization, and continuous integration/release infrastructure for `fwhunt-scan`. It covers the multi-stage `Dockerfile` design—specifically the compilation of the `rizin` reverse engineering framework from source, the creation of unprivileged runtime users, and the GitHub Actions workflows responsible for testing across multiple Python versions and publishing container images to the GitHub Container Registry (`ghcr.io`).

---

## 1. Dockerfile Implementation & Architecture

The container environment packages Python 3.11 alongside the native binary dependencies required for firmware disassembly and analysis. Because `fwhunt-scan` relies heavily on `rizin` and `rzpipe`, the container builds `rizin` directly from source (`v0.6.2`) using `meson` and `ninja`.

### Key Container Build Stages

1. **Base Image & Environment Setup**: The image starts from `python:3.11` [Dockerfile:1-1]() and sets the `LD_LIBRARY_PATH` environment variable to locate the compiled `librz` core libraries [Dockerfile:8-8]().
2. **System Dependencies**: Installs build utilities including `ninja-build`, `parallel`, and pins `meson==1.0.0` via `pip` [Dockerfile:10-12]().
3. **Unprivileged Security Context**: Creates a dedicated system user `fwhunt_scan` with UID `1001` to prevent executing analysis routines as the root user [Dockerfile:15-15]().
4. **Rizin Source Compilation**: Downloads the `rizin` source tarball (`v0.6.2`) into `/tmp`, configures the build via `meson build`, and installs it system-wide using `ninja -C build install` [Dockerfile:17-24]().
5. **Application Setup**: Copies `fwhunt_scan_analyzer.py`, `requirements.txt`, and the `fwhunt_scan` package directory into the application home directory `/home/fwhunt_scan/app/` [Dockerfile:27-29](). Installs Python dependencies [Dockerfile:32-32](), drops privileges via `USER fwhunt_scan` [Dockerfile:34-34](), and sets the default execution entrypoint [Dockerfile:36-36]().

```mermaid
graph TD
    PythonBaseImage["Python Base Image"] -->|Dockerfile:1-1| InstallSysDeps["Install System Dependencies"]
    InstallSysDeps -->|Dockerfile:10-12| SetupUser["Create fwhunt_scan User"]
    SetupUser -->|Dockerfile:15-15| DownloadRizin["Download rizin-src-v0.6.2"]
    DownloadRizin -->|Dockerfile:17-20| CompileRizin["Compile with Meson and Ninja"]
    CompileRizin -->|Dockerfile:22-24| CopyAppFiles["Copy Application Files"]
    CopyAppFiles -->|Dockerfile:27-29| InstallPythonReqs["Install Python Requirements"]
    InstallPythonReqs -->|Dockerfile:32-32| DropPrivileges["Switch to fwhunt_scan User"]
    DropPrivileges -->|Dockerfile:34-34| SetEntrypoint["Configure Entrypoint"]
    SetEntrypoint -->|Dockerfile:36-36| ContainerReady["Container Ready for Execution"]

    classDef default stroke:#000,fill:none;
```
*Sources: [Dockerfile:1-36]()*

---

## 2. Continuous Integration Workflow (CI)

The CI pipeline runs automated checks on every push to the `master` branch [.github/workflows/ci.yml:4-8](). It uses a matrix strategy to guarantee compatibility across multiple Python versions (`3.9`, `3.10`, `3.11`, `3.12`, `3.13`) on an `ubuntu-24.04` runner [.github/workflows/ci.yml:12-18]().

### CI Pipeline Execution Steps

* **Linting**: Installs `flake8` and scans the codebase for syntax errors and undefined names (`E9, F63, F7, F82`) [.github/workflows/ci.yml:26-30]().
* **Testing**: Installs package requirements alongside `pytest` and runs the test suite [.github/workflows/ci.yml:31-35]().

```mermaid
graph TD
    TriggerCI["Push to master Branch"] -->|.github/workflows/ci.yml:6-8| MatrixSetup["Matrix Python Setup 3.9-3.13"]
    MatrixSetup -->|.github/workflows/ci.yml:16-18| CheckoutCode["Checkout Repository"]
    CheckoutCode -->|.github/workflows/ci.yml:21-21| SetupPython["Setup Python Version"]
    SetupPython -->|.github/workflows/ci.yml:22-25| RunFlake8["Lint with flake8"]
    RunFlake8 -->|.github/workflows/ci.yml:26-30| RunPytest["Execute Test Suite via pytest"]
    RunPytest -->|.github/workflows/ci.yml:31-35| CIDone["CI Verification Complete"]

    classDef default stroke:#000,fill:none;
```
*Sources: [.github/workflows/ci.yml:1-35]()*

---

## 3. Docker Release Workflow

The automated container release workflow triggers whenever code is pushed to the `release` branch [.github/workflows/docker-release.yml:3-5](). It builds and publishes the production image to the GitHub Container Registry (`ghcr.io`).

### Release Workflow Configuration Details

* **Registry Configuration**: Targets `ghcr.io` using the repository name and tags images with the current commit SHA (`${{ github.sha }}`) [.github/workflows/docker-release.yml:7-11]().
* **Authentication**: Logs into the container registry using repository secrets (`ACTOR` and `TOKEN`) [.github/workflows/docker-release.yml:23-28]().
* **Metadata Extraction**: Utilizes `docker/metadata-action` to generate appropriate tags and OCI labels [.github/workflows/docker-release.yml:30-35]().
* **Build & Push**: Executes `docker/build-push-action` using the local `Dockerfile` context and pushes the resulting image to the registry [.github/workflows/docker-release.yml:36-42]().

```mermaid
graph TD
    TriggerRelease["Push to release Branch"] -->|.github/workflows/docker-release.yml:3-5| CheckoutRelease["Checkout Repository"]
    CheckoutRelease -->|.github/workflows/docker-release.yml:20-21| RegistryLogin["Log in to GHCR"]
    RegistryLogin -->|.github/workflows/docker-release.yml:23-28| ExtractMeta["Extract Docker Metadata"]
    ExtractMeta -->|.github/workflows/docker-release.yml:30-35| BuildAndPush["Build and Push Docker Image"]
    BuildAndPush -->|.github/workflows/docker-release.yml:36-43| ReleaseComplete["Image Published to ghcr.io"]

    classDef default stroke:#000,fill:none;
```
*Sources: [.github/workflows/docker-release.yml:1-42]()*

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [fwhunt_scan/test_internal.py](fwhunt_scan/test_internal.py)

</details>



The purpose of this page is to document the testing framework and procedures used in `fwhunt-scan`, including the internal tests defined in `fwhunt_scan/test_internal.py`, the `pytest` and `unittest` integration, CI pipeline execution via GitHub Actions, and instructions for running tests locally.

## 1. Test Suite Architecture

The `fwhunt-scan` package includes self-tests covering internal components such as UEFI protocol GUID conversions, byte alignments, and structural lookups. These tests reside within `fwhunt_scan/test_internal.py` and utilize Python's standard `unittest` framework.

### Test Cases and Data Flow
The internal test suite validates core protocol mapping entities like `PROTOCOLS_GUIDS` and `GUID_FROM_VALUE` to ensure that raw byte representations, string values, and symbolic protocol names match expected specifications.

```mermaid
graph TD
    sub5[""fwhunt_scan/test_internal.py""] -->|"tests"| sub6[""fwhunt_scan/uefi_protocols.py""]
    sub6 -->|"validates"| sub7[""PROTOCOLS_GUIDS & GUID_FROM_VALUE""]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [.github/workflows/ci.yml](), [fwhunt_scan/test_internal.py]() [1-36]*

## 2. Running Tests Locally

To execute the test suite locally, ensure that your development environment is set up with all required dependencies, including `pytest` and package requirements.

### Local Execution Steps

1. Install package requirements and development testing tools:
   ```bash
   pip install -r requirements.txt
   pip install pytest
   ```

2. Run the test suite using `pytest`:
   ```bash
   pytest
   ```

3. Alternatively, you can run the internal test module directly via Python:
   ```bash
   python3 -m unittest fwhunt_scan/test_internal.py
   ```

*Sources: [.github/workflows/ci.yml](), [fwhunt_scan/test_internal.py]() [34-36]*

## 3. Continuous Integration (CI) Integration

Automated testing is enforced across multiple Python versions using GitHub Actions. The CI workflow is defined in `.github/workflows/ci.yml`.

### CI Pipeline Workflow
The CI pipeline performs the following steps on every push to the `master` branch across matrix configurations for Python versions `3.9` through `3.13`:
1. **Checkout Repository**: Uses `actions/checkout@v4` to fetch the source code.
2. **Setup Python**: Configures the targeted Python matrix version using `actions/setup-python@v5`.
3. **Linting**: Installs and runs `flake8` to catch syntax errors and undefined names (`flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics`).
4. **Testing**: Installs project dependencies from `requirements.txt`, installs `pytest`, and runs the test suite.

```mermaid
graph TD
    A["Push to master"] --> B["GitHub Actions CI Matrix (Python 3.9 - 3.13)"]
    B --> C["actions/checkout@v4"]
    C --> D["actions/setup-python@v5"]
    D --> E["Linting (flake8)"]
    E --> F["Install dependencies (requirements.txt + pytest)"]
    F --> G["Run pytest"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [.github/workflows/ci.yml] [1-36]*

---

Sources:
- [.github/workflows/ci.yml]() [1-36]
- [fwhunt_scan/test_internal.py]() [1-36]

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fwhunt_scan/uefi_analyzer.py](fwhunt_scan/uefi_analyzer.py)
- [fwhunt_scan/uefi_extractor.py](fwhunt_scan/uefi_extractor.py)
- [fwhunt_scan/uefi_scanner.py](fwhunt_scan/uefi_scanner.py)

</details>



This page defines UEFI architectural terminology and project-specific concepts used throughout the `fwhunt-scan` codebase. Each entry details the theoretical definition, its role in firmware analysis or rule matching, and citations to the corresponding implementation files and classes.

---

## 1. UEFI Architecture and Firmware Terms

### Boot Services and Runtime Services
* **Boot Services (`g_bs`)**: UEFI system services available to drivers and applications only during the boot phase (prior to `ExitBootServices()`). These include memory allocation, protocol handling, and event management. In `fwhunt-scan`, boot services offsets and function tables are defined in `EFI_BOOT_SERVICES_64_BIT` and analyzed via `UefiAnalyzer`.
* **Runtime Services (`g_rt`)**: UEFI system services that remain accessible to the operating system after boot, such as variable access (`SetVariable`, `GetVariable`) and time management, defined in `EFI_RUNTIME_SERVICES_64_BIT`.

Sources: `[fwhunt_scan/uefi_tables.py:23-25]()`, `[fwhunt_scan/uefi_analyzer.py:109-123]()`

### DXE (Driver Execution Environment)
The central phase of UEFI boot where platform drivers, peripheral drivers, and security modules execute. DXE drivers discover hardware, install protocols, and build up the UEFI environment. In `fwhunt-scan`, DXE binaries are identified and extracted using `UefiExtractor` under specific file type classifications (`.dxe`, `.dxe.core`).

Sources: `[fwhunt_scan/uefi_extractor.py:12-14](), [fwhunt_scan/uefi_extractor.py:58-71]()`

### Firmware Volume (FV)
A contiguous region of flash memory structured according to the PI (Platform Initialization) specification. Firmware Volumes contain files, sections, and compressed blocks. The extractor locates FVs by searching for the `_FVH` signature and utilizing `uefi_firmware`.

Sources: `[fwhunt_scan/uefi_extractor.py:79-81](), [fwhunt_scan/uefi_extractor.py:136-141]()`

### GUID (Globally Unique Identifier)
A 128-bit integer used to uniquely identify UEFI protocols, PPIs, firmware files, and sections. In the codebase, GUIDs are parsed from byte streams into `UefiGuid`, `UefiProtocolGuid`, or string representations via `GUID_FROM_BYTES`.

Sources: `[fwhunt_scan/uefi_protocols.py:20](), [fwhunt_scan/uefi_types.py:33-35]()`

### NVRAM Variable
Non-volatile storage variables managed through runtime services (`GetVariable`, `SetVariable`). FwHunt rules can target specific NVRAM variables by name and GUID. They are represented in code via the `NvramVariable` class and parsed in rule variants.

Sources: `[fwhunt_scan/uefi_types.py:31](), [fwhunt_scan/uefi_scanner.py:152-176]()`

### PEI (Pre-EFI Initialization) and PPI
* **PEI**: The early boot phase responsible for initializing memory and preparing the CPU for DXE. PEI modules are called PEIMs (`.peim`).
* **PPI (Pei Program Interface)**: The PEI equivalent of a DXE protocol. PPIs are structures identified by GUIDs that allow PEIMs to communicate. PEI services and PPI lists are cached and parsed within `UefiAnalyzer`.

Sources: `[fwhunt_scan/uefi_extractor.py:64](), [fwhunt_scan/uefi_analyzer.py:112-113]()`

### SMM (System Management Mode), SMI, and SMST
* **SMM**: A highly privileged, isolated processor mode used for system-wide functions like power management and hardware control. SMM modules (`.smm`) contain SMI handlers.
* **SMI (System Management Interrupt)**: An interrupt that forces the CPU into SMM. Software SMIs (SwSmi) allow OS/firmware interaction with SMM handlers.
* **SMST (System Management System Table)**: The SMM counterpart to the UEFI System Table, providing boot/runtime services specific to SMM environment.
* **Analysis**: SMM handlers (`SmiHandler`, `ChildSwSmiHandler`) and SMST references are detected and unpacked in `uefi_smm.py`.

Sources: `[fwhunt_scan/uefi_smm.py]()`, `[fwhunt_scan/uefi_analyzer.py:19-132]()`

### TE (Terse Executable)
A stripped-down PE/COFF image format commonly used in UEFI PEI and DXE modules to reduce overhead by omitting standard PE headers. The `TerseExecutableParser` class parses TE headers, sections, and base addresses.

Sources: `[fwhunt_scan/uefi_te.py]()`, `[fwhunt_scan/uefi_analyzer.py:28-85]()`

---

Diagram: UEFI Conceptual Bridge to Code Entities
```mermaid
graph TD
    FV["FirmwareVolume"] -->|parsed_by| UE["UefiExtractor"]
    UE -->|extracts| UB["UefiBinary"]
    UB -->|type_.smm| SMM["SMM Module"]
    UB -->|type_.dxe| DXE["DXE Module"]
    UB -->|type_.peim| PEI["PEI Module"]
    SMM -->|analyzed_by| US["uefi_smm.py"]
    US -->|detects| SMST["SmstList / SmiHandler"]
    DXE -->|analyzed_by| UA["UefiAnalyzer"]
    UA -->|extracts| BS["EFI_BOOT_SERVICES_64_BIT"]
    UA -->|extracts| RT["EFI_RUNTIME_SERVICES_64_BIT"]
    PEI -->|extracts| PPI["_ppi_list"]
```
Sources: `[fwhunt_scan/uefi_extractor.py:57-168]()`, `[fwhunt_scan/uefi_analyzer.py:58-133]()`, `[fwhunt_scan/uefi_smm.py]()`

---

## 2. Analysis and Disassembly Engine Terms

### rizin and rzpipe
* **rizin**: An open-source reverse engineering framework and command-line tool used as the underlying disassembly and analysis engine. `fwhunt-scan` requires rizin `v0.6.2`.
* **rzpipe**: Python bindings that communicate with rizin via pipes or shared memory (`shm://`), used in `UefiAnalyzer` to execute commands (`aaaa`, `pdbj`, `izzj`) and query analysis results.

Sources: `[fwhunt_scan/uefi_analyzer.py:17-119]()`, `[README.md:15]()`

### ESIL (Evaluable Strings Intermediate Language)
A register-transfer language used by rizin to describe instruction semantics. `fwhunt-scan` parses ESIL expressions in `_pei_service_args_num` to trace stack pointer modifications and extract argument counts for PEI service invocations.

Sources: `[fwhunt_scan/uefi_analyzer.py:175-186]()`, `[fwhunt_scan/uefi_utils.py]()`

---

Diagram: Disassembly Engine Integration Bridge
```mermaid
graph TD
    Blob["BinaryBlob / FilePath"] -->|passed_to| UA["UefiAnalyzer"]
    UA -->|opens_via| RP["rzpipe.open"]
    RP -->|communicates_with| RZ["rizin Engine"]
    RZ -->|runs_analysis| AAAA["aaaa command"]
    RZ -->|returns_disassembly| PDBJ["pdbj json parser"]
    PDBJ -->|evaluates| ESIL["esil expressions"]
    ESIL -->|computes_args| PEI["_pei_service_args_num"]
```
Sources: `[fwhunt_scan/uefi_analyzer.py:61-102](), [fwhunt_scan/uefi_analyzer.py:163-186]()`

---

## 3. FwHunt Rule Model Terms

### FwHunt Rule (`UefiRule`)
A structured YAML document defining metadata, targets, volume GUIDs, and detection criteria (variants) for vulnerable UEFI modules.

Sources: `[fwhunt_scan/uefi_scanner.py]()`

### Variant (`UefiRuleVariant`)
An alternative detection path or sub-rule within a `UefiRule`. Each variant encapsulates distinct match collections for strings, wide strings, hex strings, NVRAM variables, protocols, and code patterns.

Sources: `[fwhunt_scan/uefi_scanner.py:45-185]()`

### Code Pattern (`CodePattern`)
A rule element representing specific assembly instruction patterns or byte sequences to be matched within binary code, optionally constrained to a specific function or section (`place`).

Sources: `[fwhunt_scan/uefi_scanner.py:26-43]()`

### Universal Rule
A rule that does not specify target volume GUIDs or module types, or leaves code pattern execution places unspecified (`unspecified = True`), causing the scanner to evaluate the rule across all modules or the entire binary.

Sources: `[fwhunt_scan/uefi_scanner.py:33]()`

---

Diagram: Rule Model Bridge to Code Entities
```mermaid
graph TD
    YAML["FwHunt YAML Rule"] -->|instantiates| UR["UefiRule"]
    UR -->|contains| URV["UefiRuleVariant"]
    URV -->|defines| CP["CodePattern"]
    CP -->|checks| Unspecified["unspecified: bool"]
    URV -->|defines| NV["NvramVariable"]
    URV -->|defines| ST["strings / wide_strings"]
    URV -->|defines| PR["protocols"]
    URV -->|evaluated_by| US["UefiScanner"]
```
Sources: `[fwhunt_scan/uefi_scanner.py:26-185]()`

---
Sources: `[README.md]()`, `[fwhunt_scan/uefi_analyzer.py]()`, `[fwhunt_scan/uefi_scanner.py](), [fwhunt_scan/uefi_extractor.py]()`, `[fwhunt_scan/uefi_smm.py](), [fwhunt_scan/uefi_te.py]()`, `[fwhunt_scan/uefi_tables.py](), [fwhunt_scan/uefi_types.py]()`