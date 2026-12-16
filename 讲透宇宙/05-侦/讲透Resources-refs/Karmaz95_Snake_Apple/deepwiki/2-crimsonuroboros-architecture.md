<!-- source: DeepWiki mcp.deepwiki.com · repo Karmaz95/Snake_Apple · page 2 CrimsonUroboros: Architecture · fetched 2026-11-16 -->

# CrimsonUroboros: Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App Bundle Extension/python/CrimsonUroboros.py](App Bundle Extension/python/CrimsonUroboros.py)
- [VIII. Sandbox/custom/sbpl_compiler_wrapper.c](VIII. Sandbox/custom/sbpl_compiler_wrapper.c)
- [VIII. Sandbox/python/CrimsonUroboros.py](VIII. Sandbox/python/CrimsonUroboros.py)
- [X. NU/python/CrimsonUroboros.py](X. NU/python/CrimsonUroboros.py)
- [tests/CrimsonUroboros.py](tests/CrimsonUroboros.py)
- [tests/test_CrimsonUroboros.py](tests/test_CrimsonUroboros.py)

</details>



CrimsonUroboros is the core analysis tool in the Snake_Apple project, designed for comprehensive analysis of macOS binaries and app bundles. This document describes the architectural design of CrimsonUroboros, focusing on its modular class hierarchy, component interactions, and processing workflow.

