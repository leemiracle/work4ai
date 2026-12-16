<!-- source: DeepWiki mcp.deepwiki.com · repo KasperskyLab/hrtng · page 4 Deobfuscation Techniques · fetched 2026-11-16 -->

# Deobfuscation Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/deob.md](doc/deob.md)
- [src/deob.cpp](src/deob.cpp)
- [src/hrtng.cpp](src/hrtng.cpp)

</details>



## Purpose and Scope

This document provides an overview of the deobfuscation techniques implemented in the HRTNG (Hex-Rays Tools Next Generation) plugin. These techniques help reverse engineers analyze code that has been deliberately obfuscated to hinder understanding. For detailed information on specific techniques, refer to the dedicated pages for [Control Flow Unflattening](#4.1), [De-inlining](#4.2), [Microcode Optimization](#4.3), and [API Hash Resolution](#4.4).

The deobfuscation components in HRTNG target common obfuscation methods used by various obfuscators including OLLVM (Obfuscator-LLVM), Hikari Obfuscator, and Tigress, among others.

## Deobfuscation Pipeline

HRTNG implements a comprehensive deobfuscation pipeline that hooks into different maturity stages of the Hex-Rays decompiler. This enables it to apply specialized transformations at the optimal point during decompilation.

### Deobfuscation Pipeline Architecture

```mermaid
flowchart TB
    subgraph "Deobfuscation Pipeline"
        direction TB
        PreProcess["deob_preprocess"]
        PreOpt["deob_preoptimized"]
        MicroOpt["Microcode Optimizations"]
        CFUnflat["Control Flow Unflattening"]
        Deinline["De-inlining"]
        ApiHash["API Hash Resolution"]
        LitReplace["Literal Replacement"]
        PostProcess["deob_postprocess"]
        
        PreProcess --> PreOpt
        PreOpt --> MicroOpt
        MicroOpt --> CFUnflat
        MicroOpt --> Deinline
        MicroOpt --> ApiHash
        MicroOpt --> LitReplace
        CFUnflat & Deinline & ApiHash & LitReplace --> PostProcess
    end
    
    Input["Obfuscated Code"] --> PreProcess
    PostProcess --> Output["Deobfuscated Code"]
```

Sources: [src/deob.cpp:41-48]()

### Pipeline Stages

The deobfuscation pipeline consists of several key stages:

1.  **Pre-processing** (`deob_preprocess`): Initial preparation of the code for deobfuscation.
2.  **Pre-optimized processing** (`deob_preoptimized`): Initial optimizations before main deobfuscation.
3.  **Microcode Optimizations**: Applies various microcode-level optimizations.
4.  **Control Flow Unflattening**: Recovers the original control flow structure.
5.  **De-inlining**: Identifies and extracts inlined functions.
6.  **API Hash Resolution**: Resolves API function calls that use hash-based obfuscation.
7.  **Literal Replacement**: Replaces obfuscated literals with their actual values.
8.  **Post-processing** (`deob_postprocess`): Final clean-up and optimization.

Sources: [src/deob.cpp:41-48]()

## Control Flow Unflattening

Control flow flattening is an obfuscation technique that converts a program's natural hierarchical structure into a flat switch-case structure with a state variable determining the next block to execute. HRTNG's unflattening algorithm reconstructs the original control flow by analyzing the dispatcher mechanism. For details, see [Control Flow Unflattening](#4.1).

### Control Flow Flattening vs. Unflattening

```mermaid
graph TB
    subgraph "Original Control Flow"
        A1["Entry Block"] --> B1["Block 1"]
        A1 --> C1["Block 2"]
        B1 --> D1["Block 3"]
        C1 --> D1
    end
    
    subgraph "Flattened Control Flow"
        A2["Entry Block"] --> Sw["Dispatcher (Switch)"]
        Sw --> B2["Block 1"]
        Sw --> C2["Block 2"]
        Sw --> D2["Block 3"]
        B2 --> Sw
        C2 --> Sw
        D2 --> Sw
        Sw --> E["Exit Block"]
    end
    
    subgraph "Unflattened Control Flow"
        A3["Entry Block"] --> B3["Block 1"]
        A3 --> C3["Block 2"]
        B3 --> D3["Block 3"]
        C3 --> D3
        D3 --> E3["Exit Block"]
    end
    
    "Original Control Flow" -.-> "Flattened Control Flow" -.-> "Unflattened Control Flow"
```

Sources: [src/unflat.cpp]()

### Unflattening Components

The control flow unflattening implementation consists of several key components:

| Component | Description |
|-----------|-------------|
| `JZInfo` | Collects information about comparisons and determines if a function is likely obfuscated |
| `JZCollector` | Finds all jz/jg/jnz/jle comparisons against constant values |
| `JcMapper` | Maps comparison values to their target blocks |
| `CFFlattenInfo` | Stores information about the flattening (comparison variable, dispatcher, etc.) |
| `CFUnflattener` | Implements the unflattening algorithm |

Sources: [src/unflat.cpp]()

### Unflattening Process

```mermaid
flowchart TB
    Start["Start Unflattening"] --> FindDisp["Find Dispatcher Block"]
    FindDisp --> FindCompVar["Identify Comparison Variable"]
    FindCompVar --> MapTargets["Map Comparison Values to Target Blocks"]
    MapTargets --> ReconstCF["Reconstruct Control Flow"]
    ReconstCF --> RemoveDisp["Remove Dispatcher"]
    RemoveDisp --> CleanUp["Clean Up Graph"]
    CleanUp --> End["End Unflattening"]
```

The unflattening process works by:

1.  Finding the dispatcher block (the control flow switch)
2.  Identifying the variables used for dispatch comparison
3.  Mapping each comparison value to its target block
4.  Reconstructing the original control flow by connecting blocks directly
5.  Removing the dispatcher and unnecessary edges
6.  Cleaning up the control flow graph

Sources: [src/unflat.cpp]()

## De-inlining

De-inlining identifies code patterns that have been inlined in multiple places and extracts them into separate functions. This improves code readability and helps identify library functions that have been inlined by the compiler or obfuscator. For details, see [De-inlining](#4.2).

### De-inlining Components

```mermaid
graph TB
    subgraph "De-inlining Process Components"
        BB["sBB (Basic Block)"]
        BBSet["bbs_t (Basic Block Set)"]
        Path["path_t (Block Path)"]
        Freq["freq_t (Frequency Dictionary)"]
        Matcher["sBBGrpMatcher (Block Matcher)"]
        Inline["sInline (Inline Function)"]
        
        BB --> BBSet
        BB --> Path
        BB --> Freq
        BBSet & Path & Freq --> Matcher
        Matcher --> Inline
    end
```

Sources: [src/deinline.cpp]()

### De-inlining Process

The de-inlining process involves:

1.  Building a control flow graph (CFG) of the function
2.  Calculating frequency dictionaries for each basic block
3.  Grouping similar basic blocks
4.  Finding paths between similar basic blocks
5.  Validating potential inlined functions
6.  Replacing inlined code with function calls

Sources: [src/deinline.cpp]()

### Block Matching Algorithm

De-inlining uses a sophisticated algorithm to match similar blocks:

1.  It compares the microcode instruction patterns within blocks
2.  It analyzes the entropy of instructions to ensure the pattern isn't coincidental
3.  It verifies that the blocks have similar control flow structure
4.  It requires a minimum number of instructions for reliable matching

Sources: [src/deinline.cpp]()

## Microcode Optimization for Deobfuscation

Microcode optimization is a key part of the deobfuscation pipeline, simplifying obfuscated code before other deobfuscation techniques are applied. These optimizations target common patterns introduced by obfuscators. For details, see [Microcode Optimization](#4.3).

### Optimization Types

HRTNG applies various microcode optimizations, including:

-   Constant folding and propagation
-   Dead code elimination
-   Expression simplification
-   Pattern-based transformations

These optimizations are particularly effective against arithmetic-based obfuscations that introduce unnecessary operations to hide the actual code logic. The `deobfuscation_optimizer_t` class [src/deob.cpp:200-201]() implements a custom microcode optimizer that handles specific deobfuscation patterns, such as resolving indirect jumps/calls to initialized variables [src/deob.cpp:104-198]().

Sources: [src/deob.cpp:200-201](), [src/deob.cpp:104-198]()

## API Hash Resolution

Many obfuscators replace direct API calls with hash-based lookups to hide which functions are being called. HRTNG includes mechanisms to resolve these hashes back to their original API function names. For details, see [API Hash Resolution](#4.4).

### Hash Resolution Process

```mermaid
flowchart LR
    FindHash["Identify Hash Pattern"] --> LookupHash["Look Up Hash Value"]
    LookupHash --> ResolveApi["Resolve to API Name"]
    ResolveApi --> ReplaceCall["Replace with Direct Call"]
```

The hash resolution process:

1.  Identifies code patterns that use hashes to look up API functions
2.  Determines the hash algorithm being used
3.  Calculates or looks up the resulting API function name
4.  Replaces the hash-based lookup with a direct function reference

Sources: [src/apihashes.cpp]()

## Literal Replacement

Literal replacement identifies obfuscated constant values and replaces them with their actual values, improving code readability. This is handled by the `lit.cpp` module.

### Literal Obfuscation Techniques

Common literal obfuscation techniques include:

-   Splitting constants into multiple operations (e.g., `42` becomes `(12*3)+6`)
-   Using bitwise operations to construct constants
-   Storing constants in memory and loading them indirectly
-   Applying reversible transformations to constants

Sources: [src/lit.cpp]()

## Integration with Decompiler

HRTNG's deobfuscation pipeline is tightly integrated with the Hex-Rays decompiler, allowing it to transform the microcode at different maturity stages. The `decomp_obfus` action [src/hrtng.cpp:108]() triggers the "Decompile obfuscated code" feature, which applies these techniques.

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant HR as "Hex-Rays Decompiler"
    participant HRTNG as "HRTNG Plugin"
    
    IDA->>HR: Decompile Function
    HR->>HRTNG: Preprocess (Early)
    HRTNG-->>HR: Apply Early Transformations
    HR->>HRTNG: Preoptimized (Middle)
    HRTNG-->>HR: Apply Main Deobfuscations
    HR->>HRTNG: Postprocess (Late)
    HRTNG-->>HR: Apply Final Refinements
    HR->>IDA: Return Decompiled Code
```

Sources: [src/hrtng.cpp:108](), [doc/deob.md:2-26]()

## Usage

The deobfuscation techniques in HRTNG are applied automatically during decompilation. The plugin analyzes the microcode to detect obfuscation patterns and applies the appropriate deobfuscation techniques. The "Decompile obfuscated code" feature can be accessed via the menu *"View/Open subviews/Decompile obfuscated code (Alt-F5)"* [doc/deob.md:2]().

### Configuration Options

The deobfuscation components include several configuration options, accessible via a dialog when using the "Decompile obfuscated code" feature [doc/deob.md:29-32]():

-   **Allow Patching**: For `metapc` processor, patches double conditional jumps to unconditional jumps [doc/deob.md:31-42]().
-   **Fast CFG**: Uses disassembler and flow chart regeneration for faster chunk collection [doc/deob.md:43-52]().
-   **Func regeneration**: Re-creates and re-analyzes the function from scratch after chunks are collected [doc/deob.md:53-54]().

Sources: [doc/deob.md:2-54]()

---

