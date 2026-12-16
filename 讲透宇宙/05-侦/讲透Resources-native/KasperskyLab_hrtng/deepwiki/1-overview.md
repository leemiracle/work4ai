<!-- source: DeepWiki mcp.deepwiki.com · repo KasperskyLab/hrtng · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [bin/plugins/literal.txt](bin/plugins/literal.txt)
- [ida-plugin.json](ida-plugin.json)
- [src/hrtng.cpp](src/hrtng.cpp)

</details>



HRTNG (Hex-Rays Tools Next Generation) is a comprehensive IDA Pro plugin that enhances the capabilities of IDA Pro and the Hex-Rays decompiler for reverse engineering. The plugin provides a rich set of features for analyzing complex and obfuscated code, improving code readability, and automating common reverse engineering tasks.

For building and installing instructions, see [Installation and Setup](#2). For a detailed breakdown of individual features, refer to [Core Features Overview](#3).

## Purpose and Origin

HRTNG evolved from the hexrays_tools project, as noted in [src/hrtng.cpp:20-21](), but has been extensively expanded with new functionality. It was developed at Kaspersky Lab to address practical challenges in malware analysis and reverse engineering, particularly when dealing with obfuscated code.

The plugin requires the Hex-Rays decompiler to be present in your IDA installation and integrates seamlessly with IDA's interface. Rather than grouping all functionality in a single menu, HRTNG places its menu items near related standard IDA and Hex-Rays decompiler functions for logical access, with each item marked by the "`[hrt]`" prefix [README.md:19-21]().

## Plugin Architecture

```mermaid
graph TD
    HRT["HRTNG Plugin"] --> Init["Plugin Initialization (init)"]
    Init --> Actions["Register Actions"]
    Init --> Callbacks["Setup Callbacks"]
    Init --> Systems["Initialize Systems"]
    
    Systems --> Rename["Variable Renaming System"]
    Systems --> Structs["Structure Manipulation"]
    Systems --> MSIG["Microcode Signatures (MSIG)"]
    Systems --> Decrypt["String Decryption"]
    Systems --> AppCall["Appcall System"]
    Systems --> Deobfus["Deobfuscation Systems"]
    Systems --> Helpers["Helper Functions"]
    
    Callbacks --> HexRays["Hexrays Callbacks"]
    Callbacks --> UI["UI Callbacks"]
    Callbacks --> IDB["IDB Callbacks"]
    Callbacks --> Debug["Debugger Callbacks"]
    
    Actions --> MainMenu["Main Menu Items"]
    Actions --> ContextMenu["Context Menu Items"]
```

Sources: [src/hrtng.cpp:296-311](), [src/hrtng.cpp:321-348]()

The plugin architecture consists of three main components during initialization:
1. **Action Registration**: Registers menu items and context menu options.
2. **Callback Setup**: Configures callbacks to respond to IDA events.
3. **System Initialization**: Initializes core subsystems that provide the plugin's functionality.

For a detailed explanation of the plugin's lifecycle, including `init`, `term`, and `run` functions, and how actions and callbacks are registered, see [Plugin Lifecycle and Action Registration](#1.1).

## Key Features

| Category | Description | Key Components |
|----------|-------------|----------------|
| **Automation** | Reduces manual work in analysis | Variable renaming, Comment propagation, Enum substitution |
| **Pseudocode Transformation** | Improves decompiled code readability | Type casting, Code collapsing, Variable retyping |
| **Decryption** | Reveals obfuscated strings and data | Stack/Array strings, Mass decryption, AppCall integration |
| **Deobfuscation** | Recovers original control flow | Control flow unflattening, API hash resolution, Microcode optimization |
| **Code Recognition** | Identifies function patterns | Microcode signatures, De-inlining detection |
| **Type Management** | Improves structure understanding | Structure creation/manipulation, Variable reuse detection |

Sources: [README.md:22-98]()

## Deobfuscation Pipeline

One of the most powerful features of HRTNG is its deobfuscation capability, which hooks into various stages of the Hex-Rays decompilation process:

```mermaid
flowchart LR
    Input["Obfuscated Code"] --> Decompiler["Hex-Rays Decompiler"]
    
    subgraph hrtng["HRTNG Deobfuscation Pipeline"]
        direction TB
        Preprocess["deob_preprocess"]
        PreOpt["deob_preoptimized"]
        MicroOpt["Microcode Optimizers"]
        Unflat["Control Flow Unflattener"]
        Deinline["De-inlining"]
        ApiHash["API Hash Resolution"]
        Lit["Literal Replacement"]
        PostProcess["deob_postprocess"]
    end
    
    Decompiler --> Preprocess
    Preprocess --> PreOpt
    PreOpt --> MicroOpt
    MicroOpt --> Unflat
    MicroOpt --> Deinline
    MicroOpt --> ApiHash
    MicroOpt --> Lit
    MicroOpt --> PostProcess
    PostProcess --> Output["Deobfuscated Code"]
```

Sources: [src/hrtng.cpp:56-58]()

The deobfuscation pipeline works at the microcode level of the Hex-Rays decompiler, allowing HRTNG to handle various obfuscation techniques that would be difficult to address at the assembly or pseudocode level.

## String Analysis and Decryption

The plugin provides comprehensive string analysis and decryption capabilities:

```mermaid
flowchart TD
    StringAnalysis["String Analysis & Decryption"] --> Detection["String Detection"]
    StringAnalysis --> Decryption["Decryption Methods"]
    StringAnalysis --> Management["Result Management"]
    
    Detection --> StackStr["Stack String Detection"]
    Detection --> ArrayStr["Array String Detection"]
    Detection --> ObjStr["String Object Detection"]
    Detection --> ImmStr["Constant as String"]
    
    Decryption --> InternalDecr["Internal Decryptor"]
    Decryption --> AppCall["Appcall System"]
    
    InternalDecr --> SimpleAlgs["Simple Algorithms"]
    InternalDecr --> BlockCiphers["Block Ciphers"]
    
    SimpleAlgs --> Rol["Rolling Operations"]
    SimpleAlgs --> Add["Addition Operations"]
    SimpleAlgs --> Sub["Subtraction Operations"]
    SimpleAlgs --> Xor["XOR Operations"]
    
    BlockCiphers --> RC4["RC4 Implementation"]
    BlockCiphers --> AES["AES Implementation"]
    BlockCiphers --> Chacha["Chacha Implementation"]
    
    AppCall --> DebugExec["Execute in Debugger"]
    AppCall --> MassDecryption["Mass String Decryption"]
    
    Management --> Results["Results View"]
    Management --> Patch["Patch IDB"]
    Management --> Comment["Add Comments"]
```

Sources: [src/hrtng.cpp:49-50]()

The Appcall system is particularly powerful, as described in [README.md:40](), it uses "IDA's powerful Appcall feature - call functions inside the debugged program" to decrypt strings using the program's own decryption routines.

## Type Management System

```mermaid
graph TD
    TypeMgmt["Type Management"] --> Structs["Structure Manipulation"]
    TypeMgmt --> MSIG["Microcode Signatures"]
    TypeMgmt --> TypeRecog["Type Recognition"]
    TypeMgmt --> RecurDecomp["Recursive Decompilation"]
    
    Structs --> CreateVT["VTBL Creation"]
    Structs --> StructMatch["Structure Matching"]
    Structs --> ExtractStruct["Extract Substructure"]
    Structs --> StructBuilder["Structure Builder"]
    
    MSIG --> CreateSig["Create Signature"]
    MSIG --> MatchSig["Match Signature"]
    MSIG --> ApplySig["Apply Signature Type"]
    
    TypeRecog --> VarReuse["Variable Reuse Detection"]
    TypeRecog --> Recast["Reinterpret Cast"]
    TypeRecog --> ContainerOf["CONTAINER_OF Macro"]
    
    RecurDecomp --> PropTypes["Propagate Type Info"]
    PropTypes --> MSIG
```

Sources: [src/hrtng.cpp:46-47](), [src/hrtng.cpp:60](), [README.md:55-63]()

The type management system helps reverse engineers understand and reconstruct complex data structures. The Recursive Decompilation feature ([README.md:89]()) is particularly useful for propagating type information across function calls, enhancing the understanding of complex codebases.

## User Interface Integration

The plugin integrates with IDA's UI through various interaction points:

```mermaid
graph TD
    UI["IDA Pro UI"] --> Actions["Plugin Actions"]
    UI --> Views["Custom Views"]
    
    Actions --> MenuItems["Main Menu Items"]
    Actions --> ContextMenus["Context Menus"]
    Actions --> Hotkeys["Hotkey Bindings"]
    
    MenuItems --> Decomp["Decompilation Options"]
    MenuItems --> StructOps["Structure Operations"]
    MenuItems --> Decrypt["Decryption Options"]
    MenuItems --> Patch["Patching Options"]
    
    ContextMenus --> VarRename["Variable Renaming"]
    ContextMenus --> TypeRecog["Type Recognition"]
    ContextMenus --> StructBld["Structure Builder"]
    ContextMenus --> AppCall["Mass String Decryption"]
    
    Views --> AppCallView["AppCall Results View"]
    Views --> MicrocodeExplorer["Microcode Explorer"]
```

Sources: [src/hrtng.cpp:99-111](), [src/hrtng.cpp:115-144]()

HRTNG's menu items and context options are dynamically added to IDA's interface, appearing in relevant contexts when specific conditions are met. The plugin registers numerous actions with distinctive keyboard shortcuts for efficient access.

## Configuration System

HRTNG provides a flexible configuration system that allows users to customize its behavior. This includes options for logging levels, feature toggles, and profiles. The configuration is managed through `hrtng.cfg` and the `config.cpp`/`config.h` files. For details, see [Configuration System](#1.2).

Sources: [CHANGELOG.md:145](), [src/hrtng.cpp:46]()

## Workflow Integration

HRTNG is designed to be used throughout the reverse engineering process, with its functionality accessible when and where it's needed. The plugin's features complement IDA Pro and Hex-Rays' built-in capabilities, providing additional tools for specific challenges.

For example:
- When analyzing obfuscated code, use the "Decompile obfuscated code" option from the "View/Open subviews" menu.
- When encountering string encryption, use the context menu options for string detection and decryption.
- When working with complex data structures, use the structure manipulation tools.

The plugin's approach to integration means that there is no single workflow for using HRTNG. Instead, its various features can be applied as needed during the reverse engineering process.

## Acknowledgments

As noted in [README.md:4-12](), HRTNG builds upon the work of several contributors to the IDA plugin ecosystem:
- Milan Bohacek (hexrays_tools and hexrays_hlight)
- J.C. Roberts and Alexander Pick (IDB2PAT)
- Rolf Rolles and Takahiro Haruyama (HexRaysDeob)
- Karthik Selvaraj (Krypton plugin)
- Ali Rahbar, Ali Pezeshk, and Elias Bachaalany (GraphSlick plugin)
- Markus Gaasedelen (AVX support for the Hex-Rays x64 Decompiler)

Sources: [README.md:4-12]()

---