For information about using specific analysis features of CrimsonUroboros, see the respective feature pages such as [Mach-O Binary Analysis](#3) or [macOS Security Mechanisms](#4).

## Architectural Overview

CrimsonUroboros uses a layered architecture built on a hierarchical inheritance model. Each layer adds specialized analysis capabilities while preserving core functionality. The system consists of three primary components:

1. **Snake Class Hierarchy**: The foundation of the architecture, where each "Snake" class extends the previous one
2. **Processors**: Specialized components that handle specific analysis tasks
3. **SnakeHatchery**: The initialization system that creates and configures instances of the Snake classes

```mermaid
flowchart TB
    subgraph "Initialization Layer"
        SH["SnakeHatchery"]
        BP["BundleProcessor"]
        SH --> BP
    end

    subgraph "Snake Class Hierarchy"
        direction BT
        S0["SnakeAppBundleExtension"]
        S1["SnakeI (Mach-O Analysis)"]
        S2["SnakeII (Code Signing)"]
        S3["SnakeIII (Checksec)"]
        S4["SnakeIV (Dylib Analysis)"]
        S5["SnakeV (Dyld)"]
        S6["SnakeVI (AMFI)"]
        S7["SnakeVII (Antivirus)"]
        S8["SnakeVIII (Sandbox)"]
        S9["SnakeIX (TCC)"]
        S10["SnakeX (NU)"]
        
        S0 <-- extends -- S1
        S1 <-- extends -- S2
        S2 <-- extends -- S3
        S3 <-- extends -- S4
        S4 <-- extends -- S5
        S5 <-- extends -- S6
        S6 <-- extends -- S7
        S7 <-- extends -- S8
        S8 <-- extends -- S9
        S9 <-- extends -- S10
    end

    subgraph "Processors Layer"
        MP["MachOProcessor"]
        CSP["CodeSigningProcessor"]
        CP["ChecksecProcessor"]
        DP["DylibProcessor"]
        DyP["DyldProcessor"]
        AP["AMFIProcessor"]
        AVP["AntivirusProcessor"]
        SP["SandboxProcessor"]
        TP["TCCProcessor"]
        NP["NUProcessor"]
    end
    
    SH --> S10
    S1 --- MP
    S2 --- CSP
    S3 --- CP
    S4 --- DP
    S5 --- DyP
    S6 --- AP
    S7 --- AVP
    S8 --- SP
    S9 --- TP
    S10 --- NP
```

Sources: [tests/test_CrimsonUroboros.py:33-1000](), [VIII. Sandbox/python/CrimsonUroboros.py:21-269]()

## Core Components

### SnakeHatchery

SnakeHatchery is the bootstrapping component of CrimsonUroboros. It handles initialization, path validation, and creates instances of the appropriate Snake class.

Key responsibilities:
- Validates input file paths for Mach-O binaries and App Bundles
- Initializes global binary parsers and processors
- Creates and configures the appropriate Snake class instance
- Delegates processing to specialized processor components

```mermaid
classDiagram
    class SnakeHatchery {
        +args
        +snake_class
        +bundle_path
        +file_path
        +hatch()
        -pathExistanceCheck()
        -bundleInit()
        -filePathInit()
        -binaryInit()
    }
    
    SnakeHatchery --> BundleProcessor : initializes
    SnakeHatchery --> "Snake Classes" : instantiates
```

Sources: [VIII. Sandbox/python/CrimsonUroboros.py:21-109](), [X. NU/python/CrimsonUroboros.py:21-109]()

### Snake Class Hierarchy

The Snake class hierarchy is the backbone of CrimsonUroboros. Each Snake class adds more specialized analysis capabilities, building on the foundation provided by its parent class.

```mermaid
classDiagram
    SnakeAppBundleExtension <|-- SnakeI
    SnakeI <|-- SnakeII
    SnakeII <|-- SnakeIII
    SnakeIII <|-- SnakeIV
    SnakeIV <|-- SnakeV
    SnakeV <|-- SnakeVI
    SnakeVI <|-- SnakeVII
    SnakeVII <|-- SnakeVIII
    SnakeVIII <|-- SnakeIX
    SnakeIX <|-- SnakeX
    
    class SnakeAppBundleExtension {
        +printBundleStructure()
        +printBundleInfo()
        +printBundleInfoSyntax()
        +printBundleFrameworks()
        +printBundlePlugIns()
        +printBundleId()
    }
    
    class SnakeI {
        +binary
        +file_path
        +getFileType()
        +getHeaderFlags()
        +getSegments()
        +getSections()
        +getSymbols()
        +findAllStringsInBinary()
        +dumpData()
        ... many more methods
    }
    
    class SnakeII {
        +isSigValid()
        +getCodeSignature()
        +getCodeSignatureRequirements()
        +printEntitlements()
        +extractCMS()
    }
    
    class SnakeIII {
        +isStackCanaryEnabled()
        +isARCEnabled()
        +isPIEEnabled()
        +isRestrictEnabled()
        ... other security checks
    }
    
    class SnakeIV {
        +analyzeDylibs()
        +resolveDylibPath()
        +checkDylibHijacking()
    }
```

Sources: [tests/test_CrimsonUroboros.py:33-1000](), [VIII. Sandbox/python/CrimsonUroboros.py:222-269](), [VIII. Sandbox/python/CrimsonUroboros.py:430-916]()

#### SnakeAppBundleExtension

The base class that provides functionality for analyzing macOS App Bundles. It includes methods for examining bundle structure, frameworks, plugins, and Info.plist content.

Sources: [VIII. Sandbox/python/CrimsonUroboros.py:222-269](), [App Bundle Extension/python/CrimsonUroboros.py:211-249]()

#### SnakeI: Mach-O Analysis

Extends SnakeAppBundleExtension to add Mach-O binary analysis capabilities. This class handles basic binary parsing, segment/section analysis, symbol extraction, and more.

Sources: [VIII. Sandbox/python/CrimsonUroboros.py:430-916](), [X. NU/python/CrimsonUroboros.py:430-916]()

#### SnakeII: Code Signing

Extends SnakeI to add code signature analysis, including verification, extraction of entitlements, and handling of code signing requirements.

Sources: [App Bundle Extension/python/CrimsonUroboros.py:919-945]()

### Processor Components

CrimsonUroboros uses specialized processor components to handle specific aspects of binary analysis. Each processor corresponds to a specific Snake class in the hierarchy.

```mermaid
classDiagram
    class MachOProcessor {
        +macho_magic_numbers
        +process(args)
        +isFileMachO(file_path)
        +parseFatBinary(file_path)
    }
    
    class CodeSigningProcessor {
        +process(args)
    }
    
    class BundleProcessor {
        +bundle_path
        +info_plist_path
        +frameworks_path
        +plugins_path
        +process(args)
        +getBundleStructure()
        +getBundleInfo()
        +checkBundleInfoSyntax()
    }
    
    MachOProcessor --> "snake_instance" : uses
    CodeSigningProcessor --> "snake_instance" : uses
    BundleProcessor --> "snake_instance" : uses
```

Sources: [VIII. Sandbox/python/CrimsonUroboros.py:110-221](), [VIII. Sandbox/python/CrimsonUroboros.py:271-409]()

#### MachOProcessor

Responsible for validating, parsing, and processing Mach-O binaries. It handles the extraction of basic binary information such as file type, header flags, segments, sections, symbols, and strings.

Key features:
- Detects valid Mach-O binary files
- Parses universal (fat) binaries
- Extracts ARM64 Mach-O binaries for analysis
- Processes various Mach-O analysis command-line arguments

Sources: [VIII. Sandbox/python/CrimsonUroboros.py:271-409](), [X. NU/python/CrimsonUroboros.py:271-409]()

#### BundleProcessor

Handles the analysis of macOS App Bundles, including extracting information from Info.plist, and examining bundle structure, frameworks, and plugins.

Key features:
- Extracts and validates bundle structure
- Parses Info.plist files
- Identifies frameworks and plugins
- Locates the main executable in the bundle

Sources: [VIII. Sandbox/python/CrimsonUroboros.py:110-221](), [X. NU/python/CrimsonUroboros.py:110-221]()

## Execution Flow

CrimsonUroboros follows a specific execution flow from command-line arguments to result presentation:

```mermaid
sequenceDiagram
    participant User
    participant CLI as Command Line Interface
    participant SH as SnakeHatchery
    participant BP as BundleProcessor
    participant SI as Snake Instance
    participant Proc as Processors

    User->>CLI: Execute with arguments
    CLI->>SH: Create(args, snake_class)
    SH->>SH: pathExistanceCheck()
    SH->>BP: bundleInit()
    SH->>SH: filePathInit()
    SH->>SH: binaryInit()
    Note over SH: Creates binary parser
    SH->>SI: Create Snake instance
    SH->>BP: process(args)
    BP->>SI: Call analysis methods
    Note over BP,SI: Only if bundle specified
    CLI->>Proc: process(args)
    Proc->>SI: Call analysis methods
    SI->>User: Display results
```

Sources: [VIII. Sandbox/python/CrimsonUroboros.py:41-67](), [tests/test_CrimsonUroboros.py:166-196]()

### Initialization Process

1. **SnakeHatchery Creation**: The system begins by creating a SnakeHatchery instance with command-line arguments and the desired Snake class (typically the most derived class like SnakeX).

2. **Path Validation**: The SnakeHatchery validates the existence of input file paths for both binaries and App Bundles.

3. **Bundle Initialization**: If an App Bundle is specified, the BundleProcessor is initialized to handle bundle-specific operations.

4. **Binary Initialization**: The system attempts to parse the binary file using the MachOProcessor, extracting the ARM64 Mach-O binary if present.

5. **Snake Instance Creation**: The appropriate Snake class is instantiated with the parsed binary and file path.

Sources: [VIII. Sandbox/python/CrimsonUroboros.py:41-109](), [X. NU/python/CrimsonUroboros.py:41-109]()

### Processing Workflow

After initialization, the system processes the binary based on the command-line arguments:

1. **Bundle Processing**: If an App Bundle was specified, the BundleProcessor processes bundle-specific arguments.

2. **Binary Processing**: The appropriate processor (MachOProcessor, CodeSigningProcessor, etc.) processes binary-specific arguments.

3. **Analysis Execution**: The Snake instance methods are called to perform the requested analysis operations.

4. **Result Presentation**: Analysis results are presented to the user through standard output or saved to files.

Sources: [VIII. Sandbox/python/CrimsonUroboros.py:110-126](), [VIII. Sandbox/python/CrimsonUroboros.py:271-409]()

## Design Patterns and Principles

CrimsonUroboros employs several key design patterns and principles:

### Inheritance-Based Modular Design

The Snake class hierarchy uses inheritance to build progressively more capable analysis tools. Each class adds specialized functionality while inheriting the capabilities of its parent classes.

```mermaid
graph TD
    A["SnakeAppBundleExtension"] -->|"App Bundle Analysis"| B["SnakeI"]
    B -->|"Mach-O Analysis"| C["SnakeII"]
    C -->|"Code Signing"| D["SnakeIII"]
    D -->|"Security Checks"| E["SnakeIV"]
    E -->|"Dylib Analysis"| F["SnakeV"]
    F -->|"Dynamic Linker"| G["SnakeVI"]
    G -->|"AMFI Analysis"| H["SnakeVII"]
    H -->|"Antivirus Features"| I["SnakeVIII"]
    I -->|"Sandbox Analysis"| J["SnakeIX"]
    J -->|"TCC Analysis"| K["SnakeX"]
    K -->|"NU Features"| L["Complete Analysis Tool"]
```

Sources: [tests/test_CrimsonUroboros.py:33-1000](), [VIII. Sandbox/python/CrimsonUroboros.py:222-269](), [VIII. Sandbox/python/CrimsonUroboros.py:430-916]()

### Processor-Based Command Processing

CrimsonUroboros uses specialized processor components to handle specific categories of command-line arguments. This separation of concerns keeps the code modular and maintainable.

### Global Instance Pattern

The system uses global variables (`snake_instance`, `bundle_processor`, and `binaries`) to share state between components. While this approach has advantages for simplicity, it also introduces some coupling between components.

### Command Pattern

The command-line interface uses a form of the Command pattern, where each flag triggers specific analysis methods on the Snake instance.

## Summary

CrimsonUroboros uses a layered architecture built on a hierarchical inheritance model to provide comprehensive analysis of macOS binaries and App Bundles. The system is designed to be modular and extensible, with each layer adding more specialized analysis capabilities.

Key architectural components include:
- The Snake class hierarchy, which builds progressively more capable analysis tools
- Specialized processor components that handle specific aspects of binary analysis
- The SnakeHatchery system for initialization and configuration

This architecture allows CrimsonUroboros to provide a comprehensive set of analysis tools for macOS security research and binary analysis.

---

