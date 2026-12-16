<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-ida · page 7 Platform-Specific Analysis · fetched 2026-11-16 -->

# Platform-Specific Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/flare/objc2_analyzer.py](python/flare/objc2_analyzer.py)
- [python/flare/objc2_xrefs_helper.py](python/flare/objc2_xrefs_helper.py)

</details>



This section documents the platform-specific analysis tools within the FLARE IDA toolkit, focusing primarily on specialized analysis capabilities for specific binary formats and architectures. Currently, the toolkit provides comprehensive support for Objective-C analysis in macOS and iOS binaries, with tools designed to enhance cross-reference resolution and method call analysis in Mach-O format executables.

For general code emulation capabilities that support these platform-specific tools, see [Code Emulation and Preparation](#5).

## System Overview

The platform-specific analysis system consists of two main components working together to provide enhanced analysis of Objective-C binaries: a cross-reference helper system and an emulation-based analyzer. These tools address the challenges of analyzing Objective-C runtime behavior by converting indirect selector references to direct method implementations.

### Platform-Specific Analysis Architecture

```mermaid
graph TB
    subgraph "Input Sources"
        MACHO["Mach-O Binaries"]
        OBJC_SEGS["Objective-C Segments<br/>(__objc_data, __objc_selrefs, etc.)"]
    end
    
    subgraph "Analysis Tools"
        XREF_HELPER["objc2_xrefs_helper.py"]
        ANALYZER["objc2_analyzer.py"]
    end
    
    subgraph "Core Components"
        OBJC_CLASS["ObjcClass"]
        METHOD_LIST["ObjcMethodList"]
        XREF_PROCESSOR["ObjCMethodXRefs"]
        EMU_ANALYZER["Objc2Analyzer"]
    end
    
    subgraph "Architecture Support"
        X86_64["ObjCMethodX86_64"]
        ARM64["ObjCMethodArm64"]
        ARM64_LDR["AArch64LDRInstruction"]
    end
    
    subgraph "Output"
        PATCHED_XREFS["Patched Cross-References"]
        COMMENTS["Objective-C Syntax Comments"]
        IMP_REFS["Method Implementation References"]
    end
    
    MACHO --> OBJC_SEGS
    OBJC_SEGS --> XREF_HELPER
    OBJC_SEGS --> ANALYZER
    
    XREF_HELPER --> OBJC_CLASS
    XREF_HELPER --> METHOD_LIST
    XREF_HELPER --> XREF_PROCESSOR
    
    ANALYZER --> EMU_ANALYZER
    
    OBJC_CLASS --> X86_64
    OBJC_CLASS --> ARM64
    ARM64 --> ARM64_LDR
    
    METHOD_LIST --> X86_64
    METHOD_LIST --> ARM64
    
    X86_64 --> PATCHED_XREFS
    ARM64 --> PATCHED_XREFS
    EMU_ANALYZER --> COMMENTS
    EMU_ANALYZER --> IMP_REFS
```

Sources: [python/flare/objc2_xrefs_helper.py:1-553](), [python/flare/objc2_analyzer.py:1-1232]()

## Cross-Reference Enhancement System

The cross-reference enhancement system, implemented in `objc2_xrefs_helper.py`, focuses on improving IDA Pro's understanding of Objective-C method calls by patching selector references to point directly to method implementations.

### Core Class Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        METHOD_ABSTRACT["ObjCMethodAbstract"]
    end
    
    subgraph "Architecture-Specific Implementations"
        METHOD_X86["ObjCMethodX86_64"]
        METHOD_ARM64["ObjCMethodArm64"]
    end
    
    subgraph "Structure Parsers"
        OBJC_CLASS["ObjcClass"]
        METHOD_LIST["ObjcMethodList"]
        METHOD_XREFS["ObjCMethodXRefs"]
    end
    
    subgraph "ARM64 Instruction Handling"
        LDR_INSTRUCTION["AArch64LDRInstruction"]
    end
    
    subgraph "Data Structures"
        METHOD_XREF["ObjcMethodXref"]
    end
    
    METHOD_ABSTRACT --> METHOD_X86
    METHOD_ABSTRACT --> METHOD_ARM64
    METHOD_ARM64 --> LDR_INSTRUCTION
    
    OBJC_CLASS --> METHOD_LIST
    METHOD_LIST --> METHOD_X86
    METHOD_LIST --> METHOD_ARM64
    
    METHOD_XREFS --> OBJC_CLASS
    METHOD_X86 --> METHOD_XREF
    METHOD_ARM64 --> METHOD_XREF
```

Sources: [python/flare/objc2_xrefs_helper.py:136-553]()

The system uses architecture detection to select appropriate method handling classes. The `detect_arch()` function determines the target architecture and instantiates the correct handler:

| Architecture | Class | Instruction Patching |
|--------------|-------|---------------------|
| x86_64 | `ObjCMethodX86_64` | 7-byte MOV instruction patching |
| ARM64 | `ObjCMethodArm64` | LDR instruction decoding/patching |

### Method Cross-Reference Processing

The cross-reference enhancement follows this process:

```mermaid
graph LR
    subgraph "Discovery Phase"
        SEGMENTS["Find Objective-C Segments"]
        CLASSES["Parse Class Structures"]
        METHODS["Extract Method Lists"]
    end
    
    subgraph "Analysis Phase"
        SELREFS["Locate Selector References"]
        XREFS["Find Cross-References"]
        VALIDATE["Validate Ambiguity"]
    end
    
    subgraph "Patching Phase"
        PATCH_INST["Patch Instructions"]
        ADD_XREFS["Add Method Cross-References"]
        UPDATE_IDB["Update IDA Database"]
    end
    
    SEGMENTS --> CLASSES
    CLASSES --> METHODS
    METHODS --> SELREFS
    SELREFS --> XREFS
    XREFS --> VALIDATE
    VALIDATE --> PATCH_INST
    PATCH_INST --> ADD_XREFS
    ADD_XREFS --> UPDATE_IDB
```

Sources: [python/flare/objc2_xrefs_helper.py:466-553]()

## Emulation-Based Analysis System

The `objc2_analyzer.py` provides comprehensive Objective-C analysis using the flare-emu emulation framework. This system tracks method calls, argument types, and return values through emulation.

### Analyzer Architecture

```mermaid
graph TB
    subgraph "Main Analyzer"
        OBJC2_ANALYZER["Objc2Analyzer"]
    end
    
    subgraph "Architecture Hooks"
        HOOK_X64["objc2AnalyzeHookX64"]
        HOOK_ARM["objc2AnalyzeHookARM"] 
        HOOK_ARM64["objc2AnalyzeHookARM64"]
    end
    
    subgraph "Emulation Framework"
        FLARE_EMU["flare_emu.EmuHelper"]
        UNICORN["Unicorn Engine"]
    end
    
    subgraph "Analysis Features"
        MSGSEND_TRACKING["msgSend Call Tracking"]
        IVAR_ANALYSIS["IVAR Type Analysis"]
        SELECTOR_PATCHING["Selector Reference Patching"]
        COMMENT_GENERATION["Comment Generation"]
    end
    
    OBJC2_ANALYZER --> HOOK_X64
    OBJC2_ANALYZER --> HOOK_ARM
    OBJC2_ANALYZER --> HOOK_ARM64
    
    HOOK_X64 --> FLARE_EMU
    HOOK_ARM --> FLARE_EMU
    HOOK_ARM64 --> FLARE_EMU
    
    FLARE_EMU --> UNICORN
    
    HOOK_X64 --> MSGSEND_TRACKING
    HOOK_ARM --> IVAR_ANALYSIS
    HOOK_ARM64 --> SELECTOR_PATCHING
    OBJC2_ANALYZER --> COMMENT_GENERATION
```

Sources: [python/flare/objc2_analyzer.py:41-1232]()

### Magic Value System

The analyzer uses a "magic value" system to track Objective-C objects and selectors through emulation:

| Architecture | Magic Mask | Usage |
|--------------|------------|-------|
| x86_64 | `0xabbadabbad000000` | 64-bit magic value encoding |
| ARM/ARM64 | `0xabba0000` | 32-bit magic value encoding |

The magic values encode object information that can be retrieved during `msgSend` call processing:

```mermaid
graph LR
    subgraph "Magic Value Encoding"
        SELREF["Selector Reference"] --> MAGIC["Magic Value"]
        IVAR["IVAR Reference"] --> MAGIC
        CLASS_REF["Class Reference"] --> MAGIC
    end
    
    subgraph "Decoding During msgSend"
        MAGIC --> SELECTOR["Selector Name"]
        MAGIC --> OBJECT_TYPE["Object Type"]
        MAGIC --> COMMENT["Objective-C Comment"]
    end
```

Sources: [python/flare/objc2_analyzer.py:42-47](), [python/flare/objc2_analyzer.py:502-689]()

## Architecture-Specific Implementation Details

### x86_64 Implementation

The x86_64 implementation in `ObjCMethodX86_64` handles RIP-relative MOV instructions:

- Patches 7-byte MOV instructions at offset +3 for the RIP-relative operand
- Calculates new offset: `method_pointer - instruction_address - 7`
- Updates instruction to point to method implementation instead of selector

Sources: [python/flare/objc2_xrefs_helper.py:290-334]()

### ARM64 Implementation

The ARM64 implementation uses the `AArch64LDRInstruction` class for instruction decoding:

- Decodes LDR (literal) instructions with 19-bit immediate values
- Patches offset calculations for new method targets
- Handles both ADRP/ADD instruction pairs and direct LDR instructions

Key ARM64 instruction handling features:

| Instruction Type | Handling Method | Purpose |
|-----------------|----------------|---------|
| LDR (literal) | `AArch64LDRInstruction.patch_offset()` | Direct memory reference patching |
| ADRP/ADD pair | Skip second instruction | Page-relative addressing |
| LDR with offset | Register value tracking | Indirect memory access |

Sources: [python/flare/objc2_xrefs_helper.py:40-134](), [python/flare/objc2_xrefs_helper.py:337-373]()

## Integration and Usage

The platform-specific analysis tools integrate with IDA Pro's analysis pipeline through the plugin system and can be invoked directly through IDAPython scripts.

### Initialization Process

```mermaid
graph TD
    START["Script Execution"] --> DETECT["Architecture Detection"]
    DETECT --> SEGMENTS["Segment Discovery"]
    SEGMENTS --> VALIDATE["Validate Objective-C Sections"]
    VALIDATE --> CLASSES["Parse Class Data"]
    CLASSES --> METHODS["Extract Method Information"]
    METHODS --> EMULATE["Emulate Function Calls"]
    EMULATE --> PATCH["Apply Patches"]
    PATCH --> COMPLETE["Analysis Complete"]
```

The tools automatically detect Objective-C binaries and architecture, then proceed with analysis if appropriate segments are found. The main entry points are:

- `objc2_xrefs_helper.main()` - Direct cross-reference patching
- `Objc2Analyzer()` - Comprehensive emulation-based analysis

Sources: [python/flare/objc2_xrefs_helper.py:544-553](), [python/flare/objc2_analyzer.py:1230-1232]()

---

