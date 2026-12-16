<!-- source: DeepWiki mcp.deepwiki.com · repo KasperskyLab/hrtng · page 3 Core Features Overview · fetched 2026-11-16 -->

# Core Features Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [bin/plugins/literal.txt](bin/plugins/literal.txt)

</details>



This document provides a summary of the main capabilities of the HRTNG (Hex-Rays Tools Next Generation) plugin. HRTNG extends IDA Pro and Hex-Rays decompiler with powerful features for reverse engineering complex software, particularly focusing on deobfuscation, type inference, structure analysis, and string decryption. For specific details on individual features, please refer to their dedicated wiki pages.

## Core Systems Architecture

HRTNG is organized as a collection of interconnected systems that enhance different aspects of the reverse engineering process. Each system targets specific challenges faced during the analysis of complex software.

```mermaid
flowchart TB
    subgraph "HRTNG Plugin Core Systems"
        CodeAnalysis["Code Analysis Systems"]
        TypeManagement["Type Management Systems"]
        DecryptionSystems["String & Data Decryption"]
        UIExtensions["IDA UI Extensions"]
    end

    CodeAnalysis --> Deobfuscation["Deobfuscation Pipeline"]
    CodeAnalysis --> CodeRecognition["Code Recognition"]
    
    TypeManagement --> StructManip["Structure Manipulation"]
    TypeManagement --> TypeInference["Type Inference"]
    TypeManagement --> MSIG["Microcode Signatures"]
    
    DecryptionSystems --> StringDetection["String Detection"]
    DecryptionSystems --> Decryptors["Decryption Methods"]
    DecryptionSystems --> Appcall["Appcall System"]
    
    UIExtensions --> MenuIntegration["IDA Menu Integration"]
    UIExtensions --> ContextMenus["Context Menus"]
    UIExtensions --> CustomViews["Custom Views"]
    
    User(["Reverse Engineer"]) -.-> UIExtensions
    UIExtensions -.-> CodeAnalysis
    UIExtensions -.-> TypeManagement
    UIExtensions -.-> DecryptionSystems
```

Sources: [src/hrtng.cpp:45-61](), [README.md:17-89]()

## Deobfuscation Features

HRTNG provides a comprehensive set of deobfuscation tools that operate at different levels of the Hex-Rays decompilation process. The deobfuscation pipeline hooks into the Hex-Rays maturity stages to optimize and transform obfuscated code into more readable representations.

```mermaid
flowchart LR
    Input["Obfuscated Code"] --> Decompiler["Hex-Rays Decompiler"]
    
    subgraph "HRTNG Deobfuscation Pipeline"
        direction TB
        Preprocess["deob_preprocess"]
        PreOpt["deob_preoptimized"]
        MicroOpt["Microcode Optimizers"]
        Unflat["Control Flow Unflattener"]
        Deinline["De-inlining"]
        ApiHash["API Hash Resolution"]
        ConstRepl["Literal Replacement"]
        PostProcess["deob_postprocess"]
    end
    
    Decompiler --> Preprocess
    Preprocess --> PreOpt
    PreOpt --> MicroOpt
    MicroOpt --> Unflat
    MicroOpt --> Deinline
    MicroOpt --> ApiHash
    MicroOpt --> ConstRepl
    ConstRepl --> PostProcess
    PostProcess --> Output["Deobfuscated Code"]
```

### Key Deobfuscation Components:

1.  **Control Flow Unflattening**: Recovers original program flow from flattened control structures commonly used in obfuscated code. This feature identifies and eliminates dispatcher patterns to restore natural control flow. For details, see [Control Flow Unflattening](#4.1).

2.  **De-inlining**: Detects code patterns that represent inlined functions and extracts them into separate logical units, making the code more readable and modular. For details, see [De-inlining](#4.2).

3.  **API Hash Resolution**: Automatically identifies API function hashes and resolves them to actual function names, revealing the purpose of obfuscated API calls. For details, see [API Hash Resolution](#4.4).

4.  **Microcode Optimizers**: Applies various optimizations at the microcode level to simplify obfuscated constructs into more readable equivalents. For details, see [Microcode Optimization](#4.3).

Sources: [src/hrtng.cpp:55-58](), [README.md:38-42]()

## Type Management and Analysis

HRTNG provides comprehensive tools for type management and analysis, which are essential for understanding complex data structures in binary code.

```mermaid
graph TD
    subgraph "Type Management System"
        Structs["Structure Analysis"]
        TypeRecog["Type Recognition"]
        TypeProp["Type Propagation"]
        MSIG["Microcode Signatures"]
    end
    
    Structs --> StructOps["Structure Operations"]
    Structs --> VTables["VTBL Creation"]
    Structs --> StructBuilder["Interactive Structure Builder"]
    
    TypeRecog --> ShapeRecog["Type Shape Recognition"]
    TypeRecog --> VarReuse["Variable Reuse Detection"]
    TypeRecog --> TypeCast["Type Casting Tools"]
    
    TypeProp --> VariableRename["Automatic Variable Renaming"]
    TypeProp --> LiteralEnum["Literal/Enum Recognition"]
    
    MSIG --> MSIGCreate["Create Signatures"]
    MSIG --> MSIGMatch["Match Functions to Signatures"]
    MSIG --> MSIGApply["Apply Type Information"]
    
    BinaryCode["Binary Code"] --> Structs
    BinaryCode --> TypeRecog
    BinaryCode --> MSIG
    
    Structs --> TypeProp
    TypeRecog --> TypeProp
    MSIG --> TypeProp
    
    TypeProp --> DecompiledCode["Enhanced Decompiled Code"]
```

### Key Type Management Components:

1.  **Variable Renaming System**: Automatically renames local and global variables, function arguments, and struct members based on heuristics and type propagation. This system aims to improve the readability of decompiled code by assigning meaningful names. For details, see [Variable Renaming System](#3.1).

2.  **Structure Analysis and Manipulation**: Provides tools for creating, extracting, and unpacking structures. It includes features for recognizing structure shapes, generating virtual function tables (VTBLs), and resolving virtual calls to enhance object-oriented analysis. For details, see [Structure Analysis and Manipulation](#3.2).

3.  **Microcode Signatures (MSIG)**: A system for generating and matching microcode signatures to identify known functions and propagate type information across the IDB. It also supports exporting FLIRT patterns. For details, see [Microcode Signatures (MSIG)](#3.3).

4.  **Literals, Enums and Type Casting**: Facilitates the recognition of numeric literals as enums or constants using a `literal.txt` database. It also provides tools for recasting types, performing usercall analysis, and editing argument/return types. For details, see [Literals, Enums and Type Casting](#3.5).

Sources: [src/hrtng.cpp:46-47](), [src/hrtng.cpp:59-62](), [README.md:48-56](), [CHANGELOG.md:11-12](), [CHANGELOG.md:26-32](), [CHANGELOG.md:157-162](), [bin/plugins/literal.txt:1-10]()

## String Decryption and Analysis

HRTNG includes powerful tools for detecting, analyzing, and decrypting strings in various formats and encodings.

```mermaid
flowchart TD
    subgraph "String Analysis & Decryption System"
        StringDetection["String Detection"]
        Decryptors["Decryption Methods"]
        ResultManagement["Result Management"]
    end
    
    StringDetection --> StackStrings["Stack-based Strings"]
    StringDetection --> ArrayStrings["Array-based Strings"]
    StringDetection --> GoStrings["Go Strings"]
    StringDetection --> ConstantStrings["Constants as Strings"]
    
    Decryptors --> InternalDecryptors["Internal Decryptors (decr.cpp)"]
    Decryptors --> AppCallSystem["Appcall System"]
    
    InternalDecryptors --> SimpleAlgorithms["Simple Algorithms"]
    InternalDecryptors --> CryptoPP["Crypto++ Library"]
    
    SimpleAlgorithms --> XORModule["XOR"]
    SimpleAlgorithms --> AddModule["Addition/Subtraction"]
    
    CryptoPP --> AESModule["AES"]
    CryptoPP --> RC4Module["RC4"]
    
    AppCallSystem --> DebuggerExecution["Execute in Debugger"]
    AppCallSystem --> MassDecryption["Mass String Decryption"]
    
    ResultManagement --> ResultsView["Results View"]
    ResultManagement --> Patching["Patch Database"]
    ResultManagement --> Comments["Add Comments"]
    
    StringDetection --> Decryptors
    Decryptors --> ResultManagement
```

### Key String Decryption Components:

1.  **String Decryption and Analysis**: Supports reconstruction of stack and array-based strings, decryption using built-in algorithms (e.g., via `decr.cpp` and Crypto++), and appcall-driven mass decryption. It also includes specific support for Go strings and string dumping. For details, see [String Decryption and Analysis](#3.4).

Sources: [src/hrtng.cpp:48-50](), [src/appcall.cpp:20-25](), [README.md:32-36](), [CHANGELOG.md:25]()

## Refactoring and Code Readability

HRTNG offers several features aimed at improving the overall readability and structure of decompiled code, facilitating easier analysis and understanding.

1.  **Refactoring and Code Readability**: Provides tools for global find and replace operations, variable reuse detection, and union creation. It also includes features like "invert if" statements, detection of hidden assignments, an extended xrefs view, and a ctree graph viewer to aid in code comprehension. For details, see [Refactoring and Code Readability](#3.6).

Sources: [README.md:44](), [README.md:57](), [README.md:78](), [README.md:90](), [CHANGELOG.md:171-172](), [CHANGELOG.md:151-155](), [CHANGELOG.md:61-62](), [CHANGELOG.md:137-138]()

## Feature Integration with IDA Pro

HRTNG's features are deeply integrated into the IDA Pro interface, making them easily accessible through various UI elements.

| Feature Category | Menu Integration | Context Menu | Hotkeys | Custom Views |
|------------------|------------------|--------------|---------|--------------|
| Deobfuscation | View/Open subviews/Decompile obfuscated code | [hrt] Enable/Disable Unflattener | Alt-F5 | - |
| Structure Analysis | Edit/Structs/Create struct from selection | [hrt] Open structure builder | Shift-S | Structure Builder View |
| String Decryption | - | [hrt] Build stack string<br>[hrt] Decrypt string | B, Shift-B, D | Appcall Results View |
| Type Management | - | [hrt] Recognize var type shape<br>[hrt] Unite var reuse | T | - |
| Code Recognition | - | [hrt] Add/Edit/Accept MSIG | - | - |
| API Hash Resolution | Edit/Other/Turn on APIhashes scan | - | - | - |
| Microcode Analysis | - | - | - | Microcode Explorer |
| Refactoring | Edit/Refactoring | - | - | Refactoring Window |

Sources: [src/hrtng.cpp:154-194](), [src/hrtng.cpp:296-311](), [README.md:20-89](), [CHANGELOG.md:15-16](), [CHANGELOG.md:171-172]()

## Feature Activation Points

HRTNG features can be activated at different points in the reverse engineering workflow, depending on the context and the specific analysis need.

```mermaid
graph TD
    subgraph "IDA Pro Interface"
        MainMenu["Main Menu"]
        FunctionView["Function View"]
        PseudocodeView["Pseudocode View"]
        DisasmView["Disassembly View"]
        StructureView["Structures View"]
    end
    
    MainMenu --> DeobfuscatedCode["Decompile Obfuscated Code"]
    MainMenu --> APIScan["API Hash Scanning"]
    
    PseudocodeView --> StructureAnalysis["Structure Analysis Tools"]
    PseudocodeView --> TypeRecognition["Type Recognition"]
    PseudocodeView --> VarRenaming["Variable Renaming"]
    PseudocodeView --> StringDecrypt["String Decryption"]
    PseudocodeView --> MSIGFeatures["MSIG Operations"]
    PseudocodeView --> Refactoring["Refactoring (Global Find & Replace)"]
    
    DisasmView --> VirtualCalls["Virtual Call Analysis"]
    DisasmView --> DataPatching["Data Patching Tools"]
    
    StructureView --> StructureBuilder["Structure Builder"]
    StructureView --> VTABLECreation["VTABLE Creation"]
    
    User(["Reverse Engineer"]) --> MainMenu
    User --> PseudocodeView
    User --> DisasmView
    User --> StructureView
```

Sources: [src/hrtng.cpp:199-294](), [README.md:17-89](), [CHANGELOG.md:171-172]()

## Integration with Hex-Rays Decompiler

HRTNG hooks into several stages of the Hex-Rays decompilation process to provide its enhanced functionality.

| Decompilation Stage | HRTNG Integration | Purpose |
|---------------------|-------------------|---------|
| MMAT_GENERATED | deob_preprocess | Apply initial transformations before optimization |
| MMAT_PREOPTIMIZED | deob_preoptimized, microcode optimizers | Apply optimization patterns for obfuscated code |
| MMAT_LOCOPT | Control flow unflattening | Restore natural control flow structure |
| MMAT_CALLS | API hash resolution | Resolve function hashes to actual API names |
| MMAT_GLBOPT | De-inlining | Detect and extract inlined functions |
| Post-decompilation | Literal replacement, Variable renaming | Improve readability of final pseudocode |

Sources: [src/hrtng.cpp:56-57](), [README.md:38-42]()

## Conclusion

HRTNG provides a comprehensive suite of tools that significantly enhance IDA Pro and Hex-Rays decompiler capabilities for reverse engineering complex and obfuscated software. By combining deobfuscation, type inference, structure analysis, and string decryption features, HRTNG enables more efficient and effective reverse engineering workflows.

For detailed information about specific features, please refer to the following pages:
- [Variable Renaming System](#3.1)
- [Structure Analysis and Manipulation](#3.2)
- [Microcode Signatures (MSIG)](#3.3)
- [String Decryption and Analysis](#3.4)
- [Literals, Enums and Type Casting](#3.5)
- [Refactoring and Code Readability](#3.6)

---

